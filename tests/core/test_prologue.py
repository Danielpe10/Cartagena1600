# -*- coding: utf-8 -*-
"""The prologue of 1585 and the reset to 1586 (c1600/systems/prologo.py, c1600/sim/prologue.py;
docs/world/PROLOGUE_1585.md step P3, rulings N1, N2, N4, N8, N12)."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."))

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.prologue import Prologue
from c1600.orders import agent_actions
from c1600.systems import cabildo, obras, prologo


@pytest.fixture
def season(monkeypatch):
    """A run that opens with a prologue: the same 1586 start for all is on (rulings N3-N10)."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "START_1586_SAME_FOR_ALL", True)


def _dump(log):
    return json.dumps(log, sort_keys=True, default=str)


def test_a_prologue_needs_the_same_start_for_all(monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "START_1586_SAME_FOR_ALL", False)
    with pytest.raises(ValueError):
        Prologue(seed=1700, verbose=False)


def test_the_prologue_is_the_city_before_the_fire(season):
    p = Prologue(seed=1700, verbose=False)
    assert p.sim.rescate is None
    assert not hasattr(p.sim, "burned_1586")
    for a in p.sim.agents:
        for b in getattr(a, "buildings", None) or []:
            assert obras.condition_of(b) == "sound"
    assert len({round(a.gold) for a in p.sim.agents}) > 1                # houses keep their own cash before the raid


def test_ten_turns_of_half_a_month_from_1_october_1585(season):
    p = Prologue(seed=1700, verbose=False)
    dates = []
    while not p.done:
        dates.append(p.run_turn()["prologue"]["date"])
    assert len(dates) == config.PROLOGUE_TURNS == 10
    assert dates[0] == "1 de octubre de 1585"
    assert dates[6] == "1 de enero de 1586"
    assert dates[-1] == "15 de febrero de 1586"
    with pytest.raises(RuntimeError):
        p.run_turn()                                                     # the raid comes on its date (N2)


def test_the_news_comes_on_its_date(season):
    p = Prologue(seed=1700, verbose=False)
    got = {}
    while not p.done:
        log = p.run_turn()
        got[log["turn"]] = {e["name"]: e["certain"] for e in log["events"] if e.get("kind") == "prologo"}
    assert got[1] == {"SUCESOR": True}
    assert got[4]["RUMOR_VIGO"] is False and got[6]["RUMOR_CABO_VERDE"] is False
    assert got[8]["RUMOR_ESPANOLA"] is False
    assert got[9]["AVISO_SANTO_DOMINGO"] is True and got[9]["ALARDE"] is True
    assert "VISPERA" in got[10]
    assert not any(n.startswith("RUMOR") or n.startswith("AVISO") for t in (2, 3, 5, 7) for n in got[t])


def test_a_rumour_makes_the_households_want_food_that_keeps(season):
    """Q13 (Daniel 2026-12-13): the hoarding is demand the households pay for, not a price shock."""
    p = Prologue(seed=1700, verbose=False)
    town, market = p.sim.town, p.sim.market
    prices = dict(market.last_price)
    log = {"events": []}
    out = prologo.step(p.sim, 9, log)
    mult = config.PROLOGUE_HOARD[9]
    assert town.hoard == {g: mult for g in config.PROLOGUE_STORES}
    assert out["stores"] == town.hoard                                  # the log says what was done: demand
    assert market.last_price == prices                                  # and no price was touched
    assert any(e["name"] == "ACOPIO" for e in log["events"])
    hoarded = town.consumer_demand(market=market)
    town.hoard = {}
    plain = town.consumer_demand(market=market)
    for g in config.PROLOGUE_STORES:
        if plain.get(g, 0.0) > 0:
            assert hoarded[g] == pytest.approx(plain[g] * mult)
    assert all(hoarded[g] == pytest.approx(plain[g]) for g in plain if g not in config.PROLOGUE_STORES)
    town.hoard = dict(out["stores"])                                    # as the news turn left it
    prologo.step(p.sim, 2, {"events": []})                              # a quiet turn clears it: no hoarding
    assert town.hoard == {}


