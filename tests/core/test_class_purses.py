"""Each class buys from its own purse (ruling E39, Daniel 2026-12-09; docs/archive/ECONOMY_REVIEW_2026-12-09.md §9).

Before, the town's demand was bought from one pooled purse and the bill drawn from the three
classes by what each held, so the poor paid part of the chocolate, and contentment shared what
the town bought among the classes by their baskets. Now each class buys its own part of each good
with its own gold, and a class's contentment is what it bought (and what its substitutes met)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems.market import Market, OrderEntry


def _world(gold):
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    seller = next(a for a in e.agents if not a.bankrupt)
    town = e.town
    town.endowment = {}
    town.strata_gold = dict(gold)
    town._subst_spill = {}
    return e, town, seller


def _clear(town, seller, demand, offers):
    m = Market()
    m._demand_ref = {g: BASE_PRICES[g] for g in BASE_PRICES}
    m.sell_orders = [OrderEntry(seller.id, g, q, p) for g, q, p in offers]
    town._last_demand = dict(demand)
    return m._fill_consumer_demand(dict(demand), {seller.id: seller}, town, 1)


def test_a_class_with_an_empty_purse_buys_nothing_and_the_others_buy_their_part():
    with golden.clean_room():
        e, town, seller = _world({"poor": 0.0, "middle": 1e6, "high": 1e6})
        town._class_frac = {"bread": {"poor": 0.6, "middle": 0.3, "high": 0.1}}
        recs, unmet = _clear(town, seller, {"bread": 10.0}, [("bread", 100.0, BASE_PRICES["bread"])])
        assert abs(town.class_bought["middle"]["bread"] - 3.0) < 1e-9
        assert abs(town.class_bought["high"]["bread"] - 1.0) < 1e-9
        assert town.class_bought["poor"].get("bread", 0.0) == 0.0
        assert abs(unmet["bread"] - 6.0) < 1e-9
        assert town.strata_spent_this_turn["poor"] == 0.0


def test_the_poor_do_not_pay_for_the_chocolate():
    with golden.clean_room():
        e, town, seller = _world({"poor": 1000.0, "middle": 1000.0, "high": 1000.0})
        town._class_frac = {"chocolate": {"poor": 0.0, "middle": 0.0, "high": 1.0}}
        _clear(town, seller, {"chocolate": 5.0}, [("chocolate", 50.0, BASE_PRICES["chocolate"])])
        assert town.strata_spent_this_turn["poor"] == 0.0 and town.strata_gold["poor"] == 1000.0
        assert abs(town.strata_spent_this_turn["high"] - 5.0 * BASE_PRICES["chocolate"]) < 1e-6


def test_a_short_offer_is_shared_by_what_each_class_wants_within_its_purse():
    with golden.clean_room():
        price = BASE_PRICES["bread"]
        e, town, seller = _world({"poor": 3.0 * price, "middle": 1e6, "high": 1e6})
        town._class_frac = {"bread": {"poor": 0.6, "middle": 0.3, "high": 0.1}}
        _clear(town, seller, {"bread": 10.0}, [("bread", 8.0, price)])
        got = town.class_bought
        assert abs(got["poor"]["bread"] - 3.0) < 1e-9               # all its purse buys, not its 4.8 share of 8
        assert abs(got["middle"]["bread"] - 3.0) < 1e-9 and abs(got["high"]["bread"] - 1.0) < 1e-9   # their whole part
        assert abs(sum(c.get("bread", 0.0) for c in got.values()) - 7.0) < 1e-9    # one loaf left unsold


def test_contentment_is_what_each_class_got():
    with golden.clean_room():
        e, town, seller = _world({"poor": 0.0, "middle": 1e6, "high": 1e6})
        shares = town.class_shares()
        town._class_frac = {"bread": shares["bread"]}
        recs, unmet = _clear(town, seller, {"bread": 50.0}, [("bread", 500.0, BASE_PRICES["bread"])])
        town.update_happiness(unmet)
        assert town.strata_filled["poor"]["bread"] == 0.0
        assert town.strata_filled["middle"]["bread"] > 0.0


def test_money_balances_and_every_class_spends_from_its_own_purse_in_a_rule_run(monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    with golden.clean_room():
        e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
        for _ in range(25):
            log = e.run_turn()
            assert abs(log["flows"]["unexplained"]) < 1.0
            assert all(e.town.strata_gold[c] >= -1e-6 for c in e.town.strata_gold)
        assert all(v > 0 for v in log["town"]["strata_spent"].values())


def test_a_class_in_debt_buys_nothing_and_is_refunded_nothing():
    with golden.clean_room():
        e, town, seller = _world({"poor": -500.0, "middle": 1e6, "high": 1e6})
        town._class_frac = {"bread": {"poor": 0.6, "middle": 0.3, "high": 0.1}}
        _clear(town, seller, {"bread": 10.0}, [("bread", 100.0, BASE_PRICES["bread"])])
        assert town.strata_gold["poor"] == -500.0 and town.strata_spent_this_turn["poor"] == 0.0


def test_turning_away_on_price_is_each_class_s_own(monkeypatch):
    monkeypatch.setattr(config, "NEEDS_DEMAND", False)          # the substitution chain runs with the old tables only (N6)
    with golden.clean_room():
        e, town, seller = _world({"poor": 1e6, "middle": 0.0, "high": 1e6})
        town._class_frac = {"bread": {"poor": 0.5, "middle": 0.5, "high": 0.0}}
        town._subst_spill = {"bread": 5.0}                      # 2.5 loaves' worth each for the poor and the middle
        _clear(town, seller, {"bread": 0.0}, [("flour", 100.0, BASE_PRICES["flour"])])
        meets = config.SUBSTITUTES["bread"][2]
        assert abs(town.class_substituted["poor"].get("bread", 0.0) - 2.5 * meets) < 1e-9   # the poor bake their own part
        assert town.class_substituted["middle"].get("bread", 0.0) == 0.0                   # the middle, with no gold, cannot


def test_a_class_s_share_follows_its_headcount():
    with golden.clean_room():
        e, town, _s = _world({"poor": 0.0, "middle": 0.0, "high": 0.0})
        town.strata_fracs = {"poor": 0.60, "middle": 0.30, "high": 0.10}
        before = town.class_shares()["bread"]["middle"]
        town.strata_fracs = {"poor": 0.30, "middle": 0.60, "high": 0.10}
        assert town.class_shares()["bread"]["middle"] > before


def test_what_a_class_buys_for_its_own_kitchen_is_its_own():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        # Grain bought to grind at home is the poor's (STRATA_DIRECT_DEMAND), so their part of the
        # town's grain is larger than their row of the basket alone would give.
        assert e.town._class_frac["grain"]["poor"] > e.town.class_shares()["grain"]["poor"]


def test_the_pooled_purse_when_class_purses_are_off(monkeypatch):
    monkeypatch.setattr(config, "CLASS_PURSES", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            log = e.run_turn()
            assert abs(log["flows"]["unexplained"]) < 1.0
        assert e.town.class_bought == {}                         # contentment by the pooled reckoning (E20)
        spent = log["town"]["strata_spent"]
        assert all(v > 0 for v in spent.values())                # every class pays its share of one bill
