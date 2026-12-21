"""Needs, step N5 (ruling E40, docs/core/NEEDS_DESIGN.md §5): the turn log carries, with the needs on, the goods
that met each class's need (town.needs_goods), beside what each asked (town.needs) and the share met (needs_met)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import needs


def test_the_goods_that_met_a_need_add_up_to_the_need_met(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(6):
        e.run_turn()
    goods: dict = {}
    met_ = needs.met(e.town, goods)
    checked = 0
    for c, row in met_.items():
        for n, (m, _u) in row.items():
            assert sum(goods.get(c, {}).get(n, {}).values()) == pytest.approx(m, rel=1e-9, abs=1e-9), (c, n)
            checked += m > 0
    assert checked >= 5


def test_the_logged_goods_are_the_ones_that_met_the_most_of_the_need(monkeypatch):
    """QA F2: the turn log's field, not needs.met's full output: the three goods that met the most of the need, by
    the need's measure (not by units), as parts of the usual amount; with three goods or fewer they add up to the
    same turn's needs_met. QA R2-2: needs.met is caught as the turn calls it, so later steps of the turn cannot move
    what the test compares; every turn of twenty is checked."""
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    real, caught = needs.met, {}

    def spy(town, goods_out=None):
        out = real(town, goods_out)
        if goods_out is not None:
            caught.update(met=out, goods=goods_out)
        return out
    monkeypatch.setattr(needs, "met", spy)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    whole = 0
    for turn in range(20):
        caught.clear()
        tw = e.run_turn()["town"]
        met_, goods = caught["met"], caught["goods"]
        for c, by_need in tw["needs_goods"].items():
            for n, logged in by_need.items():
                u = met_[c][n][1]
                full = sorted(goods[c][n].items(), key=lambda kv: -kv[1])
                assert list(logged) == [g for g, _ in full[:3]], (turn, c, n)
                for g, v in full[:3]:
                    assert logged[g] == pytest.approx(v / u, abs=6e-4), (turn, c, n, g)
                if len(full) <= 3 and tw["needs_met"][c][n] < 1:
                    assert sum(logged.values()) == pytest.approx(tw["needs_met"][c][n], abs=2e-3), (turn, c, n)
                    whole += 1
    assert whole >= 20


def test_the_turn_log_carries_the_goods_that_met_each_need(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
    for _ in range(4):
        tl = e.run_turn()
    tw = tl["town"]
    assert set(tw["needs_goods"]) <= set(needs.CLASSES) and tw["needs_goods"]
    for c, by_need in tw["needs_goods"].items():
        for n, goods in by_need.items():
            assert n in tw["needs_met"][c] and 0 < len(goods) <= 3
            assert set(goods) <= set(needs.goods_of(n, e.town.allowed_goods))
            assert list(goods.values()) == sorted(goods.values(), reverse=True)     # the largest first
    assert "needs" in tw and "needs_met" in tw


def test_off_the_turn_log_has_no_needs(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", False)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    tw = e.run_turn()["town"]
    assert not {"needs", "needs_met", "needs_goods"} & set(tw)
