"""Steady demand for building materials (rulings E72-E74, 2026-12-21;
docs/archive/reviews/2026-12/2026-12-21_c16-tracer_building-demand.md): the town's dwellings wear and are mended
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


def test_a_depot_short_of_one_material_mends_only_what_that_material_allows(world):
    timber = [g for g in BILL.materials if BILL.materials[g] > 0][0]
    depot = {g: 1_000.0 for g in BILL.materials}
    want = BILL.materials[timber] * 10_000 / BILL.capacity_units * config.HOUSING_WEAR_RATE
    depot[timber] = want / 2                                   # half of one material
    _wear(world, depot)
    for g, q in BILL.materials.items():
        if q > 0:                                              # half of every material drawn (QA F5)
            assert 1_000.0 - world.town.endowment[g] == pytest.approx(q * 10_000 / BILL.capacity_units * config.HOUSING_WEAR_RATE / 2) or g == timber
    assert world.town.housing_capacity == 10_000 - int(10_000 * config.HOUSING_WEAR_RATE / 2)


def test_a_fraction_of_a_place_lost_is_carried_to_the_next_turn(world):
    g = world.governor
    g.built_structures, g._ruin_owed = [], 0.0
    world.town.housing_capacity, world.town.endowment = 50, {}
    g._housing_wear(world.town, [])                            # half a place owed
    assert world.town.housing_capacity == 50
    g._housing_wear(world.town, [])
    assert world.town.housing_capacity == 49


def test_past_the_towns_own_houses_the_governors_buildings_are_lost(world):
    g, tier = world.governor, HOUSING_TIERS[0]
    world.town.housing_capacity = 1_000
    g.built_structures = [{"tier": tier.name, "capacity": 1_000.0, "maintenance": 10.0}]   # all of it the Governor's
    g._ruin_owed, world.town.endowment = 0.0, {}
    g._housing_wear(world.town, [])
    lost = int(1_000 * config.HOUSING_WEAR_RATE)
    assert g.built_structures[0]["capacity"] == pytest.approx(1_000.0 - lost)
    assert g.built_structures[0]["maintenance"] == pytest.approx(10.0 * (1_000.0 - lost) / 1_000.0)


def test_the_governor_mends_before_he_builds(monkeypatch):
    """The depot holds one Casas Comunes' bill: the repairs take their share first, so the build waits
    and nothing is lost. Built after, or not at all, the house would go up (QA round 2, finding 2)."""
    from c1600.buildings import housing
    monkeypatch.setattr(housing, "HOUSING_TIERS", [BILL])
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False)
        e.town.population = e.town.housing_capacity                  # it wants housing
        e.governor.housing_build_fund = BILL.construction_cost
        e.governor.built_structures, e.governor._ruin_owed = [], 0.0
        for g in config.TOWN_DEPOT_GOODS:
            e.town.endowment[g] = float(BILL.materials.get(g, 0.0))
        cap = e.town.housing_capacity
        report = e.governor.health_check(turn=1, agents=e.agents, market=e.market, town=e.town)
        e.governor.act(report, e.town, directives=e.directives, market=e.market)
        assert e.governor.housing_repairs                            # the wear ran, inside act
        assert e.town.housing_capacity == cap                        # mended whole; the build waits


def test_no_more_housing_is_lost_than_stands(world):
    g = world.governor
    g.built_structures, g._ruin_owed = [], 50.0
    world.town.housing_capacity, world.town.endowment = 10, {}
    g._housing_wear(world.town, [])
    assert world.town.housing_capacity == 0


def test_a_lost_building_is_a_new_record_and_the_old_one_is_left_alone(world):
    g, tier = world.governor, HOUSING_TIERS[0]
    old = {"tier": tier.name, "capacity": 1_000.0, "maintenance": 10.0}
    g.built_structures, g._ruin_owed = [old], 0.0
    world.town.housing_capacity, world.town.endowment = 1_000, {}
    g._housing_wear(world.town, [])
    assert old["capacity"] == 1_000.0 and g.built_structures[0] is not old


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


def _one_shop(e, offers, purse=5_000.0):
    bk = e.tiendas
    bk.shops, bk.owed, bk.store, bk.building = 0, 0.0, {}, 0
    e.town.population = 1_000
    e.market.unsold = offers
    e.town.strata_gold["high"] = purse
    tl = {"trades": [], "events": []}
    tiendas.step(e, e.turn, tl)
    return bk, tl


def test_a_shop_buys_no_more_than_the_seller_holds_and_the_offer_shrinks(world):
    seller = world.agents[0]
    offers = _offers(world, qty=50.0)
    g = offers[0].resource
    seller.inventory[g] = 0.4                                  # it says 50, it holds 0.4
    bk, tl = _one_shop(world, offers)
    assert sum(t["qty"] for t in tl["trades"] if t["resource"] == g) <= 0.4 + 1e-9
    for o in offers[1:]:
        bought = sum(t["qty"] for t in tl["trades"] if t["resource"] == o.resource)
        assert bought > 0 and o.quantity == pytest.approx(50.0 - bought)


def test_a_shop_pays_no_house_that_has_failed(world):
    seller = world.agents[0]
    seller.bankrupt = True
    gold = seller.gold
    bk, tl = _one_shop(world, _offers(world))
    assert tl["trades"] == [] and seller.gold == gold and bk.shops == 0


def test_the_purse_share_holds_materials_and_builders_together(world):
    purse = 1_000.0
    bk, tl = _one_shop(world, _offers(world, ask=1.0), purse=purse)
    out = purse - world.town.strata_gold["high"]
    assert 0 < out <= purse * config.TIENDAS_PURSE_SHARE + 1e-9


def test_the_purse_share_binds_the_materials_too(world):
    bk = world.tiendas
    bk.shops, bk.owed, bk.store, bk.building = 0, 3.0, {}, 0          # three bills of repairs owed
    world.town.population = 0
    world.market.unsold = _offers(world, qty=1_000.0, ask=8.0)
    world.town.strata_gold["high"] = 1_000.0
    tiendas.step(world, world.turn, {"trades": [], "events": []})
    out = 1_000.0 - world.town.strata_gold["high"]
    assert 0 < out <= 1_000.0 * config.TIENDAS_PURSE_SHARE + 1e-9


def test_the_materials_leave_the_builders_their_pay(world):
    bk = world.tiendas
    bk.shops, bk.owed, bk.store, bk.building = 0, 1.0, {}, 0
    world.town.population = 0
    world.market.unsold = _offers(world, qty=1_000.0, ask=8.0)
    world.town.strata_gold["high"] = 200.0                            # a budget of 20, the builders 15
    tl = {"trades": [], "events": []}
    tiendas.step(world, world.turn, tl)
    assert sum(t["qty"] * t["price"] for t in tl["trades"]) <= 200.0 * config.TIENDAS_PURSE_SHARE - config.TIENDAS_LABOUR + 1e-9


def test_repairs_wait_while_their_builders_cannot_be_paid(world):
    bk = world.tiendas
    bk.shops, bk.owed, bk.building = 10, 2.0, 0
    bk.store = {g: 100.0 for g in config.TIENDAS_BILL}               # the materials are in
    world.town.population = 10 * config.TIENDAS_PEOPLE_PER_SHOP
    world.market.unsold = []
    world.town.strata_gold["high"] = 100.0                           # 10 for 2.1 repairs' builders at 15 each
    tiendas.step(world, world.turn, {"trades": [], "events": []})
    assert bk.owed > 2.0 and world.town.strata_gold["high"] == 100.0


def test_no_new_shop_is_begun_while_repairs_are_owed(world):
    bk = world.tiendas
    bk.shops, bk.owed, bk.building = 10, 3.0, 1
    bk.store = {g: float(q) for g, q in config.TIENDAS_BILL.items()}  # one new shop's bill, not the repairs'
    world.town.population = 11 * config.TIENDAS_PEOPLE_PER_SHOP
    world.market.unsold = []
    world.town.strata_gold["high"] = 10_000.0
    tiendas.step(world, world.turn, {"trades": [], "events": []})
    assert bk.shops == 10 and bk.store == {g: float(q) for g, q in config.TIENDAS_BILL.items()}


def test_no_shop_stands_with_its_builders_unpaid(world):
    bk = world.tiendas
    bk.shops, bk.owed, bk.building = 0, 0.0, 1
    bk.store = {g: 10.0 for g in config.TIENDAS_BILL}            # the materials are in
    world.town.population = config.TIENDAS_PEOPLE_PER_SHOP        # one shop wanted
    world.market.unsold = []
    world.town.strata_gold["high"] = -500.0
    tiendas.step(world, world.turn, {"trades": [], "events": []})
    assert bk.shops == 0 and bk.building == 1 and world.town.strata_gold["high"] == -500.0


def test_a_town_without_a_high_purse_builds_nothing_and_does_not_fail(world):
    world.town.strata_gold.pop("high")
    tiendas.step(world, world.turn, {"trades": [], "events": []})


# ── E74: the wall ───────────────────────────────────────────────────────────

def test_a_stretch_takes_brick_and_timber_with_its_stone(world):
    assert {"fired_brick", "cut_timber", "piedra", "cal"} <= set(muralla.stretch_plan(admin=True)["materials"])
    assert world.muralla.total == config.MURALLA_STRETCHES == 48


def test_the_crown_mends_a_stretch_that_has_stood_long_enough_and_it_stays_standing(world):
    e, m = world, world.muralla
    s = m.stretches[0]
    s["state"], s["built"], s["mode"] = "built", e.turn - config.MURALLA_REPAIR_EVERY, "administracion"
    e.governor.treasury = 100_000.0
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


def _due(e, n):
    m = e.muralla
    for i, s in enumerate(m.stretches[:n]):
        s["state"], s["built"], s["mode"] = "built", e.turn - config.MURALLA_REPAIR_EVERY - i, "administracion"
    e.governor.treasury = 100_000.0
    return m


def test_no_more_than_a_few_repairs_at_once_the_most_overdue_first(world):
    m = _due(world, 10)
    m._repairs(world, world.turn, [])
    assert len(m.repairs) == config.MURALLA_REPAIR_MAX_OPEN
    assert {r["n"] for r in m.repairs} == {s["n"] for s in m.stretches[10 - config.MURALLA_REPAIR_MAX_OPEN:10]}


def test_the_treasury_must_hold_every_repair_opened_in_a_turn(world):
    m = _due(world, 3)
    cost = muralla.obras.cost(muralla.repair_plan(), muralla._price_fn(world))
    world.governor.treasury = float(config.MURALLA_TREASURY_FLOOR) + cost * 1.5
    m._repairs(world, world.turn, [])
    assert len(m.repairs) == 1


def test_no_repair_is_opened_on_a_treasury_at_its_floor(world):
    m = _due(world, 3)
    world.governor.treasury = float(config.MURALLA_TREASURY_FLOOR)
    m._repairs(world, world.turn, [])
    assert m.repairs == []


def test_a_stalled_repair_is_dropped_and_waits_before_it_is_cried_again(world):
    m = _due(world, 1)
    m._repairs(world, world.turn, [])
    r = m.repairs[0]
    world.obras._abandon(r["_work"], [], "stalled")
    ev = []
    m._repairs(world, world.turn + 1, ev)
    assert m.repairs == [] and any(x["name"] == "MURALLA_REPAIR_STALLED" for x in ev)
    m._repairs(world, world.turn + 2, [])
    assert m.repairs == []                                     # not at once
    m._repairs(world, world.turn + 1 + config.MURALLA_REPAIR_RETRY, [])
    assert len(m.repairs) == 1


def test_a_wall_saved_before_the_repairs_takes_them_up(world):
    m = _due(world, 1)
    del m.__dict__["repairs"]
    assert m.snapshot()["repairing"] == 0
    m._repairs(world, world.turn, [])
    assert len(m.repairs) == 1


# ── the whole ───────────────────────────────────────────────────────────────

def test_a_run_with_the_new_demand_balances_its_money():
    with golden.clean_room():
        e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
        for _ in range(16):
            m0 = e.money_stock()
            tl = e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
        assert tl["tiendas"]["shops"] > 0
