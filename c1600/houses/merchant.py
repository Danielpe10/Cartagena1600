# -*- coding: utf-8 -*-
"""
c1600/houses/merchant.py  —  Cartagena | Phase 3A
====================================================
Merchant(Agent): buys goods cheaply in one city, ships them,
sells at a premium in another.

Key mechanic — cargo in transit:
  self.cargo: List[CargoShipment]
  Each shipment has a destination, remaining travel turns, and
  a per-turn loss roll (piracy / storm).

Decision loop:
  1. decide_destination()  — scan world prices, pick best spread
  2. decide_purchase()     — buy here if spread justifies it
  3. tick_cargo()          — advance shipments, apply losses
  4. deliver_cargo()       — post sell orders when arrived

Merchant archetypes (mapped from α/β):
  α high → risk-tolerant → prefers high-piracy routes (Port Royal)
  β high → impatient     → buys and ships immediately, accepts lower spread
  α low  → conservative  → waits for guaranteed spread > threshold
  β low  → patient       → holds cargo, waits for best moment to sell

Historical flavour:
  Cartagena → Havana:    cloth and luxury cloth for Havana's booming gentry
  Maracaibo → Cartagena: indigo for the weavers (cheaper than DyeImporter ships)
  Cartagena → Port Royal: contraband luxury cloth, highest risk/reward
"""

from __future__ import annotations
import random
import itertools
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from c1600.houses.base import Agent
from c1600.houses.profile import AgentProfile
from c1600.systems.world import World, TradeRoute, CITY_PROFILES, TRADE_ROUTES, get_route, available_routes, arbitrage_spread
from c1600.sim.resources import BASE_PRICES, RESOURCES, TRADEABLE_GOODS, RAW_MATERIALS
from c1600.sim import config
from c1600.sim import ledger

# ── Stable shipment ID generator (F3.1) ─────────────────────────────────────
# Each engine owns its counter (SimEngine.shipment_ids) and puts it in use at the
# start of every turn, as it does with its ledger. So the same seed gives the same
# IDs in any process, and two engines alive at once never share or reset a counter.
class ShipmentIds:
    def __init__(self, start: int = 1) -> None:
        self.next = max(1, int(start))

    def take(self) -> str:
        n = self.next
        self.next += 1
        return f"SHP{n:06d}"


_ids = ShipmentIds()          # the counter in use; a bare CargoShipment() outside any engine draws from this one

def use_ids(ids: ShipmentIds) -> None:
    global _ids
    _ids = ids

def _new_shipment_id() -> str:
    return _ids.take()


# ---------------------------------------------------------------------------
# Cargo shipment dataclass
# ---------------------------------------------------------------------------

@dataclass
class CargoShipment:
    """A parcel of goods at sea between two cities."""
    resource:       str
    quantity:       float
    origin:         str
    destination:    str
    turns_left:     int
    buy_price:      float        # what merchant paid (cost basis)
    route_key:      str
    events:         List[str] = field(default_factory=list)
    # Phase 5: 2-way trips
    direction:      str  = "export"   # "export" | "return_import"
    consignee_id:   int  = -1         # bodega owner agent ID (return imports only)
    consignee_name: str  = ""         # bodega owner name (for logging)
    # F3.1 — stable ID for FleetManager + original duration for position interpolation
    shipment_id:    str  = field(default_factory=lambda: _new_shipment_id())
    turns_initial:  int  = 0          # total turns when first embarked (set in embark)

    @property
    def in_transit(self) -> bool:
        return self.turns_left > 0

    @property
    def arrived(self) -> bool:
        return self.turns_left <= 0


# ---------------------------------------------------------------------------
# Merchant agent
# ---------------------------------------------------------------------------

