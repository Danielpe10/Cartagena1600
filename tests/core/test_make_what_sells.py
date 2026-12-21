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


def test_the_unsold_is_carried_from_turn_to_turn(monkeypatch):
    """QA round 3: a stock left over is still unsold the next turn, though that turn sold all it made."""
    _e, ws, fin = _workshop(monkeypatch)
    assert _turn(ws, fin, made=100, sold=40, left=60) == 8              # 60 unsold
    assert _turn(ws, fin, made=100, sold=100, left=60) == 12            # still 60: 58 out a turn, 58 - 2/8 at 5 a hand
    assert ws._unsold == pytest.approx(60)


def test_note_out_adds_up():
    house = SimpleNamespace()
    note_out(house, "teja", 5)
    note_out(house, "teja", 2.5)
    note_out(house, "teja", 0)
    assert house.out_this_turn == {"teja": 7.5}


def test_the_house_keeps_last_turns_at_its_turn(monkeypatch):
    """QA round 3: what left this turn is read at the next hiring (Casa.decide_turn rolls it before the works hire)."""
    e = SimEngine(seed=1700, verbose=False)
    house = next(a for a in e.agents if getattr(a, "buildings", None))
    house.out_this_turn = {"_probe": 5.0}
    house.decide_turn(e.market, e.town)
    assert house._out_last.get("_probe") == 5.0 and "_probe" not in house.out_this_turn


# -- QA round 3: each path that takes goods with no sale record notes what it took (buildings.base.note_out) --

def _goes_out(house, goods, act):
    """Run `act` from a clean slate; {good: (what left the house's store, what it noted)}."""
    house.out_this_turn = {}
    before = {g: float(house.inventory.get(g, 0.0)) for g in goods}
    act()
    return {g: (before[g] - float(house.inventory.get(g, 0.0)), float(house.out_this_turn.get(g, 0.0))) for g in goods}


def _all_out(moved):
    assert moved and all(gone > 0 for gone, _ in moved.values()), moved
    for g, (gone, noted) in moved.items():
        assert noted == pytest.approx(gone), (g, gone, noted)


def _sole_holder(e, good, keep=()):
    """A house with works that does not use `good`, the only one holding it."""
    from c1600.sim.resources import building_inputs
    for a in e.agents:
        a.inventory[good] = 0.0
    house = next(a for a in e.agents if getattr(a, "buildings", None) and a.name not in keep
                 and not any(good in building_inputs(b) for b in a.buildings))
    house.inventory[good] = 20.0
    return house


def test_the_royal_depot(monkeypatch):
    e = SimEngine(seed=1700, verbose=False)
    e.governor.treasury = 100_000.0
    good = next(iter(config.TOWN_DEPOT_GOODS))
    e.town.endowment[good] = 0.0
    house = _sole_holder(e, good)
    _all_out(_goes_out(house, [good], lambda: e._royal_depot_buys(e.turn, {"events": []})))


def test_the_wall():
    from c1600.systems import muralla
    e = SimEngine(seed=1700, verbose=False)
    e.governor.treasury = 100_000.0
    m = e.muralla
    m.crown = m.crown or muralla.Crown(e.governor)
    m.crown.open_works = [{"needs": {"fired_brick": 1000.0}}]
    house = _sole_holder(e, "fired_brick")
    _all_out(_goes_out(house, ["fired_brick"], lambda: m._crown_buys(e, e.turn, [])))


def test_its_own_building_works():
    from c1600.systems import obras
    e = SimEngine(seed=1700, verbose=False)
    house = next(a for a in e.agents if getattr(a, "buildings", None))
    b = house.buildings[0]
    w = e.obras.open(house, b, "repair", obras.material_of(b), e.turn)
    for g in w["needs"]:
        house.inventory[g] = 1000.0
    _all_out(_goes_out(house, list(w["needs"]), lambda: e.obras.advance(e, e.turn, {"events": []})))


def test_a_private_deal():
    from c1600.orders import agent_actions as aa
    e = SimEngine(seed=1700, verbose=False)
    seller = _sole_holder(e, "fired_brick")
    buyer = next(a for a in e.agents if a is not seller and float(getattr(a, "gold", 0.0) or 0.0) > 1000)
    price = e.market.get_price("fired_brick")                          # far from it, the deal is refused
    deal = {"from": seller.name, "to": buyer.name, "terms": {"verb": "SELL", "good": "fired_brick", "qty": 10, "price": price}}
    _all_out(_goes_out(seller, ["fired_brick"], lambda: aa._execute_terms(e, deal, e.turn, lambda g: g)))


def test_a_players_contract():
    e = SimEngine(seed=1700, verbose=False)
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 50_000.0
    house = _sole_holder(e, "fired_brick")
    e.player.contracts = [{"agent_id": house.id, "good": "fired_brick", "qty_per_turn": 10.0, "max_price": 1000.0, "active": True}]
    _all_out(_goes_out(house, ["fired_brick"], lambda: e._execute_contracts(e.turn)))


def test_what_a_debtor_gives_up():
    from c1600.orders import agent_actions as aa
    e = SimEngine(seed=1700, verbose=False)
    debtor = _sole_holder(e, "fired_brick")
    debtor.gold = 0.0
    debtor.inventory = {"fired_brick": 20.0}
    _all_out(_goes_out(debtor, ["fired_brick"], lambda: aa._take(e, debtor, 10.0, None)))


@pytest.mark.parametrize("kind", ["mills", "workshops"])
def test_the_inputs_its_works_use(kind):
    from c1600.sim.resources import RECIPES
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    b = next(x for a in e.agents for x in getattr(a, kind, []) or [])
    made = b.chain.intermediate if kind == "mills" else b.chain.finished
    used = b.chain.raw if kind == "mills" else b.chain.intermediate
    b.workers = 2 * int(RECIPES[made]["workers"])
    b.inventory[used] = 1000.0
    _all_out(_goes_out(b.owner, [used], b.produce))


def test_the_tools_its_works_wear_out():
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    b = next(x for a in e.agents for x in getattr(a, "mills", []) or [])
    b.inventory["tools"] = 3.0
    _all_out(_goes_out(b.owner, ["tools"], lambda: b.tools_efficiency(5)))
