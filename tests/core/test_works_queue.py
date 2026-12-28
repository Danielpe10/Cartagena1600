# -*- coding: utf-8 -*-
"""The works' queue (Daniel, 2026-12-27; config.WORKS_QUEUE_ON): where a building material is short, a
repair is served before a rebuild or a new building, and among works of one rank the one that lacks
least, instead of a share in proportion to what each asks. docs/core/ECONOMY_JOURNAL.md, 2026-12-28."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.sim import config
from c1600.sim.resources import BASE_PRICES
from c1600.systems import obras
from c1600.systems.market import OrderEntry, queue_share, queue_waits, tie_share
from c1600.sim.engine import SimEngine
from c1600.houses.casa import Casa

GOOD = "cal"


# =========================================================================== the rule alone (market.queue_share)
def test_a_small_repair_beside_a_large_rebuild_gets_its_material_first():
    repair, rebuild = (6.0, [[0, 6.0, 6.0]]), (22.0, [[1, 22.0, 22.0]])
    for asks in ([repair, rebuild], [rebuild, repair]):                    # whoever stands first in the book
        fills, takes = queue_share(asks, 5.0)
        by = dict(zip([a[0] for a in asks], fills))
        assert by == {6.0: 5.0, 22.0: 0.0}                                 # all of the short offer to the repair
        assert sum(fills) == pytest.approx(5.0)
    fills, _ = queue_share([repair, rebuild], 10.0)
    assert fills == pytest.approx([6.0, 4.0])                              # the repair whole, the rest to the rebuild
    fills, _ = queue_share([repair, rebuild], 40.0)
    assert fills == [6.0, 22.0]                                            # enough for all: all each wants


def test_every_unit_is_handed_out_as_before_only_who_gets_it_differs():
    asks = [(22.0, [[1, 22.0, 22.0]]), (6.0, [[0, 6.0, 6.0]]), (13.0, [[0, 13.0, 13.0]]), (9.0, []), (40.0, [[1, 40.0, 40.0]])]
    total = sum(w for w, _ in asks)
    for offer in (0.5, 3.0, 7.7, 19.0, 45.0, 89.9, 90.0, 200.0):
        fills, takes = queue_share(asks, offer)
        before = [tie_share(w, offer, total) for w, _ in asks]             # what each got in proportion
        assert sum(fills) == pytest.approx(sum(before)) == pytest.approx(min(offer, total))
        assert all(0.0 <= f <= w + 1e-9 for f, (w, _) in zip(fills, asks))   # no bid gets more than it asks
        assert fills[3] == before[3]                                       # the bid with no mark: its share, to the last digit
        assert [sum(t) for t in takes] == pytest.approx([f if lots else 0.0 for f, (_, lots) in zip(fills, asks)])


def test_with_no_lots_the_shares_are_todays_exactly():
    """The switch off posts no lots (test_the_switch_off_posts_no_lots): queue_share then gives tie_share's
    figures, digit for digit; the market does not even call it (the old lines run)."""
    wants = [30.0, 6.0, 0.37, 94.0]
    for offer in (8.0, 1.0 / 3.0, 130.36, 500.0):
        fills, _ = queue_share([(w, []) for w in wants], offer)
        assert fills == [tie_share(w, offer, sum(wants)) for w in wants]


def test_two_repairs_of_different_size_the_smaller_first():
    small, large = (5.0, [[0, 5.0, 5.0]]), (6.0, [[0, 6.0, 6.0]])
    assert queue_share([large, small], 4.0)[0] == pytest.approx([0.0, 4.0])
    assert queue_share([large, small], 7.0)[0] == pytest.approx([2.0, 5.0])
    # the size is what the work lacks, not what the house can pay for this turn: a poor house's large
    # repair (it asks 2 of the 13 it lacks) does not pass a repair that lacks 5
    poor_large = (2.0, [[0, 13.0, 2.0]])
    assert queue_share([poor_large, small], 4.0)[0] == pytest.approx([0.0, 4.0])
    assert queue_share([poor_large, small], 6.0)[0] == pytest.approx([1.0, 5.0])


def test_a_tie_goes_to_the_bid_that_stands_first_and_the_market_rotates_who_that_is(monkeypatch):
    a, b = (6.0, [[0, 6.0, 6.0]]), (6.0, [[0, 6.0, 6.0]])
    assert queue_share([a, b], 4.0)[0] == pytest.approx([4.0, 0.0])
    assert queue_share([a, b], 9.0)[0] == pytest.approx([6.0, 3.0])
    e, seller, (h1, h2) = _city(2, monkeypatch)                             # the switch on, whatever config says
    for h in (h1, h2):
        _work(e, h, "repair")
    first = []
    for turn in (1, 2, 3, 4):
        got = _stage_15(e, seller, [h1, h2], 2.0, turn)
        assert sum(got.values()) == pytest.approx(2.0)
        first.append(max(got, key=got.get))
        assert got[first[-1]] == pytest.approx(2.0)                         # the first takes it all: it lacks more than 2
    assert first.count(h1.name) == 2 and first.count(h2.name) == 2          # each first one turn in two


def test_what_a_house_asks_for_anything_else_keeps_its_share_in_proportion():
    """A house with a repair and a works that burns the same good: the repair's units stand in the queue,
    the works' input gets what it got before and no more, so the repair lets nothing else jump."""
    mixed, rebuild = (16.0, [[0, 6.0, 6.0]]), (22.0, [[1, 22.0, 22.0]])   # 10 of the 16 carry no mark
    fills, takes = queue_share([mixed, rebuild], 7.6)
    unmarked = tie_share(10.0, 7.6, 38.0)                                   # 2.0, as with the switch off
    assert takes[0] == pytest.approx([7.6 * 28.0 / 38.0])                   # the works' part of the offer, to the repair
    assert fills[0] == pytest.approx(unmarked + takes[0][0]) and fills[1] == pytest.approx(0.0)
    fills, takes = queue_share([mixed, rebuild], 19.0)                      # the works' part: 14; the repair takes its 6
    assert fills == pytest.approx([tie_share(10.0, 19.0, 38.0) + 6.0, 8.0])


