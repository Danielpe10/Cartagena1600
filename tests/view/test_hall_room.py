"""The Cabildo and the Governor's hall (plan D, docs/view/VISTA_PLAN.md): /api/spectate/hall/<which> shows what the
turn log says. Two real turns are read back against the log's `cabildo`, `governor` and `residencia`; a log with an
elected Cabildo and tariffs is read back too, as the first turns have neither."""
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


def test_an_unknown_hall_is_404(world):
    _, _, c = world
    assert c.get("/api/spectate/hall/catedral").status_code == 404


@pytest.mark.parametrize("turns", [1, 2])
def test_both_halls_match_the_turn_log(world, turns):
    spectate, holder, c = world
    sim = holder["sim"]
    while len(sim.log) < turns:
        sim.run_turn()
    tl = sim.log[-1]
    g, r = tl.get("governor") or {}, tl.get("residencia") or {}
    gov = c.get("/api/spectate/hall/gobernador").get_json()
    assert gov["turn"] == tl["turn"]
    assert gov["treasury"] == round(float(g.get("treasury") or 0), 1)
    assert gov["tax_rate"] == round(float(g.get("tax_rate") or 0) * 100, 1)
    assert gov["garrison"] == round(float(g.get("garrison_spend") or 0), 1)
    assert {b["line"]: b["spend"] for b in gov["budget"]}["guardias"] == round(float(g.get("guards_spend") or 0), 1)
    tariffs = (g.get("directives") or {}).get("import_tariffs") or {}
    assert {t["good"]: t["rate"] for t in gov["import_tariffs"]} == {k: round(float(v) * 100, 1) for k, v in tariffs.items()}
    assert gov["governor"] == (r.get("governor") or {}).get("name")
    cab = c.get("/api/spectate/hall/cabildo").get_json()
    cl = tl.get("cabildo") or {}
    assert {s["house"]: s["office"] for s in cab["seats"]} == (cl.get("seats") or {})
    assert cab["next_election"] == cl.get("next_election")


def test_an_elected_cabildo_reads_back():
    from c1600.server import spectate
    tl = {"turn": 15, "cabildo": {
        "seats": {"Tejar de Turbaco": "alcalde", "Casa Aguirre": "regidor", "Granja de Trigo": "alcalde"},
        "term_from": 13, "next_election": 17, "candidates": ["Casa Aguirre", "Tejar de Turbaco"],
        "last_result": {"Tejar de Turbaco": 14, "Granja de Trigo": 12, "Casa Aguirre": 5},
        "motions": [], "tasas": {"fresh_fish": {"cap": 2.75, "until": 17}}}}
    cab = spectate._hall(tl, "cabildo")
    assert [s["office"] for s in cab["seats"]] == ["alcalde", "alcalde", "regidor"]   # the alcaldes first
    assert cab["last_result"][0] == {"house": "Tejar de Turbaco", "votes": 14}
    assert cab["tasas"] == [{"good": "fresh_fish", "name": cab["tasas"][0]["name"], "cap": 2.75, "until": 17}]
    assert cab["tasas"][0]["name"] != "fresh_fish"                                    # named in Spanish
