"""The fleet brings people (ruling E42, Daniel 2026-12-16; docs/PLAN_FLEET_WATER_ABASTO_CENSOS.md §2).

Before, the fleet was a flat 1.8 on everyone's demand for two turns, with no one behind it and no
money to pay for it. Now FLEET_PEOPLE come ashore by class with a stake from abroad, buy as their
class, press on housing, and sail with what they did not spend. Every peso goes through the ledger."""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.sim import config, events
from c1600.sim.engine import SimEngine
from c1600.systems.town import Town


def _town():
    t = Town()
    t.strata_gold = {"poor": 1000.0, "middle": 1000.0, "high": 1000.0}
    return t


def test_the_fleet_lands_its_people_by_class_with_a_stake_in_each_purse():
    t = _town()
    brought = t.fleet_land(2)
    assert round(t.fleet_ashore) == config.FLEET_PEOPLE
    for c, share in config.FLEET_PEOPLE_SHARE.items():
        stake = config.FLEET_PEOPLE * share * config.FLEET_PURSE_PER_HEAD[c] * 2
        assert abs(t.fleet_people[c] - config.FLEET_PEOPLE * share) < 1e-9
        assert abs(t.strata_gold[c] - (1000.0 + stake)) < 1e-9
    assert abs(brought - sum(t.fleet_stake.values())) < 1e-9
    assert t.fleet_land(2) == 0.0                     # already ashore: no second landing


def test_they_are_buyers_but_not_residents():
    t = _town()
    pop, labour = t.population, t.labour_pool
    before = t.consumer_demand()
    t.fleet_land(2)
    after = t.consumer_demand()
    assert t.population == pop and t.labour_pool == labour
    assert t.consumer_population == pop + config.FLEET_PEOPLE
    assert sum(after.values()) > sum(before.values()) * 1.2
    poor_heavy = t.consumer_fracs()["poor"]           # mostly sailors and soldiers
    assert poor_heavy > t.strata_fracs["poor"]


def test_the_shares_of_the_buyers_are_the_residents_when_the_fleet_is_away():
    t = _town()
    assert t.consumer_fracs() is t.strata_fracs
    assert t.consumers("poor") == t.population * t.strata_fracs["poor"]


def test_those_who_sleep_ashore_raise_rents_and_crowding():
    t = _town()
    t.housing_capacity = t.population                 # a full city
    rent, slum = t.rent_per_turn, t.slum_index
    t.fleet_land(2)
    assert t.rent_per_turn > rent
    assert t.slum_index > slum
    assert abs(t.fleet_lodged - config.FLEET_PEOPLE * config.FLEET_LODGED_SHARE) < 1e-9


def test_their_spending_comes_out_of_their_stake_by_headcount_and_they_sail_with_the_rest():
    t = _town()
    t.fleet_land(2)
    stake = dict(t.fleet_stake)
    t.strata_spent_this_turn = {"poor": 300.0, "middle": 0.0, "high": 0.0}
    t.strata_gold["poor"] -= 300.0
    t.fleet_spent()
    share = t.fleet_people["poor"] / t.consumers("poor")
    assert abs(t.fleet_stake["poor"] - (stake["poor"] - 300.0 * share)) < 1e-9
    assert t.fleet_stake["middle"] == stake["middle"]
    gold = sum(t.strata_gold.values())
    left = sum(t.fleet_stake.values())
    taken = t.fleet_sail()
    assert abs(taken - left) < 1e-9
    assert abs(sum(t.strata_gold.values()) - (gold - taken)) < 1e-9
    assert t.fleet_ashore == 0 and sum(t.fleet_stake.values()) == 0
    assert t.fleet_sail() == 0.0


def test_they_never_take_more_than_the_purse_holds():
    t = _town()
    t.fleet_land(2)
    t.strata_gold["high"] = 5.0                       # the class spent their money and its own
    t.fleet_sail()
    assert t.strata_gold["high"] == 0.0


def test_a_world_saved_before_the_fleet_people_opens_their_books_empty():
    t = _town()
    del t.fleet_people, t.fleet_stake
    assert t.fleet_ashore == 0 and t.consumer_fracs() is t.strata_fracs
    assert t.fleet_sail() == 0.0
    t.fleet_spent()
    assert t.snapshot()["fleet_people"] == {"poor": 0, "middle": 0, "high": 0}


def test_a_landing_may_bring_fever_but_not_on_top_of_an_outbreak(monkeypatch):
    rng = random.Random(1)
    monkeypatch.setattr(config, "FLEET_FEVER_CHANCE", 1.0)
    ev = events.fleet_fever(rng, 0.0, [])
    assert ev is not None and ev.name == events.YELLOW_FEVER.name
    assert events.fleet_fever(rng, 0.0, [ev]) is None
    monkeypatch.setattr(config, "FLEET_FEVER_CHANCE", 0.0)
    assert events.fleet_fever(rng, 0.0, []) is None


def test_the_fleet_no_longer_multiplies_everyones_demand():
    assert events.TREASURE_FLEET.demand_mult == 1.0


def test_the_briefing_says_how_many_come():
    line = events.calendar_outlook(1)[0]
    assert "{:,}".format(config.FLEET_PEOPLE) in line and "sail" in line


def test_in_the_city_they_land_stay_two_turns_and_sail_and_no_money_is_made_or_lost():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        ashore, landed, sailed = [], 0.0, 0.0
        for _ in range(12):
            m0 = e.money_stock()
            e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
            landed += e.ledger.turn_out.get("EXTERIOR:fleet people land", 0.0)
            sailed += e.ledger.turn_out.get("EXTERIOR:fleet people sail", 0.0)
            ashore.append(round(e.town.fleet_ashore))
    assert config.FLEET_PEOPLE in ashore, "the fleet should come in its season within three years"
    i = ashore.index(config.FLEET_PEOPLE)
    assert ashore[i:i + 3] == [config.FLEET_PEOPLE, config.FLEET_PEOPLE, 0]
    assert landed > 0 and sailed < 0 and -sailed < landed     # they leave some of their silver behind
