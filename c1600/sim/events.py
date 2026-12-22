# -*- coding: utf-8 -*-
"""
c1600/sim/events.py  --  Cartagena | World Events
===============================================
Historical Caribbean shocks that fire each turn and alter the
simulation's economic conditions for one or more turns.

Public API
----------
  WorldEvent              dataclass — a single event definition
  EVENT_TABLE             weighted list of all possible events
  draw_event(rng)         → WorldEvent | None
  aggregate_mods(active)  → dict of combined multipliers
  apply_penalties(ev, market, agents, rng)  → list[str]  (log lines)

Design notes
------------
  - All functions here are PURE with respect to the simulation state:
    they receive market / agents as arguments and mutate them directly,
    but they carry no state of their own.
  - SimEngine calls these functions; it does NOT re-implement them.
  - Adding a new event = one new entry in EVENT_TABLE. No other file
    needs to change.

gold_penalty target strings
---------------------------
  "all"     — every solvent agent loses `amount` gold
  "richest" — the wealthiest solvent agent is fined
  "random2" — two randomly chosen solvent agents are fined
  "poorest" — the most cash-strapped solvent agent (stress test)
"""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, List, Optional, Tuple

if TYPE_CHECKING:
    # Avoid circular imports — only used for type hints
    from c1600.systems.market import Market

# ---------------------------------------------------------------------------
# WORLD EVENT DATACLASS
# ---------------------------------------------------------------------------

@dataclass
class WorldEvent:
    """
    A single economic shock that can fire during a simulation turn.

    Modifier fields are multiplicative and stack across simultaneous events.
    A value of 1.0 means "no change"; 0.5 halves the quantity; 2.0 doubles.

    Fields
    ------
    name              : short display name shown in the turn log
    description       : one-sentence narrative shown to agents and observers
    cotton_regen_mult : multiplied into TOWN_COTTON_REGEN this turn
    dye_regen_mult    : multiplied into TOWN_DYE_REGEN this turn
    demand_mult       : multiplied into all consumer demand quantities
    food_mult         : multiplied into what the needs of config.EVENT_FOOD_NEEDS ask in its place
                        (None: demand_mult, as for every other need)
    labour_mult       : fraction of the labour pool that remains available
    price_shock       : optional (resource, multiplier) applied immediately
    gold_penalty      : optional (target_string, amount_PoE) applied once
    duration          : how many turns this event's modifiers remain active
    """
    name:              str
    description:       str
    cotton_regen_mult: float = 1.0
    dye_regen_mult:    float = 1.0
    demand_mult:       float = 1.0
    labour_mult:       float = 1.0
    food_mult:         Optional[float] = None
    price_shock:       Optional[Tuple[str, float]] = None
    gold_penalty:      Optional[Tuple[str, float]] = None
    duration:          int   = 1


# ---------------------------------------------------------------------------
# EVENT TABLE
# ---------------------------------------------------------------------------
# Each entry is (probability_weight, WorldEvent).
# Weights do NOT need to sum to 1.0 — random.choices normalises them.
# The final "null" entry is the no-event outcome; its weight is calibrated
# so that roughly 58 % of turns pass without a drawn event (the calendar's events are apart).
#
# Historical sources used for flavour and modifiers:
#   - Cartagena plague records (1697–1702 yellow fever epidemic)
#   - Spanish fleet schedules (flotas de Tierra Firme: about two years in three, see the calendar below)
#   - Inquisition tribunal records (fines, confiscations)
#   - Dutch smuggling routes through Curaçao (dye, manufactured goods)

YELLOW_FEVER = WorldEvent(
    name="Yellow Fever Outbreak",
    description=(
        "La fiebre amarilla strikes the lower barrio — "
        "workers scarce, production slows."
    ),
    labour_mult=0.5,
    duration=3,
)

