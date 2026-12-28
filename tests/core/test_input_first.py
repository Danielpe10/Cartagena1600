# -*- coding: utf-8 -*-
"""A maker's input for this turn's run is served before the equal bids (config.INPUT_BID_FIRST).

The lime works burns stone, and every stone work in the city wants lime. Its bid for stone stood beside
theirs at the same ceiling and took its share in proportion (market.tie_share): 2 to 8 asked beside
several hundred, about half a stone a turn after the fire of 1586, so the works that waited on lime kept
the lime works idle. docs/core/ECONOMY_JOURNAL.md, 2026-12-28 (the stone review).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import obras

QUARRY, KILN = "Cantera de Tierrabomba", "Calera de la Bahía"


def _engine(monkeypatch, seed=1700, start_1586=False):
    monkeypatch.setattr(config, "START_1586_THIRDS", start_1586)
    return SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")


def _house(e, name):
    return next(a for a in e.agents if a.name == name)


def _book(e, offer, bids):
    """An empty market with one offer of stone by the quarry and these bids: (house, units, max price, first)."""
    m = e.market
    m.sell_orders, m.buy_orders, m.turn = [], [], 1
    quarry = _house(e, QUARRY)
    quarry.inventory["piedra"] = float(offer)
    m.post_sell_order(quarry.id, "piedra", float(offer), 2.0)
    held = {}
    for a, qty, price, first in bids:
        a.gold = max(a.gold, 5000.0)
        held[a.name] = float(a.inventory.get("piedra", 0.0))
        m.post_buy_order(a.id, a.name, "piedra", qty, price, first=first)
    e.records = m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, 1)
    return {a.name: a.inventory.get("piedra", 0.0) - held[a.name] for a, _q, _p, _f in bids}


def _three(e):
    kiln = _house(e, KILN)
    others = [a for a in e.agents if hasattr(a, "buildings") and a.name not in (QUARRY, KILN)][:2]
    return kiln, others[0], others[1]


# --------------------------------------------------------------------------- the market
def test_a_makers_run_is_served_before_the_equal_bids(monkeypatch):
    e = _engine(monkeypatch)
    kiln, a, b = _three(e)
    got = _book(e, 10, [(a, 49, 4.4, 0.0), (kiln, 8, 4.4, 2.0), (b, 49, 4.4, 0.0)])
    # its 2 first, whole; the other 6 of its bid share the 8 left with the works, in proportion
    assert got[kiln.name] == pytest.approx(2.0 + 8.0 * 6 / 104)
    assert got[a.name] == pytest.approx(8.0 * 49 / 104) and got[b.name] == pytest.approx(8.0 * 49 / 104)
    assert sum(got.values()) == pytest.approx(10.0)
    mine = [r for r in e.records if r.buyer == kiln.name]                # its first units and the rest: one trade
    assert len(mine) == 1 and mine[0].quantity == pytest.approx(got[kiln.name])
    assert sum(r.quantity for r in e.records) == pytest.approx(10.0) and len(e.records) == 3


def test_with_the_switch_off_the_bid_takes_its_share_as_before(monkeypatch):
    e = _engine(monkeypatch)
    monkeypatch.setattr(config, "INPUT_BID_FIRST", False)
    kiln, a, b = _three(e)
    got = _book(e, 10, [(a, 49, 4.4, 0.0), (kiln, 8, 4.4, 2.0), (b, 49, 4.4, 0.0)])
    assert got[kiln.name] == pytest.approx(10.0 * 8 / 106)               # 0.75 of a stone: the defect
    assert got[a.name] == pytest.approx(10.0 * 49 / 106)


def test_two_makers_share_an_offer_too_small_for_their_runs_and_the_works_get_none(monkeypatch):
    e = _engine(monkeypatch)
    kiln, a, b = _three(e)
    got = _book(e, 4, [(a, 6, 4.4, 6.0), (kiln, 2, 4.4, 2.0), (b, 49, 4.4, 0.0)])
    assert got[a.name] == pytest.approx(3.0) and got[kiln.name] == pytest.approx(1.0)
    assert got[b.name] == pytest.approx(0.0)


def test_a_higher_bid_is_still_served_before_a_lower_bids_first_units(monkeypatch):
    e = _engine(monkeypatch)
    kiln, a, _b = _three(e)
    got = _book(e, 3, [(kiln, 8, 4.0, 2.0), (a, 3, 4.4, 0.0)])
    assert got[a.name] == pytest.approx(3.0) and got[kiln.name] == pytest.approx(0.0)


def test_the_whole_offer_goes_out_when_it_covers_every_bid(monkeypatch):
    e = _engine(monkeypatch)
    kiln, a, b = _three(e)
    got = _book(e, 100, [(a, 20, 4.4, 0.0), (kiln, 8, 4.4, 2.0), (b, 30, 4.4, 0.0)])
    assert got == {a.name: pytest.approx(20.0), kiln.name: pytest.approx(8.0), b.name: pytest.approx(30.0)}
    order = next(o for o in e.market.buy_orders if o.buyer_name == kiln.name)
    assert order._filled == pytest.approx(8.0) and order.remaining == pytest.approx(0.0)    # one bid in the book, filled once


# --------------------------------------------------------------------------- what a house asks first
def test_the_lime_works_asks_first_for_one_turns_run_less_what_it_holds(monkeypatch):
    e = _engine(monkeypatch)
    kiln = _house(e, KILN)
    works = kiln.buildings[0]
    works.workers = 6                                   # three batches of two hands: six stone a turn
    kiln.inventory["cal"] = 0.0
    for held, want in ((0.0, 6.0), (4.0, 2.0), (6.0, 0.0), (20.0, 0.0)):
        kiln.inventory["piedra"] = held
        assert kiln.input_first("piedra") == pytest.approx(want), held
    kiln.inventory["piedra"] = 0.0
    assert kiln.input_first("piedra") <= sum(b.desired_purchase("piedra") for b in kiln.buildings)
    assert kiln.input_first("cal") == 0.0 and kiln.input_first("cut_timber") == 0.0    # not its inputs
    assert _house(e, QUARRY).input_first("piedra") == 0.0                              # the quarry burns none
    kiln.inventory["cal"] = 500.0                       # its own lime unsold: it buys no stone, so none first
    assert sum(b.desired_purchase("piedra") for b in kiln.buildings) == 0.0
    assert kiln.input_first("piedra") == 0.0
    kiln.inventory["cal"] = 0.0
    works.condition = "razed"                           # a razed works burns nothing
    assert kiln.input_first("piedra") == 0.0


def test_the_bid_it_posts_carries_its_run_and_only_for_a_building_material(monkeypatch):
    e = _engine(monkeypatch)
    kiln = _house(e, KILN)
    kiln.buildings[0].workers = 6
    kiln.inventory["piedra"], kiln.inventory["cal"] = 0.0, 0.0
    e.market.buy_orders = []
    kiln.post_buy_orders(e.market)
    bid = next(o for o in e.market.buy_orders if o.good == "piedra")
    assert bid.first == pytest.approx(6.0) and bid.quantity >= 6.0
    assert all(o.first == 0.0 for o in e.market.buy_orders if o.good not in config.MARKET_TIE_SHARE_GOODS)
    monkeypatch.setattr(config, "INPUT_BID_FIRST", False)
    e.market.buy_orders = []
    kiln.post_buy_orders(e.market)
    assert all(o.first == 0.0 for o in e.market.buy_orders)


def test_a_house_with_a_work_open_puts_only_its_run_first_not_the_works_stone(monkeypatch):
    e = _engine(monkeypatch)
    kiln = _house(e, KILN)
    works = kiln.buildings[0]
    works.workers = 2
    kiln.inventory["piedra"], kiln.inventory["cal"] = 0.0, 0.0
    works.condition, works.material = "damaged", "stone"
    e.obras.open(kiln, works, "repair", "stone", 1)
    assert obras.want(kiln, "piedra") > 0
    e.market.buy_orders = []
    kiln.post_buy_orders(e.market)
    bid = next(o for o in e.market.buy_orders if o.good == "piedra")
    assert bid.first == pytest.approx(2.0)                               # one batch's stone
    assert bid.quantity > bid.first + obras.want(kiln, "piedra") - 1e-6    # the repair's stone waits its turn with the rest


# --------------------------------------------------------------------------- the city after the fire
def _lime_and_stone(monkeypatch, on, seed, turns=20):
    monkeypatch.setattr(config, "INPUT_BID_FIRST", on)
    e = _engine(monkeypatch, seed=seed, start_1586=True)
    kiln = _house(e, KILN)
    lime = idle = 0.0
    unexplained = 0.0
    works_stone = 0.0
    for _t in range(turns):
        log = e.run_turn()
        made = float(kiln.buildings[0].production_this_turn.get("cal", 0.0))
        lime += made
        idle += 1.0 if made <= 0 else 0.0
        unexplained = max(unexplained, abs(log["flows"]["unexplained"]))
        works_stone += sum(t["qty"] for t in log["trades"] if t["resource"] == "piedra" and t["buyer"] != KILN)
    return lime, idle, unexplained, works_stone


@pytest.mark.parametrize("seed", [1700, 42])
def test_after_the_fire_the_lime_works_burns_and_the_works_still_get_their_stone(monkeypatch, seed):
    off = _lime_and_stone(monkeypatch, False, seed)
    on = _lime_and_stone(monkeypatch, True, seed)
    assert on[0] >= 1.5 * off[0], (on, off)             # lime made in twenty turns
    assert on[1] < off[1]                                # fewer turns with the kiln cold
    assert on[2] < 1.0 and off[2] < 1.0                  # money stays explained
    assert on[3] >= 0.6 * off[3]                         # the works keep most of the stone (0.74 and 0.78 when written)
