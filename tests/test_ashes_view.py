"""The 1586 map driven by the simulation (ashes_view.py): the year from the turn, the burned houses following the
simulation's buildings, the city's wall drawn stretch by stretch as the simulation builds it (Daniel's E23), and the
stage sprites the live view asks the server for.  Nothing here runs a turn of the simulation."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pytest
import ashes_layer as L
import ashes_view as V
import config
import obras


@pytest.fixture(scope="module")
def city():
    import real_map, plan_lots
    m = real_map.load("cartagena_real")
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        sprites = json.load(f)["sprites"]
    world = L.load("cartagena_real")
    return m, world, plan_lots.place(m, world["lots_plan"], sprites)


@pytest.fixture
def sim(monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    from engine import SimEngine
    return SimEngine(seed=1700)


def _view(city, sim, turn=0, driver=None):
    m, world, pl = city
    d = driver or V.Driver(sim)
    return d, d.view(pl, m.plan, world, m.snapshot()["walls"], turn)


def test_the_year_is_the_simulations_four_turns_a_year():
    assert [V.year_of(t) for t in (0, 1, 4, 5, 8, 9, 41)] == [1586, 1586, 1586, 1587, 1587, 1588, 1596]


def test_it_applies_only_to_a_1586_start(city, monkeypatch):
    world = city[1]
    monkeypatch.setattr(config, "START_1586_THIRDS", False)
    assert not V.active(world, object())
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    assert V.active(world, object()) and not V.active(world, None) and not V.active({}, object())


def test_every_house_standing_in_1586_follows_a_building_of_its_own_third(city, sim):
    d, v = _view(city, sim)
    m, world, pl = city
    items = L.show(pl, m.plan, world, 1586, 1)["items"]
    third = {"razed": "razed", "damaged": "damaged", "sound": "sound"}
    assert d.ties and set(d.ties) == {it["i"] for it in items if "stage0" in it}
    for it in items:
        if it["i"] in d.ties:
            b = d.ties[it["i"]][0]
            assert V._third(it["stage0"]) == third[obras.condition_of(b)]
    # every burned building drives some houses, about eight each
    driven = {id(t[0]) for t in d.ties.values()}
    assert len(driven) == len(V.burned_buildings(sim)) == 60


def test_a_house_shows_its_buildings_condition_and_works(city, sim):
    d, _ = _view(city, sim)
    i, (b, j, k) = next((i, t) for i, t in sorted(d.ties.items()) if obras.condition_of(t[0]) == "razed")
    houses = sorted((t[1], i) for i, t in d.ties.items() if t[0] is b)
    assert len(houses) == k >= 2
    assert all(V.house_stage(b, "en_ruinas", jj, k) == "en_ruinas" for jj in range(k))
    b.work = {"turns": 4, "turns_left": 2}                       # half done: half its houses stand again
    stages = [V.house_stage(b, "en_ruinas", jj, k) for jj in range(k)]
    assert stages.count("en_pie") == k // 2 and stages.count("en_obra") == k - k // 2
    b.work = None
    b.condition = "sound"
    assert all(V.house_stage(b, "en_ruinas", jj, k) == "en_pie" for jj in range(k))
    b.condition = "damaged"                                    # worn after the fire
    assert V.house_stage(b, "en_pie", 0, k) == "descuidada"


def test_the_view_shows_the_layer_thirds_at_turn_zero(city, sim):
    _, v = _view(city, sim)
    h = v["houses"]
    assert v["year"] == 1586
    razed = h.get("en_ruinas", 0)                              # solares are not drawn at all
    damaged = h.get("chamuscada", 0) + h.get("descuidada", 0)
    assert razed > 50 and damaged > 100 and h.get("en_pie", 0) > 100


def test_the_city_wall_is_drawn_only_where_the_simulation_built_it(city, sim):
    m, world, pl = city
    walls = m.snapshot()["walls"]
    d, v = _view(city, sim)
    ci = v["city_wall"]
    assert ci is not None and v["wall_runs"][ci] == []
    assert not any(p.get("wall") and L._Places(m.plan, world["ashes"]).town(
        p["c"] + p["w"] / 2 - m.plan["offset"][0], p["r"] + p["d"] / 2 - m.plan["offset"][1]) == "city"
        for p in v["placements"])
    tiles0 = d.tiles(m.grid, m.plan, world, walls, v)
    n_wall0 = sum(row.count(L.CODES["WALL"]) for row in tiles0)

    n = config.MURALLA_STRETCHES
    for s in sim.muralla.stretches:
        if s["n"] in (1, 2):
            s["state"] = "built"
        elif s["n"] == 3:
            s["state"] = "remate"
    d2, v2 = _view(city, sim)
    assert v2["wall_runs"][ci] == [[0.0, 2.0 / n]]
    assert v2["built"] == 2 and v2["rev"] != v["rev"] and v2["ground_rev"] != v["ground_rev"]
    tiles2 = d2.tiles(m.grid, m.plan, world, walls, v2)
    n_wall2 = sum(row.count(L.CODES["WALL"]) for row in tiles2)
    assert n_wall2 > n_wall0
    # every wall tile standing lies on stretches 1-2
    for r, row in enumerate(tiles2):
        for c, t in enumerate(row):
            if t == L.CODES["WALL"] and tiles0[r][c] != t:
                assert V.stretch_at(V.arc_of(walls[ci], (c + 0.5, r + 0.5)), n) in (1, 2)
    for s in sim.muralla.stretches:
        s["state"] = "built"
    _, v3 = _view(city, sim)
    assert v3["wall_runs"][ci] == [[0.0, 1.0]]


def test_getsemanis_wall_keeps_the_layers_years(city, sim):
    _, v = _view(city, sim, turn=0)
    gi = [i for i in range(len(v["wall_runs"])) if i != v["city_wall"]]
    assert gi and all(v["wall_runs"][i] == [] for i in gi)      # none until 1631


def test_the_stage_sprite_route(monkeypatch):
    for mod in ("flask", "PIL", "numpy"):                    # the server and the art pipeline; CI installs pytest only
        pytest.importorskip(mod)
    from flask import Flask
    import spectate
    app = Flask(__name__)
    app.register_blueprint(spectate.bp)
    c = app.test_client()
    for st in ("chamuscada", "en_ruinas", "en_obra", "descuidada"):
        r = c.get("/api/spectate/sprite/casa_alta/%s.png" % st)
        assert r.status_code == 200 and r.data[:4] == b"\x89PNG"
    assert c.get("/api/spectate/sprite/no_such_sprite/en_obra.png").status_code == 404
    assert c.get("/api/spectate/sprite/casa_alta/en_pie.png").status_code == 404
    assert c.get("/api/spectate/sprite/casa_alta/..%2Fx.png").status_code == 404


def test_field_works_without_their_art_get_a_stand_in(city, sim):
    _, v = _view(city, sim)
    published = V.published()
    for sid, si in V.STAND_IN.items():
        if sid in published:
            continue                                            # this copy has the real art: drawn as itself
        stood = [p for p in v["placements"] if p.get("stand_in") == sid]
        assert stood, sid
        assert all(p["sprite"] in published for p in stood)
    if "trinchera_pipas" not in published:
        trench = [p for p in v["placements"] if p.get("stand_in") == "trinchera_pipas"]
        assert len(trench) == 7 * 4                             # seven pieces of four tiles, a cask on each
        assert v["ditch"] and len(v["ditch"]) == len(trench)
    m, world, pl = city
    g = V.Driver(sim).tiles(m.grid, m.plan, world, m.snapshot()["walls"], v)
    c, r, w, d = v["ditch"][0]
    assert g[r][c] in (L.CODES["ROAD"], L.CODES["WATER"])
    # the trench is gone once the layer says so (until 1595)
    _, late = _view(city, sim, turn=4 * (1595 - 1586) + 1)
    assert late["year"] == 1595 and not late["ditch"]
    assert not any(p.get("stand_in") == "trinchera_pipas" for p in late["placements"])


def test_a_stretch_under_works_is_a_building_site_on_the_line(city, sim):
    for s in sim.muralla.stretches:
        if s["n"] == 5:
            s["state"] = "administracion"
    _, v = _view(city, sim)
    site = [p for p in v["placements"] if p.get("works") == 5]
    assert sum(1 for p in site if p["sprite"] == "cerca") >= 3
    assert sum(1 for p in site if p["sprite"] == "piedras_obra") == 2
    walls = city[0].snapshot()["walls"]
    n = config.MURALLA_STRETCHES
    for p in site:
        if p["sprite"] == "cerca":
            assert V.stretch_at(V.arc_of(walls[v["city_wall"]], (p["c"] + 0.5, p["r"] + 0.5)), n) in (4, 5, 6)
    assert v["wall_runs"][v["city_wall"]] == []                 # under works is not built: no wall drawn yet