class Merchant(Agent):
    """
    Inter-city trader. Buys in one city, ships, sells in another.

    Currently operates as a "virtual merchant":
      - Buys from Cartagena's local market (post-clearing surplus)
      - Sells into external city price oracle (world.get_price)
      - Revenue credited when cargo arrives

    In Phase 3B, Merchants will travel physically between active cities.
    """

    agent_type = "merchant"

    def __init__(
        self,
        profile:    AgentProfile,
        starting_gold: float = 500.0,
        home_city:  str = "cartagena",
        world:      Optional[World] = None,
        rng:        Optional[random.Random] = None,
        starting_ships: int = 1,
    ):
        super().__init__(profile, starting_gold)
        self.home_city  = home_city
        self.world      = world
        self.governor   = None       # wired by engine.py; used for patrol effectiveness
        self.rng        = rng or random.Random(self.id * 37 + 1700)
        self.cargo:     List[CargoShipment] = []
        # Phase 5: return cargo that arrived this turn, waiting for engine to credit consignee
        self.arrived_returns: List[CargoShipment] = []
        self._pending_route    = None
        self._pending_resource = None
        self.last_price: Dict[str, float] = dict(BASE_PRICES)
        self.city       = home_city       # current city (future: can move)
        self._revenue_log: List[Dict] = []
        # F1.2 — accumulates export deliveries this turn; reset by engine each turn.
        self.exports_this_turn: Dict[str, float] = {}

        # ── F1.3 Fleet system ────────────────────────────────────────────────
        # ships_owned tracks licensed trade vessels (naves mercantes).
        # Each ship grants: +1 concurrent shipment slot, extra upkeep/turn,
        # and a spread bonus applied to all route evaluations.
        # Ship 1 is always free (the starting fluyt); additional ships are
        # purchased via buy_ship() or pre-populated at init via starting_ships.
        self.ships_owned: int = max(1, int(starting_ships))
        # Upkeep is computed dynamically from the fleet table each turn.
        # crew_size is kept for compatibility with pay_workers() but is now
        # set to match the fleet upkeep (≈ total_ship_upkeep / MERCHANT_CREW_UPKEEP).
        self.crew_size: int = max(
            config.MERCHANT_CREW_SIZE,
            round(self._total_ship_upkeep() / config.MERCHANT_CREW_UPKEEP),
        )

        # ── Thresholds (derived from profile) ─────────────────────────────
        # Min spread required before committing capital (α-scaled):
        #   cautious (α=0.15) → 26% min   aggressive (α=0.90) → 8% min
        self.min_spread_pct = 0.08 + (1.0 - profile.alpha) * 0.18
        # Max gold fraction to deploy per shipment (β-scaled):
        #   patient (β=0.10) → 23%   impatient (β=0.90) → 52%
        self.max_deploy_pct = config.MERCHANT_MAX_DEPLOY_FRAC * (0.6 + profile.beta * 0.8)
        # Preferred resources to trade — merchants will try ALL tradeable goods
        # but sort by these preferences (archetype-based priority).
        self.preferred_goods = self._init_preferred_goods(profile)
        # Max simultaneous shipments = ships owned (each ship = 1 cargo slot).
        # The old α-derived formula is kept as a floor so cautious traders
        # still get fewer slots than their fleet might theoretically allow.
        self.max_shipments   = self._slots()

    # ── F1.3 Fleet helpers ────────────────────────────────────────────────────

    def _ship_upkeep(self, ship_index: int) -> float:
        """Return per-turn upkeep for the Nth ship (1-based index)."""
        table = config.SHIP_UPKEEP_TABLE   # [ship1, ship2, ship3]
        if ship_index <= len(table):
            return table[ship_index - 1]
        # Ship 4+: base + step × (n − len(table))
        extra = ship_index - len(table)
        return config.SHIP_N_UPKEEP_BASE + config.SHIP_N_UPKEEP_STEP * (extra - 1)

    def _total_ship_upkeep(self) -> float:
        """Total per-turn upkeep for the whole fleet."""
        return sum(self._ship_upkeep(n) for n in range(1, self.ships_owned + 1))

    def _ship_buy_cost(self, next_ship_index: int) -> float:
        """Return the purchase cost for the next ship (1-based index)."""
        table = config.SHIP_COST_TABLE   # [ship1_cost=0, ship2_cost, ship3_cost]
        if next_ship_index <= len(table):
            return table[next_ship_index - 1]
        # Ship 4+
        extra = next_ship_index - len(table)
        return config.SHIP_N_COST_BASE + config.SHIP_N_COST_STEP * (extra - 1)

    def _fleet_spread_bonus(self) -> float:
        """
        Return the spread bonus multiplier conferred by current fleet size.
        Ships 2/3/4+ unlock progressively larger bonuses.
        Returns 0.0 if no bonus (single ship), positive fraction otherwise.
        """
        bonus_table = config.SHIP_SPREAD_BONUS   # {2: 0.10, 3: 0.15, 4: 0.20}
        best = 0.0
        for threshold, bonus in bonus_table.items():
            if self.ships_owned >= threshold:
                best = max(best, bonus)
        return best

    def buy_ship(self) -> Optional[str]:
        """
        Attempt to purchase the next ship.  Returns a message string if
        successful, None if merchant cannot afford it.
        """
        next_n   = self.ships_owned + 1
        cost     = self._ship_buy_cost(next_n)
        if self.gold < cost:
            return None
        self.gold      -= cost
        ledger.household(config.PAY_STRATUM["construction"], cost, "ship purchase")
        self.ships_owned = next_n
        # Increase max_shipments and update crew_size to reflect new upkeep
        self.max_shipments = max(self.ships_owned, self.max_shipments)
        self.crew_size = max(
            config.MERCHANT_CREW_SIZE,
            round(self._total_ship_upkeep() / config.MERCHANT_CREW_UPKEEP),
        )
        return (f"{self.name}: compró nave #{next_n} "
                f"(-{cost:.0f} PoE, flota={self.ships_owned} naves)")

    def _slots(self) -> int:
        """Shipments at once: one a ship, at least 1 + 3 alpha; none without a ship (E66)."""
        if self.ships_owned < 1:
            return 0
        return max(self.ships_owned, int(1 + self.profile.alpha * 3))

    def _set_ships(self, n: int) -> None:
        self.ships_owned = max(0, int(n))
        self.max_shipments = self._slots()
        self.crew_size = max(config.MERCHANT_CREW_SIZE,
                             round(self._total_ship_upkeep() / config.MERCHANT_CREW_UPKEEP))

    def lose_ships(self, n: int) -> None:
        """Pirates took `n` ships: fewer slots, a smaller crew. Cargo already at sea sails on
        (the Governor ransoms the crew and the hold), but with no ship left the house embarks
        nothing new and takes no charter until it buys another (replace_ship, E66)."""
        self._set_ships(int(self.ships_owned) - int(n))

    def replace_ship(self) -> Optional[str]:
        """A house with no ship buys one when it holds the price and money to
        trade with (config.MERCHANT_SHIP_REPLACE_COST, MERCHANT_SHIP_REPLACE_KEEP)."""
        if self.ships_owned > 0:
            return None
        cost = float(config.MERCHANT_SHIP_REPLACE_COST)
        if self.gold < cost + float(config.MERCHANT_SHIP_REPLACE_KEEP):
            return None
        self.gold -= cost
        ledger.household(config.PAY_STRATUM["construction"], cost, "ship purchase")
        self._set_ships(1)
        return f"{self.name}: compró una nave para reponer la perdida (-{cost:.0f} PoE)"

    def _init_preferred_goods(self, profile: AgentProfile) -> List[str]:
        """
        Build a ranked list of resources for this merchant to look for first.
        Merchants will ALSO consider ALL other tradeable goods — this list
        just sets priority order for spread scanning.

        α high → luxury arbitrage (high risk, high reward)
        α low  → bulk staples (cloth, raw cotton, reliable margins)
        """
        if profile.alpha >= 0.7:
            # Aggressive: go for high-margin luxury goods first
            priority = ["luxury_cloth", "dye", "cloth", "silver", "cacao"]
        elif profile.alpha >= 0.4:
            # Balanced: standard cloth, then opportunistic
            priority = ["cloth", "luxury_cloth", "sugar", "dye", "rum"]
        else:
            # Cautious: bulk staples, predictable margins
            priority = ["cloth", "raw_cotton", "indigo", "tobacco", "sugar"]

        # Append any other tradeable goods not already in priority list
        remainder = [g for g in TRADEABLE_GOODS if g not in priority]
        return priority + remainder

    # ------------------------------------------------------------------
    # Operating costs  (called by engine Phase 11 via pay_workers)
    # ------------------------------------------------------------------

    def pay_workers(self) -> str:
        """
        Merchant operating costs replace the generic workers × WORKER_UPKEEP:

          1. Crew wages  — sailors, supercargoes, stevedores (fixed headcount)
          2. Casa overhead — office, storeroom, licences, bribes (fixed/turn)
          3. Cargo insurance — % of current cargo value/turn (piracy, storms)

        All three are deducted from gold and added to cost_this_turn so
        the engine's profit/loss accounting stays consistent.
        """
        if self.bankrupt:
            return ""

        # ── 1. Fleet upkeep (F1.3) ────────────────────────────────────────
        # Each ship contributes its per-turn upkeep from the config table.
        # crew_cost is now the *total* fleet upkeep rather than a single
        # crew-size × rate calculation.
        crew_cost    = self._total_ship_upkeep()

        # ── 2. Casa overhead — scaled by merchant size (alpha) ─────────
        # Historically, aggressive high-volume trading houses maintained
        # larger offices, more clerks, and bigger storerooms than small
        # cautious casas. Overhead scales with risk appetite (alpha):
        #   overhead = base × (0.5 + alpha × 0.5)
        #   alpha=0.15 (cautious) → 0.575×  =  4.6 PoE/turn
        #   alpha=0.55 (balanced) → 0.775×  =  6.2 PoE/turn
        #   alpha=0.90 (aggressive) → 0.95× =  7.6 PoE/turn
        # This gives decreasing marginal returns on capital: bigger casas
        # pay proportionally more overhead per unit of potential revenue.
        overhead_mult = 0.5 + self.profile.alpha * 0.5
        office_cost   = config.MERCHANT_OFFICE_OVERHEAD * overhead_mult

        # ── 3. Cargo insurance ─────────────────────────────────────────
        # Value of all in-transit shipments × insurance rate per turn.
        cargo_value  = sum(s.quantity * s.buy_price for s in self.cargo)
        insure_cost  = cargo_value * config.MERCHANT_CARGO_INSURANCE

        total = crew_cost + office_cost + insure_cost
        self.gold           -= total
        self.cost_this_turn += total
        ledger.household(config.PAY_STRATUM["crew"], crew_cost, "crew")
        ledger.household(config.PAY_STRATUM["merchant_office"], office_cost, "merchant office")
        ledger.outside(ledger.EXTERIOR, -insure_cost, "cargo insurance")

        parts = [f"flota×{self.ships_owned} {crew_cost:.1f}", f"casa {office_cost:.1f}(α={self.profile.alpha:.2f})"]
        if insure_cost >= 0.5:
            parts.append(f"seguro {insure_cost:.1f}")
        return f"Gastos: {' + '.join(parts)} = {total:.1f} PoE."

    @property
    def cargo_value(self) -> float:
        """Current value of all in-transit cargo at buy price."""
        return sum(s.quantity * s.buy_price for s in self.cargo)

    def post_buy_orders(self, market: object) -> None:
        """
        Merchants source from Stage 2.5 (post-consumer surplus) only.
        They must NOT compete with industrial buyers in Stage 1.5.
        Override to suppress the base class behaviour.
        """
        return  # intentional no-op for Merchant

    # ------------------------------------------------------------------
    # Core turn methods (called by engine in Phase B)
    # ------------------------------------------------------------------

    def decide_trade(
        self,
        market,
        world: World,
        governor=None,
        fleet_manager=None,
        escolta_strength: int = 0,
    ) -> str:
        """
        Phase C of each turn: advance cargo and embark purchased goods.
        Market Stage 2.5 already bought goods via desired_purchase().
        Here we just tick cargo and embark what's in inventory.

        Parameters
        ----------
        governor         : Governor instance (optional). If provided, maritime patrol
                           spending reduces effective piracy risk on all routes.
        fleet_manager    : FleetManager (optional, F3.1). If provided, fleets are
                           synced from cargo state and piracy uses severity-based
                           resolve_pirate_attack instead of the legacy simple roll.
        escolta_strength : int — effective Escolta Real guards this turn; reduces
                           pirate attack severity (governor.escolta_real_spend /
                           ESCOLTA_REAL_COST_PER_FLEET, rounded).
        """
        if world is None:
            return ""
        self.world = world
        actions = []

        # 1. Tick existing cargo (advance transit, apply losses)
        delivered = self._tick_cargo(
            world,
            governor=governor,
            fleet_manager=fleet_manager,
            escolta_strength=escolta_strength,
        )
        actions.extend(delivered)

        # 2. Embark goods we bought in Stage 2.5 — try ALL resources we hold;
        #    a house whose last ship the pirates took must first buy another (E66)
        _bought = self.replace_ship()
        if _bought:
            actions.append(_bought)
        for resource in self.preferred_goods:
            held = self.inventory.get(resource, 0.0)
            if held < 0.5:
                continue
            if self.ships_owned < 1 or len(self.cargo) >= self.max_shipments:
                break
            # Find best route for this resource using the wholesale cost basis.
            # Governor patrol spending reduces effective piracy → improves spreads.
            best_route = None
            best_profit = 0.0
            retail_price = self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))
            wholesale    = retail_price * config.MERCHANT_WHOLESALE_FACTOR
            for route in available_routes(self.city):
                dest_price = world.get_price(resource, route.destination)
                spread = arbitrage_spread(resource, self.city, route.destination,
                                          wholesale, dest_price, governor=governor)
                if spread["viable"] and spread["profit_unit"] > best_profit:
                    best_profit = spread["profit_unit"]
                    best_route  = route

            if best_route is None:
                continue

            # Embark all held stock. Record wholesale buy_price for profit accounting.
            buy_price = wholesale
            shipment  = CargoShipment(
                resource       = resource,
                quantity       = held,
                origin         = self.city,
                destination    = best_route.destination,
                turns_left     = best_route.travel_turns,
                buy_price      = buy_price,
                route_key      = best_route.key,
                turns_initial  = best_route.travel_turns,  # F3.1 for position interpolation
            )
            self.cargo.append(shipment)
            self.inventory[resource] = 0.0

            spread_pct = best_profit / buy_price * 100 if buy_price > 0 else 0
            actions.append(
                f"Embarcó {held:.1f}×{resource} → {best_route.destination} "
                f"({best_route.travel_turns}t, spread +{spread_pct:.0f}%)"
            )

        return "; ".join(actions) if actions else ""

    def _tick_cargo(
        self,
        world: World,
        governor=None,
        fleet_manager=None,
        escolta_strength: int = 0,
    ) -> List[str]:
        """
        Advance all shipments one turn. Deliver arrived cargo.

        Governor patrol spending reduces effective piracy risk per route.
        At full patrols: piracy_risk × (1 - GOV_PATROLS_PIRACY_REDUCTION).

        F3.2: If fleet_manager is provided, uses the severity-based pirate system
        (fleet.resolve_pirate_attack) instead of the simple per-turn roll.
        Attack events are stored on the corresponding Fleet for the engine to
        read and apply ships_lost / treasury_cost consequences.
        """
        msgs = []
        still_at_sea = []
        for shipment in self.cargo:
            shipment.turns_left -= 1

            # Per-turn loss rolls — use effective piracy risk (patrol-adjusted)
            route = TRADE_ROUTES.get(shipment.route_key)
            if route:
                pop = getattr(getattr(governor, "_town", None), "population", 8000) if governor else 8000
                patrol_spend = getattr(governor, "patrols_spend", 0.0) if governor else 0.0

                # ── F3.2 severity-based pirate system (when FleetManager present) ──
                if fleet_manager is not None:
                    from c1600.systems import fleet as _fleet_mod
                    fl = fleet_manager.get(getattr(shipment, "shipment_id", ""))
                    if fl is not None:
                        # Update fleet cargo mirror before risk check
                        fl.cargo_qty   = shipment.quantity
                        fl.cargo_value = shipment.quantity * shipment.buy_price
                        fl.turns_remaining = shipment.turns_left

                        risk = _fleet_mod.pirate_attack_risk(
                            fl, route.piracy_risk, patrol_spend, pop,
                        )
                        if self.rng.random() < risk:
                            attack = _fleet_mod.resolve_pirate_attack(
                                fl, self.rng, escolta_strength=escolta_strength,
                            )
                            # Mirror cargo loss back to shipment
                            if attack["severity"] in ("pillage", "sinking"):
                                shipment.quantity = max(0.0, fl.cargo_qty)
                            shipment.events.append(
                                f"piratas/{attack['severity']} (-{attack['cargo_lost']:.1f})"
                            )
                else:
                    # ── Legacy simple roll (no FleetManager) ────────────────────
                    eff_piracy = route.effective_piracy_risk(governor)
                    if self.rng.random() < eff_piracy:
                        lost = shipment.quantity * self.rng.uniform(0.03, 0.20)
                        shipment.quantity = max(0.0, shipment.quantity - lost)
                        shipment.events.append(f"piratas (-{lost:.1f})")

                # Storm losses (unchanged)
                if self.rng.random() < route.storm_risk:
                    lost = shipment.quantity * self.rng.uniform(0.02, 0.08)
                    shipment.quantity = max(0.0, shipment.quantity - lost)
                    shipment.events.append(f"tormenta (-{lost:.1f})")

            if shipment.arrived:
                if shipment.direction == "return_import":
                    # Return charter cargo: engine handles delivery to consignee
                    self.arrived_returns.append(shipment)
                    event_str = (" [" + ", ".join(shipment.events) + "]"
                                 if shipment.events else "")
                    msgs.append(
                        f"Retorno llegó: {shipment.quantity:.1f}×{shipment.resource} "
                        f"para {shipment.consignee_name}{event_str}"
                    )
                else:
                    msg = self._deliver(shipment, world)
                    msgs.append(msg)
            else:
                still_at_sea.append(shipment)

        self.cargo = still_at_sea
        return msgs

    def _deliver(self, shipment: CargoShipment, world: World) -> str:
        """Credit gold for arrived cargo at destination price."""
        if shipment.quantity <= 0:
            return f"Cargo lost at sea: {shipment.resource}"

        sell_price = world.get_price(shipment.resource, shipment.destination)
        dest_profile = CITY_PROFILES.get(shipment.destination)
        tax_rate = dest_profile.tax_rate if dest_profile else 0.04

        # F1.2 — raw material export discount (flete + merma on bulk cargo).
        # Processed / finished goods travel packaged and are NOT discounted.
        if shipment.resource in RAW_MATERIALS:
            sell_price = sell_price * config.EXPORT_RAW_DISCOUNT

        gross   = shipment.quantity * sell_price
        tax     = gross * tax_rate
        toll    = gross * (TRADE_ROUTES.get(shipment.route_key).toll_rate
                           if TRADE_ROUTES.get(shipment.route_key) else 0.0)
        revenue = gross - tax - toll
        cost    = shipment.quantity * shipment.buy_price
        profit  = revenue - cost

        self.gold               += revenue
        self.revenue_this_turn  += revenue
        ledger.outside(ledger.EXTERIOR, revenue, "exports")
        # Notify world of delivered volume so external prices can soften.
        if self.world is not None:
            self.world.record_delivery(shipment.resource, shipment.quantity, shipment.destination)
        self.revenue_history.append(revenue)
        self.sold_last_turn[shipment.resource] = shipment.quantity
        # F1.2 — track per-good export volume for engine snapshot
        prev = self.exports_this_turn.get(shipment.resource, 0.0)
        self.exports_this_turn[shipment.resource] = prev + shipment.quantity

        self._revenue_log.append({
            "resource": shipment.resource,
            "qty":      round(shipment.quantity, 1),
            "sell_price": round(sell_price, 2),
            "revenue":  round(revenue, 2),
            "profit":   round(profit, 2),
            "events":   shipment.events,
            "route":    shipment.route_key,
        })

        event_str = " [" + ", ".join(shipment.events) + "]" if shipment.events else ""
        return (f"Entregó {shipment.quantity:.1f}×{shipment.resource} "
                f"en {shipment.destination} @ {sell_price:.2f} PoE "
                f"→ {revenue:.1f} PoE (ganancia {profit:+.1f}){event_str}")

    def _find_best_opportunity(self, market, world: World) -> Optional[Dict]:
        """
        Scan all routes from home city and find the best spread.
        Returns the best opportunity dict or None.
        """
        best = None
        best_score = 0.0
        # F1.3 — fleet spread bonus boosts effective dest price during evaluation.
        fleet_bonus_mult = 1.0 + self._fleet_spread_bonus()

        for route in available_routes(self.city):
            for resource in self.preferred_goods:
                # Buy price: wholesale = retail × MERCHANT_WHOLESALE_FACTOR.
                # This matches what Stage 2.5 and desired_purchase() use,
                # ensuring consistent profit evaluation across all code paths.
                retail_price    = self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))
                wholesale_price = retail_price * config.MERCHANT_WHOLESALE_FACTOR
                if wholesale_price <= 0:
                    continue

                # Sell price: destination oracle — boosted by fleet bonus
                dest_price = world.get_price(resource, route.destination)
                if dest_price <= 0:
                    continue
                dest_price_eff = dest_price * fleet_bonus_mult

                spread = arbitrage_spread(
                    resource, self.city, route.destination,
                    wholesale_price, dest_price_eff,
                    governor=self.governor,
                )
                if not spread["viable"]:
                    continue

                spread_pct = spread["profit_unit"] / wholesale_price
                if spread_pct < self.min_spread_pct:
                    continue

                # Score: profit per unit × impatience (β) / travel_turns
                # Patient agents (low β) tolerate longer routes
                time_discount = spread["travel_turns"] ** (0.5 + self.profile.beta * 0.5)
                score = spread["profit_unit"] / time_discount

                if score > best_score:
                    best_score = score
                    best = {**spread, "resource": resource, "local_price": wholesale_price}

        return best

    def _launch_shipment(self, opp: Dict, market, world: World) -> str:
        """Buy goods locally and launch a shipment."""
        resource   = opp["resource"]
        route_key  = opp["route"]
        buy_price  = opp["local_price"]

        # How much can we afford?
        spendable  = max(0.0, self.gold - self.profile.reserve_gold) * self.max_deploy_pct
        max_qty    = spendable / buy_price if buy_price > 0 else 0
        max_qty    = min(max_qty, 20.0)    # cap per shipment

        # Buy from weaver agents with unsold finished goods
        # Scan all agents for posted sell orders of this resource
        unsold_agents = []
        for attr in ['_posted_sell', 'inventory']:
            break  # just use inventory check below

        # Phase 3A: buy from any agent holding this resource
        # (represents buying from the local mercado after main clearing)
        source_agents = getattr(market, '_agents_with_surplus', [])
        available = 0.0
        for agent in source_agents:
            held = agent.inventory.get(resource, 0.0)
            sold = agent.sold_last_turn.get(resource, 0.0)
            unsold = max(0.0, held - sold)
            available += unsold * 0.5   # merchants can access half of unsold stock

        # Fallback: if no surplus in market, use small town backstop
        if available < 1.0:
            available = getattr(market, '_last_town_surplus', {}).get(resource, 0.0)

        qty = min(max_qty, max(0.0, available))
        if qty < 1.0:
            return ""

        cost = qty * buy_price
        self.gold -= cost

        route = TRADE_ROUTES[route_key]
        shipment = CargoShipment(
            resource    = resource,
            quantity    = qty,
            origin      = self.city,
            destination = route.destination,
            turns_left  = route.travel_turns,
            buy_price   = buy_price,
            route_key   = route_key,
        )
        self.cargo.append(shipment)

        opp_pct = opp["profit_unit"] / buy_price * 100
        return (f"Embarcó {qty:.1f}×{resource} → {route.destination} "
                f"({route.travel_turns}t, spread {opp_pct:.0f}%)")

    def sync_prices(self, market) -> None:
        """
        Pull current market prices into self.last_price so desired_purchase()
        uses live prices rather than BASE_PRICES. Called by the engine once
        per turn before market.clear().
        """
        for resource in RESOURCES:
            p = market.get_price(resource)
            if p and p > 0:
                self.last_price[resource] = p

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------

    def snapshot(self) -> Dict:
        base = super().snapshot()
        base["agent_type"]   = "merchant"
        base["cargo_count"]  = len(self.cargo)
        base["cargo_value"]  = round(self.cargo_value, 1)
        base["crew_size"]    = self.crew_size
        # F1.3 — fleet data
        base["ships_owned"]       = self.ships_owned
        base["fleet_upkeep"]      = round(self._total_ship_upkeep(), 1)
        base["fleet_spread_bonus"] = round(self._fleet_spread_bonus() * 100, 1)
        base["exports_this_turn"] = {k: round(v, 1) for k, v in self.exports_this_turn.items()}
        base["cargo"] = [
            {
                "resource":      c.resource,
                "quantity":      round(c.quantity, 1),
                "destination":   c.destination,
                "turns_left":    c.turns_left,
                "buy_price":     round(c.buy_price, 2),
                "direction":     c.direction,
                "consignee_name": c.consignee_name,
            }
            for c in self.cargo
        ]
        # Active export routes (destination + resource summary for UI)
        base["active_routes"] = sorted({          # sorted: a set's order changes from one process to the next
            f"{c.resource}→{c.destination}" for c in self.cargo
        })
        # Last few deliveries for display in the buildings table
        base["last_deliveries"] = self._revenue_log[-3:] if self._revenue_log else []
        return base

    def desired_purchase(self, resource: str) -> float:
        """
        How much of `resource` do we want to buy for export?
        Called by Market for ALL resources — merchants evaluate the full
        list of tradeable goods for arbitrage opportunities.

        Formula:
          buy_price = current local market price (what we actually pay)
          net_unit  = dest_price × survival_rate × (1 - dest_tax) - buy_price
          spread    = net_unit / buy_price
          buy if spread ≥ min_spread_pct AND we have capital to deploy

        This means merchants respond to every price signal in the market —
        raw cotton, indigo, cloth, luxury cloth, dye, silver, etc. — exactly
        like a historical casa de comercio buying whatever is underpriced
        relative to the next port.
        """
        if self.bankrupt or self.world is None:
            return 0.0
        if self.ships_owned < 1 or len(self.cargo) >= self.max_shipments:
            return 0.0

        # Only consider goods that merchants can physically ship
        if resource not in TRADEABLE_GOODS:
            return 0.0

        # Wholesale buy price: merchant pays a fraction of retail market price.
        # Historical: factor merchants (compradores al por mayor) contracted
        # directly with producers at bulk rates, well below public retail.
        # MERCHANT_WHOLESALE_FACTOR × retail = effective cost basis.
        # This is also what Stage 2.5 charges the merchant (see market.py).
        retail_price = self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))
        buy_price    = retail_price * config.MERCHANT_WHOLESALE_FACTOR
        if buy_price <= 0:
            return 0.0

        # Scan all routes for best net margin after: piracy losses + destination tax + toll
        best_spread  = 0.0
        best_route   = None
        # Feature 12.2 — Raw-good export bonus.
        # Stage-1 raws (sugar_cane, tobacco_leaf, grain, …) have low absolute
        # prices and therefore thin spreads.  The HACENDADO_EXPORT_BONUS
        # multiplier inflates the *effective* destination price used when
        # evaluating whether to ship — it represents the Crown's implicit
        # subsidy on raw commodity exports (diezmo deferral, tax remission)
        # and makes direct hacienda → port export viable when mills are absent.
        # The bonus does NOT change the actual sale price at destination; it
        # only affects the arbitrage evaluation step here.
        raw_bonus = config.HACENDADO_EXPORT_BONUS if resource in RAW_MATERIALS else 1.0
        # F1.3 — fleet spread bonus: larger fleet → better charter rates / contacts.
        fleet_bonus_mult = 1.0 + self._fleet_spread_bonus()

        for route in available_routes(self.city):
            dest_price = self.world.get_price(resource, route.destination)
            if dest_price <= 0:
                continue
            expected_survive = 1.0 - route.expected_loss()
            dest_profile     = CITY_PROFILES.get(route.destination)
            dest_tax         = dest_profile.tax_rate if dest_profile else 0.04
            toll             = (TRADE_ROUTES[route.key].toll_rate
                                if route.key in TRADE_ROUTES else 0.0)
            # Apply raw-good export bonus + fleet spread bonus to effective dest price
            effective_dest   = dest_price * raw_bonus * fleet_bonus_mult
            net_per_unit = effective_dest * expected_survive * (1.0 - dest_tax - toll) - buy_price
            spread_pct   = net_per_unit / buy_price
            if spread_pct > best_spread:
                best_spread         = spread_pct
                best_route          = route
                self._pending_route = route

        if best_spread < self.min_spread_pct or best_route is None:
            return 0.0

        self._pending_resource = resource

        # Capital allocation: don't over-commit — leave a reserve
        reserve   = self.profile.reserve_gold
        spendable = max(0.0, self.gold - reserve) * self.max_deploy_pct
        max_qty   = min(spendable / buy_price, 20.0)   # max 20 units per cargo lot
        held      = self.inventory.get(resource, 0.0)
        return max(0.0, max_qty - held)