# =========================================================================== in the city
def _city(n, monkeypatch=None, on=True):
    if monkeypatch is not None:
        monkeypatch.setattr(config, "WORKS_QUEUE_ON", on)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    houses = [a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and a.workshops and not a.open_works
              and not any(b.desired_purchase(GOOD) for b in a.buildings)][: n + 1]
    seller, buyers = houses[0], houses[1:]
    for a in e.agents:
        a.inventory[GOOD] = 0.0
    for h in buyers:
        h.gold = 50_000.0
    return e, seller, buyers


def _work(e, house, kind):
    b = house.workshops[0]
    b.condition = "damaged" if kind == "repair" else "razed"
    return e.obras.open(house, b, kind, "stone", e.turn)


def _stage_15(e, seller, buyers, offer, turn=1):
    """One clearing of stage 1.5 for the good: `seller` offers `offer` units, the `buyers` post their bids."""
    m = e.market
    m.turn = turn
    m.buy_orders = []
    seller.inventory[GOOD] = offer
    m.sell_orders = [OrderEntry(seller.id, GOOD, offer, BASE_PRICES[GOOD])]
    held = {h.name: h.inventory.get(GOOD, 0.0) for h in buyers}
    for h in buyers:
        h.post_buy_orders(m)
    m.buy_orders = [o for o in m.buy_orders if o.good == GOOD]
    recs = m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, turn)
    got = {h.name: h.inventory.get(GOOD, 0.0) - held[h.name] for h in buyers}
    assert sum(r.quantity for r in recs) == pytest.approx(sum(got.values()))
    for h in buyers:
        h.inventory[GOOD] = held[h.name]
    return got


