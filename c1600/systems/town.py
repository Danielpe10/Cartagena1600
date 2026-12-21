# -*- coding: utf-8 -*-
"""
c1600/systems/town.py  --  Cartagena | Town
=====================================
Cartagena de Indias, 

v4 changes (3-stage chain):
  - endowment simplified to raw_cotton + cloth (startup backstop only).
  - regenerate() handles only raw_cotton + cloth backstop.
  - consumer_demand() returns demand for clothing (sole retail good).

v5 changes (Phase A — strata & happiness):
  - Three wealth strata (poor / middle / high) each track demand fill-rate.
  - update_happiness() called by engine after market.clear() each turn.
  - Happiness feeds back into apply_labour_modifier() — happy workers
    are more productive; hungry workers are less productive.
  - city_tier property gates growth rate; _city_growth_check() in engine
    adjusts population each turn based on four growth conditions.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TYPE_CHECKING

from c1600.sim import config
from c1600.sim import ledger
from c1600.sim.resources import RESOURCES, BASE_PRICES, RETAIL_GOODS
from c1600.systems import needs as _needs

if TYPE_CHECKING:
    from c1600.houses.base import Agent
    from c1600.systems.market import Market


class Town:
    """Cartagena de Indias — the single city environment."""

    def __init__(self, population: int = config.TOWN_POPULATION):
        self.name:       str = "Cartagena de Indias"
        self.population: int = population

        # All endowments = regen × START_TURNS: consistent startup buffer that
        # forces processors to buy from primary producers quickly rather than
        # depending on a large Town stockpile for the first several turns.
        self.endowment: Dict[str, float] = {
            # ── Original 4-chain backstops ───────────────────────────────────
            "raw_cotton":    config.TOWN_COTTON_REGEN        * config.TOWN_ENDOWMENT_START_TURNS,
            "cloth":         config.TOWN_CLOTH_REGEN         * config.TOWN_ENDOWMENT_START_TURNS,
            "sugar_cane":    config.TOWN_SUGAR_REGEN         * config.TOWN_ENDOWMENT_START_TURNS,
            "molasses":      config.TOWN_MOLASSES_REGEN      * config.TOWN_ENDOWMENT_START_TURNS,
            "tobacco_leaf":  config.TOWN_TOBACCO_REGEN       * config.TOWN_ENDOWMENT_START_TURNS,
            "cured_tobacco": config.TOWN_CURED_TOBACCO_REGEN * config.TOWN_ENDOWMENT_START_TURNS,
            "cacao_beans":   config.TOWN_CACAO_REGEN         * config.TOWN_ENDOWMENT_START_TURNS,
            "cacao_paste":   config.TOWN_CACAO_PASTE_REGEN   * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Food chain backstops (grain, meat, fish) ─────────────────────
            "grain":         config.TOWN_GRAIN_REGEN         * config.TOWN_ENDOWMENT_START_TURNS,
            "flour":         config.TOWN_FLOUR_REGEN         * config.TOWN_ENDOWMENT_START_TURNS,
            "livestock":     config.TOWN_LIVESTOCK_REGEN     * config.TOWN_ENDOWMENT_START_TURNS,
            "cured_meat":    config.TOWN_CURED_MEAT_REGEN    * config.TOWN_ENDOWMENT_START_TURNS,
            "fresh_fish":    config.TOWN_FRESH_FISH_REGEN    * config.TOWN_ENDOWMENT_START_TURNS,
            "salted_fish":   config.TOWN_SALTED_FISH_REGEN   * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Indigo chain (Magdalena inflow backstops) ─────────────────────
            "raw_indigo":    config.TOWN_RAW_INDIGO_REGEN    * config.TOWN_ENDOWMENT_START_TURNS,
            "indigo_cake":   config.TOWN_INDIGO_CAKE_REGEN   * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Quina chain (Magdalena inflow backstops) ──────────────────────
            "quinine_bark":  config.TOWN_QUININE_BARK_REGEN  * config.TOWN_ENDOWMENT_START_TURNS,
            "dried_quina":   config.TOWN_DRIED_QUINA_REGEN   * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Gold chain (Magdalena inflow backstops) ───────────────────────
            "gold_dust":     config.TOWN_GOLD_DUST_REGEN     * config.TOWN_ENDOWMENT_START_TURNS,
            "gold_bar":      config.TOWN_GOLD_BAR_REGEN      * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Iron & Tools chain (Magdalena + import backstops) ─────────────
            "iron_ore":      config.TOWN_IRON_ORE_REGEN      * config.TOWN_ENDOWMENT_START_TURNS,
            "iron_ingots":   config.TOWN_IRON_INGOTS_REGEN   * config.TOWN_ENDOWMENT_START_TURNS,
            "tools":         config.TOWN_TOOLS_REGEN         * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Construction Materials (Phase 1) ──────────────────────────────
            "timber_log":    config.TOWN_TIMBER_LOG_REGEN    * config.TOWN_ENDOWMENT_START_TURNS,
            "cut_timber":    config.TOWN_CUT_TIMBER_REGEN    * config.TOWN_ENDOWMENT_START_TURNS,
            "clay":          config.TOWN_CLAY_REGEN          * config.TOWN_ENDOWMENT_START_TURNS,
            "fired_brick":   config.TOWN_FIRED_BRICK_REGEN   * config.TOWN_ENDOWMENT_START_TURNS,
            # ── Stone, lime and tile ──────────────────────────────────────────
            "piedra":        config.TOWN_PIEDRA_REGEN        * config.TOWN_ENDOWMENT_START_TURNS,
            "cal":           config.TOWN_CAL_REGEN           * config.TOWN_ENDOWMENT_START_TURNS,
            "teja":          config.TOWN_TEJA_REGEN          * config.TOWN_ENDOWMENT_START_TURNS,
        }
        # Units of the reserve the treasury paid for (the Governor's stimulus food):
        # when the reserve sells them, the money is the Crown's, not the countryside's
        # (Town.sell_reserve; collected into the treasury at engine step 10b).
        self.crown_stock: Dict[str, float] = {}
        self.crown_sales: float = 0.0

        self.labour_pool: int = int(population * config.LABOUR_FRACTION)

        self.tax_collected: float       = 0.0
        self.tax_history:   List[float] = []

        self.demand_history: Dict[str, List[float]] = {
            g: [] for g in RETAIL_GOODS
        }

        self.agents: List["Agent"] = []

        # ── Housing capacity (Phase B will manage this dynamically) ───────────
        # Set to a large stub so growth is not blocked before Housing buildings
        # are implemented.  Phase B lowers this to a real tracked capacity.
        self.housing_capacity: int = config.TOWN_HOUSING_CAPACITY_DEFAULT

        # ── Population strata & happiness ─────────────────────────────────────
        # Three wealth tiers.  strata_fracs is mutable: the promotion system
        # shifts shares as strata accumulate sustained savings surpluses.
        # Shares always sum to 1.0; each has a config-defined floor and ceiling.
        self.strata_fracs: Dict[str, float] = {
            "poor":   config.STRATA_POOR_SHARE,
            "middle": config.STRATA_MIDDLE_SHARE,
            "high":   config.STRATA_HIGH_SHARE,
        }
        # Consecutive turns each stratum has been above the promotion threshold
        self._strata_at_cap_turns: Dict[str, int] = {
            "poor": 0, "middle": 0, "high": 0,
        }
        # happiness starts neutral so the first few turns aren't artificially good.
        self.strata_happiness: Dict[str, float] = {
            "poor":   0.70,
            "middle": 0.70,
            "high":   0.70,
        }
        self.happiness:         float       = 0.70   # the contentment of the city ("contento" on the pages); the code keeps the old name
        self.happiness_history: List[float] = []

        # Per-stratum demand and fill tracking (populated by update_happiness()).
        # Keyed as {'poor': {'grain': 20.0, ...}, 'middle': {...}, 'high': {...}}
        self.strata_demand: Dict[str, Dict[str, float]] = {
            "poor":   {},
            "middle": {},
            "high":   {},
        }
        self.strata_filled: Dict[str, Dict[str, float]] = {
            "poor":   {},
            "middle": {},
            "high":   {},
        }

        # Last demand dict produced by consumer_demand() — used by update_happiness().
        self._last_demand: Dict[str, float] = {}
        self._subst_spill: Dict[str, float] = {}    # demand moved to a substitute on price, units of the good
        self._class_frac: Dict[str, Dict[str, float]] = {}   # each class's share of each good's demand this turn
        self.class_bought: Dict[str, Dict[str, float]] = {}  # what each class bought of each good, for itself
        self.class_substituted: Dict[str, Dict[str, float]] = {}   # each class's need of a good met by its substitute
        self.substituted: Dict[str, float] = {}     # units of a good's need met by its substitute this turn

        # ── Strata consumer gold pools (Option B circular-flow model) ─────────
        # Each stratum holds a gold balance that sources from wages/profits and
        # is drawn down by consumer purchases during market.clear().
        # Replenished at end of each turn; caps prevent unlimited accumulation.
        self.strata_gold: Dict[str, float] = {
            "poor":   config.STRATA_GOLD_SEED_POOR,
            "middle": config.STRATA_GOLD_SEED_MIDDLE,
            "high":   config.STRATA_GOLD_SEED_HIGH,
        }
        # The fleet's people (E42, PLAN_FLEET_WATER_ABASTO_CENSOS.md §2): sailors, soldiers, passengers and
        # fleet merchants ashore while the fleet is in. Not population: they buy, lodge and leave.
        # fleet_stake is what each class's visitors brought from abroad and have not yet spent.
        self.fleet_people: Dict[str, float] = {"poor": 0.0, "middle": 0.0, "high": 0.0}
        self.fleet_stake:  Dict[str, float] = {"poor": 0.0, "middle": 0.0, "high": 0.0}
        # Rent that changed hands this turn, poor and middle to high (set by allocate_strata_income)
        self.rent_paid_this_turn: float = 0.0
        # Per-turn income breakdown for display (set by allocate_strata_income)
        self.strata_income_this_turn: Dict[str, float] = {
            "poor": 0.0, "middle": 0.0, "high": 0.0,
        }
        # How much each stratum actually spent on consumer goods this turn
        self.strata_spent_this_turn: Dict[str, float] = {
            "poor": 0.0, "middle": 0.0, "high": 0.0,
        }

        # Consecutive turns the city has been in emigration territory
        self._emigration_turns: int = 0

        # ── F2.2 — Housing pressure / slum tracking ───────────────────────────
        # slum_index is computed as a property; no stored field needed.
        # Tracks rent pressure-adjusted capacity modifier applied by sanitation.
        # sanitation can reduce effective slum pressure over time (F2.3).
        self._slum_pressure_adjust: float = 0.0   # cumulative sanitation bonus (+= each turn)

        # ── F2.3 — Disease outbreak state ─────────────────────────────────────
        self.disease_outbreak_turns: int   = 0    # turns remaining in active outbreak
        self.disease_penalty:        float = 0.0  # current labour penalty (0.0–1.0)
        self._disease_log: List[str] = []          # event messages for this turn

    # ------------------------------------------------------------------
    # Option B: Strata income allocation + consumer spending budget
    # ------------------------------------------------------------------

    # ── F2.2 — Slum / rent pressure properties ───────────────────────────────

    @property
    def slum_index(self) -> float:
        """
        Fraction of population living in overflow (slum) conditions.

        slum_index = max(0, population − housing_capacity) / population

        0.0 = everyone housed; 1.0 = entire population homeless.
        Drives happiness penalties, disease risk, and worker penalties.
        """
        lodged = self.population + self.fleet_lodged
        overflow = max(0, lodged - self.housing_capacity)
        return overflow / max(1, lodged)

    # ── The fleet's people (E42) ─────────────────────────────────────────────

    @property
    def fleet_ashore(self) -> float:
        """How many of the fleet's people are in the city (0 when the fleet is away)."""
        return sum((getattr(self, "fleet_people", None) or {}).values())   # getattr: a world saved before E42

    @property
    def fleet_lodged(self) -> float:
        """The fleet's people who sleep ashore and so need a roof (FLEET_LODGED_SHARE)."""
        return self.fleet_ashore * config.FLEET_LODGED_SHARE

    def fleet_buying(self, cls: str) -> float:
        """The fleet's people of class `cls` who still buy: those whose class's stake is not spent.
        Once it is, they stay ashore (and lodge) but buy nothing more (QA 2026-12-16, F2)."""
        people = (getattr(self, "fleet_people", None) or {}).get(cls, 0.0)
        stake = (getattr(self, "fleet_stake", None) or {}).get(cls, 0.0)
        return people if stake > 1e-9 else 0.0

    def consumers(self, cls: str) -> float:
        """People who buy as class `cls` this turn: its residents and the fleet's visitors still buying."""
        return self.population * self.strata_fracs.get(cls, 0.0) + self.fleet_buying(cls)

    def residents_share(self, cls: str) -> float:
        """The residents' share of what class `cls` buys (1.0 with no visitor buying): by headcount, or,
        with the needs on, by the value each asked this turn (needs.demand; N4: residents with money ask
        more than the visitors, QA r2)."""
        if config.NEEDS_DEMAND:
            by_value = (getattr(self, "needs_resident_share", None) or {}).get(cls)
            if by_value is not None:
                return by_value
        n = self.consumers(cls)
        return self.population * self.strata_fracs.get(cls, 0.0) / n if n > 0 else 1.0

    @property
    def consumer_population(self) -> float:
        """Everyone who buys in the plaza this turn: residents and the fleet's people still buying."""
        return self.population + sum(self.fleet_buying(c) for c in self.strata_fracs)

    def consumer_fracs(self) -> Dict[str, float]:
        """Each class's share of the buyers. With no visitor buying it is strata_fracs itself."""
        if self.consumer_population <= self.population:
            return self.strata_fracs
        tot = max(1e-9, self.consumer_population)
        return {c: self.consumers(c) / tot for c in self.strata_fracs}

    def _fleet_books(self) -> None:
        """A world saved before E42 has no fleet books: open them empty."""
        if not hasattr(self, "fleet_people"):
            self.fleet_people = {"poor": 0.0, "middle": 0.0, "high": 0.0}
            self.fleet_stake = {"poor": 0.0, "middle": 0.0, "high": 0.0}

    def fleet_land(self, stay_turns: int) -> float:
        """The fleet's people come ashore: FLEET_PEOPLE by FLEET_PEOPLE_SHARE, each class with a stake
        for the stay (FLEET_PURSE_PER_HEAD a turn) put into its purse. Returns the money brought; the
        caller records it as coming from abroad."""
        self._fleet_books()
        if self.fleet_ashore > 0:
            return 0.0
        brought = 0.0
        for c, share in config.FLEET_PEOPLE_SHARE.items():
            n = config.FLEET_PEOPLE * share
            stake = n * config.FLEET_PURSE_PER_HEAD[c] * max(1, int(stay_turns))
            self.fleet_people[c] = n
            self.fleet_stake[c] = stake
            self.strata_gold[c] += stake
            brought += stake
        return brought

    def fleet_spent(self) -> None:
        """After the market: the visitors' share of each class's spending (residents_share) comes out of
        their stake. The class's purse is one purse; this only keeps count of what they still hold."""
        self._fleet_books()
        # The residents' share as the market saw it, before a stake spent this turn stops its visitors
        # buying: this turn's contentment reads it (QA 2026-12-16, R1).
        self.market_resident_share = {c: self.residents_share(c) for c in self.strata_fracs}
        spent = getattr(self, "strata_spent_this_turn", None) or {}
        for c in self.fleet_people:
            n = self.fleet_buying(c)
            if n <= 0:
                continue
            share = 1.0 - self.market_resident_share[c] if config.NEEDS_DEMAND else n / max(1e-9, self.consumers(c))
            self.fleet_stake[c] = max(0.0, self.fleet_stake[c] - spent.get(c, 0.0) * share)

    def fleet_sail(self) -> float:
        """The fleet sails and its people with it, taking what is left of their stake (never more
        than the class's purse holds). Returns the money taken; the caller records it as leaving."""
        self._fleet_books()
        if self.fleet_ashore <= 0:
            return 0.0
        taken = 0.0
        for c in self.fleet_people:
            out = min(max(0.0, self.fleet_stake[c]), max(0.0, self.strata_gold[c]))
            self.strata_gold[c] -= out
            taken += out
            self.fleet_people[c] = 0.0
            self.fleet_stake[c] = 0.0
        return taken

    @property
    def rent_pressure(self) -> float:
        """
        Housing demand pressure: population / housing_capacity.

        < 1.0 = surplus housing (rents stable / falling).
        > 1.0 = housing shortage (rents rising, slums forming).
        """
        return (self.population + self.fleet_lodged) / max(1, self.housing_capacity)

    @property
    def rent_per_turn(self) -> float:
        """
        Rent of one household for one turn (charged in charge_rent).

        rent_per_turn = RENT_BASE × rent_pressure^1.5   (a turn of market is a week: E13)
        Rises super-linearly when housing is scarce.
        """
        return config.RENT_BASE * (self.rent_pressure ** config.RENT_PRESSURE_EXPONENT)

    def charge_rent(self, households: float) -> float:
        """Move one turn's rent for `households` waged households from the poor and the
        middle stratum to the high stratum. Returns what was actually paid."""
        due = max(0.0, households) * self.rent_per_turn
        payers = ("poor", "middle")
        held = sum(max(0.0, self.strata_gold[s]) for s in payers)
        due = min(due, held * config.RENT_MAX_SHARE_OF_PURSE)
        if due <= 0 or held <= 0:
            return 0.0
        paid = 0.0
        for s in payers:
            share = due * max(0.0, self.strata_gold[s]) / held
            self.strata_gold[s] -= share
            paid += share
        self.strata_gold["high"] += paid
        return paid

    @property
    def consumer_budget(self) -> float:
        """Total gold available across all strata for consumer spending this turn."""
        return max(0.0, sum(self.strata_gold.values()))

    def crown_pay(self) -> Dict[str, float]:
        """What the Crown sends this turn for the plaza, by who is finally paid from it."""
        scale = 1.0
        if config.CROWN_ENDOWMENT_SCALES_DOWN:
            scale = min(1.0, self.population / max(1, config.DEMAND_SCALE_POP))
        return {"poor": config.CROWN_ENDOWMENT_POOR * scale,
                "middle": config.CROWN_ENDOWMENT_MIDDLE * scale,
                "high": config.CROWN_ENDOWMENT_HIGH * scale}

    def allocate_strata_income(
        self,
        wages_paid:     float = 0.0,
        agent_profits:  float = 0.0,
        military_spend: float = 0.0,
        employed:       Optional[float] = None,
        paid:           Optional[Dict[str, float]] = None,
    ) -> float:
        """
        Credit each stratum's gold pool with income earned this turn.
        Returns total overflow PoE above stratum caps (routed to governor treasury).

        Called by engine AFTER step 11 (pay_workers), so these funds are
        available for NEXT turn's consumption (1-turn wage-lag).

        Income sources:
          Poor   ← wages_paid + CROWN_ENDOWMENT_POOR
                   + own_account × SUBSISTENCE_INCOME_RATE  (people living by their own work)
          Middle ← military_spend × MILITARY_PAY_MIDDLE_FRAC
                   + CROWN_ENDOWMENT_MIDDLE
          High   ← agent_profits × AGENT_PROFIT_HIGH_FRAC
                   + CROWN_ENDOWMENT_HIGH
        """
        # New path (ledger.py): `paid` holds what each stratum was actually paid
        # this turn (wages, storage, soldiers' pay, house profits ...) and
        # `employed` is a head-count. Subsistence comes from CAMPO and the
        # endowment from CORONA: both are money entering the city.
        if employed is None:
            employed = wages_paid / max(config.WORKER_UPKEEP, 0.01)
        employable  = int(self.population * config.LABOUR_FRACTION)
        # Not on any house's payroll. In 1600 that is most of the town, not a failure:
        # own-account work, household labour, day work at the docks (ruling E10).
        own_account = max(0.0, float(employable) - employed)

        # Subsistence: minimal PoE floor (reduces inflation) + supply-side goods
        # They produce basic food and raw goods for themselves and for sale.
        subsistence_poe  = own_account * config.SUBSISTENCE_INCOME_FLOOR
        grain_produced   = own_account * config.SUBSISTENCE_GRAIN_RATE
        fish_produced    = own_account * config.SUBSISTENCE_FISH_RATE
        livestock_prod   = own_account * config.SUBSISTENCE_LIVESTOCK_RATE
        sugarcane_prod   = own_account * config.SUBSISTENCE_SUGARCANE_RATE
        self.endowment["grain"]      = (
            self.endowment.get("grain", 0.0) + grain_produced
        )
        self.endowment["fresh_fish"] = (
            self.endowment.get("fresh_fish", 0.0) + fish_produced
        )
        self.endowment["livestock"]  = (
            self.endowment.get("livestock", 0.0) + livestock_prod
        )
        self.endowment["sugar_cane"] = (
            self.endowment.get("sugar_cane", 0.0) + sugarcane_prod
        )
        # Track subsistence totals for UI (Economía tab: produced column)
        self._subsistence_this_turn: dict = {
            "grain":      round(grain_produced, 2),
            "fresh_fish": round(fish_produced,  2),
            "livestock":  round(livestock_prod, 2),
            "sugar_cane": round(sugarcane_prod, 2),
        }

        paid = paid or {}
        if config.SITUADO_VIA_TREASURY:
            # The Governor has already paid it out of the treasury; it arrives inside `paid`.
            _crown_pay = {"poor": 0.0, "middle": 0.0, "high": 0.0}
        else:
            _crown_pay = self.crown_pay()
            ledger.outside(ledger.CORONA, sum(_crown_pay.values()), "crown endowment")
        poor_income   = paid.get("poor", 0.0)   + _crown_pay["poor"] + subsistence_poe
        middle_income = paid.get("middle", 0.0) + _crown_pay["middle"]
        high_income   = paid.get("high", 0.0)   + _crown_pay["high"]
        ledger.outside(ledger.CAMPO, subsistence_poe, "subsistence income")

        self.strata_income_this_turn = {
            "poor":   round(poor_income,   2),
            "middle": round(middle_income, 2),
            "high":   round(high_income,   2),
        }

        overflow_total: float = 0.0
        for stratum, income in (
            ("poor",   poor_income),
            ("middle", middle_income),
            ("high",   high_income),
        ):
            # No cap: what a stratum earns stays with it (see config note).
            self.strata_gold[stratum] = self.strata_gold[stratum] + income
            # ── Stratum overflow → governor treasury ─────────────────────
            # Excess savings above the cap represent surplus capital that
            # cannot be absorbed by the stratum's consumption.  Rather than
            # discarding it, we return it to the engine so the governor can
            # recirculate it as production subsidies, loans, or investment.

        # ── Rent (UNITS_AND_TIME row 8, ruled 2026-12-04: charge it) ────────────
        # One rent a turn for each waged household, paid by the poor and the middle
        # stratum from what they hold and received by the high stratum, who own the
        # houses. Money only changes hands inside the town: the money stock is untouched.
        self.rent_paid_this_turn = self.charge_rent(employed)

        # ── Stratum promotion ────────────────────────────────────────────────
        # Each turn, check if a stratum's savings pool is nearly full (≥ fullness
        # threshold) for enough consecutive turns.  If so, a small fraction of
        # that stratum "graduates" to the next tier up.  This shifts
        # self.strata_fracs, which changes the composition of demand, the labour
        # pool, and the happiness composite — all in historically accurate ways.
        # Fullness is money per head (Daniel, 2026-12-16): the residents' money (not what the fleet's
        # people hold) over their number, against the cap's money per head at the town's usual size
        # (the cap over the class's share of DEMAND_SCALE_POP). A pool read whole made a shrinking class
        # look ever richer, and promoted it again (ECONOMY_JOURNAL.md, 2026-12-16).
        promotions: List[str] = []
        stake = getattr(self, "fleet_stake", None) or {}
        for from_s, to_s in (("poor", "middle"), ("middle", "high")):
            frac_from = self.strata_fracs[from_s]
            pop_from  = self.population * frac_from
            if pop_from < 1:
                continue
            own = max(0.0, self.strata_gold[from_s] - stake.get(from_s, 0.0))
            mark = self._promote_mark(from_s)
            pool_fullness = (own / pop_from) / mark
            if pool_fullness >= config.STRATA_PROMOTE_FULLNESS:
                self._strata_at_cap_turns[from_s] += 1
            else:
                self._strata_at_cap_turns[from_s] = 0

            if self._strata_at_cap_turns[from_s] >= config.STRATA_PROMOTE_STREAK:
                # Compute how much of from_s fraction can be promoted
                promote_frac = frac_from * config.STRATA_PROMOTE_RATE
                new_from     = frac_from - promote_frac
                new_to       = self.strata_fracs[to_s] + promote_frac

                # Apply floors and ceilings
                if new_from < config.STRATA_PROMOTE_MIN_FRAC:
                    promote_frac = frac_from - config.STRATA_PROMOTE_MIN_FRAC
                    new_from     = config.STRATA_PROMOTE_MIN_FRAC
                    new_to       = self.strata_fracs[to_s] + promote_frac
                if to_s == "high" and new_to > config.STRATA_PROMOTE_MAX_HIGH:
                    new_to = config.STRATA_PROMOTE_MAX_HIGH
                    promote_frac = new_to - self.strata_fracs[to_s]
                    new_from = frac_from - promote_frac

                if promote_frac > 0.0001:
                    self.strata_fracs[from_s] = round(new_from, 4)
                    self.strata_fracs[to_s]   = round(new_to,   4)
                    # Normalise all three to ensure sum = 1.0
                    total = sum(self.strata_fracs.values())
                    for s in self.strata_fracs:
                        self.strata_fracs[s] = round(self.strata_fracs[s] / total, 4)
                    self._strata_at_cap_turns[from_s] = 0
                    # The promoted take their share of the class's money with them (inside the town).
                    moved = own * min(1.0, promote_frac / frac_from)
                    self.strata_gold[from_s] -= moved
                    self.strata_gold[to_s]   += moved
                    n_promoted = int(self.population * promote_frac)
                    promotions.append(
                        f"{n_promoted} personas ({from_s}→{to_s}, "
                        f"nueva fracción {to_s}: {self.strata_fracs[to_s]:.3f})"
                    )

        # Store last promotion events for engine logging
        self._last_promotions: List[str] = promotions
        return round(overflow_total, 2)

    @staticmethod
    def _promote_mark(cls: str) -> float:
        """The money per head of a class's savings cap at the town's usual size (promotion reads it)."""
        cap = {"poor": config.STRATA_SAVINGS_CAP_POOR, "middle": config.STRATA_SAVINGS_CAP_MIDDLE,
               "high": config.STRATA_SAVINGS_CAP_HIGH}[cls]
        usual = {"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE,
                 "high": config.STRATA_HIGH_SHARE}[cls]
        return max(1.0, cap) / max(1.0, usual * config.DEMAND_SCALE_POP)

    def promotion_reserve(self, cls: str) -> float:
        """The money a class's residents must hold for some of them to rise to the class above
        (STRATA_PROMOTE_FULLNESS of the cap's money per head, for each of them); 0 for the high."""
        if cls == "high":
            return 0.0
        return float(config.STRATA_PROMOTE_FULLNESS) * self._promote_mark(cls) * self.population * self.strata_fracs.get(cls, 0.0)

    def deduct_consumer_spend(self, total_spent: float) -> None:
        """
        Deduct total_spent from strata pools proportionally by current balance.
        Called by market._fill_consumer_demand after completing the fill loop.
        Records per-stratum spending in strata_spent_this_turn.
        """
        total_gold = sum(self.strata_gold.values())
        self.strata_spent_this_turn = {"poor": 0.0, "middle": 0.0, "high": 0.0}

        if total_gold <= 0 or total_spent <= 0:
            return

        actual_spent = min(total_spent, total_gold)
        left = actual_spent
        for stratum in ("poor", "middle", "high"):
            # Exact, not rounded to the cent: the sellers receive the exact amount, so a
            # rounded draw made or destroyed up to 0.015 PoE a turn. The last takes the rest.
            draw = left if stratum == "high" else actual_spent * self.strata_gold[stratum] / total_gold
            draw = min(draw, self.strata_gold[stratum])
            left -= draw
            self.strata_gold[stratum] -= draw
            self.strata_spent_this_turn[stratum] = draw

    # ------------------------------------------------------------------
    # Turn actions
    # ------------------------------------------------------------------

    def regenerate(
        self,
        cotton_mult:              float = 1.0,
        sanitation_effectiveness: float = 0.0,
    ) -> None:
        """
        Replenish Town endowment each turn.

        raw_cotton: backstop only — CottonFarmers are the primary supply.
        cloth: tiny startup buffer — Mills take over from Turn 2.
        """
        rc_base = config.TOWN_COTTON_REGEN * cotton_mult
        rc_cap  = config.TOWN_COTTON_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS

        self.endowment["raw_cotton"] = min(
            self.endowment.get("raw_cotton", 0) + rc_base,
            rc_cap,
        )

        cloth_cap = config.TOWN_CLOTH_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["cloth"] = min(
            self.endowment.get("cloth", 0) + config.TOWN_CLOTH_REGEN,
            cloth_cap,
        )

        # ── Spirits chain backstops ──────────────────────────────────────
        sc_cap = config.TOWN_SUGAR_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["sugar_cane"] = min(
            self.endowment.get("sugar_cane", 0) + config.TOWN_SUGAR_REGEN,
            sc_cap,
        )
        mol_cap = config.TOWN_MOLASSES_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["molasses"] = min(
            self.endowment.get("molasses", 0) + config.TOWN_MOLASSES_REGEN,
            mol_cap,
        )

        # ── Tobacco chain backstops ──────────────────────────────────────
        tbl_cap = config.TOWN_TOBACCO_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["tobacco_leaf"] = min(
            self.endowment.get("tobacco_leaf", 0) + config.TOWN_TOBACCO_REGEN,
            tbl_cap,
        )
        ct_cap = config.TOWN_CURED_TOBACCO_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["cured_tobacco"] = min(
            self.endowment.get("cured_tobacco", 0) + config.TOWN_CURED_TOBACCO_REGEN,
            ct_cap,
        )

        # ── Cacao chain backstops ────────────────────────────────────────
        cb_cap = config.TOWN_CACAO_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["cacao_beans"] = min(
            self.endowment.get("cacao_beans", 0) + config.TOWN_CACAO_REGEN,
            cb_cap,
        )
        cp_cap = config.TOWN_CACAO_PASTE_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["cacao_paste"] = min(
            self.endowment.get("cacao_paste", 0) + config.TOWN_CACAO_PASTE_REGEN,
            cp_cap,
        )

        # ── Grain food chain backstops (scaled by city_tier) ────────────
        # Aldea=1.0×, Villa=1.5×, Ciudad=2.0×, Ciudad Mayor=2.5×, Metrópoli=3.0×
        # Tier multiplier gives the Crown a larger endowment role as the city
        # grows and a single farmer can no longer meet household grain demand.
        _TIER_FOOD_MULT = (1.0, 1.5, 2.0, 2.5, 3.0)
        food_tier_mult = _TIER_FOOD_MULT[min(self.city_tier, len(_TIER_FOOD_MULT) - 1)]

        gr_regen = config.TOWN_GRAIN_REGEN * food_tier_mult
        gr_cap   = gr_regen * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["grain"] = min(
            self.endowment.get("grain", 0) + gr_regen,
            gr_cap,
        )
        fl_regen = config.TOWN_FLOUR_REGEN * food_tier_mult
        fl_cap   = fl_regen * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["flour"] = min(
            self.endowment.get("flour", 0) + fl_regen,
            fl_cap,
        )

        # ── Meat food chain backstops (scaled by city_tier) ──────────────
        lv_regen = config.TOWN_LIVESTOCK_REGEN * food_tier_mult
        lv_cap   = lv_regen * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["livestock"] = min(
            self.endowment.get("livestock", 0) + lv_regen,
            lv_cap,
        )
        cm_regen = config.TOWN_CURED_MEAT_REGEN * food_tier_mult
        cm_cap   = cm_regen * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["cured_meat"] = min(
            self.endowment.get("cured_meat", 0) + cm_regen,
            cm_cap,
        )

        # ── Fish food chain backstops (scaled by city_tier) ──────────────
        ff_regen = config.TOWN_FRESH_FISH_REGEN * food_tier_mult
        ff_cap   = ff_regen * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["fresh_fish"] = min(
            self.endowment.get("fresh_fish", 0) + ff_regen,
            ff_cap,
        )
        sf_regen = config.TOWN_SALTED_FISH_REGEN * food_tier_mult
        sf_cap   = sf_regen * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["salted_fish"] = min(
            self.endowment.get("salted_fish", 0) + sf_regen,
            sf_cap,
        )

        # ── Indigo chain backstops (Magdalena inflow) ───────────────────
        ri_cap = config.TOWN_RAW_INDIGO_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["raw_indigo"] = min(
            self.endowment.get("raw_indigo", 0) + config.TOWN_RAW_INDIGO_REGEN,
            ri_cap,
        )
        ic_cap = config.TOWN_INDIGO_CAKE_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["indigo_cake"] = min(
            self.endowment.get("indigo_cake", 0) + config.TOWN_INDIGO_CAKE_REGEN,
            ic_cap,
        )

        # ── Quina chain backstops (Magdalena inflow) ────────────────────
        qb_cap = config.TOWN_QUININE_BARK_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["quinine_bark"] = min(
            self.endowment.get("quinine_bark", 0) + config.TOWN_QUININE_BARK_REGEN,
            qb_cap,
        )
        dq_cap = config.TOWN_DRIED_QUINA_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["dried_quina"] = min(
            self.endowment.get("dried_quina", 0) + config.TOWN_DRIED_QUINA_REGEN,
            dq_cap,
        )

        # ── Gold chain backstops (Magdalena inflow) ─────────────────────
        gd_cap = config.TOWN_GOLD_DUST_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["gold_dust"] = min(
            self.endowment.get("gold_dust", 0) + config.TOWN_GOLD_DUST_REGEN,
            gd_cap,
        )
        gb_cap = config.TOWN_GOLD_BAR_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["gold_bar"] = min(
            self.endowment.get("gold_bar", 0) + config.TOWN_GOLD_BAR_REGEN,
            gb_cap,
        )

        # ── Iron & Tools chain backstops ────────────────────────────────
        io_cap = config.TOWN_IRON_ORE_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["iron_ore"] = min(
            self.endowment.get("iron_ore", 0) + config.TOWN_IRON_ORE_REGEN,
            io_cap,
        )
        ii_cap = config.TOWN_IRON_INGOTS_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["iron_ingots"] = min(
            self.endowment.get("iron_ingots", 0) + config.TOWN_IRON_INGOTS_REGEN,
            ii_cap,
        )
        # Tools trickle in as imports — minimal backstop so capital loop can start
        to_cap = config.TOWN_TOOLS_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["tools"] = min(
            self.endowment.get("tools", 0) + config.TOWN_TOOLS_REGEN,
            to_cap,
        )

        # ── Construction Materials backstops (Phase 1) ───────────────────
        tl_cap = config.TOWN_TIMBER_LOG_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["timber_log"] = min(
            self.endowment.get("timber_log", 0) + config.TOWN_TIMBER_LOG_REGEN,
            tl_cap,
        )
        cl_cap = config.TOWN_CLAY_REGEN * config.TOWN_ENDOWMENT_CAP_TURNS
        self.endowment["clay"] = min(
            self.endowment.get("clay", 0) + config.TOWN_CLAY_REGEN,
            cl_cap,
        )
        # ── The royal depot's goods: cut_timber, fired_brick, piedra, cal, teja ──
        # The countryside's backstop tops its own units up to regen ×
        # TOWN_ENDOWMENT_CAP_TURNS and no further; the depot's units (crown_stock,
        # bought at engine step 0b up to depot_cap) are kept beside them, never cut back.
        for _good, _regen in config.TOWN_DEPOT_GOODS.items():
            _have = self.countryside_held(_good)
            _free_cap = _regen * config.TOWN_ENDOWMENT_CAP_TURNS
            if _have < _free_cap:
                self.endowment[_good] = self.endowment.get(_good, 0.0) + min(_regen, _free_cap - _have)

    def depot_cap(self, good: str) -> float:
        """Most of a depot good the reserve holds: what the royal depot (engine step 0b)
        buys up to and what Town.regenerate keeps. One cap, so nothing bought is discarded.
        Never below the most one housing tier draws of the good (GOV_HOUSING_MATERIAL_COSTS),
        or that tier could never be built (Casas Grandes: 40 fired_brick against 2 x 6 x 3 = 36)."""
        if good not in config.TOWN_DEPOT_GOODS:
            return 0.0
        regen = config.TOWN_DEPOT_GOODS[good]
        tier_need = max((float(bill.get(good, 0.0)) for bill in config.GOV_HOUSING_MATERIAL_COSTS.values()), default=0.0)
        return float(max(regen * config.TOWN_ENDOWMENT_CAP_TURNS * config.TOWN_DEPOT_CAP_MULT, tier_need))

    # ── Who sold what leaves the reserve ─────────────────────────────────────
    def add_crown_stock(self, good: str, qty: float) -> None:
        """`qty` units the treasury paid for went into the reserve (the caller adds them to
        the endowment and pays for them)."""
        if qty > 0:
            cs = self.__dict__.setdefault("crown_stock", {})
            cs[good] = cs.get(good, 0.0) + float(qty)

    def crown_held(self, good: str) -> float:
        """Units of `good` in the reserve that the treasury paid for (a cap may have cut the reserve)."""
        cs = self.__dict__.setdefault("crown_stock", {})
        return max(0.0, min(float(cs.get(good, 0.0)), float(self.endowment.get(good, 0.0))))

    def countryside_held(self, good: str) -> float:
        """Units of `good` in the reserve that the countryside put there (its regen backstop)."""
        return max(0.0, float(self.endowment.get(good, 0.0)) - self.crown_held(good))

    def for_sale(self, good: str) -> float:
        """Units of `good` the reserve may sell to houses and households. The royal depot's
        units (config.TOWN_DEPOT_GOODS bought at engine step 0b) are the Governor's, kept for
        his housing, and never sold: only the countryside's units of those goods are."""
        if good in config.TOWN_DEPOT_GOODS:
            return self.countryside_held(good)
        return max(0.0, float(self.endowment.get(good, 0.0)))

    def draw_for_crown(self, good: str, qty: float) -> None:
        """The Governor's works take `qty` of `good` from the reserve, his own units first."""
        cs = self.__dict__.setdefault("crown_stock", {})
        own = self.crown_held(good)
        if good in cs or own > 0:
            cs[good] = max(0.0, own - float(qty))
        self.endowment[good] = max(0.0, float(self.endowment.get(good, 0.0)) - float(qty))

    def sell_reserve(self, good: str, qty: float, price: float) -> float:
        """`qty` units of `good` leave the reserve at `price` (call before taking them out of
        the endowment). The treasury's units go first: their money is the Crown's, held in
        crown_sales until engine step 10b pays it into the treasury. Returns the value of
        the rest, sold by the countryside: the caller records it as CAMPO.
        A depot good's units are never sold (for_sale): what is sold is the countryside's."""
        if good in config.TOWN_DEPOT_GOODS:
            return float(qty) * price
        cs = self.__dict__.setdefault("crown_stock", {})
        own = min(float(cs.get(good, 0.0)), max(0.0, float(self.endowment.get(good, 0.0))))  # a cap may have cut the reserve
        crown = max(0.0, min(float(qty), own))
        if crown > 0 or good in cs:
            cs[good] = own - crown
            self.crown_sales = float(getattr(self, "crown_sales", 0.0)) + crown * price
        return (float(qty) - crown) * price

    def take_crown_sales(self) -> float:
        """What the reserve took for the treasury's stock since the last call (engine step 10b)."""
        v = float(getattr(self, "crown_sales", 0.0))
        self.crown_sales = 0.0
        return v

    def pay_crown_sales(self, governor: Any, turn_log: dict) -> float:
        """Engine step 10b: the reserve sold stock the treasury had paid for (sell_reserve);
        that money is the Crown's and goes to the treasury, with an event. Returns it."""
        v = self.take_crown_sales()
        if v > 0:
            governor.treasury += v
            turn_log.setdefault("events", []).append({"name": "CROWN", "description":
                f"La reserva vendió existencias pagadas por el tesoro: +{v:.1f} PoE al tesoro."})
        return v

    def depot_receive(self, good: str, qty: float) -> None:
        """The royal depot's purchase (engine step 0b): into the reserve, and the Crown's
        (crown_stock: never sold to houses). The engine pays for it from the treasury."""
        self.endowment[good] = self.endowment.get(good, 0.0) + qty
        self.add_crown_stock(good, qty)

    def apply_labour_modifier(
        self,
        labour_mult:              float = 1.0,
        sanitation_effectiveness: float = 0.0,
    ) -> None:
        base         = int(self.population * config.LABOUR_FRACTION)
        san_bonus    = sanitation_effectiveness * config.GOV_SANITATION_LABOUR_BOOST
        boosted_base = int(base * (1.0 + san_bonus))

        # ── Happiness → labour productivity adjustment ─────────────────────
        # Well-fed, housed workers are more productive; hungry ones absent more.
        h = self.happiness
        if h > config.HAPPINESS_HIGH_THRESHOLD:
            happiness_mult = 1.0 + config.HAPPINESS_LABOUR_HIGH
        elif h > config.HAPPINESS_LOW_THRESHOLD:
            happiness_mult = 1.0
        elif h > config.HAPPINESS_CRIT_THRESHOLD:
            happiness_mult = 1.0 + config.HAPPINESS_LABOUR_LOW   # negative value
        else:
            happiness_mult = 1.0 + config.HAPPINESS_LABOUR_CRIT  # larger negative
        # ──────────────────────────────────────────────────────────────────────

        # F2.2 — slum labour penalty (applied after happiness multiplier)
        slum_mult = 1.0
        if self.slum_index >= config.SLUM_THRESHOLD_HIGH:
            slum_mult = max(0.7, 1.0 - config.SLUM_WORKER_PENALTY)

        # F2.3 — disease outbreak penalty
        disease_mult = max(0.0, 1.0 - self.disease_penalty)

        self.labour_pool = max(0, int(
            boosted_base * labour_mult * happiness_mult * slum_mult * disease_mult
        ))

    # ------------------------------------------------------------------
    # City tier (read-only derived property)
    # ------------------------------------------------------------------

    @property
    def city_tier(self) -> int:
        """
        Returns 0–4 based on current population.
        Tier gates available chains, agent slots, and growth rate.

          0  Aldea      < 1,500
          1  Villa      1,500–3,999
          2  Ciudad     4,000–7,999
          3  C. Mayor   8,000–14,999
          4  Metrópoli  ≥ 15,000
        """
        p = self.population
        thresholds = config.CITY_TIER_THRESHOLDS   # (0, 1500, 4000, 8000, 15000)
        for tier in range(len(thresholds) - 1, -1, -1):
            if p >= thresholds[tier]:
                return tier
        return 0

    @property
    def tier_name(self) -> str:
        return ("Aldea", "Villa", "Ciudad", "Ciudad Mayor", "Metrópoli")[self.city_tier]

    # ------------------------------------------------------------------
    # Happiness update — called by engine after market.clear()
    # ------------------------------------------------------------------

    def strata_goods(self) -> Dict[str, list]:
        """Each class's goods for contentment: _STRATA_GOODS, and water first for every class when it is on
        (agua.py: every class drinks)."""
        if not getattr(config, "WATER_ON", False):
            return {s: list(gs) for s, gs in self._STRATA_GOODS.items()}
        return {s: ["water"] + [g for g in gs if g != "water"] for s, gs in self._STRATA_GOODS.items()}

    # Goods scored per stratum.  A good may appear in multiple strata;
    # each stratum's happiness is computed independently from its own basket.
    _STRATA_GOODS: Dict[str, list] = {
        # Cumulative baskets: each stratum consumes its own goods PLUS
        # all goods from lower strata (richer folk still eat bread and fish).
        "poor": [
            "grain", "fresh_fish", "salted_fish", "bread",
            "cloth", "flour", "rum",   # expanded: poor buy fabric, flour and cheap rum
            "clothing",
        ],
        "middle": [
            # inherited from poor
            "grain", "fresh_fish", "salted_fish", "bread",
            "cloth", "flour", "rum", "clothing",
            # middle exclusives
            "cured_meat", "sausages", "smoked_fish",
        ],
        "high": [
            # inherited from poor
            "grain", "fresh_fish", "salted_fish", "bread",
            "cloth", "flour", "rum", "clothing",
            # inherited from middle
            "cured_meat", "sausages", "smoked_fish",
            # high exclusives
            "chocolate", "cigars", "fine_linen", "wine_cask",
        ],
    }

    def update_happiness(self, unmet_demand: Dict[str, float]) -> None:
        """
        Recalculate per-stratum happiness and the weighted overall score.

        Called by SimEngine immediately after market.clear() each turn.
        Uses self._last_demand (set by consumer_demand() this same turn)
        as the total-demand denominator for proportional unmet attribution,
        and STRATA_BASE_DEMAND (from config) to compute each stratum's own
        expected quota.

        What a class got against its basket (ruled 2026-12-04, E20):
          The town bought asked − unmet of each good. That is shared among the
          classes in proportion to their baskets, so each class's fill of a
          good is bought ÷ (the baskets of every class that wants it), capped
          at 1. A good priced out of reach fills nothing. Before, only the
          shortfall at the counter was counted against the basket, so a good
          nobody could afford still scored as partly filled.

        Rolling average window = config.HAPPINESS_ROLL_TURNS:
            new_score = prev × (1 - w) + raw × w,  where w = 1 / window
        """
        w     = 1.0 / max(1, config.HAPPINESS_ROLL_TURNS)
        scale = self.population / max(1, config.DEMAND_SCALE_POP)

        # Each class's basket, and every class's basket together. The rows of STRATA_BASE_DEMAND
        # give each class's share of a good; they are scaled so the classes together want the
        # town's base demand for it (BASE_<GOOD>_DEMAND), as the table's comment says they should
        # (ruled 2026-12-04: the rows summed to more, bread 67 against 40, so a good bought in full
        # could not score full). A good with no row is the town's demand, shared equally among the
        # classes that want it.
        allowed = getattr(self, "allowed_goods", None)
        wants: Dict[str, List[str]] = {}
        for stratum, goods in self.strata_goods().items():
            for g in goods:
                if allowed is None or g in allowed:
                    wants.setdefault(g, []).append(stratum)
        rows = {s: config.STRATA_BASE_DEMAND.get(s, {}) for s in self._STRATA_GOODS}
        baskets: Dict[str, Dict[str, float]] = {s: {} for s in self._STRATA_GOODS}
        all_baskets: Dict[str, float] = {}
        for g, classes in wants.items():
            with_row = [s for s in classes if g in rows[s]]
            row_sum = sum(rows[s][g] for s in with_row)
            target = getattr(config, "BASE_{}_DEMAND".format(g.upper()), None)
            whole = float(target) if target else (row_sum if len(with_row) == len(classes) else self._last_demand.get(g, 0.0))
            rows_part = whole * len(with_row) / len(classes)        # classes without a row take an equal part
            factor = rows_part / row_sum if row_sum > 0 else 0.0
            for s in classes:
                if s in with_row:
                    q = rows[s][g] * factor
                else:
                    q = whole / len(classes)
                baskets[s][g] = round(q * scale, 2)
                all_baskets[g] = all_baskets.get(g, 0.0) + baskets[s][g]

        # N3: with the needs buying, a class's contentment is its needs met (needs.met, needs.contentment);
        # the goods' baskets below are still reckoned for the log (strata_demand, strata_filled).
        goods_met: dict = {}
        met_ = _needs.met(self, goods_met) if config.NEEDS_DEMAND and self.class_bought else None
        if met_ is not None:                       # N5: the goods that met each need, for the turn log
            # Each good's part of the class's usual amount (needs_met's measure, before its cap at 1), the three
            # that met the most, largest first: with three goods or fewer they add up to the need met.
            self.needs_goods = {c: {n: {g: round(v / met_[c][n][1], 3)
                                        for g, v in sorted(row.items(), key=lambda kv: -kv[1])[:3]}
                                    for n, row in by_n.items() if met_[c][n][1] > 0}
                                for c, by_n in goods_met.items()}
        for stratum, b in baskets.items():
            resident_share = (getattr(self, "market_resident_share", None) or {}).get(stratum, self.residents_share(stratum))
            fill_rates:    List[float]        = []
            s_demand:      Dict[str, float]   = {}
            s_filled:      Dict[str, float]   = {}

            for g, demanded in b.items():
                if self.class_bought:
                    # What this class bought with its own purse, and what its substitutes met (E39).
                    # Only the residents' share: the fleet's people buy as the class but are not its contentment.
                    filled = min(demanded, (self.class_bought.get(stratum, {}).get(g, 0.0)
                                 + self.class_substituted.get(stratum, {}).get(g, 0.0)) * resident_share)
                else:
                    bought = max(0.0, self._last_demand.get(g, 0.0) - unmet_demand.get(g, 0.0))
                    bought += self.substituted.get(g, 0.0)     # met by its substitute (config.SUBSTITUTES)
                    share  = min(1.0, bought / all_baskets[g]) if all_baskets[g] > 0 else 1.0
                    filled = demanded * share
                s_demand[g] = demanded
                s_filled[g] = round(filled, 2)

                if demanded > 0.0:
                    fill_rates.append(min(1.0, filled / demanded))
                else:
                    fill_rates.append(1.0)   # no demand → trivially satisfied

            self.strata_demand[stratum] = s_demand
            self.strata_filled[stratum] = s_filled

            raw_score = sum(fill_rates) / len(fill_rates) if fill_rates else 1.0
            if met_ is not None:
                by_need = _needs.contentment(met_.get(stratum, {}))
                raw_score = raw_score if by_need is None else by_need
            prev      = self.strata_happiness[stratum]
            self.strata_happiness[stratum] = round(prev * (1.0 - w) + raw_score * w, 4)

        # Weighted composite — uses self.strata_fracs (mutable via promotion)
        self.happiness = round(
            self.strata_fracs["poor"]   * self.strata_happiness["poor"]
            + self.strata_fracs["middle"] * self.strata_happiness["middle"]
            + self.strata_fracs["high"]   * self.strata_happiness["high"],
            4,
        )
        self.happiness_history.append(self.happiness)
        if met_ is not None:
            self._needs_met_turn(met_, w)

    def _needs_met_turn(self, met_: Dict[str, Dict[str, tuple]], w: float) -> None:
        """N3: each class's share met of each need this turn (needs_met), and the rolling shares of the
        basic needs and of basic food met over the town's people, which growth and leaving read."""
        self.needs_met = {c: {n: round(min(1.0, m / u), 3) for n, (m, u) in row.items() if u > 0} for c, row in met_.items()}
        for attr, needs in (("basic_met", tuple(config.NEEDS_BASIC)), ("food_met", ("basic_food",))):
            raw = _needs.basic_met(met_, self.strata_fracs, needs)
            if raw is None:
                continue
            prev = getattr(self, attr, None)
            if prev is None:
                # Turn 1's market is empty. Leaving starts from a town fed (QA F1); growth starts from what
                # was met, so a town that has not yet bought anything does not grow on it.
                prev = 1.0 if attr == "food_met" else raw
            setattr(self, attr, round(prev * (1.0 - w) + raw * w, 4))

    # ------------------------------------------------------------------
    # Substitution on price (config.SUBSTITUTES; the counter's half is in Market)
    # ------------------------------------------------------------------

    def _apply_food_substitution(self, demand: dict, market_prices: dict) -> dict:
        """
        Move a share of a dear good's demand to its substitute (config.SUBSTITUTES).

        `demand` is the town's demand, {good: qty}. The gap is the good's price against its base,
        divided by the substitute's price against its base: households turn when the good has
        become dear compared with what they would make it from, not when it is dear in itself.
        The moved quantity leaves the good's demand and is kept in self._subst_spill, in units of
        the good, for the market to buy as the substitute right after the good (so the substitute
        is bought before luxuries) and to count toward the good's basket in contentment.
        Returns the reduced demand.
        """
        self._subst_spill = {}
        if int(config.SUBST_DEPTH) < 1:           # no chain to buy along: nobody turns away
            return demand
        allowed = getattr(self, "allowed_goods", None)
        for good, (sub, _units, _meets) in config.SUBSTITUTES.items():
            qty = demand.get(good, 0.0)
            if qty <= 0 or (allowed is not None and (sub not in allowed or good not in allowed)):
                continue
            b_good = BASE_PRICES.get(good, 0.0)
            b_sub = BASE_PRICES.get(sub, 0.0)
            p_good = market_prices.get(good, b_good)
            p_sub = market_prices.get(sub, b_sub)
            if b_good <= 0 or b_sub <= 0 or p_sub <= 0:
                continue
            gap = (p_good / b_good) / (p_sub / b_sub)
            if gap <= config.SUBST_PRICE_GAP:
                continue
            frac = min(config.SUBST_SHIFT_MAX, (gap - config.SUBST_PRICE_GAP) * config.SUBST_SHIFT_RATE)
            moved = qty * frac
            demand[good] = qty - moved
            self._subst_spill[good] = moved
        return demand

    # ------------------------------------------------------------------
    # Who buys what (ruling E39: each class buys from its own purse)
    # ------------------------------------------------------------------

    def class_shares(self) -> Dict[str, Dict[str, float]]:
        """{good: {class: share}} of the town's demand for a good, from the classes' rows of
        STRATA_BASE_DEMAND, each row weighed by how many people the class has (the rows are
        written for the classes at their usual size, DEMAND_SCALE_POP). A good no row names goes
        to the class config.CLASS_BUYER names, or else by headcount."""
        base = {"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE, "high": config.STRATA_HIGH_SHARE}
        fracs = self.consumer_fracs()                # the buyers: residents and the fleet's people (E42)
        out: Dict[str, Dict[str, float]] = {}
        goods = {g for r in config.STRATA_BASE_DEMAND.values() for g in r}
        for g in goods:
            w = {c: config.STRATA_BASE_DEMAND.get(c, {}).get(g, 0.0)
                 * fracs.get(c, 0.0) / max(1e-9, base[c]) for c in base}
            t = sum(w.values())
            if t > 0:
                out[g] = {c: v / t for c, v in w.items()}
        for g, c in config.CLASS_BUYER.items():
            out.setdefault(g, {k: (1.0 if k == c else 0.0) for k in base})
        for g in set(BASE_PRICES) - set(out):
            t = sum(fracs.get(c, 0.0) for c in base)
            out[g] = {c: fracs.get(c, 0.0) / t for c in base} if t > 0 else dict(base)
        return out

    def class_parts(self, demand: Dict[str, float]) -> Dict[str, Dict[str, float]]:
        """{class: {good: qty}}: the demand split among the classes as this turn reckoned it
        (self._class_frac), or by class_shares for a good it did not reckon."""
        shares = None
        out: Dict[str, Dict[str, float]] = {"poor": {}, "middle": {}, "high": {}}
        for g, q in demand.items():
            f = self._class_frac.get(g)
            if f is None:
                shares = shares or self.class_shares()
                f = shares.get(g, {"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE,
                                   "high": config.STRATA_HIGH_SHARE})
            for c in out:
                out[c][g] = q * f.get(c, 0.0)
        return out

    # ------------------------------------------------------------------
    # Consumer demand — price-elastic
    # ------------------------------------------------------------------

    def consumer_demand(
        self,
        demand_mult: float = 1.0,
        market: "Market" = None,
    ) -> Dict[str, float]:
        """
        Quantity of each retail good the population wants this turn.

        Formula (constant-elasticity):
            demand = BASE_QTY × (population / DEMAND_SCALE_POP)
                     × (current_price / base_price) ^ elasticity

        Staple foods (bread) have a higher minimum floor than luxuries to
        reflect that basic nutrition demand never falls to zero.

        Goods covered
        ─────────────
          Luxuries  : clothing, rum, cigars, chocolate   (floor = 1 unit)
          Food      : bread, sausages, smoked_fish        (floor = 30% of base)
        """
        # Base scale — population-proportional, no wealth multiplier at this level.
        # Stratum-specific boosts are applied per-good below.
        scale = (self.consumer_population / config.DEMAND_SCALE_POP) * demand_mult   # residents and the fleet's people (E42)

        # ── Per-stratum savings fullness ────────────────────────────────
        caps = {
            "poor":   config.STRATA_SAVINGS_CAP_POOR,
            "middle": config.STRATA_SAVINGS_CAP_MIDDLE,
            "high":   config.STRATA_SAVINGS_CAP_HIGH,
        }
        strata_boosts = {
            "poor":   config.STRATA_DEMAND_BOOST_POOR,
            "middle": config.STRATA_DEMAND_BOOST_MIDDLE,
            "high":   config.STRATA_DEMAND_BOOST_HIGH,
        }
        # fullness[s] ∈ [0, 1] — fraction of cap the pool currently holds
        fullness = {
            s: min(1.0, max(0.0, self.strata_gold[s] - (getattr(self, "fleet_stake", None) or {}).get(s, 0.0))
                   / max(1.0, caps[s]))                  # the residents' money: the fleet's stake left out, as in promotion
            for s in ("poor", "middle", "high")
        }
        # good_boost[good] = multiplier to apply to that good's demand
        # A good can be boosted by at most one stratum (primary owner).
        good_boost: Dict[str, float] = {}
        for stratum, goods in config.STRATA_GOODS.items():
            multiplier = 1.0 + fullness[stratum] * strata_boosts[stratum]
            for good in goods:
                good_boost[good] = multiplier

        def elastic_qty(
            good:        str,
            base_qty:    float,
            elasticity:  float,
            min_floor:   float = 1.0,
        ) -> float:
            """
            Returns price-elastic demand quantity.
            min_floor: absolute minimum units demanded regardless of price.
            """
            if market is None:
                return max(min_floor, base_qty * scale)
            price      = market.get_price(good)
            base_price = BASE_PRICES.get(good, price)
            if base_price <= 0:
                return max(min_floor, base_qty * scale)
            ratio  = price / base_price
            factor = ratio ** elasticity
            return max(min_floor, base_qty * scale * factor)

        # CRITICAL: Dict insertion order = fill priority when consumer budget
        # is exhausted.  Essential staple foods are listed FIRST so they
        # are always satisfied before discretionary and luxury goods.
        # This prevents the pathological case where expensive clothing
        # exhausts the budget before cheap bread can be purchased.
        demand: Dict[str, float] = {
            # ── Tier 1: Raw food staples (cheapest, essential) ────────────
            # Poor households buying unprocessed food directly at market.
            "grain": elastic_qty(
                "grain",
                config.BASE_GRAIN_DEMAND,
                config.DEMAND_ELASTICITY_GRAIN,
                min_floor=round(config.BASE_GRAIN_DEMAND * 0.15 * scale, 1),
            ),
            "fresh_fish": elastic_qty(
                "fresh_fish",
                config.BASE_FRESH_FISH_DEMAND,
                config.DEMAND_ELASTICITY_FRESH_FISH,
                min_floor=round(config.BASE_FRESH_FISH_DEMAND * 0.15 * scale, 1),
            ),
            "livestock": elastic_qty(
                "livestock",
                config.BASE_LIVESTOCK_DEMAND,
                config.DEMAND_ELASTICITY_LIVESTOCK,
                min_floor=round(config.BASE_LIVESTOCK_DEMAND * 0.15 * scale, 1),
            ),

            # ── Tier 2: Processed food staples ────────────────────────────
            "bread": elastic_qty(
                "bread",
                config.BASE_BREAD_DEMAND,
                config.DEMAND_ELASTICITY_BREAD,
                min_floor=round(config.BASE_BREAD_DEMAND * 0.30 * scale, 1),
            ),
            "salted_fish": elastic_qty(
                "salted_fish",
                config.BASE_SALTED_FISH_DEMAND,
                config.DEMAND_ELASTICITY_SALTED_FISH,
                min_floor=round(config.BASE_SALTED_FISH_DEMAND * 0.20 * scale, 1),
            ),
            "flour": elastic_qty(
                "flour",
                config.BASE_FLOUR_DEMAND,
                config.DEMAND_ELASTICITY_FLOUR,
                min_floor=round(config.BASE_FLOUR_DEMAND * 0.20 * scale, 1),
            ),
            "cured_meat": elastic_qty(
                "cured_meat",
                config.BASE_CURED_MEAT_DEMAND,
                config.DEMAND_ELASTICITY_CURED_MEAT,
                min_floor=round(config.BASE_CURED_MEAT_DEMAND * 0.20 * scale, 1),
            ),

            # ── Tier 3: Finished food (premium, but still essential) ──────
            "sausages": elastic_qty(
                "sausages",
                config.BASE_SAUSAGES_DEMAND,
                config.DEMAND_ELASTICITY_SAUSAGES,
                min_floor=round(config.BASE_SAUSAGES_DEMAND * 0.25 * scale, 1),
            ),
            "smoked_fish": elastic_qty(
                "smoked_fish",
                config.BASE_SMOKED_FISH_DEMAND,
                config.DEMAND_ELASTICITY_SMOKED_FISH,
                min_floor=round(config.BASE_SMOKED_FISH_DEMAND * 0.25 * scale, 1),
            ),

            # ── Tier 3.5: Raw cloth — poor buy fabric to sew own clothes ─
            # Competes with workshops for cloth supply but provides an
            # affordable textile option when finished clothing is too expensive.
            "cloth": elastic_qty(
                "cloth",
                config.BASE_CLOTH_DEMAND,
                config.DEMAND_ELASTICITY_CLOTH,
                min_floor=1.0,
            ),

            # ── Tier 4: Semi-luxury (clothing, rum) ───────────────────────
            # Clothing is cheaper per unit than many luxuries but still
            # discretionary vs. food. Rum is a social staple / analgesic.
            "clothing": elastic_qty(
                "clothing",
                config.BASE_CLOTHING_DEMAND,
                config.DEMAND_ELASTICITY_CLOTHING,
                min_floor=1.0,
            ),
            "rum": elastic_qty(
                "rum",
                config.BASE_RUM_DEMAND,
                config.DEMAND_ELASTICITY_RUM,
                min_floor=1.0,
            ),

            # ── Tier 5: Pure luxuries (filled last; budget permitting) ────
            "cigars": elastic_qty(
                "cigars",
                config.BASE_CIGARS_DEMAND,
                config.DEMAND_ELASTICITY_CIGARS,
                min_floor=1.0,
            ),
            "chocolate": elastic_qty(
                "chocolate",
                config.BASE_CHOCOLATE_DEMAND,
                config.DEMAND_ELASTICITY_CHOCOLATE,
                min_floor=1.0,
            ),
            "fine_linen": elastic_qty(
                "fine_linen",
                config.BASE_FINE_LINEN_DEMAND,
                config.DEMAND_ELASTICITY_FINE_LINEN,
                min_floor=1.0,
            ),
            "wine_cask": elastic_qty(
                "wine_cask",
                config.BASE_WINE_CASK_DEMAND,
                config.DEMAND_ELASTICITY_WINE_CASK,
                min_floor=1.0,
            ),
            "paper_bundle": elastic_qty(
                "paper_bundle",
                config.BASE_PAPER_BUNDLE_DEMAND,
                config.DEMAND_ELASTICITY_PAPER_BUNDLE,
                min_floor=1.0,
            ),

            # ── Export-chain local demand (niche, filled last) ────────────
            "indigo_dye": elastic_qty(
                "indigo_dye",
                config.BASE_INDIGO_DYE_DEMAND,
                config.DEMAND_ELASTICITY_INDIGO_DYE,
                min_floor=1,
            ),
            "quina_extract": elastic_qty(
                "quina_extract",
                config.BASE_QUINA_EXTRACT_DEMAND,
                config.DEMAND_ELASTICITY_QUINA_EXTRACT,
                min_floor=1,
            ),
        }

        # ── Water, bought before anything else (agua.py; plan step 2, E43) ──
        # People must drink: the demand hardly moves with the price and keeps WATER_DEMAND_FLOOR of itself. It
        # follows the bodies in the city (residents and the fleet's people), not the turn's events: Holy Week
        # stops trade, not thirst.
        if getattr(config, "WATER_ON", False):
            heads = self.consumer_population / config.DEMAND_SCALE_POP
            w_qty = config.BASE_WATER_DEMAND * heads
            if market is not None and BASE_PRICES.get("water", 0.0) > 0:
                w_qty *= (market.get_price("water") / BASE_PRICES["water"]) ** config.DEMAND_ELASTICITY_WATER
            demand = {"water": round(max(config.BASE_WATER_DEMAND * config.WATER_DEMAND_FLOOR * heads, w_qty), 2),
                      **demand}

        # ── Stratum-specific wealth demand boost ─────────────────────────
        # Apply per-good multiplier based on which stratum primarily consumes
        # that good and how full that stratum's savings pool is.
        # Only boosts goods in STRATA_GOODS; all other goods unchanged.
        for good, multiplier in good_boost.items():
            if good in demand:
                demand[good] = round(demand[good] * multiplier, 2)

        # ── STRATA_DIRECT_DEMAND: household purchases of intermediate goods ─
        # Poor grind grain at home; middle class bake flour at home; etc.
        # These add to the demand already computed above (additive, not replacing).
        # Uses self.strata_fracs (mutable — updated by promotion system).
        _direct = {s: dict(g) for s, g in config.STRATA_DIRECT_DEMAND.items()}
        direct_by: Dict[str, Dict[str, float]] = {"poor": {}, "middle": {}, "high": {}}
        for _s, _goods in getattr(self, "standin_demand", {}).items():   # era stand-ins
            for _g, _q in _goods.items():
                _direct.setdefault(_s, {})[_g] = _direct.get(_s, {}).get(_g, 0.0) + _q
        for stratum, goods_dict in _direct.items():
            stratum_pop = self.consumers(stratum)
            for good, qty_per_1000 in goods_dict.items():
                base_qty = qty_per_1000 * stratum_pop / 1000.0
                if market is not None:
                    price    = market.get_price(good)
                    base_p   = BASE_PRICES.get(good, price)
                    e = (config.DEMAND_ELASTICITY
                         .get(stratum, {})
                         .get(good, config.DEMAND_ELASTICITY_DEFAULT))
                    ratio    = price / base_p if base_p > 0 else 1.0
                    qty      = base_qty * (ratio ** e)
                    qty      = max(base_qty * 0.30, qty)   # 30% floor
                else:
                    qty = base_qty
                demand[good] = demand.get(good, 0.0) + qty
                direct_by[stratum][good] = direct_by[stratum].get(good, 0.0) + qty

        # ── Who buys it: each class's part of each good (ruling E39) ─────
        # What a class buys for its own kitchen (STRATA_DIRECT_DEMAND) is its own; the rest of a
        # good is shared among the classes by their rows of STRATA_BASE_DEMAND (class_shares).
        shares = self.class_shares()
        self._class_frac = {}
        for good, qty in demand.items():
            if qty <= 0:
                continue
            own = {c: direct_by[c].get(good, 0.0) for c in direct_by}
            rest = max(0.0, qty - sum(own.values()))
            parts = {c: own.get(c, 0.0) + rest * shares.get(good, {}).get(c, 0.0) for c in ("poor", "middle", "high")}
            total = sum(parts.values())
            self._class_frac[good] = {c: q / total for c, q in parts.items()} if total > 0 else dict(shares.get(good, {}))

        # ── Substitution on price (config.SUBSTITUTES) ───────────────────
        # A good grown dear against its substitute loses a share of its demand to it; the
        # market buys that share as the substitute right after the good.
        self._subst_spill = {}
        self.substituted = {}
        self.class_bought = {}
        self.class_substituted = {}
        if config.NEEDS_DEMAND:                      # E40: the classes ask for needs; no substitution chain
            _water = demand.get("water") if getattr(config, "WATER_ON", False) else None
            demand, self._class_frac, self.needs_asked = _needs.demand(self, market, demand_mult, demand)
            if _water is not None:       # water keeps its own rule: the headcount and its floor, not the turn's events (F4)
                demand = {"water": _water, **{g: q for g, q in demand.items() if g != "water"}}
                logged = sum(float((v or {}).get("water", 0.0)) for v in (self.needs_asked or {}).values())
                for v in (self.needs_asked or {}).values():          # ...and the needs' log says so (QA round 2, F16)
                    if v and "water" in v:
                        v["water"] = round(v["water"] * _water / logged, 2) if logged > 0 else 0.0
        elif market is not None:
            demand = self._apply_food_substitution(
                demand, {g: market.get_price(g) for g in set(demand) | {s for s, _u, _m in config.SUBSTITUTES.values()}})

        for good, qty in demand.items():
            self.demand_history.setdefault(good, []).append(round(qty, 2))

        # Era scenarios: nobody asks for goods that do not exist yet.
        _allowed = getattr(self, "allowed_goods", None)
        if _allowed is not None:
            demand = {g: q for g, q in demand.items() if g in _allowed}

        # The prologue's hoarding (prologo.step): on a news turn households want more food that keeps.
        for good, mult in (getattr(self, "hoard", None) or {}).items():
            if good in demand:
                demand[good] *= float(mult)

        # Cache for update_happiness() called later this same turn
        self._last_demand = {g: v for g, v in demand.items()}

        return demand

    def available_workers(self) -> int:
        employed = sum(
            getattr(a, "workers", 0)
            for a in self.agents
            if not getattr(a, "bankrupt", False)
        )
        return max(0, self.labour_pool - employed)

    def record_tax_turn(self) -> None:
        """
        Snapshot current cumulative tax_collected into tax_history.
        Called by engine at end of each turn so that tax_this_turn can be
        derived as tax_history[-1] - tax_history[-2] in the next turn's snapshot.
        """
        self.tax_history.append(self.tax_collected)
        # Keep bounded (last 200 turns)
        if len(self.tax_history) > 200:
            self.tax_history = self.tax_history[-200:]

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------

    def snapshot(self) -> dict:
        return {
            "population":        self.population,
            "city_tier":         self.city_tier,
            "tier_name":         self.tier_name,
            "labour_pool":       self.labour_pool,
            "available_workers": self.available_workers(),
            "endowment": {
                k: round(v, 1) for k, v in self.endowment.items()
            },
            "tax_collected":  round(self.tax_collected, 2),
            "tax_this_turn": (
                round(self.tax_history[-1] - self.tax_history[-2], 2)
                if len(self.tax_history) >= 2
                else round(self.tax_history[-1], 2) if self.tax_history else 0.0
            ),
            # ── Phase A: happiness ────────────────────────────────────────
            "happiness":          round(self.happiness, 3),
            "strata_happiness":   {k: round(v, 3) for k, v in self.strata_happiness.items()},
            "strata_demand":      {s: dict(v) for s, v in self.strata_demand.items()},   # copies: a past log must not move
            "strata_filled":      {s: dict(v) for s, v in self.strata_filled.items()},
            "housing_capacity":   self.housing_capacity,
            # ── F2.2: slum / rent data ────────────────────────────────────
            "slum_index":         round(self.slum_index, 3),
            "rent_pressure":      round(self.rent_pressure, 3),
            "rent_per_turn":      round(self.rent_per_turn, 3),
            "rent_paid":          round(self.rent_paid_this_turn, 2),
            # ── E42: the fleet's people ashore and what they still hold ───
            "fleet_people":       {k: round(v) for k, v in (getattr(self, "fleet_people", None) or {}).items()},
            "fleet_stake":        {k: round(v, 2) for k, v in (getattr(self, "fleet_stake", None) or {}).items()},
            # ── F2.3: disease state ───────────────────────────────────────
            "disease_outbreak_turns": self.disease_outbreak_turns,
            "disease_penalty":        round(self.disease_penalty, 3),
            # ── Option B: consumer gold pools ─────────────────────────────
            "strata_gold":        {k: round(v, 2) for k, v in self.strata_gold.items()},
            "strata_income":      {k: round(v, 2) for k, v in self.strata_income_this_turn.items()},
            "strata_spent":           {k: round(v, 2) for k, v in self.strata_spent_this_turn.items()},
            "consumer_budget":        round(self.consumer_budget, 2),
            "subsistence_produced":   getattr(self, '_subsistence_this_turn', {}),
            "substituted":            dict(self.substituted),     # units of a good's need met by its substitute
            "moved_on_price":         {g: round(q, 2) for g, q in self._subst_spill.items()},   # demand that turned to the substitute
            # E40: what the needs asked, value at base prices; only with NEEDS_DEMAND on
            **({"needs": {c: dict(v) for c, v in getattr(self, "needs_asked", {}).items()}} if config.NEEDS_DEMAND else {}),
            # N3: each class's share met of each need; the basic needs and basic food met, rolling
            **({"needs_met": {c: dict(v) for c, v in (getattr(self, "needs_met", None) or {}).items()},
                "basic_met": getattr(self, "basic_met", None), "food_met": getattr(self, "food_met", None)}
               if config.NEEDS_DEMAND else {}),
            # N5: the goods that met each need this turn, units (each need's three largest)
            **({"needs_goods": {c: {n: dict(g) for n, g in v.items()} for c, v in (getattr(self, "needs_goods", None) or {}).items()}}
               if config.NEEDS_DEMAND else {}),
        }
