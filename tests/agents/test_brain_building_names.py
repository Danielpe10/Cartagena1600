"""The brain's account of a building by its whole name (moved from tests/core/test_building_names.py: it asks the brain)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def test_a_reversal_is_counted_in_the_works_named_by_its_whole_name():
    from c1600.brain import behaviour
    o = lambda t, a: {"turn": t, "action": a, "applied": True}
    two = {"rows": [], "orders": [o(1, "HIRE 4 molino de harina"), o(2, "FIRE 2 molino de cacao")]}
    one = {"rows": [], "orders": [o(1, "HIRE 4 molino de harina"), o(2, "FIRE 2 molino de harina")]}
    assert behaviour.score(two)["reversals"] == 0 and behaviour.score(one)["reversals"] == 1
    bare = {"rows": [], "orders": [o(1, "HIRE 4"), o(2, "FIRE 2")]}                 # unnamed orders are one place too
    assert behaviour.score(bare)["reversals"] == 1
