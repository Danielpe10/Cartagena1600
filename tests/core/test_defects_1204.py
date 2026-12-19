"""Three defects Walter's trace of 2026-12-04 found (his crew note on the 1586 input shortage, kept out of git): a mill
with its input on hand but too few hands said "insufficient <input>"; a FIRE could leave one hand where a batch takes
two; stock put in a Bodega never came back out."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT]
import pytest
from c1600.orders import agent_actions
from c1600.sim import config
from c1600.sim.resources import RECIPES


@pytest.fixture(autouse=True)
def no_decisions_log(monkeypatch):
    """Orders applied here would be appended to logs/decisions.jsonl, the file a live run records (QA 2026-12-04, F4)."""
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", os.devnull)


@pytest.fixture
def sim():
    from c1600.sim.engine import SimEngine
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


def test_a_hire_brings_a_whole_crew_where_fewer_would_make_nothing(sim):
    house = _mill_house(sim)
    m = house.mills[0]
    crew = agent_actions._crew(m)
    m.workers = 0
    m.player_worker_target = None
    m.inventory[m.chain.raw] = 500.0                              # input enough: the means gate has no say
    house.inventory[m.chain.raw] = 500.0
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 1 mill", sim.turn)
    assert ok and m.player_worker_target == crew, msg


def test_a_first_crew_is_not_hired_where_the_input_feeds_no_batch(sim):
    """QA 2026-12-04, N1: HIRE 1 put a crew of two in a mill with no cotton, past the means gate (which looked only
    at the hands already there); the next turn the mill stood idle for want of input."""
    house = _mill_house(sim)
    m = house.mills[0]
    m.workers = 0
    m.player_worker_target = None
    house.inventory[m.chain.raw] = 0.0
    for b in list(getattr(house, "farms", None) or []) + list(house.mills):
        b.production_this_turn = {}                                # nothing made upstream this turn either
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 1 mill", sim.turn)
    assert not ok and "primero insumo" in msg and m.player_worker_target is None, msg


def test_a_house_with_two_farms_of_one_crop_keeps_its_stock_and_moves_none(sim):
    """QA 2026-12-04, F2 through the deposit step (N4: the threshold test alone passed with the old per-farm figures):
    with two farms of one crop and the stock at their joint threshold, nothing goes in or out, turn after turn."""
    import copy
    house = next(a for a in sim.agents if getattr(a, "farms", None) and not a.bankrupt)
    raw = house.farms[0].chain.raw
    house.buildings.append(copy.copy(house.farms[0]))              # Casa.farms is rebuilt from buildings (QA N5)
    assert len(house.farms) == 2
    turns = config.BODEGA_DEPOSIT_EXCESS_TURNS                     # the joint figure worked out here, not by the helper
    keep = sum(f.land * f._yield_per_field * turns for f in house.farms if f.chain.raw == raw)   # under test (QA N5)
    assert keep > 2 * config.BODEGA_KEEP_FLOOR_RAW                 # one farm's figure alone would send half away
    assert any(not b.bankrupt and b.capacity_free >= keep for b in sim.bodegas)   # room enough: a deposit could happen
    house.inventory[raw] = keep
    for _ in range(2):
        sim._process_bodega_deposits([house])
        assert house.inventory[raw] == pytest.approx(keep)
        assert sum(b.get_stored(house.id, raw) for b in sim.bodegas) == pytest.approx(0.0)


def test_two_buildings_of_one_good_share_one_threshold():
    from types import SimpleNamespace as NS
    from c1600.sim.engine import SimEngine
    farm = lambda: NS(chain=NS(raw="clay"), land=10, _yield_per_field=2.0)
    house = NS(farms=[farm(), farm()], mills=[])
    t = SimEngine._bodega_thresholds(house, 3)
    assert t == {"clay": 2 * 10 * 2.0 * 3}                          # summed, not one building's figure each
    tiny = NS(farms=[NS(chain=NS(raw="clay"), land=0, _yield_per_field=1.0)], mills=[])
    assert SimEngine._bodega_thresholds(tiny, 3) == {"clay": config.BODEGA_KEEP_FLOOR_RAW}


def test_a_cut_comes_from_a_building_that_keeps_its_crew(sim, monkeypatch):
    """Daniel, 2026-12-04 (MAP_1586 D19): rather than close a one-crew mill, take the cut from another building."""
    house = next((a for a in sim.agents if getattr(a, "mills", None) and getattr(a, "farms", None) and not a.bankrupt), None)
    if house is None:
        pytest.skip("no house with a farm and a mill in this roster")
    m, f = house.mills[0], house.farms[0]
    monkeypatch.setattr(agent_actions, "_crew", lambda b: 3 if b is m else 1)   # a mill whose batch takes three
    m.workers, f.workers = 7, 2                               # the mill has most hands and keeps a crew after a cut
    m.player_worker_target = f.player_worker_target = None
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1", sim.turn)
    assert ok and m.player_worker_target == 6, msg
    m.player_worker_target = f.player_worker_target = None
    m.workers = 3                                             # still most hands, but a cut would close it ...
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1", sim.turn + 1)
    assert ok and f.player_worker_target == 1 and m.player_worker_target is None, msg   # ... so the farm takes it
    m.player_worker_target = f.player_worker_target = None
    f.workers = 1                                             # no building can keep its crew: the largest goes to none
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1", sim.turn + 2)
    assert ok and m.player_worker_target == 0, msg
