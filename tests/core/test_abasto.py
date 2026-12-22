"""The obligado del abasto (ruling E44: meat first, the machinery for any staple;
docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §4).

The Cabildo cries a staple's supply for a term; the houses that make it bid with BID through the same gates
as every order; the lowest bid wins. Under contract the obligado asks no more than his price and the town buys
from him first; he owes a share of the town's usual demand on a running balance, is fined for a short turn,
and forfeits the contract at ABASTO_STRIKES."""
import os
import sys
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.houses.casa import Casa
from c1600.orders import agent_actions as aa
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import abasto
from c1600.systems.market import OrderEntry, TradeRecord

MEAT = "cured_meat"


@pytest.fixture()
def world():
    with golden.clean_room():
        yield SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def _butcher(e):
    return next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and aa._makes(a, MEAT))


def _not_butcher(e):
    return next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and not aa._makes(a, MEAT)
                and aa._npc_buildings(a))


def _cry(e):
    """An open auction for meat, with no rule house's bid in it."""
    b = abasto.book(e)
    b._cry(e, MEAT, e.turn, [])
    return b, b.auctions[MEAT]


# ---------------------------------------------------------------------------- the order
@pytest.mark.parametrize("text,want", [
    ("BID carne 7",          {"verb": "BID", "obra": MEAT, "price": 7.0}),
    ("BID cured_meat 6.5",   {"verb": "BID", "obra": MEAT, "price": 6.5}),
    ("BID tasajo 6",         {"verb": "BID", "obra": MEAT, "price": 6.0}),
    ("BID muralla 400",      {"verb": "BID", "obra": "muralla", "price": 400.0}),
    ("BID pan 3",            None),
])
def test_bid_names_a_staple_or_the_wall(text, want):
    assert aa.parse_action(text) == want


def test_bid_json_takes_a_staple():
    assert aa.order_from_json({"verb": "BID", "obra": "carne", "price": 7})[0] == {"verb": "BID", "obra": MEAT, "price": 7.0}
    assert aa.order_from_json({"verb": "BID", "obra": "pan", "price": 3})[0] is None


def test_the_bounds_are_the_rows_shares_of_the_usual_price():
    floor, ceiling = abasto.bounds(MEAT)
    base = __import__("c1600.sim.resources", fromlist=["x"]).BASE_PRICES[MEAT]
    assert floor == round(base * config.ABASTO_GOODS[MEAT]["floor"], 2)
    assert ceiling == round(base * config.ABASTO_GOODS[MEAT]["ceiling"], 2)


def test_switched_off_there_is_no_abasto(world, monkeypatch):
    monkeypatch.setattr(config, "ABASTO_ON", False)
    assert abasto.table(world) == {}
    b = abasto.book(world)
    b.step(world, 10, [])
    assert not b.auctions and not b.contracts


# ---------------------------------------------------------------------------- the gates
def test_bid_gates(world):
    e = world
    butcher, other = _butcher(e), _not_butcher(e)
    bid = lambda name, p: aa.apply_order(e, name, {"verb": "BID", "obra": MEAT, "price": p}, e.turn)
    r = bid(butcher.name, 7.0)
    assert not r["applied"] and r["gate"] == "legality"           # nothing cried
    b, a = _cry(e)
    r = bid(other.name, a["floor"] + 0.1)
    assert not r["applied"] and r["gate"] == "standing"           # does not make meat
    r = bid(butcher.name, a["ceiling"] + 0.5)
    assert not r["applied"] and r["gate"] == "legality"           # over the postura
    r = bid(butcher.name, a["floor"] - 0.5)
    assert not r["applied"] and r["gate"] == "legality"           # puja temeraria
    r = bid(butcher.name, a["ceiling"])
    assert r["applied"] and a["bids"][butcher.name]["price"] == a["ceiling"]
    r = bid(butcher.name, a["ceiling"])
    assert not r["applied"] and r["gate"] == "rate"               # only lower
    r = bid(butcher.name, a["floor"])
    assert r["applied"] and a["bids"][butcher.name]["price"] == a["floor"]
    b.barred["{}|{}".format(MEAT, butcher.name)] = e.turn + 5
    r = bid(butcher.name, a["floor"])
    assert not r["applied"] and r["gate"] == "standing"           # barred after a forfeit


