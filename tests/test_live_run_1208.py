"""Defect the live run of 2026-12-08 showed (xAI, cast of eight, 40 turns, seed 1700, start 1586): a workshop quoted
"4 turns" in stone at turn 2 stood in ruins for 30, waiting for lime behind every other stone work."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
    line = _rebuild_line(city)
    assert "stone ~" in line and "but {}: open works ahead of yours wait for".format(good) in line
    ok, msg = agent_actions.apply(city, HOUSE, "REBUILD workshop stone", city.turn)
    assert ok and "4 vueltas" in msg and "pero de {} otras obras abiertas esperan".format(good) in msg, msg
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
    name = "Almacén del Barrio"                              # its bodega is damaged, in stone
    city, _ = _city(monkeypatch, 1, house=name)
    line = next(l for l in agent_actions.orders_open(city, name, None)["help"] if '"verb":"REPAIR"' in l)
    assert "to sound ~" in line and "but piedra: open works ahead of yours wait for" in line
    ok, msg = agent_actions.apply(city, name, "REPAIR bodega", city.turn)
    assert ok and "pero de piedra otras obras abiertas esperan" in msg, msg
