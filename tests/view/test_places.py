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
