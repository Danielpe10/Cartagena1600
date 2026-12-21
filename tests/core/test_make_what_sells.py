"""A processor or finisher makes what it sells (Daniel, 2026-12-21, needs step N6; config.STAFF_MAKE_WHAT_SELLS,
Building.sell_cap). With the needs on, Saladero El Ancla kept 40 hands making 120 salted fish a turn while about
60 went out, sent the rest to a bodega, and failed (docs/archive/reviews/2026-12/2026-12-21_c16-tracer_saladero-needs-on.md).
What goes out is a flow: the house's sales of the good, and what left its store otherwise (buildings.base.note_out: the
royal depot, the wall, its own works, private deals, contracts, its own works' inputs). Its own unsold output is what it
made less what went out, at most what the house holds: so stock the house bought is not counted (QA 2026-12-21, rounds
1 and 2). The tests call sell_cap itself, so the older glut guard of staffing_cap does not stand in for it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from types import SimpleNamespace

import pytest
from c1600.buildings.base import note_out
from c1600.sim import config
from c1600.sim.engine import SimEngine


def _workshop(monkeypatch, workers=20):
    """A workshop alone in its house, holding 20 hands."""
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    ws = next(w for a in e.agents for w in getattr(a, "workshops", []) or [])
    monkeypatch.setattr(ws.owner, "buildings", [ws])
    ws.owner.stored = {}
    ws.workers = workers
    return e, ws, ws.chain.finished


def _turn(ws, fin, made, sold, left, given=0.0, stored=0.0, ideal=30, crew=2):
    """One hiring: the building made `made` last turn (5 a hand at 20 hands), the house sold `sold` of it and gave
    `given` otherwise (note_out), and `left` is in the store now (and `stored` in the bodegas)."""
    ws._made_last = {fin: made}
    ws.owner.sold_last_turn = {fin: sold}
    ws.owner._out_last = {fin: given} if given else {}
    ws.inventory[fin] = left
    ws.owner.stored = {fin: stored} if stored else {}
    return ws.sell_cap(fin, ideal, crew)


def test_a_building_selling_less_than_it_makes_holds_its_hands_to_what_sells(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    # Sold 40 of 100, 60 left: more than a turn of what goes out. Make 40 - (60 - 40) / 8 = 37.5, at 5 a hand: 8.
    assert _turn(ws, fin, made=100, sold=40, left=60) == 8
    assert ws._sell_mean == pytest.approx(40) and ws._unsold == pytest.approx(60)


def test_the_mean_and_the_unsold_run_over_the_turns(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=40, left=0) == 30            # it held nothing: what was not sold went elsewhere
    assert ws._unsold == 0
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30
    assert ws._sell_mean == pytest.approx(0.7 * 40 + 0.3 * 100)        # 58
    assert _turn(ws, fin, made=100, sold=0, left=200) == 7            # unsold 100 (not the 200 held); 40.6 out a turn:
    assert ws._unsold == pytest.approx(100)                           # 40.6 - 59.4/8 = 33.2 at 5 a hand


def test_a_building_that_sells_out_is_free_again(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30
    assert _turn(ws, fin, made=100, sold=10, left=90) == 15           # 73 out a turn, 90 unsold: 73 - 17/8 = 70.9
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30           # sold out again


def test_the_floor_is_one_crew(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=1, left=500, crew=2) == 2    # sells almost nothing: one crew stays


def test_what_the_house_sends_to_a_bodega_is_not_sold(monkeypatch):
    """A full store sends the rest to a bodega (bodega.deposit): that stock is held, not gone."""
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=20, left=20, stored=60) == 3    # 80 unsold: 20 - 60/8 = 12.5, at 5 a hand
    _e, ws2, fin2 = _workshop(monkeypatch)
    assert _turn(ws2, fin2, made=100, sold=20, left=20) == 30           # the control: 20 unsold, a turn of what goes out


def test_what_leaves_without_a_sale_goes_out(monkeypatch):
    """QA round 2, F1: the depot, the wall, its own works, private deals and contracts take goods with no sale
    record; the brick works sent more there than they sold."""
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=20, given=60, left=80) == 30   # 80 went out, 20 of its own unsold
    assert ws._sell_mean == pytest.approx(80)
    _e, ws2, fin2 = _workshop(monkeypatch)
    assert _turn(ws2, fin2, made=100, sold=20, left=80) == 3            # the control: only the sale counted


def test_a_purchase_is_not_its_unsold_output(monkeypatch):
    """QA rounds 1 and 2, F1 and F5: what the house bought raises its stock, not the work's own unsold output."""
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30
    assert _turn(ws, fin, made=100, sold=100, left=300) == 30           # 300 bought and held: none of it its own
    assert ws._unsold == 0


def test_two_works_of_one_good_share_by_what_each_made(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    monkeypatch.setattr(ws.owner, "buildings", [ws, SimpleNamespace(_made_last={fin: 100})])   # a second work of it
    assert _turn(ws, fin, made=100, sold=80, left=120) == 8             # its half: 40 out, 60 held; 40 - 20/8 = 37.5
    assert ws._sell_mean == pytest.approx(40)


def test_off_the_rule_keeps_the_target(monkeypatch):
    monkeypatch.setattr(config, "STAFF_MAKE_WHAT_SELLS", False)
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=40, left=60) == 30


def test_note_out_adds_up_and_the_house_keeps_last_turns(monkeypatch):
    house = SimpleNamespace()
    note_out(house, "teja", 5)
    note_out(house, "teja", 2.5)
    note_out(house, "teja", 0)
    assert house.out_this_turn == {"teja": 7.5}


def test_the_brick_works_deliveries_are_counted(monkeypatch):
    """QA round 2, F1: on the 1586 start the brick works send most of their brick to the royal depot and the wall."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    out = 0.0
    for _ in range(30):
        e.run_turn()
        out += sum(float((getattr(a, "_out_last", None) or {}).get("fired_brick", 0.0)) for a in e.agents)
    assert out > 0
