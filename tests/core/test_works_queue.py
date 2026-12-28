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
from c1600.systems.market import OrderEntry, queue_share, tie_share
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


def test_a_tie_goes_to_the_bid_that_stands_first_and_the_market_rotates_who_that_is():
    a, b = (6.0, [[0, 6.0, 6.0]]), (6.0, [[0, 6.0, 6.0]])
    assert queue_share([a, b], 4.0)[0] == pytest.approx([4.0, 0.0])
    assert queue_share([a, b], 9.0)[0] == pytest.approx([6.0, 3.0])
    e, seller, (h1, h2) = _city(2)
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
            assert bid.lots == [[0, pytest.approx(w["needs"][GOOD]), pytest.approx(bid.quantity)]]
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