def test_in_the_market_the_repair_is_served_first_and_the_same_units_are_sold(monkeypatch):
    sold = {}
    for on in (True, False):
        e, seller, (rep, reb) = _city(2, monkeypatch, on)
        wr, wb = _work(e, rep, "repair"), _work(e, reb, "rebuild")
        need_r, need_b = wr["needs"][GOOD], wb["needs"][GOOD]
        assert 0 < need_r < need_b
        for offer in (need_r - 2.0, need_r + 3.0, need_r + need_b + 5.0):
            cash = (seller.gold, rep.gold + reb.gold, e.town.tax_collected)
            got = _stage_15(e, seller, [rep, reb], offer)
            sold[(on, offer)] = sum(got.values())
            # every payment to someone named: the buyers' pesos are the seller's and the alcabala's
            assert cash[1] - rep.gold - reb.gold == pytest.approx((seller.gold - cash[0]) + (e.town.tax_collected - cash[2]))
            assert seller.inventory[GOOD] == pytest.approx(offer - sold[(on, offer)])        # no unit made or lost
            if on:
                assert got[rep.name] == pytest.approx(min(need_r, offer))
                assert got[reb.name] == pytest.approx(min(need_b, offer - got[rep.name]))
            else:                                                           # today's shares, exactly
                total = need_r + need_b
                assert got[rep.name] == pytest.approx(tie_share(need_r, offer, total), abs=1e-12)
                assert got[reb.name] == pytest.approx(tie_share(need_b, offer, total), abs=1e-12)
    for offer in {o for _, o in sold}:
        assert sold[(True, offer)] == pytest.approx(sold[(False, offer)])   # the same total, on and off


def test_the_switch_off_posts_no_lots(monkeypatch):
    for on in (True, False):
        e, _seller, (rep,) = _city(1, monkeypatch, on)
        w = _work(e, rep, "repair")
        rep.post_buy_orders(e.market)
        bid = next(o for o in e.market.buy_orders if o.good == GOOD and o.buyer_id == rep.id)
        assert bid.quantity == pytest.approx(obras.want(rep, GOOD)) == pytest.approx(w["needs"][GOOD])
        if on:
            assert bid.lots == [[0, pytest.approx(w["needs"][GOOD]), pytest.approx(bid.quantity), w["id"]]]   # the work's number: the lot's tag
        else:
            assert not bid.lots and obras.lots(rep, GOOD) == []


def test_the_towns_reserve_goes_by_the_queue_too(monkeypatch):
    """Stage 1 sold the countryside's units in the roster's order. With the queue the repair's house is
    served first wherever it stands in the roster; the same units leave the reserve."""
    sold = {}
    for on in (True, False):
        e, _seller, (first, second) = _city(2, monkeypatch, on)
        _work(e, first, "rebuild")                                          # ahead in the roster
        wr = _work(e, second, "repair")
        need_r = wr["needs"][GOOD]
        e.town.endowment[GOOD] = need_r + 1.0
        e.town.crown_stock = {}
        e.market.buy_orders = []
        for a in e.agents:
            if a not in (first, second):
                a.desired_purchase = lambda r: 0.0
        m = e.market
        m._reserve_allot = m._queue_the_reserve(e.agents, e.town, 1)
        recs = [r for a in (first, second) for r in m._fill_raw_buys(a, e.town, 1) if r.resource == GOOD]
        got = {r.buyer: r.quantity for r in recs}
        sold[on] = sum(got.values())
        assert e.town.endowment[GOOD] == pytest.approx(need_r + 1.0 - sold[on])
        if on:
            assert got == {second.name: pytest.approx(need_r), first.name: pytest.approx(1.0)}
        else:
            assert got == {first.name: pytest.approx(need_r + 1.0)} and m._reserve_allot == {}
    assert sold[True] == pytest.approx(sold[False])


def test_inside_a_house_the_store_goes_to_the_repair_its_bid_was_served_for(monkeypatch):
    """A house with a rebuild opened before a repair: what it bought ahead of others for the repair must
    not go into the rebuild (WorksBook._in_turn). Off, the book's order holds, as before."""
    for on in (True, False):
        e, _seller, (h,) = _city(1, monkeypatch, on)
        from c1600.buildings.workshop import Workshop
        second = Workshop(chain=h.workshops[0].chain)
        h.add_building(second, pay_construction=False)
        h.workshops[0].condition, second.condition = "razed", "damaged"
        reb = e.obras.open(h, h.workshops[0], "rebuild", "stone", e.turn)
        rep = e.obras.open(h, second, "repair", "stone", e.turn)
        need = rep["needs"][GOOD]
        assert need < reb["needs"][GOOD]
        lots = obras.lots(h, GOOD)
        assert sum(lot[2] for lot in lots) == pytest.approx(obras.want(h, GOOD)) if on else lots == []
        if on:
            assert [lot[0] for lot in lots] == [0, 1] and lots[0][1] == pytest.approx(need)
        h.inventory[GOOD] = obras.input_reserve(h, GOOD) + need
        e.obras.advance(e, e.turn, {"events": []})
        if on:
            assert rep["needs"][GOOD] == 0.0 and reb["needs"][GOOD] == reb["total"][GOOD]
        else:
            assert rep["needs"][GOOD] == rep["total"][GOOD] and reb["needs"][GOOD] == pytest.approx(reb["total"][GOOD] - need)


