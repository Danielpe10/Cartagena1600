"""Three defects Walter's trace of 2026-12-04 found (his crew note on the 1586 input shortage, kept out of git): a mill
with its input on hand but too few hands said "insufficient <input>"; a FIRE could leave one hand where a batch takes
two; stock put in a Bodega never came back out."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cerebro")]
import pytest
import agent_actions
import config
from resources import RECIPES


@pytest.fixture
def sim():
    from engine import SimEngine
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def _mill_house(sim):
    return next(a for a in sim.agents if getattr(a, "mills", None) and not a.bankrupt)


def test_a_mill_short_of_hands_says_so_not_short_of_input(sim):
    house = _mill_house(sim)
    m = house.mills[0]
    rec = RECIPES[m.chain.intermediate]
    crew, per = rec["workers"], rec["inputs"][m.chain.raw]
    if crew < 2:
        pytest.skip("this mill's batch takes one hand")
    m.inventory[m.chain.raw] = per * 3
    m.inventory[m.chain.intermediate] = 0.0
    m.workers = crew - 1
    msg = m.produce()
    assert "needs {} workers for a batch".format(crew) in msg and "insufficient" not in msg
    m.inventory[m.chain.raw] = 0.0                                 # no input at all: the old message, rightly
    assert "insufficient {}".format(m.chain.raw) in m.produce()


def test_a_cut_never_leaves_fewer_hands_than_a_batch_takes(sim):
    house = _mill_house(sim)
    m = house.mills[0]
    crew = agent_actions._crew(m)
    assert crew == RECIPES[m.chain.intermediate]["workers"] and crew >= 2
    m.workers = crew
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1 mill", sim.turn)
    assert ok and m.player_worker_target == 0, msg                # one short of a batch: all go
    m.player_worker_target = None
    m.workers = crew + 1
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1 mill", sim.turn + 1)
    assert ok and m.player_worker_target == crew, msg             # a whole crew left: the cut as asked


def test_bodega_stock_comes_back_when_the_house_runs_low_and_never_churns(sim):
    house = next(a for a in sim.agents if getattr(a, "farms", None) and not a.bankrupt)
    farm = house.farms[0]
    raw = farm.chain.raw
    bod = sim.bodegas[0]
    turns = config.BODEGA_DEPOSIT_EXCESS_TURNS
    threshold = max(4.0, farm.land * farm._yield_per_field * turns)
    house.inventory[raw] = threshold + 50
    assert bod.deposit(house.id, house.name, raw, 50, house.inventory) == pytest.approx(50)
    house.inventory[raw] = 10.0                                    # sold down below the threshold
    sim._process_bodega_withdrawals([house], turns)
    assert house.inventory[raw] == pytest.approx(min(threshold, 60.0))
    left = bod.get_stored(house.id, raw)
    assert left == pytest.approx(60.0 - house.inventory[raw])
    sim._process_bodega_deposits([house])                          # at the threshold: nothing goes back in
    assert bod.get_stored(house.id, raw) == pytest.approx(left)
