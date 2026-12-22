"""Defects the live run of 2026-12-07 showed (xAI, cast of eight, 40 turns, seed 1700, start 1586): a cotton mill
that asked for hands in its "workshop" was refused 15 turns running; a house whose only building was a ruin hired
eight times, was told "0 -> 6" each time and never had a hand; and the server's brain was given the text order
alone, so none of the run used typed orders."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
    assert ok and agent_actions._name(m) in msg and "mill" not in msg and m.player_worker_target is not None, msg


def test_a_house_with_two_kinds_is_told_which_it_has(sim):
    import copy
    house = _only(sim, "farm")
    house.buildings.append(copy.copy(_only(sim, "mill").mills[0]))     # a second kind of works, and still no workshop
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 1 workshop", sim.turn)
    own = {agent_actions._name(b) for b in agent_actions._npc_buildings(house)}
    assert not ok and "no tiene workshop" in msg and len(own) == 2 and all(n in msg for n in own), msg      # by their own names


def test_nobody_is_hired_into_a_ruin(sim):
    house = _only(sim, "workshop")
    for b in agent_actions._npc_buildings(house):
        b.condition, b.workers, b.player_worker_target = "razed", 0, None
    for text in ("HIRE 6 workshop", "HIRE 6"):
        ok, msg = agent_actions.apply(sim, house.name, text, sim.turn)
        assert not ok and "en ruinas" in msg and "REBUILD" in msg, msg
    r = agent_actions.apply_order(sim, house.name, {"verb": "HIRE", "n": 6, "where": "workshop"}, sim.turn)
    assert r["lack"] == {"what": "building", "where": "workshop", "work_open": False}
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
    for b in agent_actions._npc_buildings(house):                  # nothing unsold: the sales gate is not what this tests
        house.inventory[agent_actions._output_good(b)] = 0.0
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 2 mill", sim.turn)
    assert ok, msg
    agent_actions.expire(sim, sim.turn)
    sim.run_turn()
    assert int(house.workers) > start


def _server_brain(sim, monkeypatch, **kw):
    from c1600.server import spectate
    from c1600.brain import cerebro_cartagena as c
    b = c.Cerebro(provider="offline", background=False, cast=["Casa Aguirre"], **kw)
    b._wired_by_server = True
    monkeypatch.setattr(spectate, "_get_sim", lambda: sim)
    monkeypatch.setattr(spectate, "_brain", b)
    monkeypatch.setattr(spectate, "_wired_sim", None)
    return spectate, spectate.brain()


def test_each_way_in_waits_for_the_step_and_follows_a_new_game(sim, monkeypatch):
    """QA 2026-12-07: nothing held the step lock claim, nor that a re-wire moves the hooks to the new simulation."""
    import threading
    entered, done = threading.Event(), threading.Event()
    real = agent_actions.orders_open                               # the first thing order_help reads
    monkeypatch.setattr(agent_actions, "orders_open", lambda s, *a, **k: entered.set() or real(s, *a, **k))
    spectate, b = _server_brain(sim, monkeypatch)
    with spectate._step_lock:                                      # a turn is being played
        t = threading.Thread(target=lambda: (b.order_help("Casa Aguirre"), done.set()), daemon=True)
        t.start()
        assert not entered.wait(1.0)                               # the brain's thread has not got in (not a timing of
    assert done.wait(60) and entered.is_set()                      # the whole call: QA re-check 2026-12-07, A)
    monkeypatch.setattr(agent_actions, "orders_open", real)
    from c1600.sim.engine import SimEngine
    other = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
    for _ in range(2):
        other.run_turn()
    seen = []
    real = agent_actions.orders_open
    monkeypatch.setattr(agent_actions, "orders_open", lambda s, *a, **k: seen.append(s) or real(s, *a, **k))
    monkeypatch.setattr(spectate, "_get_sim", lambda: other)
    spectate.brain().order_help("Casa Aguirre")
    assert seen and seen[-1] is other                              # what may be ordered is read from the new game


def test_with_actions_off_the_server_keeps_the_plain_briefing(sim, monkeypatch):
    monkeypatch.setenv("CEREBRO_ACTIONS", "0")
    spectate, b = _server_brain(sim, monkeypatch)
    assert not b.status()["typed_orders"] and not b.on_orders and spectate._wired_sim is None


def test_hands_into_a_ruin_are_not_offered(sim):
    house = _only(sim, "workshop")
    for b in agent_actions._npc_buildings(house):
        b.condition, b.workers = "razed", 0
    open_ = agent_actions.orders_open(sim, house.name)
    assert not any('"verb":"HIRE"' in line for line in open_["help"]), open_["help"]
    for b in agent_actions._npc_buildings(house):
        b.condition = "damaged"
    assert any('"verb":"HIRE"' in line for line in agent_actions.orders_open(sim, house.name)["help"])


def _selling(sim, house, good, a_turn):
    """Make the last turns' log say the house sold `a_turn` of `good` each turn."""
    for tl in sim.log[-int(agent_actions.config.AGENT_HIRE_USE_TURNS):]:
        me = next(a for a in tl["agents"] if a["name"] == house.name)
        me["sold_last_turn"] = {good: a_turn}


