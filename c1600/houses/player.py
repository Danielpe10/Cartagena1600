# -*- coding: utf-8 -*-
"""
c1600/houses/player.py  --  Cartagena | Player Layer
========================================
PlayerCasa — the player as an economic actor in Cartagena de Indias.

The player is NOT a Governor and NOT a fixed NPC.  They are an Empresario:
an independent entrepreneur who can own production buildings, trade in the
market, hire workers, and navigate the city economy.

Player archetypes (entry roles — any can expand beyond their starting
specialty once they earn capital and reputation):
  'hacendado'     — starts with a Hacienda (raw material producer)
  'comerciante'   — starts with gold only, no buildings; pure trader
  'artesano'      — starts with a small Workshop (processor)
  'pescador'      — starts with a fishing boat (Pesquera)
  'contrabandista' — starts with a fast ship and no licenses (high risk)

Phase B.1 scope (this file):
  - PlayerCasa: identity, gold, inventory, reputation, P&L log
  - Persistent buy orders: posted once, refilled each turn
  - Persistent sell orders: player posts manually or via building output
  - market_snapshot(): full bilateral order book visibility for the player
  - Building ownership: stub for wiring to existing building classes

Phase B.2 (next sprint): building ticking, production output, UI endpoints.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing      import TYPE_CHECKING, Dict, List, Optional

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES, RESOURCES

if TYPE_CHECKING:
    from c1600.systems.market import Market, BuyOrder
    from c1600.sim.engine import SimEngine


# ---------------------------------------------------------------------------
# PLAYER ARCHETYPES
# ---------------------------------------------------------------------------

ARCHETYPES: Dict[str, dict] = {
    "hacendado": {
        "label":          "Hacendado",
        "description":    "Landed estate owner. Starts with a primary-stage building and basic capital.",
        "starting_gold":  300.0,
        "starting_rep":   10.0,
        "licenses":       ["maize", "raw_cotton", "livestock"],   # maize: wheat comes by sea (E80, S4)
        "alpha":          0.6,   # moderately assertive
        "beta":           0.4,
    },
    "comerciante": {
        "label":          "Comerciante",
        "description":    "Pure trader. No starting buildings — all capital, high market focus.",
        "starting_gold":  600.0,
        "starting_rep":   5.0,
        "licenses":       [],    # must buy licenses separately
        "alpha":          0.8,
        "beta":           0.7,
    },
    "artesano": {
        "label":          "Artesano",
        "description":    "Skilled craftsman. Starts with a processor-stage workshop.",
        "starting_gold":  200.0,
        "starting_rep":   8.0,
        "licenses":       ["flour", "cloth", "salted_fish"],
        "alpha":          0.4,
        "beta":           0.5,
    },
    "pescador": {
        "label":          "Pescador",
        "description":    "Fisher. Starts with a coastal fishing operation.",
        "starting_gold":  150.0,
        "starting_rep":   6.0,
        "licenses":       ["fresh_fish", "salted_fish"],
        "alpha":          0.3,
        "beta":           0.3,
    },
    "contrabandista": {
        "label":          "Contrabandista",
        "description":    "Smuggler. Fast ship, no licenses, high risk/reward.",
        "starting_gold":  400.0,
        "starting_rep":   -10.0,   # starts with negative reputation
        "licenses":       [],
        "alpha":          0.9,
        "beta":           0.9,
    },
}


# ---------------------------------------------------------------------------
# BUILDING CATALOGUE — what the player can acquire
# ---------------------------------------------------------------------------

BUILDING_CATALOGUE: Dict[str, dict] = {
    # stage:chain → deed_price, operating_budget, archetype for the NPC-shell agent
    # E80, S4 (Daniel, 2026-12-22, "Milpa, Yucal, Casabería"): no farm grows wheat, it comes by sea; the
    # player's farm of the staple is a milpa, and yuca and casabe are the player's as the houses'.
    "farm:maize":      {"label": "Milpa",           "deed_price": 200, "budget": 150, "archetype": "Pequeño Agricultor"},
    "farm:cassava":    {"label": "Yucal",           "deed_price": 200, "budget": 150, "archetype": "Pequeño Agricultor"},
    "farm:textiles":   {"label": "Hacienda Algodon","deed_price": 350, "budget": 200, "archetype": "Grande Hacienda"},
    "farm:fish":       {"label": "Pesquera",         "deed_price": 120, "budget": 100, "archetype": "Pequeño Agricultor"},
    "farm:meat":       {"label": "Rancho",           "deed_price": 180, "budget": 130, "archetype": "Pequeño Agricultor"},
    "farm:spirits":    {"label": "Cañaveral",        "deed_price": 280, "budget": 180, "archetype": "Grande Hacienda"},
    "farm:water":      {"label": "Aljibe",           "deed_price": 250, "budget": 100, "archetype": "Cautious Merchant"},   # agua.py; refused while WATER_ON is off
    "processor:grain": {"label": "Molino de Harina", "deed_price": 250, "budget": 180, "archetype": "Efficient Producer"},
    "processor:textiles":{"label":"Taller de Tejer", "deed_price": 300, "budget": 200, "archetype": "Efficient Producer"},
    "processor:fish":  {"label": "Saladero",         "deed_price": 150, "budget": 120, "archetype": "Efficient Producer"},
    "processor:cassava":{"label":"Casabería",        "deed_price": 250, "budget": 180, "archetype": "Cautious Merchant"},
    "processor:meat":  {"label": "Carnicería",       "deed_price": 200, "budget": 150, "archetype": "Efficient Producer"},
    "finisher:grain":  {"label": "Panadería",        "deed_price": 220, "budget": 160, "archetype": "Cautious Merchant"},
    "finisher:textiles":{"label":"Sastrería",        "deed_price": 400, "budget": 250, "archetype": "Cautious Merchant"},
    "finisher:spirits":{"label": "Destilería",       "deed_price": 350, "budget": 220, "archetype": "Cautious Merchant"},
    "finisher:fish":   {"label": "Ahumadero",        "deed_price": 180, "budget": 140, "archetype": "Cautious Merchant"},
    "finisher:meat":   {"label": "Embutidería",      "deed_price": 240, "budget": 160, "archetype": "Cautious Merchant"},
}

# The building kind a catalogue stage is built as (obras.py: its work's bill).
STAGE_KIND: Dict[str, str] = {"farm": "farm", "primary": "farm", "processor": "mill", "finisher": "workshop"}


def new_building_work_cost(stage: str, material: Optional[str] = None) -> float:
    """What a player pays for a new building on top of its operating budget: the cost of
    its work (obras.py; materials at base prices plus labour). The one figure the engine
    charges (SimEngine.add_player_building), the page shows (play_server) and the player's
    worth counts (PlayerBuilding.cost_paid)."""
    from c1600.systems import obras
    kind = STAGE_KIND[stage]
    return round(obras.cost(obras.plan(kind, material or config.BUILD_NEW_MATERIAL, "new")), 2)


_STAGE_OUTPUT = {"farm": "raw", "primary": "raw", "processor": "intermediate", "finisher": "finished"}


def catalogue_good(catalogue_key: str) -> Optional[str]:
    """The good a catalogue building ("stage:chain") makes, or None."""
    from c1600.sim.resources import COMMODITY_CHAINS
    stage, chain_name = (catalogue_key.split(":", 1) + [""])[:2]
    chain = COMMODITY_CHAINS.get(chain_name)
    return getattr(chain, _STAGE_OUTPUT.get(stage, ""), None) if chain is not None else None


def licence_fee(stage: str, material: Optional[str] = None) -> float:
    """A new building's licence: LICENCE_FEE_MULT x its work at base prices, the same figure as a house's FOUND
    (orders.agent_actions.licence_fee; tests/core/test_player_licence.py holds the two equal)."""
    return round(float(config.LICENCE_FEE_MULT) * new_building_work_cost(stage, material), 2)


def building_prices() -> Dict[str, dict]:
    """{catalogue key: {"label", "work", "fee", "good"}}: what the Construir page shows for each building: the
    work's cost the engine charges (new_building_work_cost), the licence (licence_fee; none for a good on the
    player's archetype's list, which the page reads from the player) and the good it makes."""
    from c1600.systems import agua
    out = {}
    for k, v in BUILDING_CATALOGUE.items():
        stage, chain = k.split(":", 1)
        mat = agua.material(chain)                                     # a cistern in stone (E50)
        out[k] = {"label": v["label"], "work": new_building_work_cost(stage, mat),
                  "fee": licence_fee(stage, mat), "good": catalogue_good(k)}
    return out


@dataclass
class PlayerBuilding:
    """
    Tracks a building the player owns.

    The actual production/hiring/trading logic runs in `agent` (a real
    Casa/Mill/Farm/Workshop that lives in engine.agents).  Every turn the
    engine computes net gold change on the agent and routes it to the player.

    Operating model:
      - Player pays the cost of the building's work (new_building_work_cost) to its
        house, kept as `cost_paid`; `deed_price` is the catalogue's old figure.
      - Player allocates `operating_budget` as the building's working capital: its
        house keeps it as a float (`working_balance`; Daniel, 2026-12-04, E33).
      - Each turn only the house's cash above the float goes to the player; a loss
        draws the float down and later profits refill it before anything is paid out.
        The building fails only if its losses run through the float and the player
        does not top it up (`PlayerCasa.fund_building`, which raises the float).
    """
    agent:            object   # Casa / Agent ref
    chain_key:        str      # e.g. "grain"
    stage:            str      # "farm" | "processor" | "finisher"
    label:            str      # human-readable name
    deed_price:       float
    cost_paid:        float = 0.0          # what the player paid for the building (its work's cost)
    working_balance:  float = 0.0          # the float its house keeps: the operating budget + top-ups
    _gold_start_turn: float = field(default=0.0, repr=False)
    _last_income:     float = field(default=0.0, repr=False)  # income from last completed turn
    _last_paid_out:   float = field(default=0.0, repr=False)  # what went to the player last turn

    def book_value(self) -> float:
        """What the building counts for in the player's worth: what the player paid for it
        (a building recorded before cost_paid existed counts its deed price)."""
        return float(self.cost_paid or self.deed_price)

    def net_this_turn(self) -> float:
        """Gold delta for the agent this turn (positive = profit)."""
        current = getattr(self.agent, "gold", 0.0)
        return current - self._gold_start_turn

    def snapshot_turn_start(self) -> None:
        """Called by engine before the agent's turn to capture starting gold."""
        self._gold_start_turn = getattr(self.agent, "gold", 0.0)

    def to_dict(self) -> dict:
        agent = self.agent
        # worker_cap: derive from building _capacity_top (set at creation from profile)
        bldg_caps = [b._capacity_top for b in getattr(agent, "buildings", [])
                     if hasattr(b, "_capacity_top")]
        raw_cap = max(bldg_caps) if bldg_caps else getattr(
            getattr(agent, "profile", None), "max_workers", 12)
        # Land and optimal-workers (farm only; None for other stages)
        bldg_list    = getattr(agent, "buildings", [])
        land         = None
        optimal_wkrs = None
        for _b in bldg_list:
            if hasattr(_b, "land"):
                land = _b.land
                from c1600.sim import config as _cfg
                optimal_wkrs = land * _cfg.WORKERS_PER_FIELD
                break
        # Production this turn: use Casa-level aggregate (set by Casa.snapshot()
        # which resets per-building trackers after aggregating — so per-building
        # production_this_turn is always {} when we read it here).
        prod_this_turn = {
            g: round(v, 2)
            for g, v in getattr(agent, "production_this_turn", {}).items()
            if v > 0.0
        }

        return {
            "label":            self.label,
            "chain":            self.chain_key,
            "stage":            self.stage,
            "deed_price":       self.deed_price,
            "cost_paid":        self.cost_paid,
            "book_value":       self.book_value(),
            "agent_gold":       round(getattr(agent, "gold", 0.0), 2),
            "inventory":        {k: round(v, 2)
                                 for k, v in getattr(agent, "inventory", {}).items()
                                 if v > 0.01},
            "workers":          getattr(agent, "workers", 0),
            "worker_cap":       raw_cap,
            "gold_this_turn":   round(self._last_income, 2),
            "working_balance":  round(self.working_balance, 2),
            "paid_out":         round(self._last_paid_out, 2),
            "land":             land,
            "optimal_workers":  optimal_wkrs,
            "production":       prod_this_turn,
            # Turn accounting — for Empresas cost breakdown
            # revenue_last_turn: sales income recorded by agent
            # cost_last_turn:    wages + storage costs tracked by agent
            # Input material purchases are implied: revenue - cost_tracked - net
            "revenue_last_turn": round(getattr(agent, "_last_revenue", 0.0), 2),
            "cost_last_turn":    round(getattr(agent, "_last_cost",    0.0), 2),
        }


