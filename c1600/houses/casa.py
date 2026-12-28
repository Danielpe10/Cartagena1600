# -*- coding: utf-8 -*-
"""
c1600/houses/casa.py  —  Cartagena | Casa (Economic Actor)
============================================================
A Casa is the top-level economic actor.  It owns Buildings (Farm, Mill,
Workshop, Bodega) and holds all gold and inventory.  Buildings are physical
assets that hold workers and run production; they never hold gold.

Three Casa archetypes (licence-based):
  Hacendado   — "farm"     licence  → may own Farm buildings
  Industrial  — "industry" licence  → may own Mill + Workshop buildings
  Merchant    — "trade"    licence  → may own cargo and ship goods
  Any Casa may own a Bodega regardless of other licences.
  Vertical (farm + industry) emerges naturally from combining licences.

Market compatibility:
  Casa inherits from Agent so the existing market, engine, and reporting
  code sees it as a flat agent.  Buildings dispatch through Casa:
    desired_purchase()    → aggregates from buildings
    post_sell_orders()    → dispatched in decide_turn()
    pay_workers()         → dispatches to building.pay_upkeep()

Workers:
  Each building manages its own worker count.
  Casa.workers is a read-only aggregate (sum across buildings).
  Direct assignment to Casa.workers is a no-op.

Turn lifecycle (called by engine after Step-7 refactor):
  decide_turn(market, town, peers_by_type) → List[str]
    ├─ for each Farm:     decide_planting → decide_hiring → produce
    │                     → decide_pricing → post_sell_orders
    ├─ for each Mill:     decide_hiring → produce → decide_pricing
    │                     → post_sell_orders
    └─ for each Workshop: decide_hiring → produce → decide_pricing
                          → post_sell_orders
"""

from __future__ import annotations

from c1600.sim import config
from typing import TYPE_CHECKING, Dict, List, Optional, Set

from c1600.houses.base import Agent
from c1600.houses.profile import AgentProfile
from c1600.buildings.base import Building
from c1600.buildings.farm import Farm
from c1600.buildings.mill import Mill
from c1600.buildings.workshop import Workshop
from c1600.buildings.bodega import Bodega
from c1600.systems import obras
from c1600.sim.resources import RESOURCES, BASE_PRICES

if TYPE_CHECKING:
    from c1600.systems.market import Market
    from c1600.systems.town import Town


