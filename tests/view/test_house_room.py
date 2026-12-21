"""The inside of a house (plan D, docs/view/VISTA_PLAN.md): /api/spectate/house/<id> shows what the turn log says.

Done when a test shows the room's contents match the turn log: every house of two real turns is asked for by id and by
name, and its cash, its goods, its buildings and each bodega's tenants are read back against the log's agent.
"""
import pytest

pytest.importorskip("flask")


@pytest.fixture(scope="module")
def world():
    from flask import Flask
    from c1600.sim.engine import SimEngine
    from c1600.server import spectate
    holder = {"sim": SimEngine(seed=1700)}
    app = Flask(__name__)
    old = spectate._get_sim
    spectate.init(app, lambda: holder["sim"])
    yield spectate, holder, app.test_client()
    spectate._get_sim = old


def _goods(listed):
    return {d["good"]: d["qty"] for d in listed}


def _logged(goods):
    return {g: round(float(q), 1) for g, q in (goods or {}).items() if float(q or 0) >= 0.5}


def test_no_room_before_the_first_turn(world):
    spectate, holder, c = world
    if holder["sim"].log:
        pytest.skip("the world has already played a turn")
    assert c.get("/api/spectate/house/1").status_code == 503


@pytest.mark.parametrize("turns", [1, 2])
def test_every_room_matches_the_turn_log(world, turns):
    from c1600.sim import resources
    spectate, holder, c = world
    sim = holder["sim"]
    while len(sim.log) < turns:
        sim.run_turn()
    tl = sim.log[-1]
    agents = tl["agents"]
    assert agents
    seen_bodega = False
    for a in agents:
        r = c.get("/api/spectate/house/{}".format(a["id"]))
        assert r.status_code == 200, a["name"]
        room = r.get_json()
        assert room == c.get("/api/spectate/house/{}".format(a["name"])).get_json()     # by name, the same room
        assert room["turn"] == tl["turn"] and room["name"] == a["name"] and room["id"] == a["id"]
        assert room["gold"] == round(float(a["gold"]))
        assert _goods(room["goods"]) == _logged(a.get("inventory"))
        assert _goods(room["stored"]) == _logged(a.get("stored"))
        assert _goods(room["sold"]) == _logged(a.get("sold_last_turn"))
        assert room["fields"] == int(a.get("land") or 0) and room["loans"] == len(a.get("active_loans") or [])
        assert room["income"] == round(float(a.get("revenue_this_turn") or 0), 1)
        assert room["costs"] == round(float(a.get("cost_this_turn") or 0), 1)
        assert all(" " not in d["good"] and d["name"] and "_" not in d["name"] for d in room["goods"])   # said in Spanish
        logged = a.get("buildings") or []
        assert [b["type"] for b in room["buildings"]] == [b["building_type"] for b in logged]
        for b, lb in zip(room["buildings"], logged):
            assert b["workers"] == int(lb.get("workers") or 0) and b["condition"] == lb.get("condition")
            assert b["room_for"] == int(lb.get("capacity_top") or 0) and b.get("fields", 0) == int(lb.get("land") or 0)
            chain = resources.COMMODITY_CHAINS.get(str(lb.get("chain")))
            if chain is not None and lb["building_type"] in ("mill", "workshop"):     # the log keeps what a mill or workshop takes in
                assert b["uses"] == (lb.get("raw_good") or lb.get("inter_good") if lb["building_type"] == "mill" else lb.get("inter_good"))
            if chain is not None and lb["building_type"] == "farm":
                assert b["uses"] is None and b["makes"] == chain.raw
            named = resources.place_es(lb["building_type"], lb.get("chain"))
            assert b["name"] == (named[0] if named else spectate._BUILDING_ES[lb["building_type"]])
            assert _goods(b["made"]) == _logged(lb.get("production_this_turn"))
            if b["type"] == "bodega":
                seen_bodega = True
                assert b["capacity"] == round(float(lb["capacity"]), 1) and b["used"] == round(float(lb["capacity_used"]), 1)
                assert b["dock_workers"] == int(lb.get("dock_workers") or 0) and b["clerks"] == int(lb.get("clerk_count") or 0)
                assert {t["name"]: _goods(t["goods"]) for t in b["tenants"]} == \
                    {t: _logged(g) for t, g in (lb.get("tenant_detail") or {}).items()}
    assert seen_bodega or not any(b["building_type"] == "bodega" for a in agents for b in a.get("buildings") or [])


def test_asking_changes_nothing(world):
    spectate, holder, c = world
    sim = holder["sim"]
    if not sim.log:
        sim.run_turn()
    turn, n, a = sim.turn, len(sim.log), sim.log[-1]["agents"][0]
    before = (a["gold"], dict(a.get("inventory") or {}))
    for _ in range(3):
        c.get("/api/spectate/house/{}".format(a["id"]))
    assert (sim.turn, len(sim.log)) == (turn, n)
    assert (a["gold"], dict(a.get("inventory") or {})) == before


def test_an_unknown_house_has_no_room(world):
    spectate, holder, c = world
    if not holder["sim"].log:
        holder["sim"].run_turn()
    r = c.get("/api/spectate/house/no-such-house")
    assert r.status_code == 404 and "no-such-house" in r.get_json()["error"]


def test_a_recorded_run_has_no_rooms(world, monkeypatch):
    spectate, holder, c = world
    monkeypatch.setattr(spectate, "replay", object())
    assert c.get("/api/spectate/house/1").status_code == 404
