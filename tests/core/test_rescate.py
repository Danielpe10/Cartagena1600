# -*- coding: utf-8 -*-
"""The same 1586 start for every house, and the ransom's lenient debt (c1600/systems/rescate.py,
obras._thirds_by_house; docs/world/PROLOGUE_1585.md §6-§7, rulings N3-N10)."""
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."))

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.houses.merchant import Merchant
from c1600.systems import obras, rescate


def _world(monkeypatch, same=True, seed=1700, **cfg):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "START_1586_SAME_FOR_ALL", same)
    for k, v in cfg.items():
        monkeypatch.setattr(config, k, v)
    return SimEngine(scenario="cartagena_1600", seed=seed, verbose=False)


def test_it_is_off_by_default():
    assert config.START_1586_SAME_FOR_ALL is False


def test_off_the_1586_start_is_todays(monkeypatch):
    sim = _world(monkeypatch, same=False)
    assert sim.rescate is None
    assert len({round(a.gold) for a in sim.agents}) > 1                 # houses keep their own cash
    drawn = {}
    for b, cond in sim.burned_1586:
        drawn.setdefault(cond, 0)
        drawn[cond] += 1
    assert drawn.get("sound", 0) > 0                                     # today some buildings are spared the fire
    log = sim.run_turn()
    assert "rescate" not in log


@pytest.mark.parametrize("seed", [1700, 42])
def test_every_house_is_hit_and_the_makers_keep_their_kilns(monkeypatch, seed):
    sim = _world(monkeypatch, seed=seed)
    for a in sim.agents:
        drawn = [b for b in getattr(a, "buildings", None) or [] if not obras.spared_1586(b)]
        if drawn:
            assert any(obras.condition_of(b) != "sound" for b in drawn), a.name
            n = len(drawn)
            razed = sum(1 for b in drawn if obras.condition_of(b) == "razed")
            assert razed == int(n / 3.0 + 0.5), a.name                   # a third, rounded half up
        for b in getattr(a, "buildings", None) or []:
            if obras.spared_1586(b):
                assert obras.condition_of(b) == "sound", a.name           # ruling N5


def test_every_house_starts_with_the_same_purse_no_stock_and_an_equal_share(monkeypatch):
    sim = _world(monkeypatch)
    share = config.RANSOM_1586_SHARE
    for a in sim.agents:
        purse = config.START_1586_SEA_PURSE if isinstance(a, Merchant) else config.START_1586_PURSE
        assert a.gold == purse
        assert a.gold_history == [purse]
        assert sum((a.inventory or {}).values()) == 0
        assert sim.rescate.owed_by(a.name) == share
    assert sim.rescate.total_owed() == pytest.approx(share * len(sim.agents))


def test_nothing_is_paid_in_the_grace(monkeypatch):
    sim = _world(monkeypatch)
    owed = sim.rescate.total_owed()
    for _ in range(config.RANSOM_1586_GRACE_TURNS):
        log = sim.run_turn()
        assert log["rescate"]["paid"] == 0.0
    assert sim.rescate.total_owed() == owed


def _house(gold, name="Casa X", last_cost=10.0):
    return SimpleNamespace(name=name, gold=gold, _last_cost=last_cost, bankrupt=False, id=1)


def test_a_house_pays_only_from_its_gain_and_keeps_its_working_cash():
    book = rescate.RansomBook(["Casa X"], 300.0)
    t = config.RANSOM_1586_GRACE_TURNS + 1
    keep = config.RANSOM_1586_KEEP_TURNS * max(10.0, config.RULE_WORKS_MIN_RUNNING_COST)
    assert book.due(_house(5000.0), 0.0, t) == 0.0                     # gained nothing: pays nothing
    assert book.due(_house(5000.0), -50.0, t) == 0.0                   # lost: pays nothing
    assert book.due(_house(5000.0), 100.0, t - 1) == 0.0               # still in the grace
    assert book.due(_house(5000.0), 100.0, t) == pytest.approx(config.RANSOM_1586_SURPLUS_SHARE * 100.0)
    assert book.due(_house(keep + 5.0), 100.0, t) == pytest.approx(5.0)   # never below the working cash
    assert book.due(_house(keep - 1.0), 100.0, t) == 0.0
    assert book.due(_house(1e6), 1e6, t) == 300.0                      # never more than is owed


