"""The places on the map (docs/view/SEAT_UI_PLAN.md, stage S3; ruling V21, answer 2): every works a house holds has a
place of its own, kept for the run, in the district its kind belongs to. The view's own: the simulation is not asked."""
import os
import sys
import weakref

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
pytest.importorskip("flask")
import golden                                # noqa: E402
from c1600.server import spectate            # noqa: E402
from c1600.sim.engine import SimEngine       # noqa: E402


class _B:
    def __init__(self, building_type="workshop", chain="textiles"):
        self.building_type, self.chain = building_type, chain


class _H:
    def __init__(self, name, *buildings):
        self.name, self.buildings = name, list(buildings)


class _Sim:
    def __init__(self, *houses):
        self.agents = list(houses)


def _logged(h):
    return {"name": h.name, "id": 1, "archetype": "", "buildings": [{"building_type": b.building_type, "chain": b.chain}
                                                                 for b in h.buildings]}


def _fresh(monkeypatch, homes):
    monkeypatch.setattr(spectate, "_homes", dict(homes))
    monkeypatch.setattr(spectate, "_sites", weakref.WeakKeyDictionary())


def test_the_first_works_stands_at_home_and_each_further_one_on_a_lot_of_its_own(monkeypatch):
    home = spectate._POOLS["town"][0]
    _fresh(monkeypatch, {"Casa Prueba": home})
    h = _H("Casa Prueba", _B("workshop"), _B("mill"), _B("farm", "sugar"), _B("bodega", ""))
    places = spectate._places([_logged(h)], _Sim(h))
    at = [tuple(w["at"]) for w in places[0]["works"]]
    assert at[0] == home and len(set(at)) == 4                       # four works, four places
    assert at[1] in spectate._POOLS["town"] and at[2] in spectate._POOLS["field"] and at[3] in spectate._POOLS["port"]
    assert [w["name"] for w in places[0]["works"]][0] and [w["n"] for w in places[0]["works"]] == [0, 1, 2, 3]
    again = spectate._places([_logged(h)], _Sim(h))                  # kept: the same places at the next look
    assert [tuple(w["at"]) for w in again[0]["works"]] == at
    new = _B("workshop")                                             # a works founded later takes a lot; the others stay
    h.buildings.append(new)
    later = [tuple(w["at"]) for w in spectate._places([_logged(h)], _Sim(h))[0]["works"]]
    assert later[:4] == at and later[4] not in at


