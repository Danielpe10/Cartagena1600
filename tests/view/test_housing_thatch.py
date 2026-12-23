# -*- coding: utf-8 -*-
"""Thatch in the 1586 layer follows the families of middle income (Daniel, 2026-12-23): most of the town thatch
outside the stone core, rebuilt in brick and tile from the Plaza Mayor outward as the town's people of middle
income and up grow (studio/maps/cartagena_real.ashes.json, 'housing'; c1600/map/ashes_layer.py, thatch_left and
show; c1600/map/ashes_view.py, Driver.thatch)."""
import json
import math
import os
import types

import pytest

from c1600.map import ashes_layer as L
from c1600.map import ashes_view as V

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HUTS = ("bohio", "rancho")


@pytest.fixture(scope="module")
def city():
    from c1600.map import plan_lots, real_map
    m = real_map.load("cartagena_real")
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        sprites = json.load(f)["sprites"]
    world = L.load("cartagena_real")
    return m, world, plan_lots.place(m, world["lots_plan"], sprites)


def _thatched(city, left):
    m, world, pl = city
    res = L.show(pl, m.plan, world, 1586, turn=1, thatch=left)
    return {it["i"]: it for it in res["items"] if it["kind"] == "house" and it["show"]}


def test_what_is_left_falls_straight_with_the_families_and_in_steps():
    layer = {"housing": {"none_at": 1.5, "step": 0.1}}
    assert L.thatch_left(layer, 1000, 1000) == 1.0
    assert L.thatch_left(layer, 1000, 900) == 1.0                  # fewer than at the start: no more thatch than then
    assert L.thatch_left(layer, 1000, 1250) == 0.5
    assert L.thatch_left(layer, 1000, 1260) == 0.5                 # a small change does not move a house
    assert L.thatch_left(layer, 1000, 2000) == 0.0
    assert L.thatch_left({}, 1000, 1250) is None


def test_most_of_the_town_outside_the_stone_core_starts_in_thatch(city):
    houses = _thatched(city, 1.0)
    core = [it for it in houses.values() if it["area"] == "nucleo de piedra"]
    rest = [it for it in houses.values() if it["area"] != "nucleo de piedra"]
    share = lambda xs: sum(it["sprite"] in HUTS for it in xs) / float(len(xs))
    assert share(core) < 0.1 and share(rest) > 0.75
    assert not any(it["sprite"] in HUTS for it in houses.values() if city[2][it["i"]].get("seat"))   # the families' casonas


def test_the_town_is_rebuilt_from_the_plaza_outward_as_the_families_grow(city):
    m, world, pl = city
    full, half, none = _thatched(city, 1.0), _thatched(city, 0.5), _thatched(city, 0.0)
    huts = lambda h: {i for i, it in h.items() if it["sprite"] in HUTS}
    assert huts(half) < huts(full) and not huts(none)              # a house rebuilt stays rebuilt
    assert abs(len(huts(half)) - len(huts(full)) / 2.0) <= 4        # half the thatch left is half the huts, area by area
    ox, oy = m.plan["offset"]
    cx, cy = world["ashes"]["housing"]["centre"]
    far = lambda ids: sum(math.hypot(pl[i]["c"] - ox - cx, pl[i]["r"] - oy - cy) for i in ids) / max(1, len(ids))
    assert far(huts(full) - huts(half)) < far(huts(half))           # the rebuilt ones are the nearer


def test_the_driver_reads_the_families_from_the_town_and_keeps_their_start_on_the_world():
    layer = {"housing": {"none_at": 1.5, "step": 0.02}}
    town = types.SimpleNamespace(population=8000, strata_fracs={"poor": 0.6, "middle": 0.3, "high": 0.1})
    sim = types.SimpleNamespace(town=town)
    d = V.Driver(sim)
    assert d.thatch(layer) == 1.0 and sim.ashes_middle0 == pytest.approx(3200)
    town.population = 10000                                        # 4000 of middle income and up: a quarter more
    assert d.thatch(layer) == 0.5
    town.strata_fracs = {"poor": 0.5, "middle": 0.35, "high": 0.15}    # promotions count as the families growing
    assert d.thatch(layer) == 0.0
    assert V.Driver(types.SimpleNamespace(town=town)).thatch({}) is None
