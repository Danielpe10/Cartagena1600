# -*- coding: utf-8 -*-
"""
c1600/buildings/base.py  —  Cartagena | Building Base Class
=============================================================
Abstract base class for all physical infrastructure owned by Casa agents.

Core design contract
────────────────────
  1. Buildings hold NO gold.  All economic accounting (gold, bankruptcy,
     revenue history) lives on the owning Casa.

  2. Buildings use the owner's inventory as a shared pool.
       self.inventory  →  self.owner.inventory
     This means a Farm producing raw_cotton and a Mill consuming it
     within the same Casa do so from the same dict — no explicit
     internal transfer needed.

  3. Buildings charge overhead and worker upkeep by calling
       self._deduct(amount, label)
     which deducts from owner.gold and updates owner.cost_this_turn.

  4. Workers are managed per-building. The Casa's workers property
     returns the SUM across all its buildings — a read-only aggregate
     for reporting, not an allocable pool.

  5. The market interface (desired_purchase, post_sell_orders) lives on
     the Casa, not on buildings.  A building exposes how much of a
     resource it WANTS and PRODUCES; the Casa decides how to act on it.

Lifecycle (called by Casa.decide_turn each turn)
────────────────────────────────────────────────
  decide_hiring(town)   → adjust worker count for this building
  produce()             → run production recipe, update owner.inventory
  decide_pricing(mkt)   → set ask prices for produced goods
  post_sell_orders(mkt) → register sell offers in the market
  pay_upkeep()          → deduct workers × WORKER_UPKEEP from owner.gold
  pay_overhead()        → deduct building maintenance from owner.gold
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Optional

from c1600.sim import config
from c1600.sim import ledger
from c1600.systems import obras as _obras
from c1600.sim.resources import BASE_PRICES, RESOURCES, RESOURCE_DECAY_RATES, RESOURCE_STORAGE_VALUE_RATE

if TYPE_CHECKING:
    # Avoid circular import at runtime; used only for type hints.
    from c1600.houses.casa import Casa



def note_out(house: Any, good: str, qty: float) -> None:
    """Goods that left a house's store this turn other than by a market sale (sold_last_turn): to the royal
    depot, the wall, its own building works, a private deal, a player's supply contract, or its own works as
    their inputs. A processor's hiring reads them with its sales (Building.sell_cap, config.STAFF_MAKE_WHAT_SELLS;
    QA 2026-12-21, round 2, F1). The house keeps the last turn's as `_out_last` (Casa.decide_turn)."""
    if house is None or qty <= 0:
        return
    out = getattr(house, "out_this_turn", None)
    if out is None:
        try:
            out = house.out_this_turn = {}
        except AttributeError:
            return
    out[good] = out.get(good, 0.0) + float(qty)

