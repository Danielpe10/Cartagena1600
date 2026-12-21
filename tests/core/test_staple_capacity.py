"""A works grows when it sells all it offers, and the staple works may grow past the common ceiling (Daniel, 2026-12-21,
work plan item 4; docs/archive/reviews/2026-12/2026-12-21_c16-tracer_poor-basic-food.md).

Before: a turn counted as sold out only when the shelf held 2 or fewer, but a house posts its sales keeping
profile.target_inventory back (3 for most houses), so the shelf never fell that low, no sold-out turn was ever counted,
and the bakery stayed small while bread sold out. Now the line is what the house keeps back, never below
config.SOLD_OUT_SHELF_MIN (Building.sold_out_line). The mill and the bakery may then grow to
config.MAX_WORKERS_BY_GOOD (80) instead of config.MAX_ABSOLUTE_WORKERS (40), so one mill no longer caps the town's flour."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine


def _works(kind, out, attr):
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    b = next(w for a in e.agents for w in getattr(a, kind, []) or [] if getattr(w.chain, attr) == out)
    b.owner.gold = 1e6                       # no money stress: the test is the sold-out line alone
    return e, b


def _hire(e, b, out, top, sold, shelf, keep=3, monkeypatch=None):
    """One hiring after a turn that sold `sold` and left `shelf` on the shelf; returns the new ceiling."""
    monkeypatch.setattr(b.owner.profile, "target_inventory", keep)
    b._capacity_top = top
    b._sold_out_streak = 0
    b._idle_streak = 0
    b.owner.sold_last_turn = {out: sold}
    b.inventory[out] = shelf
    b.decide_hiring(e.town)
    return b._capacity_top


@pytest.mark.parametrize("kind,out,attr", [("workshops", "bread", "finished"), ("mills", "flour", "intermediate")])
def test_selling_all_it_offers_grows_the_works(monkeypatch, kind, out, attr):
    e, b = _works(kind, out, attr)
    # It kept 3 back, as the house posts its sales, and sold the rest: a sold-out turn (before: 3 > 2, never).
    assert _hire(e, b, out, 20, sold=10, shelf=3, monkeypatch=monkeypatch) == 20 + config.CAPACITY_EXPAND_STEP


@pytest.mark.parametrize("kind,out,attr", [("workshops", "bread", "finished"), ("mills", "flour", "intermediate")])
def test_stock_left_over_what_it_keeps_does_not(monkeypatch, kind, out, attr):
    e, b = _works(kind, out, attr)
    assert _hire(e, b, out, 20, sold=10, shelf=4, monkeypatch=monkeypatch) == 20


def test_the_line_never_falls_below_the_minimum(monkeypatch):
    e, b = _works("workshops", "bread", "finished")
    monkeypatch.setattr(b.owner.profile, "target_inventory", 1)
    assert b.sold_out_line() == config.SOLD_OUT_SHELF_MIN == 2
    assert _hire(e, b, "bread", 20, sold=10, shelf=2, keep=1, monkeypatch=monkeypatch) == 20 + config.CAPACITY_EXPAND_STEP
    monkeypatch.setattr(b.owner.profile, "target_inventory", 6)
    assert b.sold_out_line() == 6


@pytest.mark.parametrize("kind,out,attr", [("workshops", "bread", "finished"), ("mills", "flour", "intermediate")])
def test_a_staple_works_grows_past_the_common_ceiling(monkeypatch, kind, out, attr):
    assert config.MAX_WORKERS_BY_GOOD[out] == 80 > config.MAX_ABSOLUTE_WORKERS == 40
    e, b = _works(kind, out, attr)
    assert b.hands_ceiling(out) == 80
    assert _hire(e, b, out, 40, sold=10, shelf=0, monkeypatch=monkeypatch) == 40 + config.CAPACITY_EXPAND_STEP
    assert _hire(e, b, out, 78, sold=10, shelf=0, monkeypatch=monkeypatch) == 80


@pytest.mark.parametrize("kind,out,attr", [("workshops", "clothing", "finished"), ("mills", "cloth", "intermediate")])
def test_any_other_works_stops_at_the_common_ceiling(monkeypatch, kind, out, attr):
    e, b = _works(kind, out, attr)
    assert b.hands_ceiling(out) == config.MAX_ABSOLUTE_WORKERS
    assert _hire(e, b, out, 38, sold=10, shelf=0, monkeypatch=monkeypatch) == config.MAX_ABSOLUTE_WORKERS


@pytest.mark.parametrize("kind,out,attr", [("workshops", "bread", "finished"), ("mills", "flour", "intermediate")])
def test_a_house_under_orders_grows_by_the_same_line(monkeypatch, kind, out, attr):
    """The player's fixed head-count still earns room by selling out, on the same line and to the same ceiling."""
    e, b = _works(kind, out, attr)
    b.player_worker_target = 80
    assert _hire(e, b, out, 76, sold=10, shelf=3, monkeypatch=monkeypatch) == 80
    assert b.workers == 80
    assert _hire(e, b, out, 20, sold=10, shelf=4, monkeypatch=monkeypatch) == 20


@pytest.mark.parametrize("kind,out,attr", [("workshops", "bread", "finished"), ("mills", "flour", "intermediate")])
def test_a_works_is_idle_only_above_what_it_keeps(monkeypatch, kind, out, attr):
    """The idle streak reads the same line (QA F4): a shelf at the kept 3 with nothing sold is not idle stock
    (before: 3 > 2, so four such turns cut the room); a shelf above it is."""
    def quiet_turns(shelf):
        e, b = _works(kind, out, attr)
        monkeypatch.setattr(b.owner.profile, "target_inventory", 3)
        monkeypatch.setattr(b.owner.profile, "max_workers", 6)
        b._capacity_top, b._sold_out_streak, b._idle_streak = 30, 0, 0
        for _ in range(config.CAPACITY_CONTRACT_STREAK):
            b.owner.sold_last_turn = {out: 0}
            b.inventory[out] = shelf
            b.decide_hiring(e.town)
        return b._capacity_top
    assert quiet_turns(3) == 30
    assert quiet_turns(4) == 30 - config.CAPACITY_EXPAND_STEP


def test_the_players_head_count_is_bounded_by_its_works_ceiling(monkeypatch):
    """A player's WORKERS order on a bakery is cut at 80, on any other works at 40 (QA F3)."""
    from c1600.orders import agent_actions, player_gates
    monkeypatch.setattr(agent_actions, "_decide", lambda *a, **k: None)
    from types import SimpleNamespace
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    for out, top in (("bread", 80), ("clothing", 40)):
        w = next(x for a in e.agents for x in getattr(a, "workshops", []) or [] if x.chain.finished == out)
        p = SimpleNamespace(name="Don Diego", buildings=[SimpleNamespace(agent=SimpleNamespace(buildings=[w]))])
        passed, _gate, _msg, value = player_gates.workers(e, p, 0, 1000)
        assert passed and value == top