# ---------------------------------------------------------------------------
# PERSISTENT ORDER REFERENCE
# ---------------------------------------------------------------------------

@dataclass
class StandingBuyOrder:
    """
    Client-side reference to a player's persistent BuyOrder in the market.
    The live BuyOrder lives in market.buy_orders; this tracks intent.
    """
    good:      str
    quantity:  float   # per-turn target
    max_price: float
    active:    bool = True


@dataclass
class StandingSellOrder:
    """
    A floor price the player sets for a good from their inventory.
    Each turn the player (or their building) posts a sell order at this
    minimum price.  If market price is below the floor, the order is held.
    """
    good:      str
    quantity:  float   # max units to offer per turn
    min_price: float   # won't sell below this
    active:    bool = True


# ---------------------------------------------------------------------------
# PLAYER CASA
# ---------------------------------------------------------------------------

_PLAYER_ID_BASE = 9000   # offset above all NPC agent IDs


class PlayerCasa:
    """
    Represents the human player as an economic actor.

    One PlayerCasa exists per active game session.  In a future multiplayer
    context, the engine will hold a list of PlayerCasas.

    Key responsibilities:
      1. Hold the player's gold, inventory, and buildings.
      2. Post and cancel persistent buy/sell orders to the market.
      3. Expose market_snapshot() for the player dashboard.
      4. Record per-turn P&L for the Compañías panel.
      5. Apply alcabala at a rate modified by reputation.
    """

    _id_counter: int = _PLAYER_ID_BASE

    def __init__(
        self,
        name:      str,
        archetype: str = "comerciante",
        player_id: Optional[int] = None,
    ) -> None:
        cls = PlayerCasa
        self.id: int = player_id if player_id is not None else cls._id_counter
        cls._id_counter += 1

        self.name:      str   = name
        self.archetype: str   = archetype
        arch = ARCHETYPES.get(archetype, ARCHETYPES["comerciante"])

        self.gold:        float = arch["starting_gold"]
        self.reputation:  float = arch["starting_rep"]   # 0–100 scale
        self.licenses:    List[str] = list(arch["licenses"])
        self.alpha:       float = arch["alpha"]
        self.beta:        float = arch["beta"]

        self.inventory:   Dict[str, float] = {}
        self.buildings:   List[PlayerBuilding] = []   # Phase B.2 owned buildings

        # Standing orders — intent layer; live BuyOrder objects are in market
        self._standing_buys:  List[StandingBuyOrder]  = []
        self._standing_sells: List[StandingSellOrder] = []

        # Supply contracts — reserved allocation from a specific NPC agent
        # Each entry: {id, good, agent_id, agent_name, qty_per_turn, max_price, active}
        self.contracts: List[dict] = []
        self._next_contract_id: int = 1

        # Logistics routes — auto-transfer goods between almacén and empresas
        # Each entry: {id, good, source, dest, qty_per_turn, active}
        #   source/dest: "almacen" | building index (int) in self.buildings
        self.routes: List[dict] = []
        self._next_route_id: int = 1

        # Per-turn P&L log (gold snapshots + trade summary)
        self.pnl_log:  List[dict] = []
        self._gold_at_turn_start: float = self.gold   # set in tick(), used in post_market_tick()
        self.turn:     int   = 0

        # Alcabala: base rate reduced by reputation
        # Each 10 reputation points → -0.5% alcabala discount (capped at -3%)
        self.agent_type: str = "player"   # used by market._alcabala_rate()

        # Phase B.2 — Fleet (4.2 Item 5)
        # Each ship: {id, name, capacity, status, cargo_good, cargo_qty,
        #             dispatch_turn, return_turn, last_proceeds}
        self.ships: List[dict] = []
        self._next_ship_id: int = 1

    # ------------------------------------------------------------------
    # Ship management  (Phase 2 Trade)
    # ------------------------------------------------------------------

    def buy_ship(self, name: str = "") -> dict:
        """Purchase a basic brigantine; deducts SHIP_DEED_PRICE from gold."""
        from c1600.sim import config as _cfg
        deed = getattr(_cfg, "SHIP_DEED_PRICE", 500.0)
        cap  = getattr(_cfg, "SHIP_BASE_CAPACITY", 200.0)
        if self.gold < deed:
            raise ValueError(
                f"Oro insuficiente. Necesitas {deed:.0f} PoE, tienes {self.gold:.0f}."
            )
        self.gold -= deed
        ship_id = self._next_ship_id
        self._next_ship_id += 1
        label = name.strip() or f"San {ship_id} de Cartagena"
        ship = {
            "id":            ship_id,
            "name":          label,
            "capacity":      cap,
            "status":        "docked",
            "cargo_good":    None,
            "cargo_qty":     0.0,
            "destination":   None,   # port key from config.EXPORT_PORTS
            "dispatch_turn": None,
            "return_turn":   None,
            "last_proceeds": 0.0,
            "price_mult":    1.30,   # effective multiplier used at sale
        }
        self.ships.append(ship)
        return ship

    def dispatch_ship(
        self,
        ship_id: int,
        good: str,
        qty: float,
        current_turn: int,
        destination: str = "portobelo",
    ) -> dict:
        """
        Load `qty` units of `good` from inventory onto ship `ship_id` and
        dispatch to `destination` (key in config.EXPORT_PORTS).
        Returns updated ship dict.
        """
        from c1600.sim import config as _cfg
        ports = getattr(_cfg, "EXPORT_PORTS", {})
        port  = ports.get(destination, {})
        transit    = port.get("transit_turns", getattr(_cfg, "SHIP_TRANSIT_TURNS", 5))
        price_mult = port.get("price_mult",    getattr(_cfg, "SHIP_FOB_SELL_MARKUP", 1.30))

        ship = next((s for s in self.ships if s["id"] == ship_id), None)
        if ship is None:
            raise ValueError(f"Barco ID {ship_id} no encontrado.")
        if ship["status"] != "docked":
            raise ValueError(f"El barco «{ship['name']}» no está en puerto.")

        available = self.inventory.get(good, 0.0)
        if available < qty or qty <= 0:
            raise ValueError(
                f"Stock insuficiente de {good}: tienes {available:.1f}, pediste {qty:.1f}."
            )
        if qty > ship["capacity"]:
            raise ValueError(
                f"Sobrepasa la capacidad ({ship['capacity']:.0f} u.). Pediste {qty:.1f}."
            )

        self.inventory[good]  = available - qty
        ship["status"]        = "at_sea"
        ship["cargo_good"]    = good
        ship["cargo_qty"]     = qty
        ship["destination"]   = destination
        ship["dispatch_turn"] = current_turn
        ship["return_turn"]   = current_turn + transit
        ship["last_proceeds"] = 0.0
        ship["price_mult"]    = price_mult
        return ship

    def fleet_snapshot(self) -> List[dict]:
        """Return serialisable fleet state."""
        return [dict(s) for s in self.ships]

    # ------------------------------------------------------------------
    # Alcabala
    # ------------------------------------------------------------------

    @property
    def alcabala_discount(self) -> float:
        """Fraction discount applied to alcabala rate due to reputation."""
        return min(0.03, max(0.0, self.reputation / 10.0) * 0.005)

    # ------------------------------------------------------------------
    # Buy orders
    # ------------------------------------------------------------------

    def post_buy_order(
        self,
        market:    "Market",
        good:      str,
        quantity:  float,
        max_price: float,
    ) -> "BuyOrder":
        """
        Post (or replace) a persistent standing buy order.

        The order survives market clears — each turn market.clear() resets
        its _filled counter so it refills automatically.

        Returns the live BuyOrder in market.buy_orders.
        """
        # Remove any existing standing order for this good
        self._standing_buys = [o for o in self._standing_buys if o.good != good]
        # Remove from live market order book too
        market.buy_orders = [
            o for o in market.buy_orders
            if not (o.buyer_id == self.id and o.good == good)
        ]

        live_order = market.post_buy_order(
            buyer_id      = self.id,
            buyer_name    = self.name,
            good          = good,
            quantity      = quantity,
            max_price     = max_price,
            is_persistent = True,
        )
        self._standing_buys.append(StandingBuyOrder(good, quantity, max_price))
        return live_order

    def cancel_buy_order(self, market: "Market", good: str) -> None:
        """Cancel the standing buy order for a good."""
        self._standing_buys = [o for o in self._standing_buys if o.good != good]
        market.buy_orders = [
            o for o in market.buy_orders
            if not (o.buyer_id == self.id and o.good == good)
        ]

    # ------------------------------------------------------------------
    # Sell orders
    # ------------------------------------------------------------------

    def post_sell_order(
        self,
        market:    "Market",
        good:      str,
        quantity:  float,
        min_price: float,
    ) -> bool:
        """
        Post a sell order from the player's inventory.

        If the player doesn't hold enough inventory, posts what they have.
        Returns True if an order was posted, False if inventory was empty.
        """
        from c1600.systems.market import OrderEntry
        available = self.inventory.get(good, 0.0)
        if available <= 0:
            return False
        offer_qty = min(quantity, available)
        current_price = market.last_price.get(good, BASE_PRICES.get(good, 1.0))
        # Respect the player's floor: if market is below min_price, hold
        ask = max(min_price, current_price)
        market.sell_orders.append(
            OrderEntry(
                agent_id  = self.id,
                resource  = good,
                quantity  = offer_qty,
                ask_price = ask,
            )
        )
        return True

    def set_sell_floor(
        self,
        good:      str,
        quantity:  float,
        min_price: float,
    ) -> None:
        """
        Set a standing sell floor.  Each turn tick() automatically posts
        a sell order at max(min_price, market_price).
        """
        self._standing_sells = [o for o in self._standing_sells if o.good != good]
        self._standing_sells.append(StandingSellOrder(good, quantity, min_price))

    def cancel_sell_floor(self, good: str) -> None:
        self._standing_sells = [o for o in self._standing_sells if o.good != good]

    # ------------------------------------------------------------------
    # Turn tick
    # ------------------------------------------------------------------

    def tick(self, market: "Market", turn: int) -> None:
        """
        Called by engine BEFORE market.clear() each turn.

        1. Re-opens persistent buy orders (resets _filled to 0).
        2. Posts standing sell orders from inventory.
        3. Saves pre-market gold for post_market_tick() delta calculation.
        """
        self.turn = turn
        self._gold_at_turn_start = self.gold   # snapshot before market runs

        # ── 1. Re-open persistent buy orders ──────────────────────────
        for o in market.buy_orders:
            if o.buyer_id == self.id and o.is_persistent:
                o._filled = 0.0   # allow refilling this turn

        # ── 2. Post standing sell floors ──────────────────────────────
        for floor in self._standing_sells:
            if not floor.active:
                continue
            available = self.inventory.get(floor.good, 0.0)
            if available > 0:
                self.post_sell_order(
                    market    = market,
                    good      = floor.good,
                    quantity  = min(floor.quantity, available),
                    min_price = floor.min_price,
                )

    def post_market_tick(self) -> None:
        """
        Called by engine AFTER market.clear() each turn.

        Records P&L using post-market gold (accurate net of buys and sales).
        """
        # ── P&L snapshot (post-market, accurate) ──────────────────────
        gold_change = self.gold - self._gold_at_turn_start
        self.pnl_log.append({
            "turn":       self.turn,
            "gold":       round(self.gold, 2),
            "gold_delta": round(gold_change, 2),
            "inventory":  {k: round(v, 2) for k, v in self.inventory.items() if v > 0},
            "reputation": round(self.reputation, 1),
        })

        # Keep log bounded (last 200 turns)
        if len(self.pnl_log) > 200:
            self.pnl_log = self.pnl_log[-200:]

    # ------------------------------------------------------------------
    # Market visibility
    # ------------------------------------------------------------------

    def market_snapshot(self, market: "Market") -> dict:
        """
        Return a full market snapshot for the player dashboard.

        Includes:
          - price, base_price, price_ratio, fill_ratio, trend per good
          - buy_orders: all visible bids (agents + other players)
          - sell_orders: all visible asks
          - player_position: player's own orders highlighted

        This is the bilateral order book visibility the article describes
        (section 5.3, Addition 1): players can see what agents are bidding
        before deciding what to produce or trade.
        """
        snapshot: dict = {}

        for good in RESOURCES:
            price      = market.last_price.get(good, BASE_PRICES.get(good, 0.0))
            base_price = BASE_PRICES.get(good, price if price > 0 else 1.0)
            fill       = market.fill_ratio.get(good, None)

            if price <= 0 and not any(
                o.good == good for o in market.buy_orders
            ):
                continue   # skip goods with no market activity

            # Price trend vs base
            if price > base_price * 1.05:
                trend = "up"
            elif price < base_price * 0.95:
                trend = "down"
            else:
                trend = "stable"

            # Visible buy orders for this good
            bids = [
                {
                    "buyer":     o.buyer_name,
                    "qty":       round(o.remaining, 2),
                    "max_price": round(o.max_price, 2),
                    "is_mine":   o.buyer_id == self.id,
                    "persistent": o.is_persistent,
                }
                for o in market.buy_orders
                if o.good == good and o.remaining > 0
            ]

            # Visible sell orders for this good
            asks = [
                {
                    "qty":       round(o.quantity, 2),
                    "ask_price": round(o.ask_price, 2),
                    "is_mine":   o.agent_id == self.id,
                    "is_import": o.is_import,
                }
                for o in market.sell_orders
                if o.resource == good and o.quantity > 0
            ]

            snapshot[good] = {
                "price":       round(price, 2),
                "base_price":  round(base_price, 2),
                "price_ratio": round(price / base_price, 2) if base_price > 0 else 1.0,
                "fill_ratio":  round(fill, 3) if fill is not None else None,
                "trend":       trend,
                "buy_orders":  sorted(bids, key=lambda b: -b["max_price"]),
                "sell_orders": sorted(asks, key=lambda a: a["ask_price"]),
            }

        return snapshot

    # ------------------------------------------------------------------
    # Building ownership
    # ------------------------------------------------------------------

    def acquire_building(self, pb: "PlayerBuilding") -> None:
        """Register a fully-constructed PlayerBuilding as player-owned."""
        self.buildings.append(pb)

    def fund_building(self, pb: "PlayerBuilding", amount: float) -> float:
        """
        Transfer gold from player to a building's operating budget.
        Returns amount actually transferred (capped by player.gold).
        """
        transfer = max(0.0, min(amount, self.gold))
        self.gold -= transfer
        agent = pb.agent
        if hasattr(agent, "gold"):
            agent.gold += transfer
        pb.working_balance = float(getattr(pb, "working_balance", 0.0) or 0.0) + transfer
        return transfer

    def building_income(self, pb: "PlayerBuilding") -> float:
        """
        Collect net income from a building this turn (called by engine after turn).

        The building's house already holds the turn's result in its gold. It keeps
        a working balance, the float (pb.working_balance: the operating budget and
        any top-up); only its cash above the float moves to the player (house →
        player, inside the city). A loss draws the float down; later profits refill
        it before anything is paid out (Daniel, 2026-12-04, E33). While the
        building's own work is open nothing is paid out: the house is paying for it.
        Before: (money bug 2, until 2e05d60) the net was added to the player while
        the house kept it too; then (until E33) every profit went out and every loss
        stayed, so the house's cash could only fall and half the buildings failed
        while showing a profit (QA 2026-12-04, finding 1).
        Returns the net (positive = profit), also kept for the UI.
        """
        net = pb.net_this_turn()
        house = pb.agent
        paid = 0.0
        if not (getattr(house, "open_works", None) or []):
            keep = float(getattr(pb, "working_balance", 0.0) or 0.0)
            paid = max(0.0, float(house.gold) - keep)
            if paid > 0:
                house.gold -= paid
                self.gold += paid
        pb._last_income = net   # persist for UI display
        pb._last_paid_out = paid
        return net

    def licence_due(self, catalogue_key: str, material: Optional[str] = None) -> float:
        """What a new building's licence costs this player: nothing while PLAYER_LICENCE_ON or LICENCES_ON is off, or
        for a good on the archetype's list (Daniel, 2026-12-22); else licence_fee, as a house pays."""
        if not (config.PLAYER_LICENCE_ON and config.LICENCES_ON) or catalogue_good(catalogue_key) in self.licenses:
            return 0.0
        return licence_fee(catalogue_key.split(":", 1)[0], material)

    def add_player_building(
        self,
        engine: "SimEngine",
        btype: str,
        operating_budget: float = 0.0,
    ) -> "PlayerBuilding":
        """
        Convenience wrapper for the Construir API.
        `btype` is the BUILDING_CATALOGUE key e.g. "farm:maize", "processor:fish".
        Parses stage:chain and delegates to engine.add_player_building().
        """
        if ":" not in btype:
            raise ValueError(
                f"Building type must be 'stage:chain_name', got '{btype}'. "
                f"Valid keys: {list(BUILDING_CATALOGUE.keys())}"
            )
        stage, chain_name = btype.split(":", 1)
        return engine.add_player_building(
            chain_name,
            stage,
            operating_budget=operating_budget,
        )

    # ------------------------------------------------------------------
    # Contract management  (supply contracts with specific NPC agents)
    # ------------------------------------------------------------------

    def add_contract(self, good: str, agent_id: int, agent_name: str,
                     qty_per_turn: float, max_price: float) -> dict:
        """Create a supply contract: NPC reserves qty_per_turn for the player."""
        # Replace existing contract for the same good+agent pair
        self.contracts = [
            c for c in self.contracts
            if not (c["good"] == good and c["agent_id"] == agent_id)
        ]
        contract = {
            "id":           self._next_contract_id,
            "good":         good,
            "agent_id":     agent_id,
            "agent_name":   agent_name,
            "qty_per_turn": round(qty_per_turn, 2),
            "max_price":    round(max_price, 2),
            "active":       True,
            "fulfilled_last_turn": 0.0,
        }
        self._next_contract_id += 1
        self.contracts.append(contract)
        return contract

    def cancel_contract(self, contract_id: int) -> bool:
        """Cancel a supply contract by id. Returns True if found and removed."""
        before = len(self.contracts)
        self.contracts = [c for c in self.contracts if c["id"] != contract_id]
        return len(self.contracts) < before

    # ------------------------------------------------------------------
    # Route management  (auto-transfer logistics between almacén & buildings)
    # ------------------------------------------------------------------

    def add_route(self, direction: str, good: str, qty_per_turn: float,
                  building_id: int, building_name: str) -> dict:
        """
        Create a logistics route.
        direction: "to_building" (almacén → building) or "to_almacen" (building → almacén)
        """
        route = {
            "id":            self._next_route_id,
            "direction":     direction,
            "good":          good,
            "qty_per_turn":  round(qty_per_turn, 2),
            "building_id":   building_id,
            "building_name": building_name,
            "active":        True,
            "transferred_last_turn": 0.0,
        }
        self._next_route_id += 1
        self.routes.append(route)
        return route

    def cancel_route(self, route_id: int) -> bool:
        """Cancel a logistics route by id. Returns True if found and removed."""
        before = len(self.routes)
        self.routes = [r for r in self.routes if r["id"] != route_id]
        return len(self.routes) < before

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "name":       self.name,
            "archetype":  self.archetype,
            "gold":       round(self.gold, 2),
            "reputation": round(self.reputation, 1),
            "licenses":   self.licenses,
            "inventory":  {k: round(v, 2) for k, v in self.inventory.items() if v > 0},
            "buildings":  [b.to_dict() for b in self.buildings],
            "standing_buys": [
                {"good": o.good, "qty": o.quantity, "max_price": o.max_price}
                for o in self._standing_buys
            ],
            "standing_sells": [
                {"good": o.good, "qty": o.quantity, "min_price": o.min_price}
                for o in self._standing_sells
            ],
            "ships":    self.ships,
            "pnl_log":  self.pnl_log[-20:],
            "net_worth": round(self.gold + sum(b.book_value() for b in self.buildings), 2),
            "contracts": list(self.contracts),
            "routes":    list(self.routes),
        }

    @property
    def standing_buys(self) -> list:
        return self._standing_buys

    @property
    def standing_sells(self) -> list:
        return self._standing_sells

    def __repr__(self) -> str:
        n = repr(self.name)
        return (
            f"<PlayerCasa {n} gold={self.gold:.1f} "
            f"buildings={len(self.buildings)} ships={len(self.ships)}>"
        )
