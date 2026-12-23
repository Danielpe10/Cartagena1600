# -*- coding: utf-8 -*-
"""Ruling A4 (bounds only, Daniel 2026-12-05): the player's routes pass the agents' gates.
Each route is called through Flask's test client; a gate that is switched off must make a test fail."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

pytest.importorskip("flask")

from c1600.orders import agent_actions                 # noqa: E402
from c1600.server import play_server                   # noqa: E402
from c1600.orders import player_gates                  # noqa: E402
from c1600.sim.engine import SimEngine         # noqa: E402


@pytest.fixture(autouse=True)
def _quiet_record(tmp_path, monkeypatch):
    """Keep these decisions out of logs/decisions.jsonl."""
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", str(tmp_path / "decisions.jsonl"))


@pytest.fixture
def client():
    sim = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = sim.add_player("Don Diego", "hacendado")
    p.gold = 5000.0
    p.add_player_building(sim, "farm:maize", operating_budget=200)
    p.buy_ship("Test")
    for _ in range(6):                     # the farm is built over a few turns (book of works)
        sim.run_turn()
    was = play_server._sim
    play_server._sim = sim
    try:
        yield play_server.app.test_client(), sim
    finally:
        play_server._sim = was


def _sold_good(player):
    from c1600.sim.resources import building_good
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
    assert agent_actions.last_decision["gate"] == "passed" and agent_actions.last_decision["order"] == {"by": "player"}


def test_price_for_a_good_the_building_does_not_sell_is_refused(client):
    c, sim = client
    idx, good = _sold_good(sim.player)
    if good is None:
        pytest.skip("no building")
    other = next(g for g in agent_actions.BASE_PRICES if g != good)
    r = c.patch("/api/player/building/%d/price" % idx, json={"good": other, "price": 5})
    assert r.status_code == 422 and r.get_json()["gate"] in ("standing", "legality")


def test_workers_above_todays_room_are_kept_for_when_the_room_grows(client):
    c, sim = client
    r = c.patch("/api/player/building/0/workers", json={"workers": 40})
    assert r.status_code == 200 and "cupo" in r.get_json()["message"]
    assert all(b.player_worker_target == 40 for b in sim.player.buildings[0].agent.buildings)
    for bad in (-3, 2.5, "x", None):
        r = c.patch("/api/player/building/0/workers", json={"workers": bad})
        assert r.status_code in (400, 422)
    assert c.patch("/api/player/building/9/workers", json={"workers": 3}).status_code == 404
    assert c.patch("/api/player/building/9/price", json={"good": "grain", "price": 3}).status_code == 404


BAD = [float("nan"), float("inf"), -1, 0, "abc", None, [1], True]


@pytest.mark.parametrize("bad", BAD)
def test_no_route_takes_a_bad_quantity(client, bad):
    c, sim = client
    gold, stock = sim.player.gold, dict(getattr(sim.player, "inventory", {}) or {})
    calls = [("post", "/api/player/buy_order", {"good": "grain", "quantity": bad, "max_price": 3}),
             ("post", "/api/player/sell_floor", {"good": "grain", "quantity": bad, "min_price": 3}),
             ("post", "/api/player/contract", {"good": "grain", "agent_id": sim.agents[0].id, "qty_per_turn": bad, "max_price": 3}),
             ("post", "/api/player/route", {"good": "grain", "source": "almacen", "dest": "x", "qty_per_turn": bad}),
             ("post", "/api/player/dispatch", {"ship_id": sim.player.ships[0]["id"], "good": "grain", "qty": bad})]
    for verb, url, body in calls:
        r = getattr(c, verb)(url, json=body)
        assert r.status_code == 422 and r.get_json().get("gate") == "shape", (url, bad, r.status_code, r.get_json())
    assert sim.player.gold == gold and dict(getattr(sim.player, "inventory", {}) or {}) == stock


def test_a_body_that_is_not_an_object_is_refused_not_a_crash(client):
    c, _ = client
    for url in ("/api/player/buy_order", "/api/player/contract", "/api/player/route", "/api/player/building"):
        assert c.post(url, json=[1, 2]).status_code in (400, 422)


def test_contract_price_is_cut_and_the_cut_is_shown(client):
    c, sim = client
    lo, hi = agent_actions._price_bounds("grain")
    r = c.post("/api/player/contract", json={"good": "grain", "agent_id": sim.agents[0].id, "qty_per_turn": 2, "max_price": 1e9})
    assert r.status_code == 200 and "recortado" in r.get_json()["message"]


def test_building_budget_and_era_are_gated(client):
    c, sim = client
    gold = sim.player.gold
    for bad in (-4000, float("nan"), "x"):
        r = c.post("/api/player/building", json={"building_type": "farm:maize", "budget": bad})
        assert r.status_code == 422 and r.get_json()["gate"] == "shape"
    assert sim.player.gold == gold
    from c1600.sim.resources import COMMODITY_CHAINS, producer_era
    late = [(k, ch.finished) for k, ch in COMMODITY_CHAINS.items()
            if getattr(ch, "finished", None) and sim.era is not None and producer_era(ch.finished) > sim.era]
    if not late:
        pytest.skip("every finished good is made in this era")
    r = c.post("/api/player/building", json={"building_type": "finisher:" + late[0][0], "budget": 10})
    assert r.status_code == 422 and r.get_json()["gate"] == "legality"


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


def test_head_count_is_bounded_by_the_largest_building_and_says_a_farm_does_not_grow(client):
    from c1600.sim import config
    c, sim = client
    r = c.patch("/api/player/building/0/workers", json={"workers": 1000})
    assert r.status_code == 200
    assert all(b.player_worker_target == config.MAX_ABSOLUTE_WORKERS for b in sim.player.buildings[0].agent.buildings)
    assert "finca" in r.get_json()["message"]


def test_a_route_place_must_be_a_name_or_a_number(client):
    c, sim = client
    for bad in ([1], {"a": 1}, True):
        r = c.post("/api/player/route", json={"good": "grain", "source": bad, "dest": "almacen", "qty_per_turn": 1})
        assert r.status_code == 400
    sim.run_turn()                                       # nothing left behind that breaks a turn


def test_an_overflowing_id_is_a_400_not_a_crash(client):
    c, sim = client
    assert c.post("/api/player/dispatch", json={"ship_id": 1e309, "good": "grain", "qty": 1}).status_code in (400, 422)
    assert c.post("/api/player/contract", json={"good": "grain", "agent_id": 1e309, "qty_per_turn": 1, "max_price": 3}).status_code in (400, 404, 422)


def test_buying_a_building_needs_the_works_cost_and_the_budget_in_cash(client):
    c, sim = client
    from c1600.houses.player import building_prices
    work = building_prices()["farm:maize"]["work"]
    sim.player.gold = work + 10
    for budget in (1e308, 11):
        r = c.post("/api/player/building", json={"building_type": "farm:maize", "budget": budget})
        assert r.status_code == 422 and r.get_json()["gate"] == "means"
    assert sim.player.gold == work + 10
    assert agent_actions.last_decision["gate"] == "means"


# -- the six routes that had no gate (Walter's trace, 2026-12-07; Daniel: "put through gates") --------------

def _decisions():
    import json
    with open(agent_actions.DECISIONS_FILE, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def test_a_ship_needs_the_deeds_price_and_the_purchase_is_recorded(client):
    from c1600.sim import config
    c, sim = client
    p = sim.player
    p.gold = config.SHIP_DEED_PRICE - 1
    r = c.post("/api/player/ship", json={"name": "Pobre"})
    assert r.status_code == 422 and r.get_json()["gate"] == "means" and len(p.ships) == 1
    p.gold = config.SHIP_DEED_PRICE
    v = agent_actions.STATE_VERSION
    r = c.post("/api/player/ship", json={"name": "Santa Ana"})
    assert r.status_code == 200 and len(p.ships) == 2 and p.gold == 0
    assert agent_actions.STATE_VERSION == v + 1                   # the options tables are worked out afresh
    last = _decisions()[-2:]
    assert [d["passed"] for d in last] == [False, True] and "SHIP" in last[1]["text"]
    assert c.post("/api/player/ship", json={"name": [1]}).get_json()["gate"] == "shape"


def test_a_voyage_names_a_real_port_a_ship_in_port_and_cargo_on_hand(client):
    c, sim = client
    p = sim.player
    sid = p.ships[0]["id"]
    p.inventory["grain"] = 500.0
    body = {"ship_id": sid, "good": "grain", "qty": 10, "destination": "atlantis"}
    r = c.post("/api/player/dispatch", json=body)
    assert r.status_code == 422 and r.get_json()["gate"] == "standing" and "puerto" in r.get_json()["error"]
    assert p.ships[0]["status"] == "docked" and p.inventory["grain"] == 500.0     # no silent default port
    r = c.post("/api/player/dispatch", json=dict(body, ship_id=sid + 99, destination="havana"))
    assert r.status_code == 422 and r.get_json()["gate"] == "standing"
    p.inventory["grain"] = 3.0
    r = c.post("/api/player/dispatch", json=dict(body, destination="havana"))
    assert r.status_code == 422 and r.get_json()["gate"] == "means" and p.inventory["grain"] == 3.0
    p.inventory["grain"] = 500.0
    r = c.post("/api/player/dispatch", json=dict(body, qty=400, destination="havana"))   # above the hold: cut, and said
    hold = p.ships[0]["capacity"]
    assert r.status_code == 200 and "recortado" in r.get_json()["message"]
    assert p.ships[0]["cargo_qty"] == hold and p.inventory["grain"] == 500.0 - hold and p.ships[0]["destination"] == "havana"
    r = c.post("/api/player/dispatch", json=dict(body, destination="havana"))            # at sea now
    assert r.status_code == 422 and r.get_json()["gate"] == "standing"
    assert [d["passed"] for d in _decisions()[-5:]] == [False, False, False, True, False]
    p.ships[0]["status"] = "docked"
    r = c.post("/api/player/dispatch", json={"ship_id": sid, "good": "grain", "qty": 1})     # no port: no default
    assert r.status_code == 422 and r.get_json()["gate"] == "shape" and p.ships[0]["status"] == "docked"


def test_a_contract_with_an_unknown_supplier_leaves_no_passed_record(client):
    c, sim = client
    n = len(_decisions()) if os.path.exists(agent_actions.DECISIONS_FILE) else 0
    r = c.post("/api/player/contract", json={"good": "grain", "agent_id": 10 ** 9, "qty_per_turn": 2, "max_price": 3})
    assert r.status_code == 404 and not sim.player.contracts
    assert (len(_decisions()) if os.path.exists(agent_actions.DECISIONS_FILE) else 0) == n


def test_a_route_runs_between_the_storehouse_and_the_players_own_buildings(client):
    c, sim = client
    p = sim.player
    label = p.buildings[0].label
    r = c.post("/api/player/route", json={"good": "grain", "source": "almacen", "dest": "la luna", "qty_per_turn": 2})
    assert r.status_code == 422 and r.get_json()["gate"] == "standing" and not p.routes
    r = c.post("/api/player/route", json={"good": "grain", "source": "almacen", "dest": "almacen", "qty_per_turn": 2})
    assert r.status_code == 400 and not p.routes
    r = c.post("/api/player/route", json={"good": "grain", "source": label, "dest": "almacen", "qty_per_turn": 2})
    assert r.status_code == 200 and len(p.routes) == 1 and p.routes[0]["source"] == label
    sim.run_turn()


def test_every_cancel_is_checked_for_standing_and_recorded(client):
    c, sim = client
    p = sim.player
    label = p.buildings[0].label
    # nothing to cancel yet: each is refused at standing, and recorded
    for verb, url, body in [("delete", "/api/player/contract/999", None), ("delete", "/api/player/route/999", None),
                            ("delete", "/api/player/buy_order", {"good": "grain"}),
                            ("delete", "/api/player/sell_floor", {"good": "grain"}),
                            ("post", "/api/player/building/99/workers/reset", None)]:
        r = getattr(c, verb)(url, json=body)
        assert r.status_code == 404 and r.get_json()["gate"] == "standing", (url, r.status_code, r.get_json())
    assert [d["passed"] for d in _decisions()[-5:]] == [False] * 5
    assert c.delete("/api/player/buy_order", json={}).status_code == 400
    # make one of each, then take each back
    cid = c.post("/api/player/contract", json={"good": "grain", "agent_id": sim.agents[0].id, "qty_per_turn": 2,
                                               "max_price": 3}).get_json()["contract"]["id"]
    rid = c.post("/api/player/route", json={"good": "grain", "source": label, "dest": "almacen",
                                            "qty_per_turn": 2}).get_json()["route"]["id"]
    assert c.post("/api/player/buy_order", json={"good": "grain", "quantity": 5, "max_price": 3}).status_code == 200
    assert c.post("/api/player/sell_floor", json={"good": "grain", "quantity": 5, "min_price": 3}).status_code == 200
    assert c.patch("/api/player/building/0/workers", json={"workers": 3}).status_code == 200
    # a wrong id or good while a real one is held is still refused, and nothing is removed
    for verb, url, body in [("delete", "/api/player/contract/{}".format(cid + 50), None),
                            ("delete", "/api/player/route/{}".format(rid + 50), None),
                            ("delete", "/api/player/buy_order", {"good": "cloth"}),
                            ("delete", "/api/player/sell_floor", {"good": "cloth"})]:
        r = getattr(c, verb)(url, json=body)
        assert r.status_code == 404 and r.get_json()["gate"] == "standing", (url, r.status_code, r.get_json())
    assert len(p.contracts) == 1 and len(p.routes) == 1 and len(p._standing_buys) == 1 and len(p._standing_sells) == 1
    v = agent_actions.STATE_VERSION
    for verb, url, body in [("delete", "/api/player/contract/{}".format(cid), None),
                            ("delete", "/api/player/route/{}".format(rid), None),
                            ("delete", "/api/player/buy_order", {"good": "grain"}),
                            ("delete", "/api/player/sell_floor", {"good": "grain"}),
                            ("post", "/api/player/building/0/workers/reset", None)]:
        r = getattr(c, verb)(url, json=body)
        assert r.status_code == 200, (url, r.status_code, r.get_json())
    assert agent_actions.STATE_VERSION == v + 5
    assert not p.contracts and not p.routes and not p._standing_buys and not p._standing_sells
    assert all(b.player_worker_target is None for b in p.buildings[0].agent.buildings)
    last = _decisions()[-5:]
    assert all(d["passed"] and d["text"].startswith("CANCEL") for d in last)
    r = c.post("/api/player/building/0/workers/reset")            # nothing set any more: refused like the others
    assert r.status_code == 404 and r.get_json()["gate"] == "standing"
    sim.run_turn()


# -- the player's licence (E38, built 2026-12-22): the fee and the favour, the gift that buys it ---------------
def test_a_building_outside_the_archetypes_trade_needs_the_governors_favour(client):
    c, sim = client
    from c1600.houses.player import building_prices
    lic = c.get("/api/player/licence").get_json()
    assert lic["on"] and "maize" in lic["licensed_goods"] and lic["favour"] < lic["need"]
    gold, caja = sim.player.gold, sim.governor.treasury
    r = c.post("/api/player/building", json={"building_type": "processor:grain", "budget": 100})
    assert r.status_code == 422 and r.get_json()["gate"] == "legality" and "favor" in r.get_json()["error"]
    assert sim.player.gold == gold
    r = c.post("/api/player/gift", json={"amount": lic["need"] + 5})
    assert r.status_code == 200 and r.get_json()["licence"]["favour"] >= lic["need"]
    assert sim.player.gold == gold - lic["need"] - 5
    r = c.post("/api/player/building", json={"building_type": "processor:grain", "budget": 100})
    assert r.status_code == 200, r.get_json()
    fee = building_prices()["processor:grain"]["fee"]
    assert sim.governor.treasury == caja + fee


def test_the_gift_route_passes_a_houses_gift_gates(client):
    c, sim = client
    sim.player.gold = 400.0
    for bad, gate in ((101, "means"), (0, "shape"), ("x", "shape")):
        r = c.post("/api/player/gift", json={"amount": bad})
        assert r.status_code == 422 and r.get_json()["gate"] == gate
    assert sim.player.gold == 400.0
    assert c.post("/api/player/gift", json={"amount": 50}).status_code == 200
    r = c.post("/api/player/gift", json={"amount": 10})
    assert r.status_code == 422 and r.get_json()["gate"] == "rate"
    assert sim.player.gold == 350.0


def test_under_a_model_governor_the_build_route_files_a_request_he_grants(client):
    """E83 ("Player too"): a model Governor decides the player's licence; the page shows the request pending."""
    c, sim = client
    from c1600.orders import agent_actions as aa
    sim.governor_is_agent = True
    gold, caja, n = sim.player.gold, sim.governor.treasury, len(sim.player.buildings)
    r = c.post("/api/player/building", json={"building_type": "processor:grain", "budget": 100})
    d = r.get_json()
    assert r.status_code == 200 and d["pending"] and "Gobernador" in d["message"], d     # no favour asked
    assert sim.player.gold == gold and len(sim.player.buildings) == n
    lic = c.get("/api/player/licence").get_json()
    assert lic["by_request"] and lic["request"]["what"]["catalogue_key"] == "processor:grain"
    r = c.post("/api/player/building", json={"building_type": "processor:grain", "budget": 100})
    assert r.status_code == 422 and r.get_json()["gate"] == "rate"
    assert aa.apply_order(sim, aa.GOVERNOR, {"verb": "GRANT", "house": sim.player.name, "licence": "request"}, sim.turn)["applied"]
    assert len(sim.player.buildings) == n + 1 and sim.governor.treasury > caja
    assert c.get("/api/player/licence").get_json()["answered"][-1]["status"] == "granted"
