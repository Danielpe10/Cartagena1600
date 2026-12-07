"""Defects the live run of 2026-12-07 showed (xAI, cast of eight, 40 turns, seed 1700, start 1586): a cotton mill
that asked for hands in its "workshop" was refused 15 turns running; a house whose only building was a ruin hired
eight times, was told "0 -> 6" each time and never had a hand; and the server's brain was given the text order
alone, so none of the run used typed orders."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT]
import pytest
from c1600.orders import agent_actions


@pytest.fixture(autouse=True)
def no_decisions_log(monkeypatch):
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", os.devnull)


@pytest.fixture
def sim():
    from c1600.sim.engine import SimEngine
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def _only(sim, kind):
    """A house whose works are of one kind only, with stock in hand so the means gates are not what answers."""
    for a in sim.agents:
        kinds = {str(getattr(b, "building_type", "")) for b in agent_actions._npc_buildings(a)} & set(agent_actions._OUTPUT_ATTR)
        if kinds == {kind} and not a.bankrupt:
            return a
    pytest.skip("no house with only a " + kind)


def test_hands_asked_for_the_wrong_kind_of_works_go_to_the_only_kind_the_house_has(sim):
    house = _only(sim, "mill")
    m = house.mills[0]
    m.workers, m.player_worker_target = max(int(m.workers), agent_actions._crew(m)), None
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1 workshop", sim.turn)
    assert ok and "mill" in msg and m.player_worker_target is not None, msg


def test_a_house_with_two_kinds_is_told_which_it_has(sim):
    import copy
    house = _only(sim, "farm")
    house.buildings.append(copy.copy(_only(sim, "mill").mills[0]))     # a second kind of works, and still no workshop
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1 workshop", sim.turn)
    assert not ok and "no tiene workshop" in msg and "farm" in msg and "mill" in msg, msg


def test_nobody_is_hired_into_a_ruin(sim):
    house = _only(sim, "workshop")
    for b in agent_actions._npc_buildings(house):
        b.condition, b.workers, b.player_worker_target = "razed", 0, None
    for text in ("HIRE 6 workshop", "HIRE 6"):
        ok, msg = agent_actions.apply(sim, house.name, text, sim.turn)
        assert not ok and "en ruinas" in msg and "REBUILD" in msg, msg
    assert all(b.player_worker_target is None for b in agent_actions._npc_buildings(house))


def test_the_servers_brain_is_given_typed_orders(sim, monkeypatch):
    from c1600.server import spectate
    from c1600.brain import cerebro_cartagena as c
    monkeypatch.setattr(spectate, "_get_sim", lambda: sim)
    plaza = c.Cerebro(provider="offline", background=False)
    plaza.on_action = None
    monkeypatch.setattr(spectate, "_brain", plaza)                 # a host's own brain (the seat game's plaza)...
    monkeypatch.setattr(spectate, "_wired_sim", None)
    assert spectate.brain() is plaza and plaza.on_action is None and not plaza.on_orders   # ...is left alone
    own = c.Cerebro(provider="offline", background=False, cast=["Casa Aguirre"])
    own._wired_by_server = True
    monkeypatch.setattr(spectate, "_brain", own)
    b = spectate.brain()
    assert b.status()["typed_orders"] and b.on_preview and b.on_messages
    help_ = b.order_help("Casa Aguirre")
    assert help_["schema"] and help_["open"]                       # what the house may order, from this simulation
    assert any("Buildings:" in line for line in help_["open"]["help"]), help_["open"]["help"]
    from c1600.sim.engine import SimEngine
    other = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
    monkeypatch.setattr(spectate, "_get_sim", lambda: other)        # a new game on the same server
    spectate.brain()
    assert spectate._wired_sim is other


def test_a_cast_houses_hands_move_only_by_its_own_order(sim, monkeypatch):
    """The building's rule hired for a cast house that had given no accepted order: 3 -> 21 hands in 40 turns."""
    house = _only(sim, "mill")
    other = next(a for a in sim.agents if a is not house and not a.bankrupt and agent_actions._npc_buildings(a))
    monkeypatch.setattr(agent_actions, "PERSISTENT_HOUSES", {house.name})
    assert int(house.workers) == 0
    for _ in range(3):                                             # an empty works takes its first crew by the rule
        agent_actions.expire(sim, sim.turn)
        sim.run_turn()
    rule = {a.name: a.workers for a in sim.agents}
    start = int(house.workers)
    assert start > 0
    for _ in range(12):
        agent_actions.expire(sim, sim.turn)
        sim.run_turn()
    assert int(house.workers) == start                              # held: no order was given
    assert all(b.player_worker_target is None for b in agent_actions._npc_buildings(other))   # a rule house is not held
    assert any(a.workers != rule[a.name] for a in sim.agents if a is not house)                # ...and its rule still hires
    m = house.mills[0]
    house.inventory[m.chain.raw] = 500.0
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 2 mill", sim.turn)
    assert ok, msg
    agent_actions.expire(sim, sim.turn)
    sim.run_turn()
    assert int(house.workers) > start
