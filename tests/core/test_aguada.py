"""The ships' water (aguada; Daniel, 2026-12-18, E61; docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §3).

On its last turn in port the fleet takes water for the run to Havana (AGUADA_WEEKS), after the town has bought: what
the market left, cheapest first at each seller's ask, cisterns and carriers alike, with money from abroad. It is not
the town's water: no part of an obligado's duty."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import golden
from c1600.sim import config, events
from c1600.sim.engine import SimEngine
from c1600.systems import abasto, agua
from c1600.systems.market import OrderEntry


@pytest.fixture()
def world():
    with golden.clean_room():
        yield SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def _to_the_last_turn_in_port(e):
    """Run until the next turn is the fleet's last in port, and return that turn's log after running it."""
    for _ in range(60):
        tl = e.run_turn()
        if any(x.get("name") == "AGUADA" for x in tl["events"]):
            return tl
    pytest.fail("no fleet sailed in 60 turns")


def test_the_fleet_wants_three_weeks_of_its_peoples_water():
    want = config.AGUADA_WEEKS * config.BASE_WATER_DEMAND * config.FLEET_PEOPLE / config.DEMAND_SCALE_POP
    assert agua.aguada_wanted() == round(want, 2) == 60.0


def test_the_fleet_waters_on_its_last_turn_in_port_and_every_peso_comes_from_abroad(world):
    e = world
    for _ in range(60):
        m0 = e.money_stock()
        tl = e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        ag = [x for x in tl["events"] if x.get("name") == "AGUADA"]
        if ag:
            break
    else:
        pytest.fail("no fleet sailed in 60 turns")
    rec = tl["agua"]["aguada"]
    fleet = [t for t in tl["trades"] if t["buyer"] == "FLOTA" and t["resource"] == agua.GOOD]   # its cargo too since E70
    assert 0 < rec["took"] <= agua.aguada_wanted() + 1e-9
    assert abs(sum(t["qty"] * t["price"] for t in fleet) - rec["paid"]) < 0.5
    flows = tl["flows"]["outside"] if "outside" in tl.get("flows", {}) else e.ledger.snapshot()["outside"]
    assert abs(flows.get("EXTERIOR:water taken by the fleet (aguada)", 0.0) - rec["paid"]) < 1e-6
    assert not events.fleet_in_port(e.active_events)          # it sailed: the event ended with that turn


def test_it_buys_what_the_town_left_cheapest_first_at_each_ask(world, monkeypatch):
    e = world
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: True)
    house = next(c.owner for c in agua.cisterns(e))
    house.inventory[agua.GOOD] = 100.0
    e.market.unsold = [OrderEntry(None, agua.GOOD, 30.0, 2.0, paid_to="poor"),
                       OrderEntry(house.id, agua.GOOD, 50.0, 0.8),
                       OrderEntry(house.id, "bread", 50.0, 0.1)]
    gold0, tl = house.gold, {"trades": [], "events": []}
    took = agua.aguada(e, e.turn, tl)
    assert took == agua.aguada_wanted()
    assert [(t["seller"], t["qty"], t["price"]) for t in tl["trades"]] == [(house.name, 50.0, 0.8), (agua.CARRIERS, 10.0, 2.0)]
    assert abs(house.gold - gold0 - 40.0) < 1e-9 and house.inventory[agua.GOOD] == 50.0
    assert e.ledger.pending["poor"] >= 20.0 - 1e-9                       # the carriers' pay goes to the poor


def test_with_no_water_left_it_sails_short_and_pays_nothing(world, monkeypatch):
    e = world
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: True)
    e.market.unsold = []
    tl = {"trades": [], "events": []}
    assert agua.aguada(e, e.turn, tl) == 0.0
    assert agua.book(e).aguada == {"wanted": agua.aguada_wanted(), "took": 0.0, "paid": 0.0, "from": {}}
    assert tl["events"][-1]["description"] == "La flota zarpa sin aguada: no quedaba agua en la plaza." and not tl["trades"]


def test_not_on_any_other_turn_and_not_when_switched_off(world, monkeypatch):
    e = world
    e.market.unsold = [OrderEntry(None, agua.GOOD, 30.0, 2.0, paid_to="poor")]
    assert agua.aguada(e, e.turn, {"trades": [], "events": []}) == 0.0          # the fleet is not in port
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: True)
    monkeypatch.setattr(config, "AGUADA_ON", False)
    assert agua.aguada(e, e.turn, {"trades": [], "events": []}) == 0.0


def test_the_fleets_water_is_no_part_of_the_obligados_duty(world):
    """E61: the duty counts what the town bought (abasto.settle reads buyer TOWN); the fleet buys as FLOTA."""
    e = world
    holder = agua.cisterns(e)[0].owner.name
    b = abasto.book(e)
    b.contracts[agua.GOOD] = {"holder": holder, "price": 1.05, "since": 0, "until": 999, "short_turns": 0,
                              "fines": 0.0, "behind": 0.0, "last": None}
    b.next_cry[agua.GOOD] = 10 ** 6
    tl = _to_the_last_turn_in_port(e)
    to_fleet = sum(t["qty"] for t in tl["trades"] if t["buyer"] == "FLOTA" and t["seller"] == holder)
    to_town = sum(t["qty"] for t in tl["trades"] if t["resource"] == agua.GOOD and t["buyer"] == "TOWN" and t["seller"] == holder)
    assert to_fleet > 0, "the holder sold the fleet nothing; the test needs another setup"
    assert abs(b.contracts[agua.GOOD]["last"]["sold"] - to_town) < 0.2


def test_the_market_keeps_what_it_left_unsold_until_the_next_clearing(world):
    e = world
    e.run_turn()
    stale = OrderEntry(None, agua.GOOD, 5.0, 0.1, paid_to="poor")
    e.market.unsold = [stale]
    e.run_turn()
    assert e.market.unsold and stale not in e.market.unsold                     # made again by each clearing
    assert all(o.quantity > 0 and not o.is_import for o in e.market.unsold)


def _sailing(e, monkeypatch, offers):
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: True)
    e.market.unsold, e.market.fleet_trades = offers, []
    tl = {"trades": [], "events": []}
    return agua.aguada(e, e.turn, tl), tl


def test_it_takes_no_more_than_the_seller_holds_and_pays_inside_the_markets_bounds(world, monkeypatch):
    e = world
    house = next(c.owner for c in agua.cisterns(e))
    house.inventory[agua.GOOD] = 20.0
    took, tl = _sailing(e, monkeypatch, [OrderEntry(house.id, agua.GOOD, 50.0, 0.8),
                                         OrderEntry(None, agua.GOOD, 100.0, 99.0, paid_to="poor")])
    assert tl["trades"][0]["qty"] == 20.0 and house.inventory[agua.GOOD] == 0.0
    assert tl["trades"][1]["price"] == round(e.market._clamp_price(agua.GOOD, 99.0), 2) < 99.0


def test_the_seller_books_the_sale_and_the_guild_sees_it(world, monkeypatch):
    e = world
    house = next(c.owner for c in agua.cisterns(e))
    house.inventory[agua.GOOD] = 30.0
    rev0, sold0 = house.revenue_this_turn, dict(house.sold_last_turn).get(agua.GOOD, 0.0)
    took, tl = _sailing(e, monkeypatch, [OrderEntry(house.id, agua.GOOD, 30.0, 0.5)])
    assert abs(house.revenue_this_turn - rev0 - 15.0) < 1e-9
    assert abs(house.sold_last_turn[agua.GOOD] - sold0 - 30.0) < 1e-9
    assert [(r.seller, r.buyer, r.quantity, r.price) for r in e.market.fleet_trades] == [(house.name, agua.FLEET, 30.0, 0.5)]


def test_a_guild_member_selling_to_the_fleet_under_the_floor_is_fined(world, monkeypatch):
    """QA F1: the guild's settle reads the fleet's trades with the town's."""
    e = world
    seen = []
    monkeypatch.setattr(type(e.gremios), "settle", lambda self, trades, *a, **k: seen.extend(trades))
    for _ in range(60):
        tl = e.run_turn()
        if e.market.fleet_trades:
            break
    else:
        pytest.fail("the fleet bought from no house in 60 turns")
    assert all(r in seen for r in e.market.fleet_trades)