def test_the_prologue_holds_one_election_on_1_january(season):
    """Q11 (Daniel 2026-12-13): one election, at P7. The turn log names it until it is held and no
    election after it; nobody stands for one after it, and STAND is refused."""
    p = Prologue(seed=1700, verbose=False)
    due, said, stood = [], {}, []
    real = p.sim.cabildo.election_due
    p.sim.cabildo.election_due = lambda t: (due.append(t) if real(t) else None) or real(t)
    while not p.done:
        log = p.run_turn()
        said[p.turn] = (log.get("cabildo") or {}).get("next_election")
        stood += [(p.turn, ev["house"]) for ev in (log.get("cabildo") or {}).get("events") or [] if ev.get("kind") == "stood"]
    e = config.PROLOGUE_ELECTION_TURN
    assert sorted(set(due)) == [e]
    assert stood and all(t < e for t, _ in stood)                       # houses stood for P7, and for nothing after
    assert all(said[t] == e for t in range(1, e))                       # the log is written at the turn's end:
    assert all(said[t] is None for t in range(e, prologo.turns() + 1))  # from P7 on, no election to come
    house = p.sim.agents[0].name
    ok, why = agent_actions._cabildo(p.sim, p.sim.agents[0], house, {"verb": "STAND"}, p.turn, None)
    assert not ok and house not in p.sim.cabildo.candidates
    after = p.finish()
    assert after.cabildo.next_election(1) == int(cabildo._cfg("CABILDO_FIRST_ELECTION"))   # Act I: the ordinary calendar


def test_the_slow_clock_is_held(season):
    p = Prologue(seed=1700, verbose=False)
    p.sim.people.ensure(p.sim.agents, 0)
    ages = {(h, i): m["age"] for h, hh in p.sim.people.households.items() for i, m in enumerate(hh["members"])}
    names = set()
    while not p.done:
        names |= {e.get("name") for e in p.run_turn()["events"]}
    assert p.sim.people.year == 0                                        # no year has passed: nobody aged
    assert {(h, i): m["age"] for h, hh in p.sim.people.households.items()
            for i, m in enumerate(hh["members"]) if (h, i) in ages} == ages
    assert "Holy Week" not in names and "Spanish Treasure Fleet" not in names
    assert "GROWTH" not in names


def test_no_yearly_marriages_or_proofs_in_the_prologue(season, monkeypatch):
    """N12: the yearly matches and proofs of rule-driven houses wait for Act I (Tomas, 2026-12-13)."""
    from c1600.orders import agent_actions
    calls = []
    monkeypatch.setattr(agent_actions, "rule_house_probanzas", lambda sim, t: calls.append(("probanza", t)))
    monkeypatch.setattr(agent_actions, "rule_house_marriages", lambda sim, t: calls.append(("boda", t)))
    p = Prologue(seed=1700, verbose=False)
    while not p.done:
        p.run_turn()
    assert calls == []
    sim = SimEngine(seed=1700, verbose=False)                           # a normal world does hold them
    for _ in range(config.TURNS_PER_YEAR):
        sim.run_turn()
    assert ("boda", config.TURNS_PER_YEAR) in calls


def test_a_prologue_world_stops_at_the_eve(season):
    """However it was made, a prologue world runs no turn past P10 (Tomas, 2026-12-13)."""
    sim = SimEngine(seed=1700, scenario="cartagena_1600", prologue=True, verbose=False)
    for _ in range(prologo.turns()):
        sim.run_turn()
    with pytest.raises(RuntimeError):
        sim.run_turn()
    assert sim.turn == prologo.turns()


