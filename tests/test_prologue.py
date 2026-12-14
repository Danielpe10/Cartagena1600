# -*- coding: utf-8 -*-
"""The prologue of 1585 and the reset to 1586 (c1600/systems/prologo.py, c1600/sim/prologue.py;
docs/PROLOGUE_1585.md step P3, rulings N1, N2, N4, N8, N12)."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.prologue import Prologue
from c1600.systems import obras, prologo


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


def test_a_rumour_raises_the_food_that_keeps(season):
    p = Prologue(seed=1700, verbose=False)
    m = p.sim.market
    for g in config.PROLOGUE_STORES:
        m.last_price[g] = 5.0
    log = {"events": []}
    out = prologo.step(p.sim, 9, log)
    for g in config.PROLOGUE_STORES:
        assert m.last_price[g] == pytest.approx(m._clamp_price(g, 5.0 * config.PROLOGUE_PRICE_RISE[9]))
        assert out["stores"][g] == pytest.approx(m.last_price[g], abs=0.01)
    assert any(e["name"] == "ACOPIO" for e in log["events"])
    before = dict(m.last_price)
    prologo.step(p.sim, 2, {"events": []})                              # a quiet turn moves nothing
    assert m.last_price == before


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