def test_the_carriers_figure_the_houses_read_is_the_towns_water_only(world, monkeypatch):
    """QA F2: the fleet's water from the carriers is paid to the poor but not booked as the carriers' sales."""
    e = world
    b = agua.book(e)
    sold0, poor0 = b.carried, e.ledger.pending["poor"]
    took, tl = _sailing(e, monkeypatch, [OrderEntry(None, agua.GOOD, 30.0, 2.0, paid_to="poor")])
    assert took == 30.0 and b.carried == sold0
    assert abs(e.ledger.pending["poor"] - poor0 - 60.0) < 1e-9


def test_it_takes_no_import(world, monkeypatch):
    e = world
    imp = OrderEntry(None, agua.GOOD, 30.0, 0.1, paid_to="poor")
    imp.is_import = True
    assert _sailing(e, monkeypatch, [imp])[0] == 0.0


def test_the_fleet_buys_before_the_cisterns_run_off(world, monkeypatch):
    """The rains' glut above a cistern's size can go to the ships: the run-off comes after (QA F3)."""
    e = world
    order = []
    monkeypatch.setattr(agua, "aguada", lambda *a: order.append("aguada") or 0.0)
    for c in agua.cisterns(e):
        monkeypatch.setattr(c, "run_off", lambda: order.append("run_off"))
    agua.record(e, e.turn, {"trades": [], "events": []})
    assert order and order[0] == "aguada" and "run_off" in order


def test_a_world_saved_on_the_fleets_last_turn_in_port_waters_it_the_same(world, tmp_path):
    """market.unsold is the clearing's leftover, made again each turn: a save need not carry it."""
    e = world
    while not agua.fleet_sails_after(e):
        e.run_turn()
    p = str(tmp_path / "w.json")
    e.save(p)
    a, b = e.run_turn(), SimEngine.load(p).run_turn()
    assert a["agua"]["aguada"] == b["agua"]["aguada"] and a["agua"]["aguada"]["took"] > 0


def test_the_officers_hint_leaves_out_what_was_sold_to_the_fleet(world):
    """QA F8: the Fiel Ejecutor inspects the town's market; the INSPECT hint names only sales he can inspect."""
    from c1600.orders import agent_actions as aa
    from c1600.sim.resources import BASE_PRICES
    from c1600.systems import fiel
    e = world
    for _ in range(6):
        e.run_turn()
    e.cabildo.tasas["cured_meat"] = round(BASE_PRICES["cured_meat"] * 0.6, 2)
    e.cabildo._tasa_until["cured_meat"] = e.turn + 100
    e.run_turn()
    off = fiel.officer(e, e.turn + 1)
    other = next(a.name for a in e.agents if a.name != off and not getattr(a, "bankrupt", False))
    e.log[-1]["trades"].append({"resource": "cured_meat", "qty": 9999.0, "price": 1.0, "buyer": agua.FLEET,
                                "seller": other, "tax": 0.0})
    line = next((x for x in aa.orders_open(e, off)["help"] if '"verb":"INSPECT"' in x), "")
    assert other + " 9999" not in line