def test_a_loaded_prologue_can_be_finished(season, tmp_path):
    p = Prologue(seed=1700, verbose=False)
    for _ in range(4):
        p.run_turn()
    path = str(tmp_path / "p.sav")
    p.sim.save(path)
    q = Prologue.adopt(SimEngine.load(path))
    assert q.turn == 4 and not q.done
    while not q.done:
        q.run_turn()
    direct = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    assert _dump(q.finish().run_turn()) == _dump(direct.run_turn())
    with pytest.raises(ValueError):
        Prologue.adopt(direct)                                          # a 1586 world is not a prologue


def test_a_loaded_prologue_keeps_its_roster(season, tmp_path):
    """A prologue built with other engine arguments carries them in its save, so adopt() rebuilds the
    same roster; other arguments are refused, and finish() refuses houses that never lived the prologue."""
    p = Prologue(seed=99, verbose=False, n_merchants=3)
    p.run_turn()
    path = str(tmp_path / "p.sav")
    p.sim.save(path)
    q = Prologue.adopt(SimEngine.load(path))
    assert q.engine_kwargs == {"verbose": False, "n_merchants": 3}
    assert sorted(a.name for a in q.finish().agents) == sorted(a.name for a in p.finish().agents)
    with pytest.raises(ValueError):
        Prologue.adopt(SimEngine.load(path), verbose=False, n_merchants=5)
    bare = SimEngine(seed=99, scenario="cartagena_1600", prologue=True, verbose=False, n_merchants=3)
    with pytest.raises(ValueError):
        Prologue.adopt(bare).finish()                                   # no arguments kept, none given: other houses


def test_no_interest_runs_in_the_prologue(season):
    p = Prologue(seed=1700, verbose=False)
    a, b = p.sim.agents[0], p.sim.agents[1]
    loan = p.sim.politics.lend(0, a.name, b.name, 100.0, 0.05, 50, "house", lender_id=a.id)
    calls = []
    real = p.sim.politics.accrue
    p.sim.politics.accrue = lambda l: calls.append(l) or real(l)
    for _ in range(3):
        p.run_turn()
    assert calls == []
    assert loan["balance"] <= 100.0


def test_a_normal_world_is_not_a_prologue():
    sim = SimEngine(seed=1700, verbose=False)
    assert sim.prologue is False and sim.slow_clock_held is False
    assert "prologue" not in sim.run_turn()


@pytest.mark.parametrize("seed", [1700, 42])
def test_the_reset_is_the_1586_start_seed_for_seed(season, seed):
    """Ruling N1 and N4: after the prologue, the city is the 1586 start, whatever was played."""
    direct = SimEngine(seed=seed, scenario="cartagena_1600", verbose=False)
    want = [_dump(direct.run_turn()) for _ in range(4)]
    p = Prologue(seed=seed, verbose=False)
    while not p.done:
        p.run_turn()
    for a in p.sim.agents:                                               # a prologue played hard: none of it may survive
        a.gold += 5000.0
    after = p.finish()
    assert [_dump(after.run_turn()) for _ in range(4)] == want


def test_the_prologue_may_be_skipped_and_finish_is_idempotent(season):
    p = Prologue(seed=1700, verbose=False)
    p.run_turn()
    after = p.finish()
    assert p.finish() is after
    assert after.prologue is False and after.rescate is not None         # the 1586 start, with its ransom
    assert after.prologue_played == 1
    assert after.lived_through_fire == sorted(a.name for a in after.agents)   # ruling N8: every house remembers
    with pytest.raises(RuntimeError):
        p.run_turn()


def test_a_saved_prologue_is_still_a_prologue(season, tmp_path):
    p = Prologue(seed=1700, verbose=False)
    for _ in range(3):
        p.run_turn()
    path = str(tmp_path / "p.sav")
    p.sim.save(path)
    sim2 = SimEngine.load(path)
    assert sim2.prologue is True and sim2.turn == 3
    assert sim2.run_turn()["prologue"]["date"] == "15 de noviembre de 1585"
