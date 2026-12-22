"""The fleet brings people (ruling E42, Daniel 2026-12-16; docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §2).

Before, the fleet was a flat 1.8 on everyone's demand for two turns, with no one behind it and no
money to pay for it. Now FLEET_PEOPLE come ashore by class with a stake from abroad, buy as their
class, press on housing, and sail with what they did not spend. Every peso goes through the ledger."""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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


# ── Promotion reads money per head (Daniel, 2026-12-16) ──────────────────────────────────────
# A pool read whole made a class that shrank by promotion look ever richer, and promoted it again
# (ECONOMY_JOURNAL.md, 2026-12-16). Now it is the residents' money per head against the cap's money
# per head at the town's usual size, and the promoted take their share of the money with them.
import copy


def _promotion_town(population, middle_gold, stake=0.0):
    t = Town(population=population)
    t.strata_gold = {"poor": 100.0, "middle": middle_gold, "high": 100.0}
    t.fleet_stake["middle"] = stake
    t._strata_at_cap_turns = {"poor": 0, "middle": config.STRATA_PROMOTE_STREAK - 1, "high": 0}
    return t


def _turn_end(t, monkeypatch, promote=True):
    monkeypatch.setattr(config, "STRATA_PROMOTE_FULLNESS", 0.90 if promote else 99.0)
    t.allocate_strata_income(employed=0, paid={"poor": 0.0, "middle": 0.0, "high": 0.0})
    return t


def test_a_class_rich_per_head_is_promoted_and_takes_its_money_with_it(monkeypatch):
    mark = config.STRATA_SAVINGS_CAP_MIDDLE / (config.STRATA_MIDDLE_SHARE * config.DEMAND_SCALE_POP)
    t = _promotion_town(8000, 8000 * config.STRATA_MIDDLE_SHARE * mark * 1.2)
    twin = _turn_end(copy.deepcopy(t), monkeypatch, promote=False)
    t = _turn_end(t, monkeypatch)
    assert t.strata_fracs["middle"] < twin.strata_fracs["middle"]
    moved = twin.strata_gold["middle"] * config.STRATA_PROMOTE_RATE
    assert abs((twin.strata_gold["middle"] - t.strata_gold["middle"]) - moved) < 1e-6
    assert abs((t.strata_gold["high"] - twin.strata_gold["high"]) - moved) < 1e-6
    assert abs(sum(t.strata_gold.values()) - sum(twin.strata_gold.values())) < 1e-6


def test_a_full_pool_spread_over_many_people_is_not_promoted(monkeypatch):
    # 12,000 is past 90% of the middle's cap of 10,000 (the old rule promoted), but over 9,000 middle people
    t = _promotion_town(30000, 12000.0)
    for _ in range(config.STRATA_PROMOTE_STREAK + 2):
        _turn_end(t, monkeypatch)
    assert t.strata_fracs["middle"] == config.STRATA_MIDDLE_SHARE


def test_the_fleets_stake_does_not_count_toward_promotion(monkeypatch):
    mark = config.STRATA_SAVINGS_CAP_MIDDLE / (config.STRATA_MIDDLE_SHARE * config.DEMAND_SCALE_POP)
    own = 8000 * config.STRATA_MIDDLE_SHARE * mark * 0.5             # the residents' money: half the mark
    t = _promotion_town(8000, own + 10000.0, stake=10000.0)
    _turn_end(t, monkeypatch)
    assert t.strata_fracs["middle"] == config.STRATA_MIDDLE_SHARE


# ── QA 2026-12-16 (docs/archive/reviews/2026-12/2026-12-16_c16-qa_fleet-people.md) ──────────────────────────
from c1600.systems import needs


def test_f1_what_the_visitors_buy_is_not_the_residents_contentment():
    t = _town()
    t.fleet_land(2)
    share = t.residents_share("poor")
    assert 0 < share < 1
    t.class_bought = {"poor": {"bread": 1e6}, "middle": {}, "high": {}}
    t.class_substituted = {"poor": {}, "middle": {}, "high": {}}
    t.update_happiness({})
    basket = t.strata_demand["poor"]["bread"]
    t.class_bought = {"poor": {"bread": basket}, "middle": {}, "high": {}}
    t.update_happiness({})
    assert abs(t.strata_filled["poor"]["bread"] - round(basket * share, 2)) < 0.02


def test_f2_once_their_stake_is_spent_they_stop_buying_but_still_lodge():
    t = _town()
    t.housing_capacity = t.population
    t.fleet_land(2)
    rent = t.rent_per_turn
    t.fleet_stake["poor"] = 0.0
    assert t.fleet_buying("poor") == 0.0 and t.fleet_buying("middle") > 0
    assert t.consumers("poor") == t.population * t.strata_fracs["poor"]
    assert round(t.fleet_ashore) == config.FLEET_PEOPLE and t.rent_per_turn == rent
    for c in t.fleet_stake:
        t.fleet_stake[c] = 0.0
    assert t.consumer_population == t.population and t.consumer_fracs() is t.strata_fracs


def test_f3_the_visitors_change_who_buys_each_good():
    t = _town()
    before = t.class_shares()
    t.fleet_land(2)
    after = t.class_shares()
    good = next(g for g, s in before.items() if 0 < s.get("poor", 0) < 1)
    assert after[good]["poor"] > before[good]["poor"]       # 80% of the visitors buy as the poor


def test_f3_the_needs_count_the_visitors():
    t = _town()
    before = needs.headcount_ratio(t, "poor")
    t.fleet_land(2)
    n = config.FLEET_PEOPLE * config.FLEET_PEOPLE_SHARE["poor"]
    assert abs(needs.headcount_ratio(t, "poor") - before * (1 + n / (t.population * t.strata_fracs["poor"]))) < 1e-9


def test_f3_a_fever_the_landing_brings_runs_in_the_city(monkeypatch):
    monkeypatch.setattr(config, "FLEET_FEVER_CHANCE", 1.0)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(12):
            log = e.run_turn()
            if any(x["name"] == events.YELLOW_FEVER.name and "fleet" in x["description"] for x in log["events"]):
                assert any(getattr(ev, "name", None) == events.YELLOW_FEVER.name for ev in e.active_events)
                return
    raise AssertionError("no landing brought the fever in 12 turns")


def test_f4_a_fleet_saved_before_e42_loses_its_old_multiplier():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        old = copy.deepcopy(events.TREASURE_FLEET)
        old.demand_mult = 1.8
        e.active_events.append(old)
        e._fleet_people(e.turn, {"events": []})
        assert old.demand_mult == events.TREASURE_FLEET.demand_mult
        assert round(e.town.fleet_ashore) == config.FLEET_PEOPLE


def test_r1_on_the_turn_a_stake_runs_out_contentment_uses_the_share_the_market_saw():
    t = _town()
    t.fleet_land(2)
    share = t.residents_share("poor")
    t.strata_spent_this_turn = {"poor": 1e6, "middle": 0.0, "high": 0.0}   # the stake runs out this turn
    t.fleet_spent()
    assert t.fleet_buying("poor") == 0.0 and t.residents_share("poor") == 1.0
    t.class_substituted = {"poor": {}, "middle": {}, "high": {}}
    t.class_bought = {"poor": {"bread": 1e6}, "middle": {}, "high": {}}
    t.update_happiness({})
    basket = t.strata_demand["poor"]["bread"]
    t.class_bought = {"poor": {"bread": basket}, "middle": {}, "high": {}}
    t.update_happiness({})
    assert abs(t.strata_filled["poor"]["bread"] - round(basket * share, 2)) < 0.02
