"""A processor or finisher makes what it sells (Daniel, 2026-12-21, needs step N6; config.STAFF_MAKE_WHAT_SELLS,
Building.sell_cap). With the needs on, Saladero El Ancla kept 40 hands making 120 salted fish a turn while about
60 went out, sent the rest to a bodega, and failed (docs/archive/reviews/2026-12/2026-12-21_c16-tracer_saladero-needs-on.md).
What goes out is a flow (the house's sales of the good, its own works' use of it), not the change in its stock, which
its purchases also move (QA 2026-12-21, F1)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from types import SimpleNamespace

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import RECIPES


def _workshop(monkeypatch, workers=20):
    """A workshop with inputs in plenty (the older glut-and-starved guard stays out), alone in its house."""
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    ws = next(w for a in e.agents for w in getattr(a, "workshops", []) or [])
    fin = ws.chain.finished
    for g, q in RECIPES[fin]["inputs"].items():
        ws.inventory[g] = q * 1_000
    monkeypatch.setattr(ws.owner, "buildings", [ws])
    ws.owner.stored = {}
    ws.workers = workers
    return e, ws, fin


def _turn(ws, fin, made, sold, left, stored=0.0, ideal=30):
    """One hiring: the building made `made` last turn (5 a hand at 20 hands), the house sold `sold` of it, and `left`
    is in the store now (and `stored` in the bodegas)."""
    ws._made_last = {fin: made}
    ws.owner.sold_last_turn = {fin: sold}
    ws.inventory[fin] = left
    ws.owner.stored = {fin: stored} if stored else {}
    return ws.staffing_cap(fin, ideal)


def test_a_building_selling_less_than_it_makes_holds_its_hands_to_what_sells(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    # Sold 40 of 100, 60 left: more than a turn of what goes out. Make 40 - (60 - 40) / 8 = 37.5, at 5 a hand: 8 hands,
    # under the 20 it holds, which the older glut guard (it hires nobody) never goes below.
    assert _turn(ws, fin, made=100, sold=40, left=60) == 8
    assert ws._sell_mean == pytest.approx(40)


def test_the_mean_of_what_goes_out_runs_over_the_turns(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=40, left=0) == 30
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30
    assert ws._sell_mean == pytest.approx(0.7 * 40 + 0.3 * 100)        # 58
    assert _turn(ws, fin, made=100, sold=0, left=200) == 5            # 40.6 out a turn; 40.6 - 159.4/8 = 20.7: 5 hands
    assert ws._sell_mean == pytest.approx(0.7 * 58)


def test_a_building_that_sells_out_is_free_again(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30           # all of it went out
    assert _turn(ws, fin, made=100, sold=10, left=90) == 15           # 73 out a turn, 90 left: 73 - 17/8 = 70.9: 15 hands
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30           # sold out again


def test_the_floor_is_one_crew(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    crew = max(1, int(RECIPES[fin].get("workers", 1) or 1))
    assert _turn(ws, fin, made=100, sold=1, left=500) == crew         # sells almost nothing, a great stock: one crew


def test_what_the_house_sends_to_a_bodega_is_not_sold(monkeypatch):
    """A full store sends the rest to a bodega (bodega.deposit): that stock is held, not gone."""
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=20, left=20, stored=60) == 3    # 80 held: 20 - 60/8 = 12.5, at 5 a hand
    _e, ws2, fin2 = _workshop(monkeypatch)
    assert _turn(ws2, fin2, made=100, sold=20, left=20) == 30           # the control: 20 held, a turn of what goes out


def test_what_its_own_works_use_goes_out_and_their_inputs_in_store_are_not_unsold(monkeypatch):
    """QA F1: a house that buys the good for its own works held its mill under what it sold. What the house's other
    works used is part of what goes out, and the inputs they keep (MILL_DESIRED_INVENTORY_TURNS turns of it) are not
    unsold output."""
    _e, ws, fin = _workshop(monkeypatch)
    monkeypatch.setitem(RECIPES, "_user_of_it", {"inputs": {fin: 2}, "output_qty": 1, "workers": 1})
    monkeypatch.setattr(ws.owner, "buildings", [ws, SimpleNamespace(_made_last={"_user_of_it": 20})])    # used 40
    keep = 40 * float(config.MILL_DESIRED_INVENTORY_TURNS)
    assert _turn(ws, fin, made=100, sold=60, left=keep + 50) == 20      # 100 went out; 50 past its works' stock: the rule
    #                                                                     does not cut it (the older glut guard holds it at 20)
    assert ws._sell_mean == pytest.approx(100)
    _e, ws2, fin2 = _workshop(monkeypatch)                              # the control: no work of the house uses it
    assert _turn(ws2, fin2, made=100, sold=60, left=keep + 50) == 9     # 60 out, 210 held: 60 - 150/8 = 41.25


def test_a_purchase_of_the_good_is_not_sold_by_the_work(monkeypatch):
    """QA F1: what the house bought raised its stock between hirings and read as the work's output gone unsold; now
    only the house's sales and its works' use count as going out."""
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=100, left=0) == 30
    assert _turn(ws, fin, made=100, sold=100, left=60) == 20            # 60 bought and still in store: under a turn of sales,
    #                                                                     so no cut (the older glut guard holds it at 20)
    assert ws._sell_mean == pytest.approx(100)


def test_two_works_of_one_good_share_by_what_each_made(monkeypatch):
    _e, ws, fin = _workshop(monkeypatch)
    monkeypatch.setattr(ws.owner, "buildings", [ws, SimpleNamespace(_made_last={fin: 100})])   # a second work of it
    assert _turn(ws, fin, made=100, sold=80, left=120) == 8             # its half: 40 out, 60 held; 40 - 20/8 = 37.5
    assert ws._sell_mean == pytest.approx(40)


def test_off_the_rule_keeps_the_target(monkeypatch):
    monkeypatch.setattr(config, "STAFF_MAKE_WHAT_SELLS", False)
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=40, left=60) == 20             # only the older glut guard: it hires nobody