def test_the_lowest_bid_wins_and_the_first_of_equal_bids():
    b = abasto.AbastoBook()
    b.auctions[MEAT] = {"opened": 1, "closes": 3, "floor": 5.0, "ceiling": 8.0,
                        "bids": {"A": {"price": 7.0, "turn": 1, "seq": 1},
                                 "B": {"price": 6.0, "turn": 2, "seq": 3},
                                 "C": {"price": 6.0, "turn": 1, "seq": 2}}}
    ev = []
    b._close(MEAT, 3, {"A", "B", "C"}, ev)
    c = b.contracts[MEAT]
    assert c["holder"] == "C" and c["price"] == 6.0 and c["until"] == 3 + config.ABASTO_TERM
    assert ev[-1]["name"] == "ABASTO_AWARDED"


def test_no_bid_leaves_the_plaza_free_until_the_next_pregon():
    b = abasto.AbastoBook()
    b.auctions[MEAT] = {"opened": 1, "closes": 3, "floor": 5.0, "ceiling": 8.0, "bids": {}}
    ev = []
    b._close(MEAT, 3, set(), ev)
    assert MEAT not in b.contracts and ev[-1]["name"] == "ABASTO_DESERTED"
    assert b.next_cry[MEAT] == 3 + config.ABASTO_CRY_TURNS


