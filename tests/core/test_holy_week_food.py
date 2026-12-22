# -*- coding: utf-8 -*-
"""Holy Week halts work and trade, not eating (Daniel, 2026-12-22: "Halts work, not eating";
docs/core/ECONOMY_JOURNAL.md, 2026-12-22). Before, its demand cut (0.3) fell on basic food too, and the
needs counted the cut as hunger: every class's basic food met read about 0.3 one turn in four."""
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."))

from c1600.sim import config, events
from c1600.sim.engine import SimEngine
from c1600.systems import needs


def _holy_week():
    for t in range(1, 9):
        got = [ev for ev in events.calendar_events(t, random.Random(1)) if ev.name == "Holy Week"]
        if got:
            return got[0]
    raise AssertionError("no Holy Week in two years")


def test_holy_week_cuts_trade_and_work_but_not_food():
    hw = _holy_week()
    mods = events.aggregate_mods([hw])
    assert mods["demand_mult"] == pytest.approx(0.3) and mods["labour_mult"] == pytest.approx(0.4)
    assert mods["food_mult"] == pytest.approx(config.HOLY_WEEK_FOOD_MULT) == pytest.approx(1.0)


def test_another_event_moves_food_as_it_moves_all_demand():
    quake = events.WorldEvent(name="quake", description="", demand_mult=0.5)
    assert events.aggregate_mods([quake])["food_mult"] == pytest.approx(0.5)
    assert events.aggregate_mods([quake, _holy_week()])["food_mult"] == pytest.approx(0.5)
    assert events.aggregate_mods([])["food_mult"] == pytest.approx(1.0)


def test_the_needs_ask_full_basic_food_and_cut_the_rest():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    usual = needs.asked(e.town, None)
    holy = needs.asked(e.town, None, 0.3, food_mult=1.0)
    assert tuple(config.EVENT_FOOD_NEEDS) == ("basic_food",)          # Daniel: basic food, not the rest (QA F4)
    for c in usual:
        assert holy[c]["basic_food"] == pytest.approx(usual[c]["basic_food"])
        for n in usual[c]:
            if n not in ("basic_food", "water") and usual[c][n] > 0:
                assert holy[c][n] < usual[c][n]                  # the rest is still cut
    assert needs.asked(e.town, None, 0.3) == needs.asked(e.town, None, 0.3, food_mult=None)   # no food_mult: as before


def test_in_a_run_holy_week_is_not_counted_as_hunger():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    met, pool, other = {}, {}, {}
    for t in range(1, 11):
        tl = e.run_turn()
        met[t] = tl["town"]["needs_met"]["poor"]["basic_food"]
        pool[t] = tl["town"]["labour_pool"]
        other[t] = sum(v for n, v in e.town.needs_asked["poor"].items() if n not in ("basic_food", "water"))
        assert abs(tl["flows"]["unexplained"]) < 1e-6
    holy = [t for t in met if events.season_of(t) == config.CALENDAR_HOLY_WEEK_SEASON]
    assert holy == [2, 6, 10]
    assert min(met[t] for t in holy[1:]) > 0.8                     # about 0.3 before (turn 2 is the market's first days)
    for t in holy[1:]:                                             # but the week still halts work and the rest of trade (QA F4)
        assert pool[t] < 0.6 * pool[t - 1]
        assert other[t] < 0.5 * other[t - 1]


def test_the_old_rule_returns_with_the_number(monkeypatch):
    monkeypatch.setattr(config, "HOLY_WEEK_FOOD_MULT", 0.3)
    assert events.aggregate_mods([_holy_week()])["food_mult"] == pytest.approx(0.3)