def test_a_lot_keeps_clear_of_every_home_and_lot_given_before(monkeypatch):
    pool = spectate._POOLS["town"]
    _fresh(monkeypatch, {"Casa Una": pool[0], "Casa Otra": pool[len(pool) // 2]})
    a, b = _H("Casa Una", _B(), _B(), _B()), _H("Casa Otra", _B(), _B())
    places = spectate._places([_logged(a), _logged(b)], _Sim(a, b))
    spots = [tuple(w["at"]) for h in places for w in h["works"]]
    assert len(set(spots)) == len(spots) == 5
    for i, s in enumerate(spots):
        for t in spots[i + 1:]:
            assert max(abs(s[0] - t[0]), abs(s[1] - t[1])) >= spectate.LOT_GAP


def test_a_house_the_sim_does_not_hold_has_its_works_at_home(monkeypatch):
    home = spectate._POOLS["town"][3]
    _fresh(monkeypatch, {"Casa Prueba": home})
    h = _H("Casa Prueba", _B(), _B())
    places = spectate._places([_logged(h)], None)                    # a recorded run, or a house the log alone knows
    assert [tuple(w["at"]) for w in places[0]["works"]] == [home, home]


def test_in_a_real_world_every_works_has_a_place_of_its_own(monkeypatch):
    _fresh(monkeypatch, {})
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        agents = e.log[-1]["agents"]
        spectate._assign_homes(agents)
        places = spectate._places(agents, e)
    assert len(places) == len(agents)
    spots = [tuple(w["at"]) for h in places for w in h["works"]]
    assert len(spots) == sum(len(a.get("buildings") or []) for a in agents) and len(set(spots)) == len(spots)
    assert all(tuple(h["works"][0]["at"]) == tuple(h["home"]) for h in places if h["works"])


def test_on_the_1586_layer_homes_and_works_are_at_buildings_that_stand(monkeypatch):
    """Daniel, 2026-12-23: at the 1586 start a house and its works take a building the view draws standing, not a
    street tile beside an empty lot. Farms keep their open field."""
    for mod in ("PIL", "numpy"):
        pytest.importorskip(mod)
    from c1600.sim import config
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    _fresh(monkeypatch, {})
    monkeypatch.setattr(spectate, "_driver", None)
    # use_map("standard") does not go back (c16-qa, 2026-12-23): everything use_map sets is put back by monkeypatch
    for k in ("city_map", "_POOLS", "_placements_cache", "MAP_NAME", "VISUAL_SCALE", "BLOCK_MARGIN", "_ASHES_WORLD", "_MARKET_STALLS", "_stand"):
        monkeypatch.setattr(spectate, k, getattr(spectate, k))
    for k in ("_WORLD", "_ZONE_SPRITES", "_plots"):
        monkeypatch.setattr(spectate, k, dict(getattr(spectate, k)))
    try:
        spectate.use_map("cartagena_real")
        monkeypatch.setattr(spectate, "_stand", None)
        monkeypatch.setattr(spectate, "_plots", {})
        with golden.clean_room():
            e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
            monkeypatch.setattr(spectate, "_get_sim", lambda: e)
            e.run_turn()
            agents = e.log[-1]["agents"]
            spectate._assign_homes(agents)
            places = spectate._places(agents, e)
            drawn = {(p["c"], p["r"]): p.get("stage") for p in spectate._ashes_view()["placements"]}
        works = [w for h in places for w in h["works"]]
        built = [w for w in works if spectate._place_class(w["type"], "") != "field"]
        assert built and all(w["plot"] for w in built), [w for w in built if not w["plot"]]
        plots = [tuple(w["plot"]) for w in works if w["plot"]]
        assert len(set(plots)) == len(plots)                                  # no two works share a building
        assert all(p in drawn and drawn[p] != "en_ruinas" for p in plots)     # each one drawn, and not as a ruin
        traders = {a["name"] for a in agents if a.get("agent_type") == "merchant"}
        assert traders and all(h["plot"] for h in places if h["name"] in traders)   # a merchant lives in a house by the quay
        assert len({tuple(h["home"]) for h in places}) == len(places)
        monkeypatch.setattr(config, "START_1586_THIRDS", False)               # the 1600 start keeps the open tiles
        assert spectate._pools() is spectate._POOLS
    finally:
        pass


def test_a_game_continued_finds_every_works_where_it_stood(monkeypatch):
    """c16-qa, 2026-12-23: a lot depends on the order the works were first seen in, so a fresh view of a game played on
    gave some works another lot. The lots are kept on the world, which is what a save keeps."""
    a, b = _H("Casa A", _B(), _B("mill")), _H("Casa B", _B())
    sim = _Sim(a, b)
    homes = {"Casa A": spectate._POOLS["town"][10], "Casa B": spectate._POOLS["town"][60]}
    _fresh(monkeypatch, homes)
    first = spectate._building_sites([_logged(a)], sim)                  # Casa A is seen alone first, and takes its lot
    b.buildings.append(_B("mill"))
    both = spectate._building_sites([_logged(a), _logged(b)], sim)
    assert both["Casa A"] == first["Casa A"] and len(sim.view_lots["lots"]) == 4
    _fresh(monkeypatch, homes)                                           # the server is stopped and started: a fresh view, the same world
    again = spectate._building_sites([_logged(b), _logged(a)], sim)      # ...and it meets the houses in another order
    assert again == both
    c = _B("farm", "sugar")
    a.buildings.append(c)                                                # a works founded after the stop takes a lot no kept one has
    more = spectate._building_sites([_logged(a), _logged(b)], sim)
    assert more["Casa A"][:2] == both["Casa A"] and more["Casa A"][2] not in both["Casa A"] + both["Casa B"]
    sim.view_lots["map"] = "another map"                                 # lots kept for another map are not this map's
    _fresh(monkeypatch, homes)
    assert spectate._building_sites([_logged(b)], sim)["Casa B"][0] == homes["Casa B"]
