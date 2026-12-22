"""How the households buy at the counter: three tests that lived with the substitution chain
(tests/core/test_substitution.py, gone with the chain in N6, E78) and test what is still live (QA 2026-12-21,
needs-n6-retire round 1, finding 5): a spent offer does not stop the town buying; the staple works' extra hands
(STAPLE_LABOUR_MULT, E37); and what a class buys in place of a need's good sold out (needs.spill) counts as
demand when the market sets prices."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems.market import Market, OrderEntry


def _world():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    seller = next(a for a in e.agents if not a.bankrupt)
    town = e.town
    town.endowment = {}                       # no reserve stock: only the offers below sell
    town.strata_gold = {s: 1e6 for s in town.strata_gold}
    return e, town, seller


def _market(offers):
    m = Market()
    m._demand_ref = {g: BASE_PRICES[g] for g in BASE_PRICES}
    m.sell_orders = [OrderEntry(aid, g, q, p) for aid, g, q, p in offers]
    return m


def test_a_spent_offer_does_not_stop_the_town_buying_from_the_next():
    with golden.clean_room():
        e, town, seller = _world()
        town._last_demand = {"salted_fish": 10.0}
        m = _market([(seller.id, "salted_fish", 20.0, BASE_PRICES["salted_fish"])])
        m.sell_orders.insert(0, OrderEntry(seller.id, "salted_fish", 0.0, 0.5))   # sold out to a processor
        recs, unmet = m._fill_consumer_demand({"salted_fish": 10.0}, {seller.id: seller}, town, 1)
        assert unmet["salted_fish"] == pytest.approx(0.0, abs=1e-9)
        assert sum(r.quantity for r in recs if r.resource == "salted_fish") == pytest.approx(10.0)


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


def test_what_a_class_buys_in_place_of_a_good_sold_out_is_demand_for_the_price(monkeypatch):
    """needs.spill: a class short of a need's good sold out asks another good of the need; the market counts
    that as demand for the other good when it moves prices (Market.clear: _all_demand)."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)            # short staples early on
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        seen = 0
        for _ in range(6):
            e.run_turn()
            m = e.market
            for g, w in (getattr(m, "_subst_want", None) or {}).items():
                if w > 0:
                    seen += 1
                    assert m._all_demand[g] == pytest.approx(e.town._last_demand.get(g, 0.0) + w, abs=1e-6), g
        assert seen > 0
