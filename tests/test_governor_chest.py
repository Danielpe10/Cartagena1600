"""The Governor's chest: one yardstick for how he spends and how the residencia judges him
(docs/UNITS_AND_TIME.md, row 2). Before, he saved against four turns of tax while the
residencia counted turns of spending, and sat in austerity with a chest it called idle."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import config
import golden
from engine import SimEngine


def test_the_ratchet_sits_inside_the_residencias_band():
    assert config.GOV_RATCHET_INVESTMENT == config.RESIDENCIA_MAX_TURNS_IN_HAND
    assert config.RESIDENCIA_MIN_TURNS_IN_HAND <= config.GOV_RATCHET_AUSTERITY < config.GOV_RATCHET_NORMAL \
        < config.GOV_RATCHET_INVESTMENT


def test_never_in_austerity_with_a_chest_the_residencia_calls_idle():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        modes, idle = [], 0
        for _ in range(48):
            e.run_turn()
            modes.append(e.governor.ratchet_mode)
            in_hand = (e.residencia.standing() or {}).get("turns_of_spending", 0.0)
            if in_hand > config.RESIDENCIA_MAX_TURNS_IN_HAND:
                idle += 1
                assert e.governor.ratchet_mode != "austerity", "turn {}".format(e.turn)
    assert modes.count("austerity") < 24, "austerity was 36 of 48 turns under the old yardstick"
    # Idle turns are not held to a number: they depend on the seed (4 to 12 of 48), and past turn 50
    # his spending caps, not this yardstick, decide the chest (review of 2026-12-04).
    g = e.governor
    assert len(g.spend_history) == config.GOV_TAX_HISTORY_TURNS
    assert g.garrison_spend > 0 and min(g.spend_history) >= g.garrison_spend * 0.5, "the garrison counts as spending"
