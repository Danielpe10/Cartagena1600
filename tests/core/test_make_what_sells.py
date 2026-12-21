"""A processor or finisher makes what it sells (Daniel, 2026-12-21, needs step N6; config.STAFF_MAKE_WHAT_SELLS,
Building.sell_cap). With the needs on, Saladero El Ancla kept 40 hands making 120 salted fish a turn while about
60 went out, sent the rest to a bodega, and failed (docs/archive/reviews/2026-12/2026-12-21_c16-tracer_saladero-needs-on.md)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import RECIPES


def _workshop(workers=20):
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    ws = next(w for a in e.agents for w in getattr(a, "workshops", []) or [])
    fin = ws.chain.finished
    for g, q in RECIPES[fin]["inputs"].items():
        ws.inventory[g] = q * 1_000                     # inputs in plenty: the glut and starved guard stays out
    ws.owner.stored = {}
    ws.workers = workers
    for b in ws.owner.buildings:
        b._made_last = {}
    return e, ws, fin


def _turn(ws, fin, made, left, stored=0.0, ideal=30):
    """One hiring: the building made `made` since the last, and `left` is in the store now (and `stored` in bodegas)."""
    ws._made_last = {fin: made}
    ws.inventory[fin] = left
    ws.owner.stored = {fin: stored} if stored else {}
    return ws.staffing_cap(fin, ideal)


def test_a_building_selling_less_than_it_makes_holds_its_hands_to_what_sells():
    _e, ws, fin = _workshop(workers=20)
    ws.inventory[fin] = 0.0
    ws.staffing_cap(fin, 30)                           # the first hiring only notes the stock
    # made 100 (5 a hand), 40 went out, 60 left: more than a turn of what goes out.
    assert _turn(ws, fin, made=100, left=60) == 8      # make 40 - (60 - 40) / 8 = 37.5, at 5 a hand: 8 hands
    assert ws._sell_mean == pytest.approx(40)


def test_a_building_that_sells_out_keeps_the_rules_target():
    _e, ws, fin = _workshop(workers=20)
    ws.inventory[fin] = 0.0
    ws.staffing_cap(fin, 30)
    assert _turn(ws, fin, made=100, left=0) == 30      # all of it went out
    assert _turn(ws, fin, made=100, left=90) < 30      # then a turn it does not sell: held
    assert _turn(ws, fin, made=100, left=5) == 30      # and sold out again: free


def test_what_the_house_sends_to_a_bodega_is_not_sold():
    """A full store sends the rest to a bodega (bodega.deposit): that stock is held, not gone."""
    _e, ws, fin = _workshop(workers=20)
    ws.inventory[fin] = 0.0
    ws.staffing_cap(fin, 30)
    assert _turn(ws, fin, made=100, left=20, stored=60) == 3             # 20 went out, 80 held: 20 - 60/8 = 12.5, at 5 a hand: 3
    _e, ws2, fin2 = _workshop(workers=20)
    ws2.inventory[fin2] = 0.0
    ws2.staffing_cap(fin2, 30)
    assert _turn(ws2, fin2, made=100, left=20) == 30                  # the control: 80 went out, 20 left


def test_two_works_of_one_good_share_the_store_by_what_each_made(monkeypatch):
    from types import SimpleNamespace
    _e, ws, fin = _workshop(workers=20)
    other = SimpleNamespace(_made_last={fin: 100})     # a second work of the same good in the house
    monkeypatch.setattr(ws.owner, "buildings", list(ws.owner.buildings) + [other])
    ws.inventory[fin] = 0.0
    ws.staffing_cap(fin, 30)                           # the house made 200; 80 went out; 120 left
    assert _turn(ws, fin, made=100, left=120) == 8     # its half: 40 went out, 60 held; 40 - 20/8 = 37.5 at 5 a hand
    assert ws._sell_mean == pytest.approx(40)


def test_off_the_rule_keeps_the_target(monkeypatch):
    monkeypatch.setattr(config, "STAFF_MAKE_WHAT_SELLS", False)
    _e, ws, fin = _workshop(workers=20)
    ws.inventory[fin] = 0.0
    ws.staffing_cap(fin, 30)
    assert _turn(ws, fin, made=100, left=60) == 20     # only the older glut guard: it hires nobody, sheds nobody
