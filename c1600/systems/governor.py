# -*- coding: utf-8 -*-
"""
c1600/systems/governor.py  --  Cartagena | Governor (Macro Policy Agent)
==================================================================
The Governor represents the Crown's Viceroy — the outer-loop policy
agent that watches the economy's health and adjusts macro levers to
maintain the Pareto balance between profitability and equality.

Architecture (from MMO Economist WWW '24)
-----------------------------------------
  Inner loop : agents compete in the market (engine.py each turn)
  Outer loop : Governor observes aggregate metrics and adjusts
               levers to improve city welfare each turn.

This module has two distinct layers:

  1. METRICS  — pure functions, no side effects.
               gini_coefficient(), profitability_index(),
               demand_supply_gap(), price_volatility()
               These can be imported and used independently.

  2. GOVERNOR — stateful policy agent called by SimEngine.
               health_check()          → HealthReport dataclass
               fund_treasury(revenue)  → receives tax revenue
               allocate_budget(report) → rule-based spending AI
               act(report, town)       → housing + tax + budget
               Starts rule-based. Phase 4 replaces act() with RL/LLM.

Spending system (Phase B — four categories)
-------------------------------------------
Each turn, the Governor receives all alcabala tax revenue into
the treasury. He then allocates a spending budget across four
categories, each with concrete mechanical effects:

  guards     — city watch
                 Effect: reduces gold_penalty and price_shock
                 severity for crime/piracy events by up to
                 GOV_GUARDS_CRIME_REDUCTION at max spend.

  patrols    — maritime patrol fleet
                 Effect: reduces effective piracy_risk on each
                 trade route by up to GOV_PATROLS_PIRACY_REDUCTION
                 at max spend.

  sanitation — public health: sewers, cisterns, physicians
                 Effect: boosts effective labour pool by up to
                 GOV_SANITATION_LABOUR_BOOST × base labour.

  housing    — residential development: Crown commissions construction
                 of new housing for the growing population.
                 Effect: PoE accumulate in a build fund.  When the
                 fund crosses a HousingTier's construction_cost, a
                 new structure is built, permanently raising
                 Town.housing_capacity.  The tier chosen is the one
                 whose strata_served matches the least-happy stratum.
                 Maintenance for standing structures is deducted from
                 treasury each turn.

Effectiveness values are 0.0–1.0 = actual_spend / category_max.
Effects are LINEAR: 0.0 = no effect, 1.0 = full rated benefit.

Future (Phase 4)
----------------
Replace allocate_budget() body with an RL policy or LLM call.
The signature and effectiveness properties are the public API —
engine.py, events.py, world.py, and town.py never change.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, TYPE_CHECKING

from c1600.sim import config
from c1600.sim import ledger

if TYPE_CHECKING:
    from c1600.systems.trade_policy import PlayerDirectives

# What the log says when a housing build waits for a material (governor.act).
_MATERIAL_SHORT_ES: Dict[str, str] = {
    "cut_timber":  "madera insuficiente",
    "fired_brick": "ladrillos insuficientes",
    "piedra":      "piedra insuficiente",
    "cal":         "cal insuficiente",
    "teja":        "tejas insuficientes",
}


# ---------------------------------------------------------------------------
# PURE METRIC FUNCTIONS
# ---------------------------------------------------------------------------

def gini_coefficient(values: List[float]) -> float:
    """
    Compute the Gini coefficient of a distribution.

    Returns a value in [0, 1]:
      0.0 = perfect equality (everyone has the same)
      1.0 = perfect inequality (one agent has everything)

    Formula from MMO Economist / KDD '25 paper (Eq. 7):
      Gini = Σ_i Σ_j |x_i − x_j| / (2 · N · Σ_i x_i)

    Handles edge cases:
      - Empty list → 0.0
      - All zeros  → 0.0
      - Single value → 0.0
    """
    n = len(values)
    if n <= 1:
        return 0.0
    total = sum(values)
    if total <= 0:
        return 0.0
    # O(n²) — acceptable for the small agent counts in this sim
    diff_sum = sum(abs(a - b) for a in values for b in values)
    return diff_sum / (2.0 * n * total)


def profitability_index(agents: list) -> float:
    """
    Average gold holdings across all solvent agents.

    Higher = agents are accumulating wealth (profitable economy).
    Lower  = agents are being squeezed (e.g. by high taxes or events).

    Mirrors MMO Economist's prof metric: mean currency held.
    """
    solvent = [
        a.gold for a in agents
        if not getattr(a, "bankrupt", False)
    ]
    if not solvent:
        return 0.0
    return sum(solvent) / len(solvent)


def equality_index(agents: list) -> float:
    """
    1 − Gini(gold) across all solvent agents, scaled for N.

    Returns a value in [0, 1]:
      1.0 = all agents equally wealthy
      0.0 = extreme concentration

    Uses the N/(N-1) normalisation from the paper to correct for
    small-sample bias when n < 30.
    """
    n = sum(1 for a in agents if not getattr(a, "bankrupt", False))
    if n <= 1:
        return 1.0
    golds = [
        a.gold for a in agents
        if not getattr(a, "bankrupt", False)
    ]
    g = gini_coefficient(golds)
    # Paper's normalised equality: 1 − Gini × N/(N−1)
    return max(0.0, 1.0 - g * (n / (n - 1)))


def demand_supply_gap(
    market,
    town,
    agents: list,
    resource: str,
) -> float:
    """
    Signed gap: positive = undersupplied, negative = oversupplied.

    For raw materials : gap = Σ desired_purchase − town endowment
    For finished goods: gap = consumer demand − Σ sell order qty

    A positive value signals scarcity; a negative value signals glut.
    """
    from c1600.sim.resources import RAW_MATERIALS
    if resource in RAW_MATERIALS:
        demand = sum(
            a.desired_purchase(resource)
            for a in agents
            if not getattr(a, "bankrupt", False)
        )
        supply = town.endowment.get(resource, 0.0)
    else:
        demand = town.consumer_demand().get(resource, 0.0)
        supply = sum(
            o.quantity
            for o in market.sell_orders
            if o.resource == resource
        )
    return demand - supply


def price_volatility(price_history: List[float], window: int = 10) -> float:
    """
    Coefficient of variation (std / mean) over the last `window` turns.

    Returns 0.0 if fewer than 2 data points in window.
    Used by the Governor to detect runaway inflation/deflation.
    """
    recent = price_history[-window:]
    if len(recent) < 2:
        return 0.0
    mean = sum(recent) / len(recent)
    if mean == 0:
        return 0.0
    variance = sum((x - mean) ** 2 for x in recent) / len(recent)
    return (variance ** 0.5) / mean


# ---------------------------------------------------------------------------
# HEALTH REPORT
# ---------------------------------------------------------------------------

@dataclass
class HealthReport:
    """
    Snapshot of economy health at a given turn.
    Returned by Governor.health_check() and stored in history.

    Fields
    ------
    turn                   : simulation turn number
    profitability          : mean gold of solvent agents
    equality               : 1 − normalised Gini of gold distribution
    gini                   : raw Gini coefficient
    bankruptcies           : count of bankrupt agents this turn
    cloth_volatility       : price CV for cloth over last window turns
    lux_volatility         : price CV for luxury_cloth
    cotton_gap             : demand−supply gap for cotton (+ = scarce)
    active_agents          : count of solvent agents
    tax_rate               : current alcabala rate
    treasury               : Governor treasury balance (PoE)
    housing_pressure       : population / housing_capacity (>1.0 = overcrowded)
    guards_spend           : PoE spent on city guards this turn
    patrols_spend          : PoE spent on maritime patrols this turn
    sanitation_spend       : PoE spent on public health this turn
    housing_spend          : PoE routed to housing build fund this turn
    guards_effectiveness   : 0.0–1.0 guard effectiveness ratio
    patrols_effectiveness  : 0.0–1.0 patrol effectiveness ratio
    sanitation_effectiveness : 0.0–1.0 sanitation effectiveness ratio
    housing_effectiveness  : 0.0–1.0 housing investment ratio
    governor_actions       : policy actions taken this turn
    """
    turn:             int
    profitability:    float
    equality:         float
    gini:             float
    bankruptcies:     int
    cloth_volatility: float
    lux_volatility:   float
    cotton_gap:       float
    active_agents:    int
    tax_rate:         float
    # Treasury & spending
    treasury:                float = 0.0
    housing_pressure:        float = 0.0
    guards_spend:            float = 0.0
    patrols_spend:           float = 0.0
    sanitation_spend:        float = 0.0
    housing_spend:           float = 0.0
    guards_effectiveness:    float = 0.0
    patrols_effectiveness:   float = 0.0
    sanitation_effectiveness:float = 0.0
    housing_effectiveness:   float = 0.0
    bureaucracy_effectiveness:float = 0.0
    customs_revenue:         float = 0.0   # almojarifazgo collected this turn
    governor_actions:        List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# GOVERNOR
# ---------------------------------------------------------------------------

class Governor:
    """
    Macro policy agent — the Crown's Viceroy in Cartagena.

    Observes economy health each turn, funds a treasury from tax
    revenue, and allocates spending across four categories with
    concrete mechanical effects on crime, piracy, labour, and supply.

    Public effect properties (read by engine/events/world/town)
    -----------------------------------------------------------
    guards_effectiveness     : 0.0–1.0  → events.py crime moderation
    patrols_effectiveness    : 0.0–1.0  → world.py piracy reduction
    sanitation_effectiveness : 0.0–1.0  → town.py labour boost

    Attributes
    ----------
    tax_rate     : current alcabala rate (read by Market via config override)
    treasury     : accumulated PoE from tax revenue
    *_spend      : PoE allocated to each category this turn (cleared each turn)
    *_effectiveness : current 0.0–1.0 effectiveness level
    history      : list of HealthReport, one per turn checked
    """

    def __init__(self) -> None:
        # ── Policy levers ──────────────────────────────────────────────
        self.tax_rate:            float              = config.ALCABALA_RATE
        self.history:             List[HealthReport] = []
        self._tax_decline:        int                = 0
        self._last_tax:           float              = 0.0   # legacy (kept for compat)
        self._prev_tax_collected: float              = 0.0
        self._prev_tax_per_turn:  float              = 0.0

        # ── Spending ratchet (Phase A) ──────────────────────────────────
        self.tax_history: list = []
        self.spend_history: list = []     # what he paid out each turn, garrison included (the residencia's measure)
        self.ratchet_mode: str = "normal"
        self.cap_mult: float = 1.0          # the ratchet on the caps of his works, raised by a full chest

        # ── Treasury ───────────────────────────────────────────────────
        self.treasury:            float = config.GOV_TREASURY_SEED

        # ── Current-turn spending allocations (reset each turn) ────────
        self.guards_spend:        float = 0.0
        self.patrols_spend:       float = 0.0
        self.sanitation_spend:    float = 0.0
        self.housing_spend:       float = 0.0
        # F3.2 — Escolta Real: naval escort guard ships that reduce pirate
        # attack severity (not probability — that's patrols). Max spend
        # config.ESCOLTA_REAL_MAX PoE/turn; strength = floor(spend / COST_PER_FLEET).
        self.escolta_real_spend:  float = 0.0
        # The situado: the Crown's money for the plaza, received and paid on each turn.
        self.situado_due:         Dict[str, float] = {}     # this turn's remittance, by stratum finally paid
        self.situado_received:    float = 0.0
        self.garrison_spend:      float = 0.0               # what was actually paid out of it
        self.garrison_paid_frac:  float = 1.0               # unpaid soldiers do not guard

        # ── Effectiveness levels (0.0–1.0) — read by external systems ──
        self.guards_effectiveness:      float = 0.0
        self.patrols_effectiveness:     float = 0.0
        self.sanitation_effectiveness:  float = 0.0
        self.housing_effectiveness:     float = 0.0
        self.bureaucracy_effectiveness: float = 0.0
        # F3.2 — 0.0–1.0 escolta coverage ratio (escolta_real_spend / ESCOLTA_REAL_MAX)
        self.escolta_effectiveness:     float = 0.0

        # ── Housing development tracking ───────────────────────────────
        # Build fund accumulates housing_spend; when it crosses a tier's
        # construction_cost a new structure is added to the city.
        self.housing_build_fund:  float      = 0.0
        # List of completed structures: each entry is a plain dict with
        # keys: tier, label, capacity, maintenance (PoE/turn)
        self.built_structures:    List[Dict] = []

        # ── Customs revenue (almojarifazgo) — set by engine after market clear ──
        self.customs_revenue_this_turn: float = 0.0

        # ── Last applied directives (serialised) — for snapshot / UI ────
        self._directives_dict: dict = {}

        # ── Turn tracking for budget history ────────────────────────────
        self._budget_history: List[Dict] = []

    # ------------------------------------------------------------------
    # Treasury funding (called by engine.py after tax collection)
    # ------------------------------------------------------------------

    def receive_situado(self, due: Dict[str, float]) -> None:
        """The Crown's remittance for the plaza enters the treasury (called by the engine before act())."""
        self.situado_due = dict(due)
        self.situado_received = sum(due.values())
        self.treasury += self.situado_received
        ledger.outside(ledger.CORONA, self.situado_received, "situado")

    def fund_treasury(self, tax_revenue: float) -> str:
        """
        Deposit tax revenue collected this turn into the treasury.

        Called by SimEngine after market clearing, before act().
        Returns a log string for the turn record.
        """
        bonus = tax_revenue * self.bureaucracy_effectiveness
        total_revenue = tax_revenue + bonus
        self.treasury += total_revenue
        # The paperwork bonus is tax nobody paid in the market: name it (ledger.py).
        ledger.outside(ledger.CORONA, bonus, "tax collection bonus")

        # ── Tax history tracking (Phase A) ───────────────────────────────
        self.tax_history.append(tax_revenue)
        if len(self.tax_history) > config.GOV_TAX_HISTORY_TURNS * 3:
            self.tax_history = self.tax_history[-(config.GOV_TAX_HISTORY_TURNS * 3):]

        log_msg = (
            f"Tesorería: +{tax_revenue:.1f} PoE alcabala "
        )
        if bonus > 0:
            log_msg += f"(+{bonus:.1f} PoE bonus) "
        log_msg += f"→ saldo {self.treasury:.1f} PoE."

        return log_msg

    # ------------------------------------------------------------------
    # Health check (called every turn by SimEngine)
    # ------------------------------------------------------------------

    def health_check(
        self,
        turn:    int,
        agents:  list,
        market,
        town,
    ) -> HealthReport:
        """
        Compute the current health report.

        Does NOT mutate any state — purely observational.
        Call allocate_budget() and act() afterwards to apply changes.
        """
        solvent_agents = [a for a in agents if not getattr(a, "bankrupt", False)]

        prof   = profitability_index(agents)
        eq     = equality_index(agents)
        gini   = gini_coefficient(
            [a.gold for a in solvent_agents]
        )
        active = len(solvent_agents)
        busts  = sum(1 for a in agents if getattr(a, "bankrupt", False))

        cloth_vol = price_volatility(
            market.price_history.get("cloth", [])
        )
        lux_vol = price_volatility(
            market.price_history.get("luxury_cloth", [])
        )

        cotton_gap = (
            sum(
                a.desired_purchase("raw_cotton")
                for a in solvent_agents
            )
            - town.endowment.get("raw_cotton", 0.0)
        )

        paper_supply = sum(
            o.quantity
            for o in market.sell_orders
            if o.resource == "paper_bundle"
        )
        self.bureaucracy_effectiveness = min(1.0, paper_supply / config.GOV_PAPER_BUNDLE_SATURATION) * config.GOV_PAPER_BUNDLE_MAX_EFFECT

        housing_cap      = getattr(town, "housing_capacity", 1)
        housing_pressure = round(town.population / max(1, housing_cap), 3)

        report = HealthReport(
            turn             = turn,
            profitability    = round(prof, 2),
            equality         = round(eq, 4),
            gini             = round(gini, 4),
            bankruptcies     = busts,
            cloth_volatility = round(cloth_vol, 4),
            lux_volatility   = round(lux_vol, 4),
            cotton_gap       = round(cotton_gap, 1),
            active_agents    = active,
            tax_rate         = self.tax_rate,
            treasury         = round(self.treasury, 1),
            housing_pressure = housing_pressure,
            guards_effectiveness      = self.guards_effectiveness,
            patrols_effectiveness     = self.patrols_effectiveness,
            sanitation_effectiveness  = self.sanitation_effectiveness,
            housing_effectiveness     = self.housing_effectiveness,
            bureaucracy_effectiveness = self.bureaucracy_effectiveness,
        )
        self.history.append(report)
        return report

    # ------------------------------------------------------------------
    # Budget allocation (called every turn by SimEngine)
    # ------------------------------------------------------------------

    def allocate_budget(
        self,
        report:        HealthReport,
        spending_caps: Optional[Dict[str, float]] = None,
        spending_orders: Optional[Dict[str, float]] = None,
    ) -> List[str]:
        """
        Rule-based AI spending allocation.

        Logic
        -----
        The Governor has a spendable budget this turn:
          budget = treasury × GOV_BUDGET_FRACTION
          (GOV_TREASURY_RESERVE fraction is never touched)

        Each spending category has a dynamic priority score based on
        observable health signals:

          guards    priority   ↑ when bankruptcies are high
          patrols   priority   ↑ when merchant profitability is low/high
          sanitation priority  ↑ when inequality is high (public health gap)
          housing   priority   ↑ when population is pressing against capacity
                               (pop / housing_capacity > GOV_HOUSING_BUILD_THRESHOLD)
                               Also spikes when poor happiness is critically low.

        Spending is allocated proportionally to priority scores, capped
        at the max PoE/turn for each category.

        After allocation, treasury is debited and effectiveness values
        are updated for use by external systems.

        Returns list of log strings for the turn record.
        """
        logs: List[str] = []

        # ── The situado is paid first: garrison, fortification labourers, officials ──
        _due = sum(self.situado_due.values())
        if _due > 0:
            _want = _due if not spending_orders or "garrison" not in spending_orders else float(spending_orders["garrison"])
            _pay = max(0.0, min(_want, self.treasury))
            self.treasury -= _pay
            for _stratum, _share in self.situado_due.items():
                ledger.household(_stratum, _pay * _share / _due, "situado: garrison, works and officials")
            self.garrison_spend = _pay
            self.garrison_paid_frac = min(1.0, _pay / _due)
            if _pay < _due - 0.5:
                logs.append(f"Situado: recibidos {_due:.0f} PoE, pagados {_pay:.0f} a la guarnición y oficiales.")
        else:
            self.garrison_spend, self.garrison_paid_frac = 0.0, 1.0

        # What last turn's works cost, with this turn's garrison: one turn of his spending.
        self.spend_history.append(self.garrison_spend + self.guards_spend + self.patrols_spend
                                  + self.sanitation_spend + self.housing_spend + self.escolta_real_spend)
        self.spend_history = self.spend_history[-config.GOV_TAX_HISTORY_TURNS:]

        # Reset this turn's spending
        self.guards_spend      = 0.0
        self.patrols_spend     = 0.0
        self.sanitation_spend  = 0.0
        self.housing_spend     = 0.0
        self.escolta_real_spend = 0.0

        # ── Spending ratchet (Phase A) ──────────────────────────────────
        # Apply ratchet logic based on treasury health
        # Turns of his own spending in the chest: the residencia's yardstick (residencia.standing).
        a_turn = sum(self.spend_history) / max(1, len(self.spend_history))
        if a_turn <= 0:
            a_turn = max(1.0, self.treasury * 0.10)
        treasury_ratio = self.treasury / max(1.0, a_turn)

        if treasury_ratio < config.GOV_RATCHET_AUSTERITY:
            spend_mult, self.ratchet_mode = 0.50, "austerity"
        elif treasury_ratio < config.GOV_RATCHET_NORMAL:
            spend_mult, self.ratchet_mode = 1.00, "normal"
        elif treasury_ratio < config.GOV_RATCHET_INVESTMENT:
            spend_mult, self.ratchet_mode = 1.50, "investment"
        else:
            spend_mult, self.ratchet_mode = 2.00, "stimulus"

        # Available budget — never spend below reserve fraction, then apply ratchet.
        # (The ratchet multiplies the caps below; the purse itself is what he holds.)
        base_spendable = self.treasury * config.GOV_BUDGET_FRACTION
        spendable = base_spendable * spend_mult
        if spendable <= 0:
            logs.append("Tesorería vacía — sin gasto este turno.")
            self._update_effectiveness()
            return logs

        # ── Priority scoring ───────────────────────────────────────────
        p_guards     = config.GOV_PRIORITY_GUARDS
        p_patrols    = config.GOV_PRIORITY_PATROLS
        p_sanitation = config.GOV_PRIORITY_SANITATION
        p_housing    = config.GOV_PRIORITY_HOUSING
        # F3.2 — Escolta Real base priority: moderate, scales with merchant wealth
        p_escolta    = config.GOV_PRIORITY_PATROLS * 0.4

        # Signal: bankruptcies → more guards (crime follows poverty)
        if report.bankruptcies > 0:
            p_guards += report.bankruptcies * 0.3

        # Signal: low profitability → boost patrols (protect merchants)
        if report.profitability < 300.0:
            p_patrols += 0.5
        elif report.profitability > 800.0:
            p_patrols += 0.3

        # Signal: high profitability → boost escolta (merchant wealth draws pirates)
        if report.profitability > 600.0:
            p_escolta += 0.4
        if report.profitability > 1200.0:
            p_escolta += 0.3

        # Signal: high inequality → sanitation (public health for poor)
        if report.gini > config.GOVERNOR_GINI_HIGH:
            p_sanitation += 0.5
        if report.cotton_gap > 0 and report.gini > 0.25:
            p_sanitation += 0.3

        # Signal: population pressing on housing capacity → urgent housing
        if report.housing_pressure >= config.GOV_HOUSING_BUILD_THRESHOLD:
            # Proportional urgency: further above threshold = more priority
            excess = report.housing_pressure - config.GOV_HOUSING_BUILD_THRESHOLD
            p_housing += 1.0 + excess * 3.0
        # Signal: overcrowded (pressure ≥ 1.0) → emergency housing
        if report.housing_pressure >= 1.0:
            p_housing += 2.0

        # Normalise priorities to get allocation fractions
        total_priority = p_guards + p_patrols + p_sanitation + p_housing + p_escolta
        if total_priority <= 0:
            total_priority = 1.0

        # ── Proportional allocation, capped at category maxima (ratchet applied) ──
        # The caps rise with the chest (ruled 2026-12-04). Fixed caps topped out at 290 a turn of
        # works while a grown city's tax kept coming in, so the chest only grew. What he holds
        # above GOV_RATCHET_NORMAL turns of his own spending is now spent on works over
        # GOV_SPEND_DOWN_TURNS turns, whatever the size of the city.
        base_caps = (config.GOV_GUARDS_MAX + config.GOV_PATROLS_MAX
                     + config.GOV_SANITATION_MAX + config.GOV_HOUSING_MAX)
        excess = max(0.0, self.treasury - config.GOV_RATCHET_NORMAL * a_turn) if self.spend_history else 0.0
        cap_mult = spend_mult + excess / config.GOV_SPEND_DOWN_TURNS / max(1.0, base_caps)
        self.cap_mult = cap_mult
        guards_cap     = config.GOV_GUARDS_MAX * cap_mult
        patrols_cap    = config.GOV_PATROLS_MAX * cap_mult
        sanitation_cap = config.GOV_SANITATION_MAX * cap_mult
        housing_cap    = config.GOV_HOUSING_MAX * cap_mult
        # In Investment/Stimulus mode, boost housing further
        if self.ratchet_mode in ("investment", "stimulus"):
            housing_cap *= 1.25
        escolta_cap    = config.ESCOLTA_REAL_MAX
        # The build fund cannot hold more than GOV_HOUSING_FUND_MAX. Paying past that sent the money
        # straight back to the chest while he and the residencia counted it as spent (review of
        # PR 13): 71% of housing pay over 160 turns. He now pays housing only what the fund has room for.
        housing_cap    = min(housing_cap, max(0.0, config.GOV_HOUSING_FUND_MAX - self.housing_build_fund))

        raw_guards     = spendable * (p_guards     / total_priority)
        raw_patrols    = spendable * (p_patrols    / total_priority)
        raw_sanitation = spendable * (p_sanitation / total_priority)
        raw_housing    = spendable * (p_housing    / total_priority)
        raw_escolta    = spendable * (p_escolta    / total_priority)

        self.guards_spend      = min(raw_guards,     guards_cap)
        self.patrols_spend     = min(raw_patrols,    patrols_cap)
        self.sanitation_spend  = min(raw_sanitation, sanitation_cap)
        self.housing_spend     = min(raw_housing,    housing_cap)
        self.escolta_real_spend = min(raw_escolta,   escolta_cap)
        # What housing could not take goes to guards, patrols and sanitation, within their caps.
        _spare = raw_housing - self.housing_spend
        for _line, _cap in (("guards_spend", guards_cap), ("patrols_spend", patrols_cap),
                            ("sanitation_spend", sanitation_cap)):
            if _spare <= 0:
                break
            _add = min(_spare, max(0.0, _cap - getattr(self, _line)))
            setattr(self, _line, getattr(self, _line) + _add)
            _spare -= _add

        # ── Apply player-set spending caps (further constrain AI allocation) ──
        if spending_caps:
            self.guards_spend      = min(self.guards_spend,      spending_caps.get("guards",      self.guards_spend))
            self.patrols_spend     = min(self.patrols_spend,     spending_caps.get("patrols",     self.patrols_spend))
            self.sanitation_spend  = min(self.sanitation_spend,  spending_caps.get("sanitation",  self.sanitation_spend))
            self.housing_spend     = min(self.housing_spend,     spending_caps.get("housing",     self.housing_spend))
            self.escolta_real_spend = min(self.escolta_real_spend, spending_caps.get("escolta",   self.escolta_real_spend))

        # ── The Governor's own orders replace the rule for that line ──
        if spending_orders:
            self.guards_spend       = spending_orders.get("guards",     self.guards_spend)
            self.patrols_spend      = spending_orders.get("patrols",    self.patrols_spend)
            self.sanitation_spend   = spending_orders.get("sanitation", self.sanitation_spend)
            self.housing_spend      = spending_orders.get("housing",    self.housing_spend)
            self.escolta_real_spend = spending_orders.get("escolta",    self.escolta_real_spend)
            # An ordered housing line meets the same building fund the rule does: past its room the
            # money would go straight back to the chest while counted as spent.
            if "housing" in spending_orders:
                self.housing_spend = min(self.housing_spend,
                                         max(0.0, config.GOV_HOUSING_FUND_MAX - self.housing_build_fund))

        total_spent = (
            self.guards_spend + self.patrols_spend
            + self.sanitation_spend + self.housing_spend
            + self.escolta_real_spend
        )

        # Debit treasury; soldiers and labourers are paid (ledger.py).
        # If the treasury cannot cover the plan, everyone is paid pro rata
        # (the shortfall used to be created from nothing).
        _paid_frac = min(1.0, self.treasury / total_spent) if total_spent > 0 else 0.0
        self.treasury -= total_spent * _paid_frac
        self.treasury  = max(0.0, self.treasury)
        ledger.household(config.PAY_STRATUM["guards"],
                         (self.guards_spend + self.patrols_spend + self.escolta_real_spend) * _paid_frac,
                         "guards and patrols")
        ledger.household(config.PAY_STRATUM["public_works"], self.sanitation_spend * _paid_frac, "sanitation")
        self.housing_spend *= _paid_frac   # the build fund only receives what was paid

        # ── Update effectiveness levels ─────────────────────────────────
        self._update_effectiveness()

        # ── Build spending log ─────────────────────────────────────────
        escolta_str = int(self.escolta_real_spend / max(0.01, config.ESCOLTA_REAL_COST_PER_FLEET))
        logs.append(
            f"Presupuesto {total_spent:.1f} PoE: "
            f"guardias={self.guards_spend:.1f} "
            f"(ef={self.guards_effectiveness:.0%}), "
            f"patrullas={self.patrols_spend:.1f} "
            f"(ef={self.patrols_effectiveness:.0%}), "
            f"sanidad={self.sanitation_spend:.1f} "
            f"(ef={self.sanitation_effectiveness:.0%}), "
            f"vivienda={self.housing_spend:.1f} "
            f"(fondo={self.housing_build_fund:.0f} PoE), "
            f"escolta={self.escolta_real_spend:.1f} "
            f"(fuerza={escolta_str}). "
            f"Tesoro: {self.treasury:.1f} PoE."
        )

        # Record for internal history
        self._budget_history.append({
            "turn":       report.turn,
            "guards":     round(self.guards_spend,      1),
            "patrols":    round(self.patrols_spend,     1),
            "sanitation": round(self.sanitation_spend,  1),
            "housing":    round(self.housing_spend,     1),
            "escolta":    round(self.escolta_real_spend, 1),
            "total":      round(total_spent,            1),
            "treasury":   round(self.treasury,          1),
        })

        return logs

    def _update_effectiveness(self) -> None:
        """
        Recompute effectiveness ratios from current spending.
        Called by allocate_budget() after setting spend values.
        """
        self.guards_effectiveness = (
            self.guards_spend / config.GOV_GUARDS_MAX
            if config.GOV_GUARDS_MAX > 0 else 0.0
        )
        self.patrols_effectiveness = (
            self.patrols_spend / config.GOV_PATROLS_MAX
            if config.GOV_PATROLS_MAX > 0 else 0.0
        )
        self.sanitation_effectiveness = (
            self.sanitation_spend / config.GOV_SANITATION_MAX
            if config.GOV_SANITATION_MAX > 0 else 0.0
        )
        self.housing_effectiveness = (
            self.housing_spend / config.GOV_HOUSING_MAX
            if config.GOV_HOUSING_MAX > 0 else 0.0
        )
        self.escolta_effectiveness = (
            self.escolta_real_spend / config.ESCOLTA_REAL_MAX
            if config.ESCOLTA_REAL_MAX > 0 else 0.0
        )
        # Soldiers who were not paid their situado do not stand guard.
        self.guards_effectiveness  *= self.garrison_paid_frac
        self.patrols_effectiveness *= self.garrison_paid_frac
        self.escolta_effectiveness *= self.garrison_paid_frac
        # Clamp to [0, 1]: a work's effect stops at its base (GOV_*_MAX). Paying more than that, as
        # the raised caps allow, pays more hands (households are paid) and buys no more effect.
        self.guards_effectiveness     = min(1.0, max(0.0, self.guards_effectiveness))
        self.patrols_effectiveness    = min(1.0, max(0.0, self.patrols_effectiveness))
        self.sanitation_effectiveness = min(1.0, max(0.0, self.sanitation_effectiveness))
        self.housing_effectiveness    = min(1.0, max(0.0, self.housing_effectiveness))
        self.escolta_effectiveness    = min(1.0, max(0.0, self.escolta_effectiveness))

    # ------------------------------------------------------------------
    # Policy act (called every turn by SimEngine after health_check)
    # ------------------------------------------------------------------

    def act(
        self,
        report:     HealthReport,
        town,
        directives: "Optional[PlayerDirectives]" = None,
        market      = None,   # Market instance; used for material procurement (Phase 1)
    ) -> List[str]:
        """
        Apply macro policy adjustments based on the health report.

        Rule-based policy
        -----------------
        Housing build loop (Phase 1 — material supply chains):
          Each turn, housing_spend PoE accumulate into housing_build_fund.
          When the fund crosses a HousingTier's construction_cost AND
          enough of its materials (cut_timber, fired_brick, piedra, cal,
          teja: config.GOV_HOUSING_MATERIAL_COSTS) are in the town depot,
          the Governor commissions that tier — permanently raising
          town.housing_capacity.  The materials are purchased at market
          price (deducted from treasury); if supply is insufficient the
          build is deferred and a log message explains why.
          The tier chosen is the one whose strata_served matches the
          least-happy stratum, so new capacity targets where demand
          pressure is greatest.
          Maintenance for all built structures is deducted from treasury
          each turn.

        Tax rules:
          Tax revenue falling 3+ turns in a row:
            → lower alcabala slightly (stimulate trade)
          Very high profitability (mean gold > 1500 PoE):
            → raise alcabala slightly (extract surplus for the Crown)

        Budget allocation (every turn):
          Calls allocate_budget() to distribute treasury funds.
          Effects are applied externally by events/world/town systems.

        Phase 4: replace this method body with RL policy or LLM call.
        The signature stays identical so engine.py never changes.

        Returns list of human-readable action strings for the log.
        """
        from c1600.buildings.housing import HOUSING_TIERS
        from c1600.systems.trade_policy import PlayerDirectives as _PD

        actions: List[str] = []

        # ── Store directives for snapshot / UI readback ───────────────
        if directives is not None:
            self._directives_dict = directives.to_dict()
        else:
            self._directives_dict = {}

        # ── Budget allocation (pass player caps if any) ───────────────
        spending_caps = directives.spending_caps if directives else {}
        budget_logs   = self.allocate_budget(report, spending_caps=spending_caps or None,
                                             spending_orders=(directives.spending_orders if directives else None) or None)
        actions.extend(budget_logs)

        # ── Stimulus food redistribution (Phase A) ───────────────────────
        if self.ratchet_mode == "stimulus" and hasattr(town, 'endowment') and market is not None:
            self._stimulus_food(town, market, actions)

        # ── Housing: pay maintenance for standing structures ──────────
        if self.built_structures:
            maintenance_due = sum(s["maintenance"] for s in self.built_structures)
            maintenance_due = min(maintenance_due, self.treasury)
            self.treasury -= maintenance_due
            ledger.household(config.PAY_STRATUM["public_works"], maintenance_due, "housing upkeep")
            actions.append(
                f"Mantenimiento viviendas: -{maintenance_due:.1f} PoE "
                f"({len(self.built_structures)} estructura(s))."
            )

        # The dwellings are mended before anything new is built: a repair is a hundredth of a house's
        # bill, and what goes unmended is lost and must be built again whole (E72; QA F1, the order).
        self._housing_wear(town, actions)

        # ── Housing: accumulate build fund (capped) ───────────────────
        # When the fund is already full AND pop_ratio is well below the
        # build threshold, further accumulation is pointless.  Redirect
        # excess spending to the treasury so it can fund production
        # subsidies or loans instead of sitting as an idle housing reserve.
        fund_before    = self.housing_build_fund
        fund_after_raw = fund_before + self.housing_spend
        self.housing_build_fund = min(fund_after_raw, config.GOV_HOUSING_FUND_MAX)
        housing_overflow = fund_after_raw - self.housing_build_fund
        if housing_overflow > 0.01:
            self.treasury += housing_overflow
            actions.append(
                f"Fondo de vivienda al límite ({self.housing_build_fund:.0f} PoE); "
                f"{housing_overflow:.1f} PoE redirigidos al tesoro."
            )

        # ── Housing: construct when fund is sufficient ─────────────────
        # Phase 1 reform: Governor must source the tier's materials
        # (cut_timber, fired_brick, piedra, cal, teja) from the town depot,
        # which buys them from local houses, before construction can proceed.
        # If materials are unavailable, the build fund continues to
        # accumulate — construction simply waits until supply catches up.
        pop_ratio = town.population / max(1, town.housing_capacity)
        if pop_ratio >= config.GOV_HOUSING_BUILD_THRESHOLD:
            strata_h = getattr(town, "strata_happiness", {})
            # Sort tiers by happiness of their served stratum (ascending)
            # so the most-needed tier comes first.
            sorted_tiers = sorted(
                HOUSING_TIERS,
                key=lambda t: strata_h.get(t.strata_served, 1.0),
            )
            for tier in sorted_tiers:
                if self.housing_build_fund < tier.construction_cost:
                    continue

                # ── Phase 1: material procurement ──────────────────────
                # Bill of materials per tier: config.GOV_HOUSING_MATERIAL_COSTS
                # (cut_timber, fired_brick, piedra, cal, teja).
                materials = {g: q for g, q in tier.materials.items() if q > 0}
                materials_ok = True
                material_cost = 0.0

                if market is not None and materials:
                    # Check town endowment for construction materials.
                    # Governor draws physical materials from endowment as a
                    # supply-chain gate — no separate gold payment (the build
                    # fund's construction_cost already covers labour + materials).
                    # If supply is absent, defer construction until agents produce
                    # enough of each material to replenish the endowment (the
                    # royal depot buys them from the houses: engine step 0b).
                    for good, need in materials.items():
                        avail = town.endowment.get(good, 0.0)
                        if avail < need:
                            actions.append(
                                f"Construcción {tier.label} diferida: "
                                f"{_MATERIAL_SHORT_ES.get(good, good + ' insuficiente')} "
                                f"({avail:.1f}/{need:.0f} {good} en depósito)."
                            )
                            materials_ok = False

                    if materials_ok:
                        # Consume the physical materials (supply-chain gating)
                        for good, need in materials.items():
                            if hasattr(town, "draw_for_crown"):     # the depot's own units first
                                town.draw_for_crown(good, need)
                            else:
                                town.endowment[good] = max(0.0, town.endowment.get(good, 0.0) - need)
                        material_cost = 0.0  # already included in construction_cost

                if not materials_ok:
                    continue   # try next tier (cheaper/simpler may have materials)

                self.housing_build_fund -= tier.construction_cost
                ledger.household(config.PAY_STRATUM["public_works"], tier.construction_cost, "housing works")
                town.housing_capacity   += tier.capacity_units
                self.built_structures.append({
                    "tier":        tier.name,
                    "label":       tier.label,
                    "capacity":    tier.capacity_units,
                    "maintenance": tier.maintenance,
                })
                mat_note = (
                    f" | materiales: {tier.timber_required:.0f} madera "
                    f"+ {tier.brick_required:.0f} ladrillo "
                    f"({material_cost:.1f} PoE)"
                    if material_cost > 0 else ""
                )
                actions.append(
                    f"Construcción: {tier.label} (+{tier.capacity_units} plazas, "
                    f"mant={tier.maintenance:.1f} PoE/t){mat_note}. "
                    f"Capacidad total: {town.housing_capacity:,}. "
                    f"Fondo restante: {self.housing_build_fund:.0f} PoE."
                )
                # Build up to 3 structures per turn when fund is large (>= 3× cost)
                if self.housing_build_fund < tier.construction_cost * 3:
                    break

        # ── Tax tracking & adjustment ─────────────────────────────────
        tax_this_turn = town.tax_collected - self._prev_tax_collected
        self._prev_tax_collected = town.tax_collected

        player_tax = (
            directives.tax_rate_override
            if directives is not None and directives.tax_rate_override is not None
            else None
        )

        if player_tax is not None:
            # Player overrides: pin the rate, skip all AI adjustments.
            new_rate = max(0.01, min(0.15, player_tax))
            if abs(new_rate - self.tax_rate) > 0.0001:
                actions.append(
                    f"Alcabala fijada por el jugador: {self.tax_rate:.3f} → {new_rate:.3f}"
                )
            self.tax_rate   = new_rate
            self._tax_decline = 0   # reset so AI doesn't drift when override lifted
        else:
            # AI auto-adjustment based on revenue trend and profitability.
            if (
                self._prev_tax_per_turn > 0
                and tax_this_turn < self._prev_tax_per_turn * 0.90
                and self._prev_tax_per_turn - tax_this_turn > 1.5
            ):
                self._tax_decline += 1
            else:
                self._tax_decline = max(0, self._tax_decline - 1)

            if self._tax_decline >= config.GOVERNOR_TAX_DECLINE_TURNS:
                old = self.tax_rate
                self.tax_rate = max(0.01, self.tax_rate - 0.005)
                self._tax_decline = 0
                actions.append(
                    f"Alcabala reducida (ingresos decayendo {config.GOVERNOR_TAX_DECLINE_TURNS} turnos): "
                    f"{old:.3f} → {self.tax_rate:.3f}"
                )
            elif report.profitability > 1500.0:
                old = self.tax_rate
                self.tax_rate = min(0.12, self.tax_rate + 0.005)
                actions.append(
                    f"Alcabala elevada (prof={report.profitability:.0f} > 1500): "
                    f"{old:.3f} → {self.tax_rate:.3f}"
                )

        self._prev_tax_per_turn = tax_this_turn

        # ── Bankruptcy emergency ───────────────────────────────────────
        if report.bankruptcies > 0 and report.active_agents <= 2:
            self.tax_rate = min(self.tax_rate, 0.02)
            actions.append(
                f"EMERGENCIA: sólo {report.active_agents} agentes solventes — "
                f"tax reducida a {self.tax_rate:.3f}"
            )

        # ── Write final values back into the report ────────────────────
        report.governor_actions          = actions
        report.treasury                  = round(self.treasury, 1)
        report.guards_spend              = round(self.guards_spend, 1)
        report.patrols_spend             = round(self.patrols_spend, 1)
        report.sanitation_spend          = round(self.sanitation_spend, 1)
        report.housing_spend             = round(self.housing_spend, 1)
        report.guards_effectiveness      = round(self.guards_effectiveness, 3)
        report.patrols_effectiveness     = round(self.patrols_effectiveness, 3)
        report.sanitation_effectiveness  = round(self.sanitation_effectiveness, 3)
        report.housing_effectiveness     = round(self.housing_effectiveness, 3)
        report.bureaucracy_effectiveness = round(self.bureaucracy_effectiveness, 3)
        report.customs_revenue           = round(self.customs_revenue_this_turn, 2)
        return actions

    # ------------------------------------------------------------------
    # Effective piracy risk helper (for world.py / merchant queries)
    # ------------------------------------------------------------------

    def _stimulus_food(self, town, market, actions: List[str]) -> float:
        """In stimulus mode the treasury buys food from the countryside into the town's reserve, as the Crown's
        stock. E80 (Daniel, 2026-12-21, "All become maize"): the poor's staple is maize, so it buys maize, at
        most GOV_STIMULUS_MAIZE_MAX; before, grain (at most 25) and bread (at most 12). Returns what it cost."""
        food_budget = self.treasury * config.GOV_STIMULUS_FOOD_BUDGET
        maize_price = market.last_price.get('maize', 1.0)
        maize_add = min(food_budget / max(0.01, maize_price), config.GOV_STIMULUS_MAIZE_MAX)
        town.endowment['maize'] = town.endowment.get('maize', 0.0) + maize_add
        if hasattr(town, "add_crown_stock"):          # bought with treasury money: sold for the treasury
            town.add_crown_stock('maize', maize_add)
        # Charge what the food cost. The quantity above is capped, so the
        # full budget would buy at most so much food.
        food_budget = min(food_budget, maize_add * maize_price)
        food_budget = min(food_budget, self.treasury)
        self.treasury -= food_budget
        ledger.outside(ledger.CAMPO, -food_budget, "stimulus food")
        actions.append(
            f"Subsidio alimentario (estímulo): "
            f"+{maize_add:.1f} maíz. "
            f"Gasto: -{food_budget:.1f} PoE."
        )
        return food_budget

    def _housing_wear(self, town, actions: List[str]) -> None:
        """The dwellings' repairs (E72): HOUSING_WEAR_RATE of the stock's build materials a turn, from
        the royal depot, before the turn's new building. The depot mends the share its scarcest material
        allows, drawing that share of every material; the rest of the turn's wear is housing lost to ruin
        (owed until it makes a whole place), the town's own houses first, then the Governor's buildings."""
        rate = float(getattr(config, "HOUSING_WEAR_RATE", 0.0))
        cap = float(getattr(town, "housing_capacity", 0) or 0)
        if rate <= 0 or cap <= 0:
            return
        from c1600.buildings.housing import HOUSING_TIERS
        tiers = {h.name: h for h in HOUSING_TIERS}
        by_tier: Dict[str, float] = {}
        for s in self.built_structures:
            by_tier[s["tier"]] = by_tier.get(s["tier"], 0.0) + float(s["capacity"])
        base = HOUSING_TIERS[0].name
        by_tier[base] = by_tier.get(base, 0.0) + max(0.0, cap - sum(by_tier.values()))   # the town's own, as Casas Comunes
        need: Dict[str, float] = {}
        for name, c in by_tier.items():
            tier = tiers.get(name)
            if tier is None or c <= 0:
                continue
            for g, q in tier.materials.items():
                if q > 0:
                    need[g] = need.get(g, 0.0) + float(q) * c / tier.capacity_units * rate
        cover = min([1.0] + [max(0.0, float(town.endowment.get(g, 0.0))) / q for g, q in need.items() if q > 0])
        if cover > 0:
            for g, q in need.items():
                town.draw_for_crown(g, q * cover)
        self.housing_repairs = {g: round(q, 2) for g, q in need.items()}
        self._ruin_owed = float(getattr(self, "_ruin_owed", 0.0)) + cap * rate * (1.0 - cover)
        lost = min(int(self._ruin_owed), int(town.housing_capacity))
        if lost >= 1:
            self._ruin_owed -= lost
            town.housing_capacity = int(town.housing_capacity) - lost
            own = max(0.0, cap - sum(float(s["capacity"]) for s in self.built_structures))
            from_built = max(0.0, lost - own)
            kept = []
            for s in self.built_structures:                       # past the town's own houses: the oldest first
                take = min(float(s["capacity"]), from_built)
                if take > 0:                                      # a new record: the logs already written keep theirs
                    s = dict(s, capacity=float(s["capacity"]) - take,
                             maintenance=float(s["maintenance"]) * (1.0 - take / max(1e-9, float(s["capacity"]))))
                    from_built -= take
                if float(s["capacity"]) > 0.5:
                    kept.append(s)
            self.built_structures = kept
            actions.append(f"Viviendas sin reparar por falta de materiales: se pierden {lost} plazas.")

    def effective_piracy_risk(self, base_risk: float) -> float:
        """
        Return the effective piracy risk for a route after patrol reduction.

        Used by world.py TRADE_ROUTES and merchants when evaluating routes.

          effective = base_risk × (1 − patrols_effectiveness × GOV_PATROLS_PIRACY_REDUCTION)

        At max patrols (effectiveness=1.0): risk × (1 − 0.50) = risk × 0.50
        At no patrols  (effectiveness=0.0): risk × 1.00 = base_risk unchanged
        """
        reduction = self.patrols_effectiveness * config.GOV_PATROLS_PIRACY_REDUCTION
        return base_risk * (1.0 - reduction)

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------

    def snapshot(self) -> dict:
        """Serialisable summary of current Governor state."""
        last = self.history[-1] if self.history else None
        return {
            "tax_rate":                  round(self.tax_rate, 4),
            "treasury":                  round(self.treasury, 1),
            "customs_revenue":           round(self.customs_revenue_this_turn, 2),
            "guards_spend":              round(self.guards_spend, 1),
            "patrols_spend":             round(self.patrols_spend, 1),
            "sanitation_spend":          round(self.sanitation_spend, 1),
            "housing_spend":             round(self.housing_spend, 1),
            "escolta_real_spend":        round(self.escolta_real_spend, 1),
            "situado_received":          round(self.situado_received, 1),
            "garrison_spend":            round(self.garrison_spend, 1),
            "escolta_strength":          int(self.escolta_real_spend / max(0.01, config.ESCOLTA_REAL_COST_PER_FLEET)),
            "housing_build_fund":        round(self.housing_build_fund, 1),
            "housing_effectiveness":     round(self.housing_effectiveness, 3),
            "built_structures":          list(self.built_structures),
            "guards_effectiveness":      round(self.guards_effectiveness, 3),
            "patrols_effectiveness":     round(self.patrols_effectiveness, 3),
            "sanitation_effectiveness":  round(self.sanitation_effectiveness, 3),
            "escolta_effectiveness":     round(self.escolta_effectiveness, 3),
            "bureaucracy_effectiveness": round(self.bureaucracy_effectiveness, 3),
            "directives":                dict(self._directives_dict),
            "gini":                      round(last.gini, 4)          if last else None,
            "equality":                  round(last.equality, 4)      if last else None,
            "profitability":             round(last.profitability, 2) if last else None,
            "active_agents":             last.active_agents           if last else None,
            "bankruptcies":              last.bankruptcies            if last else None,
            "actions":                   last.governor_actions        if last else [],
        }

    def __repr__(self) -> str:
        built_cap = sum(s["capacity"] for s in self.built_structures)
        return (
            f"Governor(tax={self.tax_rate:.3f}, "
            f"treasury={self.treasury:.1f}PoE, "
            f"guards={self.guards_effectiveness:.0%}, "
            f"patrols={self.patrols_effectiveness:.0%}, "
            f"san={self.sanitation_effectiveness:.0%}, "
            f"housing={self.housing_effectiveness:.0%} "
            f"(fondo={self.housing_build_fund:.0f}PoE, "
            f"+{built_cap}plazas/{len(self.built_structures)}edif), "
            f"bureaucracy={self.bureaucracy_effectiveness:.0%}, "
            f"turns={len(self.history)})"
        )
