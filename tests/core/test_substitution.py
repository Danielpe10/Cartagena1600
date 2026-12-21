"""Substitution (config.SUBSTITUTES; docs/archive/ECONOMY_REVIEW_2026-12-09.md §4).

Before 2026-12-09 only bread → flour → grain existed and it never moved anything: it looked for a
per-class table in the town's demand, which is {good: qty} (QA note of 2026-12-04). Now households
turn to a substitute on price (the good has become dear against its substitute) and for want of
sellers, the substitute's own buyers are served first, and what the substitute buys counts toward
the good's basket in contentment."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
import pytest
from c1600.systems.market import Market, OrderEntry


@pytest.fixture(autouse=True)
def _old_tables(monkeypatch):
    """The substitution chain runs only with the needs off (config.NEEDS_DEMAND, on since N6, 2026-12-21): with them,
    a need's goods stand in for each other (needs.spill). These tests keep the chain until it goes with the old tables."""
    monkeypatch.setattr(config, "NEEDS_DEMAND", False)


def _world():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    seller = next(a for a in e.agents if not a.bankrupt)
    town = e.town
    town.endowment = {}                       # no reserve stock: only the offers below sell
    town.strata_gold = {s: 1e6 for s in town.strata_gold}
    return e, town, seller


def _market(offers, prices=None):
    m = Market()
    m._demand_ref = {g: BASE_PRICES[g] for g in BASE_PRICES}
    m.last_price.update(prices or {})
    m.sell_orders = [OrderEntry(aid, g, q, p) for aid, g, q, p in offers]
    return m


def test_a_good_dear_against_its_substitute_loses_part_of_its_demand_to_it():
    with golden.clean_room():
        e, town, _s = _world()
        demand = {"bread": 100.0, "flour": 10.0}
        base_b, base_f = BASE_PRICES["bread"], BASE_PRICES["flour"]
        town._apply_food_substitution(demand, {"bread": base_b * 3.5, "flour": base_f * 0.7})
        assert town._subst_spill["bread"] == 100.0 * config.SUBST_SHIFT_MAX   # gap 5: the most that may move
        assert demand["bread"] == 100.0 * (1 - config.SUBST_SHIFT_MAX)

        demand = {"bread": 100.0, "flour": 10.0}
        town._apply_food_substitution(demand, {"bread": base_b * 3.0, "flour": base_f * 3.0})
        assert "bread" not in town._subst_spill and demand["bread"] == 100.0   # both dear: nowhere cheaper to turn


def test_with_no_bread_for_sale_households_bake_their_own_and_it_counts_toward_bread():
    with golden.clean_room():
        e, town, seller = _world()
        town._subst_spill = {}
        town._last_demand = {"bread": 10.0, "flour": 0.0}
        m = _market([(seller.id, "flour", 100.0, BASE_PRICES["flour"])])
        recs, unmet = m._fill_consumer_demand({"bread": 10.0, "flour": 0.0}, {seller.id: seller}, town, 1)
        flour = sum(r.quantity for r in recs if r.resource == "flour")
        units, meets = config.SUBSTITUTES["bread"][1], config.SUBSTITUTES["bread"][2]
        assert abs(flour - 10.0 * config.SUBST_AVAIL_SHARE * units) < 1e-6      # 2 flour a loaf for 8 of 10 loaves
        assert unmet["bread"] == 10.0                                           # bread itself still went unsold
        assert abs(town.substituted["bread"] - 10.0 * config.SUBST_AVAIL_SHARE * meets) < 1e-6


def test_a_substitutes_own_buyers_are_served_first():
    with golden.clean_room():
        e, town, seller = _world()
        town._subst_spill = {}
        # No fresh fish; 20 salted fish, and the town wants 15 salted fish of its own.
        m = _market([(seller.id, "salted_fish", 20.0, BASE_PRICES["salted_fish"])])
        demand = {"fresh_fish": 30.0, "salted_fish": 15.0}
        town._last_demand = dict(demand)
        recs, unmet = m._fill_consumer_demand(demand, {seller.id: seller}, town, 1)
        assert unmet["salted_fish"] == 0.0                     # its own buyers got all 15
        assert abs(town.substituted["fresh_fish"] - 5.0 * config.SUBSTITUTES["fresh_fish"][2]) < 1e-6   # the 5 left