def test_a_bid_from_a_world_saved_before_the_queue_carries_none():
    from c1600.systems.market import BuyOrder
    old = BuyOrder.__new__(BuyOrder)                 # as a pickle restores it: no __init__, no `lots` of its own
    old.__dict__.update(buyer_id=1, buyer_name="x", good=GOOD, quantity=4.0, max_price=9.0, is_persistent=True, _filled=0.0)
    assert old.lots is None
    old.record_fill(1.5)
    assert old.remaining == pytest.approx(2.5)


def test_after_the_fire_the_repairs_of_the_first_turn_are_done_in_ten_and_no_money_is_lost(monkeypatch):
    """Seed 1700, the 1586 start: 13 repairs open on turn 1. With the queue all but one are done by turn
    10 (in proportion, one), and no peso goes unexplained."""
    done = {}
    for on in (True, False):
        monkeypatch.setattr(config, "START_1586_THIRDS", True)
        monkeypatch.setattr(config, "WORKS_QUEUE_ON", on)
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        n = 0
        for _ in range(10):
            log = e.run_turn()
            assert abs(log["flows"]["unexplained"]) < 1.0
            n += sum(1 for ev in log["events"] if ev.get("kind") == "work_done" and ev.get("work") == "repair")
        done[on] = n
    assert done[True] >= 12 and done[False] <= 3, done


# =========================================================================== waiting is not stalling
# Daniel, 2026-12-28: "go ahead with small repairs first, waiting not counted as stalled". The definition is
# market.queue_waits; WorksBook.advance reads it through Market.queue_waited; the bound is
# config.WORKS_QUEUE_WAIT_TURNS. docs/core/ECONOMY_JOURNAL.md, 2026-12-28.
def _waits(asks, offer):
    return queue_waits(asks, queue_share(asks, offer)[1])


def test_a_lot_waits_when_it_asked_got_less_and_lots_ahead_took_the_offer():
    repair, rebuild = (6.0, [[0, 6.0, 6.0, "r"]]), (22.0, [[1, 22.0, 22.0, "b"]])
    for asks, want in (([repair, rebuild], [[False], [True]]), ([rebuild, repair], [[True], [False]])):
        assert _waits(asks, 5.0) == want            # the repair took all there was: the rebuild waited; the repair,
                                                    # short too, did not (nobody stood ahead of it)
    assert _waits([repair, rebuild], 10.0) == [[False], [True]]     # the rebuild got 4 of 22 behind the repair
    assert _waits([repair, rebuild], 40.0) == [[False], [False]]    # enough for all: nobody waits
    assert _waits([repair, rebuild], 0.0) == [[False], [False]]     # nothing offered: short, and not by the queue
    # a lot that asks nothing (its house has no cash: obras.want is 0) does not wait, whoever is served
    broke = (0.0, [[1, 22.0, 0.0, "b"]])
    assert _waits([repair, broke], 5.0) == [[False], [False]]
    # only a bid with no mark shares the offer (a works' input): the one lot gets all of the works' part
    assert _waits([(10.0, []), rebuild], 8.0) == [[], [False]]
    # three in a line: the offer ends inside the second, which waited behind the first, as did the third
    third = (30.0, [[1, 30.0, 30.0, "c"]])
    assert _waits([third, rebuild, repair], 9.0) == [[True], [True], [False]]


def _turn(e, seller, buyers, offer, turn):
    """One turn of the market for the good and of the works: the seller offers `offer`, the buyers bid,
    what is bought stays bought, and the book advances."""
    m = e.market
    m.buy_orders, m.queue_waited = [], set()                 # Market.clear begins the set anew each turn
    seller.inventory[GOOD] = offer
    m.sell_orders = [OrderEntry(seller.id, GOOD, offer, BASE_PRICES[GOOD])] if offer > 0 else []
    for h in buyers:
        h.post_buy_orders(m)
    m.buy_orders = [o for o in m.buy_orders if o.good == GOOD]
    m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, turn)
    log = {"events": []}
    e.obras.advance(e, turn, log)
    return [ev for ev in log["events"] if ev.get("kind") == "work_abandoned"]


