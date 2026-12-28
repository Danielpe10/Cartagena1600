"""Defect the live run of 2026-12-08 showed (xAI, cast of eight, 40 turns, seed 1700, start 1586): a workshop quoted
"4 turns" in stone at turn 2 stood in ruins for 30, waiting for lime behind every other stone work."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import re

import pytest
from c1600.orders import agent_actions
from c1600.systems import obras

HOUSE = "Obraje de Getsemaní"


def _city(monkeypatch, turns, thirds=True, house=HOUSE):
    from c1600.sim import config
    from c1600.sim.engine import SimEngine
    monkeypatch.setattr(config, "START_1586_THIRDS", thirds)
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", os.devnull)
    monkeypatch.setattr(agent_actions, "PERSISTENT_HOUSES", {house})     # in the cast: the rules leave its works to it
    sim = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(turns):
        agent_actions.expire(sim, sim.turn)
        sim.run_turn()
    return sim, next(a for a in sim.agents if a.name == house)


def _rebuild_line(sim):
    return next(l for l in agent_actions.orders_open(sim, HOUSE, None)["help"] if '"verb":"REBUILD"' in l)


@pytest.mark.parametrize("turns", [1, 3])
def test_a_rebuilding_quote_names_the_line_for_materials(monkeypatch, turns):
    """Also at turn 1: in the live run 23 of 32 works were ordered on turns 1 and 2 (QA 2026-12-08, finding 2)."""
    city, house = _city(monkeypatch, turns)
    p = obras.plan("workshop", "stone")
    good, need, ahead, held = agent_actions.materials_queue(city, house, p["materials"])
    assert need == p["materials"][good] and ahead > held                       # the line is longer than the makers' store
    from c1600.sim import config
    monkeypatch.setattr(config, "WORKS_QUEUE_ON", False)                        # the switch off: the words of the share
    assert "shared among them" in _rebuild_line(city)
    assert "se reparte entre todas" in agent_actions.preview(city, HOUSE, [{"verb": "REBUILD", "where": "workshop", "material": "stone"}], city.turn)[0]["message"]
    monkeypatch.setattr(config, "WORKS_QUEUE_ON", True)
    line = _rebuild_line(city)
    # how a short material is handed out: by the works' queue (config.WORKS_QUEUE_ON, 2026-12-28); in proportion before
    assert "stone ~" in line and "but {}: other open works want".format(good) in line and "repairs go first, then the smallest ask" in line
    ok, msg = agent_actions.apply(city, HOUSE, "REBUILD workshop stone", city.turn)
    assert ok and "4 vueltas" in msg and "otras obras abiertas piden" in msg and "van primero las reparaciones" in msg, msg
    assert "_" not in msg                                                       # goods by their names, not their codes
    assert agent_actions.last_decision["order"]["queue"]["good"] == good
    assert "vueltas" not in msg.split("pero de")[1]                             # no count of turns is promised


def test_no_line_is_named_in_a_city_that_did_not_burn(monkeypatch):
    """QA 2026-12-08, finding 1: an idle lime kiln is not a missing one; the work was done in 4 turns."""
    city, house = _city(monkeypatch, 4, thirds=False)
    for m in obras.MATERIALS:
        assert agent_actions.materials_queue(city, house, obras.plan("workshop", m)["materials"]) is None
    ok, msg = agent_actions.apply(city, HOUSE, "REBUILD workshop stone", city.turn)
    assert "pero de" not in msg, msg


def test_what_the_house_holds_itself_is_not_waited_for(monkeypatch):
    """QA 2026-12-08, finding 4."""
    city, house = _city(monkeypatch, 3)
    p = obras.plan("workshop", "stone")
    assert agent_actions.materials_queue(city, house, p["materials"]) is not None
    for g, q in p["materials"].items():
        house.inventory[g] = float(q)
    assert agent_actions.materials_queue(city, house, p["materials"]) is None
    assert "but " not in _rebuild_line(city).split("stone ~")[1]


def test_a_line_the_makers_can_fill_from_their_store_is_not_named(monkeypatch):
    city, house = _city(monkeypatch, 3)
    p = obras.plan("workshop", "thatch")
    for a in city.agents:
        if any(agent_actions._output_good(b) == "cut_timber" for b in agent_actions._npc_buildings(a)):
            a.inventory["cut_timber"] = 5000.0
    assert agent_actions.materials_queue(city, house, p["materials"]) is None
    assert "but " not in _rebuild_line(city).split(";")[0]


def test_a_repair_names_the_line_too(monkeypatch):
    name = "Almacén del Barrio"                              # its bodega, in stone, damaged
    city, _ = _city(monkeypatch, 1, house=name)
    # Which buildings 1586 damages, and in what, follows the seed's draws in roster order (stone cisterns, E50, moved
    # the first; the casabe houses, E80 S3, the second): the test builds it in stone and damages it.
    bod = next(b for b in city.bodegas if getattr(getattr(b, "owner", None), "name", None) == name)
    bod.material = "stone"
    bod.condition = "damaged"
    line = next(l for l in agent_actions.orders_open(city, name, None)["help"] if '"verb":"REPAIR"' in l)
    # The material short first depends on the seed's path (piedra before water, teja with it): any one is named.
    assert "to sound ~" in line and re.search(r"but \w+: other open works want", line), line
    ok, msg = agent_actions.apply(city, name, "REPAIR bodega", city.turn)
    assert ok and re.search(r"pero de \w+ otras obras abiertas piden", msg), msg


def test_the_town_reserve_counts_as_on_hand_and_the_house_own_open_works_as_need(monkeypatch):
    """QA re-check 2026-12-08, findings 2 and 3."""
    city, house = _city(monkeypatch, 3)
    p = obras.plan("workshop", "stone")
    good, need, wanted, held = agent_actions.materials_queue(city, house, p["materials"])
    city.town.endowment[good] = city.town.endowment.get(good, 0.0) + 10.0
    assert agent_actions.materials_queue(city, house, {good: p["materials"][good]})[3] == pytest.approx(held + 10.0)
    city.town.endowment[good] += wanted                                         # the reserve covers what the others want
    assert agent_actions.materials_queue(city, house, {good: p["materials"][good]}) is None
    city.town.endowment[good] -= wanted + 10.0
    house.inventory[good] = float(p["materials"][good])                         # enough in its own store for this work...
    assert agent_actions.materials_queue(city, house, {good: p["materials"][good]}) is None
    city.obras.works.append({"_owner": house, "needs": {good: 7.0}})            # ...but an earlier work of its own draws on it
    assert agent_actions.materials_queue(city, house, {good: p["materials"][good]})[1] == pytest.approx(7.0)