def test_a_payment_goes_to_the_real_caja_and_moves_no_money_out_of_the_city(monkeypatch):
    sim = _world(monkeypatch)
    a = next(x for x in sim.agents if not isinstance(x, Merchant))     # owes no Seville cargo
    start = {x.id: x.gold for x in sim.agents}
    a.gold += 400.0                                                      # a good turn
    before, treasury = sim.money_stock(), sim.governor.treasury
    log = {"events": []}
    paid = rescate.collect(sim, config.RANSOM_1586_GRACE_TURNS + 1, start, log)
    assert paid == pytest.approx(config.RANSOM_1586_SURPLUS_SHARE * 400.0)
    assert sim.governor.treasury == pytest.approx(treasury + paid)
    assert sim.money_stock() == pytest.approx(before)
    assert sim.rescate.owed_by(a.name) == pytest.approx(config.RANSOM_1586_SHARE - paid)
    assert log["rescate"]["paid"] == pytest.approx(paid)


def test_what_is_left_is_forgiven_on_the_forgiving_turn(monkeypatch):
    sim = _world(monkeypatch, RANSOM_1586_GRACE_TURNS=1, RANSOM_1586_FORGIVE_TURN=4)
    for _ in range(4):
        log = sim.run_turn()
    assert sim.rescate.total_owed() == 0.0
    assert sim.rescate.forgiven_turn == 4
    assert sim.rescate.forgiven + sim.rescate.total_paid() == pytest.approx(
        config.RANSOM_1586_SHARE * len(sim.agents), abs=0.1)
    if sim.rescate.forgiven > 0:
        assert any(e.get("name") == "RESCATE_PERDONADO" for e in log["events"])
    log = sim.run_turn()
    assert log["rescate"]["paid"] == 0.0                                # nothing is collected after


def test_the_same_seed_gives_the_same_start(monkeypatch):
    a = _world(monkeypatch)
    b = _world(monkeypatch)
    assert [(x.name, obras.condition_of(y)) for x in a.agents for y in getattr(x, "buildings", None) or []] == \
           [(x.name, obras.condition_of(y)) for x in b.agents for y in getattr(x, "buildings", None) or []]


def test_a_save_carries_the_debt(monkeypatch, tmp_path):
    sim = _world(monkeypatch, RANSOM_1586_GRACE_TURNS=1)
    for _ in range(3):
        sim.run_turn()
    path = str(tmp_path / "w.sav")
    sim.save(path)
    sim2 = SimEngine.load(path)
    assert sim2.rescate.owed == sim.rescate.owed
    assert sim2.rescate.paid == sim.rescate.paid


def test_a_house_that_trades_by_sea_holds_the_sea_purse_and_loses_its_stock(monkeypatch):
    sim = _world(monkeypatch, same=False)
    merchants = [a for a in sim.agents if isinstance(a, Merchant)]
    assert merchants
    merchants[0].inventory["cloth"] = 50.0                               # stock in the city when it burned
    rescate.start(sim)
    for m in merchants:
        assert m.gold == config.START_1586_SEA_PURSE
        assert sum(m.inventory.values()) == 0