def _two_works(monkeypatch, on=True):
    """A repair and a rebuild of two houses, each short of lime and of nothing else, labour paid: only lime
    can move them. The repair lacks 6 and the rebuild 22."""
    e, seller, (rep, reb) = _city(2, monkeypatch, on)
    wr, wb = _work(e, rep, "repair"), _work(e, reb, "rebuild")
    for w in (wr, wb):
        w["needs"] = {GOOD: w["needs"][GOOD]}
        w["total"] = dict(w["needs"])
        w["last_progress"] = 0
    return e, seller, rep, reb, wr, wb


def test_a_work_that_waits_its_turn_is_not_struck_and_one_that_nobody_serves_is(monkeypatch):
    stall = int(config.WORKS_STALL_TURNS)
    # behind a repair that takes every unit offered: twice the stall limit, and the rebuild is still in the book
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    for t in range(1, 2 * stall + 1):
        assert _turn(e, seller, [rep, reb], 0.25, t) == []
        assert wb["id"] in e.market.queue_waited and wr["id"] not in e.market.queue_waited
    assert wb in e.obras.works and wb["waiting"] == 2 * stall and wb["needs"][GOOD] == wb["total"][GOOD]
    assert wr["waiting"] == 0 and wr["last_progress"] == 2 * stall          # the repair drew lime every turn
    # nothing offered at all: nobody waits, and both are struck on the turn they would be today
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    struck = {}
    for t in range(1, stall + 1):
        for ev in _turn(e, seller, [rep, reb], 0.0, t):
            struck[ev["work"]] = t
        assert e.market.queue_waited == set()
    assert struck == {"repair": stall, "rebuild": stall} and e.obras.works == []


def test_a_work_whose_house_does_not_ask_still_counts_as_stalled(monkeypatch):
    """No cash: obras.want is nothing, the lot asks nothing, and the turns count though the repair ahead is served."""
    stall = int(config.WORKS_STALL_TURNS)
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    reb.gold = 0.0
    out = []
    for t in range(1, stall + 1):
        out += [(t, ev["work"], ev["why"]) for ev in _turn(e, seller, [rep, reb], 0.25, t)]
        assert wb["id"] not in e.market.queue_waited
    assert out == [(stall, "rebuild", "stalled")] and wb["waiting"] == 0
    # a bankrupt house posts no lot and its work is struck at once, as before
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    reb.bankrupt = True
    assert reb.purchase_lots(GOOD) == []
    assert [(ev["work"], ev["why"]) for ev in _turn(e, seller, [rep, reb], 0.25, 1)] == [("rebuild", "bankrupt")]


def test_turns_of_waiting_and_turns_of_nothing_are_counted_apart(monkeypatch):
    """Three turns behind the repair, then nobody sells: the rebuild is struck when the turns that were not
    waiting reach the limit, and the line says how long it stood."""
    stall = int(config.WORKS_STALL_TURNS)
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    wr["needs"][GOOD] = wr["total"][GOOD] = 1000.0            # the repair never ends in this test
    for t in (1, 2, 3):
        assert _turn(e, seller, [rep, reb], 0.25, t) == []
    assert wb["waiting"] == 3
    out = []
    for t in range(4, 4 + stall):
        out += [(t, ev["work"], ev["description"]) for ev in _turn(e, seller, [rep, reb], 0.0, t)]
    rebuilds = [x for x in out if x[1] == "rebuild"]
    assert [x[0] for x in rebuilds] == [3 + stall], out
    assert "{} vueltas sin avanzar".format(3 + stall) in rebuilds[0][2]
    # and a unit drawn begins the count again
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    for t in (1, 2, 3):
        _turn(e, seller, [rep, reb], 0.25, t)
    assert wb["waiting"] == 3
    _turn(e, seller, [rep, reb], wr["needs"][GOOD] + 2.0, 4)                 # the repair whole, 2 to the rebuild
    assert wb["waiting"] == 0 and wb["last_progress"] == 4 and wb["needs"][GOOD] == pytest.approx(wb["total"][GOOD] - 2.0)


