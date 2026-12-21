"""The owner's draw from a house's gain (engine._owner_draws), and losses carried forward
(config.OWNER_DRAW_CARRIES_LOSSES; the study of why houses fail, 2026-12-18)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import golden
from c1600.sim import config
from c1600.sim.engine import SimEngine


@pytest.fixture()
def world():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        yield e


def _house(e):
    return next(a for a in e.agents if type(a).__name__ == "Casa" and not a.bankrupt and a.gold > 500)


def _turn(e, a, gain):
    """One turn in which house `a` gained `gain` (negative: lost); returns what its owner drew."""
    start = {a.id: a.gold}
    a.gold += gain
    before, pending = a.gold, e.ledger.pending["high"]
    e._owner_draws([a], start)
    assert abs((before - a.gold) - (e.ledger.pending["high"] - pending)) < 1e-9     # the draw is paid to the high stratum
    return before - a.gold


def test_without_the_switch_every_winning_turn_is_drawn_and_a_losing_one_gives_nothing_back(world, monkeypatch):
    monkeypatch.setattr(config, "OWNER_DRAW_CARRIES_LOSSES", False)
    a = _house(world)
    a.__dict__.pop("draw_loss_carry", None)                  # the fixture's turn ran with the switch on (E64)
    frac = config.AGENT_PROFIT_HIGH_FRAC
    assert _turn(world, a, -100.0) == 0.0
    assert abs(_turn(world, a, 100.0) - 100.0 * frac) < 1e-9
    assert not hasattr(a, "draw_loss_carry")


def test_with_the_switch_a_loss_is_made_good_before_the_owner_draws(world, monkeypatch):
    monkeypatch.setattr(config, "OWNER_DRAW_CARRIES_LOSSES", True)
    a = _house(world)
    frac = config.AGENT_PROFIT_HIGH_FRAC
    assert _turn(world, a, -100.0) == 0.0 and a.draw_loss_carry == 100.0
    assert _turn(world, a, 60.0) == 0.0 and a.draw_loss_carry == 40.0
    assert abs(_turn(world, a, 100.0) - 60.0 * frac) < 1e-9 and a.draw_loss_carry == 0.0
    assert abs(_turn(world, a, 100.0) - 100.0 * frac) < 1e-9


def test_the_carried_loss_survives_a_save_and_load(world, monkeypatch, tmp_path):
    monkeypatch.setattr(config, "OWNER_DRAW_CARRIES_LOSSES", True)
    a = _house(world)
    _turn(world, a, -75.0)
    p = str(tmp_path / "w.json")
    world.save(p)
    b = next(x for x in SimEngine.load(p).agents if x.name == a.name)
    assert b.draw_loss_carry == 75.0


def test_a_run_with_the_switch_balances_its_money(monkeypatch):
    monkeypatch.setattr(config, "OWNER_DRAW_CARRIES_LOSSES", True)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(12):
            m0 = e.money_stock()
            e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        assert any(getattr(x, "draw_loss_carry", 0.0) > 0 for x in e.agents)
