"""The 1586 map driven by the simulation (ashes_view.py): the year from the turn, the burned houses following the
simulation's buildings, the city's wall drawn stretch by stretch as the simulation builds it (Daniel's E31), and the
stage sprites the live view asks the server for.  Nothing here runs a turn of the simulation."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.map import ashes_layer as L
from c1600.map import ashes_view as V
from c1600.sim import config
from c1600.systems import obras


@pytest.fixture(scope="module")
def city():
    from c1600.map import real_map; from c1600.map import plan_lots
    m = real_map.load("cartagena_real")
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        sprites = json.load(f)["sprites"]
    world = L.load("cartagena_real")
    return m, world, plan_lots.place(m, world["lots_plan"], sprites)


@pytest.fixture
def sim(monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    from c1600.sim.engine import SimEngine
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
    assert len(driven) == len(V.burned_buildings(sim)) == 62        # the cisterns are spared in 1586 (agua.spared_1586, E51); 60 before the casabe houses (E80, S3)


def test_a_house_shows_its_buildings_condition_and_works(city, sim):
    d, _ = _view(city, sim)
    i, (b, j, k) = next((i, t) for i, t in sorted(d.ties.items()) if obras.condition_of(t[0]) == "razed")
    houses = sorted((t[1], i) for i, t in d.ties.items() if t[0] is b)
    assert len(houses) == k >= 2
    assert all(V.house_stage(b, "en_ruinas", jj, k) == "en_ruinas" for jj in range(k))
    b.work = {"turns": 4, "turns_left": 2}                       # half done: half its houses stand again
    stages = [V.house_stage(b, "en_ruinas", jj, k) for jj in range(k)]
    crew = max(1, round(config.ASHES_WORKS_AT_ONCE * k))         # a few under works, the rest still in ruins
    assert stages.count("en_pie") == k // 2
    assert stages.count("en_obra") == min(crew, k - k // 2)
    assert stages.count("en_ruinas") == k - k // 2 - min(crew, k - k // 2)
    b.work = {"turns": 4, "turns_left": 4}                       # just begun: the fire's damage shows beside the works
    assert "en_ruinas" in [V.house_stage(b, "en_ruinas", jj, k) for jj in range(k)] or k <= 1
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
    for mod in ("flask", "PIL", "numpy"):                    # the server and the art pipeline; CI installs them, a copy without them skips
        pytest.importorskip(mod)
    from flask import Flask
    from c1600.server import spectate
    app = Flask(__name__)
    app.register_blueprint(spectate.bp)
    c = app.test_client()
    for st in ("chamuscada", "en_ruinas", "en_obra", "descuidada"):
        r = c.get("/api/spectate/sprite/casa_alta/%s.png" % st)
        assert r.status_code == 200 and r.data[:4] == b"\x89PNG"
    assert c.get("/api/spectate/sprite/no_such_sprite/en_obra.png").status_code == 404
    assert c.get("/api/spectate/sprite/casa_alta/en_pie.png").status_code == 404
    assert c.get("/api/spectate/sprite/casa_alta/..%2Fx.png").status_code == 404


def test_field_works_without_their_art_get_a_stand_in(city, sim, monkeypatch):
    # a copy that has not published ruinas-2: the four field works are drawn from other art
    monkeypatch.setattr(V, "_published", {k: x for k, x in V.published().items() if k not in V.STAND_IN})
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


def test_field_works_with_their_art_are_drawn_as_themselves(city, sim, monkeypatch):
    """A copy that has published ruinas-2 (the laptop, since 2026-12-06): no stand-in, no dug ditch."""
    sprites = dict(V.published())
    for sid in V.STAND_IN:                                      # holds in a copy without the art too
        sprites.setdefault(sid, {"footprint": [1, 1]})
    monkeypatch.setattr(V, "_published", sprites)
    _, v = _view(city, sim)
    assert not any(p.get("stand_in") for p in v["placements"]) and not v["ditch"]
    for sid in V.STAND_IN:
        assert any(p["sprite"] == sid for p in v["placements"]), sid
    assert sum(1 for p in v["placements"] if p["sprite"] == "trinchera_pipas") == 7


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


# -- QA 2026-12-04 (Tomas): the gaps his note found -------------------------------------------------------------

@pytest.fixture
def out():
    """A folder inside the project (logs/ is ignored by git), emptied after the test."""
    import shutil, uuid
    path = os.path.join(ROOT, "logs", "_test_runs", uuid.uuid4().hex[:8])
    os.makedirs(path)
    yield path
    shutil.rmtree(path, ignore_errors=True)


def _razed_tie(d):
    return next(t[0] for _, t in sorted(d.ties.items()) if obras.condition_of(t[0]) == "razed")


def test_the_maps_revision_follows_a_house_and_leaves_the_ground_alone(city, sim):
    d, v = _view(city, sim)
    b = _razed_tie(d)
    b.condition = "sound"                                         # rebuilt: its houses stand again
    m, world, pl = city
    v2 = d.view(pl, m.plan, world, m.snapshot()["walls"], 0)
    assert v2["rev"] != v["rev"] and v2["ground_rev"] == v["ground_rev"]
    assert v2["houses"].get("en_pie", 0) > v["houses"].get("en_pie", 0)


def test_a_house_worn_after_its_repair_is_neglected_not_burned(city, sim):
    d, _ = _view(city, sim)
    b = next(t[0] for _, t in sorted(d.ties.items()) if obras.condition_of(t[0]) == "damaged")
    m, world, pl = city
    mine = [i for i, t in d.ties.items() if t[0] is b]
    b.condition = "sound"
    d.view(pl, m.plan, world, m.snapshot()["walls"], 0)           # seen repaired ...
    b.condition = "damaged"                                       # ... then worn again
    v = d.view(pl, m.plan, world, m.snapshot()["walls"], 0)
    at = {(pl[i]["c"], pl[i]["r"]) for i in mine}
    stages = [p.get("stage", "en_pie") for p in v["placements"] if (p["c"], p["r"]) in at and not p.get("added")]
    assert stages and "chamuscada" not in stages and "descuidada" in stages


def test_the_houses_keep_their_buildings_after_a_save_and_load(city, sim, out):
    from c1600.sim.engine import SimEngine
    d, _ = _view(city, sim)
    idx = {id(b): n for n, (b, _c) in enumerate(sim.burned_1586)}
    before = {i: idx[id(t[0])] for i, t in d.ties.items()}
    _razed_tie(d).condition = "sound"                             # the conditions move on after 1586 ...
    path = os.path.join(out, "w.sav")
    sim.save(path)
    sim2 = SimEngine.load(path)
    d2, _ = _view(city, sim2)
    idx2 = {id(b): n for n, (b, _c) in enumerate(sim2.burned_1586)}
    assert {i: idx2[id(t[0])] for i, t in d2.ties.items()} == before   # ... the ties do not


def test_a_published_sprite_is_drawn_as_itself_not_its_stand_in():
    item = {"sprite": "trinchera_pipas", "c": 10, "r": 20, "ground": [4, 1], "name": "trinchera"}
    sprites = {"barriles": {"footprint": [1, 1]}}
    stood = V._stood_in(item, sprites)
    assert len(stood) == 4 and all(p["stand_in"] == "trinchera_pipas" and p["ditch"] for p in stood)
    own = V._stood_in(item, dict(sprites, trinchera_pipas={"footprint": [4, 1]}))
    assert own == [{"added": "trinchera", "sprite": "trinchera_pipas", "c": 10, "r": 20, "w": 4, "d": 1}]
    assert V._stood_in(item, {}) == []                            # neither: nothing drawn


def test_the_map_route_serves_the_driven_layer_and_a_new_world_gets_a_new_driver(monkeypatch):
    for mod in ("flask", "PIL", "numpy"):
        pytest.importorskip(mod)
    from flask import Flask
    from c1600.sim.engine import SimEngine
    from c1600.server import spectate
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    old_map = spectate.MAP_NAME
    holder = {"sim": SimEngine(seed=1700)}
    app = Flask(__name__)
    monkeypatch.setattr(spectate, "_driver", None)
    spectate.init(app, lambda: holder["sim"])
    try:
        spectate.use_map("cartagena_real")
        c = app.test_client()
        m = c.get("/api/spectate/map").get_json()
        assert m["year"] == 1586 and isinstance(m["city_wall"], int) and m["wall_runs"][m["city_wall"]] == []
        assert len(m["tiles"]) == m["cols"] * m["rows"] and m["rev"] and m["ground_rev"]
        first = spectate._driver
        holder["sim"] = SimEngine(seed=1700)                      # a world loaded or begun again
        c.get("/api/spectate/map")
        assert spectate._driver is not first and spectate._driver.sim is holder["sim"]
    finally:
        spectate.use_map(old_map)


def test_a_repair_seen_before_a_save_is_still_known_after_the_load(city, sim, out):
    from c1600.sim.engine import SimEngine
    m, world, pl = city
    d, _ = _view(city, sim)
    b = next(t[0] for _, t in sorted(d.ties.items()) if obras.condition_of(t[0]) == "damaged")
    n = next(k for k, (x, _c) in enumerate(sim.burned_1586) if x is b)
    b.condition = "sound"
    d.view(pl, m.plan, world, m.snapshot()["walls"], 0)           # seen repaired ...
    b.condition = "damaged"                                       # ... worn again, then saved and loaded
    path = os.path.join(out, "w.sav")
    sim.save(path)
    sim2 = SimEngine.load(path)
    d2, v = _view(city, sim2)
    b2 = sim2.burned_1586[n][0]
    mine = [i for i, t in d2.ties.items() if t[0] is b2]
    at = {(pl[i]["c"], pl[i]["r"]) for i in mine}
    stages = [p.get("stage", "en_pie") for p in v["placements"] if (p["c"], p["r"]) in at and not p.get("added")]
    assert stages and "chamuscada" not in stages and "descuidada" in stages


def test_a_site_works_only_in_a_turn_its_work_went_forward(city, sim):
    """FX stage 2 (docs/view/FX_PLAN.md): the view's "busy" houses are the en obra houses of a work whose turns_left fell
    since the turn before, i.e. a turn of labour was paid.  A work just opened, or waiting for materials or money,
    is quiet, though obras stamps last_progress when it opens and when materials alone come in."""
    m, world, pl = city
    d, v = _view(city, sim, turn=1)
    assert v["busy"] == []
    b = next(t[0] for _, t in sorted(d.ties.items()) if obras.condition_of(t[0]) == "razed")
    owner = next(a for a in sim.agents if b in getattr(a, "buildings", []))
    w = sim.obras.open(owner, b, "rebuild", "timber", turn=2)
    b.work = w
    w["turns"] = w["turns_left"] = 4
    mine = {(pl[i]["c"], pl[i]["r"]) for i, t in d.ties.items() if t[0] is b}

    def busy_and_obra(turn):
        v = d.view(pl, m.plan, world, m.snapshot()["walls"], turn)
        obra = {(p["c"], p["r"]) for p in v["placements"] if p.get("stage") == "en_obra" and (p["c"], p["r"]) in mine}
        return {(c, r) for c, r, _w, _d in v["busy"]}, obra

    busy, obra = busy_and_obra(2)                      # opened this turn, nothing done: quiet
    assert obra and not busy
    busy, _ = busy_and_obra(3)                         # waiting: turns_left as before
    assert not busy
    w["last_progress"] = 4                             # materials came in, no labour paid: still quiet
    busy, _ = busy_and_obra(4)
    assert not busy
    w["turns_left"] -= 1                               # a turn of work done
    busy, obra = busy_and_obra(5)
    assert busy and busy == obra


def test_the_3d_view_is_told_each_buildings_family_in_every_stage():
    """/api/spectate/stages: the 3D view builds a burnt house, a ruin or a works from the same tables as the stage
    pictures of /spectate, and has a way to build every family named (a rule of the kit, or a burnt house)."""
    for mod in ("flask", "PIL", "numpy"):                    # the server and the art pipeline; CI installs them, a copy without them skips
        pytest.importorskip(mod)
    from flask import Flask
    from c1600.server import spectate
    sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
    import ashes
    app = Flask(__name__)
    app.register_blueprint(spectate.bp)
    t = app.test_client().get("/api/spectate/stages").get_json()
    assert set(t) == {"chamuscada", "en_ruinas", "en_obra"}
    assert t["chamuscada"]["casa_balcon"] == "chamuscada_casa_alta"
    assert t["en_ruinas"]["casa_balcon"] == "ruina_casa_alta"
    assert t["en_obra"]["casa_balcon"] == "obra_casa_alta"
    for family, of in ashes.WORKS_OF.items():                  # the drawn works first, the plain shell only where there is none
        assert all(t["en_obra"][sid] == family for sid in of)
    with open(os.path.join(ROOT, "studio", "voxels.json"), encoding="utf-8") as f:
        vox = json.load(f)
    rules = [pre for r in vox["kinds"]["rules"] if r.get("shape") for pre in r["prefix"]]
    burnt = [pre for k in vox["kit"]["houses"] if k.get("scorched") for pre in k["prefix"]]
    for stage, table in t.items():
        for family in set(table.values()):
            assert any(family.startswith(pre) for pre in (burnt if stage == "chamuscada" else rules)), (stage, family)
