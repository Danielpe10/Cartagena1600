"""Steady demand for building materials (rulings E72-E74, 2026-12-21;
docs/reviews/2026-12-21_c16-tracer_building-demand.md): the town's dwellings wear and are mended
from the royal depot; the well-off build and mend the town's shops; the wall is a longer line, and the
Crown mends its standing stretches."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import golden
from c1600.buildings.housing import HOUSING_TIERS
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import muralla, tiendas
from c1600.systems.market import OrderEntry

BILL = HOUSING_TIERS[0]


@pytest.fixture()
def world():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        yield e


# ── E72: the dwellings wear ─────────────────────────────────────────────────

def _wear(e, depot):
    g = e.governor
    g.built_structures = []
    g._ruin_owed = 0.0
    e.town.housing_capacity = 10_000
    e.town.endowment = dict(depot)
    e.town.crown_stock = {}
    actions = []
    g._housing_wear(e.town, actions)
    return actions


def test_the_dwellings_take_a_share_of_their_materials_from_the_depot_each_turn(world):
    _wear(world, {g: 1_000.0 for g in BILL.materials})
    for g, q in BILL.materials.items():
        want = q * 10_000 / BILL.capacity_units * config.HOUSING_WEAR_RATE
        assert world.town.endowment[g] == pytest.approx(1_000.0 - want)
    assert world.town.housing_capacity == 10_000          # mended: nothing lost


def test_what_the_depot_cannot_mend_falls_to_ruin(world):
    actions = _wear(world, {})
    assert world.town.housing_capacity == 10_000 - int(10_000 * config.HOUSING_WEAR_RATE)
    assert any("se pierden" in a for a in actions)


def test_the_governors_own_buildings_wear_by_their_own_bill(world):
    g = world.governor
    tier = HOUSING_TIERS[-1]
    world.town.endowment = {m: 1_000.0 for m in set(BILL.materials) | set(tier.materials)}
    g.built_structures = [{"tier": tier.name, "capacity": world.town.housing_capacity, "maintenance": 0.0}]
    g._housing_wear(world.town, [])
    assert set(g.housing_repairs) == {m for m, q in tier.materials.items() if q > 0}


def test_switched_off_nothing_wears(world, monkeypatch):
    monkeypatch.setattr(config, "HOUSING_WEAR_RATE", 0.0)
    _wear(world, {g: 1_000.0 for g in BILL.materials})
    assert all(world.town.endowment[g] == 1_000.0 for g in BILL.materials)


# ── E73: the shops ──────────────────────────────────────────────────────────

def _offers(e, qty=50.0, ask=3.0):
    out = []
    for g in config.TIENDAS_BILL:
        a = e.agents[0]
        a.inventory[g] = a.inventory.get(g, 0.0) + qty
        out.append(OrderEntry(a.id, g, qty, ask))
    return out


def test_the_town_starts_with_its_share_of_shops(world):
    assert world.tiendas.shops == int(world.town.population // config.TIENDAS_PEOPLE_PER_SHOP)


def test_the_well_off_build_a_shop_and_pay_the_sellers_from_their_purse(world):
    e, bk = world, world.tiendas
    bk.shops, bk.owed, bk.store, bk.building = 0, 0.0, {}, 0
    e.town.population = 1_000
    e.market.unsold = _offers(e)
    e.town.strata_gold["high"] = 5_000.0
    seller = e.agents[0]
    gold, money, pending = seller.gold, e.money_stock(), sum(e.ledger.pending.values())
    tl = {"trades": [], "events": []}
    tiendas.step(e, e.turn, tl)
    assert bk.shops == 1 and bk.built == 1
    bill = sum(config.TIENDAS_BILL.values()) * 3.0
    assert seller.gold - gold == pytest.approx(bill, rel=0.2)          # the asks, clamped by the market
    assert sum(e.ledger.pending.values()) - pending == pytest.approx(config.TIENDAS_LABOUR)
    assert e.money_stock() == pytest.approx(money)                      # inside the city
    assert all(t["buyer"] == tiendas.BUYER for t in tl["trades"])


def test_the_shops_are_mended_and_fall_when_nothing_can_be_bought(world):
    e, bk = world, world.tiendas
    e.town.population = bk.shops * config.TIENDAS_PEOPLE_PER_SHOP     # no new shops wanted
    e.market.unsold = []
    before = bk.shops
    for _ in range(int(config.TIENDAS_RUIN_BACKLOG / (before * config.TIENDAS_WEAR_RATE)) + 2):
        tiendas.step(e, e.turn, {"trades": [], "events": []})
    assert bk.shops < before and bk.ruined >= 1


def test_a_purse_that_is_empty_buys_nothing(world):
    e, bk = world, world.tiendas
    bk.building, e.town.population = 1, (bk.shops + 1) * config.TIENDAS_PEOPLE_PER_SHOP
    e.market.unsold = _offers(e)
    e.town.strata_gold["high"] = 0.0
    shops = bk.shops
    tiendas.step(e, e.turn, {"trades": [], "events": []})
    assert bk.shops == shops and e.town.strata_gold["high"] == 0.0


def test_switched_off_the_shops_do_nothing(world, monkeypatch):
    monkeypatch.setattr(config, "TIENDAS_ON", False)
    tl = {"trades": [], "events": []}
    tiendas.step(world, world.turn, tl)
    assert "tiendas" not in tl


# ── E74: the wall ───────────────────────────────────────────────────────────

def test_a_stretch_takes_brick_and_timber_with_its_stone(world):
    assert {"fired_brick", "cut_timber", "piedra", "cal"} <= set(muralla.stretch_plan(admin=True)["materials"])
    assert world.muralla.total == config.MURALLA_STRETCHES == 48


def test_the_crown_mends_a_stretch_that_has_stood_long_enough_and_it_stays_standing(world):
    e, m = world, world.muralla
    s = m.stretches[0]
    s["state"], s["built"], s["mode"] = "built", e.turn - config.MURALLA_REPAIR_EVERY, "administracion"
    tl = {"events": []}
    m._repairs(e, e.turn, tl["events"])
    assert len(m.repairs) == 1 and m.repairs[0]["n"] == s["n"]
    assert s["state"] == "built" and m.snapshot()["repairing"] == 1
    w = m.repairs[0]["_work"]
    assert w["kind"] == "public" and w["needs"]["piedra"] < muralla.stretch_plan(admin=True)["materials"]["piedra"]
    m._repairs(e, e.turn + 1, tl["events"])                 # not cried twice
    assert len(m.repairs) == 1
    m.repairs[0]["_lienzo"].condition = "sound"            # the works done
    m._repairs(e, e.turn + 2, tl["events"])
    assert m.repairs == [] and s["mended"] == e.turn + 2
    assert any(x["name"] == "MURALLA_REPAIRED" for x in tl["events"])


def test_a_young_stretch_wants_no_repair(world):
    m = world.muralla
    s = m.stretches[0]
    s["state"], s["built"] = "built", world.turn - 1
    m._repairs(world, world.turn, [])
    assert m.repairs == []


# ── the whole ───────────────────────────────────────────────────────────────

def test_a_run_with_the_new_demand_balances_its_money():
    with golden.clean_room():
        e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
        for _ in range(16):
            m0 = e.money_stock()
            tl = e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        assert tl["tiendas"]["shops"] > 0
