"""A workshop short of hands says so, and the brain notes it (moved from tests/core/test_defects_1204.py: it asks the brain)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT]
import pytest
from c1600.sim.resources import RECIPES


@pytest.fixture
def sim():
    from c1600.sim.engine import SimEngine
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def test_a_workshop_short_of_hands_says_so_and_the_brain_notes_it(sim):
    from c1600.brain import cerebro_cartagena as cerebro
    house = next((a for a in sim.agents if getattr(a, "workshops", None) and not a.bankrupt), None)
    if house is None:
        pytest.skip("no workshop in this roster")
    ws = house.workshops[0]
    rec = RECIPES[ws.chain.finished]
    crew, per = rec["workers"], rec["inputs"][ws.chain.intermediate]
    if crew < 2:
        pytest.skip("this workshop's batch takes one hand")
    ws.inventory[ws.chain.intermediate] = per * 3
    ws.workers = crew - 1
    msg = ws.produce()
    assert "needs {} workers for a batch".format(crew) in msg and "insufficient" not in msg
    assert cerebro.shortage_note([msg]) == "too few hands for a batch"
    assert cerebro.shortage_note(["Mill idle — insufficient clay."]) == "no clay"
    assert cerebro.shortage_note(["Mill: produced 4 cal."]) == ""