def test_who_turned_away_on_price_and_found_no_substitute_comes_back_and_pays():
    with golden.clean_room():
        e, town, seller = _world()
        base = BASE_PRICES["bread"]
        town._subst_spill = {"bread": 5.0}                     # 5 loaves' worth turned to flour on price
        town._last_demand = {"bread": 5.0}
        m = _market([(seller.id, "bread", 50.0, base * 2)], prices={"bread": base * 2})
        m._demand_ref["bread"] = base * 2
        recs, unmet = m._fill_consumer_demand({"bread": 5.0}, {seller.id: seller}, town, 1)
        bread = sum(r.quantity for r in recs if r.resource == "bread")
        assert abs(bread - 10.0) < 1e-6                         # no flour anywhere: all ten loaves bought as bread
        assert unmet["bread"] == 0.0 and abs(town._last_demand["bread"] - 10.0) < 1e-6


def test_a_substitute_the_era_does_not_have_is_not_bought():
    with golden.clean_room():
        e, town, seller = _world()
        town.allowed_goods = {"bread"}
        demand = {"bread": 100.0}
        town._apply_food_substitution(demand, {"bread": BASE_PRICES["bread"] * 3.5, "flour": 1.0})
        assert town._subst_spill == {} and demand["bread"] == 100.0