def test_no_work_waits_for_ever_and_no_money_moves_when_it_is_struck(monkeypatch):
    """config.WORKS_QUEUE_WAIT_TURNS: after that many turns of waiting in a row the work is struck as a
    stalled work is: what it drew is sunk, nobody is paid or paid back, the building keeps what it had."""
    monkeypatch.setattr(config, "WORKS_QUEUE_WAIT_TURNS", 9)
    assert config.WORKS_QUEUE_WAIT_TURNS > config.WORKS_STALL_TURNS
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch)
    wr["needs"][GOOD] = wr["total"][GOOD] = 1000.0
    wb["paid"] = 37.0                                         # what the rebuild had drawn before it came to wait
    out = []
    for t in range(1, 10):
        others = sum(a.gold for a in e.agents if a not in (rep, seller))
        out += [(t, x["work"], x["why"], x["description"]) for x in _turn(e, seller, [rep, reb], 0.25, t)]
        # the turn moves the repair's purchase and nothing else: no peso to or from anyone for the strike
        assert sum(a.gold for a in e.agents if a not in (rep, seller)) == others
    assert [(x[0], x[1], x[2]) for x in out] == [(9, "rebuild", "stalled")]
    assert "9 vueltas sin avanzar" in out[0][3] and "(37 pesos perdidos)" in out[0][3]
    assert wb not in e.obras.works and wb not in reb.open_works
    b = reb.workshops[0]
    assert b.condition == "razed" and b.work is None and obras.cooling_down(b, 9) == config.WORKS_ABANDON_COOLDOWN_TURNS
    assert reb.gold == 50_000.0                               # it bought nothing and was paid nothing back


def test_with_the_switch_off_nothing_waits_and_the_stall_rule_is_todays(monkeypatch):
    stall = int(config.WORKS_STALL_TURNS)
    e, seller, rep, reb, wr, wb = _two_works(monkeypatch, on=False)
    for t in (1, 2, 3):                                       # in proportion: each gets its sliver, which is progress
        assert _turn(e, seller, [rep, reb], 0.25, t) == []
        assert e.market.queue_waited == set() and not any(o.lots for o in e.market.buy_orders)
    assert wr["waiting"] == 0 and wb["waiting"] == 0 and wb["last_progress"] == 3
    out = []
    for t in range(4, 4 + stall):
        out += [(t, ev["work"], ev["description"]) for ev in _turn(e, seller, [rep, reb], 0.0, t)]
    assert sorted(x[:2] for x in out) == [(3 + stall, "rebuild"), (3 + stall, "repair")]
    assert all("{} vueltas sin avanzar".format(stall) in x[2] for x in out)   # the line as it was


def _after_the_fire(monkeypatch, on, seed=1700):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "WORKS_QUEUE_ON", on)
    return SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")


def test_after_the_fire_no_rebuild_is_abandoned_for_waiting(monkeypatch):
    """Seed 1700, the 1586 start, 40 turns: with the queue as first built 12 rebuilds were struck by the stall
    rule while they waited. Now none is, all 13 are done, and no peso goes unexplained."""
    e = _after_the_fire(monkeypatch, True)
    done = gone = waited = 0
    for _ in range(40):
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        done += sum(1 for ev in log["events"] if ev.get("kind") == "work_done" and ev.get("work") == "rebuild")
        gone += sum(1 for ev in log["events"] if ev.get("kind") == "work_abandoned" and ev.get("work") in ("rebuild", "repair", "new"))
        waited = max([waited] + [int(w.get("waiting", 0)) for w in e.obras.works])
    assert (done, gone) == (13, 0) and waited > config.WORKS_STALL_TURNS


