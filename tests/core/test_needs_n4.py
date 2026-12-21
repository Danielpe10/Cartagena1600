"""Needs, step N4 (ruling E40, docs/core/NEEDS_DESIGN.md §4 step 1; Daniel, 2026-12-10, answer 2): a class
with money asks for more of its needs that are not basic. And water is a basic need (E75)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems import needs


def _engine(monkeypatch, seed=1700):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    return SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")


def _cover(t, c, turns):
    """Give class c's residents `turns` of its usual spending (the fleet's stake kept apart)."""
    t.strata_gold[c] = turns * needs.usual_spend(t, c) + t.fleet_stake.get(c, 0.0)


def test_the_usual_spending_is_the_residents_needs_at_base(monkeypatch):
    t = _engine(monkeypatch).town
    size = config.STRATA_MIDDLE_SHARE * config.DEMAND_SCALE_POP
    want = sum(config.NEEDS_AMOUNT["middle"].values()) * t.population * t.strata_fracs["middle"] / size
    assert needs.usual_spend(t, "middle") == pytest.approx(want)
    t.consumers = lambda cls: 1e6                                     # the fleet ashore is not the residents
    assert needs.usual_spend(t, "middle") == pytest.approx(want)


def test_a_class_with_money_asks_for_more_up_to_a_ceiling(monkeypatch):
    t = _engine(monkeypatch).town
    cover = float(config.NEEDS_WEALTH_COVER)
    for turns, want in ((0.0, 1.0), (cover, 1.0), (cover * 2.25, 2.25 ** config.NEEDS_WEALTH_POWER),
                        (cover * 1e4, config.NEEDS_WEALTH_MAX)):
        _cover(t, "middle", turns)
        assert needs.wealth(t, "middle") == pytest.approx(want, rel=1e-6), turns
    t.strata_gold["middle"] = -50.0                                   # in debt: asks what it asks today
    assert needs.wealth(t, "middle") == 1.0


def test_the_fleets_money_is_not_the_classs(monkeypatch):
    t = _engine(monkeypatch).town
    _cover(t, "middle", 0.0)
    t.fleet_stake["middle"] = 1e7
    t.strata_gold["middle"] += 1e7
    assert needs.wealth(t, "middle") == 1.0


def test_money_raises_the_needs_that_are_not_basic_and_no_other(monkeypatch):
    e = _engine(monkeypatch)
    t = e.town
    for c in needs.CLASSES:
        _cover(t, c, 0.0)
    before = needs.asked(t, e.market)
    _cover(t, "middle", config.NEEDS_WEALTH_COVER * 1e4)
    after = needs.asked(t, e.market)
    k = config.NEEDS_WEALTH_MAX
    assert set(after["middle"]) == set(before["middle"])
    raised = 0
    for n, v in before["middle"].items():
        if n in config.NEEDS_BASIC:
            assert after["middle"][n] == pytest.approx(v, abs=0.01), n
        else:
            assert after["middle"][n] == pytest.approx(v * k, rel=1e-3, abs=0.02), n
            raised += 1
    assert raised >= 3
    assert after["poor"] == before["poor"] and after["high"] == before["high"]


def test_a_class_with_money_spends_more_and_the_money_balances(monkeypatch):
    spent = {}
    for ceiling in (1.0, config.NEEDS_WEALTH_MAX):
        monkeypatch.setattr(config, "NEEDS_WEALTH_MAX", ceiling)
        e = _engine(monkeypatch, seed=42)
        _cover(e.town, "middle", config.NEEDS_WEALTH_COVER * 1e4)
        m0 = e.money_stock()
        e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        spent[ceiling] = e.town.strata_spent_this_turn["middle"]
    assert spent[config.NEEDS_WEALTH_MAX] > spent[1.0] * 1.1


def test_water_is_a_basic_need_for_growth(monkeypatch):
    """Daniel, 2026-12-21 (E75): water counts among the basic needs."""
    assert "water" in config.NEEDS_BASIC
    t = _engine(monkeypatch).town
    t.market_resident_share = {c: 1.0 for c in needs.CLASSES}
    t.class_substituted = {c: {} for c in needs.CLASSES}
    t.class_bought = {c: {} for c in needs.CLASSES}
    t.needs_parts = {c: {} for c in needs.CLASSES}
    for c in needs.CLASSES:
        for n in config.NEEDS_BASIC:
            shares = needs.mix(c, n, None, t.allowed_goods)
            if n not in needs.needs_of(c) or not shares:
                continue
            v = needs.met(t)[c][n][1]
            for g, s in shares.items():
                q = v * s / BASE_PRICES[g]
                t.class_bought[c][g] = t.class_bought[c].get(g, 0.0) + q
                t.needs_parts[c].setdefault(n, {})[g] = q
    full = needs.basic_met(needs.met(t), t.strata_fracs, config.NEEDS_BASIC)
    assert full == pytest.approx(1.0, abs=1e-3)
    for c in needs.CLASSES:
        for g in needs.goods_of("water", t.allowed_goods):
            t.class_bought[c][g] = 0.0
            t.needs_parts[c].get("water", {}).pop(g, None)
    assert needs.basic_met(needs.met(t), t.strata_fracs, config.NEEDS_BASIC) < config.NEEDS_GROWTH_MET   # no water: no growth
