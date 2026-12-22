"""Needs satisfied by goods, steps N1 and N2 (ruling E40, docs/core/NEEDS_DESIGN.md): the table, the
amounts, what the needs ask, and the buying by need."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems import needs


def _engine(seed=1700):
    return SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")


def _today_at_base(e):
    for c in e.town.strata_gold:
        e.town.strata_gold[c] = 0.0                      # no purse, so no boost on any good
    return needs.today_as_needs(e.town, e.town.consumer_demand(market=None))


def test_the_table_names_real_goods_and_every_class_has_amounts_for_real_needs():
    for n, row in config.NEEDS.items():
        assert row["elasticity"] < 0, n
        for g, w in row["goods"].items():
            assert g in BASE_PRICES and 0 < w <= 1.0, (n, g)
    for c in needs.CLASSES:
        assert config.NEEDS_AMOUNT[c] and set(config.NEEDS_AMOUNT[c]) <= set(config.NEEDS), c
    assert needs.needs_of("poor")[:2] == ["water", "basic_food"]      # water, then basic food, is bought first (agua.py)
    assert set(config.NEEDS_FLOOR) <= set(config.NEEDS)
    for gone in ("NEEDS_DEMAND", "SUBSTITUTES", "STRATA_DIRECT_DEMAND", "ERA_STANDIN_DEMAND", "DEMAND_ELASTICITY"):
        assert not hasattr(config, gone), gone           # the needs are the demand; the old tables retired (N6)


def test_the_amounts_are_what_each_class_asks_today_at_base_prices_within_five_per_cent():
    e = _engine()
    today = _today_at_base(e)
    ask = needs.asked(e.town, None)
    for c in needs.CLASSES:
        for n in needs.needs_of(c):
            assert ask[c][n] == pytest.approx(today[c][n], rel=0.05), (c, n)
    assert sum(v for c in ask for v in ask[c].values()) == pytest.approx(
        sum(v for c in today for n, v in today[c].items() if n != "(none)"), rel=0.05)


def test_what_no_need_asks_for_is_only_the_highs_cloth():
    """Daniel, 2026-12-10: paper and livestock are back in their needs. The high class has no
    simple clothing need, so the little cloth it asks for today has no need."""
    assert config.NEEDS_LEFT_OUT == ()
    e = _engine()
    parts = e.town.class_parts(e.town.consumer_demand(market=None))
    allowed = e.town.allowed_goods
    for c in needs.CLASSES:
        covered = {g for n in needs.needs_of(c) for g in needs.goods_of(n, allowed)}
        loose = {g for g, q in parts[c].items() if q > 0 and g not in covered}
        assert loose <= set(config.NEEDS_LEFT_OUT) | ({"cloth"} if c == "high" else set()), (c, loose)


def test_a_good_of_two_needs_is_shared_between_them_and_one_left_out_meets_none(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_LEFT_OUT", ("paper_bundle", "livestock"))
    e = _engine()
    got = needs.today_as_needs(e.town, {"bread": 10.0, "paper_bundle": 4.0})
    part = e.town.class_parts({"bread": 10.0})["middle"]["bread"] * BASE_PRICES["bread"]
    assert got["middle"]["basic_food"] == pytest.approx(part / 2) == got["middle"]["good_food"]
    assert "good_food" not in got["poor"] and got["poor"]["basic_food"] > 0
    assert got["high"]["(none)"] == pytest.approx(4.0 * BASE_PRICES["paper_bundle"])
    assert "paper_bundle" not in needs.goods_of("fine_goods") and "livestock" not in needs.goods_of("basic_food")


def test_a_need_follows_headcount_and_its_price_and_basic_food_keeps_a_floor():
    e = _engine()
    base = needs.asked(e.town, None)
    e.town.population *= 2
    assert needs.asked(e.town, None)["poor"]["basic_food"] == pytest.approx(2 * base["poor"]["basic_food"], rel=1e-3)
    e.town.population //= 2

    class Dear:
        def __init__(self, mult): self.mult = mult
        def get_price(self, g): return BASE_PRICES[g] * self.mult
    dear = needs.asked(e.town, Dear(2.0))
    el = lambda n: config.NEEDS[n]["elasticity"]
    assert dear["high"]["fine_goods"] == pytest.approx(base["high"]["fine_goods"] * 2 ** el("fine_goods"), rel=1e-3)
    assert dear["poor"]["basic_food"] == pytest.approx(base["poor"]["basic_food"] * 2 ** el("basic_food"), rel=1e-3)
    assert dear["poor"]["basic_food"] > dear["high"]["fine_goods"] / base["high"]["fine_goods"] * base["poor"]["basic_food"]
    ruin = needs.asked(e.town, Dear(1e6))
    assert ruin["poor"]["basic_food"] == pytest.approx(0.30 * base["poor"]["basic_food"], rel=1e-3)


def test_a_need_with_no_good_in_the_era_asks_nothing():
    e = _engine()
    e.town.allowed_goods = {"maize", "bread"}                    # the poor's staple is maize since E80
    ask = needs.asked(e.town, None)
    assert "tobacco" not in ask["poor"] and ask["poor"]["basic_food"] > 0


def test_the_turn_log_records_the_needs():
    e = _engine()
    for _ in range(6):
        e.run_turn()
    rec = e.town.snapshot()["needs"]
    assert rec["poor"]["basic_food"] > 0 and set(rec) == set(needs.CLASSES)


class _Prices:
    def __init__(self, mult=1.0, **own): self.mult, self.own = mult, own
    def get_price(self, g): return BASE_PRICES[g] * self.own.get(g, self.mult)


def test_what_is_recorded_is_this_turns_needs_at_this_turns_prices_and_events(monkeypatch):
    e = _engine()
    e.town.consumer_demand(demand_mult=1.0, market=_Prices(1.0))
    first = {c: dict(v) for c, v in e.town.needs_asked.items()}
    e.town.consumer_demand(demand_mult=0.5, market=_Prices(2.0))
    want = needs.asked(e.town, _Prices(2.0), 0.5, e.town.needs_avail)
    if config.WATER_ON:       # water keeps its own amount, not the turn's events (agua.py; QA round 2, F16)
        assert sum(v.get("water", 0.0) for v in e.town.needs_asked.values()) == pytest.approx(e.town._last_demand["water"], abs=0.05)
        want = {c: {n: q for n, q in v.items() if n != "water"} for c, v in want.items()}
    got = {c: {n: q for n, q in v.items() if n != "water" or not config.WATER_ON} for c, v in e.town.needs_asked.items()}
    assert got == want != first
    assert e.town.needs_asked["high"]["fine_goods"] == pytest.approx(
        first["high"]["fine_goods"] * 0.5 * 2 ** config.NEEDS["fine_goods"]["elasticity"], rel=1e-3)


def test_each_class_is_counted_by_its_own_people():
    e = _engine()
    base = needs.asked(e.town, None)
    e.town.strata_fracs = {"poor": 0.3, "middle": 0.3, "high": 0.4}
    now = needs.asked(e.town, None)
    assert now["poor"]["basic_food"] == pytest.approx(0.5 * base["poor"]["basic_food"], rel=1e-3)
    assert now["middle"]["good_food"] == pytest.approx(base["middle"]["good_food"], rel=1e-3)
    assert now["high"]["fine_drink"] == pytest.approx(4.0 * base["high"]["fine_drink"], rel=1e-3)


def test_the_price_index_reads_only_goods_of_the_era_and_only_basic_food_and_water_have_a_floor():
    e = _engine()
    allowed = e.town.allowed_goods
    assert "rum" not in allowed and "molasses" in allowed
    assert needs.price_index("drink", _Prices(1.0, rum=1000.0), allowed) == pytest.approx(1.0)
    assert needs.price_index("drink", _Prices(1.0, molasses=3.0), allowed) > 1.0
    base, ruin = needs.asked(e.town, None), needs.asked(e.town, _Prices(1e6))
    for c in needs.CLASSES:
        for n, v in ruin[c].items():
            floor = {"basic_food": 0.30, "water": 0.60}.get(n)                 # water: WATER_DEMAND_FLOOR (agua.py)
            assert (v == pytest.approx(floor * base[c][n], rel=1e-3)) if floor else (v < 0.05 * base[c][n]), (c, n)


def test_a_class_buys_its_needs_in_the_tables_order():
    assert needs.needs_of("middle") == ["water", "basic_food", "good_food", "simple_clothing", "fine_clothing", "drink", "tobacco"]
    assert needs.needs_of("high") == ["water", "basic_food", "good_food", "fine_clothing", "drink", "fine_drink", "tobacco", "fine_goods"]


# --------------------------------------------------------------------------- N2: buying by need
def _on(monkeypatch):
    e = _engine()
    for c in e.town.strata_gold:
        e.town.strata_gold[c] = 0.0
    return e


def _kept_at_base(e):
    """{(class, good): units} of config.NEEDS_OTHER a class keeps, at base prices and with empty purses, by the
    old table's own formula (the base for the town's buyers, at least a unit, shared by class_shares), worked out
    here and not by Town.consumer_demand: kept only where no need of the class lists the good."""
    scale = e.town.consumer_population / config.DEMAND_SCALE_POP
    shares, allowed, out = e.town.class_shares(), e.town.allowed_goods, {}
    for g, row in config.NEEDS_OTHER.items():
        if allowed is not None and g not in allowed:
            continue
        for c in needs.CLASSES:
            if g not in {x for n in needs.needs_of(c) for x in needs.goods_of(n, allowed)}:
                out[(c, g)] = max(1.0, row["base"] * scale) * shares[g][c]
    return out


def test_at_base_prices_the_town_asks_what_its_needs_are_worth(monkeypatch):
    """N2; since N6 the old table is gone, so the town's demand is checked against the needs' own value: at base
    prices, the goods asked for (water aside, which keeps its own rule) are worth what the classes asked of their
    needs, and what NEEDS_OTHER keeps for them; and they come in the fill order."""
    e = _engine()
    for c in e.town.strata_gold:
        e.town.strata_gold[c] = 0.0
    now = e.town.consumer_demand(market=_Prices(1.0))
    asked = sum(v for row in e.town.needs_asked.values() for n, v in row.items() if n != "water")
    kept = sum(q * BASE_PRICES[g] for (_c, g), q in _kept_at_base(e).items())
    assert kept > 0                                              # the high class's cloth
    assert sum(q * BASE_PRICES[g] for g, q in now.items() if g != "water") == pytest.approx(asked + kept, rel=1e-4)   # each good rounded to 0.01
    first = [g for g in config.NEEDS_FILL_ORDER if g in now]
    assert list(now)[:len(first)] == first                       # the staples first


def test_the_mix_is_todays_at_base_and_a_dear_good_loses_part_of_its_share_not_all():
    e = _engine()
    allowed = e.town.allowed_goods
    at_base = needs.mix("poor", "basic_food", _Prices(1.0), allowed)
    assert at_base == pytest.approx({g: s for g, s in config.NEEDS_MIX["poor"]["basic_food"].items() if s > 0}, rel=1e-2)
    dear = needs.mix("poor", "basic_food", _Prices(1.0, maize=2.0), allowed)       # the poor's staple since E80
    assert 0 < dear["maize"] < at_base["maize"] and dear["salted_fish"] > at_base["salted_fish"]     # split, not cheapest-takes-all
    assert sum(dear.values()) == pytest.approx(1.0)
    assert dear["maize"] == pytest.approx(at_base["maize"] / 4 / (1 - at_base["maize"] + at_base["maize"] / 4), rel=1e-3)
    assert "wine_cask" not in needs.mix("poor", "drink", _Prices(1.0, molasses=50.0), allowed)   # a share of 0 stays 0


def test_a_good_of_a_later_era_takes_a_share_and_one_not_in_the_era_takes_none():
    assert "rum" not in needs.mix("poor", "drink", None, {"molasses", "wine_cask"})
    later = needs.mix("poor", "drink", None, {"molasses", "rum"})
    assert later["rum"] == pytest.approx(0.5) == later["molasses"]
    high = needs.mix("high", "drink", None, {"molasses", "rum", "wine_cask"})    # rum starts at the mean of the named shares
    assert high["rum"] == pytest.approx(0.5 / 1.5) and high["wine_cask"] == pytest.approx(0.926 / 1.5)


def test_a_good_the_class_could_not_get_loses_share_next_turn_and_never_all_of_it(monkeypatch):
    e = _on(monkeypatch)
    allowed = e.town.allowed_goods
    base = needs.mix("poor", "basic_food", None, allowed)
    none = needs.mix("poor", "basic_food", None, allowed, {"maize": 0.0})          # the poor's staple since E80
    assert none["maize"] == pytest.approx(base["maize"] * 0.25 / (1 - base["maize"] + base["maize"] * 0.25), rel=1e-3)

    class M(_Prices):
        unmet_demand, needs_short = {}, {}
    m = M(1.0)
    full = dict(e.town.consumer_demand(market=m))
    m.unmet_demand = {"maize": e.town._last_demand["maize"], "salted_fish": e.town._last_demand["salted_fish"]}
    m.needs_short = {"maize": e.town._last_demand["maize"]}      # maize sold out; salted fish was on sale, not paid for
    now = e.town.consumer_demand(market=m)
    assert e.town.needs_avail["maize"] == pytest.approx(0.5) and e.town.needs_avail["salted_fish"] == pytest.approx(1.0)
    # the town's demand follows it: at half its availability maize, 0.81 of the poor's mix, keeps 0.405 / (0.405 + 0.19)
    # = 0.68 of it, about 0.84 of its share (bread, at 0.56, fell to about 0.7)
    assert now["maize"] < 0.88 * full["maize"] and now["salted_fish"] > full["salted_fish"]
    before = dict(e.town.needs_avail)
    e.town.consumer_demand()                                     # the Governor's reckoning, without a market
    assert e.town.needs_avail == before


def test_what_no_need_lists_is_asked_for_as_the_old_table_did(monkeypatch):
    e = _engine()
    for c in e.town.strata_gold:
        e.town.strata_gold[c] = 0.0
    now = e.town.class_parts(e.town.consumer_demand(market=_Prices(1.0)))["high"]["cloth"]
    assert now > 0 and now == pytest.approx(_kept_at_base(e)[("high", "cloth")], abs=0.005)   # the town's cloth is rounded to 0.01


def test_each_class_buys_from_its_own_purse_and_money_keeps_its_names(monkeypatch):
    e = _engine()
    for _ in range(30):
        before = dict(e.town.strata_gold)
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        assert all(v >= -1e-6 for v in e.town.strata_gold.values())
        assert all(0 <= e.town.strata_spent_this_turn[c] for c in before)
    assert e.town.needs_asked["poor"]["basic_food"] > 0 and e.town.needs_parts["poor"]["basic_food"]


def test_short_of_a_sold_out_good_a_class_asks_the_needs_goods_still_on_sale():
    B = BASE_PRICES
    need = {"bread": 10.0, "grain": 20.0, "flour": 4.0, "fresh_fish": 6.0}       # asked for this need
    asked_c = dict(need, bread=20.0)                                             # half the bread was for another need
    rem = {"bread": 8.0, "flour": 1.0, "fresh_fish": 2.0}
    short, extras = needs.spill(need, asked_c, rem, on_sale={"grain", "fresh_fish"})
    # bread and flour are sold out; fish is on sale and unpaid for, so it is not short; only grain was served in full
    assert short == pytest.approx({"bread": 8.0 * 0.5 * B["bread"], "flour": 1.0 * B["flour"]})
    assert extras == pytest.approx({"grain": 0.8 * sum(short.values()) / B["grain"]})
    assert needs.spill(need, asked_c, rem, on_sale={"fresh_fish"}) == (short, {})  # nothing served and on sale
    assert needs.spill(need, asked_c, {}, on_sale={"grain"})[1] == {}             # short of nothing
    got = needs.stood_in(short, "grain", 10.0)
    assert sum(u * B[g] for g, u in got.items()) == pytest.approx(10.0 * B["grain"])   # counted once, at its value
    assert got["bread"] * B["bread"] / (got["flour"] * B["flour"]) == pytest.approx(short["bread"] / short["flour"])
    assert needs.stood_in(short, "grain", 0.0) == {}


def test_in_a_run_what_stands_in_is_not_also_counted_as_bought(monkeypatch):
    e = _engine()
    seen = 0.0
    for _ in range(40):
        e.run_turn()
        seen += sum(e.town.substituted.values())
        for c, goods in e.town.class_bought.items():
            for g, q in goods.items():
                assert q <= e.town.class_parts(e.town._last_demand)[c].get(g, 0.0) + 1e-6, (c, g)
        assert set(e.market.needs_short) <= {g for g, q in e.market.unmet_demand.items() if q > 0}
    assert seen > 0
    monkeypatch.setattr(config, "NEEDS_SPILL_SHARE", 0.0)
    e = _engine()
    for _ in range(40):
        e.run_turn()
        assert not e.town.substituted


def test_the_towns_demand_turns_from_a_dear_good_to_the_needs_others(monkeypatch):
    e = _on(monkeypatch)
    base = dict(e.town.consumer_demand(market=_Prices(1.0)))
    dear = e.town.consumer_demand(market=_Prices(1.0, bread=2.0))
    assert dear["bread"] < 0.5 * base["bread"] and dear["grain"] > 1.2 * base["grain"]
    # a good the class does not buy for the need does not move the need's price: wine is not the poor's drink
    assert needs.asked(e.town, _Prices(1.0, wine_cask=10.0))["poor"]["drink"] == pytest.approx(needs.asked(e.town, None)["poor"]["drink"])
    assert needs.price_index("drink", _Prices(1.0, wine_cask=10.0), None, {"molasses": 1.0}) == pytest.approx(1.0)


def test_a_save_carries_the_needs_and_the_run_goes_on_the_same(monkeypatch, tmp_path):
    from c1600.sim import worldstate
    a = _engine()
    for _ in range(8):
        a.run_turn()
    path = str(tmp_path / "s.json")
    worldstate.save(a, path)
    b = worldstate.load(path)
    assert b.town.needs_avail == a.town.needs_avail
    for _ in range(5):
        a.run_turn(); b.run_turn()
    assert all(a.market.get_price(g) == b.market.get_price(g) for g in BASE_PRICES)
    assert a.town.population == b.town.population and a.town.strata_gold == b.town.strata_gold

