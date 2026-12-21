"""Three fixes from the study of why houses fail (docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md):
the Crown buys a mine's dust (E65), a merchant with no ship trades nothing until it buys
one (E66), and a glutted and starved building lays off its idle hands at once (E67)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import golden
from types import SimpleNamespace

from c1600.houses.merchant import CargoShipment, Merchant
from c1600.sim import config
from c1600.sim.resources import BASE_PRICES, RECIPES


@pytest.fixture()
def world():
    from c1600.sim.engine import SimEngine
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        yield e


def _mine(e):
    return next(a for a in e.agents if a.name.startswith("Minas"))


# ── E65: the Crown buys dust ────────────────────────────────────────────────

def test_the_crown_buys_a_mines_dust_at_four_fifths_and_pays_from_outside(world):
    mine = _mine(world)
    assert "farm" in mine.licenses
    for a in world.agents:                                   # no bars or coin to take the budget first
        a.inventory["gold_bar"] = a.inventory["gold_coin"] = 0.0
    mine.inventory["gold_dust"] = 100.0
    gold, net = mine.gold, world.ledger.net_outside
    records = world.market.crown_purchases(world.agents, 2)
    price = BASE_PRICES["gold_dust"] * config.CROWN_BUYS["gold_dust"]
    bought = sum(r.quantity for r in records if r.resource == "gold_dust" and r.seller == mine.name)
    assert bought == int(config.CROWN_GOLD_BUDGET_PER_TURN // price)        # the budget is the limit
    assert mine.inventory["gold_dust"] == 100.0 - bought
    assert mine.gold - gold == pytest.approx(bought * price)
    assert world.ledger.net_outside - net == pytest.approx(bought * price)   # money from the Crown, named


def test_bars_come_before_dust_from_the_same_budget(world):
    mine = _mine(world)
    smelter = next(a for a in world.agents if "industry" in getattr(a, "licenses", ()) and not a.bankrupt)
    for a in world.agents:
        a.inventory["gold_bar"] = a.inventory["gold_coin"] = 0.0
    smelter.inventory["gold_bar"] = 100.0
    mine.inventory["gold_dust"] = 100.0
    records = world.market.crown_purchases(world.agents, 2)
    kinds = [r.resource for r in records]
    assert kinds[0] == "gold_bar" and "gold_bar" not in kinds[kinds.index("gold_dust"):]   # bars first, then dust
    bar = BASE_PRICES["gold_bar"] * config.CROWN_BUYS["gold_bar"]
    dust = BASE_PRICES["gold_dust"] * config.CROWN_BUYS["gold_dust"]
    bars = int(config.CROWN_GOLD_BUDGET_PER_TURN // bar)
    assert sum(r.quantity for r in records if r.resource == "gold_bar") == bars
    assert sum(r.quantity for r in records if r.resource == "gold_dust") == int((config.CROWN_GOLD_BUDGET_PER_TURN - bars * bar) // dust)


def test_dust_held_by_a_house_without_a_farm_licence_is_not_bought(world):
    trader = next(a for a in world.agents if isinstance(a, Merchant))
    for a in world.agents:
        a.inventory["gold_bar"] = a.inventory["gold_coin"] = a.inventory["gold_dust"] = 0.0
    trader.inventory["gold_dust"] = 50.0
    assert world.market.crown_purchases(world.agents, 2) == []


# ── E66: no ship, no trade ──────────────────────────────────────────────────

def test_a_merchant_whose_ships_are_all_taken_embarks_nothing(world):
    m = next(a for a in world.agents if isinstance(a, Merchant) and not a.bankrupt)
    m.lose_ships(m.ships_owned)
    assert m.ships_owned == 0 and m.max_shipments == 0
    assert m._total_ship_upkeep() == 0.0
    m.gold = config.MERCHANT_SHIP_REPLACE_COST + config.MERCHANT_SHIP_REPLACE_KEEP - 1.0   # too poor to buy one
    good = next(iter(m.preferred_goods))
    m.inventory[good] = 10.0
    cargo = len(m.cargo)
    assert m.desired_purchase(good) == 0.0                   # buys nothing to ship
    m.decide_trade(world.market, world.world, governor=world.governor, fleet_manager=world.fleet_manager)
    assert len(m.cargo) <= cargo                              # nothing new embarked
    assert m.inventory[good] == 10.0
    assert m.ships_owned == 0                                 # 599 does not buy a ship and keep 300


def test_a_rich_merchant_with_no_ship_buys_one_when_it_trades(world):
    m = next(a for a in world.agents if isinstance(a, Merchant) and not a.bankrupt)
    m.lose_ships(m.ships_owned)
    m.gold = 5_000.0
    m.decide_trade(world.market, world.world, governor=world.governor, fleet_manager=world.fleet_manager)
    assert m.ships_owned == 1 and m.max_shipments >= 1


def _shipment(direction):
    return CargoShipment(resource="hides", quantity=5.0, origin="cartagena", destination="habana",
                         turns_left=3, buy_price=2.0, route_key="x", direction=direction)


def test_a_pirate_capture_takes_the_ship_its_cargo_and_the_ransom(world, monkeypatch):
    m = next(a for a in world.agents if isinstance(a, Merchant) and not a.bankrupt)
    m._set_ships(1)
    m.cargo = [_shipment("export"), _shipment("return_import")]
    attack = {"severity": "capture", "msg": "", "merchant": m.name, "ships_lost": 1,
              "treasury_cost": config.PIRATE_CAPTURE_RANSOM}
    monkeypatch.setattr(world, "fleet_manager", SimpleNamespace(fleets=[SimpleNamespace(attack_log=[attack])]))
    world.governor.treasury = 1_000.0
    log = {"events": []}
    world._pirate_attacks(log)
    assert m.ships_owned == 0 and m.max_shipments == 0
    assert [s.direction for s in m.cargo] == ["export", "return_import"]   # cargo at sea sails on, ransomed
    assert world.governor.treasury == pytest.approx(1_000.0 - config.PIRATE_CAPTURE_RANSOM)
    assert log["events"][0]["name"] == "PIRATA_CAPTURE"


def test_a_fleet_with_no_ship_pays_no_ransom():
    import random
    from c1600.systems import fleet as fleet_mod
    for seed in range(200):                                   # whatever the roll, nothing to capture, no ransom
        f = fleet_mod.Fleet(fleet_id="f", merchant_name="m", ships=0, state=fleet_mod.SAILING, origin="cartagena",
                            destination="habana", route_key="x", cargo_good="hides", cargo_qty=5.0, cargo_value=10.0,
                            turns_initial=3, turns_remaining=2, origin_lat=0.0, origin_lon=0.0, dest_lat=1.0, dest_lon=1.0)
        r = fleet_mod.resolve_pirate_attack(f, random.Random(seed))
        assert r["ships_lost"] == 0 and r["treasury_cost"] == 0.0


def test_a_merchant_with_no_ship_buys_one_when_it_can_and_pays_the_builders(world):
    m = next(a for a in world.agents if isinstance(a, Merchant) and not a.bankrupt)
    m.lose_ships(m.ships_owned)
    m.gold = config.MERCHANT_SHIP_REPLACE_COST + config.MERCHANT_SHIP_REPLACE_KEEP + 50.0
    stratum = config.PAY_STRATUM["construction"]
    pending = world.ledger.pending[stratum]
    msg = m.replace_ship()
    assert msg and m.ships_owned == 1 and m.max_shipments >= 1
    assert m.gold == pytest.approx(config.MERCHANT_SHIP_REPLACE_KEEP + 50.0)
    assert world.ledger.pending[stratum] - pending == pytest.approx(config.MERCHANT_SHIP_REPLACE_COST)
    assert m.replace_ship() is None                           # one ship is enough to trade again


def test_losing_one_ship_of_two_keeps_trading(world):
    m = next(a for a in world.agents if isinstance(a, Merchant) and not a.bankrupt)
    m.ships_owned = 2
    m.lose_ships(1)
    assert m.ships_owned == 1 and m.max_shipments >= 1


# ── E67: idle hands go at once ──────────────────────────────────────────────

def _glutted_starved_sawmill(e, workers=20):
    a = next(x for x in e.agents if x.name.startswith("Aserradero"))
    (b,) = a.buildings
    a.gold = 5_000.0
    b.workers, b._capacity_top, b._hire_lock = workers, 40, 2     # a hire-lock in force
    b._sold_out_streak = b._idle_streak = 0
    a.inventory["cut_timber"], a.inventory["timber_log"] = 100.0, 0.0
    a.sold_last_turn = {}
    return b


def test_idle_hands_are_laid_off_at_once_past_the_lock(world, monkeypatch):
    monkeypatch.setattr(config, "IDLE_HANDS_GO_AT_ONCE", True)
    b = _glutted_starved_sawmill(world)
    b.decide_hiring(world.town)
    crew = max(1, int(RECIPES[b.chain.intermediate]["workers"]))
    assert b.workers == crew                                  # down to one crew in one decision
    assert b._hire_lock == config.WORKER_COMMIT_TURNS


def test_without_the_switch_idle_hands_wait_for_the_lock(world, monkeypatch):
    monkeypatch.setattr(config, "IDLE_HANDS_GO_AT_ONCE", False)
    b = _glutted_starved_sawmill(world)
    b.decide_hiring(world.town)
    assert b.workers == 20                                    # locked: nobody goes this turn
    b._hire_lock = 0
    b.decide_hiring(world.town)
    assert b.workers == 20 - config.MAX_WORKER_CHANGE_PER_TURN


def test_gold_stress_alone_waits_for_the_lock(world, monkeypatch):
    monkeypatch.setattr(config, "IDLE_HANDS_GO_AT_ONCE", True)
    b = _glutted_starved_sawmill(world)
    b.owner.inventory["cut_timber"], b.owner.inventory["timber_log"] = 0.0, 500.0   # neither glutted nor starved
    b.owner.gold = 1.0                                       # but short of money: the slow rule, held by the lock
    b.decide_hiring(world.town)
    assert b.workers == 20


def test_a_workshop_lays_off_its_idle_hands_at_once(world, monkeypatch):
    monkeypatch.setattr(config, "IDLE_HANDS_GO_AT_ONCE", True)
    ws = next(w for a in world.agents for w in getattr(a, "workshops", []) or [] if not a.bankrupt)
    fin = ws.chain.finished
    ws.owner.gold = 5_000.0
    ws.workers, ws._capacity_top, ws._hire_lock = 12, 30, 2
    for g in RECIPES[fin]["inputs"]:
        ws.inventory[g] = 0.0
    ws.inventory[fin] = 1_000.0
    ws.decide_hiring(world.town)
    assert ws.workers == max(1, int(RECIPES[fin]["workers"]))


def test_a_glut_alone_lays_off_nobody(world, monkeypatch):
    monkeypatch.setattr(config, "IDLE_HANDS_GO_AT_ONCE", True)
    b = _glutted_starved_sawmill(world)
    b.owner.inventory["timber_log"] = 500.0                  # inputs in hand: not starved
    b.decide_hiring(world.town)
    assert b.workers == 20