def test_the_working_cash_counts_a_bad_turns_inputs_not_only_wages():
    a = SimpleNamespace(name="Casa de Moneda", gold=2000.0, _last_cost=10.0, bankrupt=False, id=1,
                        gold_history=[1500.0, 1200.0, 1350.0, 1400.0])    # a fall of 300 two turns ago
    assert rescate.working_cash(a) == pytest.approx(config.RANSOM_1586_KEEP_TURNS * 300.0)
    n = config.RANSOM_1586_LOOKBACK_TURNS
    a.gold_history = [1800.0, 1500.0] + [1500.0 + i for i in range(1, n + 1)]   # a fall of 300, n+1 turns ago
    assert rescate.working_cash(a) == pytest.approx(                    # out of the look-back: not counted
        config.RANSOM_1586_KEEP_TURNS * config.RULE_WORKS_MIN_RUNNING_COST)
    a.gold_history = [1800.0, 1500.0] + [1500.0 + i for i in range(1, n)]       # n turns ago: still counted
    assert rescate.working_cash(a) == pytest.approx(config.RANSOM_1586_KEEP_TURNS * 300.0)


def test_a_payment_keeps_the_cash_for_a_bad_turns_inputs():
    """Tomas's re-check: due() itself must keep back what a bad turn cost, not only wages."""
    book = rescate.RansomBook(["Casa de Moneda"], 300.0)
    t = config.RANSOM_1586_GRACE_TURNS + 1
    keep = config.RANSOM_1586_KEEP_TURNS * 300.0                         # a fall of 300 in the look-back
    a = SimpleNamespace(name="Casa de Moneda", gold=keep + 10.0, _last_cost=10.0, bankrupt=False, id=1,
                        gold_history=[1500.0, 1200.0, 1350.0, 1400.0])
    assert book.due(a, 400.0, t) == pytest.approx(10.0)                 # wages alone would let it pay 100
    a.gold = keep - 1.0
    assert book.due(a, 400.0, t) == 0.0


def test_a_bankrupt_house_pays_nothing_and_nothing_is_due_after_forgiveness():
    book = rescate.RansomBook(["Casa X"], 300.0)
    t = config.RANSOM_1586_GRACE_TURNS + 1
    broke = _house(5000.0)
    broke.bankrupt = True
    assert book.due(broke, 100.0, t) == 0.0
    book.forgiven_turn = t
    assert book.due(_house(5000.0), 100.0, t + 1) == 0.0


def test_the_ransom_is_paid_before_the_owners_draw_their_profit(monkeypatch):
    sim = _world(monkeypatch, RANSOM_1586_GRACE_TURNS=0)
    seen = []
    real = rescate.collect

    def spy(sim_, turn, gold_at_start, turn_log):
        seen.append(any(k.endswith(":house profits") for k in sim_.ledger.turn_home))
        return real(sim_, turn, gold_at_start, turn_log)

    monkeypatch.setattr(rescate, "collect", spy)
    for _ in range(3):
        sim.run_turn()
    assert seen == [False, False, False]


@pytest.mark.slow
@pytest.mark.parametrize("seed", [1700, 42])
def test_no_house_fails_because_of_the_ransom(monkeypatch, seed):
    """Ruling N7: a house bankrupt with the ransom is bankrupt without it too (40 turns)."""
    def broke(share):
        sim = _world(monkeypatch, seed=seed, RANSOM_1586_SHARE=share)
        for _ in range(40):
            sim.run_turn()
        return {a.name for a in sim.agents if a.bankrupt}
    assert broke(config.RANSOM_1586_SHARE) <= broke(0.0)


def test_each_house_that_trades_by_sea_gets_the_seville_cargo_on_credit(monkeypatch):
    """Q12 option 2 (Daniel 2026-12-13): goods from Seville, consigned to the house, owed at their cost there."""
    sim = _world(monkeypatch)
    merchants = sorted(a.name for a in sim.agents if isinstance(a, Merchant))
    assert merchants and sorted(sim.sevilla.owed) == merchants
    cost = sum(config.FOB_PRICES[g] * config.MERCHANT_IMPORT_COST_FACTOR * q for g, q in config.SEVILLA_1586_CARGO.items())
    assert all(v == pytest.approx(cost) for v in sim.sevilla.owed.values())
    lots = [i for i in sim._pending_imports if i.get("sevilla")]
    assert len(lots) == len(merchants) * len(config.SEVILLA_1586_CARGO)
    by_id = {a.id: a for a in sim.agents}
    assert all(isinstance(by_id[i["importer_id"]], Merchant) and i["upfront_cost"] == 0.0 for i in lots)
    assert all(i["arrive_turn"] == config.SEVILLA_1586_ARRIVE_TURN for i in lots)
    assert all(a.gold == rescate.purse_for(a) for a in sim.agents)     # nothing was paid for it


