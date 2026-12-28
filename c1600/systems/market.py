# -*- coding: utf-8 -*-
"""
c1600/systems/market.py  --  Cartagena | Market
=========================================
Single-city clearing market for Cartagena de Indias.

Phase 2 changes vs Phase 1:
  - _fill_raw_buys:   tiered alcabala (ordinaria / viento / exempt)
                      based on agent.agent_type
  - _fill_consumer_demand: populates agent.sold_last_turn each turn
  - clear():          passes self to town.consumer_demand() so
                      elastic demand uses actual current prices
  - RAW_MATERIALS updated to Phase 2 set (raw_cotton, indigo, dye)
  - RETAIL_GOODS used for consumer fill loop (includes foreign_cloth)
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, TYPE_CHECKING

from c1600.sim import config
from c1600.sim import ledger
from c1600.sim.resources import RESOURCES, BASE_PRICES, RAW_MATERIALS, RETAIL_GOODS, TOWN_SUPPLIES
from c1600.systems import agua as _water          # the cistern's rules (agua.taxed)

if TYPE_CHECKING:
    from c1600.systems.town import Town


# ---------------------------------------------------------------------------
# DATACLASSES
# ---------------------------------------------------------------------------

@dataclass
class OrderEntry:
    """A sell offer posted to the market by an agent."""
    agent_id:   int
    resource:   str
    quantity:   float
    ask_price:  float
    # Import orders are tagged so tariff revenue can be collected at fill time.
    is_import:  bool  = False
    tariff_rate: float = 0.0   # fraction of ask_price that belongs to the Crown
    # Sold by no house: the price is paid to this household stratum (agua.py: the water-carriers, "poor").
    paid_to:    Optional[str] = None
    # For the households alone: the works' wholesale matching (Stage 1.5) does not see it (trigo.py, E80).
    households_only: bool = False
    # A foreign cargo the works may buy in Stage 1.5: the fleet's wheat, past the households' part (trigo.py, E80).
    # Any other foreign cargo (the galera's, the Governor's, a failed importer's) is for the households alone.
    to_works: bool = False


@dataclass
class BuyOrder:
    """
    A bid posted to the market by an agent or player.

    Agent orders (is_persistent=False) are posted fresh each turn based on
    desired_purchase() and cleared at the start of the next market.clear().
    Player orders (is_persistent=True) survive across turns — they are
    re-registered each turn by PlayerCasa.tick() with _filled reset to 0.

    Matching:  Stage 1.5 sorts bids by max_price DESC (highest buyer wins); equal bids
               take turns at being first (rotate_ties), and for building materials
               share an offer too small for all of them pro rata (tie_share);
               what a bid asks for a works in the queue (lots) is served in the
               queue's order instead (queue_share);
               trade executes at the seller's ask_price (not the bid ceiling).
    Visibility: buy_orders is public — players can inspect the full order book
                to see what agents and other players are bidding.
    """
    buyer_id:      int
    buyer_name:    str
    good:          str
    quantity:      float
    max_price:     float   # won't pay above this per unit
    is_persistent: bool  = False   # True = player standing order
    _filled:       float = 0.0     # units bought so far this turn (mutable)
    # Parts of the quantity that stand in a queue where the good is short (queue_share): each
    # [rank, size, units still asked, tag], the lower rank first, then the smaller size. The buyer says
    # what they are (a house's open works: obras.lots) and gives each a tag of its own (the work's
    # number), which the market hands back for a lot that waited its turn (queue_waits) and does not
    # read. The market only keeps the order. Empty: the
    # whole bid shares in proportion (tie_share). None on an order from a world saved before the queue.
    lots:          Optional[list] = None

    @property
    def remaining(self) -> float:
        return max(0.0, self.quantity - self._filled)

    def record_fill(self, qty: float, takes: Optional[list] = None) -> None:
        """`takes`: what the fill took from each lot (queue_share); without it every part of the
        bid was filled alike."""
        if self.lots:
            if takes is None:
                left = self.remaining
                takes = [lot[2] * min(1.0, qty / left) if left > 0 else 0.0 for lot in self.lots]
            for lot, t in zip(self.lots, takes):
                lot[2] = max(0.0, lot[2] - t)
        self._filled = min(self.quantity, self._filled + qty)


@dataclass
class TradeRecord:
    """Immutable record of one completed trade."""
    turn:     int
    resource: str
    buyer:    str
    seller:   str
    quantity: float
    price:    float
    tax_paid: float


# ---------------------------------------------------------------------------
# DYNAMIC ALCABALA RATE
# ---------------------------------------------------------------------------
# The Governor (via PlayerDirectives) can override the effective ordinaria rate
# at runtime.  Engine calls market.set_alcabala_rate(governor.tax_rate) each
# turn BEFORE market.clear(), so slider changes take effect immediately.

_effective_alcabala_ordinaria: float = config.ALCABALA_ORDINARIA

# F1.1 — per-product player overrides.  Empty dict = fall back to
# config.PRODUCT_ALCABALA static defaults.  Populated each turn by engine
# via set_alcabala_rates(directives.alcabala_rates).
_player_alcabala_rates: dict = {}


def rotate_ties(bids: list, turn: int) -> list:
    """Bids sorted highest max_price first. Equal bids used to go by posting order,
    which is roster order, so the house posted last (a player's building) lost every
    tie. Now the posting order within each group of equal bids starts at a place that
    rotates with the turn: deterministic (the turn alone decides), and each bidder of a
    group of m is first in one turn of every m, wherever other bids stand in the book.
    (The first version rotated over the positions of all the good's bids, so it was fair
    only when the tied group was the whole list or contiguous: QA 2026-12-04, finding 6.)"""
    if len(bids) < 2:
        return list(bids)
    groups: dict = {}
    for b in bids:                                   # posting order kept inside each group
        groups.setdefault(b.max_price, []).append(b)
    out: list = []
    for price in sorted(groups, reverse=True):
        g = groups[price]
        k = int(turn or 0) % len(g)
        out.extend(g[k:] + g[:k])
    return out


def tie_share(wanted: float, offer: float, tied_total: float) -> float:
    """What one of several equal bids gets of an offer: all it wants when the offer
    covers every equal bid, else its share of the offer in proportion to what it wants."""
    if tied_total <= offer or tied_total <= 0:
        return wanted
    return offer * wanted / tied_total


def queue_share(asks: list, offer: float) -> Tuple[List[float], List[List[float]]]:
    """What each of several equal bids gets of an offer when some of them carry lots (BuyOrder.lots).
    `asks`: (units wanted, lots) for each bid, in the order the bids stand. Returns the units for
    each bid, and for each bid what each of its lots took.

    Enough for all: each gets all it wants. Else the offer is cut in two in proportion to what is
    asked with a mark and without. What a bid asks without a mark gets the share in proportion it
    always had (tie_share). The marked part is handed out lot by lot: the lower rank first, then
    the smaller size, then the bid that stands first; each lot takes all it asks while there is any.
    Every unit of the offer is handed out, as before: only who gets it differs."""
    wanted = [max(0.0, float(w)) for w, _ in asks]
    total = sum(wanted)
    marked = [min(w, sum(max(0.0, float(lot[2])) for lot in lots)) for w, (_, lots) in zip(wanted, asks)]
    if total <= offer or total <= 0:
        return wanted, [[max(0.0, float(lot[2])) for lot in lots] for _, lots in asks]
    fills = [offer * (w - m) / total for w, m in zip(wanted, marked)]
    takes = [[0.0] * len(lots) for _, lots in asks]
    pool = offer * sum(marked) / total
    queue = sorted((lot[0], lot[1], i, j) for i, (_, lots) in enumerate(asks) for j, lot in enumerate(lots))
    for _rank, _size, i, j in queue:
        if pool <= 0:
            break
        take = min(max(0.0, float(asks[i][1][j][2])), marked[i] - sum(takes[i]), pool)
        if take <= 0:
            continue
        takes[i][j] = take
        fills[i] += take
        pool -= take
    return fills, takes


def queue_waits(asks: list, takes: List[List[float]]) -> List[List[bool]]:
    """Which lots waited their turn in one handing out (queue_share's `asks` and the `takes` it gave).
    The one definition of waiting in the works' queue (Daniel, 2026-12-28: "waiting not counted as
    stalled"; obras.WorksBook.advance reads it through Market.queue_waited):

        a lot waited when it asked for units, got fewer than it asked, and lots that stand ahead of
        it in the queue (the lower rank, then the smaller size, then the bid that stands first) took
        units of that same offer.

    So a lot that asks nothing (its house has no cash, is bankrupt, or posts no bid) never waits; nor
    does any lot where there was nothing to hand out, or where nobody ahead took anything: those are
    short for a reason that is not the queue. A lot that got part of what it asked and had lots
    ahead of it waited too, but its work has drawn a material and is not stalled anyway."""
    out = [[False] * len(lots) for _, lots in asks]
    queue = sorted((lot[0], lot[1], i, j) for i, (_, lots) in enumerate(asks) for j, lot in enumerate(lots))
    ahead = 0.0
    for _rank, _size, i, j in queue:
        asked, took = max(0.0, float(asks[i][1][j][2])), takes[i][j]
        out[i][j] = asked > _QUEUE_EPS and took < asked - _QUEUE_EPS and ahead > _QUEUE_EPS
        ahead += took
    return out


_QUEUE_EPS = 1e-9      # a rounding guard, not a rule: units below it are neither asked nor taken


def set_alcabala_rate(rate: float) -> None:
    """Called by the engine each turn to sync governor tax_rate → market."""
    global _effective_alcabala_ordinaria
    _effective_alcabala_ordinaria = max(0.0, float(rate))


def set_alcabala_rates(rates: dict) -> None:
    """F1.1 — Called by the engine each turn with PlayerDirectives.alcabala_rates."""
    global _player_alcabala_rates
    _player_alcabala_rates = dict(rates) if rates else {}


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def _no_house_rate(resource: str) -> float:
    """The alcabala on a sale with no house as seller (an import, the towns' maize): the good's rate at the
    Governor's current level. The player's per-good rates are not read (they never were in the households'
    stage); the works' wholesale stage reads the same rule since E80 (QA, 2026-12-21)."""
    return (config.PRODUCT_ALCABALA.get(resource, config.ALCABALA_ORDINARIA)
            * (_effective_alcabala_ordinaria / config.ALCABALA_ORDINARIA))


def _alcabala_rate(agent: object, resource: str = "") -> float:
    """
    Return the correct alcabala rate for a transaction.

    Lookup order (Feature 12.1 — per-product arancel):
      1. config.PRODUCT_ALCABALA[resource]  — product-level override if present.
         Allows the Governor to zero-rate staples (grain, bread) or surcharge
         luxury goods (rum, cigars) independently of agent type.
         NOTE: the product override is applied even to farmers and foreign
         agents — it is an arancel on the *good*, not the person.
         Pass resource="" (default) to skip product lookup.
      2. Agent-type tiered rate (historical three-tier system):
           "farmer"   → exempt on first sale of own harvest (0.0)
           "foreign"  → alcabala del viento (higher rate)
           "merchant" / "resident" → ordinaria
           anything else → ordinaria as safe fallback

    Historical context: Cartagena colonial customs levied the almojarifazgo
    on goods at the port; the alcabala was an internal sales tax collected at
    point of transaction.  The product-level table unifies both concepts for
    simplicity — different goods could effectively carry different combined
    rates depending on their strategic importance to the Crown.
    """
    # ── 1a. Player runtime override (F1.1 — highest precedence) ─────────────
    # PlayerDirectives.alcabala_rates → set_alcabala_rates() each turn.
    # Rate is absolute (not scaled), so the player gets exactly what they set.
    if resource and resource in _player_alcabala_rates:
        return max(0.0, float(_player_alcabala_rates[resource]))

    # ── 1b. Static config product-level defaults ─────────────────────────────
    if resource and resource in config.PRODUCT_ALCABALA:
        # Scale the product rate proportionally with any runtime tax_rate change
        # so the Governor's dynamic adjustment still has effect, but the relative
        # ranking between goods is preserved.
        base_ratio = config.PRODUCT_ALCABALA[resource] / config.ALCABALA_ORDINARIA
        return _effective_alcabala_ordinaria * base_ratio

    # ── 2. Agent-type tiered rate ────────────────────────────────────────────
    agent_type = getattr(agent, "agent_type", "resident")
    if agent_type == "farmer" and config.ALCABALA_EXEMPT_FIRST_SALE:
        return 0.0
    if agent_type == "foreign":
        # Viento scales proportionally with ordinaria (1.5× ratio preserved)
        return _effective_alcabala_ordinaria * (config.ALCABALA_VIENTO / config.ALCABALA_ORDINARIA)
    # "merchant" and "resident" both pay ordinaria on local transactions
    return _effective_alcabala_ordinaria


# ---------------------------------------------------------------------------
# MARKET
# ---------------------------------------------------------------------------

class Market:
    """Continuous double-auction market, cleared once per turn."""

    def __init__(self) -> None:
        self.sell_orders:    List[OrderEntry]      = []
        self.last_price:     Dict[str, float]       = copy.copy(BASE_PRICES)
        self.price_history:  Dict[str, List[float]] = {r: [] for r in RESOURCES}
        self.trade_log:      List[TradeRecord]      = []
        self.turn:           int                    = 0
        # Unmet consumer demand from the last clear() — read by town.update_happiness()
        self.unmet_demand:   Dict[str, float]       = {}
        # Tariff (almojarifazgo) collected this turn from import orders.
        # Populated during _fill_consumer_demand(); reset at start of clear().
        # Engine routes the total to governor.treasury after clearing.
        self.tariff_revenue: Dict[str, float]       = {}
        # ── Two-market tracking ──────────────────────────────────────────────
        self.wholesale_fill_ratio: dict = {}
        self.retail_fill_ratio:    dict = {}
        self.fill_ratio:           dict = {}
        self._all_demand:          dict = {}
        self._all_filled:          dict = {}
        # ── Bilateral order book (buy side) ──────────────────────────────────
        # Agent orders are single-turn (cleared at start of each market.clear()).
        # Player orders are persistent (is_persistent=True) and re-registered
        # each turn by PlayerCasa.tick() with _filled reset to 0.
        self.buy_orders: List[BuyOrder] = []

    # ------------------------------------------------------------------
    # Order book
    # ------------------------------------------------------------------

    def post_sell_order(
        self,
        agent_id:  int,
        resource:  str,
        quantity:  float,
        ask_price: float,
    ) -> None:
        if quantity <= 0:
            return
        self.sell_orders.append(
            OrderEntry(agent_id, resource, quantity, ask_price)
        )

    def post_import_sell_order(
        self,
        agent_id:    int,
        resource:    str,
        quantity:    float,
        ask_price:   float,
        tariff_rate: float = 0.0,
    ) -> None:
        """
        Post a foreign import sell order, tagged for tariff collection.

        ask_price should already include the tariff inflation:
          ask_price = fob × markup × (1 + tariff_rate)

        When the order is filled in _fill_consumer_demand(), the tariff
        portion — fill_qty × ask_price × tariff_rate / (1 + tariff_rate) —
        is routed into self.tariff_revenue for the engine to collect.
        """
        if quantity <= 0:
            return
        self.sell_orders.append(
            OrderEntry(
                agent_id    = agent_id,
                resource    = resource,
                quantity    = quantity,
                ask_price   = ask_price,
                is_import   = True,
                tariff_rate = max(0.0, tariff_rate),
            )
        )

    def post_buy_order(
        self,
        buyer_id:      int,
        buyer_name:    str,
        good:          str,
        quantity:      float,
        max_price:     float,
        is_persistent: bool = False,
    ) -> BuyOrder:
        """
        Register a buy order in the market's visible order book.

        Agent orders (is_persistent=False): posted fresh each turn by
        post_buy_orders() on processors; cleared at start of next clear().

        Player orders (is_persistent=True): survive across turns; PlayerCasa
        calls this once and then resets _filled each turn via tick().

        Returns the BuyOrder so callers can track their own order reference.
        """
        if quantity <= 0:
            return BuyOrder(buyer_id, buyer_name, good, 0.0, max_price, is_persistent)
        order = BuyOrder(
            buyer_id      = buyer_id,
            buyer_name    = buyer_name,
            good          = good,
            quantity      = quantity,
            max_price     = max_price,
            is_persistent = is_persistent,
        )
        self.buy_orders.append(order)
        return order

    # ------------------------------------------------------------------
    # Price helpers
    # ------------------------------------------------------------------

    def get_price(self, resource: str) -> float:
        return self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))

    # Per-resource price ceiling multipliers (base_price × multiplier = max price).
    # Defined once here so _clamp_price() is a simple dict lookup rather than a
    # long if/elif chain that must be extended every time a new chain is added.
    _PRICE_CEIL_MULT: Dict[str, float] = {
        # ── Water (agua.py) ──────────────────────────────────────────────
        "water":         config.PRICE_CEIL_WATER,         # 3.30 × 1.00  =  3.30
        # ── Textiles chain ───────────────────────────────────────────────
        "raw_cotton":    config.PRICE_CEIL_RAW_COTTON,    # 2.00 × 2.00  =  4.00
        "cloth":         config.PRICE_CEIL_CLOTH,         # 2.20 × 14.0  = 30.8 → 3.50 × 14 = 49.0
        "clothing":      config.PRICE_CEIL_CLOTHING,      # 3.00 × 40.0  = 120
        # ── Spirits chain ────────────────────────────────────────────────
        "sugar_cane":    config.PRICE_CEIL_SUGAR_CANE,    # 2.00 × 1.50  =  3.00
        "molasses":      config.PRICE_CEIL_MOLASSES,      # 2.80 × 7.00  = 19.6
        "rum":           config.PRICE_CEIL_RUM,           # 3.20 × 22.0  = 70.4
        # ── Grain food chain ─────────────────────────────────────────────
        "grain":         config.PRICE_CEIL_GRAIN,         # 2.50 × 1.00  =  2.50
        "maize":         config.PRICE_CEIL_MAIZE,         # 2.50 × 1.00  =  2.50 (E80)
        "cassava":       config.PRICE_CEIL_CASSAVA,       # 2.50 × 1.00  =  2.50 (E80, S3)
        "casabe":        config.PRICE_CEIL_CASABE,        # 2.50 × 6.00  = 15.0 (E80, S3)
        "flour":         config.PRICE_CEIL_FLOUR,         # 3.00 × 3.00  =  9.00
        "bread":         config.PRICE_CEIL_BREAD,         # 3.50 × 8.00  = 28.0
        # ── Meat food chain ──────────────────────────────────────────────
        "livestock":     config.PRICE_CEIL_LIVESTOCK,     # 2.50 × 5.00  = 12.5
        "cured_meat":    config.PRICE_CEIL_CURED_MEAT,    # 2.80 × 12.0  = 33.6
        "sausages":      config.PRICE_CEIL_SAUSAGES,      # 3.20 × 25.0  = 80.0
        # ── Fish food chain ──────────────────────────────────────────────
        "fresh_fish":    config.PRICE_CEIL_FRESH_FISH,    # 3.00 × 2.50  =  7.50
        "salted_fish":   config.PRICE_CEIL_SALTED_FISH,   # 2.80 × 6.00  = 16.8
        "smoked_fish":   config.PRICE_CEIL_SMOKED_FISH,   # 3.00 × 15.0  = 45.0
        # ── Indigo chain ────────────────────────────────────────────────
        "raw_indigo":    config.PRICE_CEIL_RAW_INDIGO,    # 2.50 × 3.5   =  8.75
        "indigo_cake":   config.PRICE_CEIL_INDIGO_CAKE,   # 2.20 × 16.0  = 35.2
        "indigo_dye":    config.PRICE_CEIL_INDIGO_DYE,    # 2.00 × 42.0  = 84.0
        # ── Quina chain ─────────────────────────────────────────────────
        "quinine_bark":  config.PRICE_CEIL_QUININE_BARK,  # 2.50 × 5.0   = 12.5
        "dried_quina":   config.PRICE_CEIL_DRIED_QUINA,   # 2.50 × 16.0  = 40.0
        "quina_extract": config.PRICE_CEIL_QUINA_EXTRACT, # 2.20 × 40.0  = 88.0
        # ── Gold chain ──────────────────────────────────────────────────
        "gold_dust":     config.PRICE_CEIL_GOLD_DUST,     # 1.40 × 80.0  = 112
        "gold_bar":      config.PRICE_CEIL_GOLD_BAR,      # 1.30 × 175.0 = 227
        "gold_coin":     config.PRICE_CEIL_GOLD_COIN,     # 1.20 × 200.0 = 240
        # ── Iron & Tools chain ──────────────────────────────────────────────
        "iron_ore":      config.PRICE_CEIL_IRON_ORE,      # 2.50 × 8.0   =  20
        "iron_ingots":   config.PRICE_CEIL_IRON_INGOTS,   # 2.20 × 26.0  = 57.2
        "tools":         config.PRICE_CEIL_TOOLS,         # 1.80 × 40.0  =  72 (capital good)
        # Tobacco and cacao use the default PRICE_CEIL_MULT (2.20) — no override needed.
    }

    def _clamp_price(self, resource: str, price: float) -> float:
        base  = BASE_PRICES.get(resource, price)
        lo    = base * config.PRICE_FLOOR_MULT
        # Use per-resource ceiling if defined, otherwise fall back to global default.
        mult  = self._PRICE_CEIL_MULT.get(resource, config.PRICE_CEIL_MULT)
        hi    = base * mult
        return max(lo, min(hi, price))

    def _nudge_price(self, resource: str, supply: float, demand: float) -> None:
        if demand <= 0:
            return
        ratio = supply / (demand + 1e-9)
        nudge = (1.0 - ratio) * config.PRICE_NUDGE_SENSITIVITY
        nudge = max(-config.PRICE_NUDGE_CAP, min(config.PRICE_NUDGE_CAP, nudge))
        self.last_price[resource] = self._clamp_price(
            resource, self.last_price[resource] * (1.0 + nudge)
        )

    def _universal_price_nudge(self) -> None:
        """
        Universal price nudge applied to ALL goods based on fill ratio.
        fill_ratio = filled / demanded (clamped to [0, 1])

        fill_ratio < 1 means shortage → nudge price UP
        fill_ratio = 1 means perfect balance → no nudge
        fill_ratio > 1 means surplus → nudge price DOWN (but this is rare post-fill)
        """
        for good, demanded in self._all_demand.items():
            if demanded <= 0:
                continue
            filled = self._all_filled.get(good, 0.0)
            fill_ratio = min(1.0, filled / demanded)
            self.fill_ratio[good] = fill_ratio

            sensitivity = (config.PRICE_NUDGE_SENSITIVITY_FOOD
                           if good in config.PRICE_NUDGE_FOOD_GOODS
                           else config.PRICE_NUDGE_SENSITIVITY)

            # fill_ratio < 1 means shortage → nudge price UP
            # fill_ratio = 1 means perfect balance → no nudge
            nudge = (1.0 - fill_ratio) * sensitivity   # positive when shortage
            nudge = max(-sensitivity, min(sensitivity, nudge))

            base = self.last_price.get(good, BASE_PRICES.get(good, 1.0))
            new_price = base * (1.0 + nudge)
            new_price = self._clamp_price(good, new_price)
            self.last_price[good] = round(new_price, 4)

    # ------------------------------------------------------------------
    # The Crown buys gold (config.CROWN_BUYS) — called by the engine after clear()
    # ------------------------------------------------------------------
    def crown_purchases(self, agents: list, turn: int, allowed_goods=None) -> List[TradeRecord]:
        """Spain buys gold left unsold this turn (bars and coin, then a mine's dust), up to a budget.
        Sellers are paid with money from outside the city (ledger CORONA)."""
        records: List[TradeRecord] = []
        budget = config.CROWN_GOLD_BUDGET_PER_TURN
        for good, mult in config.CROWN_BUYS.items():
            if allowed_goods is not None and good not in allowed_goods:
                continue
            price = BASE_PRICES.get(good, 0.0) * mult
            if price <= 0:
                continue
            licence = config.CROWN_BUYS_LICENCE.get(good, "industry")
            sellers = [a for a in agents
                       if not getattr(a, "bankrupt", False)
                       and licence in getattr(a, "licenses", ())
                       and getattr(a, "inventory", {}).get(good, 0.0) >= 1.0]
            sellers.sort(key=lambda a: (getattr(a, "gold", 0.0), getattr(a, "id", 0)))   # neediest first
            for seller in sellers:
                qty = math.floor(min(seller.inventory[good], budget / price))
                if qty < 1:
                    continue
                paid = qty * price
                seller.inventory[good] -= qty
                seller.gold            += paid
                if hasattr(seller, "revenue_this_turn"):
                    seller.revenue_this_turn += paid
                if hasattr(seller, "sold_last_turn"):
                    seller.sold_last_turn[good] = seller.sold_last_turn.get(good, 0.0) + qty
                ledger.outside(ledger.CORONA, paid, "gold bought by the Crown")
                budget -= paid
                records.append(TradeRecord(turn=turn, resource=good, buyer="CORONA",
                                           seller=seller.name, quantity=qty, price=price, tax_paid=0.0))
        self.trade_log.extend(records)
        return records

    # ------------------------------------------------------------------
    # Main clearing entry point
    # ------------------------------------------------------------------

    def clear(
        self,
        town:        "Town",
        agents:      list,
        turn:        int,
        demand_mult: float = 1.0,
        food_mult:   Optional[float] = None,
    ) -> List[TradeRecord]:
        self.turn = turn
        self.tariff_revenue = {}   # reset customs tally each turn
        records: List[TradeRecord] = []

        agent_by_id: Dict[int, object] = {
            getattr(a, "id", None): a for a in agents
        }
        if getattr(self, "gremios", None) is not None:
            self.gremios.prepare(self.sell_orders, agent_by_id, turn)
        _fiel = getattr(self, "fiel", None)          # (house, good) asking over the cap: OVERCHARGE (fiel.py, E54)
        _free = _fiel.overcharging(turn) if _fiel is not None and getattr(config, "FIEL_ON", False) else set()
        _abasto = getattr(self, "abasto", None)
        if _abasto is not None:                      # the obligado del abasto sells his staple at his price (abasto.py)
            _abasto.prepare(self.sell_orders, agent_by_id, _free, turn)
        _tasas = getattr(self, "tasas", None)
        if _tasas:                                   # the Cabildo's tasa: no one asks more than the cap in the plaza
            for o in self.sell_orders:
                cap = _tasas.get(o.resource)
                if cap is not None and o.ask_price > cap and (getattr(agent_by_id.get(o.agent_id), "name", None), o.resource) not in _free:
                    o.ask_price = cap

        # Reset sold_last_turn for all agents at the start of clearing
        for agent in agents:
            if hasattr(agent, "sold_last_turn"):
                agent.sold_last_turn = {}

        # ── Buy order book reset ─────────────────────────────────────────
        # Drop single-turn (agent) orders from the previous turn.
        # Persistent player orders survive — only their _filled counter resets.
        self.buy_orders = [o for o in self.buy_orders if o.is_persistent]
        for o in self.buy_orders:
            o._filled = 0.0     # re-open standing orders for this turn

        # ── Stage 1.5: Bilateral order matching (processors ↔ producers) ─
        # Processor agents post buy orders for their raw/intermediate inputs.
        # The match loop runs highest-bid first against lowest-ask first.
        # All buy orders (agent + player persistent) are visible in the book,
        # giving players transparency into industrial demand before they produce.
        # Falls back to Town endowment in Stage 1 for any unmet remainder.
        for agent in agents:
            if hasattr(agent, "post_buy_orders"):
                agent.post_buy_orders(self)

        records.extend(
            self._fill_raw_agent_trades(agents, agent_by_id, town, turn)
        )

        # ── Stage 1: agents buy REMAINING raw materials from Town ──────
        # Only buys what wasn't already filled by farmer sell orders above.
        # desired_purchase() returns 0 for already-filled resources.
        self.queue_waited = set()       # the works that waited their turn this clearing (queue_waits)
        self._reserve_allot = self._queue_the_reserve(agents, town, turn)
        for agent in agents:
            if getattr(agent, "bankrupt", False):
                continue
            records.extend(self._fill_raw_buys(agent, town, turn))
        self._reserve_allot = {}

        # ── Stage 2: Town buys finished goods ─────────────────────────
        # The water-carriers offer the town water (agua.py), after the tasas: posted here, where only
        # households buy, so no house's buy order can take it.
        _agua = getattr(self, "agua", None)
        if _agua is not None:
            _agua.post_carriers(self, town, _tasas)
        # Pass self (market) to consumer_demand so elasticity uses
        # current prices rather than base prices.
        self._demand_ref = {g: self.get_price(g) for g in BASE_PRICES}   # the prices that demand was reckoned at
        consumer_demand = town.consumer_demand(
            demand_mult=demand_mult,
            market=self,
            food_mult=food_mult,
        )
        finished_records, unmet_demand = self._fill_consumer_demand(
            consumer_demand, agent_by_id, town, turn
        )
        self.unmet_demand = dict(unmet_demand)   # expose for town.update_happiness()
        records.extend(finished_records)

        # ── Stage 3: price updates ─────────────────────────────────────
        # ── Stage 2.5: Merchants buy from ALL markets ─────────────────────
        # Merchants are inter-city arbitrageurs — they buy ANYTHING where
        # local price + transport < destination price. They compete for the
        # same goods as weavers (raw cotton, indigo, dye) AND for finished
        # goods (cloth, luxury cloth) AND for Phase 3 commodities.
        #
        # Priority: Town demand (Stages 1-2) clears first; merchants get
        # what's left. Alcabala ordinaria applies (resident casa de comercio).
        from c1600.houses.merchant import Merchant as _Merchant
        from c1600.sim.resources import TRADEABLE_GOODS as _TGOODS
        self._merchant_surplus: Dict[str, float] = {}
        for resource in _TGOODS:
            remaining = sum(
                o.quantity for o in self.sell_orders if o.resource == resource
            )
            self._merchant_surplus[resource] = remaining

        # Store agent list for legacy _launch_shipment compatibility
        self._agents_with_surplus = [
            a for a in agents
            if not getattr(a, "bankrupt", False)
            and any(getattr(a, "inventory", {}).get(g, 0) > 0 for g in _TGOODS)
        ]

        for agent in agents:
            if not isinstance(agent, _Merchant) or getattr(agent, "bankrupt", False):
                continue
            # Sync current market prices into merchant.last_price
            for r in self.last_price:
                agent.last_price[r] = self.last_price[r]   # type: ignore

            # Merchant scans ALL tradeable goods for spread opportunities.
            # Sorted by agent's preferred_goods so priority order is respected.
            goods_to_try = getattr(agent, "preferred_goods", _TGOODS)
            for resource in goods_to_try:
                if resource not in _TGOODS:
                    continue
                want = agent.desired_purchase(resource)
                if want <= 0:
                    continue
                avail = self._merchant_surplus.get(resource, 0.0)
                if avail <= 0:
                    continue
                # Cap per merchant per resource per turn — prevents a single
                # merchant draining the entire surplus of a commodity.
                fill  = min(want, avail, config.MERCHANT_BUY_CAP_PER_RESOURCE)
                # Wholesale price: merchant pays MERCHANT_WHOLESALE_FACTOR × retail.
                # This represents bulk pre-contract buying from producers,
                # consistent with how desired_purchase() evaluated the spread.
                retail_price = self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))
                price        = retail_price * config.MERCHANT_WHOLESALE_FACTOR
                # Alcabala on the wholesale purchase; per-product rate if set (Feature 12.1)
                tax_rate = _alcabala_rate(agent, resource)
                cost     = fill * price * (1.0 + tax_rate)
                if agent.gold < cost:         # type: ignore
                    affordable = agent.gold / (price * (1.0 + tax_rate)) if price > 0 else 0
                    fill = max(0.0, affordable)
                    cost = fill * price * (1.0 + tax_rate)
                if fill < 0.5:
                    continue
                # Settle against real sell orders, cheapest first: the seller is
                # paid and gives up the goods. Import consignments are skipped.
                _sellers = dict(agent_by_id)
                _sellers.update(getattr(self, "_player_registry", {}))
                wanted, fill = fill, 0.0
                for _offer in sorted(
                    (o for o in self.sell_orders
                     if o.resource == resource and o.quantity > 0
                     and not getattr(o, "is_import", False)),
                    key=lambda o: o.ask_price,
                ):
                    _seller = _sellers.get(_offer.agent_id)
                    if _seller is None or _seller is agent:
                        continue
                    _inv = getattr(_seller, "inventory", {})
                    _qty = min(wanted - fill, _offer.quantity, _inv.get(resource, 0.0))
                    if _qty <= 0:
                        continue
                    _seller.gold    += _qty * price
                    _inv[resource]   = _inv.get(resource, 0.0) - _qty
                    _offer.quantity -= _qty
                    if hasattr(_seller, "revenue_this_turn"):
                        _seller.revenue_this_turn += _qty * price
                    if hasattr(_seller, "sold_last_turn"):
                        _seller.sold_last_turn[resource] = (
                            _seller.sold_last_turn.get(resource, 0.0) + _qty
                        )
                    fill += _qty
                    if fill >= wanted - 1e-9:
                        break
                if fill <= 0:
                    continue
                cost = fill * price * (1.0 + tax_rate)
                tax = fill * price * tax_rate
                agent.gold          -= cost                                        # type: ignore
                agent.cost_this_turn += cost                                       # type: ignore
                agent.inventory[resource] = agent.inventory.get(resource, 0.0) + fill  # type: ignore
                self._merchant_surplus[resource] = max(0.0, avail - fill)
                town.tax_collected += tax
                records.append(TradeRecord(
                    resource  = resource,
                    quantity  = fill,
                    price     = price,
                    tax_paid  = tax,
                    buyer     = agent.name,   # type: ignore
                    seller    = "MERCADO",
                    turn      = turn,
                ))

        self._update_prices(records, town, agents, consumer_demand, unmet_demand)

        # ── Universal price nudge (Phase A enhancement) ──────────────────────
        # Populate _all_demand and _all_filled from the consumer_demand and unmet data
        self._all_demand = dict(consumer_demand)
        for good, unmet in unmet_demand.items():
            filled = consumer_demand.get(good, 0.0) - unmet
            self._all_filled[good] = max(0.0, filled)
        # Households buying a good in place of a need's good sold out (needs.spill) are buyers of it too:
        # what they wanted and did not find raises its price.
        for good, want in (getattr(self, "_subst_want", None) or {}).items():
            self._all_demand[good] = self._all_demand.get(good, 0.0) + want
            self._all_filled[good] = self._all_filled.get(good, 0.0) + self._subst_got.get(good, 0.0)
        # Apply universal price nudge to all goods
        self._universal_price_nudge()

        # ── Stage 4: history + clean up ───────────────────────────────
        for resource in RESOURCES:
            self.price_history[resource].append(
                self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))
            )

        # Unsold consigned imports go to the consignee's stockroom, not to nowhere.
        for _o in self.sell_orders:
            if _o.is_import and _o.quantity > 0.01:
                _c = agent_by_id.get(_o.agent_id)
                if _c is not None and hasattr(_c, "inventory"):
                    _c.inventory[_o.resource] = _c.inventory.get(_o.resource, 0.0) + _o.quantity

        # What the plaza left unsold, for a buyer after the market this turn (the fleet's water, agua.aguada); gone
        # with the next clearing.
        self.unsold = [_o for _o in self.sell_orders if not _o.is_import and _o.quantity > 1e-9]
        self.fleet_trades = []      # the fleet's water bought from what is left (agua.aguada), for the guilds' settle
        self.sell_orders.clear()
        self.trade_log.extend(records)
        return records

    # ------------------------------------------------------------------
    # Stage 1 — raw material purchases (tiered alcabala)
    # ------------------------------------------------------------------

    def _queue_the_reserve(self, agents: list, town: "Town", turn: int) -> Dict[str, Dict[int, float]]:
        """The works' queue at the town's reserve (config.WORKS_QUEUE_ON). Stage 1 sells the
        countryside's units of a good to the houses in the roster's order, each all it wants. For a
        building material (config.MARKET_TIE_SHARE_GOODS) that some house wants for a works in the
        queue (purchase_lots) and the reserve cannot cover, each house's part is settled here
        beforehand (queue_share, as in stage 1.5; equal lots take turns at being first) and
        _fill_raw_buys sells it no more than that. {good: {id(house): units}}; a good not in it is
        sold as before."""
        from c1600.houses.merchant import Merchant as _MerchQueue
        out: Dict[str, Dict[int, float]] = {}
        for resource in config.MARKET_TIE_SHARE_GOODS:
            if resource not in TOWN_SUPPLIES:
                continue
            price = self._clamp_price(resource, self.last_price[resource])
            asks = []
            for agent in agents:
                if getattr(agent, "bankrupt", False) or isinstance(agent, _MerchQueue):
                    continue
                want = agent.desired_purchase(resource)
                if want <= 0:
                    continue
                cap = agent.input_bid_cap(resource) if hasattr(agent, "input_bid_cap") else None
                if cap is not None and price > cap:
                    continue
                lots = agent.purchase_lots(resource) if hasattr(agent, "purchase_lots") else []
                asks.append((agent, want, lots))
            if not any(lots for _a, _w, lots in asks):
                continue
            available = town.for_sale(resource) if hasattr(town, "for_sale") else town.endowment.get(resource, 0.0)
            k = int(turn or 0) % len(asks)
            asks = asks[k:] + asks[:k]
            fills, takes = queue_share([(w, lots) for _a, w, lots in asks], max(0.0, available))
            self._note_waits([(w, lots) for _a, w, lots in asks], takes)
            out[resource] = {id(a): f for (a, _w, _l), f in zip(asks, fills)}
        return out

    def _note_waits(self, asks: list, takes: List[List[float]]) -> None:
        """Keep the tags of the lots that waited their turn in this handing out (queue_waits), for
        whoever posted them to read after the clearing (queue_waited: a set, begun anew each clearing)."""
        if getattr(self, "queue_waited", None) is None:
            self.queue_waited = set()
        for (_w, lots), waited in zip(asks, queue_waits(asks, takes)):
            for lot, yes in zip(lots, waited):
                if yes and len(lot) > 3:
                    self.queue_waited.add(lot[3])

    def _fill_raw_buys(
        self,
        agent: object,
        town:  "Town",
        turn:  int,
    ) -> List[TradeRecord]:
        """
        Agent buys raw materials from Town's endowment.

        Tax rate depends on agent_type:
          farmer  → exempt (ALCABALA_EXEMPT_FIRST_SALE)
          foreign → ALCABALA_VIENTO
          resident → ALCABALA_ORDINARIA

        Merchants are excluded here — they are inter-city arbitrageurs whose
        job is to export surplus production, not drain the town's backstop
        endowment that local mills and weavers depend on.  Merchants access
        the open market exclusively through Stage 2.5 (post-consumer surplus).

        Of the royal depot's goods (config.TOWN_DEPOT_GOODS) only the
        countryside's units are sold here (Town.for_sale), paid to CAMPO: the
        units the treasury paid a house for (engine step 0b) are the Governor's,
        kept for his housing, and never sold to houses.
        """
        from c1600.houses.merchant import Merchant as _MerchStage1
        if isinstance(agent, _MerchStage1):
            return []
        records: List[TradeRecord] = []

        for resource in TOWN_SUPPLIES:
            want = agent.desired_purchase(resource)  # type: ignore
            _allot = (getattr(self, "_reserve_allot", None) or {}).get(resource)
            if _allot is not None:                   # short, and wanted for works in the queue (_queue_the_reserve)
                want = min(want, _allot.get(id(agent), 0.0))
            if want <= 0:
                continue

            available = town.for_sale(resource) if hasattr(town, "for_sale") else town.endowment.get(resource, 0.0)
            qty       = min(want, available)
            if qty <= 0:
                continue

            # Per-product arancel (Feature 12.1): rate may differ per good
            tax_rate = _alcabala_rate(agent, resource)
            price = self._clamp_price(resource, self.last_price[resource])
            _cap = agent.input_bid_cap(resource) if hasattr(agent, "input_bid_cap") else None
            if _cap is not None and price > _cap:
                continue          # dearer than this house's order allows
            cost  = qty * price
            tax   = cost * tax_rate
            total = cost + tax

            if agent.gold < total:  # type: ignore
                max_qty = agent.gold / (price * (1.0 + tax_rate)) if price > 0 else 0
                qty     = min(qty, math.floor(max_qty))
                if qty <= 0:
                    continue
                cost  = qty * price
                tax   = cost * tax_rate

            agent.gold                  -= (cost + tax)  # type: ignore
            # The countryside sold what it put in the reserve; what the treasury paid
            # for is the Crown's sale (Town.sell_reserve: to the treasury at step 10b).
            ledger.outside(ledger.CAMPO, -town.sell_reserve(resource, qty, price), "reserve stock bought by houses")
            agent.inventory[resource]    = (             # type: ignore
                agent.inventory.get(resource, 0.0) + qty # type: ignore
            )
            town.endowment[resource]    -= qty
            town.tax_collected          += tax

            # Record in sold_last_turn for the town-side seller signal
            if hasattr(agent, "sold_last_turn"):
                agent.sold_last_turn[resource] = (        # type: ignore
                    agent.sold_last_turn.get(resource, 0.0) + qty  # type: ignore
                )

            records.append(TradeRecord(
                turn     = turn,
                resource = resource,
                buyer    = agent.name,   # type: ignore
                seller   = "TOWN",
                quantity = qty,
                price    = price,
                tax_paid = tax,
            ))

        return records

    # ------------------------------------------------------------------
    # Stage 1.5 — raw material agent-to-agent trades
    # ------------------------------------------------------------------

    def _fill_raw_agent_trades(
        self,
        agents:      list,
        agent_by_id: dict,
        town:        "Town",
        turn:        int,
    ) -> List[TradeRecord]:
        """
        Bilateral order matching for Stage 1.5 — the "Mercado Mayor" (wholesale).

        Processors posted BuyOrders before this call (via agent.post_buy_orders).
        Player persistent BuyOrders are already in self.buy_orders.
        Sellers posted sell orders in decide_selling().

        Matching algorithm (price-priority, Virtonomics-style):
          For each raw/intermediate good:
            1. Sort sell orders by ask_price ASC  (cheapest seller first)
            2. Sort buy  orders by max_price DESC (highest bidder first)
            3. Match overlapping pairs: trade at the seller's ask_price
               if ask_price <= buyer.max_price
            4. Continue until one side is exhausted or no price overlap

        Buyer is a BuyOrder → holds buyer_id.  We resolve the live agent (or
        player) via buyer_id to settle gold/inventory.

        Tax: seller's alcabala rate applies (farmers exempt on first sale).
        Partial orders preserved for Stage 1 (town endowment backstop).
        """
        records:   List[TradeRecord] = []
        raw_goods: tuple             = tuple(TOWN_SUPPLIES)

        # Build a combined agent+player lookup: id → object with gold/inventory
        # Used for BOTH buyer and seller settlement — players can be on either side.
        participant_registry: dict = dict(agent_by_id)
        # Player objects injected at market.clear() time (see self._player_registry)
        participant_registry.update(getattr(self, "_player_registry", {}))
        buyer_registry = participant_registry   # alias for readability

        for resource in raw_goods:
            # ── Collect asks (sell side) ──────────────────────────────────
            offers = sorted(
                (o for o in self.sell_orders if o.resource == resource and o.quantity > 0
                 and not o.households_only),            # the fleet's wheat for the households (trigo.py)
                key=lambda o: o.ask_price,
            )
            if not offers:
                continue

            # ── Collect bids (buy side) from order book ───────────────────
            # Filter to this resource, positive remaining, not from a Merchant
            # (merchants source from Stage 2.5 surplus only).
            from c1600.houses.merchant import Merchant as _MerchStage15
            active_bids = rotate_ties([
                    bid for bid in self.buy_orders
                    if bid.good == resource
                    and bid.remaining > 0
                    and bid.buyer_id not in {
                        a.id for a in agents if isinstance(a, _MerchStage15)
                    }
                ], getattr(self, "turn", 0))   # highest bid first; equal bids take turns
            if not active_bids:
                continue

            for offer in offers:
                if not active_bids:
                    break

                # Look up seller in agents + player registry
                seller = participant_registry.get(offer.agent_id)
                # A foreign shipper's cargo (the fleet's wheat, trigo.py) sells to the works too: paid as
                # in Stage 2, the customs to the Crown and the rest out of the city (E80).
                foreign = seller is None and offer.is_import and offer.agent_id == -1 and offer.to_works
                if seller is None and not foreign:
                    continue

                remaining_offer = offer.quantity
                price    = self._clamp_price(resource, offer.ask_price)
                tax_rate = _no_house_rate(resource) if foreign else _alcabala_rate(seller, resource)
                tie_price, tie_offer, tie_total = None, 0.0, 0.0
                tie_queue: Optional[dict] = None       # id(bid) -> (units, takes by lot): the works' queue

                for bid in list(active_bids):
                    if remaining_offer <= 0:
                        break
                    if bid.remaining <= 0:
                        active_bids.remove(bid)
                        continue
                    # Price overlap check: buyer won't pay above their max
                    if price > bid.max_price:
                        break   # bids are sorted desc; no cheaper ask possible

                    buyer_obj = buyer_registry.get(bid.buyer_id)
                    if buyer_obj is None:
                        active_bids.remove(bid)
                        continue

                    # Building materials (config.MARKET_TIE_SHARE_GOODS): equal bids share an
                    # offer too small for all of them in proportion to what each asks
                    # (tie_share). A work takes them unit by unit; a production input is
                    # worked in whole batches, so there the rotating first bidder fills whole.
                    if bid.max_price != tie_price and resource in config.MARKET_TIE_SHARE_GOODS:
                        tie_price, tie_offer = bid.max_price, remaining_offer
                        tie_total = sum(b.remaining for b in active_bids if b.max_price == tie_price)
                        # Where an equal bid carries lots (a house's open works, config.WORKS_QUEUE_ON),
                        # those are served in the queue's order, not in proportion (queue_share).
                        tied = [b for b in active_bids if b.max_price == tie_price and b.remaining > 0]
                        tie_queue = None
                        if any(b.lots for b in tied):
                            q_asks = [(b.remaining, [list(lot) for lot in (b.lots or [])]) for b in tied]
                            q_fills, q_takes = queue_share(q_asks, tie_offer)
                            self._note_waits(q_asks, q_takes)
                            tie_queue = {id(b): (f, t) for b, f, t in zip(tied, q_fills, q_takes)}
                    fill_qty = min(bid.remaining, remaining_offer)
                    planned, takes = None, None
                    if tie_queue is not None and resource in config.MARKET_TIE_SHARE_GOODS:
                        planned, takes = tie_queue.get(id(bid), (0.0, None))
                        fill_qty = min(fill_qty, planned)
                    elif resource in config.MARKET_TIE_SHARE_GOODS:
                        fill_qty = min(fill_qty, tie_share(bid.remaining, tie_offer, tie_total))
                    if fill_qty <= 0:
                        continue
                    cost     = fill_qty * price
                    tax      = cost * tax_rate
                    total    = cost + tax

                    # Affordability check
                    buyer_gold = getattr(buyer_obj, "gold", 0.0)
                    if buyer_gold < total:
                        max_qty  = buyer_gold / (price * (1.0 + tax_rate)) if price > 0 else 0
                        fill_qty = min(fill_qty, math.floor(max_qty))
                        if fill_qty <= 0:
                            active_bids.remove(bid)
                            continue
                        cost  = fill_qty * price
                        tax   = cost * tax_rate

                    # ── Settle ───────────────────────────────────────────
                    buyer_obj.gold                 -= (cost + tax)
                    inv = getattr(buyer_obj, "inventory", None)
                    if inv is not None:
                        inv[resource] = inv.get(resource, 0.0) + fill_qty

                    if foreign:
                        customs = cost * offer.tariff_rate / (1.0 + offer.tariff_rate) if offer.tariff_rate > 0 else 0.0
                        if customs > 0:
                            self.tariff_revenue[resource] = self.tariff_revenue.get(resource, 0.0) + customs
                        ledger.outside(ledger.EXTERIOR, -(cost - customs), "imports sold by foreign merchants")
                    else:
                        seller.gold                    += cost   # buyer pays the alcabala, once
                        s_inv = getattr(seller, "inventory", {})
                        s_inv[resource]                 = max(
                            0.0,
                            s_inv.get(resource, 0.0) - fill_qty,
                        )
                        # revenue_this_turn only exists on Agent subclasses
                        if hasattr(seller, "revenue_this_turn"):
                            seller.revenue_this_turn   += cost
                        if hasattr(seller, "sold_last_turn"):
                            seller.sold_last_turn[resource] = (
                                seller.sold_last_turn.get(resource, 0.0) + fill_qty
                            )
                    town.tax_collected             += tax

                    if takes is not None and planned and fill_qty < planned:      # the buyer's cash cut it short
                        takes = [t * fill_qty / planned for t in takes]
                    bid.record_fill(fill_qty, takes)
                    remaining_offer -= fill_qty

                    records.append(TradeRecord(
                        turn     = turn,
                        resource = resource,
                        buyer    = bid.buyer_name,
                        seller   = "IMPORT" if foreign else seller.name,
                        quantity = fill_qty,
                        price    = price,
                        tax_paid = tax,
                    ))
                    self.last_price[resource] = price

                offer.quantity = remaining_offer

        # Preserve partial sell orders for Stage 2 consumer demand.
        self.sell_orders = [
            o for o in self.sell_orders
            if not (o.resource in raw_goods and o.quantity <= 0)
        ]

        return records

    # ------------------------------------------------------------------
    # Stage 2 — consumer demand fill + sold_last_turn population
    # ------------------------------------------------------------------

    @staticmethod
    def offer_quality(offer: object, agent_by_id: Dict[int, object]) -> int:
        """Quality (1-5) of what an offer sells: the skill level of the seller's building that makes it.
        Imports and anything not made by the seller count as SKILL_START. Always SKILL_START when skills are off."""
        base = int(round(config.SKILL_START))
        if not config.SKILLS_ENABLED or getattr(offer, "is_import", False):
            return base
        seller = agent_by_id.get(getattr(offer, "agent_id", None))
        for b in getattr(seller, "buildings", None) or []:
            ch = getattr(b, "chain", None)
            made = {"farm": getattr(ch, "raw", None), "mill": getattr(ch, "intermediate", None),
                    "workshop": getattr(ch, "finished", None)}.get(getattr(b, "building_type", ""))
            if made == offer.resource and hasattr(b, "skill_level"):
                return b.skill_level()
        return base

    @staticmethod
    def quality_factor(quality: int) -> float:
        """What a price is divided by in the buyers' eyes: 1.0 at SKILL_START, more for better goods."""
        return max(config.QUALITY_FACTOR_FLOOR, 1.0 + config.QUALITY_PREMIUM * (quality - config.SKILL_START))

    def _fill_consumer_demand(
        self,
        consumer_demand: Dict[str, float],
        agent_by_id:     Dict[int, object],
        town:            "Town",
        turn:            int,
    ) -> tuple:
        records: List[TradeRecord] = []
        unmet:   Dict[str, float]  = {}

        # ── Each class buys from its own purse (ruling E39) ───────────────
        # The poor, the middle and the high each buy their part of each good (town.class_parts)
        # with their own gold (town.strata_gold), staples first. Where several classes want one
        # good, each offer is shared among them by what each still wants, and each takes only
        # what its purse can pay for. A town without classes (a test's stand-in) is one buyer
        # with the whole budget, as before 2026-12-09.
        classes = list(getattr(town, "strata_gold", None) or {})
        if classes and hasattr(town, "class_parts") and config.CLASS_PURSES:
            purse = {c: max(0.0, float(town.strata_gold[c])) for c in classes}
            parts = town.class_parts(consumer_demand)
        else:
            classes = ["town"]
            purse = {"town": float(town.consumer_budget)}
            parts = {"town": dict(consumer_demand)}
        # One pooled buyer keeps the rule before 2026-12-09: no budget at all is no stop (it made money
        # from nothing; turn 1 has its seed gold). A class with no gold buys nothing.
        unlimited = classes == ["town"] and sum(purse.values()) <= 0
        spent = {c: 0.0 for c in classes}
        bought = {c: {} for c in classes}             # what each class bought of each good, for itself
        vol: Dict[str, float] = {}                    # bought this turn, per good (both the good's buyers and a substitute's)
        pxv: Dict[str, float] = {}

        _registry = dict(agent_by_id)
        _registry.update(getattr(self, "_player_registry", {}))

        def left(c: str) -> float:
            return float("inf") if unlimited else purse[c] - spent[c]

        def share(qty: float, want: Dict[str, float], price: float) -> Dict[str, float]:
            """Split qty units at `price` among the classes by what each still wants, each held to
            what its purse can pay; what one cannot take goes to the others."""
            got = {c: 0.0 for c in want}
            if len(want) == 1:                          # one buyer: the arithmetic of the pooled purse, exactly
                c = next(iter(want))
                take = min(qty, want[c])
                if price > 0 and not unlimited:
                    take = min(take, (purse[c] - spent[c]) / price)
                got[c] = max(0.0, take)
                return got
            for _round in range(len(want) + 1):
                live = {c: want[c] - got[c] for c in want
                        if want[c] - got[c] > 1e-9 and (price <= 0 or left(c) - got[c] * price > 1e-9)}
                q = qty - sum(got.values())
                if q <= 1e-9 or not live:
                    break
                tot = sum(live.values())
                for c, w in live.items():
                    take = min(w, q * w / tot)
                    if price > 0:
                        take = min(take, (left(c) - got[c] * price) / price)
                    got[c] += max(0.0, take)
            return got

        def fill(resource: str, want: Dict[str, float], curve_qty: float = 0.0, curve_done: float = 0.0) -> Dict[str, float]:
            """Buy what each class wants of `resource` from the cheapest offers for their quality,
            then the town's reserve. Returns what each class still wants. Called once for each
            good's own buyers and again for a class buying it in place of a need's good sold out (needs.spill).
            Buyers who come back to a good walk on along the demand curve its own buyers walked:
            curve_qty is the whole demand the curve is drawn for, curve_done what was bought along it before."""
            want = {c: q for c, q in want.items() if q > 0}
            demand_qty = sum(want.values())
            if demand_qty <= 0:
                return {}
            curve_qty = curve_qty or demand_qty
            got_all = {c: 0.0 for c in want}
            # Buyers rank offers by price for the quality: a better good may ask more and still be taken first.
            _qf = {id(o): self.quality_factor(self.offer_quality(o, _registry))
                   for o in self.sell_orders if o.resource == resource}
            offers = sorted(
                (o for o in self.sell_orders if o.resource == resource and o.quantity > 1e-9),
                key=lambda o: o.ask_price / _qf[id(o)],
            )
            if getattr(self, "abasto", None) is not None:    # a staple under contract: the obligado first among equals
                offers = self.abasto.offers(resource, offers, _registry, key=lambda o: o.ask_price / _qf[id(o)])
            volume_sum  = 0.0
            price_x_vol = 0.0
            # A gremio's members share the city's buying while they keep the floor.
            _gremios = getattr(self, "gremios", None)
            # They share what the classes can pay for, not what they would want with full purses.
            _p0 = self._clamp_price(resource, offers[0].ask_price) if offers else 0.0
            _can = sum(min(q, left(c) / _p0) if _p0 > 0 else q for c, q in want.items())
            _caps = _gremios.shares(resource, offers, _can, agent_by_id) if _gremios is not None else {}

            for offer in offers:
                rest = {c: want[c] - got_all[c] for c in want}
                remaining = sum(rest.values())
                if remaining <= 0:
                    break
                if not any(rest[c] > 0 and left(c) > 0 for c in rest):
                    break                               # every class that still wants it has spent its purse

                fill_qty = min(offer.quantity, remaining, _caps.get(id(offer), offer.quantity))
                if config.DEMAND_AT_OFFER_PRICE:
                    # The city walks down its demand curve: at this offer's price it wants
                    # D(price) in all, and has already bought volume_sum from cheaper sellers.
                    _ref = getattr(self, "_demand_ref", {}).get(resource) or BASE_PRICES.get(resource, 0.0)
                    _ask = self._clamp_price(resource, offer.ask_price) / _qf[id(offer)]
                    if _ref > 0 and _ask > 0:
                        _e = config.OFFER_ELASTICITY.get(resource, config.DEMAND_ELASTICITY_DEFAULT) \
                            * config.DEMAND_OFFER_ELASTICITY_MULT
                        _wanted = curve_qty * (_ask / _ref) ** _e
                        if _wanted - curve_done - volume_sum <= 0:
                            break                       # every later offer is dearer still
                        fill_qty = min(fill_qty, _wanted - curve_done - volume_sum)
                if fill_qty <= 0 and id(offer) in _caps:
                    continue

                price = self._clamp_price(resource, offer.ask_price)
                took = share(fill_qty, rest, price)     # each class within its purse
                fill_qty = sum(took.values())
                if fill_qty <= 0:
                    break

                revenue  = fill_qty * price
                _paid_to = getattr(offer, "paid_to", None)
                seller   = None if _paid_to else _registry.get(offer.agent_id)

                # Alcabala on the sale — per-product rate first, then agent type (Feature 12.1)
                tax_rate = _alcabala_rate(seller, resource) if seller is not None else _no_house_rate(resource)
                tax      = 0.0 if (_paid_to or not _water.taxed(offer.resource)) else revenue * tax_rate   # water is untaxed (agua.taxed, E50)

                # Import cargo: the Crown's customs share is inside the price.
                customs = 0.0
                if offer.is_import and offer.tariff_rate > 0:
                    customs = fill_qty * price * offer.tariff_rate / (
                        1.0 + offer.tariff_rate
                    )
                    self.tariff_revenue[resource] = (
                        self.tariff_revenue.get(resource, 0.0) + customs
                    )

                if seller is not None:
                    seller.gold             += revenue - tax - customs  # type: ignore
                    # Consigned import cargo is in the order, not in the stockroom.
                    if not offer.is_import:
                        s_inv = getattr(seller, "inventory", {})
                        s_inv[resource]          = max(
                            0.0,
                            s_inv.get(resource, 0.0) - fill_qty,
                        )
                    if hasattr(seller, "revenue_this_turn"):
                        seller.revenue_this_turn += revenue   # type: ignore

                    # ── Populate sold_last_turn ────────────────────────
                    if hasattr(seller, "sold_last_turn"):
                        seller.sold_last_turn[resource] = (   # type: ignore
                            seller.sold_last_turn.get(resource, 0.0) + fill_qty  # type: ignore
                        )
                elif _paid_to == "campo":
                    # Sold by the Indian towns (encomienda.sell_surplus, E80): encomienda.towns_paid says where it goes.
                    from c1600.systems import encomienda as _encomienda
                    _encomienda.towns_paid(revenue)
                elif _paid_to:
                    # Sold by people of the city on no house's books (agua.py): their pay goes to their stratum.
                    ledger.household(_paid_to, revenue, "water-carriers")
                    if getattr(self, "agua", None) is not None:
                        self.agua.carriers_sold(fill_qty, revenue)
                else:
                    # seller is None → import order (foreign merchant).
                    # A foreign merchant sold it: the rest of the price leaves the city.
                    ledger.outside(ledger.EXTERIOR, -(revenue - tax - customs), "imports sold by foreign merchants")

                offer.quantity     -= fill_qty
                town.tax_collected += tax
                volume_sum         += fill_qty
                price_x_vol        += fill_qty * price
                for c, q in took.items():
                    got_all[c] += q
                    spent[c]   += q * price

                records.append(TradeRecord(
                    turn     = turn,
                    resource = resource,
                    buyer    = "TOWN",
                    # Tag import orders as "IMPORT" regardless of whether a real
                    # consignee agent was found — this ensures the JS can distinguish
                    # locally-produced goods from chartered/abstract imports.
                    seller   = "IMPORT" if offer.is_import else (seller.name if seller else ("PUEBLOS" if _paid_to == "campo" else "AGUADORES" if _paid_to else "UNKNOWN")),  # type: ignore
                    quantity = fill_qty,
                    price    = price,
                    tax_paid = tax,
                ))

            # ── Endowment fallback for raw / intermediate food goods ───────────
            # What sellers did not cover of a good in TOWN_SUPPLIES is drawn from the town's
            # reserve (the subsistence and informal economy), bought by the classes from their
            # purses like any other good.
            rest = {c: want[c] - got_all[c] for c in want}
            if sum(rest.values()) > 0 and resource in TOWN_SUPPLIES:
                avail   = town.endowment.get(resource, 0.0)
                draw    = min(sum(rest.values()), town.for_sale(resource) if hasattr(town, "for_sale") else avail)
                # The reserve sells at the good's price so far this turn, else last turn's.
                _so_far = (pxv.get(resource, 0.0) + price_x_vol) / (vol.get(resource, 0.0) + volume_sum) \
                    if vol.get(resource, 0.0) + volume_sum > 0 else self.last_price.get(resource, BASE_PRICES.get(resource, 0.0))
                price_e = self._clamp_price(resource, _so_far)
                _tasa_e = (getattr(self, "tasas", None) or {}).get(resource)
                if _tasa_e is not None and getattr(config, "FIEL_ON", False) and getattr(config, "FIEL_RESERVE_AT_TASA", False):
                    price_e = min(price_e, float(_tasa_e))     # the tasa is law for the reserve too: an overcharge does not lift it (fiel.py, E54)
                took = share(draw, rest, price_e) if draw > 0 else {}
                draw = sum(took.values())
                if draw > 0:
                    campo_e = town.sell_reserve(resource, draw, price_e)   # the treasury's units: the Crown's sale
                    town.endowment[resource] = avail - draw
                    # No tax on subsistence endowment draw (informal economy)
                    volume_sum  += draw
                    price_x_vol += draw * price_e
                    for c, q in took.items():
                        got_all[c] += q
                        spent[c]   += q * price_e
                    ledger.outside(ledger.CAMPO, -campo_e, "reserve stock bought by households")
                    records.append(TradeRecord(
                        turn     = turn,
                        resource = resource,
                        buyer    = "TOWN",
                        seller   = "ENDOWMENT",
                        quantity = draw,
                        price    = price_e,
                        tax_paid = 0.0,
                    ))

            if volume_sum > 0:
                vol[resource] = vol.get(resource, 0.0) + volume_sum
                pxv[resource] = pxv.get(resource, 0.0) + price_x_vol
                self.last_price[resource] = pxv[resource] / vol[resource]
            return {c: max(0.0, want[c] - got_all[c]) for c in want}

        # ── Each good, in the order of the demand (staples first) ─────────
        substituted: Dict[str, Dict[str, float]] = {c: {} for c in classes}
        subst_want: Dict[str, float] = {}    # households buying a good in place of one sold out: wanted ...
        subst_got:  Dict[str, float] = {}    # ... and got (they move its price, see clear())
        rem_all: Dict[str, Dict[str, float]] = {}     # what each class still wants of each good (E40)
        for resource in list(consumer_demand):
            demand_qty = consumer_demand[resource]
            want = {c: parts[c].get(resource, 0.0) for c in classes}
            rem = fill(resource, want)
            for c, q in want.items():
                if q > 0:
                    bought[c][resource] = bought[c].get(resource, 0.0) + q - rem.get(c, 0.0)
            remaining = {c: rem.get(c, 0.0) for c in classes}
            rem_all[resource] = remaining
            unmet[resource] = sum(remaining.values()) + max(0.0, demand_qty - sum(want.values()))

        # ── Needs (E40): what a class could not get of a need's goods, it asks of the others ──
        # Once every good has served its buyers, a class that still has money turns part of the
        # value it went short of, in goods that are sold out, to the goods of that need still on
        # sale (needs.spill). The good it went short of keeps its unmet demand (the houses' signal);
        # what stood in for it is counted once, as a substitute (town.substituted), not as bought.
        _np_all = getattr(town, "needs_parts", None) if classes != ["town"] else None
        from c1600.systems import needs as _needs
        _on_sale = {g for g in {o.resource for o in self.sell_orders if o.quantity > 1e-9}}
        _on_sale |= {g for g in TOWN_SUPPLIES if (town.for_sale(g) if hasattr(town, "for_sale") else town.endowment.get(g, 0.0)) > 1e-9}
        # sold out: asked for, not all got, and none left on sale. Availability reads this, so a
        # good a class could not pay for is not taken for one it could not get.
        self.needs_short = {g: q for g, q in unmet.items() if q > 1e-9 and g not in _on_sale}
        for n in (config.NEEDS if _np_all else ()):
            for c in classes:
                if left(c) <= 1e-6:
                    continue                            # a spent purse asks for nothing more
                short, extras = _needs.spill(_np_all.get(c, {}).get(n, {}), parts[c],
                                             {g: r.get(c, 0.0) for g, r in rem_all.items()}, _on_sale)
                for g, extra in extras.items():
                    got = extra - fill(g, {c: extra}).get(c, 0.0)
                    subst_want[g] = subst_want.get(g, 0.0) + extra
                    subst_got[g] = subst_got.get(g, 0.0) + got
                    for gs, units in _needs.stood_in(short, g, got).items():
                        substituted[c][gs] = substituted[c].get(gs, 0.0) + units

        town.substituted = {g: round(sum(substituted[c].get(g, 0.0) for c in classes), 2)
                            for g in {g for c in classes for g in substituted[c]}}
        town.substituted = {g: q for g, q in town.substituted.items() if q > 0}
        if classes != ["town"]:
            town.class_bought = bought
            town.class_substituted = substituted
        self._subst_want, self._subst_got = subst_want, subst_got

        # ── Each class pays from its own purse ────────────────────────────
        if classes == ["town"]:
            town.deduct_consumer_spend(spent["town"])
        else:
            town.strata_spent_this_turn = {c: 0.0 for c in town.strata_gold}
            for c in classes:                           # spent never passes the purse (share), so nothing is refunded
                town.strata_gold[c] -= spent[c]
                town.strata_spent_this_turn[c] = spent[c]

        return records, unmet

    # ------------------------------------------------------------------
    # Stage 3 — price nudge for untouched resources
    # ------------------------------------------------------------------

    def _update_prices(
        self,
        records:         List[TradeRecord],
        town:            "Town",
        agents:          list,
        consumer_demand: Dict[str, float],
        unmet_demand:    Dict[str, float],
    ) -> None:
        traded = {r.resource for r in records}

        for resource in RESOURCES:
            if resource in traded:
                continue

            if resource in RAW_MATERIALS:
                town_supply  = town.endowment.get(resource, 0.0)
                agent_held   = sum(
                    getattr(a, "inventory", {}).get(resource, 0.0)
                    for a in agents if not getattr(a, "bankrupt", False)
                )
                supply = town_supply + agent_held * 0.3
                # Exclude Merchants from raw-material demand aggregation.
                # Merchants express demand for goods not produced locally
                # (sugar, silver, cacao, etc.) — including their demand here
                # would drive phantom price inflation for goods with no supply.
                # Merchant buying power is captured in Stage 2.5 instead.
                from c1600.houses.merchant import Merchant as _M_price
                demand = sum(
                    agent.desired_purchase(resource)  # type: ignore
                    for agent in agents
                    if not getattr(agent, "bankrupt", False)
                    and not isinstance(agent, _M_price)
                )
            else:
                supply = sum(
                    o.quantity for o in self.sell_orders
                    if o.resource == resource
                )
                demand = consumer_demand.get(resource, 0.0)

            self._nudge_price(resource, supply, demand)

        # ── Thread cost-pass-through ───────────────────────────────────
        # Thread is produced and consumed internally by weavers — it never
        # enters the open market, so supply=0, demand=0, nudge=0 above, and
        # thread stays at base 8.00 PoE forever regardless of raw_cotton costs.
        # Fix: drift thread price toward the implied spinning cost so that
        # weavers' pricing logic reflects actual input costs over time.
        #   implied_thread = BASE_THREAD × (raw_cotton_price / BASE_COTTON)
        if "thread" not in traded:
            raw_cotton_p = self.last_price.get("raw_cotton",
                                               BASE_PRICES.get("raw_cotton", 2.0))
            base_rc  = BASE_PRICES.get("raw_cotton", 2.0)
            base_thr = BASE_PRICES.get("thread", 8.0)
            if base_rc > 0:
                cost_ratio   = raw_cotton_p / base_rc          # e.g. 1.20 if cotton at 2.40
                target_price = base_thr * cost_ratio            # e.g. 9.60
                current      = self.last_price.get("thread", base_thr)
                # Drift 15% toward target each turn (smooth, not instant)
                new_price = current + (target_price - current) * 0.15
                self.last_price["thread"] = self._clamp_price("thread", new_price)

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------

    def price_snapshot(self) -> Dict[str, float]:
        return {
            r: round(self.last_price.get(r, BASE_PRICES.get(r, 0.0)), 2)
            for r in RESOURCES
            if r != "water" or config.WATER_ON         # agua.py: no water in a world without it
        }

    def recent_avg_price(self, resource: str, window: int = 5) -> float:
        hist = self.price_history.get(resource, [])
        if not hist:
            return BASE_PRICES.get(resource, 0.0)
        recent = hist[-window:]
        return sum(recent) / len(recent)

    def volume_this_turn(self, resource: str) -> float:
        return sum(
            r.quantity
            for r in self.trade_log
            if r.turn == self.turn and r.resource == resource
        )

    def __repr__(self) -> str:
        prices = "  ".join(
            f"{r}={self.last_price.get(r, 0):.2f}"
            for r in RESOURCES
        )
        return f"Market(turn={self.turn}, {prices})"
