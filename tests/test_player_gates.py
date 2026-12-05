# -*- coding: utf-8 -*-
"""Ruling A4 (bounds only, Daniel 2026-12-05): the player's routes pass the agents' gates.
Each route is called through Flask's test client; a gate that is switched off must make a test fail."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

pytest.importorskip("flask")

import agent_actions                 # noqa: E402
import play_server                   # noqa: E402
import player_gates                  # noqa: E402
from engine import SimEngine         # noqa: E402


@pytest.fixture
def client():
    sim = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = sim.add_player("Don Diego", "hacendado")
    p.gold = 5000.0
    p.add_player_building(sim, "farm:grain", operating_budget=200)
    for _ in range(6):                     # the farm is built over a few turns (book of works)
        sim.run_turn()
    was = play_server._sim
    play_server._sim = sim
    try:
        yield play_server.app.test_client(), sim
    finally:
        play_server._sim = was


def _sold_good(player):
    from resources import building_good
    for i, pb in enumerate(player.buildings):
        for b in getattr(pb.agent, "buildings", []) or []:
            g = building_good(b)
            if g:
                return i, g
    return None, None


def test_directives_are_the_governors(client):
    c, sim = client
    before = sim.directives.to_dict()
    r = c.post("/directives", json={"tax_rate_override": 0.5})
    assert r.status_code == 403 and r.get_json()["gate"] == "standing"
    assert sim.directives.to_dict() == before


def test_price_is_cut_to_its_bounds(client):
    c, sim = client
    idx, good = _sold_good(sim.player)
    if good is None:
        pytest.skip("the archetype starts with no building that sells a good")
    lo, hi = agent_actions._price_bounds(good)
    r = c.patch("/api/player/building/%d/price" % idx, json={"good": good, "price": hi * 10})
    assert r.status_code == 200 and "recortado" in r.get_json()["message"]
    b = sim.player.buildings[idx].agent.buildings[0]
    assert b.player_price_targets[good] == round(hi, 2)
    assert agent_actions.last_decision["gate"] == "bounds" and agent_actions.last_decision["order"] == {"by": "player"}


def test_price_for_a_good_the_building_does_not_sell_is_refused(client):
    c, sim = client
    idx, good = _sold_good(sim.player)
    if good is None:
        pytest.skip("no building")
    other = next(g for g in agent_actions.BASE_PRICES if g != good)
    r = c.patch("/api/player/building/%d/price" % idx, json={"good": other, "price": 5})
    assert r.status_code == 422 and r.get_json()["gate"] in ("standing", "legality")


def test_workers_are_cut_to_the_buildings_room(client):
    c, sim = client
    if not sim.player.buildings:
        pytest.skip("no building")
    r = c.patch("/api/player/building/0/workers", json={"workers": 10 ** 6})
    assert r.status_code == 200
    room = max(int(b._capacity_top) for b in sim.player.buildings[0].agent.buildings)
    assert all(b.player_worker_target == room for b in sim.player.buildings[0].agent.buildings)
    r = c.patch("/api/player/building/0/workers", json={"workers": -3})
    assert r.status_code == 422 and r.get_json()["gate"] == "shape"


def test_buy_order_needs_cash_for_one_unit(client):
    c, sim = client
    good = next(iter(sim.goods_allowed or agent_actions.BASE_PRICES))
    sim.player.gold = 0.0
    r = c.post("/api/player/buy_order", json={"good": good, "quantity": 5, "max_price": 3})
    assert r.status_code == 422 and r.get_json()["gate"] == "means"


def test_good_outside_the_era_is_refused(client):
    c, sim = client
    if sim.goods_allowed is None:
        pytest.skip("blended scenario: every good belongs")
    outside = next((g for g in agent_actions.BASE_PRICES if g not in sim.goods_allowed), None)
    if outside is None:
        pytest.skip("every good is in this era")
    r = c.post("/api/player/sell_floor", json={"good": outside, "quantity": 1, "min_price": 1})
    assert r.status_code == 422 and r.get_json()["gate"] == "legality"


def test_gates_write_nothing_themselves():
    sim = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = sim.add_player("Don Diego", "hacendado")
    gold = p.gold
    player_gates.buy_order(sim, p, "grain", 5, 3)
    player_gates.sell_floor(sim, p, "grain", 5, 3)
    assert p.gold == gold and not getattr(p, "buy_orders", None)
