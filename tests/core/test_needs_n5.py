"""Needs, step N5 (ruling E40, docs/core/NEEDS_DESIGN.md §5): the turn log carries, with the needs on, the goods
that met each class's need (town.needs_goods), beside what each asked (town.needs) and the share met (needs_met)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems import needs


def test_the_goods_that_met_a_need_add_up_to_the_need_met(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", True)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(6):
        e.run_turn()
    t = e.town
    goods: dict = {}
    met_ = needs.met(t, goods)
    checked = 0
    for c, row in met_.items():
        for n, (m, _u) in row.items():
            wbar = needs.mean_weight(c, n, t.allowed_goods)
            w = needs.goods_of(n, t.allowed_goods)
            v = sum(q * BASE_PRICES[g] * w[g] / wbar for g, q in goods.get(c, {}).get(n, {}).items())
            assert v == pytest.approx(m, rel=1e-9, abs=1e-9), (c, n)
            checked += m > 0
    assert checked >= 5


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
