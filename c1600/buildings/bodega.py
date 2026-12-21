# -*- coding: utf-8 -*-
"""
c1600/buildings/bodega.py  —  Cartagena | Bodega Building
===========================================================
A physical warehouse (almacén / bodega portuaria) owned by a Casa.
Unlike Farm/Mill/Workshop it does not produce goods — instead it earns
fee income by storing goods on behalf of multiple tenant agents.

Historical context (Cartagena 1780–1810):
  Bodegas around the Puerto del Reloj and inner harbour were the
  infrastructure that made Cartagena an entrepôt.  Merchants,
  hacendados, and processors paid warehouse rent while awaiting
  the fleet window, better prices, or onward transport up the
  Río Magdalena.  Ownership of a prime bodega was itself a form
  of capital accumulation — fee income was steady even when trading
  was slow.  Any Casa may own a Bodega regardless of trade licence.

Mechanics:
  - Any solvent agent/casa can deposit goods (up to remaining capacity).
  - Each turn, stored goods earn the owner a fee
    (BODEGA_STORAGE_FEE_RATE × base_value × qty), credited to owner.gold.
  - Stored goods decay at BODEGA_DECAY_DISCOUNT × open-air rate
    (better construction, shade, sealed storage).
  - Capacity auto-expands when utilisation > BODEGA_UPGRADE_THRESHOLD
    and owner has sufficient gold.
  - Tenants who cannot pay fees forfeit stored goods (seized as
    collateral) — historically accurate right of retention.

Turn sequence (called by engine.py):
  Phase pre :  apply_decay()    — goods deteriorate in situ
  Phase post:  collect_fees()   — charge tenants, credit owner
               decide_upgrade() — expand if near capacity

Migration notes (from agents/bodega.py)
────────────────────────────────────────
  class Bodega(Agent)         → class Bodega(Building)
  __init__(profile, gold)     → __init__(capacity, location)  [no profile/gold]
  self.gold += fee            → batched into self._credit(total_fees)
  self.gold -= upgrade_cost   → self._deduct(cost, "bodega upgrade")
  self.revenue_this_turn +=   → handled by self._credit()
  self.bankrupt               → self.owner.bankrupt  (Building property)
  pay_workers()               → pay_upkeep()  (returns "" — no hired workers)
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING, Dict, List, Optional

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES, RESOURCE_DECAY_RATES
from c1600.buildings.base import Building

if TYPE_CHECKING:
    pass    # agents/casas referenced only in runtime signatures


class Bodega(Building):
    """
    Physical warehouse.  Earns fee income; does not trade or produce.

    Key state
    ---------
    capacity         : float  — maximum units storable (all tenants summed)
    tenant_inventory : {agent_id: {resource: qty}}  — segregated holdings
    tenant_names     : {agent_id: name}             — for log readability
    storage_income   : float  — fees earned this turn
    location         : str    — "puerto" | "barrio" | "magdalena"
    """

    building_type:     str   = "bodega"
    construction_cost: float = config.BODEGA_CONSTRUCTION_COST

    def __init__(
        self,
        capacity:          Optional[float] = None,
        location:          str             = "puerto",
        rng:               Optional[random.Random] = None,
        construction_cost: Optional[float] = None,
    ) -> None:
        # Bodega has no commodity chain, no workers, no capital
        super().__init__(
            chain=None,
            workers=0,
            capital=0.0,
            construction_cost=construction_cost,
        )

        self.capacity: float        = (
            capacity if capacity is not None else config.BODEGA_BASE_CAPACITY
        )
        self.location: str          = location
        self.rng:      random.Random = rng or random.Random()

        # ── Tenant storage  {agent_id: {resource: qty}} ───────────────────
        self.tenant_inventory: Dict[int, Dict[str, float]] = {}
        self.tenant_names:     Dict[int, str]              = {}

        # ── Per-turn income tracker ────────────────────────────────────────
        self.storage_income:  float       = 0.0
        self.income_history:  List[float] = []

        # ── Labour headcount (updated each turn by engine) ─────────────────
        self.dock_workers:  int   = 0    # estibadores (dockworkers, poor stratum)
        self.clerk_count:   int   = 0    # escribanos  (clerks,      middle stratum)
        self.labour_cost:   float = 0.0  # total wages paid this turn
        self.paper_needed:  float = 0.0  # paper_bundle consumed by escribanos this turn

    # ------------------------------------------------------------------
    # Capacity helpers
    # ------------------------------------------------------------------

    @property
    def capacity_used(self) -> float:
        return sum(
            qty
            for inv in self.tenant_inventory.values()
            for qty in inv.values()
        )

    @property
    def razed(self) -> bool:
        """In ruins (obras.py condition): it stores nothing, hires nobody, earns no fees."""
        return getattr(self, "condition", None) == "razed"

    @property
    def capacity_working(self) -> float:
        """What it can hold in its condition: config.BUILD_CONDITION_OUTPUT of its capacity
        (docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §4: damaged = REBUILD_DAMAGED_OUTPUT, as the briefing tells
        houses for every building). Goods already in a damaged bodega stay; it takes no
        more until what it holds is under this."""
        from c1600.systems import obras
        return self.capacity * obras.output_factor(self)

    @property
    def capacity_free(self) -> float:
        if self.razed:
            return 0.0
        return max(0.0, self.capacity_working - self.capacity_used)

    @property
    def utilisation(self) -> float:
        return self.capacity_used / max(1.0, self.capacity_working)

    # ------------------------------------------------------------------
    # Lifecycle overrides — Bodega is passive; no hiring or production
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        """
        Bodegas consume paper_bundle for escribano clerks.
        Returns paper_needed (pre-computed by engine before market.clear()).
        """
        if resource == "paper_bundle" and not self.bankrupt and not self.razed:
            return self.paper_needed
        return 0.0

    def pay_upkeep(self) -> str:
        """Bodega has no hired workers — overhead recouped via storage fees."""
        return ""

    def pay_overhead(self) -> str:
        cost = config.BODEGA_OVERHEAD_PER_TURN
        if cost > 0 and not self.bankrupt:
            self._deduct(cost, "bodega overhead")
            return f"Bodega overhead: {cost:.1f} PoE."
        return ""

    # desired_purchase inherited from Building base → returns 0.0

    # ------------------------------------------------------------------
    # Deposit / Withdraw interface
    # ------------------------------------------------------------------

    def deposit(
        self,
        agent_id:        int,
        agent_name:      str,
        resource:        str,
        qty:             float,
        agent_inventory: Dict[str, float],
    ) -> float:
        """
        Move up to qty units of resource from agent_inventory into
        tenant storage.  Returns quantity actually stored (≤ qty).
        """
        if self.bankrupt or qty <= 0 or self.capacity_free < 0.5:
            return 0.0

        available = agent_inventory.get(resource, 0.0)
        actual    = min(qty, self.capacity_free, available)
        if actual < 0.5:
            return 0.0

        if agent_id not in self.tenant_inventory:
            self.tenant_inventory[agent_id] = {}
            self.tenant_names[agent_id]     = agent_name

        self.tenant_inventory[agent_id][resource] = (
            self.tenant_inventory[agent_id].get(resource, 0.0) + actual
        )
        agent_inventory[resource] = max(0.0, available - actual)
        return actual

    def withdraw(
        self,
        agent_id:        int,
        resource:        str,
        qty:             float,
        agent_inventory: Dict[str, float],
    ) -> float:
        """
        Move up to qty units of resource from tenant storage back to
        agent_inventory.  Returns quantity actually retrieved.
        """
        stored = self.tenant_inventory.get(agent_id, {}).get(resource, 0.0)
        actual = min(qty, stored)
        if actual < 0.5:
            return 0.0

        self.tenant_inventory[agent_id][resource] = stored - actual
        agent_inventory[resource] = agent_inventory.get(resource, 0.0) + actual
        return actual

    def get_stored(self, agent_id: int, resource: str) -> float:
        """Units of resource currently in storage for agent_id."""
        return self.tenant_inventory.get(agent_id, {}).get(resource, 0.0)

    def total_stored_for(self, agent_id: int) -> float:
        """Total units across all resources for one tenant."""
        return sum(self.tenant_inventory.get(agent_id, {}).values())

    # ------------------------------------------------------------------
    # Decay  (called once per turn by engine, before agents act)
    # ------------------------------------------------------------------

    def apply_decay(self) -> float:
        """
        Apply discounted decay to all goods in storage.
        Sealed construction and professional handling slow deterioration
        vs open-air agent inventory.
        Returns total value lost (PoE) for diagnostics.
        """
        if not config.STORAGE_DECAY_ENABLED:
            return 0.0

        discount   = config.BODEGA_DECAY_DISCOUNT
        value_lost = 0.0

        for inv in self.tenant_inventory.values():
            for resource in list(inv.keys()):
                qty = inv.get(resource, 0.0)
                if qty <= 0:
                    continue
                base_rate = RESOURCE_DECAY_RATES.get(resource, 0.001)
                eff_rate  = base_rate * discount
                lost      = qty * eff_rate
                inv[resource] = max(0.0, qty - lost)
                if inv[resource] < 0.05:
                    inv[resource] = 0.0
                value_lost += lost * BASE_PRICES.get(resource, 1.0)

        return value_lost

    # ------------------------------------------------------------------
    # Fee collection  (called after production phase each turn)
    # ------------------------------------------------------------------

    def _seize(self, goods: Dict[str, float]) -> None:
        """A defaulting tenant's goods go to the bodega's owner, to sell (sell_seized; E69)."""
        owner = self.owner
        if owner is None or not getattr(config, "BODEGA_KEEPS_SEIZED", False):
            return
        book = dict(getattr(owner, "seized_stock", None) or {})
        for g, q in goods.items():
            if q > 0:
                owner.inventory[g] = owner.inventory.get(g, 0.0) + q
                book[g] = book.get(g, 0.0) + q
        owner.seized_stock = book

    def collect_fees(self, agents_by_id: dict) -> str:
        """
        Charge each tenant a storage fee based on their holdings' value.

        Fee formula:  qty × BASE_PRICE × BODEGA_STORAGE_FEE_RATE per turn.

        Default:
          tenant.gold -= fee
          owner.gold  += fee  (via self._credit)

        On default (tenant cannot pay):
          - Take whatever gold remains (partial payment).
          - Seize ALL stored goods as collateral.
          Historically: bodega keepers held legal right of retention.

        `agents_by_id` may be Dict[int, Agent] or Dict[int, Casa] —
        any object with .gold, .cost_this_turn, .bankrupt, .name.
        """
        if self.bankrupt:
            return ""
        if self.razed:
            self.storage_income = 0.0       # nothing standing to keep goods in: no fees
            return ""

        fee_rate   = config.BODEGA_STORAGE_FEE_RATE
        total_fees = 0.0
        defaulters: List[str] = []

        for aid, inv in list(self.tenant_inventory.items()):
            agent = agents_by_id.get(aid)
            if agent is None or agent.bankrupt:
                continue

            # ── Calculate this tenant's fee ──────────────────────────────
            fee = sum(
                qty * BASE_PRICES.get(res, 1.0) * fee_rate
                for res, qty in inv.items()
                if qty > 0
            )
            if fee < 0.01:
                continue

            if agent.gold >= fee:
                agent.gold           -= fee
                agent.cost_this_turn += fee
                total_fees           += fee
            else:
                # Default: take what gold remains, seize stored goods
                recovered = max(0.0, agent.gold)
                agent.gold          -= recovered   # was `= 0.0`, which wiped a tenant's debt for free
                agent.cost_this_turn += recovered
                total_fees           += recovered
                self._seize(self.tenant_inventory[aid])
                self.tenant_inventory[aid] = {}   # goods seized
                defaulters.append(agent.name)

        # Credit all earned fees to the owning Casa in one call
        if total_fees > 0:
            self._credit(total_fees)

        self.storage_income = total_fees
        self.income_history.append(round(total_fees, 2))

        n_tenants = sum(
            1 for inv in self.tenant_inventory.values()
            if any(q > 0 for q in inv.values())
        )
        suffix = ""
        if defaulters:
            suffix = (
                f"  [Incumplieron y bienes confiscados: {', '.join(defaulters)}]"
            )

        owner_name = self.owner.name if self.owner else "?"
        return (
            f"Bodega {owner_name!r} ({self.location}): "
            f"{total_fees:.1f} PoE rentas · "
            f"{self.capacity_used:.0f}/{self.capacity:.0f} cap · "
            f"{n_tenants} inquilinos{suffix}"
        )

    # ------------------------------------------------------------------
    # Auto-upgrade  (called after fee collection)
    # ------------------------------------------------------------------

    def decide_upgrade(self) -> str:
        """
        Expand storage capacity when utilisation is high and the owning
        Casa has sufficient gold to invest.
        """
        if self.bankrupt or getattr(self, "condition", None) in ("razed", "damaged"):
            return ""                       # a damaged bodega is repaired, not enlarged
        if self.utilisation < config.BODEGA_UPGRADE_THRESHOLD:
            return ""
        # Keep a working reserve: expanding down to zero gold bankrupted both
        # bodega houses once imports stopped being paid twice (Dec 2026).
        if self.gold < config.BODEGA_UPGRADE_COST + config.BODEGA_UPGRADE_MIN_RESERVE:
            return ""

        self._deduct(config.BODEGA_UPGRADE_COST, "bodega expansion")
        self.capacity += config.BODEGA_UPGRADE_STEP
        owner_name = self.owner.name if self.owner else "?"
        return (
            f"Bodega {owner_name!r}: ampliación "
            f"+{config.BODEGA_UPGRADE_STEP:.0f} unidades "
            f"(cap={self.capacity:.0f}, "
            f"costo={config.BODEGA_UPGRADE_COST:.0f} PoE)"
        )

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------

    def snapshot(self) -> dict:
        base = super().snapshot()
        base.update({
            "capacity":       round(self.capacity, 0),
            "capacity_used":  round(self.capacity_used, 1),
            "utilisation":    round(self.utilisation * 100, 1),    # percent
            "n_tenants":      sum(
                1 for inv in self.tenant_inventory.values()
                if any(q > 0 for q in inv.values())
            ),
            "storage_income": round(self.storage_income, 2),
            "location":       self.location,
            "dock_workers":   self.dock_workers,
            "clerk_count":    self.clerk_count,
            "labour_cost":    round(self.labour_cost, 2),
            "paper_needed":   round(self.paper_needed, 2),
            "tenant_detail":  {
                self.tenant_names.get(aid, str(aid)): {
                    res: round(qty, 1)
                    for res, qty in inv.items()
                    if qty > 0
                }
                for aid, inv in self.tenant_inventory.items()
                if any(q > 0 for q in inv.values())
            },
        })
        return base

    def __repr__(self) -> str:
        owner_name = self.owner.name if self.owner else "unowned"
        status     = "BANKRUPT" if self.bankrupt else f"owner_gold={self.gold:.1f}"
        return (
            f"Bodega({owner_name!r}, {status}, "
            f"{self.capacity_used:.0f}/{self.capacity:.0f}cap, "
            f"tenants={len(self.tenant_inventory)}, "
            f"loc={self.location})"
        )


def note_stored(bodegas: List["Bodega"], agents: list) -> None:
    """Each house's goods in the bodegas, by good, on the house as `stored`: its own decisions
    (a farm's hiring, an agent's briefing) count them with the stock in hand (E68)."""
    totals: Dict[int, Dict[str, float]] = {}
    for b in bodegas:
        for aid, inv in b.tenant_inventory.items():
            d = totals.setdefault(aid, {})
            for g, q in inv.items():
                if q > 0:
                    d[g] = d.get(g, 0.0) + q
    for a in agents:
        if hasattr(a, "bodegas_owned"):
            a.stored = totals.get(a.id, {})


def sell_seized(agent, market) -> None:
    """A bodega's owner offers what it seized from defaulting tenants at the market's price
    times config.BODEGA_SEIZED_ASK_MULT (E69); the stock sale of import goods leaves these goods to it."""
    book = getattr(agent, "seized_stock", None)
    if not book:
        return
    # What it sold of them last turn comes off the book (no more than it offered of them), so the
    # book drains though the house restocks the same good (QA F5).
    posted = getattr(agent, "_seized_posted", None) or {}
    sold = getattr(agent, "sold_last_turn", None) or {}
    agent._seized_posted = {}
    for g in list(book):
        left = book[g] - min(float(sold.get(g, 0.0)), float(posted.get(g, 0.0)))
        q = min(left, agent.inventory.get(g, 0.0))
        if q < 0.5:
            book.pop(g)
            continue
        book[g] = q
        ask = market.last_price.get(g, BASE_PRICES.get(g, 1.0)) * config.BODEGA_SEIZED_ASK_MULT
        market.post_sell_order(agent.id, g, q, ask)
        agent._seized_posted[g] = q