def test_no_hands_are_hired_to_make_what_is_not_selling(sim):
    """Live run 2026-12-07 (16:08): a cane estate hired 20 -> 70 hands with 240 cane unsold and 25 selling a turn."""
    from c1600.sim import config
    house = _only(sim, "farm")
    f = house.farms[0]
    good = agent_actions._output_good(f)
    house.inventory[good] = 500.0
    assert agent_actions.unsold_glut(sim, house, house.name, f) is None      # a first stock, no turns played: not judged
    for _ in range(4):
        agent_actions.expire(sim, sim.turn)
        sim.run_turn()
    f.player_worker_target = None
    house.inventory[good] = 240.0
    _selling(sim, house, good, 25.0)
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 4 farm", sim.turn)
    assert not ok and "sin vender" in msg and "primero vender" in msg, msg
    r = agent_actions.apply_order(sim, house.name, {"verb": "HIRE", "n": 4, "where": "farm"}, sim.turn)
    assert not r["applied"] and r["lack"]["what"] == "sales" and r["lack"]["good"] == good and r["lack"]["sold_a_turn"] == 25.0
    assert any("No HIRE for the " + agent_actions._name(f) in line for line in agent_actions.orders_open(sim, house.name)["help"])
    assert not any('"verb":"HIRE"' in line for line in agent_actions.orders_open(sim, house.name)["help"])
    house.inventory[good] = 25.0 * config.AGENT_HIRE_GLUT_TURNS                # at the line, not over it
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 4 farm", sim.turn)
    assert ok, msg
    house.inventory[good] = 240.0
    ok, msg = agent_actions.apply(sim, house.name, "FIRE 2 farm", sim.turn)    # dismissing is never stopped by a glut
    assert ok, msg


def test_a_good_the_house_feeds_to_its_own_works_is_not_a_glut():
    """A house's cotton waits in its store for its own mill: that is feed, and the farm may still hire."""
    from c1600.sim.engine import SimEngine
    sim = SimEngine(seed=1700, verbose=False)
    for _ in range(5):
        sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Compañía de Algodón")
    farm = next(b for b in a.buildings if b.building_type == "farm")
    a.inventory[agent_actions._output_good(farm)] = 10_000.0
    assert agent_actions.unsold_glut(sim, a, a.name, farm) is None
    o = agent_actions.orders_open(sim, a.name, None)
    assert any('"verb":"HIRE"' in l and '"where":"algodonal"' in l for l in o["help"])


def test_a_stock_that_is_not_growing_is_not_a_glut_and_the_forecast_agrees_with_the_gate(sim):
    """QA 2026-12-08: a house was judged on the stock it started with, and the options table (a copy with two turns
    of log) offered a HIRE the gate refused."""
    from c1600.sim import config
    house = _only(sim, "farm")
    f = house.farms[0]
    good = agent_actions._output_good(f)
    for _ in range(4):
        agent_actions.expire(sim, sim.turn)
        sim.run_turn()
    _selling(sim, house, good, 0.0)
    row = next(a for a in sim.log[-config.AGENT_HIRE_USE_TURNS]["agents"] if a["name"] == house.name)
    row["inventory"][good] = 300.0                                             # what the store held three turns ago
    house.inventory[good] = 300.0                                              # the same today, none sold: not piling up
    assert agent_actions.unsold_glut(sim, house, house.name, f) is None
    ok, msg = agent_actions.apply(sim, house.name, "HIRE 4 farm", sim.turn)
    assert ok, msg
    house.inventory[good] = 800.0
    assert agent_actions.unsold_glut(sim, house, house.name, f) is not None
    clone = agent_actions._clone(sim, 1)
    twin = next(a for a in clone.agents if a.name == house.name)
    assert agent_actions.unsold_glut(clone, twin, twin.name, twin.farms[0]) is not None   # the copy keeps enough log to say so
