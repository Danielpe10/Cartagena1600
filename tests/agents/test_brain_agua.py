"""What the brain is told about the city's water (moved from tests/core/test_agua.py: it asks the brain)."""
import os
import sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import golden
from c1600.sim.engine import SimEngine
from c1600.systems import agua


@pytest.fixture()
def world():
    with golden.clean_room():
        yield SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


# ---------------------------------------------------------------------------- the briefing
def test_the_briefing_says_how_full_the_cisterns_are_and_when_the_rains_come(world):
    from c1600.brain import cerebro_cartagena as cb
    e = world
    tl = e.run_turn()                                               # season 1: two turns to the rains
    line = " ".join(agua.briefing_line(tl["agua"]))
    assert "cisterns " in line and "rains in 2 turns" in line and "year" in line and "carriers" in line
    assert "Water:" in "\n".join(cb._water_line(cb.build_city_context(tl).get("agua")))
    assert agua.briefing_line(None) == []
