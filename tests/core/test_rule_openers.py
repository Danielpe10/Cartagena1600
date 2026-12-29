"""The rule houses' opening moves (ruling A3; Daniel, 2026-12-29; config RULE_GREMIO_ON and the lines after it).

Until these a rule-driven house only answered: it joined a guild, lent, and the rule Governor heard cases and
petitions, but no rule house proposed a guild, asked to borrow, landed contraband, denounced or petitioned.
Each opening is the agent's own verb through the same gates (agent_actions.rule_house_openers), has its own
switch, and never moves a house of the cast or the player's."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.orders import agent_actions as aa
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES
from c1600.systems import fiel, politics

SWITCHES = ("RULE_GREMIO_ON", "RULE_BORROW_ON", "RULE_SMUGGLE_ON", "RULE_DENOUNCE_ON", "RULE_PETITION_ON")


@pytest.fixture()
def world(monkeypatch):
    """A city three turns old with every opening switched off: a test turns on the one it is about."""
    for s in SWITCHES:
        monkeypatch.setattr(config, s, False)
    monkeypatch.setattr(config, "RULE_OPENER_EVERY", 1)        # every turn is every good's own
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(3):
            e.run_turn()
        yield e


def _price(e, good, mult):
    """The good has stood at mult x its base for as long as the rules look back."""
    p = BASE_PRICES[good] * mult
    e.market.price_history[good] = [p] * 12
    e.log[-1]["market"][good] = p


def _makers(e, good):
    return [a for a in aa._makers(e, good) if aa._rule_house(e, a.name)]


def _made_by_two(e, by_sea=False):
    """A good two rule houses make (one that also comes by sea, if asked), with no guild of it."""
    for a in e.agents:
        for b in a.buildings:
            g = aa._output_good(b)
            if g and len(_makers(e, g)) >= 2 and g not in e.gremios.gremios and (not by_sea or g in config.FOB_PRICES):
                return g
    raise AssertionError("no such good in this city")


def test_with_every_switch_off_no_rule_house_opens_anything(world):
    for g in BASE_PRICES:
        _price(world, g, 0.5)
    assert aa.rule_house_openers(world, world.turn) == 0
    assert not world.gremios.proposals and not world.petitions.open and not world.politics.contraband


def test_the_richest_rule_maker_of_a_cheap_good_proposes_a_guild_and_the_others_join(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_GREMIO_ON", True)
    good = _made_by_two(world)
    _price(world, good, 0.5)
    assert aa.rule_house_openers(world, world.turn) == 1
    p = world.gremios.proposals[good]
    richest = max(_makers(world, good), key=lambda a: (a.gold, a.name))
    assert p["by"] == richest.name
    asks = [b.ask_prices.get(good, 0.0) for a in aa._makers(world, good) for b in a.buildings if aa._output_good(b) == good]
    assert p["floor"] == pytest.approx(max(asks), abs=0.01) or p["floor"] in aa._price_bounds(good)
    aa.rule_house_orders(world, world.turn)                    # the rule that was there before: they answer
    assert good in world.gremios.gremios and len(world.gremios.gremios[good].members) >= 2
    assert aa.rule_house_openers(world, world.turn) == 0 or good not in world.gremios.proposals   # no second guild of it


def test_no_guild_is_proposed_for_a_good_at_its_usual_price(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_GREMIO_ON", True)
    for g in BASE_PRICES:
        _price(world, g, 1.0)
    assert aa.rule_house_openers(world, world.turn) == 0 and not world.gremios.proposals


def test_a_rule_house_short_of_cash_asks_the_richest_house_for_a_loan_and_a_cast_house_does_not(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_BORROW_ON", True)
    houses = sorted((a for a in world.agents if aa._rule_house(world, a.name) and aa._npc_buildings(a)), key=lambda a: a.name)
    cast, poor = houses[0], houses[1]
    monkeypatch.setattr(aa, "PERSISTENT_HOUSES", {cast.name})
    cast.gold = poor.gold = 5.0
    assert aa.rule_house_openers(world, world.turn) == 1
    offers = [o for o in world.messages.open.values() if o["terms"]["verb"] == "BORROW"]
    assert [o["from"] for o in offers] == [poor.name]
    lender = max((a for a in world.agents if a is not poor and not a.bankrupt), key=lambda a: (a.gold, a.name))
    assert offers[0]["to"] == lender.name and offers[0]["terms"]["amount"] == config.RULE_BORROW_AMOUNT
    assert aa.rule_house_openers(world, world.turn) == 0       # it does not ask twice while the offer is open
    before = poor.gold
    aa.rule_house_answers(world, world.turn)                   # the rule that was there before: the lender answers
    assert poor.gold == pytest.approx(before + config.RULE_BORROW_AMOUNT) and world.politics.owed_by(poor.name)


def test_a_head_who_may_cheat_lands_a_cheap_input_once_and_an_honest_one_never(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_SMUGGLE_ON", True)
    user = next(a for a in sorted(world.agents, key=lambda a: a.name) if aa._rule_house(world, a.name)
                and any(aa._input_good(b) in config.FOB_PRICES for b in a.buildings))
    good = next(aa._input_good(b) for b in user.buildings if aa._input_good(b) in config.FOB_PRICES)
    user.gold, user.inventory[good] = 5000.0, 0.0
    world.log[-1]["market"][good] = config.FOB_PRICES[good] * 3.0
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, house: False)
    assert aa.rule_house_openers(world, world.turn) == 0 and not world.politics.contraband
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, house: house == user.name)
    cash = user.gold
    assert aa.rule_house_openers(world, world.turn) == 1
    assert [(r["house"], r["good"]) for r in world.politics.contraband] == [(user.name, good)]
    assert user.gold < cash                                    # paid, or paid and fined: never free
    assert aa.rule_house_openers(world, world.turn + 1) == 0   # not again while that landing can still be inquired into


def test_contraband_dearer_than_the_plaza_is_not_landed(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_SMUGGLE_ON", True)
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, house: True)
    for g, fob in config.FOB_PRICES.items():
        world.log[-1]["market"][g] = fob * 0.9
    assert aa.rule_house_openers(world, world.turn) == 0 and not world.politics.contraband


def test_a_rule_house_of_the_same_trade_denounces_a_hidden_landing_and_the_smuggler_does_not(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_DENOUNCE_ON", True)
    monkeypatch.setattr(config, "RULE_DENOUNCE_CHANCE", 1.0)
    good = _made_by_two(world)
    smuggler = _makers(world, good)[0]
    world.politics.land(world.turn - 1, smuggler.name, good, 20, 50.0)
    assert aa.rule_house_openers(world, world.turn) == 1
    case = [c for c in world.politics.open_cases() if c.get("kind") == "denounce"]
    assert len(case) == 1 and case[0]["against"] == smuggler.name and case[0]["by"] != smuggler.name
    accuser = aa._find_agent(world, case[0]["by"])
    assert any(good in (aa._output_good(b), aa._input_good(b)) for b in accuser.buildings)
    assert aa.rule_house_openers(world, world.turn) == 0       # one denunciation of a house at a time
    monkeypatch.setattr(config, "RULE_DENOUNCE_CHANCE", 0.0)
    world.politics.cases.clear()
    assert aa.rule_house_openers(world, world.turn) == 0       # at no chance, nobody


def test_a_maker_of_a_cheap_good_that_comes_by_sea_petitions_a_tariff_up_to_the_rule_s_cap(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_PETITION_ON", True)
    good = _made_by_two(world, by_sea=True)
    _price(world, good, 0.5)
    for a in world.agents:
        a.gold = max(a.gold, 2000.0)
    assert aa.rule_house_openers(world, world.turn) == 1
    (house, p), = world.petitions.open.items()
    assert p["verb"] == "TARIFF" and p["subject"] == good and house in [a.name for a in _makers(world, good)]
    assert p["want"] == pytest.approx(min(config.RULE_PETITION_TARIFF_MAX, config.GOV_ORDER_TARIFF_STEP))
    assert world.politics.favour(house, world.turn) >= politics._cfg("GOV_RULE_FAVOUR_GRANT")   # it gave first
    assert aa.rule_house_openers(world, world.turn) == 0       # one petition for a good at a time
    world.petitions.open.clear()
    world.directives.trade_policy.import_tariffs[good] = config.RULE_PETITION_TARIFF_MAX
    assert aa.rule_house_openers(world, world.turn) == 0       # at the cap it asks no more


@pytest.mark.slow
def test_a_rule_only_city_with_the_openings_keeps_its_books_and_uses_the_sleeping_verbs(monkeypatch):
    """Sixty turns of the 1586 start: no money appears or vanishes, and the verbs that only answered now fire."""
    monkeypatch.setattr(config, "RULE_GREMIO_ON", True)        # off by default: here all five play
    seen = set()
    real = aa.apply

    def counting(sim, name, text, turn, *a, **k):
        r = real(sim, name, text, turn, *a, **k)
        if r[0]:
            seen.add("BORROW" if text.startswith("OFFER") and "BORROW" in text else text.split(" ")[0])
        return r

    with golden.clean_room():
        old, config.START_1586_THIRDS = getattr(config, "START_1586_THIRDS", False), True
        aa.apply = counting
        try:
            e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
            for _ in range(60):
                log = e.run_turn()
                assert abs((log.get("flows") or {}).get("unexplained", 0.0) or 0.0) < 0.01
        finally:
            aa.apply, config.START_1586_THIRDS = real, old
    assert {"GREMIO", "JOIN", "BORROW", "SMUGGLE", "DENOUNCE", "INQUIRE", "PETITION"} <= seen


# ---- after the review of 2026-12-29 (docs/archive/reviews/2026-12/2026-12-29_c16-qa_rule-openers.md)

def test_a_debt_case_is_closed_once_nothing_overdue_is_left_and_stays_open_while_something_is(world):
    """F1: a case whose loan was paid stayed open, SEIZE found nothing owed, and two such cases filled the docket."""
    houses = sorted((a for a in world.agents if aa._rule_house(world, a.name)), key=lambda a: a.name)
    lender, debtor, other = houses[0], houses[1], houses[2]
    t = world.turn
    loan = world.politics.lend(t - 5, lender.name, debtor.name, 100.0, 0.04, t - 1, "offer", lender.id)
    owed = world.politics.file_case(t, lender.name, debtor.name, 100.0)
    paid = world.politics.file_case(t, other.name, debtor.name, 80.0)          # nothing is owed to this one
    assert world.politics.overdue(loan, t)
    assert aa.settle_cases(world, t) == 1
    assert owed["status"] == "open" and paid["status"] == "settled"
    world.politics.pay(loan, loan["balance"], t, how="repaid")
    assert aa.settle_cases(world, t) == 1 and owed["status"] == "settled"
    assert not [c for c in world.politics.open_cases() if c.get("kind", "debt") == "debt"]


def _three(world):
    return sorted((a for a in world.agents if aa._rule_house(world, a.name)), key=lambda a: a.name)[:3]


def test_a_paid_debt_s_case_is_closed_by_the_turn_itself(world):
    """Round 2, R2: the fix must be in the turn, not only callable."""
    lender, debtor, _o = _three(world)
    case = world.politics.file_case(world.turn, lender.name, debtor.name, 100.0)       # nothing is owed
    world.run_turn()
    assert case["status"] == "settled"


def test_a_case_goes_by_the_debt_between_its_own_two_houses_and_only_by_what_is_overdue(world):
    lender, debtor, other = _three(world)
    t = world.turn
    world.politics.lend(t - 5, lender.name, other.name, 100.0, 0.04, t - 1, "offer", lender.id)    # overdue, another debtor
    world.politics.lend(t, lender.name, debtor.name, 100.0, 0.04, t + 5, "offer", lender.id)       # this debtor, not yet due
    case = world.politics.file_case(t, lender.name, debtor.name, 100.0)
    assert aa.settle_cases(world, t) == 1 and case["status"] == "settled"


def test_a_case_against_a_house_with_nothing_to_take_is_void_and_is_not_demanded_again(world):
    """Round 2, R1: SEIZE on a debtor with no cash and no goods was refused every turn and held a hearing place."""
    lender, debtor, _o = _three(world)
    t = world.turn
    loan = world.politics.lend(t - 9, lender.name, debtor.name, 100.0, 0.04, t - 8, "offer", lender.id)
    case = world.politics.file_case(t, lender.name, debtor.name, 100.0)
    debtor.gold, debtor.inventory = 0.0, {}
    assert aa.settle_cases(world, t) == 1 and case["status"] == "void"
    assert loan["balance"] > 0                                                  # the debt stands
    assert aa.rule_house_debts(world, t) == 0 and not world.politics.open_cases()
    debtor.gold = 500.0
    assert aa.rule_house_debts(world, t) == 1                                   # he has means again: demanded again


def test_nobody_may_demand_from_a_house_with_nothing_and_a_poor_house_or_an_accused_one_is_not_let_off(world):
    """Round 3, S1 and S3: the gate itself refuses, so a cast or seat creditor cannot file a void case every turn."""
    lender, debtor, other = _three(world)
    t = world.turn
    world.politics.lend(t - 9, lender.name, debtor.name, 100.0, 0.04, t - 8, "offer", lender.id)
    debtor.gold, debtor.inventory = 0.0, {}
    ok, why = aa.apply(world, lender.name, "DEMAND {}".format(debtor.name), t)
    assert not ok and "embargar" in why and not world.politics.open_cases()
    debtor.gold = 10.0                                                          # poor is not empty
    ok, _w = aa.apply(world, lender.name, "DEMAND {}".format(debtor.name), t)
    assert ok and aa.settle_cases(world, t) == 0
    debtor.gold = 0.0
    accused = world.politics.file_case(t, other.name, debtor.name, 0.0, kind="denounce")
    assert aa.settle_cases(world, t) == 1 and accused["status"] == "open"       # the debt case is void, the accusation stands


def test_a_denunciation_is_heard_in_a_city_with_no_loan_gift_or_petition(world):
    """The docket's condition: before, the rule Governor sat only when a loan, a gift or a petition was open."""
    good = _made_by_two(world)
    smuggler, accuser = _makers(world, good)[:2]
    world.politics.loans.clear()
    world.politics.gifts.clear()
    world.petitions.open.clear()
    world.politics.land(world.turn, smuggler.name, good, 20, 50.0)
    case = world.politics.file_case(world.turn, accuser.name, smuggler.name, 0.0, kind="denounce")
    world.run_turn()
    assert case["status"] != "open"


