"""Rent is charged (docs/core/UNITS_AND_TIME.md, row 8; ruled 2026-12-04). Before, it was computed
and shown and nobody paid it. One rent a turn for each waged household moves from the poor and
the middle stratum to the high stratum; the city's money stock does not change."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from c1600.sim import config
import golden
from c1600.sim.engine import SimEngine


def _engine():
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def test_rent_moves_from_poor_and_middle_to_high_and_no_money_is_made():
    with golden.clean_room():
        town = _engine().town
        town.strata_gold = {"poor": 300.0, "middle": 100.0, "high": 50.0}
        due = 200 * town.rent_per_turn
        paid = town.charge_rent(200)
        assert abs(paid - due) < 1e-9 and paid > 0
        assert abs(sum(town.strata_gold.values()) - 450.0) < 1e-9
        assert abs(town.strata_gold["high"] - (50.0 + paid)) < 1e-9
        assert abs((300.0 - town.strata_gold["poor"]) - 3 * (100.0 - town.strata_gold["middle"])) < 1e-9


def test_rent_never_empties_a_purse():
    with golden.clean_room():
        town = _engine().town
        town.strata_gold = {"poor": 2.0, "middle": 2.0, "high": 0.0}
        paid = town.charge_rent(10_000)
        assert abs(paid - 4.0 * config.RENT_MAX_SHARE_OF_PURSE) < 1e-9
        assert min(town.strata_gold.values()) >= 0
        town.strata_gold = {"poor": 0.0, "middle": 0.0, "high": 5.0}
        assert town.charge_rent(100) == 0.0 and town.strata_gold["high"] == 5.0


def test_rent_is_paid_every_turn_and_the_books_still_close():
    with golden.clean_room():
        e = _engine()
        for _ in range(12):
            tl = e.run_turn()
            assert tl["town"]["rent_paid"] > 0, "turn {}".format(e.turn)
            assert abs(tl["flows"]["unexplained"]) < 1e-6


def test_a_household_rent_is_about_a_twentieth_of_a_wage():
    """The family budget in the sources allows 5% for rent."""
    assert 0.03 <= config.RENT_BASE / config.WORKER_UPKEEP <= 0.07
