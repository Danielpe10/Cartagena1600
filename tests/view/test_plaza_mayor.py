# -*- coding: utf-8 -*-
"""The Plaza Mayor as Daniel recomposed it on 2026-12-23, from a look at the 3D view: the cabildo across the square
from the governor's house and facing it; the market's stalls taken off the square to the Plaza de la Aduana; big
houses round the square, the seats of the most important houses (studio/maps/cartagena_real.world.json, plaza_set;
c1600/server/spectate.py, _assign_seats)."""
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STALLS = ("puesto_", "sacos", "barriles", "cajas", "fardos")


@pytest.fixture(scope="module")
def city():
    from c1600.map import ashes_layer, plan_lots, real_map
    m = real_map.load("cartagena_real")
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        sprites = json.load(f)["sprites"]
    world = ashes_layer.load("cartagena_real")
    return m, world, plan_lots.place(m, world["lots_plan"], sprites)


def _square(m, name):
    c, r, w, h = m.plan["city"]["plazas"][name]
    ox, oy = m.plan["offset"]
    return c + ox, r + oy, w, h


def _on(p, box):
    c, r, w, h = box
    return c <= p["c"] < c + w and r <= p["r"] < r + h


def test_the_cabildo_faces_the_governor_across_the_square(city):
    m, _w, pl = city
    palace = next(p for p in pl if p.get("landmark") == "palace")
    cabildo = next(p for p in pl if p.get("landmark") == "Cabildo")
    c, r, w, h = _square(m, "Plaza Mayor")
    assert palace["r"] + palace["d"] <= r                         # the palace on the north side...
    assert cabildo["r"] >= r + h and cabildo.get("face") == "n"   # ...the cabildo on the south side, its front to the square
    assert cabildo["c"] < palace["c"] + palace["w"] and palace["c"] < cabildo["c"] + cabildo["w"]   # across from it


def test_no_market_on_the_plaza_mayor_and_one_on_the_aduana(city):
    m, _w, pl = city
    mayor, aduana = _square(m, "Plaza Mayor"), _square(m, "Plaza de la Aduana")
    stalls = [p for p in pl if p["sprite"].startswith(STALLS)]
    assert not [p for p in stalls if _on(p, mayor)]
    assert len([p for p in stalls if _on(p, aduana) and p["sprite"].startswith("puesto_")]) >= 12
    assert any(p["sprite"] == "ceiba" and _on(p, mayor) for p in pl)   # the ceiba stays


def test_the_square_is_ringed_by_seats_facing_it(city):
    m, _w, pl = city
    c, r, w, h = _square(m, "Plaza Mayor")
    seats = sorted((p for p in pl if p.get("seat")), key=lambda p: p["seat"])
    assert [p["seat"] for p in seats] == list(range(1, len(seats) + 1)) and len(seats) >= 8
    sides = set()
    for p in seats:
        face = p.get("face")
        if p["r"] + p["d"] <= r:
            sides.add("north"); assert face is None               # the camera's side: no turn
        elif p["c"] >= c + w:
            sides.add("east"); assert face == "w"
        elif p["r"] >= r + h:
            sides.add("south"); assert face == "n"
    assert sides == {"north", "east", "south"}                    # the west side is the cathedral's and the arcade's


def test_the_seats_are_spared_by_the_fire_of_1586(city):
    m, world, pl = city
    ox, oy = m.plan["offset"]
    spared = world["ashes"]["burn"]["spared"]
    for p in (p for p in pl if p.get("seat") or p.get("landmark") == "Cabildo"):
        pc, pr = p["c"] - ox + p["w"] / 2.0, p["r"] - oy + p["d"] / 2.0
        assert any(b <= pc < b + bw and q <= pr < q + bh for b, q, bw, bh in (s["box"] for s in spared)), p


def test_the_richest_houses_live_in_the_seats(monkeypatch):
    pytest.importorskip("flask")
    from c1600.server import spectate
    seats = [{"sprite": "casona", "c": 10, "r": 5, "w": 4, "d": 3, "seat": 1},
             {"sprite": "casona", "c": 20, "r": 9, "w": 3, "d": 4, "seat": 2, "face": "w"},
             {"sprite": "casona", "c": 30, "r": 20, "w": 4, "d": 3, "seat": 3, "face": "n"}]
    monkeypatch.setattr(spectate, "_placements", lambda: seats)
    monkeypatch.setattr(spectate, "_homes", {"Rica": (1, 1), "Pobre": (2, 2), "Quebrada": (3, 3), "Media": (4, 4)})
    monkeypatch.setattr(spectate, "_seats", {})
    monkeypatch.setattr(spectate, "_seats_given", False)
    agents = [{"name": "Pobre", "gold": 10}, {"name": "Rica", "gold": 900}, {"name": "Media", "gold": 300},
              {"name": "Quebrada", "gold": 5000, "bankrupt": True}]
    spectate._assign_seats(agents)
    assert spectate._seats == {"Rica": (12, 8), "Media": (19, 11), "Pobre": (32, 19)}   # each at the street before its front
    assert spectate._home_of("Rica") == (12, 8) and spectate._home_of("Quebrada") == (3, 3)
    agents[0]["gold"] = 10 ** 6                                   # seats are given once a run, not every turn
    spectate._assign_seats(agents + [{"name": "Nueva", "gold": 10 ** 7}])
    assert spectate._seats["Rica"] == (12, 8) and "Nueva" not in spectate._seats
    errands = spectate._errands({"turn": 3, "agents": [{"name": "Rica"}]})
    assert errands["Rica"][1] == (12, 8)                          # the head works from the seat; the works keep their site (_homes)