class Building:
    """
    Abstract base for all physical infrastructure.

    Subclasses must define:
        building_type   : str   — "farm" | "mill" | "workshop" | "bodega"
        construction_cost : float (class-level default or per-instance)

    Subclasses should override:
        decide_hiring(town) → str
        produce()           → str
        decide_pricing(market, peers) → str
        post_sell_orders(market) → str
    """

    building_type:     str   = "base"
    construction_cost: float = 0.0      # overridden at class or instance level
    # Works (obras.py): what the building is in, what state it is in, the open work on it.
    condition:         str   = "sound"  # razed | damaged | sound
    material:          Optional[str] = None   # thatch | timber | stone (None: config.BUILD_DEFAULT_MATERIAL)
    work:              Optional[dict] = None

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def __init__(
        self,
        chain:             object  = None,    # CommodityChain | None
        workers:           int     = 0,
        capital:           float   = 0.0,
        construction_cost: Optional[float] = None,
    ) -> None:
        self.chain    = chain
        self.workers  = int(workers)
        self.capital  = float(capital)

        # Allow per-instance override of class-level construction cost
        if construction_cost is not None:
            self.construction_cost = float(construction_cost)

        # Back-reference to owning Casa — set by Casa.add_building()
        self.owner: Optional["Casa"] = None

        # Works (obras.py)
        self.condition = "sound"
        self.material  = config.BUILD_DEFAULT_MATERIAL.get(self.building_type)
        self.work      = None

        # Dynamic worker ceiling (expanded when sold-out streaks occur)
        self._capacity_top: int = max(self.workers, 1)

        # Skill of the hands (1-5, an average for the building) and the head count it was reckoned for
        self.skill: float = float(config.SKILL_START)
        self._skill_hands: int = self.workers

        # Hire-lock: turns remaining before next workforce change allowed
        self._hire_lock: int = 0

        # Per-turn production tracking
        self.production_this_turn: Dict[str, float] = {}

        # Ask prices for goods this building produces (initialised from BASE_PRICES)
        self.ask_prices: Dict[str, float] = dict(BASE_PRICES)

        # ── Player override fields ────────────────────────────────────────
        # When set by the player API, these lock hiring and pricing so the
        # NPC automation does not overwrite the player's choices each turn.
        self.player_worker_target: Optional[int]         = None  # locked headcount
        self.player_price_targets: Dict[str, float]      = {}    # {good: price}
        # Input orders: {input good: {"stock": units to hold, "max_price": cap or None}}.
        # While set, the building buys up to that stock and its own rule
        # (including the shelves-full pause) is bypassed for that input.
        self.player_input_orders: Dict[str, dict]        = {}

        # ── Productivity multiplier flag ──────────────────────────────────
        # Set to True by engine.add_player_building() for player-owned
        # buildings.  Controls which productivity multiplier applies in
        # produce(): PLAYER_PRODUCTIVITY_MULT (1.5) vs NPC_PRODUCTIVITY_MULT (2.0).
        self.is_player_owned: bool = False

    # ------------------------------------------------------------------
    # Owner delegation  (Buildings never hold gold or a separate inventory)
    # ------------------------------------------------------------------

    @property
    def inventory(self) -> Dict[str, float]:
        """Shared pool — reads/writes go directly to the owning Casa."""
        if self.owner is None:
            raise RuntimeError(
                f"{self.__class__.__name__} has no owner. "
                "Call casa.add_building(building) before using it."
            )
        return self.owner.inventory

    @property
    def gold(self) -> float:
        return self.owner.gold if self.owner else 0.0

    @property
    def bankrupt(self) -> bool:
        return self.owner.bankrupt if self.owner else False

    @property
    def name(self) -> str:
        """Human-readable label: 'CasaName · BuildingType'."""
        owner_name = self.owner.name if self.owner else "unowned"
        chain_tag  = f"[{self.chain.name}]" if self.chain else ""
        return f"{owner_name}·{self.building_type}{chain_tag}"

    @property
    def sold_last_turn(self) -> Dict[str, float]:
        """Delegate to owner so buildings can read recent sale signals."""
        return self.owner.sold_last_turn if self.owner else {}

    def _deduct(self, amount: float, label: str = "") -> None:
        """
        Charge `amount` PoE to the owning Casa's gold.
        Also increments owner.cost_this_turn for profit/loss accounting.
        Safe to call even when amount == 0.
        """
        if amount <= 0 or self.owner is None:
            return
        self.owner.gold           -= amount
        self.owner.cost_this_turn += amount
        # Name the recipient (ledger.py). Unlabelled charges stay unrouted.
        if label == "worker upkeep":
            ledger.household(config.WAGE_STRATUM_BY_BUILDING.get(self.building_type, "poor"), amount, "wages")
        elif label.endswith("overhead"):
            ledger.household(config.PAY_STRATUM["overhead"], amount, "overhead")
        elif label in ("capital investment", "bodega expansion", "bodega upgrade"):
            ledger.household(config.PAY_STRATUM["construction"], amount, "construction")
        elif label == "land purchase":
            ledger.outside(ledger.CORONA, -amount, "land purchase")

    def _credit(self, amount: float) -> None:
        """
        Credit `amount` PoE to the owning Casa's gold.
        Also increments owner.revenue_this_turn.
        """
        if amount <= 0 or self.owner is None:
            return
        self.owner.gold              += amount
        self.owner.revenue_this_turn += amount

    # ------------------------------------------------------------------
    # Upkeep  (called by Casa each turn after production)
    # ------------------------------------------------------------------

    def pay_upkeep(self) -> str:
        """
        Deduct worker wages from owner.gold.
        Returns a short log string; returns "" if no workers or bankrupt.
        """
        if self.bankrupt or self.workers == 0:
            return ""
        cost = self.workers * config.WORKER_UPKEEP * self.skill_wage_mult()
        self._deduct(cost, "worker upkeep")
        return f"{self.building_type}: {cost:.1f} PoE upkeep ({self.workers}w)."

    def pay_overhead(self) -> str:
        """
        Deduct building maintenance overhead from owner.gold.
        Base returns ""; override in subclasses with non-zero overhead.
        """
        return ""

    # ------------------------------------------------------------------
    # Storage decay  (applied to owner inventory slice this building manages)
    # ------------------------------------------------------------------

    def apply_storage_decay(self) -> float:
        """
        Apply open-air decay to goods this building is responsible for.
        By default touches ALL resources in the shared Casa inventory —
        subclasses can narrow this to chain-specific goods if needed.

        Returns value lost (PoE) for diagnostics.
        Called by engine BEFORE agents act each turn.
        """
        if not config.STORAGE_DECAY_ENABLED or self.bankrupt:
            return 0.0

        value_lost = 0.0
        inv = self.inventory
        for resource, qty in list(inv.items()):
            if qty <= 0:
                continue
            decay_rate = RESOURCE_DECAY_RATES.get(resource, 0.001)
            lost       = qty * decay_rate
            inv[resource] = max(0.0, qty - lost)
            if inv[resource] < 0.05:
                inv[resource] = 0.0
            value_lost += lost * BASE_PRICES.get(resource, 1.0)
        return value_lost

    # ------------------------------------------------------------------
    # Production lifecycle  (overridden by each subclass)
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        """
        How much of `resource` this building wants to buy this turn.
        Default: 0.0 — supply-side buildings (Farm) never buy anything.
        Override in Mill and Workshop to express input demand.
        """
        return 0.0

    def decide_hiring(self, town: object) -> str:
        """Adjust workforce for this building. Override in subclasses."""
        return ""

    def hands_ceiling(self, out_good: str) -> int:
        """The most hands a works making out_good may grow to (config.MAX_WORKERS_BY_GOOD, else
        config.MAX_ABSOLUTE_WORKERS)."""
        return int(config.MAX_WORKERS_BY_GOOD.get(out_good, config.MAX_ABSOLUTE_WORKERS))

    def sold_out_line(self) -> float:
        """The stock at or below which a turn that sold counts as sold out: what the owner keeps
        back on the shelf when it posts its sales (profile.target_inventory), never below
        config.SOLD_OUT_SHELF_MIN. Read by decide_hiring, so the works grows when it sells all it offers."""
        keep = getattr(getattr(self.owner, "profile", None), "target_inventory", 5)   # post_sell_orders' own default
        return max(float(config.SOLD_OUT_SHELF_MIN), float(keep))

    def staffing_cap(self, out_good: str, ideal: int) -> int:
        """The hiring rule's target `ideal`, held to what the building can use (mills and
        workshops, before they hire or fire):
          * glut: more of `out_good` unsold in store than config.STAFF_GLUT_TURNS turns of
            what the rule's target hands would make (so a warm-start stock is no glut):
            hire nobody;
          * starved: the inputs in hand cannot work the hands it has: hire nobody;
          * both: shed the hands its inputs cannot keep busy.
          * selling less than it makes (config.STAFF_MAKE_WHAT_SELLS): more unsold than
            STAFF_SELL_STOCK_TURNS turns of the mean that goes out: hands to make that mean,
            less the surplus over STAFF_SELL_CLEAR_TURNS turns (sell_cap).
        One crew may always be kept or taken on, so a building that starts empty with
        its warm-start stock (or sells off a glut) can work again."""
        from c1600.sim.resources import RECIPES
        recipe = RECIPES.get(out_good) or {}
        crew = max(1, int(recipe.get("workers", 1) or 1))
        a_hand = float(config.STAPLE_LABOUR_MULT.get(out_good, 1.0))     # the staple works make more a hand
        ideal = self.sell_cap(out_good, ideal, crew)
        batches = int(int(self.workers) * a_hand) // crew
        made = max(1, batches, int(int(ideal) * a_hand) // crew) * float(recipe.get("output_qty", 1) or 1)
        glut = self.inventory.get(out_good, 0.0) > made * int(config.STAFF_GLUT_TURNS)
        inputs = {g: float(q) for g, q in (recipe.get("inputs") or {}).items() if float(q) > 0}
        workable = min((int(self.inventory.get(g, 0.0) // q) for g, q in inputs.items()), default=batches)
        starved = workable < batches
        if glut or starved:
            ideal = min(ideal, max(int(self.workers), crew))
        if glut and starved:
            ideal = min(ideal, max(crew, int(workable * crew / a_hand)))
        self._hands_idle = glut and starved
        return ideal

    def sell_cap(self, out_good: str, ideal: int, crew: int) -> int:
        """Make what sells (config.STAFF_MAKE_WHAT_SELLS): the hands' target held to what makes the mean that goes
        out, while more of its own output is unsold than STAFF_SELL_STOCK_TURNS turns of it.
          * What goes out: what the house sold of the good last turn (sold_last_turn: the town, the wholesale buyers,
            the fleet, the shops) and what left its store otherwise (note_out, kept as the house's _out_last: the royal
            depot, the wall, its own building works, private deals, a player's contracts, its own works' inputs and
            the tools they wear out, what is taken from it as a debtor). Not counted: what a bodega seizes and what
            decays, which nobody asked for (QA round 3). Flows, not the change in its stock, which its purchases also
            move (QA 2026-12-21, F1 and round 2, F1).
          * Its own unsold output: what it made less what went out, run over the turns, never below nothing and never
            more than the house holds of the good in its store and the bodegas (owner.stored, E68: what a full store
            sends there is not sold). So stock the house bought is not counted (round 2, F5).
        A house's works of the same good share by what each made. The hands it needs come from what each hand made
        last turn; the hands past them go at the usual pace (MAX_WORKER_CHANGE_PER_TURN a commitment): at once, the
        mill swung between 40 and 3."""
        made = float((getattr(self, "_made_last", None) or {}).get(out_good, 0.0))
        if not config.STAFF_MAKE_WHAT_SELLS or getattr(self, "_made_last", None) is None:
            return ideal
        works = getattr(self.owner, "buildings", None) or [self]
        house_made = sum(float((getattr(b, "_made_last", None) or {}).get(out_good, 0.0)) for b in works)
        mine = made / house_made if house_made > 0 else 1.0
        sold = float((getattr(self.owner, "sold_last_turn", None) or {}).get(out_good, 0.0))
        given = float((getattr(self.owner, "_out_last", None) or {}).get(out_good, 0.0))
        took = (sold + given) * mine
        held = (float(self.inventory.get(out_good, 0.0))
                + float((getattr(self.owner, "stored", None) or {}).get(out_good, 0.0))) * mine
        unsold = min(held, max(0.0, float(getattr(self, "_unsold", 0.0) or 0.0) + made - took))
        self._unsold = unsold
        mean = getattr(self, "_sell_mean", None)
        mean = took if mean is None else (1.0 - config.STAFF_SELL_EMA) * mean + config.STAFF_SELL_EMA * took
        self._sell_mean = mean
        if unsold <= config.STAFF_SELL_STOCK_TURNS * mean or made <= mean or int(self.workers) <= 0:
            return ideal
        a_hand = made / int(self.workers)                                     # what each hand made last turn
        surplus = unsold - config.STAFF_SELL_STOCK_TURNS * mean
        make = max(0.0, mean - surplus / max(1.0, config.STAFF_SELL_CLEAR_TURNS))
        hands = max(crew, int(-(-make // a_hand)))
        return min(ideal, hands)

    def lay_off_idle(self, ideal: int, kind: str) -> str:
        """Lay off at once the hands a glutted and starved building cannot use
        (config.IDLE_HANDS_GO_AT_ONCE), past the hire-lock and the per-turn limit.
        Returns the log line, or "" when the slow rule applies."""
        if not (getattr(config, "IDLE_HANDS_GO_AT_ONCE", False) and getattr(self, "_hands_idle", False)):
            return ""
        if ideal >= self.workers:
            return ""
        fire_n = int(self.workers) - int(ideal)
        self.workers = int(ideal)
        self._hire_lock = config.WORKER_COMMIT_TURNS
        return f"{kind}: laid off {fire_n} idle workers (total {self.workers}; cap {self._capacity_top})."


    def produce(self) -> str:
        """Run one turn of production. Override in subclasses."""
        return ""

    def decide_pricing(self, market: object, peers: list) -> str:
        """Update ask prices for produced goods. Override in subclasses."""
        return ""

    def post_sell_orders(self, market: object) -> str:
        """Register sell offers in the market. Override in subclasses."""
        return ""

    # ------------------------------------------------------------------
    # Capital  (equipment efficiency — used by Mill and Workshop)
    # ------------------------------------------------------------------

    # ── skill of the hands ─────────────────────────────────────────────
    def skill_level(self) -> int:
        return int(max(config.SKILL_MIN, min(config.SKILL_MAX, round(self.skill))))

    def skill_mult(self) -> float:
        """Output per hand against a building at SKILL_START (1.0 when skills are off)."""
        if not config.SKILLS_ENABLED:
            return 1.0
        return max(config.SKILL_OUTPUT_FLOOR, 1.0 + config.SKILL_OUTPUT_PER_LEVEL * (self.skill - config.SKILL_START))

    def skill_wage_mult(self) -> float:
        if not config.SKILLS_ENABLED:
            return 1.0
        return max(config.SKILL_WAGE_FLOOR, 1.0 + config.SKILL_WAGE_PER_LEVEL * (self.skill - config.SKILL_START))

    def skill_tick(self, worked: bool) -> None:
        """Once a turn, at production: hands hired since the last turn come in unskilled and lower the
        average; a turn of work raises it. Dismissing hands changes nothing."""
        if not config.SKILLS_ENABLED:
            return
        had, now = int(self._skill_hands), int(self.workers)
        if now > had and now > 0:
            self.skill = (self.skill * had + config.SKILL_NEW_HAND * (now - had)) / now
        self._skill_hands = now
        if worked and now > 0:
            self.skill += float(config.SKILL_LEARN.get(self.building_type, 0.0))
        self.skill = max(config.SKILL_MIN, min(config.SKILL_MAX, self.skill))

    def capital_efficiency(self) -> float:
        """
        Output multiplier from invested capital.
        efficiency = 1 + capital / CAPITAL_SCALE
        A brand-new building with 0 capital runs at ×1.0 (baseline).
        """
        return 1.0 + self.capital / config.CAPITAL_SCALE

    def tools_efficiency(self, batches_produced: int = 0) -> float:
        """
        Production bonus from physical hand tools held in the owner's inventory.

        Mechanics
        ---------
        - Tools must be purchased from the market (sold by the Iron chain's
          Finisher — Herrería de Herrera or equivalent).
        - Each production batch consumes a fraction of a tool
          (TOOLS_CONSUMPTION_RATE × batches_produced), representing wear/rust.
        - Bonus is linear from 0 → TOOLS_SATURATION_QTY tools, capped at max.
          0 tools  →  ×1.00  (no bonus)
          3 tools  →  ×2.00  (full ×2 at saturation — TOOLS_BONUS_MAX = 1.0)

        Side-effects: consumes tools from owner.inventory proportional to
        batches_produced.  Called BEFORE output is calculated so the consumed
        quantity reflects actual production, not a forecast.
        """
        if self.owner is None:
            return 1.0

        tools_held = self.inventory.get("tools", 0.0)
        if tools_held <= 0.0:
            return 1.0

        # Wear and tear: consume tools proportional to production activity.
        if batches_produced > 0:
            consumed = self._tools_worn(batches_produced, tools_held)
            self.inventory["tools"] = max(0.0, tools_held - consumed)
            note_out(self.owner, "tools", consumed)     # used up by its house's works (Building.sell_cap)

        return self.tools_bonus(batches_produced, tools_held)

    @staticmethod
    def _tools_worn(batches: int, tools_held: float) -> float:
        """The tools that many batches wear out, of those held."""
        return min(batches * config.TOOLS_CONSUMPTION_RATE, tools_held) if batches > 0 else 0.0

    def tools_bonus(self, batches: int = 0, tools_held: float = None) -> float:
        """What the tools held multiply the output by once that many batches have worn them: the figure
        `tools_efficiency` returns, with nothing taken from the store. `produce` and the books of the orders layer
        (`can_make`) read this one sum. `tools_held`: the house's store now, unless a past turn's is given."""
        if self.owner is None and tools_held is None:
            return 1.0
        tools_held = float(self.inventory.get("tools", 0.0) if tools_held is None else tools_held)
        if tools_held <= 0.0:
            return 1.0
        tools_held = max(0.0, tools_held - self._tools_worn(batches, tools_held))
        # Linear bonus: 0 tools → no bonus; SATURATION → full bonus.
        ratio = min(tools_held / max(1, config.TOOLS_SATURATION_QTY), 1.0)
        return 1.0 + config.TOOLS_BONUS_MAX * ratio

    # ── What the hands make (mills and workshops): one sum for `produce` and for the books ──────────────
    def hand_batches(self, out_good: str, workers: int = None) -> int:
        """Batches of `out_good` the hands can work in a turn: the staple works' extra a hand counted, whole crews."""
        from c1600.sim.resources import RECIPES
        crew = max(1, (RECIPES.get(out_good) or {}).get("workers", 1))
        hands = self.workers if workers is None else workers
        return int(hands * config.STAPLE_LABOUR_MULT.get(out_good, 1.0)) // crew

    def output_eff(self, tools_eff: float, condition: str = None) -> float:
        """What multiplies a batch's pieces: capital, the tools, the owner's kind, the hands' skill, the condition
        (today's, unless a past turn's is given)."""
        prod_mult = (
            config.PLAYER_PRODUCTIVITY_MULT
            if getattr(self, "is_player_owned", False)
            else config.NPC_PRODUCTIVITY_MULT
        )
        state = float(config.BUILD_CONDITION_OUTPUT.get(condition, 1.0)) if condition else _obras.output_factor(self)
        return self.capital_efficiency() * tools_eff * prod_mult * self.skill_mult() * state

    def pieces(self, out_good: str, batches: int, tools_eff: float, condition: str = None) -> int:
        """Whole pieces of `out_good` that many batches give."""
        from c1600.sim.resources import RECIPES
        return int(batches * RECIPES[out_good]["output_qty"] * self.output_eff(tools_eff, condition))

    def can_make(self, out_good: str, workers: int = None, tools_held: float = None, condition: str = None) -> int:
        """What the hands would make of `out_good` this turn with the tools held and input for every batch: what
        `produce` makes when no input is short. `workers`, `tools_held` and `condition` judge a past turn by its own figures."""
        batches = self.hand_batches(out_good, workers)
        return self.pieces(out_good, batches, self.tools_bonus(batches, tools_held), condition)

    def _desired_tools(self) -> float:
        """
        How many tools this building wants to purchase this turn.
        Returns 0 if bankrupt or owner not set.
        Buildings aim to maintain TOOLS_TARGET_STOCK tools in inventory;
        this buffers against supply gaps and covers ~TOOLS_TARGET_STOCK /
        TOOLS_CONSUMPTION_RATE productive turns without restock.
        """
        if self.owner is None or self.bankrupt:
            return 0.0
        held   = self.inventory.get("tools", 0.0)
        target = float(config.TOOLS_TARGET_STOCK)
        return max(0.0, target - held)

    def depreciate_capital(self) -> None:
        """Apply one turn of equipment wear. Called after production."""
        self.capital = max(0.0, self.capital * (1.0 - config.CAPITAL_DEPRECIATION))

    def invest_capital(self, fraction_of_surplus: float = config.CAPITAL_INVEST_FRACTION) -> float:
        """
        Invest a fraction of owner surplus gold into capital equipment.
        Returns amount invested (0 if conditions not met).
        """
        if self.owner is None or self.bankrupt:
            return 0.0
        reserve   = getattr(self.owner.profile, "reserve_gold", 200.0)
        threshold = reserve * config.CAPITAL_INVEST_THRESHOLD
        surplus   = max(0.0, self.owner.gold - threshold)
        invest    = surplus * fraction_of_surplus
        if invest < 1.0:
            return 0.0
        self._deduct(invest, "capital investment")
        self.capital += invest
        return invest

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------

    def snapshot(self) -> dict:
        chain_goods = {
            getattr(self.chain, "raw",          None),
            getattr(self.chain, "intermediate", None),
            getattr(self.chain, "finished",     None),
        } - {None} if self.chain else set()
        return {
            "building_type":        self.building_type,
            "chain":                self.chain.name if self.chain else None,
            "workers":              self.workers,
            "capacity_top":         self._capacity_top,
            "skill":                round(self.skill, 2),
            "capital":              round(self.capital, 1),
            "capital_eff":          round(self.capital_efficiency(), 2),
            "construction_cost":    self.construction_cost,
            "hire_lock":            self._hire_lock,
            "ask_prices":           {k: round(v, 2) for k, v in self.ask_prices.items()
                                     if k in chain_goods},
            "production_this_turn": {k: round(v, 2)
                                     for k, v in self.production_this_turn.items() if v > 0},

            "player_worker_target": self.player_worker_target,
            "player_price_targets":  dict(self.player_price_targets),
            "player_input_orders":   {g: dict(o) for g, o in self.player_input_orders.items()},
            # Works (obras.py; docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §7)
            "condition":            _obras.condition_of(self),
            "material":             _obras.material_of(self),
            "works":                _obras.work_view(getattr(self, "work", None)),
        }

    def __repr__(self) -> str:
        chain_str = f" [{self.chain.name}]" if self.chain else ""
        owner_str = self.owner.name if self.owner else "unowned"
        return (
            f"{self.__class__.__name__}({owner_str!r}{chain_str}, "
            f"workers={self.workers}/{self._capacity_top}, K={self.capital:.0f})"
        )
