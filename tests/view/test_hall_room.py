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


def test_a_seat_holder_wears_his_house_kind():
    from c1600.server import spectate
    cerebro = spectate.cerebro                                                          # the kinds the server uses (a view test reads the brain only through it)
    tl = {"turn": 9, "agents": [{"name": "Trapiche Hernández", "archetype": "hacendado"}],
          "cabildo": {"seats": {"Trapiche Hernández": "alcalde", "Casa Nadie": "regidor"}, "candidates": []}}
    cab = spectate._hall(tl, "cabildo")
    assert cab["kinds"]["Trapiche Hernández"] == cerebro.SPRITE_KIND.get("hacendado", "mercader")
    assert cab["kinds"]["Casa Nadie"] == "mercader"                                   # a house the log does not name: the default


def test_each_hall_has_a_way_back(world):
    _, holder, c = world
    if not holder["sim"].log:
        holder["sim"].run_turn()
    for which in ("cabildo", "gobernador"):
        home = c.get("/api/spectate/hall/" + which).get_json()["home"]
        assert home is None or (len(home) == 2 and all(isinstance(v, int) for v in home))


def test_the_page_draws_both_halls_from_their_data():
    """The 3D page has a room for each hall, and the counts it draws come from the look data (props.room.halls)."""
    import json
    import pathlib
    from c1600 import ROOT as root
    ROOT = pathlib.Path(root)
    vox = json.loads((ROOT / "studio" / "voxels.json").read_text(encoding="utf-8"))
    room = vox["props"]["room"]
    assert room["kinds"]["hall"]["wall"] in room["walls"] and room["kinds"]["hall"]["floor"] in room["floors"]
    H = room["halls"]
    assert H["chairs"]["alcalde"] >= 1 and H["chairs"]["regidor"] >= 1
    assert all(k in vox["people"] for k in H["petitioners"] + [H["clerk"], "gobernador", "soldado"])
    js = (ROOT / "static" / "vista3d" / "main.js").read_text(encoding="utf-8")
    for key in ("'hall:cabildo'", "'hall:gobernador'", "/api/spectate/hall/"):
        assert key in js


def test_a_sample_works_is_made_up_and_says_so(world):
    """/api/spectate/sample/<kind>/<chain> (the four works no house in the 1586 run holds): a room of the same shape
    as a house's, marked as a sample, its goods the chain's own; an unknown works is 404."""
    _, _, c = world
    d = c.get("/api/spectate/sample/workshop/tobacco").get_json()
    assert d["sample"] is True and d["name"] == "Muestra" and len(d["buildings"]) == 1
    b = d["buildings"][0]
    assert (b["type"], b["chain"], b["uses"], b["makes"]) == ("workshop", "tobacco", "cured_tobacco", "cigars")
    assert {g["good"] for g in d["goods"]} == {"cured_tobacco", "cigars"}
    assert 0 < b["workers"] < b["room_for"]                                            # a place left empty, to show one
    assert c.get("/api/spectate/sample/workshop/unobtainium").status_code == 404
    assert c.get("/api/spectate/sample/palace/tobacco").status_code == 404
