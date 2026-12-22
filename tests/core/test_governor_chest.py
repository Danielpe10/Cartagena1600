"""The Governor's chest: one yardstick for how he spends and how the residencia judges him
(docs/core/UNITS_AND_TIME.md, row 2). Before, he saved against four turns of tax while the
residencia counted turns of spending, and sat in austerity with a chest it called idle."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from c1600.sim import config
import golden
from c1600.sim.engine import SimEngine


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
    # Austerity turns of 48 under this yardstick, counted in this test's own run (2026-12-17): seed 1700 19 before
    # water, 27 with it. Ten seeds give 16 to 30 with water off (seed 42: 30), so the old bound of < 24 held for one
    # seed only (QA 2026-12-17, F7). 36 under the old yardstick.
    assert modes.count("austerity") <= 30, "austerity was 36 of 48 turns under the old yardstick"
    # Idle turns are not held to a number: they depend on the seed (4 to 12 of 48), and past turn 50
    # his spending caps, not this yardstick, decide the chest (review of 2026-12-04).
    g = e.governor
    assert len(g.spend_history) == config.GOV_TAX_HISTORY_TURNS
    assert g.garrison_spend > 0 and min(g.spend_history) >= g.garrison_spend * 0.5, "the garrison counts as spending"


def test_a_full_chest_is_spent_however_large_the_city():
    """The caps rise with the chest (ruled 2026-12-04). Under fixed caps his works stopped at 290 a
    turn, and from about turn 50 the chest only grew: 16,700 at turn 160, idle on 113 turns of 160."""
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(6):
            e.run_turn()
        g = e.governor
        g.treasury += 20_000.0
        tl = e.run_turn()
        works = (g.guards_spend + g.patrols_spend + g.sanitation_spend + g.housing_spend + g.escolta_real_spend)
        assert works > 1_000, "he spends well past the old ceiling of 290"
        assert g.cap_mult > 2.0
        assert g.guards_spend > config.GOV_GUARDS_MAX and g.guards_effectiveness <= 1.0, \
            "more pay buys more hands, not more effect: a work's effect stops at its base"
        assert abs(tl["flows"]["unexplained"]) < 1e-6


def test_housing_is_paid_only_what_the_build_fund_can_hold():
    """Review of PR 13: with raised caps, 71% of housing pay overflowed the full fund back to the
    chest the same turn while he and the residencia counted it as spent."""
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(6):
            e.run_turn()
        g = e.governor
        g.housing_build_fund = config.GOV_HOUSING_FUND_MAX
        g.treasury += 20_000.0
        e.run_turn()
        assert g.housing_spend <= 1e-9
        assert g.housing_build_fund <= config.GOV_HOUSING_FUND_MAX + 1e-9
        assert g.guards_spend + g.patrols_spend + g.sanitation_spend > 1_000, "housing's share goes to the other works"


def test_the_chest_does_not_pile_up_over_a_long_run():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        idle = 0
        for _ in range(100):
            e.run_turn()
            assert e.governor.housing_build_fund <= config.GOV_HOUSING_FUND_MAX + 1e-9
            if e.turn > 50 and (e.residencia.standing() or {}).get("turns_of_spending", 0.0) \
                    > config.RESIDENCIA_MAX_TURNS_IN_HAND:
                idle += 1
        assert e.governor.treasury < 6_000, "3,400 to 3,650 on three seeds; 6,649 under the fixed caps"
        assert idle < 20, "idle on {} of the last 50 turns (0, 8 and 13 on three seeds)".format(idle)


def test_a_governor_agent_may_order_what_the_rule_may_spend():
    """Ruled 2026-12-04: the agent's limit is raised to the rule's. A full chest raises the caps of
    the rule's works; an agent in the Governor's seat may order up to the same cap (never below
    GOV_ORDER_SPEND_MAX_MULT times full effect), and an ordered housing line meets the building fund
    the rule meets."""
    from c1600.orders import agent_actions as aa
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(4):
            e.run_turn()
        gov = e.governor
        gov.treasury = 100_000.0
        gov.cap_mult = 1.0
        assert aa.apply(e, aa.GOVERNOR, "SPEND patrullas 100000", e.turn)[0]
        assert e.directives.spending_orders["patrols"] == round(config.GOV_PATROLS_MAX * config.GOV_ORDER_SPEND_MAX_MULT, 1)
        gov.cap_mult = 8.0                                     # a chest the rule would spend down
        assert aa.apply(e, aa.GOVERNOR, "SPEND patrullas 100000", e.turn)[0]
        assert e.directives.spending_orders["patrols"] == round(config.GOV_PATROLS_MAX * 8.0, 1)
        assert aa.apply(e, aa.GOVERNOR, "SPEND escolta 100000", e.turn)[0]  # the chest does not raise the escolta
        assert e.directives.spending_orders["escolta"] == round(config.ESCOLTA_REAL_MAX * config.GOV_ORDER_SPEND_MAX_MULT, 1)
        assert aa.apply(e, aa.GOVERNOR, "SPEND vivienda 300", e.turn)[0]
        gov.housing_build_fund = config.GOV_HOUSING_FUND_MAX - 10.0
        log = e.run_turn()
        assert log["governor"]["housing_spend"] <= 10.0 + 1e-9
        assert abs(log["flows"]["unexplained"]) < 1.0
