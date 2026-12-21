"""Needs, step N3 (ruling E40, docs/core/NEEDS_DESIGN.md §4, steps 4 and 5): with the needs buying,
contentment reads each class's needs met by value, growth reads the basic needs, and people leave on a
long shortage of basic food."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems import needs


@pytest.fixture()
def town(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    t = e.town
    t.market_resident_share = {c: 1.0 for c in needs.CLASSES}
    t.class_substituted = {c: {} for c in needs.CLASSES}
    return t


def _usual(t, c, n):
    return needs.met(t)[c][n][1]


def _buy(t, c, need, shares, scale=1.0, fresh=True):
    """The class buys `need` at its usual value, split by `shares` (value), `scale` of it; `fresh` clears what
    every class bought before."""
    v = _usual(t, c, need) * scale
    if fresh:
        t.class_bought = {k: {} for k in needs.CLASSES}
        t.needs_parts = {k: {} for k in needs.CLASSES}
    for g, s in shares.items():
        q = v * s / BASE_PRICES[g]
        t.class_bought[c][g] = q
        t.needs_parts[c].setdefault(need, {})[g] = q


def _fill(t, c, n):
    m, u = needs.met(t)[c][n]
    return m / u


@pytest.mark.parametrize("scenario", ["cartagena_1600", "default", "frontier"])
def test_the_usual_mix_bought_in_full_meets_the_need_whole(monkeypatch, scenario):
    """In every roster, goods of a later era (rum) too (QA F5)."""
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    t = SimEngine(seed=1700, verbose=False, scenario=scenario).town
    t.market_resident_share = {c: 1.0 for c in needs.CLASSES}
    t.class_substituted = {c: {} for c in needs.CLASSES}
    for c in needs.CLASSES:
        for n in needs.needs_of(c):
            shares = needs.mix(c, n, None, t.allowed_goods)
            if not shares:
                continue
            _buy(t, c, n, shares)
            assert _fill(t, c, n) == pytest.approx(1.0, abs=1e-6), (scenario, c, n)


def test_a_shortage_of_the_good_most_of_the_food_came_from_bites_hardest(town):
    mix = {g: s for g, s in config.NEEDS_MIX["poor"]["basic_food"].items() if s > 0}
    tot = sum(mix.values())
    mix = {g: s / tot for g, s in mix.items()}
    without = lambda gone: {g: s for g, s in mix.items() if g != gone}        # noqa: E731
    _buy(town, "poor", "basic_food", without("bread"))                         # bread carried 0.56
    no_bread = _fill(town, "poor", "basic_food")
    _buy(town, "poor", "basic_food", without("grain"))                         # grain 0.08
    no_grain = _fill(town, "poor", "basic_food")
    assert no_bread < 0.5 < 0.9 < no_grain


def test_a_good_counts_by_its_weight_in_the_need(town):
    _buy(town, "poor", "basic_food", {"grain": 1.0})                         # weight 1.0
    grain = _fill(town, "poor", "basic_food")
    _buy(town, "poor", "basic_food", {"cured_meat": 1.0})                    # weight 0.8
    meat = _fill(town, "poor", "basic_food")
    assert meat == pytest.approx(grain * 0.8)


def test_a_good_asked_for_two_needs_is_shared_between_them_as_asked(town):
    c = "middle"
    v = _usual(town, c, "basic_food")
    q = v / BASE_PRICES["bread"]
    town.class_bought = {k: {} for k in needs.CLASSES}
    town.class_bought[c]["bread"] = q
    town.needs_parts = {k: {} for k in needs.CLASSES}
    town.needs_parts[c] = {"basic_food": {"bread": q / 4}, "good_food": {"bread": 3 * q / 4}}
    m = needs.met(town)[c]
    wb, wg = needs.mean_weight(c, "basic_food"), needs.mean_weight(c, "good_food")
    assert m["basic_food"][0] == pytest.approx(v / 4 * 0.9 / wb)
    assert m["good_food"][0] == pytest.approx(3 * v / 4 * 1.0 / wg)


def test_what_stood_in_counts_and_the_fleets_share_does_not(town):
    _buy(town, "poor", "basic_food", {"grain": 1.0}, scale=0.5)
    town.class_substituted = {k: {} for k in needs.CLASSES}
    town.class_substituted["poor"]["grain"] = town.class_bought["poor"]["grain"]   # as much again stood in
    assert _fill(town, "poor", "basic_food") == pytest.approx(1.0 / needs.mean_weight("poor", "basic_food"))
    town.market_resident_share["poor"] = 0.5
    assert _fill(town, "poor", "basic_food") == pytest.approx(0.5 / needs.mean_weight("poor", "basic_food"))


def test_basic_food_weighs_more_in_contentment_than_tobacco():
    full = {"basic_food": (1.0, 1.0), "tobacco": (1.0, 1.0), "drink": (1.0, 1.0)}
    no_food = dict(full, basic_food=(0.0, 1.0))
    no_tobacco = dict(full, tobacco=(0.0, 1.0))
    assert needs.contentment(full) == pytest.approx(1.0)
    assert needs.contentment(no_food) < needs.contentment(no_tobacco) < 1.0
    assert needs.contentment(dict(full, drink=(5.0, 1.0))) == pytest.approx(1.0)          # more than asked counts whole


def test_basic_needs_are_met_over_the_people_each_at_most_whole():
    met_ = {"poor": {"basic_food": (0.5, 1.0), "tobacco": (0.0, 1.0)}, "high": {"basic_food": (1.0, 1.0)}}
    assert needs.basic_met(met_, {"poor": 0.8, "high": 0.2}, ("basic_food",)) == pytest.approx(0.8 * 0.5 + 0.2 * 1.0)
    met_["high"]["basic_food"] = (9.0, 1.0)                           # a full class does not make up for a hungry one
    assert needs.basic_met(met_, {"poor": 0.8, "high": 0.2}, ("basic_food",)) == pytest.approx(0.8 * 0.5 + 0.2 * 1.0)


def test_the_usual_is_the_residents_not_the_fleets_people(town):
    c, n = "poor", "basic_food"
    usual = _usual(town, c, n)
    k = town.population * town.strata_fracs[c] / (config.STRATA_POOR_SHARE * config.DEMAND_SCALE_POP)
    assert usual == pytest.approx(config.NEEDS_AMOUNT[c][n] * k)
    town.consumers = lambda cls: 1e6                                  # the fleet ashore
    assert _usual(town, c, n) == pytest.approx(usual)


def test_a_classs_contentment_is_its_needs_met(town):
    c = "poor"
    _buy(town, c, "basic_food", needs.mix(c, "basic_food", None, town.allowed_goods), scale=0.5)
    town.strata_happiness[c] = prev = 0.9
    town.update_happiness({})
    w = 1.0 / max(1, config.HAPPINESS_ROLL_TURNS)
    want = needs.contentment(needs.met(town)[c])
    assert want < 0.5
    assert town.strata_happiness[c] == pytest.approx(prev * (1 - w) + want * w, abs=1e-4)


def test_basic_and_food_met_roll_from_a_town_fed(town):
    w = 1.0 / max(1, config.HAPPINESS_ROLL_TURNS)
    hungry = {c: {"basic_food": (0.0, 1.0), "simple_clothing": (0.0, 1.0)} for c in needs.CLASSES}
    town._needs_met_turn(hungry, w)
    assert town.food_met == pytest.approx(1.0 - w, abs=1e-4)          # turn 1's empty market sends no one away
    assert town.basic_met == 0.0                                      # nor does it make the town grow
    town._needs_met_turn(hungry, w)
    assert town.food_met == pytest.approx((1.0 - w) ** 2, abs=1e-4)


def test_food_met_is_basic_food_alone_and_rolls_each_turn(town):
    """In a turn of the town: half the basic food bought and no clothing (QA re-check, two variants)."""
    for i, c in enumerate(needs.CLASSES):
        _buy(town, c, "basic_food", needs.mix(c, "basic_food", None, town.allowed_goods), scale=0.5, fresh=i == 0)
    town.update_happiness({})
    w = 1.0 / max(1, config.HAPPINESS_ROLL_TURNS)
    assert w < 1.0
    assert town.food_met == pytest.approx(1.0 * (1 - w) + 0.5 * w, abs=1e-3)   # clothing does not enter it, and it rolls
    first = town.basic_met
    assert first < 0.5                                                 # no clothing pulls the basic needs down
    town.update_happiness({})
    assert town.food_met == pytest.approx((1.0 - 0.5 * w) * (1 - w) + 0.5 * w, abs=1e-3)
    assert town.basic_met == pytest.approx(first, abs=1e-3)


def _growth(monkeypatch, basic, food, happiness, turns=1):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    t = e.town
    t.housing_capacity = t.population * 2
    t.basic_met, t.food_met, t.happiness = basic, food, happiness
    pop = t.population
    msgs = [e._city_growth_check() for _ in range(turns)]
    return t.population - pop, msgs


def test_the_town_grows_on_its_basic_needs_not_on_its_luxuries(monkeypatch):
    grew, _ = _growth(monkeypatch, basic=config.NEEDS_GROWTH_MET + 0.05, food=0.9, happiness=0.1)
    assert grew > 0
    grew, msgs = _growth(monkeypatch, basic=config.NEEDS_GROWTH_MET - 0.05, food=0.9, happiness=0.99)
    assert grew == 0 and "basic needs" in msgs[0]


def test_no_food_at_all_is_hunger_and_a_hungry_town_does_not_grow(monkeypatch):
    left, _ = _growth(monkeypatch, basic=0.9, food=0.0, happiness=0.99, turns=2)
    assert left < 0


def test_people_leave_after_two_turns_short_of_basic_food(monkeypatch):
    left, _ = _growth(monkeypatch, basic=0.3, food=config.NEEDS_LEAVE_MET - 0.05, happiness=0.99, turns=1)
    assert left == 0                                                  # one turn: a warning
    left, _ = _growth(monkeypatch, basic=0.3, food=config.NEEDS_LEAVE_MET - 0.05, happiness=0.99, turns=2)
    assert left < 0
    left, _ = _growth(monkeypatch, basic=0.3, food=config.NEEDS_LEAVE_MET + 0.05, happiness=0.01, turns=2)
    assert left == 0                                                  # unhappy, but fed: nobody leaves


def test_off_nothing_reads_the_needs(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", False)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.town.basic_met = 0.0                                            # a stale value from a run with them on
    tl = e.run_turn()
    assert "needs_met" not in tl["town"] and "basic_met" not in tl["town"]
    e.town.happiness, e.town.housing_capacity = 0.99, e.town.population * 2
    pop = e.town.population
    e._city_growth_check()
    assert e.town.population > pop


def test_a_run_with_the_needs_on_reads_them_and_balances_its_money(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
    for _ in range(12):
        m0 = e.money_stock()
        tl = e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
    tw = tl["town"]
    assert 0.0 <= tw["basic_met"] <= 1.0 and 0.0 <= tw["food_met"] <= 1.0
    assert set(tw["needs_met"]) == set(needs.CLASSES)
    assert all(0.0 <= f <= 1.0 for row in tw["needs_met"].values() for f in row.values())
    for c in needs.CLASSES:                                           # the class's contentment is its needs met
        row = needs.met(e.town)[c]
        assert needs.contentment(row) is not None


def test_a_save_carries_the_needs_met(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
    for _ in range(6):
        e.run_turn()
    p = str(tmp_path / "w.c16")
    e.save(p)
    f = SimEngine.load(p)
    assert f.town.basic_met == e.town.basic_met and f.town.needs_met == e.town.needs_met
    assert e.run_turn()["town"] == f.run_turn()["town"]
