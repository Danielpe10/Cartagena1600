# -*- coding: utf-8 -*-
"""
c1600/houses/base.py  --  Cartagena | Agent Base Class
=========================================================
Abstract base class for all economic actors.

Phase 2 additions vs Phase 1:
  - sold_last_turn    : filled by Market.clear() — "did my goods clear?"
  - tax_compliance    : 0-1 float, used in Phase 3 smuggling
  - agent_type        : string tag for tiered alcabala in Market
  - _hold_turns       : per-resource counter for farmer storage logic
"""

from __future__ import annotations

from typing import Dict, List

from c1600.sim import config
from c1600.sim import ledger
from c1600.sim.resources import RESOURCES, BASE_PRICES, RESOURCE_DECAY_RATES, RESOURCE_STORAGE_VALUE_RATE


class Agent:
    """Base class for all autonomous economic actors."""

    _id_counter: int = 0

    def __init__(self, profile: object, starting_gold: float) -> None:
        Agent._id_counter += 1
        self.id:      int   = Agent._id_counter
        self.profile        = profile
        self.name:    str   = profile.name           # type: ignore[attr-defined]
        self.gold:    float = starting_gold
        self.bankrupt: bool = False

        # Reform B1: track peak workforce for proportional re-entry
        self._peak_workers:       int = 0
        self._last_recovery_turn: int = -999   # cooldown sentinel

        # ── Classification ─────────────────────────────────────────────
        # Used by Market to apply the correct alcabala tier.
        # Subclasses set this in their __init__.
        # "resident"  → ALCABALA_ORDINARIA
        # "foreign"   → ALCABALA_VIENTO
        # "farmer"    → exempt on first sale (ALCABALA_EXEMPT_FIRST_SALE)
        self.agent_type: str = "resident"

        # ── Inventory ─────────────────────────────────────────────────
        self.inventory: Dict[str, float] = {r: 0.0 for r in RESOURCES}

        # Per-resource hold counter: how many turns has this good sat
        # unsold? Used by CottonFarmer to decide when to force-sell.
        self._hold_turns: Dict[str, int] = {r: 0 for r in RESOURCES}

        # ── Labour ────────────────────────────────────────────────────
        self.workers: int = 0

        # ── Pricing ───────────────────────────────────────────────────
        self.ask_prices: Dict[str, float] = {
            good: BASE_PRICES[good]
            for good in BASE_PRICES
            if good != "water" or config.WATER_ON      # agua.py: no water in a world without it
        }

        # ── Turn accounting ───────────────────────────────────────────
        self.revenue_this_turn:    float            = 0.0
        self.cost_this_turn:       float            = 0.0
        self.production_this_turn: Dict[str, float] = {}

        # Phase 2: what the Market actually cleared for this agent
        # last turn. Keys are resource names, values are units sold.
        # Filled by Market._fill_consumer_demand() each turn.
        # Zero-initialised — not "nothing sold yet" but "no data yet".
        self.sold_last_turn: Dict[str, float] = {}

        # Phase 3: compliance score (0 = always evades, 1 = fully compliant)
        # Starts fully compliant; adjusted by Governor pressure / incentives.
        self.tax_compliance: float = 1.0

        # ── History ───────────────────────────────────────────────────
        self.gold_history:    List[float] = [starting_gold]
        self.revenue_history: List[float] = []
        self.worker_history:  List[int]   = []

        # Last-turn revenue/cost saved before reset (for snapshot / HTML charts)
        self._last_revenue: float = 0.0
        self._last_cost:    float = 0.0

        # ── Short-term memory (LLM context, Phase 4) ──────────────────
        self.short_term_memory: List[str] = []

    # ------------------------------------------------------------------
    # Market interface
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        """
        Units of `resource` this agent wants to buy this turn.
        Base returns 0. Subclasses override for consumed resources.
        Must return 0.0 when self.bankrupt is True.
        """
        return 0.0

    def input_bid_cap(self, resource: str):
        """Most this house will pay per unit of an input, or None for no cap
        beyond the market ceiling. Set through a building's input order."""
        caps = [o.get("max_price") for b in getattr(self, "buildings", [])
                for g, o in getattr(b, "player_input_orders", {}).items()
                if g == resource and o.get("max_price")]
        return min(caps) if caps else None

    def input_first(self, resource: str) -> float:
        """Units of its bid for `resource` that are served before the equal bids (config.INPUT_BID_FIRST):
        none, for a house with no works that burn it (Casa.input_first)."""
        return 0.0

    def post_buy_orders(self, market: object) -> None:
        """
        Advertise this agent's input needs as BuyOrders in the market
        order book, making industrial demand visible to all participants
        (including player entrepreneurs choosing what to produce).

        Called at the start of Stage 1.5 before bilateral matching.
        Agent buy orders are single-turn (is_persistent=False).

        Max price = price ceiling for the good — agents will pay up to
        the ceiling to secure production inputs; the trade executes at the
        seller's (lower) ask price, not the bid ceiling.

        Subclasses with unusual purchase logic can override this method.
        Merchants skip this (they source from Stage 2.5 surplus, not Stage 1.5).
        """
        if self.bankrupt:
            return
        # Collect all goods this agent needs (desired_purchase > 0)
        # by checking each resource it might consume.  The base agent
        # has no consumed resources; building subclasses (Mill, Workshop…)
        # override desired_purchase() and will return > 0 for their inputs.
        from c1600.sim.resources import RESOURCES, BASE_PRICES
        for resource in RESOURCES:
            qty = self.desired_purchase(resource)
            if qty <= 0:
                continue
            # Max price: absolute ceiling for this good (won't overpay)
            ceil_mult  = getattr(market, "_PRICE_CEIL_MULT", {}).get(resource, 3.0)
            base_p     = BASE_PRICES.get(resource, 1.0)
            max_price  = base_p * ceil_mult
            _cap = self.input_bid_cap(resource)
            if _cap is not None:
                max_price = min(max_price, _cap)
            # A maker's input for this turn's run is served before the equal bids (config.INPUT_BID_FIRST).
            _first = (self.input_first(resource)
                      if config.INPUT_BID_FIRST and resource in config.MARKET_TIE_SHARE_GOODS else 0.0)
            market.post_buy_order(     # type: ignore[attr-defined]
                buyer_id      = self.id,
                buyer_name    = self.name,
                good          = resource,
                quantity      = qty,
                max_price     = max_price,
                is_persistent = False,
                **({"first": _first} if _first > 0 else {}),
            )

    # ------------------------------------------------------------------
    # Storage decay & overhead  (called by engine each turn)
    # ------------------------------------------------------------------

    def apply_storage_decay(self) -> float:
        """
        Apply per-turn spoilage/deterioration to all held inventory.

        Decay rate comes from RESOURCE_DECAY_RATES (resources.py).
        Goods inside a Bodega decay at a separate discounted rate — this
        method handles ONLY open-air agent inventory.

        Returns total value lost to decay this turn (for diagnostics).
        Called by engine BEFORE agents make decisions so they observe
        already-decayed stock when planning harvests and purchases.
        """
        if not config.STORAGE_DECAY_ENABLED or self.bankrupt:
            return 0.0

        value_lost = 0.0
        for resource, qty in list(self.inventory.items()):
            if qty <= 0:
                continue
            decay_rate = RESOURCE_DECAY_RATES.get(resource, 0.001)
            lost       = qty * decay_rate
            self.inventory[resource] = max(0.0, qty - lost)
            if self.inventory[resource] < 0.05:
                self.inventory[resource] = 0.0
            value_lost += lost * BASE_PRICES.get(resource, 1.0)

        return value_lost

    def pay_storage_costs(self) -> str:
        """
        Deduct warehouse overhead for inventory held beyond the free tier.

        Free tier: goods held ≤ STORAGE_FREE_TIER_TURNS turns incur no
        overhead — this covers normal working stock.  Aged surplus (goods
        that have been sitting unsold past the free tier) incurs a charge
        of RESOURCE_STORAGE_VALUE_RATE × BASE_PRICE × qty per turn.

        Uses _hold_turns (populated by end_turn_accounting) to identify
        aged stock.  Bodega tenants are charged separately by Bodega.

        Returns a log string, or "" if no charge applied.
        """
        if not config.STORAGE_DECAY_ENABLED or self.bankrupt:
            return ""

        if config.BODEGA_OWNER_STORAGE_EXEMPT and getattr(self, "bodegas_owned", None):
            return ""
        free_tier  = config.STORAGE_FREE_TIER_TURNS
        total_cost = 0.0

        for resource, qty in self.inventory.items():
            if qty <= 0:
                continue
            held_turns = self._hold_turns.get(resource, 0)
            if held_turns <= free_tier:
                continue

            base_price = BASE_PRICES.get(resource, 1.0)
            rate       = RESOURCE_STORAGE_VALUE_RATE.get(resource, 0.010)
            cost       = qty * base_price * rate
            self.gold           -= cost
            self.cost_this_turn += cost
            total_cost          += cost

        ledger.household(config.PAY_STRATUM["storage"], total_cost, "storage")
        if total_cost < 0.05:
            return ""
        return f"Almacenaje: {total_cost:.2f} PoE (inventario envejecido)."

    # ------------------------------------------------------------------
    # End-of-turn lifecycle
    # ------------------------------------------------------------------

    def pay_workers(self) -> str:
        if self.bankrupt:
            return ""
        cost = self.workers * config.WORKER_UPKEEP
        self.gold           -= cost
        self.cost_this_turn += cost
        ledger.household("poor", cost, "wages")
        return f"Paid {cost:.1f} PoE upkeep ({self.workers} workers)."

    def check_bankruptcy(self) -> bool:
        if not self.bankrupt and self.gold < config.BANKRUPTCY_THRESHOLD:
            # Record peak before zeroing — needed for proportional re-entry
            self._peak_workers = max(self._peak_workers, self.workers)
            self.bankrupt = True
            self.workers  = 0
        return self.bankrupt

    def try_recover(self, current_turn: int) -> bool:
        """
        Reform B1 — Bankruptcy re-activation.

        If a bankrupt agent's gold has recovered above BANKRUPTCY_RECOVERY_THRESHOLD
        and the cooldown has elapsed, clear the bankrupt flag and restart at
        BANKRUPTCY_RECOVERY_WORKERS_PCT × peak workers.

        Returns True if recovery occurred, False otherwise.
        Called by engine._recovery_step() each turn after loans are processed.
        """
        if not self.bankrupt:
            return False
        if self.gold < config.BANKRUPTCY_RECOVERY_THRESHOLD:
            return False
        if current_turn - self._last_recovery_turn < config.BANKRUPTCY_RECOVERY_COOLDOWN:
            return False

        # Re-activate at reduced capacity
        recovery_workers = max(
            1,
            int(self._peak_workers * config.BANKRUPTCY_RECOVERY_WORKERS_PCT),
        )
        self.bankrupt              = False
        self.workers               = recovery_workers
        self._last_recovery_turn   = current_turn
        return True

    def end_turn_accounting(self, turn: int) -> None:
        # True cash-flow = net gold change this turn (captures inventory purchases
        # that are invisible to revenue_this_turn − cost_this_turn accounting).
        self._true_cash_flow: float = (
            round(self.gold - self.gold_history[-1], 2)
            if self.gold_history else 0.0
        )

        self.gold_history.append(round(self.gold, 2))
        self.revenue_history.append(round(self.revenue_this_turn, 2))
        self.worker_history.append(self.workers)

        # Update hold counters: increment for unsold goods, reset for sold
        for resource, qty in self.inventory.items():
            if qty > 0 and self.sold_last_turn.get(resource, 0) == 0:
                self._hold_turns[resource] = self._hold_turns.get(resource, 0) + 1
            else:
                self._hold_turns[resource] = 0

        # STM entry
        inv_str = ", ".join(
            f"{k}:{v:.0f}" for k, v in self.inventory.items() if v > 1e-9     # a float's residue is nothing (the same on every platform)
        ) or "empty"
        sold_str = ", ".join(
            f"{k}:{v:.0f}" for k, v in self.sold_last_turn.items() if v > 0
        ) or "none"
        summary = (
            f"T{turn:03d} | gold={self.gold:.1f} "
            f"rev={self.revenue_this_turn:.1f} "
            f"workers={self.workers} "
            f"inv={{{inv_str}}} sold={{{sold_str}}}"
        )
        self.short_term_memory.append(summary)
        if len(self.short_term_memory) > config.STM_SIZE:
            self.short_term_memory.pop(0)

        # Save before reset so snapshot can expose them even after clearing
        self._last_revenue = self.revenue_this_turn
        self._last_cost    = self.cost_this_turn

        # Reset per-turn counters
        self.revenue_this_turn    = 0.0
        self.cost_this_turn       = 0.0
        self.production_this_turn = {}
        # Note: sold_last_turn is NOT reset here — Market writes it each turn

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------

    def snapshot(self) -> dict:
        return {
            "id":             self.id,
            "name":           self.name,
            "archetype":      getattr(self.profile, "archetype", ""),
            "agent_type":     self.agent_type,
            "gold":           round(self.gold, 2),
            "workers":        self.workers,
            # Dynamic capacity ceiling (Weaver-specific; equals workers for other types)
            "worker_cap":     getattr(self, "_capacity_top", self.workers),
            # Capital stock in PoE (Weaver-specific; 0.0 for other types)
            "capital":        round(getattr(self, "capital", 0.0), 1),
            # Land (CottonFarmer-specific; 0 for other types)
            "land":           getattr(self, "land", 0),
            "inventory":      {k: round(v, 1) for k, v in self.inventory.items() if v > 1e-9},   # a residue is nothing
            "ask_prices":     {k: round(v, 2) for k, v in self.ask_prices.items()},
            "sold_last_turn":     {k: round(v, 1) for k, v in self.sold_last_turn.items() if v > 0},
            "bankrupt":           self.bankrupt,
            "revenue_this_turn":  round(self._last_revenue, 2),
            "cost_this_turn":     round(self._last_cost, 2),
            # True net cash-flow: actual gold change last turn (includes inventory buys)
            "true_cash_flow":     getattr(self, "_true_cash_flow", 0.0),
            "stm":                list(self.short_term_memory),
            "active_loans":       getattr(self, "_active_loans", []),
        }

    def __repr__(self) -> str:
        status = "BANKRUPT" if self.bankrupt else f"gold={self.gold:.1f}"
        return (
            f"{self.__class__.__name__}("
            f"{self.name!r}, {status}, workers={self.workers})"
        )
