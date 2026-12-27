"""What a works "can make", in the books of the orders layer (`agent_actions.buildings_table`) and in the gate that
refuses more hands where those already there stood idle (`hands_used`): the sum `produce` uses, with the tools the
house holds and the staple works' extra a hand (Daniel's play of 2026-12: a works holding 4.5 tools made 16 a turn,
read "can make 8", and was judged against 8)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import RECIPES

HOUSE = "Casa Aguirre"


@pytest.fixture(scope="module")
def city():
    from c1600.orders import agent_actions as aa
    sim = SimEngine(seed=1700, verbose=False)
    for _ in range(4):
        sim.run_turn()
    return sim, aa


def _works(sim, house, kind):
    a = next(x for x in sim.agents if x.name == house)
    return a, next(b for b in a.buildings if b.building_type == kind)


def _row(aa, a, b):
    return next(r for r, x in zip(aa.buildings_table(a, [b]), [b]))


def _sound(b, hands):
    b.condition, b.workers, b.production_this_turn = "sound", hands, {}


def test_the_row_counts_the_tools_the_house_holds_and_is_what_the_works_then_makes(city):
    sim, aa = city
    a, b = _works(sim, HOUSE, "workshop")
    good, inp = aa._output_good(b), aa._input_good(b)
    _sound(b, 12)
    a.inventory[inp] = 500.0
    a.inventory["tools"] = 0.0
    bare = _row(aa, a, b)
    a.inventory["tools"] = 4.5                                   # more than TOOLS_SATURATION_QTY after a turn's wear
    row = _row(aa, a, b)
    assert bare["can_make"] > 0 and row["can_make"] == bare["can_make"] * (1 + config.TOOLS_BONUS_MAX)
    per = RECIPES[good]["inputs"][inp]
    assert row["enough_for"] == b.pieces(good, int(500.0 / per), b.tools_bonus(b.hand_batches(good))) > row["can_make"]
    assert float(row["takes"].split()[0]) == pytest.approx(float(bare["takes"].split()[0]) / (1 + config.TOOLS_BONUS_MAX), rel=0.01)
    held = a.inventory["tools"]
    assert a.inventory["tools"] == held                          # asking wears no tool
    b.produce()
    assert b.production_this_turn[good] == row["can_make"]       # the books said what the works made
    assert a.inventory["tools"] < held                           # ...and making it wore them
    # few tools: the bonus in the row is the one left after the turn's wear, as in produce
    _sound(b, 12)
    a.inventory["tools"], a.inventory[inp] = 1.0, 500.0
    row = _row(aa, a, b)
    b.produce()
    assert bare["can_make"] < b.production_this_turn[good] == row["can_make"] < bare["can_make"] * (1 + config.TOOLS_BONUS_MAX)


def test_the_row_counts_the_staple_works_extra_a_hand(city):
    sim, aa = city
    a, b = next((x, y) for x in sim.agents for y in getattr(x, "buildings", []) or []
                if aa._output_good(y) in config.STAPLE_LABOUR_MULT and y.building_type in ("mill", "workshop"))
    good, inp = aa._output_good(b), aa._input_good(b)
    crew = RECIPES[good]["workers"]
    _sound(b, 6 * crew)
    a.inventory[inp], a.inventory["tools"] = 5000.0, 0.0
    row = _row(aa, a, b)
    assert b.hand_batches(good) == int(6 * crew * config.STAPLE_LABOUR_MULT[good]) // crew > 6
    b.produce()
    assert b.production_this_turn[good] == row["can_make"] == b.pieces(good, b.hand_batches(good), 1.0)


def test_a_player_owned_works_is_read_at_the_players_rate(city):
    sim, aa = city
    a, b = _works(sim, HOUSE, "workshop")
    good = aa._output_good(b)
    _sound(b, 12)
    a.inventory["tools"] = 0.0
    npc = _row(aa, a, b)["can_make"]
    b.is_player_owned = True
    try:
        assert _row(aa, a, b)["can_make"] == b.can_make(good) == int(npc * config.PLAYER_PRODUCTIVITY_MULT / config.NPC_PRODUCTIVITY_MULT)
    finally:
        b.is_player_owned = False


def _books(sim, house, hands, made, tools):
    """The last turns' books rewritten: the works' hands and what it made, and the tools in the house's store."""
    turns = int(config.AGENT_HIRE_USE_TURNS)
    for tl, t in zip(sim.log[-turns - 1:], [tools[0]] + list(tools)):
        me = next(x for x in tl["agents"] if x["name"] == house)
        me["inventory"]["tools"] = t
    for tl, m in zip(sim.log[-turns:], made):
        me = next(x for x in tl["agents"] if x["name"] == house)
        for row in me["buildings"]:
            row["workers"], row["production_this_turn"] = hands, ({"clothing": m} if m else {})


def test_the_hands_gate_judges_a_works_by_what_its_tools_let_it_make(city):
    sim, aa = city
    a, b = _works(sim, HOUSE, "workshop")
    good, inp = aa._output_good(b), aa._input_good(b)
    assert good == "clothing"
    _sound(b, 12)
    a.inventory[inp], a.inventory["tools"] = 500.0, 0.0
    a.inventory[good] = 0.0                                      # nothing unsold: the gate on a glut stands aside
    bare = b.can_make(good)
    a.inventory["tools"] = 4.5
    full = b.can_make(good)
    assert full == 2 * bare
    hire = lambda: aa.apply_orders(sim, HOUSE, [{"verb": "HIRE", "n": 2, "where": "workshop"}], sim.turn)[0]
    turns = int(config.AGENT_HIRE_USE_TURNS)
    # with its tools it made all it could: judged in full, more hands pass
    _books(sim, HOUSE, 12, [full] * turns, [4.5] * (turns + 1))
    assert aa.hands_used(sim, HOUSE, b) == (full * turns, full * turns, turns)
    r = hire()
    assert r["applied"], r
    _sound(b, 12)
    b.player_worker_target = None
    aa._overrides.pop((id(b), "workers", ""), None)
    # with its tools it made what bare hands make: half of what it could, and no more hands (before, 8 of 8)
    _books(sim, HOUSE, 12, [bare] * turns, [4.5] * (turns + 1))
    assert aa.hands_used(sim, HOUSE, b) == (bare * turns, full * turns, turns)
    r = hire()
    assert not r["applied"] and r["gate"] == "means" and "últimas {} vueltas".format(turns) in r["message"]
    # the tools came this turn: the turns before are judged by the store they began with, which held none
    _books(sim, HOUSE, 12, [bare] * turns, [0.0] * (turns + 1))
    assert a.inventory["tools"] == 4.5
    assert aa.hands_used(sim, HOUSE, b) == (bare * turns, bare * turns, turns)
    assert hire()["applied"]