def test_substitution_moves_goods_in_a_rule_run(monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        got = {}
        for _ in range(30):
            for g, q in (e.run_turn()["town"].get("substituted") or {}).items():
                got[g] = got.get(g, 0.0) + q
        assert got.get("fresh_fish", 0) > 0 and sum(got.values()) > 50


def test_what_a_substitute_meets_counts_toward_the_good_and_not_toward_the_substitute():
    with golden.clean_room():
        e, town, seller = _world()
        town._subst_spill = {}
        demand = {"bread": 10.0, "flour": 5.0}
        town._last_demand = dict(demand)
        m = _market([(seller.id, "flour", 100.0, BASE_PRICES["flour"])])
        recs, unmet = m._fill_consumer_demand(dict(demand), {seller.id: seller}, town, 1)
        town.update_happiness(unmet)
        with_credit = {s: dict(f) for s, f in town.strata_filled.items()}
        town.substituted, town.class_substituted = {}, {}
        town.update_happiness(unmet)
        for s in with_credit:
            if "bread" in with_credit[s]:
                assert with_credit[s]["bread"] > town.strata_filled[s]["bread"]     # the home-baked bread counts
            if "flour" in with_credit[s]:
                assert with_credit[s]["flour"] == town.strata_filled[s]["flour"]    # and is not counted twice
        assert unmet["flour"] == 0.0 and abs(5.0 - (town._last_demand["flour"] - unmet["flour"])) < 1e-9


def test_households_buying_a_substitute_move_its_price():
    with golden.clean_room():
        e, town, seller = _world()
        town._subst_spill = {}
        town._last_demand = {"bread": 10.0}
        m = _market([(seller.id, "flour", 4.0, BASE_PRICES["flour"])])      # 4 flour for 16 wanted
        m._fill_consumer_demand({"bread": 10.0}, {seller.id: seller}, town, 1)
        assert abs(m._subst_want["flour"] - 16.0) < 1e-6 and abs(m._subst_got["flour"] - 4.0) < 1e-6
        m._all_demand, m._all_filled = {}, {}
        for g, w in m._subst_want.items():
            m._all_demand[g] = w
            m._all_filled[g] = m._subst_got[g]
        before = m.last_price.get("flour", BASE_PRICES["flour"])
        m.last_price["flour"] = before
        m._universal_price_nudge()
        assert m.last_price["flour"] > before                                 # short of flour: dearer


def test_a_spent_offer_does_not_stop_the_town_buying_from_the_next():
    with golden.clean_room():
        e, town, seller = _world()
        town._subst_spill = {}
        town._last_demand = {"salted_fish": 10.0}
        m = _market([(seller.id, "salted_fish", 20.0, BASE_PRICES["salted_fish"])])
        m.sell_orders.insert(0, OrderEntry(seller.id, "salted_fish", 0.0, 0.5))   # sold out to a processor
        recs, unmet = m._fill_consumer_demand({"salted_fish": 10.0}, {seller.id: seller}, town, 1)
        assert unmet["salted_fish"] == 0.0


def test_the_staple_works_make_more_a_hand_and_buy_their_inputs_in_step(monkeypatch):
    def made(mult):
        monkeypatch.setattr(config, "STAPLE_LABOUR_MULT", mult)
        with golden.clean_room():
            e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
            out = 0.0
            for _ in range(15):
                for a in e.run_turn()["agents"]:
                    for b in a.get("buildings", []):
                        out += (b.get("production_this_turn") or {}).get("bread", 0.0)
            return out, e
    out_1, _e = made({})
    out_2, e = made({"bread": 2.0})
    assert out_2 > out_1
    bakery = next(b for a in e.agents for b in a.buildings
                  if str(getattr(b, "building_type", "")) == "workshop"
                  and getattr(getattr(b, "chain", None), "finished", None) == "bread")
    bakery.workers = 20
    for g in ("flour", "bread"):
        bakery.inventory[g] = 0.0
    monkeypatch.setattr(config, "STAPLE_LABOUR_MULT", {})
    want_1 = bakery.desired_purchase("flour")
    monkeypatch.setattr(config, "STAPLE_LABOUR_MULT", {"bread": 2.0})
    want_2 = bakery.desired_purchase("flour")
    assert want_1 > 0 and abs(want_2 - 2 * want_1) < 1e-6          # twice the batches, twice the flour


def test_a_substitutes_own_shortfall_is_not_hidden_by_households_turning_to_it():
    with golden.clean_room():
        e, town, seller = _world()
        town._subst_spill = {}
        demand = {"bread": 10.0, "flour": 5.0}
        town._last_demand = dict(demand)
        m = _market([(seller.id, "flour", 4.0, BASE_PRICES["flour"])])     # 4 flour, 5 wanted for itself
        recs, unmet = m._fill_consumer_demand(dict(demand), {seller.id: seller}, town, 1)
        assert abs(unmet["flour"] - 1.0) < 1e-9                              # its own buyers: 4 of 5
        assert "bread" not in town.substituted                               # nothing left for the bakers at home


def test_with_no_chain_nobody_turns_away_on_price(monkeypatch):
    monkeypatch.setattr(config, "SUBST_DEPTH", 0)
    with golden.clean_room():
        e, town, _s = _world()
        demand = {"bread": 100.0}
        town._apply_food_substitution(demand, {"bread": BASE_PRICES["bread"] * 3.5, "flour": 1.0})
        assert town._subst_spill == {} and demand["bread"] == 100.0


def test_substitutes_after_the_luxuries_when_asked(monkeypatch):
    def bought(after):
        monkeypatch.setattr(config, "SUBST_AFTER_ALL", after)
        with golden.clean_room():
            e, town, seller = _world()
            town._subst_spill = {}
            town.strata_gold = {"poor": 0.0, "middle": 0.0, "high": 250.0}   # the high's purse: the chocolate or the fish
            town._class_frac = {"fresh_fish": {"poor": 0.0, "middle": 0.0, "high": 1.0},
                                "chocolate": {"poor": 0.0, "middle": 0.0, "high": 1.0}}
            demand = {"fresh_fish": 10.0, "salted_fish": 0.0, "chocolate": 5.0}
            town._last_demand = dict(demand)
            m = _market([(seller.id, "salted_fish", 50.0, BASE_PRICES["salted_fish"]),
                         (seller.id, "chocolate", 50.0, BASE_PRICES["chocolate"])])
            recs, _u = m._fill_consumer_demand(demand, {seller.id: seller}, town, 1)
            return {g: sum(r.quantity for r in recs if r.resource == g) for g in ("salted_fish", "chocolate")}
    first, last = bought(False), bought(True)
    assert first["salted_fish"] > 0 and first["chocolate"] < 5.0            # food first, the chocolate short
    assert last["chocolate"] == 5.0 and last["salted_fish"] == 0.0           # the chocolate first, nothing left