def test_a_run_saved_with_works_waiting_runs_on_the_same(tmp_path, monkeypatch):
    import json
    straight = _after_the_fire(monkeypatch, True)
    for _ in range(22):
        straight.run_turn()
    e = _after_the_fire(monkeypatch, True)
    for _ in range(8):
        e.run_turn()
    waiting = {w["id"]: w["waiting"] for w in e.obras.works if w.get("waiting")}
    assert len(waiting) >= 3 and max(waiting.values()) >= 3            # saved in mid-queue
    path = str(tmp_path / "queue.world")
    e.save(path)
    loaded = SimEngine.load(path)
    assert {w["id"]: w["waiting"] for w in loaded.obras.works if w.get("waiting")} == waiting
    for _ in range(14):
        loaded.run_turn()
    assert json.dumps(loaded.log[8:], sort_keys=True, default=str) == json.dumps(straight.log[8:], sort_keys=True, default=str)
    key = lambda s: sorted((w["id"], w["waiting"], w["last_progress"], round(sum(w["needs"].values()), 6)) for w in s.obras.works)
    assert key(loaded) == key(straight)
    assert [(a.name, round(a.gold, 6)) for a in loaded.agents] == [(a.name, round(a.gold, 6)) for a in straight.agents]


@pytest.mark.parametrize("stage,kind", [("finisher", "workshop"), ("processor", "mill"), ("farm", "farm")])
def test_a_players_new_building_after_the_fire_comes_into_service_with_the_queue_on(stage, kind, monkeypatch):
    """tests/core/test_obras.py::test_a_player_building_with_the_default_budget_comes_into_service, its 1586
    cases, with the switch on whatever config says: with the queue as first built the work was struck on turn 6."""
    monkeypatch.setattr(config, "PLAYER_LICENCE_ON", False)      # the building, not its licence (as in test_obras)
    e = _after_the_fire(monkeypatch, True)
    e.add_player("Don Diego", "comerciante")
    e.player.gold = obras.cost(obras.plan(kind, config.BUILD_NEW_MATERIAL, "new")) + 250.0
    pb = e.add_player_building("maize" if stage == "farm" else "grain", stage, operating_budget=200.0)
    for _ in range(40):
        e.run_turn()
        if pb.agent.buildings:
            break
    assert len(pb.agent.buildings) == 1 and obras.condition_of(pb.agent.buildings[0]) == "sound"
    assert not any(ev.get("house") == pb.agent.name for L in e.log for ev in L["events"] if ev.get("kind") == "work_abandoned")


def test_with_the_switch_off_a_city_after_the_fire_knows_nothing_of_the_queue(monkeypatch):
    """Off is the build before (the golden run holds its figures; the journal, the hash of five worlds against
    main): no bid carries a lot, no work waits, and a work is struck after WORKS_STALL_TURNS as it was."""
    e = _after_the_fire(monkeypatch, False)
    for _ in range(12):
        e.run_turn()
        assert not any(o.lots for o in e.market.buy_orders)
        assert not getattr(e.market, "queue_waited", None)
        assert all(not w.get("waiting") for w in e.obras.works)


def test_the_orders_note_counts_the_works_that_stand_ahead(monkeypatch):
    """With the queue a repair waits for the repairs that lack no more than it, not for every rebuild; a
    rebuild for every repair and for the rebuilds that lack no more. Off: every other work, as before."""
    from c1600.orders import agent_actions as aa
    e, seller, (rep, reb, small, me) = _city(4, monkeypatch, True)
    w_rep, w_reb, w_small = _work(e, rep, "repair"), _work(e, reb, "rebuild"), _work(e, small, "repair")
    w_small["needs"][GOOD] = 2.0
    for a in e.agents:
        a.inventory[GOOD] = 0.0
    e.town.endowment[GOOD] = 0.0
    need_rep, need_reb = w_rep["needs"][GOOD], w_reb["needs"][GOOD]
    ask = {GOOD: need_rep}                                               # a work that asks as much lime as the repair
    assert aa.materials_queue(e, me, ask, "repair")[2] == pytest.approx(need_rep + 2.0)          # the two repairs
    assert aa.materials_queue(e, me, {GOOD: 1.0}, "repair") is None      # it lacks least: nobody stands ahead
    assert aa.materials_queue(e, me, {GOOD: need_reb}, "rebuild")[2] == pytest.approx(need_rep + 2.0 + need_reb)
    assert aa.materials_queue(e, me, ask, "rebuild")[2] == pytest.approx(need_rep + 2.0)          # the rebuild lacks more
    assert aa.materials_queue(e, me, ask)[2] == pytest.approx(need_rep + 2.0 + need_reb)          # no kind named: all
    monkeypatch.setattr(config, "WORKS_QUEUE_ON", False)
    assert aa.materials_queue(e, me, ask, "repair")[2] == pytest.approx(need_rep + 2.0 + need_reb)