def test_the_player_s_house_is_never_asked_for_a_loan(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_BORROW_ON", True)
    houses = sorted((a for a in world.agents if aa._rule_house(world, a.name) and aa._npc_buildings(a)), key=lambda a: a.name)
    poor = houses[0]
    poor.gold = 5.0
    richest = max((a for a in world.agents if a is not poor and not a.bankrupt), key=lambda a: (a.gold, a.name))
    monkeypatch.setattr(richest, "is_player", True, raising=False)
    assert aa.rule_house_openers(world, world.turn) == 1
    (offer,) = [o for o in world.messages.open.values() if o["terms"]["verb"] == "BORROW"]
    assert offer["to"] != richest.name


def test_a_good_has_one_turn_in_twelve_of_its_own_and_no_guild_is_proposed_on_another(world, monkeypatch):
    monkeypatch.setattr(config, "RULE_GREMIO_ON", True)
    monkeypatch.setattr(config, "RULE_OPENER_EVERY", 12)
    good = _made_by_two(world)
    for g in BASE_PRICES:
        _price(world, g, 1.0)
    _price(world, good, 0.5)
    own = [t for t in range(120, 132) if aa._its_turn(world, good, t)]
    assert len(own) == 1
    for t in range(120, 132):
        if t != own[0]:
            assert aa.rule_house_openers(world, t) == 0 and not world.gremios.proposals
    assert aa.rule_house_openers(world, own[0]) == 1 and good in world.gremios.proposals


def test_a_cheat_does_not_land_with_a_full_store_or_cash_short_of_its_running_costs(world, monkeypatch):
    from c1600.systems import obras
    monkeypatch.setattr(config, "RULE_SMUGGLE_ON", True)
    user = next(a for a in sorted(world.agents, key=lambda a: a.name) if aa._rule_house(world, a.name)
                and any(aa._input_good(b) in config.FOB_PRICES for b in a.buildings))
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, house: house == user.name)
    goods = sorted({aa._input_good(b) for b in user.buildings if aa._input_good(b) in config.FOB_PRICES})
    for g in goods:
        world.log[-1]["market"][g] = config.FOB_PRICES[g] * 3.0
        user.inventory[g] = config.RULE_SMUGGLE_QTY * config.RULE_SMUGGLE_STOCK_TURNS      # the store is full
    user.gold = 5000.0
    assert aa.rule_house_openers(world, world.turn) == 0
    for g in goods:
        user.inventory[g] = 0.0
    monkeypatch.setattr(obras, "running_cost", lambda agent: 5000.0)           # the landing would eat its keep
    assert aa.rule_house_openers(world, world.turn) == 0 and not world.politics.contraband