def test_the_seville_cargo_is_sold_in_the_city_to_its_house(monkeypatch):
    sim = _world(monkeypatch)
    merchants = [a for a in sim.agents if isinstance(a, Merchant)]
    for _ in range(config.SEVILLA_1586_ARRIVE_TURN):
        sim.run_turn()
    assert not [i for i in sim._pending_imports if i.get("sevilla")]  # all arrived
    sold = sum(m.sold_last_turn.get(g, 0.0) for m in merchants for g in config.SEVILLA_1586_CARGO)
    held = sum(m.inventory.get(g, 0.0) for m in merchants for g in config.SEVILLA_1586_CARGO)
    assert sold + held > 0                                              # sold to the city, or in the stockroom


def test_a_seville_repayment_leaves_the_city_after_the_ransom(monkeypatch):
    sim = _world(monkeypatch)
    m = next(a for a in sim.agents if isinstance(a, Merchant))
    m.gold_history = [m.gold]                                           # no bad turn behind it
    start = {x.id: x.gold for x in sim.agents}
    m.gold += 1000.0
    before, treasury = sim.money_stock(), sim.governor.treasury
    log = {"events": []}
    turn = config.RANSOM_1586_GRACE_TURNS + 1
    ransom = rescate.collect(sim, turn, start, log)
    to_seville = log["sevilla"]["paid"]
    share = config.RANSOM_1586_SURPLUS_SHARE
    assert ransom == pytest.approx(min(config.RANSOM_1586_SHARE, share * 1000.0))
    assert to_seville == pytest.approx(share * (1000.0 - ransom))       # from what is left of the gain
    assert sim.governor.treasury == pytest.approx(treasury + ransom)    # the ransom stays in the city
    assert sim.money_stock() == pytest.approx(before - to_seville)      # Seville's share leaves it
    assert sim.sevilla.owed_by(m.name) == pytest.approx(rescate.sevilla_cost() - to_seville)


def test_a_seville_repayment_is_a_named_flow(monkeypatch):
    """Every piece of eight repaid to Seville is booked to the outside (EXTERIOR): no money moves unnamed."""
    sim = _world(monkeypatch, seed=6)
    paid = 0.0
    for _ in range(20):
        log = sim.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        paid += log["sevilla"]["paid"]
        if log["sevilla"]["paid"] > 1.0:
            break
    assert paid > 1.0                                                   # a repayment was made and seen


def test_what_seville_is_still_owed_is_written_off_on_the_forgiving_turn(monkeypatch):
    sim = _world(monkeypatch, RANSOM_1586_GRACE_TURNS=1, RANSOM_1586_FORGIVE_TURN=4)
    for _ in range(4):
        log = sim.run_turn()
    assert sim.sevilla.total_owed() == 0.0 and sim.sevilla.forgiven_turn == 4
    n = len(sim.sevilla.paid)
    assert sim.sevilla.forgiven + sim.sevilla.total_paid() == pytest.approx(rescate.sevilla_cost() * n, abs=0.1)
    assert sim.run_turn()["sevilla"]["paid"] == 0.0


def test_no_seville_cargo_off_the_same_start(monkeypatch):
    sim = _world(monkeypatch, same=False)
    assert sim.sevilla is None and not [i for i in sim._pending_imports if i.get("sevilla")]
