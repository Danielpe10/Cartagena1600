"""Defects the live run of 2026-12-08 showed (xAI, cast of eight, 40 turns, seed 1700, start 1586): a workshop quoted
"4 turns" in stone stood in ruins for 31, waiting for lime behind every other stone work."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from c1600.orders import agent_actions
from c1600.systems import obras

HOUSE = "Obraje de Getsemaní"


@pytest.fixture
def city(monkeypatch):
    """The 1586 city three turns in, the Obraje (its workshop razed) in the cast."""
    from c1600.sim import config
    from c1600.sim.engine import SimEngine
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", os.devnull)
    monkeypatch.setattr(agent_actions, "PERSISTENT_HOUSES", {HOUSE})
    sim = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        agent_actions.expire(sim, sim.turn)
        sim.run_turn()
    return sim


def test_a_rebuilding_quote_says_how_long_the_materials_will_take(city):
    from c1600.sim import config
    p = obras.plan("workshop", "stone")
    assert agent_actions.materials_wait(type("S", (), {"log": city.log[:2]})(), p["materials"]) is None   # too short a log
    wait, good, need, ahead, held, made = agent_actions.materials_wait(city, p["materials"])
    assert wait > p["turns"] and need == p["materials"][good] and ahead > held          # the line is longer than the store
    line = next(l for l in agent_actions.orders_open(city, HOUSE, None)["help"] if '"verb":"REBUILD"' in l)
    assert "stone ~" in line and "but " in line and "open works wait for" in line
    ok, msg = agent_actions.apply(city, HOUSE, "REBUILD workshop stone", city.turn)
    assert ok and "4 vueltas" in msg and "pero de " in msg and "otras obras esperan" in msg, msg
    assert wait <= config.AGENT_WORKS_WAIT_MAX


def test_no_wait_is_named_where_the_makers_hold_enough(city):
    p = obras.plan("workshop", "thatch")
    for a in city.agents:                                   # the sawmills' stores full: more than every work wants
        for b in agent_actions._npc_buildings(a):
            if agent_actions._output_good(b) == "cut_timber":
                a.inventory["cut_timber"] = 5000.0
    assert agent_actions.materials_wait(city, p["materials"])[0] == 0
    assert agent_actions._wait_note(city, p) == ""
    line = next(l for l in agent_actions.orders_open(city, HOUSE, None)["help"] if '"verb":"REBUILD"' in l)
    assert "thatch ~" in line and "but " not in line.split(";")[0]