EVENT_TABLE: List[Tuple[float, WorldEvent]] = [

    # ── Shocks that hit supply ─────────────────────────────────────────────
    (0.08, WorldEvent(
        name="Pirate Raid",
        description=(
            "Buccaneers from Tortuga raid the harbour — "
            "two companies lose cargo and gold."
        ),
        cotton_regen_mult=0.6,
        gold_penalty=("random2", 40.0),
        duration=1,
    )),
    (0.04, WorldEvent(
        name="Cotton Blight",
        description=(
            "A fungal blight destroys the cotton harvest "
            "north of the city."
        ),
        cotton_regen_mult=0.2,
        duration=2,
    )),
    (0.02, WorldEvent(
        name="Fire at the Aduana",
        description=(
            "A warehouse fire destroys stored cotton "
            "at the customs house."
        ),
        cotton_regen_mult=0.0,
        duration=1,
    )),
    (0.04, WorldEvent(
        name="Dutch Contraband",
        description=(
            "A Dutch fluyt unloads cheap dye from Curaçao — "
            "dye floods the market."
        ),
        dye_regen_mult=2.5,
        price_shock=("dye", 0.65),
        duration=1,
    )),

    # ── Shocks that hit labour ────────────────────────────────────────────
    (0.05, YELLOW_FEVER),
    (0.03, WorldEvent(
        name="Earthquake",
        description=(
            "Tremors crack the city walls — fear grips "
            "merchants and buyers alike."
        ),
        demand_mult=0.5,
        labour_mult=0.6,
        cotton_regen_mult=0.7,
        duration=2,
    )),

    # ── Shocks that hit demand ────────────────────────────────────────────
    (0.03, WorldEvent(
        name="New Settlers Arrive",
        description=(
            "Canary Islanders swell the population — "
            "demand rises and the labour pool grows."
        ),
        demand_mult=1.3,
        duration=1,
    )),
    (0.03, WorldEvent(
        name="War Rumour with England",
        description=(
            "Rumours of war make luxury cloth fashionable "
            "among the anxious gentry."
        ),
        price_shock=("luxury_cloth", 1.35),
        duration=2,
    )),
    (0.02, WorldEvent(
        name="Portuguese Carrack",
        description=(
            "A Portuguese ship brings fine Lisbon linen — "
            "luxury cloth demand softens."
        ),
        price_shock=("luxury_cloth", 0.75),
        duration=1,
    )),

    # ── Fiscal shocks ─────────────────────────────────────────────────────
    (0.04, WorldEvent(
        name="Alcabala Doubled",
        description=(
            "The Viceroy doubles the sales tax this quarter — "
            "all profits squeezed."
        ),
        gold_penalty=("all", 30.0),
        duration=1,
    )),
    (0.02, WorldEvent(
        # Was "Inquisition Investigation": price-fixing was never the Holy Office's matter
        # (docs/core/SOCIETY_FAITH_INQUISITION.md, F1). The tribunal comes as its own module (S2).
        name="Governor's Visita",
        description=(
            "The Governor's inspector visits the plaza for price-fixing — "
            "the wealthiest house is fined heavily."
        ),
        gold_penalty=("richest", 80.0),
        duration=1,
    )),

    # ── Null event — no drama this turn ───────────────────────────────────
    # Weights across all entries sum to 0.96; random.choices normalises them
    # automatically.  Effective null probability ≈ 0.56 / 0.96 ≈ 58 %.
    # To increase drama: lower this weight.  To calm the sea: raise it.
    # Holy Week (0.04) and the fleet (0.06) left this table on 2026-12-04 for the
    # calendar below; their weight came here, so every other event keeps its odds.
    (0.56, WorldEvent(
        name="",
        description="",
        duration=0,
    )),
]

# Pre-split for random.choices (avoids re-splitting every call)
_EV_WEIGHTS: List[float]      = [w for w, _ in EVENT_TABLE]
_EV_EVENTS:  List[WorldEvent] = [e for _, e in EVENT_TABLE]


# ---------------------------------------------------------------------------
# THE CALENDAR: events that come by the year, not by the dice
# ---------------------------------------------------------------------------
# Before 2026-12-04 these two were drawn from the table above every turn: Holy Week came
# about once in six years and the "annual" fleet once in four. A merchant planned his year
# around both. Seasons and odds are in config.py (CALENDAR_*).