class Casa(Agent):
    """
    Top-level economic actor.  Owns one or more Buildings.

    Parameters
    ----------
    profile       : AgentProfile — personality (alpha/beta/reserve_gold…)
    starting_gold : float        — initial gold in PoE
    licenses      : iterable of str — "farm" | "industry" | "trade"
                    Controls which building types this Casa may own.
                    Any Casa may own a Bodega without a specific licence.
    """

    def __init__(
        self,
        profile:       AgentProfile,
        starting_gold: float,
        licenses:      Optional[Set[str]] = None,
    ) -> None:
        super().__init__(profile, starting_gold)

        # ── Licence set ────────────────────────────────────────────────
        self.licenses: Set[str] = set(licenses or [])

        # ── Building ownership ──────────────────────────────────────────
        self.buildings: List[Building] = []
        # Works under way for this house (obras.py; the same dicts as sim.obras.works)
        self.open_works: List[dict] = []

        # ── Agent classification ────────────────────────────────────────
        # "farmer"   → alcabala-exempt on first-sale raw goods
        # "resident" → ALCABALA_ORDINARIA  (industry / trade)
        self.agent_type = self._agent_type_from_licenses()

    # ------------------------------------------------------------------
    # Workers (read-only aggregate across all buildings)
    # ------------------------------------------------------------------

    @property
    def workers(self) -> int:
        """Total hired labour across all owned buildings (read-only)."""
        return sum(b.workers for b in self.buildings)

    @workers.setter
    def workers(self, value: int) -> None:
        """
        Direct assignment is a no-op — workers are managed per-building.
        Called by Agent.__init__ (self.workers = 0) and check_bankruptcy;
        the setter is intentionally silent so the base class does not crash.
        """
        pass   # intentional no-op

    # ------------------------------------------------------------------
    # Building typed views
    # ------------------------------------------------------------------

    @property
    def farms(self) -> List[Farm]:
        return [b for b in self.buildings if isinstance(b, Farm)]

    @property
    def mills(self) -> List[Mill]:
        return [b for b in self.buildings if isinstance(b, Mill)]

    @property
    def workshops(self) -> List[Workshop]:
        return [b for b in self.buildings if isinstance(b, Workshop)]

    @property
    def bodegas_owned(self) -> List[Bodega]:
        return [b for b in self.buildings if isinstance(b, Bodega)]

    # ------------------------------------------------------------------
    # Building lifecycle
    # ------------------------------------------------------------------

    def add_building(
        self,
        building:         Building,
        pay_construction: bool = False,
    ) -> Building:
        """
        Attach a standing Building to this Casa.

        Parameters
        ----------
        building         : the Building instance to attach
        pay_construction : must be False. A building is no longer paid for in one
                           sum to nobody: a new one is a work in the book of works
                           (obras.WorksBook.open(owner, building, "new", material, turn)),
                           which buys its materials and pays its hands through the
                           ledger and attaches the building when it is done.

        Returns the building (for fluent chaining).
        """
        building.owner = self

        # Initialise capacity ceiling from profile if still at default (1)
        if building._capacity_top <= 1 and hasattr(self.profile, "max_workers"):
            building._capacity_top = self.profile.max_workers

        if pay_construction:
            raise ValueError("a new building is a work: open it with obras.WorksBook.open(..., 'new', ...)")

        self.buildings.append(building)
        return building

    def remove_building(
        self,
        building: Building,
        refund:   bool = True,
    ) -> float:
        """
        Demolish a building and release its workers. With `refund`, the house
        keeps the salvage in kind: DEMOLISH_RETURN_RATE of the materials of
        the building in its material (obras.plan), whole pieces, into its store,
        nothing from a razed building. No money moves: the refund used to be
        DEMOLISH_RETURN_RATE × construction_cost in gold paid by nobody
        (2026-12-04, money bug 3). A building under works is not demolished.
        Returns the salvage's value at base prices (0 if refund=False).
        """
        if building not in self.buildings or obras.open_work(building) is not None:
            return 0.0

        # Release workers back to town pool (town.agents loop handles capacity)
        building.workers = 0

        value = 0.0
        kind = obras.kind_of(building)
        if refund and kind in config.BUILD_MATERIALS and obras.condition_of(building) != "razed":
            mats = obras.plan(kind, obras.material_of(building))["materials"]
            for g, q in mats.items():
                n = float(int(q * config.DEMOLISH_RETURN_RATE))
                if n > 0:
                    self.inventory[g] = self.inventory.get(g, 0.0) + n
                    value += n * obras.base_price(g)

        building.owner = None
        self.buildings.remove(building)
        return value

    # ------------------------------------------------------------------
    # Licence helpers
    # ------------------------------------------------------------------

    def _agent_type_from_licenses(self) -> str:
        """
        Derive market alcabala tier from licence set.
        Hacendado-only (farm, no industry/trade) → "farmer" (exempt).
        All others → "resident".
        """
        if self.licenses == {"farm"}:
            return "farmer"
        return "resident"

    def has_license(self, license_name: str) -> bool:
        return license_name in self.licenses

    # ------------------------------------------------------------------
    # Market interface
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        """
        Aggregate input demand across all buildings.
        Farm buildings return 0 (supply-side only).
        Mill and Workshop return how much of their input they need.
        """
        if self.bankrupt:
            return 0.0
        # A razed building buys nothing; the house's works buy their materials.
        return (sum(b.desired_purchase(resource) for b in self.buildings if obras.condition_of(b) != "razed")
                + obras.want(self, resource))

    def input_first(self, resource: str) -> float:
        """Units of its bid for `resource` that are served before the equal bids (config.INPUT_BID_FIRST,
        market.first_parts): what its standing works burn of it in one turn's run (obras.input_reserve)
        less what it holds, and never more than its works ask for (under the house rule none while their
        own output is unsold, Mill.desired_purchase; a STOCK order for the input asks all the same, since
        the mill answers the order before that guard). The stock it keeps ahead and its building works' materials
        take their share with the rest."""
        if self.bankrupt:
            return 0.0
        asked = sum(b.desired_purchase(resource) for b in self.buildings if obras.condition_of(b) != "razed")
        if asked <= 0:
            return 0.0
        run = obras.input_reserve(self, resource) - float(self.inventory.get(resource, 0.0) or 0.0)
        return max(0.0, min(asked, run))

    # ------------------------------------------------------------------
    # Turn orchestration
    # ------------------------------------------------------------------

    def decide_turn(
        self,
        market:         "Market",
        town:           "Town",
        peers_by_type:  Optional[Dict[str, list]] = None,
    ) -> List[str]:
        """
        Run one full turn for all owned buildings in the correct order.

        Order rationale:
          1. Farms first — harvest raw goods before mills try to buy them.
          2. Mills second — consume raw, produce intermediate.
          3. Workshops last — consume intermediate, produce finished goods.

        Within each building type the lifecycle is:
          decide_planting (Farm only) → decide_hiring → produce
          → decide_pricing → post_sell_orders

        Parameters
        ----------
        market        : the shared market object
        town          : the town (labour pool source)
        peers_by_type : {"farm": [...], "mill": [...], "workshop": [...]}
                        Other buildings of the same type from other Casas,
                        used by decide_pricing for competitor price reference.
                        Pass empty dict or None to skip peer comparison.

        Returns
        -------
        List of non-empty log strings from all building decisions.
        """
        if self.bankrupt:
            return [f"{self.name}: BANKRUPT — no actions."]

        # Start each turn with clean per-building production trackers (they are
        # kept through end_turn_accounting so the turn snapshot can show them).
        for b in self.buildings:
            b._made_last = b.production_this_turn          # what it made last turn, for its hiring (Building.sell_cap)
            b.production_this_turn = {}
        self._out_last, self.out_this_turn = getattr(self, "out_this_turn", None) or {}, {}   # what left its store, not sold (note_out)
        # A razed building has no hands and makes nothing (obras.py); it may still
        # price and offer what the house holds of its good.
        razed = {id(b) for b in self.buildings if obras.condition_of(b) == "razed"}
        for b in self.buildings:
            if id(b) in razed:
                b.workers = 0

        peers = peers_by_type or {}
        logs:  List[str] = []

        def _add(msg: str) -> None:
            if msg:
                logs.append(msg)

        # ── Stage 1: Farms ────────────────────────────────────────────
        farm_peers = peers.get("farm", [])
        for farm in self.farms:
            if id(farm) not in razed:
                _add(farm.decide_planting(market))
                _add(farm.decide_hiring(town))
                _add(farm.produce())
            _add(farm.decide_pricing(market, farm_peers))
            _add(farm.post_sell_orders(market))

        # ── Stage 2: Mills ────────────────────────────────────────────
        mill_peers = peers.get("mill", [])
        for mill in self.mills:
            if id(mill) not in razed:
                _add(mill.decide_hiring(town))
                _add(mill.produce())
            _add(mill.decide_pricing(market, mill_peers))
            _add(mill.post_sell_orders(market))

        # ── Stage 3: Workshops ────────────────────────────────────────
        ws_peers = peers.get("workshop", [])
        for workshop in self.workshops:
            if id(workshop) not in razed:
                _add(workshop.decide_hiring(town))
                _add(workshop.produce())
            _add(workshop.decide_pricing(market, ws_peers))
            _add(workshop.post_sell_orders(market))

        return logs

    # ------------------------------------------------------------------
    # Upkeep dispatch  (overrides Agent.pay_workers)
    # ------------------------------------------------------------------

    def pay_workers(self) -> str:
        """
        Dispatch worker upkeep to each building.
        Also pays building overhead (MILL_OVERHEAD_PER_TURN, etc.).
        Returns a joined log string.
        """
        lines: List[str] = []
        for b in self.buildings:
            msg = b.pay_upkeep()
            if msg:
                lines.append(msg)
            if obras.condition_of(b) == "razed":
                continue                      # nothing standing to keep up
            oh = b.pay_overhead()
            if oh:
                lines.append(oh)
        return "  ".join(lines) if lines else ""

    # ------------------------------------------------------------------
    # Bankruptcy  (overrides Agent.check_bankruptcy)
    # ------------------------------------------------------------------

    def check_bankruptcy(self) -> bool:
        """
        Mark bankrupt and zero out all building worker counts.
        Reform B1: record peak workers before zeroing for proportional re-entry.
        """
        if not self.bankrupt and self.gold < config.BANKRUPTCY_THRESHOLD:
            # Capture peak across all owned buildings (sum = total workforce)
            total_workers = sum(b.workers for b in self.buildings)
            self._peak_workers = max(self._peak_workers, total_workers)
            self.bankrupt = True
            for b in self.buildings:
                b.workers = 0
        return self.bankrupt

    def try_recover(self, current_turn: int) -> bool:
        """
        Reform B1 — Casa-specific recovery: redistribute re-entry workers
        proportionally across all owned buildings.

        Returns True if recovery occurred.
        """
        if not self.bankrupt:
            return False
        if self.gold < config.BANKRUPTCY_RECOVERY_THRESHOLD:
            return False
        if current_turn - self._last_recovery_turn < config.BANKRUPTCY_RECOVERY_COOLDOWN:
            return False

        recovery_total = max(
            1,
            int(self._peak_workers * config.BANKRUPTCY_RECOVERY_WORKERS_PCT),
        )
        self.bankrupt            = False
        self._last_recovery_turn = current_turn

        # Distribute proportionally across buildings (at least 1 each)
        n_buildings = max(1, len(self.buildings))
        per_building = max(1, recovery_total // n_buildings)
        for b in self.buildings:
            b.workers = per_building
        # Give any remainder to the last building
        if self.buildings:
            self.buildings[-1].workers += recovery_total - per_building * n_buildings
        return True

    # ------------------------------------------------------------------
    # Storage decay  (override to apply once on shared inventory)
    # ------------------------------------------------------------------
    # Agent.apply_storage_decay() already operates on self.inventory which
    # IS the shared pool for all buildings — no override needed.
    # apply_storage_costs() likewise operates on self.inventory and
    # self._hold_turns — also inherited correctly.

    # ------------------------------------------------------------------
    # End-of-turn accounting  (inherited from Agent, plus building log)
    # ------------------------------------------------------------------

    def end_turn_accounting(self, turn: int) -> None:
        """
        Record each building's production alongside the Casa-level gold/rev.
        Also aggregates production_this_turn from all buildings.
        """
        # Aggregate production from all buildings into the Agent-level dict
        prod_aggregate: Dict[str, float] = {}
        for b in self.buildings:
            for good, qty in b.production_this_turn.items():
                prod_aggregate[good] = prod_aggregate.get(good, 0.0) + qty
        if self.bankrupt:
            for b in self.buildings:
                b.production_this_turn = {}

        # Call base class (which resets self.production_this_turn = {}),
        # then restore the aggregate so it survives until next turn's snapshot.
        super().end_turn_accounting(turn)
        self.production_this_turn = prod_aggregate

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------

    def snapshot(self) -> dict:
        base = super().snapshot()
        base["agent_type"]   = "casa"
        base["licenses"]     = sorted(self.licenses)
        base["n_buildings"]  = len(self.buildings)
        from c1600.sim.resources import house_era as _house_era
        base["era_from"]     = _house_era(self.name, self.buildings)
        base["workers"]      = self.workers       # aggregate
        base["stored"]       = {k: round(v, 1) for k, v in (getattr(self, "stored", None) or {}).items() if v >= 0.5}   # in the bodegas (E68)
        base["buildings"]    = [b.snapshot() for b in self.buildings]
        # Override worker_cap: max across buildings
        base["worker_cap"]   = max(
            (b._capacity_top for b in self.buildings), default=0
        )
        # Override land: sum fields across all Farm buildings
        # (base.snapshot uses getattr(self, "land", 0) which is always 0
        #  on Casa objects — the land lives on the Farm building, not the agent)
        base["land"] = sum(
            getattr(b, "land", 0) for b in self.buildings
            if isinstance(b, Farm)
        )
        return base

    def __repr__(self) -> str:
        lic_str = "+".join(sorted(self.licenses)) or "unlicensed"
        status  = "BANKRUPT" if self.bankrupt else f"gold={self.gold:.1f}"
        bld_str = ", ".join(
            (b.building_type + "[" + (b.chain.name if b.chain else "?") + "]")
            for b in self.buildings
        )
        return (
            f"Casa({self.name!r}, {lic_str}, {status}, "
            f"workers={self.workers}, buildings=[{bld_str}])"
        )
