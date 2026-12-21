"""The 1586 layer on the real-plan map (ashes_layer.py, studio/maps/cartagena_real.ashes.json; docs/view/MAP_1586.md,
Daniel's decisions D1-D15 of 2026-12-04): what the map shows by year.  The map's tiles are built from the plan when
missing (about 15 s, once)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.map import ashes_layer as L

START = 1586


@pytest.fixture(scope="module")
def city():
    from c1600.map import real_map; from c1600.map import plan_lots
    m = real_map.load("cartagena_real")
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        sprites = json.load(f)["sprites"]
    world = L.load("cartagena_real")
    return m, world, plan_lots.place(m, world["lots_plan"], sprites)


def _show(city, year, turn=None, seed=None):
    m, world, pl = city
    return L.show(pl, m.plan, world, year, turn, seed)


def test_the_layer_is_named_by_the_world_file_and_read_in():
    world = L.load("cartagena_real")
    assert isinstance(world["ashes"], dict) and world["ashes"]["start_year"] == START
    with open(os.path.join(ROOT, "studio", "maps", "cartagena_real.world.json"), encoding="utf-8") as f:
        assert json.load(f)["ashes"] == "cartagena_real.ashes.json"


def test_same_seed_same_map_other_seed_other_burn(city):
    a, b = _show(city, START, 1), _show(city, START, 1)
    assert [(i["show"], i["stage"], i["sprite"]) for i in a["items"]] == [(i["show"], i["stage"], i["sprite"]) for i in b["items"]]
    assert a["added"] == b["added"]
    c = _show(city, START, 1, seed=42)
    assert [i["stage"] for i in a["items"]] != [i["stage"] for i in c["items"]]
    assert L.thirds(c) == L.thirds(a)                    # the thirds hold for any seed


@pytest.mark.parametrize("seed", [None, 1, 42, 1700])
def test_thirds_within_one(city, seed):
    t = L.thirds(_show(city, START, 1, seed))
    n = sum(t.values())
    assert n > 0
    for k in ("razed", "damaged", "standing"):
        assert abs(t[k] - n / 3.0) <= 1, t


def test_razed_third_falls_on_the_stone_core(city):
    m, world, pl = city
    res = _show(city, START, 1)
    places = L._Places(m.plan, world["ashes"])
    core = world["ashes"]["burn"]["stone_core"]
    ox, oy = m.plan["offset"]
    houses = [(it, pl[it["i"]]) for it in res["items"] if it.get("stage0")]
    in_core = [it for it, o in houses if places.within(core, o["c"] + o["w"] / 2 - ox, o["r"] + o["d"] / 2 - oy)]
    edge = [it for it, o in houses if it not in in_core]
    razed = lambda xs: sum(1 for it in xs if it["stage0"] in ("en_ruinas", "solar")) / float(len(xs))
    assert abs(razed(in_core) - core["razed_share"]) < 0.03       # about half razed in the core (D4)
    assert razed(edge) < razed(in_core)
    stone = [it for it in in_core if it["stage0"] in ("en_ruinas", "solar") and it["sprite"] != "bohio"]
    assert stone                                                  # stone houses can be razed (D5)


def test_town_shrinks_to_about_a_quarter_and_grows_back(city):
    t1 = _show(city, START, 1)["counts"]
    assert 0.2 <= t1["houses"] / float(t1["houses_all"]) <= 0.33
    last = t1["houses"]
    for year in (1595, 1600, 1610, 1631, 1660):
        n = _show(city, year)["counts"]["houses"]
        assert n >= last
        last = n
    assert _show(city, 1700)["counts"]["houses"] == t1["houses_all"]


def test_nothing_is_shown_before_its_year(city):
    m, world, pl = city
    nb_sprite, nb_place = L.not_before(world)
    for year in (START, 1595, 1600, 1605, 1609, 1615, 1631, 1650):
        res = _show(city, year)
        for it in res["items"]:
            o = pl[it["i"]]
            if it["show"]:
                assert year >= it["from"]
                assert year >= nb_sprite.get(it["sprite"], 0), (year, it["sprite"])
                assert year >= nb_place.get(o.get("landmark"), 0), (year, o.get("landmark"))
        for a in world["ashes"]["add"]:
            on = any(x["name"] == a["name"] for x in res["added"])
            assert on == (a.get("from", START) <= year < a.get("until", L.NEVER)), (year, a["name"])
    first = _show(city, START, 1)
    gone = {pl[it["i"]].get("landmark") or it["sprite"] for it in first["items"] if not it["show"]}
    assert {"castillo", "hospital_lazaro", "La Trinidad", "Santa Clara", "San Diego", "La Merced",
            "Palacio de la Inquisicion", "Compania de Jesus (San Pedro Claver)"} <= gone


def test_getsemani_holds_only_the_friary_and_the_slaughterhouse_in_1586(city):
    m, world, pl = city
    res = _show(city, START, 1)
    built = [it for it in res["items"] if it["show"] and it["town"] == "getsemani" and it["kind"] != "tree"]
    assert sorted(pl[it["i"]].get("landmark") for it in built) == ["El Matadero", "San Francisco"]
    later = _show(city, 1650)
    assert sum(1 for it in later["items"] if it["show"] and it["town"] == "getsemani" and it["kind"] == "house") > 100


def test_wall_absent_in_1586_timber_1595_to_1608_stone_after(city):
    for year in (START, 1590, 1594):
        res = _show(city, year)
        assert res["wall"] == {"city": "none", "getsemani": "none"}
        assert not any(it["show"] for it in res["items"] if it["kind"] == "wall")
    for year in range(1595, 1609):
        res = _show(city, year)
        assert res["wall"]["city"] == "empalizada" and res["wall"]["getsemani"] == "none"
        assert not any(it["show"] for it in res["items"] if it["kind"] == "wall")   # timber: drawn, no stone art
    res = _show(city, 1609)
    assert res["wall"]["city"] == "cimientos"
    assert any(it["show"] and it["town"] == "city" for it in res["items"] if it["kind"] == "wall")
    assert not any(it["show"] and it["town"] == "getsemani" for it in res["items"] if it["kind"] == "wall")
    assert _show(city, 1631)["wall"]["getsemani"] == "cimientos"


def test_harbour_empty_on_turn_one_and_the_fleet_on_turn_two(city):
    m, world, pl = city
    big = set(world["ashes"]["harbour"]["big_ships"])
    on = lambda res: [it for it in res["items"] if it["show"] and it["sprite"] in big]
    assert on(_show(city, START, 1)) == []
    assert on(_show(city, START, 2))
    assert any(it["show"] and it["kind"] == "ship" for it in _show(city, START, 1)["items"])     # boats stay
    names = [a["name"] for a in _show(city, START, 1)["added"]]
    assert names.count("galley Santiago") + names.count("galley Ocasion") == 2 and "El Boqueron" in names


def test_stand_ins_well_and_warehouse(city):
    m, world, pl = city
    res = _show(city, START, 1)
    by = {pl[it["i"]].get("landmark"): it for it in res["items"] if pl[it["i"]].get("landmark")}
    # LORE_1586.md §15 (Borrego Plá et al. 2010): the Aduana of 1572-75 stands; the Cabildo's houses stand as the plaza set draws them;
    # Santo Domingo was only damaged, its works went on; no fountain or well on the Plaza Mayor
    assert by["Aduana"]["sprite"] == "aduana_real" and by["Aduana"]["show"]
    # the Cabildo's houses: the grand palace and hall on the Plaza Mayor (Daniel 2026-12-07 on the view, over D16)
    assert by["palace"]["sprite"] == "casa_gobierno" and by["Cabildo"]["sprite"] == "cabildo_mayor"
    assert not any(it["show"] and pl[it["i"]]["sprite"] == "fuente_mayor" for it in res["items"])
    assert any(a["sprite"] == "pozo" and a["name"] == "Plaza de los Xagueyes" for a in res["added"])
    # the cathedral: shot open in 1586 and shown so until 1590 (Daniel 2026-12-07; the repairs began in 1587:
    # Isaza Londoño; LORE_1586.md §12), under repair from 1590
    assert by["Catedral"]["stage"] == "en_ruinas" and by["Santo Domingo"]["stage"] == "en_obra"
    y89 = {pl[it["i"]].get("landmark"): it for it in _show(city, 1589)["items"] if pl[it["i"]].get("landmark")}
    assert y89["Catedral"]["stage"] == "en_ruinas"
    y90 = {pl[it["i"]].get("landmark"): it for it in _show(city, 1590)["items"] if pl[it["i"]].get("landmark")}
    assert y90["Catedral"]["stage"] == "en_obra"
    late = {pl[it["i"]].get("landmark"): it for it in _show(city, 1625)["items"] if pl[it["i"]].get("landmark")}
    assert late["Aduana"]["sprite"] == "aduana_real" and late["Aduana"]["show"]


def test_ground_neck_open_ground_and_no_wall(city):
    m, world, pl = city
    ox, oy = m.plan["offset"]
    g86, g1700 = L.ground(m.grid, m.plan, world, START), L.ground(m.grid, m.plan, world, 1700)
    neck = (30 + ox, 278 + oy)                            # inside the La Caleta patch, water on today's plan
    assert m.grid[neck[1]][neck[0]] == L.CODES["WATER"] and g86[neck[1]][neck[0]] == L.CODES["BEACH"]
    count = lambda g, code: sum(row.count(L.CODES[code]) for row in g)
    assert count(g86, "WALL") == 0 and count(g86, "GATE") == 0 and count(g86, "FORT") == 0
    assert count(g1700, "WALL") == count(m.grid, "WALL")
    sc, sr = 215 + ox, 155 + oy                           # Plaza de la Trinidad, Getsemani: open ground in 1586
    assert g86[sr][sc] in (L.CODES["GRASS"], L.CODES["GARDEN"], L.CODES["ROAD"])
    assert m.grid[0] is not g86[0]                        # the map's own grid is not changed


def test_art_tool_reads_the_same_dates():
    sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
    pytest.importorskip("numpy")
    import ashes
    assert ashes.NOT_BEFORE == L.not_before(L.load("cartagena_real"))[0]
    for old in ("boca_puente_obra", "iglesia_jesuitas", "palacio_inquisicion", "castillo"):
        assert old in ashes.NOT_BEFORE