HOLY_WEEK = WorldEvent(
    name="Holy Week",
    description=(
        "Semana Santa processions halt work and trade — "
        "people still buy their food, but little else is bought or made this week."
    ),
    demand_mult=0.3,
    labour_mult=0.4,
    food_mult=None,       # set below from config: Holy Week halts work, not eating (2026-12-22)
    duration=1,
)

TREASURE_FLEET = WorldEvent(
    name="Spanish Treasure Fleet",
    description=(
        "The flota arrives from Sevilla — sailors, soldiers and passengers "
        "come ashore with silver to spend; rents climb."
    ),
    demand_mult=1.0,      # was 1.8 on everyone: the fleet's people now buy as their class (E42, town.fleet_land)
    duration=2,
)


def fleet_in_port(active_events: list) -> bool:
    """Whether the fleet is in this turn: its calendar event is among the active ones."""
    return any(getattr(ev, "name", None) == TREASURE_FLEET.name for ev in active_events)


def fleet_fever(rng: random.Random, slum_index: float, active_events: list) -> Optional[WorldEvent]:
    """The fleet's landing may bring yellow fever (FLEET_FEVER_CHANCE, more with crowding), unless an
    outbreak is already running. One draw a landing. Returns the outbreak or None."""
    from c1600.sim import config as _cfg
    if any(getattr(ev, "name", None) == YELLOW_FEVER.name for ev in active_events):
        return None
    if rng.random() < _cfg.FLEET_FEVER_CHANCE * (1.0 + max(0.0, slum_index)):
        return copy.deepcopy(YELLOW_FEVER)
    return None


# The turns, counted from the turn an event begins, on which its mark on a house's books is
# expected: (first, last). Holy Week: the week itself and the one after (less was made, so less
# is to hand). The fleet: the turn after it leaves, when sales fall back. A house that has
# already lived through the event is not woken by a fall on those turns (HouseMemory.note_calendar).
CALENDAR_SHADOW = {
    HOLY_WEEK.name:      (0, HOLY_WEEK.duration),
    TREASURE_FLEET.name: (TREASURE_FLEET.duration, TREASURE_FLEET.duration),
}


def season_of(turn: int) -> int:
    """The season of the year a turn falls in, 1..TURNS_PER_YEAR. Turn 1 is season 1."""
    from c1600.sim import config as _cfg
    return (max(1, int(turn)) - 1) % max(1, _cfg.TURNS_PER_YEAR) + 1


def _season(configured: int) -> int:
    """A configured season held inside the year, so a shorter year still has every event."""
    from c1600.sim import config as _cfg
    return min(max(1, int(configured)), max(1, _cfg.TURNS_PER_YEAR))


def calendar_events(turn: int, rng: random.Random) -> List[WorldEvent]:
    """The calendar's events that begin this turn. Holy Week comes every year; the fleet
    comes in its season in CALENDAR_FLEET_ODDS of the years (one draw a year, in that season)."""
    from c1600.sim import config as _cfg
    season, out = season_of(turn), []
    if season == _season(_cfg.CALENDAR_HOLY_WEEK_SEASON):
        hw = copy.deepcopy(HOLY_WEEK)
        hw.food_mult = getattr(_cfg, "HOLY_WEEK_FOOD_MULT", None)    # halts work, not eating (2026-12-22)
        out.append(hw)
    if season == _season(_cfg.CALENDAR_FLEET_SEASON) and rng.random() < _cfg.CALENDAR_FLEET_ODDS:
        out.append(copy.deepcopy(TREASURE_FLEET))
    return out


def calendar_outlook(turn: int) -> List[str]:
    """What anyone in the city knows of the year ahead, for a briefing written after `turn`."""
    from c1600.sim import config as _cfg
    year = max(1, _cfg.TURNS_PER_YEAR)
    def when(configured):
        n = (_season(configured) - season_of(turn)) % year              # 0 = it was this turn
        return "was this turn" if n == 0 else "next turn" if n == 1 else "in {} turns".format(n)
    return ["Calendar:         season {} of {}. Holy Week {} (work and trade stop, food still sells); the fleet, "
            "two years in three, {} (about {:,} people ashore while it stays: more buyers, dearer rents; "
            "they sail with it).".format(
                season_of(turn), year, when(_cfg.CALENDAR_HOLY_WEEK_SEASON), when(_cfg.CALENDAR_FLEET_SEASON),
                _cfg.FLEET_PEOPLE)]


