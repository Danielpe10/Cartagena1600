"""Needs satisfied by goods, step N1 (ruling E40, docs/NEEDS_DESIGN.md): the table, the amounts,
and what the needs ask. Nothing is bought by need yet."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
    assert needs.needs_of("poor")[0] == "basic_food"      # basic food is bought first
    assert set(config.NEEDS_FLOOR) <= set(config.NEEDS)
    assert config.NEEDS_DEMAND is False                   # off until it buys (N2)


def test_the_amounts_are_what_each_class_asks_today_at_base_prices_within_five_per_cent():
    e = _engine()
    today = _today_at_base(e)
    ask = needs.asked(e.town, None)
    for c in needs.CLASSES:
        for n in needs.needs_of(c):
            assert ask[c][n] == pytest.approx(today[c][n], rel=0.05), (c, n)
    assert sum(v for c in ask for v in ask[c].values()) == pytest.approx(
        sum(v for c in today for n, v in today[c].items() if n != "(none)"), rel=0.05)


def test_what_no_need_asks_for_is_only_the_goods_left_out_and_the_highs_cloth():
    """Daniel, 2026-12-10: paper and livestock are left out for now. The high class has no
    simple clothing need, so the little cloth it asks for today has no need either."""
    e = _engine()
    parts = e.town.class_parts(e.town.consumer_demand(market=None))
    allowed = e.town.allowed_goods
    for c in needs.CLASSES:
        covered = {g for n in needs.needs_of(c) for g in needs.goods_of(n, allowed)}
        loose = {g for g, q in parts[c].items() if q > 0 and g not in covered}
        assert loose <= set(config.NEEDS_LEFT_OUT) | ({"cloth"} if c == "high" else set()), (c, loose)


def test_a_good_of_two_needs_is_shared_between_them_and_one_left_out_meets_none():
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
    assert dear["high"]["fine_goods"] == pytest.approx(base["high"]["fine_goods"] * 2 ** -1.5, rel=1e-3)
    assert dear["poor"]["basic_food"] == pytest.approx(base["poor"]["basic_food"] * 2 ** -0.2, rel=1e-3)
    assert dear["poor"]["basic_food"] > dear["high"]["fine_goods"] / base["high"]["fine_goods"] * base["poor"]["basic_food"]
    ruin = needs.asked(e.town, Dear(1e6))
    assert ruin["poor"]["basic_food"] == pytest.approx(0.30 * base["poor"]["basic_food"], rel=1e-3)


def test_a_need_with_no_good_in_the_era_asks_nothing():
    e = _engine()
    e.town.allowed_goods = {"grain", "bread"}
    ask = needs.asked(e.town, None)
    assert "tobacco" not in ask["poor"] and ask["poor"]["basic_food"] > 0


def test_off_the_turn_log_has_no_needs_and_on_it_records_them_without_changing_the_run(monkeypatch):
    def run(on):
        monkeypatch.setattr(config, "NEEDS_DEMAND", on)
        e = _engine()
        for _ in range(6):
            e.run_turn()
        return e, e.town.snapshot()
    (off, snap_off), (on, snap_on) = run(False), run(True)
    assert "needs" not in snap_off
    rec = snap_on.pop("needs")
    assert snap_on == snap_off                          # the whole of the town's record, but for the new key
    assert rec["poor"]["basic_food"] > 0 and set(rec) == set(needs.CLASSES)
    assert all(on.market.get_price(g) == off.market.get_price(g) for g in BASE_PRICES) and on.town.population == off.town.population
    assert [round(a.gold, 6) for a in on.agents] == [round(a.gold, 6) for a in off.agents]


class _Prices:
    def __init__(self, mult=1.0, **own): self.mult, self.own = mult, own
    def get_price(self, g): return BASE_PRICES[g] * self.own.get(g, self.mult)


def test_what_is_recorded_is_this_turns_needs_at_this_turns_prices_and_events(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = _engine()
    e.town.consumer_demand(demand_mult=1.0, market=_Prices(1.0))
    first = {c: dict(v) for c, v in e.town.needs_asked.items()}
    e.town.consumer_demand(demand_mult=0.5, market=_Prices(2.0))
    assert e.town.needs_asked == needs.asked(e.town, _Prices(2.0), 0.5) != first
    assert e.town.needs_asked["high"]["fine_goods"] == pytest.approx(first["high"]["fine_goods"] * 0.5 * 2 ** -1.5, rel=1e-3)


def test_each_class_is_counted_by_its_own_people():
    e = _engine()
    base = needs.asked(e.town, None)
    e.town.strata_fracs = {"poor": 0.3, "middle": 0.3, "high": 0.4}
    now = needs.asked(e.town, None)
    assert now["poor"]["basic_food"] == pytest.approx(0.5 * base["poor"]["basic_food"], rel=1e-3)
    assert now["middle"]["good_food"] == pytest.approx(base["middle"]["good_food"], rel=1e-3)
    assert now["high"]["fine_drink"] == pytest.approx(4.0 * base["high"]["fine_drink"], rel=1e-3)


def test_the_price_index_reads_only_goods_of_the_era_and_only_basic_food_has_a_floor():
    e = _engine()
    allowed = e.town.allowed_goods
    assert "rum" not in allowed and "molasses" in allowed
    assert needs.price_index("drink", _Prices(1.0, rum=1000.0), allowed) == pytest.approx(1.0)
    assert needs.price_index("drink", _Prices(1.0, molasses=3.0), allowed) > 1.0
    base, ruin = needs.asked(e.town, None), needs.asked(e.town, _Prices(1e6))
    for c in needs.CLASSES:
        for n, v in ruin[c].items():
            assert (v == pytest.approx(0.30 * base[c][n], rel=1e-3)) if n == "basic_food" else (v < 0.05 * base[c][n]), (c, n)


def test_a_class_buys_its_needs_in_the_tables_order():
    assert needs.needs_of("middle") == ["basic_food", "good_food", "simple_clothing", "fine_clothing", "drink", "tobacco"]
    assert needs.needs_of("high") == ["basic_food", "good_food", "fine_clothing", "drink", "fine_drink", "tobacco", "fine_goods"]