def test_a_contract_ends_at_its_term_and_the_next_is_cried_before(world):
    e = world
    b = abasto.book(e)
    holder = _butcher(e).name
    b.contracts[MEAT] = {"holder": holder, "price": 6.5, "since": 10, "until": 14, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    b.step(e, 11, [])
    assert MEAT not in b.auctions
    b.step(e, 14 - config.ABASTO_CRY_TURNS, [])
    assert b.auctions[MEAT]["closes"] == 14
    ev = []
    b.step(e, 14, ev)
    assert "ABASTO_ENDED" in [x["name"] for x in ev]


# ---------------------------------------------------------------------------- the market
def test_the_obligado_asks_no_more_than_his_price_and_the_town_buys_his_first():
    b = abasto.AbastoBook()
    b.contracts[MEAT] = {"holder": "Obligado", "price": 6.0, "since": 1, "until": 5, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    reg = {1: SimpleNamespace(name="Obligado"), 2: SimpleNamespace(name="Rival")}
    dear, cheap = OrderEntry(1, MEAT, 3, 7.5), OrderEntry(1, MEAT, 2, 5.0)
    rival, imp = OrderEntry(2, MEAT, 4, 5.5), OrderEntry(0, MEAT, 4, 9.0, is_import=True)
    b.prepare([dear, cheap, rival, imp], reg)
    assert dear.ask_price == 6.0 and cheap.ask_price == 5.0          # a cap, not a price
    assert rival.ask_price == 5.5 and imp.ask_price == 9.0
    tie = OrderEntry(2, MEAT, 1, 6.0)
    order = b.offers(MEAT, [cheap, rival, tie, dear, imp], reg)
    assert order == [cheap, rival, dear, tie, imp]                   # by price; his first among equal prices
    assert b.offers("flour", [rival, imp], reg) == [rival, imp]      # not a staple under contract


def test_the_contract_stands_over_a_guilds_floor_and_is_no_breach():
    """Daniel, 2026-12-18 (E58): the obligado in a guild of his staple sells at his contract price even under
    the guild's floor; the Cabildo's contract is above the guild, so that is no breach. The market runs the
    guild's floor first and the contract after (market.py), which gives this; the test keeps it so. A floor
    under his price is no matter: the contract is a cap, not a price."""
    from c1600.systems.gremios import Gremio, GremioBook
    b = abasto.AbastoBook()
    b.contracts[MEAT] = {"holder": "Obligado", "price": 6.0, "since": 1, "until": 5, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    reg = {1: SimpleNamespace(name="Obligado", buildings=[]), 2: SimpleNamespace(name="Rival", buildings=[])}
    guilds = GremioBook()
    guilds.gremios[MEAT] = Gremio(MEAT, 8.0, ["Obligado", "Rival"], 1)
    his, theirs = OrderEntry(1, MEAT, 3, 5.5), OrderEntry(2, MEAT, 3, 5.5)
    guilds.prepare([his, theirs], reg, 2)            # the market's order: the guild's floor, then the contract
    b.prepare([his, theirs], reg)
    assert his.ask_price == 6.0 and theirs.ask_price == 8.0
    assert guilds._breach_now == {}


def test_in_the_market_a_cheaper_rival_sells_first_and_the_obligado_before_an_equal_one(world):
    """QA F1/F3/F4: the hook in the clearing, with a second seller of meat."""
    e = world
    m = e.market
    butcher = _butcher(e)
    rival = _not_butcher(e)
    b = abasto.book(e)
    m.abasto = b
    b.contracts[MEAT] = {"holder": butcher.name, "price": 6.0, "since": 0, "until": 99, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    reg = {id(butcher): butcher, id(rival): rival}
    offers = [OrderEntry(id(rival), MEAT, 5, 6.0), OrderEntry(id(butcher), MEAT, 5, 6.0),
              OrderEntry(id(rival), MEAT, 5, 4.0), OrderEntry(0, MEAT, 5, 9.0, is_import=True)]
    got = b.offers(MEAT, offers, reg, key=lambda o: o.ask_price)
    assert [(o.agent_id, o.ask_price) for o in got] == [(id(rival), 4.0), (id(butcher), 6.0), (id(rival), 6.0), (0, 9.0)]


# ---------------------------------------------------------------------------- the duty
def _fake_sim(gold=500.0):
    house = SimpleNamespace(name="Obligado", gold=gold, bankrupt=False)
    return SimpleNamespace(agents=[house], governor=SimpleNamespace(treasury=0.0), goods_allowed=None), house


def _sold(q, seller="Obligado"):
    return [TradeRecord(1, MEAT, "TOWN", seller, q, 6.0, 0.0)] if q else []


def test_the_duty_runs_on_a_balance_and_a_short_turn_is_fined_into_the_treasury(monkeypatch):
    monkeypatch.setattr(abasto, "duty", lambda sim, good: 4.0)
    sim, house = _fake_sim()
    b = abasto.AbastoBook()
    b.contracts[MEAT] = {"holder": "Obligado", "price": 6.0, "since": 1, "until": 9, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    unmet = {MEAT: 10.0}
    log = {}
    b.settle(sim, _sold(0), unmet, 1, log)                 # a turn behind: made up later, not fined
    c = b.contracts[MEAT]
    assert c["behind"] == 4.0 and c["short_turns"] == 0 and house.gold == 500.0
    b.settle(sim, _sold(8), unmet, 2, log)                 # made up
    assert c["behind"] == 0.0 and c["short_turns"] == 0
    b.settle(sim, _sold(0), unmet, 3, log)
    b.settle(sim, _sold(0), unmet, 4, log)                 # 8 behind: 4 short
    fine = 4.0 * 6.0 * config.ABASTO_GOODS[MEAT]["fine"]
    assert c["short_turns"] == 1 and abs(house.gold - (500.0 - fine)) < 1e-9
    assert abs(sim.governor.treasury - fine) < 1e-9        # the money stays in the city
    assert c["behind"] == 4.0                              # the excess is written off
    assert any(x["name"] == "ABASTO_SHORT" for x in log["events"])
    assert log["abasto"]["contracts"][MEAT]["short_turns"] == 1


def _contract(holder="Obligado", price=7.35):
    return {"holder": holder, "price": price, "since": 1, "until": 99, "short_turns": 0,
            "fines": 0.0, "behind": 0.0, "last": None}


def test_only_what_sold_ahead_of_him_is_off_his_duty(monkeypatch):
    """E48: a rival cheaper than his ask sells first, and that is off his duty. QA R1: not what filled his
    gap after he ran out, and never the city's reserve."""
    monkeypatch.setattr(abasto, "duty", lambda sim, good: 4.0)
    reg = {1: SimpleNamespace(name="Obligado"), 2: SimpleNamespace(name="Rival")}
    key = lambda o: o.ask_price

    def turns(offers, trades, unmet=0.0, n=4):
        sim, house = _fake_sim()
        b = abasto.AbastoBook()
        b.contracts[MEAT] = _contract()
        for t in range(1, n + 1):
            b.prepare(offers, reg)
            b.offers(MEAT, offers, reg, key=key)
            b.settle(sim, trades, {MEAT: unmet}, t, {})
        return b.contracts.get(MEAT), house

    # a rival under his ask sold 6 ahead of him; he sold nothing: excused
    c, house = turns([OrderEntry(2, MEAT, 6, 5.0), OrderEntry(1, MEAT, 1, 6.0)],
                     [TradeRecord(1, MEAT, "TOWN", "Rival", 6.0, 5.0, 0.0)])
    assert c is not None and c["short_turns"] == 0 and house.gold == 500.0
    # he asked 5.00 and sold 1; a rival at 6.00, under his cap but after him, filled the rest: not excused
    c, house = turns([OrderEntry(1, MEAT, 1, 5.0), OrderEntry(2, MEAT, 5, 6.0)],
                     [TradeRecord(1, MEAT, "TOWN", "Obligado", 1.0, 5.0, 0.0),
                      TradeRecord(1, MEAT, "TOWN", "Rival", 5.0, 6.0, 0.0)])
    assert c is None or c["short_turns"] > 0
    assert house.gold < 500.0
    # he had nothing; the city's reserve sold 6 under his cap: not excused
    c, house = turns([], [TradeRecord(1, MEAT, "TOWN", "ENDOWMENT", 6.0, 7.0, 0.0)])
    assert c is None or c["short_turns"] > 0


def test_the_markets_quality_key_decides_the_order():
    """QA R2: the order follows the key the market passes, not the bare ask."""
    b = abasto.AbastoBook()
    b.contracts[MEAT] = _contract(price=6.0)
    reg = {1: SimpleNamespace(name="Obligado"), 2: SimpleNamespace(name="Rival")}
    his, rival = OrderEntry(1, MEAT, 3, 6.0), OrderEntry(2, MEAT, 3, 5.0)
    better = {id(his): 2.0, id(rival): 1.0}            # his meat is twice as good: 3.0 a unit of quality
    assert b.offers(MEAT, [rival, his], reg, key=lambda o: o.ask_price / better[id(o)]) == [his, rival]
    assert b.offers(MEAT, [rival, his], reg) == [rival, his]


def test_a_bankrupt_holders_contract_ends_and_is_cried_again(world):
    e = world
    b = abasto.book(e)
    butcher = _butcher(e)
    b.contracts[MEAT] = {"holder": butcher.name, "price": 6.5, "since": 1, "until": 40, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    butcher.bankrupt = True
    ev = []
    b.step(e, 5, ev)
    assert MEAT not in b.contracts and MEAT in b.auctions
    assert [x["name"] for x in ev][:2] == ["ABASTO_ENDED", "ABASTO_CRIED"]


def test_switched_off_a_running_contract_ends_and_nothing_is_logged(world, monkeypatch):
    e = world
    b = abasto.book(e)
    b.contracts[MEAT] = {"holder": _butcher(e).name, "price": 6.5, "since": 1, "until": 40, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    monkeypatch.setattr(config, "ABASTO_ON", False)
    tl = e.run_turn()
    assert not b.contracts and not b.auctions and "abasto" not in tl


def test_owed_is_never_more_than_the_town_wanted(monkeypatch):
    monkeypatch.setattr(abasto, "duty", lambda sim, good: 4.0)
    sim, house = _fake_sim()
    b = abasto.AbastoBook()
    b.contracts[MEAT] = {"holder": "Obligado", "price": 6.0, "since": 1, "until": 9, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    for t in range(1, 6):                                  # the town wanted nothing: nothing owed
        b.settle(sim, [], {}, t, {})
    assert b.contracts[MEAT]["behind"] == 0.0 and b.contracts[MEAT]["short_turns"] == 0


def test_strikes_forfeit_the_contract_and_bar_the_holder(monkeypatch):
    monkeypatch.setattr(abasto, "duty", lambda sim, good: 4.0)
    sim, house = _fake_sim(gold=10.0)
    b = abasto.AbastoBook()
    b.contracts[MEAT] = {"holder": "Obligado", "price": 6.0, "since": 1, "until": 20, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    log = {}
    for t in range(1, 2 + config.ABASTO_STRIKES):
        b.settle(sim, [], {MEAT: 10.0}, t, log)
    assert MEAT not in b.contracts
    t = 1 + config.ABASTO_STRIKES
    assert b.barred["{}|Obligado".format(MEAT)] == t + config.ABASTO_BAR_TURNS
    assert b.next_cry[MEAT] == t + 1
    assert house.gold == 0.0                               # fined no more than he has
    assert any(x["name"] == "ABASTO_FORFEITED" for x in log["events"])


def test_what_each_house_sells_the_town_is_recorded(monkeypatch):
    sim, _house = _fake_sim()
    b = abasto.AbastoBook()
    b.settle(sim, _sold(8) + _sold(2, "Rival"), {}, 1, {})
    assert b.supplied_by(MEAT, "Obligado") == 8.0 and b.supplied_by(MEAT, "Rival") == 2.0
    b.settle(sim, _sold(0), {}, 2, {})
    a = config.ABASTO_SUPPLY_SMOOTH
    assert abs(b.supplied_by(MEAT, "Obligado") - (1 - a) * 8.0) < 1e-3
    assert b.supplied_by(MEAT, "Nobody") == 0.0


# ---------------------------------------------------------------------------- the rule houses
def test_a_rule_maker_bids_only_if_it_supplies_the_duty_and_the_plaza_is_under_the_ceiling(world, monkeypatch):
    e = world
    butcher = _butcher(e)
    b, a = _cry(e)
    monkeypatch.setattr(e.market, "recent_avg_price", lambda good, n: a["ceiling"])
    b.supplied = {MEAT: {butcher.name: 0.0}}
    aa.abasto_turn(e, e.turn, {"events": []})
    assert butcher.name not in a["bids"]                   # does not supply the duty
    b.supplied = {MEAT: {butcher.name: abasto.duty(e, MEAT) + 1}}
    monkeypatch.setattr(e.market, "recent_avg_price", lambda good, n: a["ceiling"] * 2)
    tried = []
    real = aa.apply
    monkeypatch.setattr(aa, "apply", lambda *x, **k: tried.append(x) or real(*x, **k))
    aa.abasto_turn(e, e.turn, {"events": []})
    assert butcher.name not in a["bids"] and not tried     # the plaza pays more than the postura: no bid tried (F5)
    monkeypatch.setattr(e.market, "recent_avg_price", lambda good, n: a["ceiling"])
    aa.abasto_turn(e, e.turn, {"events": []})
    want = round(max(a["floor"], a["ceiling"] * (1 - config.ABASTO_RULE_UNDERCUT)), 2)
    assert a["bids"][butcher.name]["price"] == want


def test_the_briefing_offers_the_bid_only_to_a_maker_while_cried(world):
    e = world
    butcher, other = _butcher(e), _not_butcher(e)
    assert abasto.bid_lines(e, butcher.name, lambda g: aa._makes(butcher, g)) == []
    _cry(e)
    lines = abasto.bid_lines(e, butcher.name, lambda g: aa._makes(butcher, g))
    assert lines and '"obra":"cured_meat"' in lines[0][0]
    assert abasto.bid_lines(e, other.name, lambda g: aa._makes(other, g)) == []


# ---------------------------------------------------------------------------- a run
@pytest.mark.parametrize("water,turns", [(False, 16), (True, 40)])
def test_a_run_awards_the_abasto_and_keeps_every_peso(monkeypatch, water, turns):
    # With water on (agua.py, 2026-12-17) seed 1700's one butcher sells the town less meat early and reaches the
    # duty later than without it: the run is given more turns (QA 2026-12-17, F11).
    monkeypatch.setattr(config, "WATER_ON", water)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        names = []
        for _ in range(turns):
            m0 = e.money_stock()
            tl = e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
            names += [x.get("name") for x in tl["events"] if str(x.get("name", "")).startswith("ABASTO")]
            assert "abasto" in tl
    assert "ABASTO_CRIED" in names and "ABASTO_AWARDED" in names


def test_a_world_saved_before_the_abasto_gets_a_book(world):
    e = world
    if hasattr(e, "abasto"):
        del e.abasto
    b = abasto.AbastoBook()
    del b.supplied                                          # a book saved before the record of supply
    b.settle(e, [], {}, 1, {})
    assert b.supplied_by(MEAT, "x") == 0.0
    tl = e.run_turn()
    assert isinstance(e.abasto, abasto.AbastoBook) and "abasto" in tl


def test_the_market_asks_the_book_for_the_order_of_a_staple_under_contract(world, monkeypatch):
    """QA F1: the clearing's hook (market.fill) is wired, with the market's own price key."""
    e = world
    b = abasto.book(e)
    b.contracts[MEAT] = {"holder": _butcher(e).name, "price": 6.5, "since": 0, "until": 99, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    b.next_cry[MEAT] = 10 ** 6
    seen = []
    real = abasto.AbastoBook.offers
    monkeypatch.setattr(abasto.AbastoBook, "offers",
                        lambda self, r, o, reg, key=None: seen.append((r, key is not None)) or real(self, r, o, reg, key=key))
    e.run_turn()
    assert (MEAT, True) in seen


# ---------------------------------------------------------------------------- two makers, in a run
def test_a_run_with_a_second_maker_keeps_the_order_of_sale_and_every_peso(world):
    """K5: 1600 has one maker of meat, so the golden run never meets a rival (QA 2026-12-17, F1/F3/F4/R1).
    A second house gets a meat mill and holds the contract at a price above the butcher's asks. Each turn the
    town buys the cheapest meat first, the dearer obligado does not stop the clearing before the cheaper
    butcher, he never sells the town above his price, and money balances."""
    from c1600.buildings.mill import Mill
    e = world
    butcher = _butcher(e)
    rival = next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and not aa._makes(a, MEAT)
                 and "industry" in (getattr(a, "licenses", None) or ()))
    mill_of = next(b for b in butcher.buildings if aa._output_good(b) == MEAT)
    mill = Mill(chain=mill_of.chain)
    rival.add_building(mill, pay_construction=False)
    mill.workers = max(2, mill_of.workers)
    rival.inventory[MEAT] = rival.inventory.get(MEAT, 0.0) + 20.0
    rival.inventory["livestock"] = rival.inventory.get("livestock", 0.0) + 10.0
    price = 7.0
    b = abasto.book(e)
    b.contracts[MEAT] = {"holder": rival.name, "price": price, "since": 0, "until": 99, "short_turns": 0,
                         "fines": 0.0, "behind": 0.0, "last": None}
    b.next_cry[MEAT] = 10 ** 6
    both = 0
    for _ in range(8):
        m0 = e.money_stock()
        tl = e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        town = [t for t in tl["trades"] if t["resource"] == MEAT and t["buyer"] == "TOWN"
                and t["seller"] in (butcher.name, rival.name)]
        assert all(t["price"] <= price + 1e-9 for t in town if t["seller"] == rival.name)
        if town:
            assert town[0]["price"] <= min(t["price"] for t in town) + 1e-9       # the cheapest sells the town first
            first = {t["seller"] for t in town if t["price"] <= town[0]["price"] + 1e-9}
            if len(first) == 2:                                                    # equal prices: the obligado first
                assert town[0]["seller"] == rival.name
        if {t["seller"] for t in town} == {butcher.name, rival.name}:
            both += 1
    assert both >= 3, "the run no longer has both makers selling the town; the test needs another setup"
    assert b.contracts[MEAT]["holder"] == rival.name


# ---------------------------------------------------------------------------- two prices: water (E60)
WATER = "water"


def _turns():
    """(a turn of the dry season, a turn of the rains)."""
    from c1600.sim.events import season_of
    dry = next(t for t in range(1, 9) if season_of(t) in config.WATER_DRY_SEASONS)
    wet = next(t for t in range(1, 9) if season_of(t) not in config.WATER_DRY_SEASONS)
    return dry, wet


def test_water_has_two_prices_and_meat_one():
    dry, wet = _turns()
    m = config.ABASTO_GOODS[WATER]["dry"]
    assert m > 1.0 and "dry" not in config.ABASTO_GOODS[MEAT]
    c = _contract(price=0.6)
    assert abasto.price_now(WATER, c, wet) == 0.6
    assert abasto.price_now(WATER, c, dry) == round(0.6 * m, 2)
    assert abasto.price_now(MEAT, c, dry) == abasto.price_now(MEAT, c, wet) == 0.6
    n = config.TURNS_PER_YEAR
    assert abs(abasto.year_mult(WATER) - (len(config.WATER_DRY_SEASONS) * m + n - len(config.WATER_DRY_SEASONS)) / n) < 1e-9
    assert abasto.year_mult(MEAT) == 1.0


def test_the_obligado_of_water_is_held_to_the_seasons_price():
    dry, wet = _turns()
    b = abasto.AbastoBook()
    b.contracts[WATER] = _contract(price=0.6)
    reg = {1: SimpleNamespace(name="Obligado"), 2: SimpleNamespace(name="Rival")}
    for turn, cap in ((wet, 0.6), (dry, abasto.price_now(WATER, b.contracts[WATER], dry))):
        ask = 2.5                                                     # over both seasons' caps (dry 3.0 since E76)
        assert cap < ask
        his, theirs = OrderEntry(1, WATER, 5, ask), OrderEntry(2, WATER, 5, ask)
        b.prepare([his, theirs], reg, (), turn)
        assert his.ask_price == cap and theirs.ask_price == ask


def test_the_fiel_holds_the_obligado_of_water_to_the_seasons_price(world):
    from c1600.systems import fiel
    dry, wet = _turns()
    b = abasto.book(world)
    b.contracts[WATER] = _contract(holder="Aljibe", price=0.6)
    assert fiel.cap_of(world, "Aljibe", WATER, wet) == 0.6
    assert fiel.cap_of(world, "Aljibe", WATER, dry) == abasto.price_now(WATER, b.contracts[WATER], dry) > 0.6
    assert fiel.cap_of(world, "Other", WATER, dry) is None


def test_a_short_turn_of_water_is_fined_at_the_seasons_price(monkeypatch):
    dry, wet = _turns()
    monkeypatch.setattr(abasto, "duty", lambda sim, good: 4.0)
    for turn in (dry, wet):
        sim, house = _fake_sim()
        b = abasto.AbastoBook()
        b.contracts[WATER] = dict(_contract(price=0.6), behind=4.0)
        b.settle(sim, [], {WATER: 10.0}, turn, {})
        fine = 4.0 * abasto.price_now(WATER, b.contracts[WATER], turn) * config.ABASTO_GOODS[WATER]["fine"]
        assert abs(500.0 - house.gold - fine) < 1e-9 and abs(sim.governor.treasury - fine) < 1e-9


def test_a_water_contract_names_its_dry_price_in_the_award_and_the_briefing(world):
    e = world
    b = abasto.book(e)
    b._cry(e, WATER, e.turn, [])
    b.auctions[WATER]["bids"]["Aljibe"] = {"price": 0.62, "turn": e.turn, "seq": 1}
    ev = []
    b._close(WATER, e.turn, {"Aljibe"}, ev)
    c = b.contracts[WATER]
    assert c["dry_price"] == round(0.62 * config.ABASTO_GOODS[WATER]["dry"], 2)
    assert "en la seca" in ev[0]["description"]
    assert "({:.2f} in the dry season)".format(c["dry_price"]) in abasto.contract_lines(e, "Aljibe")[0]
    b._cry(e, MEAT, e.turn, [])
    b.auctions[MEAT]["bids"]["Carne"] = {"price": 6.5, "turn": e.turn, "seq": 2}
    b._close(MEAT, e.turn, {"Carne"}, [])
    assert "dry_price" not in b.contracts[MEAT]           # one price: the contract and the log as before


def test_a_rule_cistern_house_bids_so_the_years_mean_is_the_plazas_less_the_undercut(world, monkeypatch):
    e = world
    b = abasto.book(e)
    owner = next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and aa._makes(a, WATER))
    b._cry(e, WATER, e.turn, [])
    a = b.auctions[WATER]
    b.supplied = {WATER: {owner.name: abasto.duty(e, WATER) + 1}}
    recent = 1.6                                                      # a plaza price whose rains price is over the floor
    monkeypatch.setattr(e.market, "recent_avg_price", lambda good, n: recent)
    aa.abasto_turn(e, e.turn, {"events": []})
    want = round(max(a["floor"], recent * (1 - config.ABASTO_RULE_UNDERCUT) / abasto.year_mult(WATER)), 2)
    assert want > a["floor"] and a["bids"][owner.name]["price"] == want


def test_a_run_awards_water_and_keeps_every_peso():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        awarded = []
        for _ in range(16):
            m0 = e.money_stock()
            tl = e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
            awarded += [x for x in tl["events"] if x.get("name") == "ABASTO_AWARDED" and x.get("good") == WATER]
    assert awarded, "no water contract in 16 turns"
    lo, hi = abasto.bounds(WATER)
    assert all(lo - 1e-9 <= x["price"] <= hi + 1e-9 for x in awarded)


def test_the_market_gives_the_abasto_the_turn_for_the_seasons_price(world, monkeypatch):
    seen = []
    real = abasto.AbastoBook.prepare
    monkeypatch.setattr(abasto.AbastoBook, "prepare",
                        lambda self, so, reg, free=(), turn=0: seen.append(turn) or real(self, so, reg, free, turn))
    world.run_turn()
    assert seen == [world.turn]


def test_waters_row_has_its_own_switch(monkeypatch):
    assert set(abasto.table()) >= {MEAT, WATER}
    monkeypatch.setattr(config, "ABASTO_WATER_ON", False)
    assert MEAT in abasto.table() and WATER not in abasto.table()


def _at_a_turn_of_seasons(e):
    """Run until the next turn falls in the other half of the year (dry against rains)."""
    while abasto.in_dry_season(e.turn) == abasto.in_dry_season(e.turn + 1):
        e.run_turn()


def test_overcharge_and_the_briefing_name_the_cap_of_the_turn_the_order_is_for(world):
    """QA 2026-12-18 loose-ends, F3/F6: an order is for the next turn, whose season may be the other one."""
    from c1600.systems import fiel
    e = world
    _at_a_turn_of_seasons(e)
    owner = next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and aa._makes(a, WATER))
    b = abasto.book(e)
    b.contracts[WATER] = dict(_contract(holder=owner.name, price=0.6), until=e.turn + 50)
    nxt = abasto.price_now(WATER, b.contracts[WATER], e.turn + 1)
    assert nxt != abasto.price_now(WATER, b.contracts[WATER], e.turn)
    line = next(x for x in aa.orders_open(e, owner.name)["help"] if '"verb":"OVERCHARGE"' in x)
    assert "water {:g}".format(nxt) in line
    ok, msg = aa.apply(e, owner.name, "OVERCHARGE water", e.turn)
    assert ok and "tope de {:.2f}".format(nxt) in msg
    assert fiel.cap_of(e, owner.name, WATER, e.turn + 1) == nxt


def test_the_market_sets_the_guilds_floor_before_the_contracts_cap(world, monkeypatch):
    """E59 holds only in this order: the floor lifts the obligado's ask, the contract then caps it (QA loose-ends, F2)."""
    from c1600.systems.gremios import GremioBook
    seen = []
    g_real, a_real = GremioBook.prepare, abasto.AbastoBook.prepare
    monkeypatch.setattr(GremioBook, "prepare", lambda self, *x, **k: seen.append("guild") or g_real(self, *x, **k))
    monkeypatch.setattr(abasto.AbastoBook, "prepare", lambda self, *x, **k: seen.append("contract") or a_real(self, *x, **k))
    world.run_turn()
    assert seen == ["guild", "contract"]


def test_a_misspelt_switch_fails_rather_than_turn_its_row_off(monkeypatch):
    monkeypatch.setattr(config, "ABASTO_GOODS", dict(config.ABASTO_GOODS, water=dict(config.ABASTO_GOODS[WATER], switch="ABASTO_WATTER_ON")))
    with pytest.raises(AttributeError):
        abasto.table()