# ---------------------------------------------------------------------------
# DRAW
# ---------------------------------------------------------------------------

def draw_event(rng: random.Random) -> Optional[WorldEvent]:
    """
    Sample one event from EVENT_TABLE using its probability weights.

    Returns a deep-copied WorldEvent so callers can mutate `duration`
    without affecting the master table.  Returns None for the null entry.
    """
    ev = rng.choices(_EV_EVENTS, weights=_EV_WEIGHTS, k=1)[0]
    if ev.name == "":
        return None
    return copy.deepcopy(ev)


# ---------------------------------------------------------------------------
# AGGREGATE MODIFIERS
# ---------------------------------------------------------------------------

def aggregate_mods(active_events: List[WorldEvent]) -> dict:
    """
    Combine all currently-active events into a single modifier dict.

    Modifiers are multiplicative:  two events each halving cotton regen
    result in cotton_regen_mult = 0.25 (not 0.5).

    Returns
    -------
    dict with keys:
        cotton_regen_mult, dye_regen_mult, demand_mult, labour_mult, food_mult
    All default to 1.0 (no effect) when no events are active.
    """
    mods = {
        "cotton_regen_mult": 1.0,
        "dye_regen_mult":    1.0,
        "demand_mult":       1.0,
        "labour_mult":       1.0,
        "food_mult":         1.0,
    }
    for ev in active_events:
        mods["cotton_regen_mult"] *= ev.cotton_regen_mult
        mods["dye_regen_mult"]    *= ev.dye_regen_mult
        mods["demand_mult"]       *= ev.demand_mult
        mods["food_mult"]         *= ev.demand_mult if getattr(ev, "food_mult", None) is None else ev.food_mult
        mods["labour_mult"]       *= ev.labour_mult
    return mods


# ---------------------------------------------------------------------------
# APPLY PENALTIES
# ---------------------------------------------------------------------------

def apply_penalties(
    ev:       WorldEvent,
    market:   "Market",
    agents:   list,
    rng:      random.Random,
    governor: object = None,
) -> List[str]:
    """
    Apply the one-time effects of a newly-fired event:
      - price_shock  → immediately adjusts market.last_price
      - gold_penalty → deducts gold from the targeted agent(s)

    Called ONCE when the event fires (not on subsequent duration turns).
    Returns a list of log strings describing what happened.

    Parameters
    ----------
    ev       : the freshly-drawn WorldEvent
    market   : Market instance (for price_shock)
    agents   : list of Agent / Company instances (for gold_penalty)
    rng      : seeded Random for "random2" target selection
    governor : Governor instance (optional) — if provided, guards spending
               moderates gold_penalty amounts proportionally.
               At guards_effectiveness=1.0: penalty × (1 - GOV_GUARDS_CRIME_REDUCTION)
               At guards_effectiveness=0.0: penalty unchanged.
    """
    from c1600.sim import config as _cfg
    log: List[str] = []

    # ── Guards moderation factor ───────────────────────────────────────────
    # Governor guards spending reduces crime-related gold penalties.
    # This makes guard spending feel meaningful: hire more guards → fewer losses
    # when pirates raid or fiscal shocks hit.
    guards_eff = getattr(governor, "guards_effectiveness", 0.0) if governor else 0.0
    guard_reduction = guards_eff * _cfg.GOV_GUARDS_CRIME_REDUCTION
    penalty_mult    = max(0.0, 1.0 - guard_reduction)

    # ── Price shock ────────────────────────────────────────────────────────
    if ev.price_shock:
        resource, mult = ev.price_shock
        if resource in market.last_price:
            old   = market.last_price[resource]
            new   = market._clamp_price(resource, old * mult)
            market.last_price[resource] = new
            log.append(
                f"Price shock: {resource} {old:.2f} → {new:.2f} PoE "
                f"(×{mult:.2f})"
            )

    # ── Gold penalty ───────────────────────────────────────────────────────
    if ev.gold_penalty:
        target, raw_amount = ev.gold_penalty
        amount  = raw_amount * penalty_mult
        solvent = [a for a in agents if not getattr(a, "bankrupt", False)]

        # Build guard mitigation note for log
        guard_note = ""
        if guards_eff > 0.01:
            guard_note = (
                f" [guardias {guards_eff:.0%} → "
                f"−{guard_reduction:.0%}: {raw_amount:.0f}→{amount:.0f}]"
            )

        if target == "all":
            for a in solvent:
                a.gold -= amount
            log.append(
                f"Gold penalty: all {len(solvent)} agents lose "
                f"{amount:.0f} PoE.{guard_note}"
            )

        elif target == "richest":
            if solvent:
                victim = max(solvent, key=lambda a: a.gold)
                victim.gold -= amount
                log.append(
                    f"Gold penalty: {victim.name} (richest) "
                    f"fined {amount:.0f} PoE.{guard_note}"
                )

        elif target == "poorest":
            if solvent:
                victim = min(solvent, key=lambda a: a.gold)
                victim.gold -= amount
                log.append(
                    f"Gold penalty: {victim.name} (poorest) "
                    f"penalised {amount:.0f} PoE.{guard_note}"
                )

        elif target == "random2":
            k       = min(2, len(solvent))
            victims = rng.sample(solvent, k=k)
            for v in victims:
                v.gold -= amount
            names = ", ".join(v.name for v in victims)
            log.append(
                f"Gold penalty: {names} each lose {amount:.0f} PoE.{guard_note}"
            )

        else:
            # target is a specific agent name
            matches = [a for a in solvent if a.name == target]
            for a in matches:
                a.gold -= amount
            if matches:
                log.append(
                    f"Gold penalty: {target} loses {amount:.0f} PoE.{guard_note}"
                )

    return log


