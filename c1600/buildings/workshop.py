# -*- coding: utf-8 -*-
"""
c1600/buildings/workshop.py  —  Cartagena | Workshop Building (Stage 3)
=========================================================================
A finishing workshop (taller de confección, destilería, cigarrería, chocolatería)
owned by an Industrial Casa.

Consumes chain.intermediate → produces chain.finished.
All gold accounting and inventory flow through the owning Casa.

Lifecycle (called by Casa.decide_turn each turn)
────────────────────────────────────────────────
  desired_purchase(resource)   → how much intermediate to buy (queried by Casa)
  decide_hiring(town)          → hire/fire workers based on demand signal
  produce()                    → finish intermediate → finished good; invest capital
  decide_pricing(mkt, peers)   → price finished good on cost + market reference
  post_sell_orders(market)     → post finished good to market
  pay_upkeep()                 → inherited (workers × WORKER_UPKEEP)
  pay_overhead()               → WORKSHOP_OVERHEAD_PER_TURN (override)

Migration notes (from agents/weaver.py)
────────────────────────────────────────
  self.inventory                    → self.owner.inventory  (Building property)
  self.gold                         → self.owner.gold       (Building property)
  self.bankrupt                     → self.owner.bankrupt   (Building property)
  self.sold_last_turn               → self.owner.sold_last_turn (Building property)
  self.profile.*                    → self.owner.profile.*
  self.capital_efficiency (prop)    → self.capital_efficiency()  (method in base)
  self.capital += ...; self.gold -= → self.invest_capital()  + self._deduct()
  self.capital *= (1 - deprec)      → self.depreciate_capital()
  market.post_sell_order(self.id)   → market.post_sell_order(self.owner.id)
  p.id != self.id  (peer compare)   → p is not self
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from c1600.sim import config
from c1600.systems import obras as _obras
from c1600.sim.resources import BASE_PRICES, RECIPES, CommodityChain, TEXTILES_CHAIN
from c1600.buildings.base import Building, note_out

if TYPE_CHECKING:
    from c1600.systems.market import Market
    from c1600.systems.town import Town


class Workshop(Building):
    """
    Stage-3 finishing building.

    Production pipeline example (textiles chain):
        cloth × 2  +  3 workers  →  clothing × 1

    Chain-agnostic: the same class covers all four commodity chains:
        textiles : cloth          → clothing
        spirits  : molasses       → rum
        tobacco  : cured_tobacco  → cigars
        cacao    : cacao_paste    → chocolate
    """

    building_type:     str   = "workshop"
    construction_cost: float = config.WORKSHOP_CONSTRUCTION_COST

    # Back-pressure threshold: if finished-good inventory exceeds this many turns
    # of output capacity, stop buying intermediate until Town demand clears backlog.
    _BACKPRESSURE_TURNS: int = 4

    def __init__(
        self,
        chain:             CommodityChain = None,
        workers:           int            = 0,
        capital:           float          = 0.0,
        construction_cost: float          = None,
    ) -> None:
        super().__init__(
            chain=chain or TEXTILES_CHAIN,
            workers=workers,
            capital=capital,
            construction_cost=construction_cost,
        )

        self._sold_out_streak: int = 0
        self._idle_streak:     int = 0

    # ------------------------------------------------------------------
    # Overhead  (override base stub)
    # ------------------------------------------------------------------

    def pay_overhead(self) -> str:
        cost = config.WORKSHOP_OVERHEAD_PER_TURN
        if cost > 0 and not self.bankrupt:
            self._deduct(cost, "workshop overhead")
            return f"Workshop overhead: {cost:.1f} PoE."
        return ""

    # ------------------------------------------------------------------
    # Purchase signal  (queried by Casa.desired_purchase)
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        """
        How much `resource` this workshop wants to buy this turn.
        Buys:
          - chain.intermediate : stage-2 input for finishing
          - "tools"            : capital good for efficiency bonus
        Returns 0 for anything else, or when back-pressure guard fires.
        """
        if self.bankrupt:
            return 0.0

        # ── Tools demand (capital good) ──────────────────────────────────
        # Player-owned buildings do NOT auto-buy tools — player supplies them
        # manually via Almacén transfers.
        if resource == "tools":
            return 0.0 if self.is_player_owned else self._desired_tools()

        inter = self.chain.intermediate
        if resource != inter:
            return 0.0

        _order = self.player_input_orders.get(resource)
        if _order is not None:          # an order in force replaces the house rule
            return max(0.0, float(_order.get("stock", 0.0)) - self.inventory.get(resource, 0.0))

        fin      = self.chain.finished
        recipe   = RECIPES[fin]
        max_w    = self._capacity_top
        batches  = int(min(self.workers, max_w) * config.STAPLE_LABOUR_MULT.get(fin, 1.0)) // max(1, recipe["workers"])
        per_turn = max(recipe["inputs"][inter], batches * recipe["inputs"][inter])
        held     = self.inventory.get(inter, 0.0)
        desired  = per_turn * config.BAKER_DESIRED_INVENTORY_TURNS

        # ── Back-pressure guard ─────────────────────────────────────────
        fin_held = self.inventory.get(fin, 0.0)
        fin_cap  = batches * recipe["output_qty"] * self._BACKPRESSURE_TURNS
        if fin_held > fin_cap and fin_cap > 0:
            return 0.0    # shelves full — wait for Town to buy

        return max(0.0, desired - held)

    # ------------------------------------------------------------------
    # Decision 1: hiring
    # ------------------------------------------------------------------

    def decide_hiring(self, town: "Town") -> str:
        if self.bankrupt:
            return "Workshop BANKRUPT — no hiring."

        # ── Player override: lock workers to player-set target ────────────
        if self.player_worker_target is not None:
            # A fixed head-count must not freeze the building's size: selling out
            # still earns room to grow, exactly as it does under the rules.
            # (Before Dec 2026 an ordered house was stuck at its starting capacity.)
            _out = self.chain.finished
            if any(v > 0 for v in self.sold_last_turn.values()) and self.inventory.get(_out, 0) <= self.sold_out_line():
                self._sold_out_streak += 1
                if self._sold_out_streak >= config.CAPACITY_EXPAND_STREAK:
                    self._capacity_top = min(self._capacity_top + config.CAPACITY_EXPAND_STEP,
                                             self.hands_ceiling(_out))
                    self._sold_out_streak = 0
            else:
                self._sold_out_streak = 0
            target = min(self.player_worker_target, int(self._capacity_top))
            self.workers = target
            return f"Workshop: trabajadores fijados por jugador → {self.workers}."

        reserve = getattr(self.owner.profile, "reserve_gold", 200.0)

        labour_pool = getattr(town, "labour_pool", town.population)
        employed    = labour_pool - town.available_workers()
        utilisation = employed / max(1, labour_pool)
        effective_upkeep = (
            config.WORKER_UPKEEP
            * (1.0 + utilisation * config.LABOUR_SCARCITY_FACTOR)
        )

        fin      = self.chain.finished
        any_sold = any(v > 0 for v in self.sold_last_turn.values())
        any_fin  = self.inventory.get(fin, 0) > self.sold_out_line()

        if any_sold and not any_fin:
            self._sold_out_streak += 1
            self._idle_streak      = 0
        elif not any_sold and any_fin:
            self._idle_streak      += 1
            self._sold_out_streak   = 0
        else:
            self._sold_out_streak = max(0, self._sold_out_streak - 1)
            self._idle_streak     = max(0, self._idle_streak - 1)

        # Dynamic capacity ceiling
        if self._sold_out_streak >= config.CAPACITY_EXPAND_STREAK:
            self._capacity_top = min(
                self._capacity_top + config.CAPACITY_EXPAND_STEP,
                self.hands_ceiling(fin),
            )
            self._sold_out_streak = 0

        if self._idle_streak >= config.CAPACITY_CONTRACT_STREAK:
            base_cap = getattr(self.owner.profile, "max_workers", self._capacity_top)
            self._capacity_top = max(
                base_cap,
                self._capacity_top - config.CAPACITY_EXPAND_STEP,
            )
            self._idle_streak = 0

        # ── Reform B2: Price-surge hiring override ──────────────────────────
        # When market price ≥ PRICE_SURGE_HIRE_THRESHOLD × base, surviving
        # agents hire to full capacity regardless of gold stress.  This ensures
        # the price signal translates directly into maximum output — a baker at
        # 17× base price should not be running at 30 % capacity because of
        # a low gold reserve; every unit it can produce is desperately needed.
        fin            = self.chain.finished
        current_ask    = self.ask_prices.get(fin, BASE_PRICES.get(fin, 1.0))
        base_ask       = BASE_PRICES.get(fin, 1.0)
        price_ratio    = current_ask / max(0.01, base_ask)
        in_price_surge = price_ratio >= config.PRICE_SURGE_HIRE_THRESHOLD

        # Gold-stress scaling (bypassed during a price surge)
        ideal     = self._capacity_top
        in_demand = self._sold_out_streak > 0   # relax hard cut when goods are scarce
        if not in_price_surge:
            if self.gold < reserve * 1.5:
                ideal = max(2, int(self._capacity_top * 0.6))
            if self.gold < reserve:
                if in_demand:
                    # Demand pressure: soften floor to 60% instead of 30%
                    ideal = max(2, int(self._capacity_top * 0.6))
                else:
                    ideal = max(1, int(self._capacity_top * 0.3))

        # Recovery snap-back
        if (
            self.gold >= reserve * config.REENTRY_GOLD_MULT
            and self.workers < ideal // 2
        ):
            ideal = self._capacity_top

        ideal = self.staffing_cap(self.chain.finished, ideal)     # unsold stock and inputs in hand (config.STAFF_GLUT_TURNS)
        diff = ideal - self.workers
        _laid_off = self.lay_off_idle(ideal, "Workshop")              # idle hands go at once (config.IDLE_HANDS_GO_AT_ONCE)
        if _laid_off:
            return _laid_off

        # ── Hire-lock guard ─────────────────────────────────────────────
        if self._hire_lock > 0:
            self._hire_lock -= 1
            return (
                f"Workshop: maintained {self.workers} workers "
                f"(cap {self._capacity_top}; locked {self._hire_lock}t)."
            )

        if diff > 0:
            available  = town.available_workers()
            can_hire   = min(diff, available, config.MAX_WORKER_CHANGE_PER_TURN)
            if in_price_surge:
                # During a price surge skip the affordability gate — revenue will
                # cover costs once output reaches the market.
                affordable = can_hire
            else:
                affordable = int(
                    self.gold / (effective_upkeep * config.HIRE_SUSTAINABILITY_TURNS)
                )
            can_hire = min(can_hire, max(0, affordable))
            if can_hire > 0:
                self.workers    += can_hire
                self._hire_lock  = config.WORKER_COMMIT_TURNS
                surge_tag = f" [PRECIO-SURGE {price_ratio:.1f}×]" if in_price_surge else ""
                return (
                    f"Workshop: hired {can_hire} workers "
                    f"(total {self.workers}; cap {self._capacity_top}; "
                    f"wage {effective_upkeep:.2f} PoE){surge_tag}."
                )
            reason = (
                "none available"
                if available == 0
                else f"unaffordable @ {effective_upkeep:.2f}/w"
            )
            return f"Workshop: wanted {diff} workers — {reason}."

        if diff < 0:
            fire_n       = min(abs(diff), config.MAX_WORKER_CHANGE_PER_TURN)
            self.workers = max(0, self.workers - fire_n)
            self._hire_lock = config.WORKER_COMMIT_TURNS
            return (
                f"Workshop: dismissed {fire_n} workers "
                f"(total {self.workers}; cap {self._capacity_top})."
            )

        return f"Workshop: maintained {self.workers} workers (cap {self._capacity_top})."

    # ------------------------------------------------------------------
    # Capital investment helper
    # ------------------------------------------------------------------

    def _maybe_invest(self) -> str:
        """
        Trigger capital investment when the workshop has been consistently
        sold-out and has surplus gold above the reserve threshold.
        Delegates the actual deduct/credit to Building.invest_capital().
        """
        if self._sold_out_streak < config.CAPITAL_INVEST_STREAK:
            return ""
        invested = self.invest_capital()
        if invested < 1.0:
            return ""
        eff = self.capital_efficiency()
        return (
            f"Workshop: invested {invested:.0f} PoE in capital "
            f"(total {self.capital:.0f} PoE, ×{eff:.2f})."
        )

    # ------------------------------------------------------------------
    # Decision 2: production
    # ------------------------------------------------------------------

    def produce(self) -> str:
        if self.bankrupt or self.workers == 0:
            return "Workshop: no production."

        invest_log = self._maybe_invest()
        self.depreciate_capital()

        efficiency = self.capital_efficiency()
        self.production_this_turn = {}

        inter = self.chain.intermediate
        fin   = self.chain.finished
        recipe     = RECIPES[fin]
        batches_w  = int(self.workers * config.STAPLE_LABOUR_MULT.get(fin, 1.0)) // max(1, recipe["workers"])
        inter_have = self.inventory.get(inter, 0.0)
        inter_per  = recipe["inputs"][inter]
        batches    = min(batches_w, int(inter_have / inter_per))

        # ── Tools efficiency bonus (consumes tools as side-effect) ───────
        tools_eff = self.tools_efficiency(batches)
        prod_mult = (
            config.PLAYER_PRODUCTIVITY_MULT
            if getattr(self, "is_player_owned", False)
            else config.NPC_PRODUCTIVITY_MULT
        )
        self.skill_tick(batches > 0)
        total_eff = efficiency * tools_eff * prod_mult * self.skill_mult() * _obras.output_factor(self)

        fin_made = int(batches * recipe["output_qty"] * total_eff)
        self.inventory[inter] = max(0.0, inter_have - batches * inter_per)
        note_out(self.owner, inter, min(inter_have, batches * inter_per))   # its inputs, used: what its house's works took (sell_cap)
        self.inventory[fin]   = self.inventory.get(fin, 0.0) + fin_made

        if fin_made > 0:
            self.production_this_turn[fin] = fin_made
            k_tag = (
                f" [K={self.capital:.0f}PoE ×{efficiency:.2f}]"
                if self.capital > 0 else ""
            )
            t_tag = (
                f" [tools×{tools_eff:.2f}]"
                if tools_eff > 1.001 else ""
            )
            result = f"Workshop: produced {fin_made:.0f} {fin}.{k_tag}{t_tag}"
            if invest_log:
                result += f"  {invest_log}"
            return result

        if batches_w == 0 and inter_have >= inter_per:    # the input is there, the hands are not (TRACE 2026-12-04)
            base_msg = f"Workshop idle — needs {recipe['workers']} workers for a batch (has {self.workers}); {inter_have:.0f} {inter} on hand."
        else:
            base_msg = f"Workshop idle — insufficient {inter}."
        return f"{base_msg}  {invest_log}".strip() if invest_log else base_msg

    # ------------------------------------------------------------------
    # Decision 3: pricing
    # ------------------------------------------------------------------

    def decide_pricing(self, market: "Market", peers: list) -> str:
        if self.bankrupt:
            return ""

        markup = getattr(self.owner.profile, "price_markup",     0.20)
        agg    = getattr(self.owner.profile, "price_aggression", 0.50)

        inter = self.chain.intermediate
        fin   = self.chain.finished
        recipe      = RECIPES[fin]
        units       = max(
            1.0,
            self.production_this_turn.get(fin, self.inventory.get(fin, 1.0))
        )
        worker_cost = (self.workers * config.WORKER_UPKEEP) / units
        input_cost  = market.get_price(inter) * recipe["inputs"][inter]
        raw_cost    = input_cost / recipe["output_qty"]
        cost_basis  = raw_cost + worker_cost
        cost_plus   = cost_basis * (1.0 + markup)

        # Peer price reference: cheapest competitor with stock
        peer_prices = [
            p.ask_prices.get(fin, BASE_PRICES[fin])
            for p in peers
            if isinstance(p, Workshop)
            and p.chain.finished == fin     # same chain
            and p is not self               # exclude self (building identity)
            and not p.bankrupt
            and p.inventory.get(fin, 0.0) > 0
        ]
        market_ref = min(peer_prices) if peer_prices else market.get_price(fin)

        sold = self.sold_last_turn.get(fin, 0.0)
        inv  = self.inventory.get(fin, 0.0)

        if sold == 0 and inv > 0:
            clearance_adj = 0.95
        elif sold > 0 and inv <= 1:
            clearance_adj = 1.06
        elif sold > 0:
            clearance_adj = 1.02
        else:
            clearance_adj = 1.00

        patience_bonus = 1.0 + (agg - 0.5) * 0.04
        target = agg * cost_plus * patience_bonus + (1.0 - agg) * (market_ref * 0.97)
        target = target * clearance_adj
        target = max(cost_basis * 1.05, target)

        self.ask_prices[fin] = round(target, 2)
        return f"Workshop: priced {fin}@{self.ask_prices[fin]:.2f} PoE."

    # ------------------------------------------------------------------
    # Decision 4: post sell orders
    # ------------------------------------------------------------------

    def post_sell_orders(self, market: "Market") -> str:
        if self.bankrupt:
            return ""

        fin      = self.chain.finished
        target   = getattr(self.owner.profile, "target_inventory", 5)
        qty      = self.inventory.get(fin, 0.0)
        if qty <= 0:
            return f"Workshop: no {fin} to sell."

        sell_qty = qty - target if qty > target else qty * 0.5
        sell_qty = max(1.0, math.floor(sell_qty))

        # Player price override takes priority over NPC-computed ask price
        if fin in self.player_price_targets:
            ask = self.player_price_targets[fin]
            sell_qty = qty  # player-managed: sell full lot
        else:
            ask = self.ask_prices.get(fin, BASE_PRICES[fin])

        market.post_sell_order(self.owner.id, fin, sell_qty, ask)
        return f"Workshop: posted {sell_qty:.0f}×{fin}@{ask:.2f} PoE."

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------


    def snapshot(self) -> dict:
        base = super().snapshot()
        base.update({
            "sold_out_streak":  self._sold_out_streak,
            "idle_streak":      self._idle_streak,
            "inter_good":       self.chain.intermediate if self.chain else None,
            "finished_good":    self.chain.finished     if self.chain else None,
        })
        return base

    def __repr__(self) -> str:
        chain_name = self.chain.name if self.chain else "?"
        owner_name = self.owner.name if self.owner else "unowned"
        return (
            f"Workshop({owner_name!r}[{chain_name}], "
            f"workers={self.workers}/{self._capacity_top})"
        )
