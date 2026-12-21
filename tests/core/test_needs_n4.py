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


def _cover(t, c, times):
    """Give class c's residents `times` its reserve (the fleet's stake kept apart)."""
    t.strata_gold[c] = times * needs.reserve(t, c) + t.fleet_stake.get(c, 0.0)


def test_the_usual_spending_is_the_residents_needs_at_base(monkeypatch):
    t = _engine(monkeypatch).town
    size = config.STRATA_MIDDLE_SHARE * config.DEMAND_SCALE_POP
    want = sum(config.NEEDS_AMOUNT["middle"].values()) * t.population * t.strata_fracs["middle"] / size
    assert needs.usual_spend(t, "middle") == pytest.approx(want)
    t.consumers = lambda cls: 1e6                                     # the fleet ashore is not the residents
    assert needs.usual_spend(t, "middle") == pytest.approx(want)


def test_the_reserve_is_turns_of_spending_or_what_promotion_reads(monkeypatch):
    t = _engine(monkeypatch).town
    keep = needs.usual_spend(t, "middle") * config.NEEDS_WEALTH_COVER
    rise = t.promotion_reserve("middle")
    assert rise > 0 and t.promotion_reserve("high") == 0.0
    assert needs.reserve(t, "middle") == pytest.approx(max(keep, rise))
    assert needs.reserve(t, "high") == pytest.approx(needs.usual_spend(t, "high") * config.NEEDS_WEALTH_COVER)
    monkeypatch.setattr(config, "STRATA_PROMOTE_FULLNESS", 1e6)       # promotion asks more than four turns
    assert needs.reserve(t, "middle") == pytest.approx(t.promotion_reserve("middle")) and t.promotion_reserve("middle") > keep
    monkeypatch.setattr(config, "STRATA_PROMOTE_FULLNESS", 1e-6)      # and less
    assert needs.reserve(t, "middle") == pytest.approx(keep)


def test_a_class_holding_what_promotion_reads_still_rises(monkeypatch):
    """A class does not spend the money that makes some of it rise (QA, N4: spending it stopped promotion)."""
    e = _engine(monkeypatch)
    t = e.town
    monkeypatch.setattr(config, "STRATA_PROMOTE_FULLNESS", 1e3)       # promotion's reserve is the larger
    t.strata_gold["middle"] = t.promotion_reserve("middle") * 1.0001 + t.fleet_stake.get("middle", 0.0)
    assert needs.wealth(t, "middle") == pytest.approx(1.0, abs=1e-3)
    people = t.population * t.strata_fracs["middle"]
    for times, rises in ((1.0001, True), (0.9999, False)):              # the reserve is what promotion reads, no more
        own = t.promotion_reserve("middle") * times
        assert (own / people / t._promote_mark("middle") >= config.STRATA_PROMOTE_FULLNESS) is rises, times


def test_a_class_with_money_asks_for_more_up_to_a_ceiling(monkeypatch):
    t = _engine(monkeypatch).town
    for times, want in ((0.0, 1.0), (1.0, 1.0), (2.25, 2.25 ** config.NEEDS_WEALTH_POWER),
                        (1e4, config.NEEDS_WEALTH_MAX)):
        _cover(t, "middle", times)
        assert needs.wealth(t, "middle") == pytest.approx(want, rel=1e-6), times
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
    _cover(t, "middle", 1e4)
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


def test_the_fleets_people_ask_what_they_ask_whatever_the_residents_hold(monkeypatch):
    e = _engine(monkeypatch)
    t = e.town
    res = needs.residents_ratio(t, "middle")
    t.consumers = lambda cls: (t.population * t.strata_fracs[cls]) * 2.0   # as many visitors as residents
    _cover(t, "middle", 0.0)
    before = needs.asked(t, e.market)["middle"]
    _cover(t, "middle", 1e4)
    after = needs.asked(t, e.market)["middle"]
    k = config.NEEDS_WEALTH_MAX
    n = "fine_clothing"
    assert res > 0 and n not in config.NEEDS_BASIC
    assert after[n] == pytest.approx(before[n] * (1.0 + k) / 2.0, rel=1e-3, abs=0.02)   # only the residents' half


def test_the_residents_share_is_by_what_each_asked(monkeypatch):
    e = _engine(monkeypatch)
    t = e.town
    t.consumers = lambda cls: (t.population * t.strata_fracs[cls]) * 2.0   # as many visitors as residents
    for times, more in ((0.0, False), (1e4, True)):
        _cover(t, "middle", times)
        res = {}
        ask = needs.asked(t, e.market, residents=res)
        share = res["middle"] / sum(ask["middle"].values())
        if more:
            assert share > 0.5 + 1e-3                                  # the residents with money ask more
        else:
            assert share == pytest.approx(0.5, abs=1e-3)              # by headcount when no one is rich


def test_the_fleets_stake_pays_only_for_what_its_people_asked(monkeypatch):
    """QA r2: the visitors were charged a headcount share of the residents' extra spending."""
    drop = {}
    for ceiling in (1.0, config.NEEDS_WEALTH_MAX):
        monkeypatch.setattr(config, "NEEDS_WEALTH_MAX", ceiling)
        e = _engine(monkeypatch)
        for _ in range(60):
            e.run_turn()
            if e.town.fleet_buying("middle") > 0 and e.town.fleet_stake["middle"] > 200:
                break
        assert e.town.fleet_buying("middle") > 0
        e.town.strata_gold["middle"] += 1e6
        before = e.town.fleet_stake["middle"]
        m0 = e.money_stock()
        e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        drop[ceiling] = before - e.town.fleet_stake["middle"]
        assert e.town.market_resident_share["middle"] == pytest.approx(e.town.needs_resident_share["middle"])
    assert drop[1.0] > 0
    assert drop[config.NEEDS_WEALTH_MAX] <= drop[1.0] * 1.02


def test_a_class_with_money_spends_more_and_the_money_balances(monkeypatch):
    spent = {}
    for ceiling in (1.0, config.NEEDS_WEALTH_MAX):
        monkeypatch.setattr(config, "NEEDS_WEALTH_MAX", ceiling)
        e = _engine(monkeypatch, seed=42)
        _cover(e.town, "middle", 1e4)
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
