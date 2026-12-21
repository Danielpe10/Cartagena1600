"""Two rulings of 2026-12-04.

E20: contentment is what a class got against its basket. Before, only the shortfall at the counter
was set against the basket, so a good priced out of reach still scored as partly filled (wine at
turn 40: 0 of 5.79 bought, scored 43%; docs/archive/reviews/2026-12/2026-12-03_c16-tracer_smuggle-and-happiness.md).

E18: interest is simple, on the principal still owed. Before, a house that paid nothing owed
interest on its interest (docs/archive/reviews/2026-12/2026-12-04_c16-bridge_debt-against-weekly-income.md)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.systems import politics
from c1600.sim.engine import SimEngine


def _town():
    """The town after one turn, with the classes' own purchases cleared: these tests hold E20's
    pooled reckoning, which update_happiness still uses when no class bought for itself
    (config.CLASS_PURSES off). With the classes' purses on, a class is content by what it got
    (E39; tests/core/test_class_purses.py)."""
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    e.town.class_bought, e.town.class_substituted = {}, {}
    return e.town


def test_a_good_nobody_bought_fills_nothing_and_a_good_bought_in_full_fills_the_basket():
    with golden.clean_room():
        town = _town()
        goods = sorted({g for gs in town.strata_goods().values() for g in gs
                        if town.allowed_goods is None or g in town.allowed_goods})
        half = len(goods) // 2
        unsold, sold = goods[:half], goods[half:]
        # Priced out: one unit asked of each unsold good, far under the basket, and none got.
        town._last_demand = {g: (1.0 if g in unsold else 1e6) for g in goods}
        town.update_happiness({g: 1.0 for g in unsold})
        for stratum, filled in town.strata_filled.items():
            for g, q in filled.items():
                if g in unsold:
                    assert q == 0.0, (stratum, g)
                else:
                    assert abs(q - town.strata_demand[stratum][g]) < 0.02, (stratum, g)


def test_what_was_bought_is_shared_among_the_classes_by_their_baskets():
    with golden.clean_room():
        town = _town()
        shared = [g for g in town.strata_goods()["poor"] if g in town.strata_goods()["middle"]
                  and (town.allowed_goods is None or g in town.allowed_goods)]
        assert shared
        g = shared[0]
        town._last_demand = {g: 100.0}
        town.update_happiness({g: 60.0})                               # 40 bought
        baskets = sum(town.strata_demand[s].get(g, 0.0) for s in town.strata_demand)
        got = sum(town.strata_filled[s].get(g, 0.0) for s in town.strata_filled)
        assert abs(got - min(40.0, baskets)) < 0.05
        fills = {s: town.strata_filled[s][g] / town.strata_demand[s][g]
                 for s in town.strata_demand if town.strata_demand[s].get(g)}
        assert max(fills.values()) - min(fills.values()) < 0.01        # every class gets the same share


def test_interest_is_simple_and_paid_before_principal():
    book = politics.PoliticsBook()
    loan = book.lend(1, "A", "B", 100.0, 0.02, None, "rule")
    for _ in range(10):
        book.accrue(loan)
    assert loan["balance"] == 120.0                                  # compounded it would be 121.90
    book.pay(loan, 30.0, 11)                                         # 20 of interest, then 10 of principal
    assert loan["principal_left"] == 90.0 and loan["balance"] == 90.0
    assert book.accrue(loan) == 1.8


def test_a_loan_from_an_older_save_takes_its_principal_from_the_balance():
    book = politics.PoliticsBook()
    loan = book.lend(1, "A", "B", 100.0, 0.02, None, "rule")
    del loan["principal_left"]
    loan["balance"] = 130.0                                          # 30 of interest unpaid
    assert book.accrue(loan) == 2.0
    loan2 = book.lend(1, "A", "B", 100.0, 0.02, None, "rule")
    del loan2["principal_left"]
    loan2["balance"] = 50.0                                          # half repaid
    assert book.accrue(loan2) == 1.0


def test_a_town_that_gets_its_base_demand_of_every_good_is_fully_content():
    """The basket rows are scaled to the town's base demand (ruled 2026-12-04). Before, they summed to
    more (bread 67 against 40), so a good bought in full could not score full."""
    from c1600.sim import config
    with golden.clean_room():
        town = _town()
        scale = town.population / config.DEMAND_SCALE_POP
        goods = {g for gs in town.strata_goods().values() for g in gs
                 if town.allowed_goods is None or g in town.allowed_goods}
        town._last_demand = {g: getattr(config, "BASE_{}_DEMAND".format(g.upper())) * scale + 0.05 for g in goods}
        town.update_happiness({})
        for stratum, filled in town.strata_filled.items():
            for g, q in filled.items():
                assert abs(q - town.strata_demand[stratum][g]) < 0.02, (stratum, g)
        for g in goods:
            want = getattr(config, "BASE_{}_DEMAND".format(g.upper())) * scale
            got = sum(town.strata_demand[s].get(g, 0.0) for s in town.strata_demand)
            assert abs(got - want) < 0.05, g


def test_a_loan_from_an_older_save_below_its_principal_does_not_creep_back_up():
    book = politics.PoliticsBook()
    loan = book.lend(1, "A", "B", 100.0, 0.02, None, "rule")
    del loan["principal_left"]
    loan["balance"] = 50.0
    total = sum(book.accrue(loan) for _ in range(10))
    assert abs(total - 10.0) < 1e-9 and loan["principal_left"] == 50.0