@dataclass
class ImportArrival(WorldEvent):
    """A shipment of goods arrives from overseas."""
    pass

def handle_import_arrival(
    market:       "Market",
    turn:         int,
    rng:          random.Random,
    trade_policy: object = None,
    allowed_goods = None,
) -> Optional[ImportArrival]:
    """
    Check if an import shipment should arrive and, if so, create sell orders.

    trade_policy (TradePolicy or None)
        If supplied, each good's import_tariff() rate is applied on top of
        the base FOB×markup price.  The tariffed price is what consumers see;
        the tariff portion is collected by market.tariff_revenue at fill time.
    """
    from c1600.sim import config as cfg

    if turn == 0 or turn % cfg.IMPORT_FREQUENCY_TURNS != 0:
        return None

    importable_goods   = [g for g in cfg.FOB_PRICES if allowed_goods is None or g in allowed_goods]
    goods_in_shipment  = rng.sample(importable_goods, k=cfg.IMPORT_SHIPMENT_SIZE)
    tariff_descriptions = []

    for good in goods_in_shipment:
        fob_price    = cfg.FOB_PRICES[good]
        base_price   = fob_price * cfg.IMPORT_MARKUP_FACTOR
        tariff_rate  = (
            trade_policy.import_tariff(good)
            if trade_policy is not None else 0.0
        )
        ask_price    = base_price * (1.0 + tariff_rate)
        quantity     = 100
        market.post_import_sell_order(-1, good, quantity, ask_price, tariff_rate)

        if tariff_rate > 0:
            tariff_descriptions.append(
                f"{good} +{tariff_rate:.0%} arancel"
            )

    desc = "Una galera comercial de Sevilla llega cargada de mercancías europeas."
    if tariff_descriptions:
        desc += " Aranceles: " + ", ".join(tariff_descriptions) + "."

    event = ImportArrival(
        name="Import Shipment",
        description=desc,
        duration=1,
    )
    return event


# ---------------------------------------------------------------------------
# TICK DURATION
# ---------------------------------------------------------------------------

def tick_durations(active_events: List[WorldEvent]) -> List[WorldEvent]:
    """
    Decrement duration on all active events.
    Returns a new list containing only events with duration > 0 remaining.

    Call this AFTER aggregate_mods has been applied for the current turn.
    """
    still_active = []
    for ev in active_events:
        ev.duration -= 1
        if ev.duration > 0:
            still_active.append(ev)
    return still_active
