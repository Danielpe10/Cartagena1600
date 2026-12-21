"""The estates and the bodegas (rulings E68-E70, 2026-12-21; docs/archive/reviews/2026-12/2026-12-21_c16-tracer_plantations.md):
a farm's hiring counts its house's stock in the bodegas; a defaulting tenant's goods go to the bodega's owner,
who sells them; the fleet buys the export goods for the run home (retornos)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import golden
from c1600.buildings import bodega as bodega_mod
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import agua, retornos
from c1600.systems.market import OrderEntry


@pytest.fixture()
def world():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        yield e


def _estate(e, name="Vega de Torquemada"):
    return next(a for a in e.agents if a.name == name)


def _bodega(e):
    return next(b for b in e.bodegas if not b.bankrupt and b.owner is not None)


# ── E68: the house grows what sells ─────────────────────────────────────────

def test_a_house_knows_what_it_keeps_in_the_bodegas(world):
    a, b = _estate(world), _bodega(world)
    b.tenant_inventory[a.id] = {"tobacco_leaf": 300.0}
    bodega_mod.note_stored(world.bodegas, world.agents)
    assert a.stored["tobacco_leaf"] >= 300.0
    assert a.snapshot()["stored"]["tobacco_leaf"] >= 300.0


def _hire_with_stock_stored(e, monkeypatch, counts):
    monkeypatch.setattr(config, "FARM_COUNTS_STORED_STOCK", counts)
    a = _estate(e)
    (farm,) = a.farms
    a.gold = 50_000.0
    farm.workers = max(1, farm.land * config.WORKERS_PER_FIELD)    # its full crew
    farm.inventory[farm.chain.raw] = 0.0                 # nothing in hand ...
    a.stored = {farm.chain.raw: 2_000.0}                 # ... a mountain in the bodegas
    a.sold_last_turn = {farm.chain.raw: 5.0}             # and a sale last turn
    farm._overstock_streak, farm._nosale_streak = 5, 0
    farm.decide_hiring(e.town)
    return farm.workers


def test_a_farm_with_its_crop_piled_in_the_bodegas_sheds_instead_of_keeping_its_crew(world, monkeypatch):
    blind = _hire_with_stock_stored(world, monkeypatch, False)      # sees only the stock in hand: its full crew
    (farm,) = _estate(world).farms
    assert blind == max(1, farm.land * config.WORKERS_PER_FIELD)
    assert _hire_with_stock_stored(world, monkeypatch, True) < blind


# ── E69: the bodega keeps what it seizes ────────────────────────────────────

def _default(e, monkeypatch, keeps):
    monkeypatch.setattr(config, "BODEGA_KEEPS_SEIZED", keeps)
    a, b = _estate(e), _bodega(e)
    b.tenant_inventory[a.id] = {"tobacco_leaf": 500.0}
    a.gold = 0.5                                         # cannot pay the fee
    owner = b.owner
    before = owner.inventory.get("tobacco_leaf", 0.0)
    b.collect_fees({x.id: x for x in e.agents})
    return a, b, owner, owner.inventory.get("tobacco_leaf", 0.0) - before


def test_a_tenant_who_cannot_pay_loses_its_goods_to_the_bodegas_owner(world, monkeypatch):
    a, b, owner, got = _default(world, monkeypatch, True)
    assert b.tenant_inventory[a.id] == {}
    assert got == pytest.approx(500.0)
    assert owner.seized_stock["tobacco_leaf"] == pytest.approx(500.0)


def test_without_the_switch_the_goods_vanish_as_before(world, monkeypatch):
    a, b, owner, got = _default(world, monkeypatch, False)
    assert b.tenant_inventory[a.id] == {} and got == 0.0


def test_the_owner_offers_what_it_seized_a_little_under_the_plaza(world, monkeypatch):
    a, b, owner, _ = _default(world, monkeypatch, True)
    posted = []
    monkeypatch.setattr(world.market, "post_sell_order", lambda aid, g, q, ask, *x, **k: posted.append((aid, g, q, ask)))
    bodega_mod.sell_seized(owner, world.market)
    (aid, g, q, ask), = [p for p in posted if p[1] == "tobacco_leaf"]
    assert aid == owner.id and q == pytest.approx(500.0)
    assert ask == pytest.approx(world.market.last_price["tobacco_leaf"] * config.BODEGA_SEIZED_ASK_MULT)


def test_what_it_sold_drops_off_the_seized_book(world, monkeypatch):
    a, b, owner, _ = _default(world, monkeypatch, True)
    owner.inventory["tobacco_leaf"] -= 500.0             # all sold
    monkeypatch.setattr(world.market, "post_sell_order", lambda *x, **k: None)
    bodega_mod.sell_seized(owner, world.market)
    assert "tobacco_leaf" not in owner.seized_stock


def test_the_book_drains_by_what_sold_though_the_owner_restocks_the_good(world, monkeypatch):
    a, b, owner, _ = _default(world, monkeypatch, True)
    monkeypatch.setattr(world.market, "post_sell_order", lambda *x, **k: None)
    bodega_mod.sell_seized(owner, world.market)          # offers the 500
    owner.sold_last_turn = {"tobacco_leaf": 200.0}       # 200 of them sold ...
    owner.inventory["tobacco_leaf"] += 1_000.0           # ... and the house brought in more of its own
    bodega_mod.sell_seized(owner, world.market)
    assert owner.seized_stock["tobacco_leaf"] == pytest.approx(300.0)


def _bodega_owner_turn(e, monkeypatch, good="salted_fish", seized=50.0, own=200.0):
    """One turn with a bodega owner holding `seized` of `good` from a tenant and `own` of its own;
    returns the owner and the sell offers it posted of `good` (aid, qty, ask)."""
    owner = _bodega(e).owner
    owner.inventory[good] = seized + own
    owner.seized_stock, owner._seized_posted = {good: seized}, {}
    posted, real = [], e.market.post_sell_order
    def spy(aid, g, q, ask, *x, **k):
        if aid == owner.id and g == good:
            posted.append((q, ask))
        return real(aid, g, q, ask, *x, **k)
    monkeypatch.setattr(e.market, "post_sell_order", spy)
    e.run_turn()
    return owner, posted


def test_in_a_turn_the_owner_offers_the_seized_goods_and_its_own_stock_apart(world, monkeypatch):
    assert config.FOB_PRICES.get("salted_fish") is not None   # an import good, sold from stock at 9a
    owner, posted = _bodega_owner_turn(world, monkeypatch)
    qtys = sorted(round(q, 1) for q, _ in posted)
    assert 50.0 in qtys                                       # sell_seized: the engine calls it
    assert max(qtys) <= 200.0 + 1e-6                          # the stock sale leaves the seized 50 to it
    seized_ask = [a for q, a in posted if round(q, 1) == 50.0][0]
    assert seized_ask < config.FOB_PRICES["salted_fish"] * config.IMPORT_MARKUP_FACTOR


# ── E70: the fleet's return cargo ───────────────────────────────────────────

def _load(e, monkeypatch, offers, sails=True):
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: sails)
    e.market.unsold, e.market.fleet_trades = offers, []
    for b in e.bodegas:
        b.tenant_inventory = {}
    tl = {"trades": [], "events": []}
    return retornos.load(e, e.turn, tl), tl


def test_the_fleet_buys_the_markets_leftovers_cheapest_first_with_money_from_abroad(world, monkeypatch):
    a = _estate(world)
    a.inventory["tobacco_leaf"] = 100.0
    gold, net = a.gold, world.ledger.net_outside
    cheap, dear = OrderEntry(a.id, "tobacco_leaf", 40.0, 1.5), OrderEntry(a.id, "tobacco_leaf", 40.0, 2.5)
    paid, tl = _load(world, monkeypatch, [dear, cheap])
    bought = [t for t in tl["trades"] if t["resource"] == "tobacco_leaf"]
    assert bought[0]["price"] <= bought[-1]["price"]      # cheapest first
    assert cheap.quantity == pytest.approx(0.0)
    assert a.gold - gold == pytest.approx(paid)
    assert world.ledger.net_outside - net == pytest.approx(paid)
    assert len(world.market.fleet_trades) == len(bought)  # a guild's floor binds the sale


def test_then_the_stock_in_the_bodegas_at_the_markets_price(world, monkeypatch):
    a, b = _estate(world, "Cacao del Orinoco"), _bodega(world)
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: True)
    world.market.unsold, world.market.fleet_trades = [], []
    for x in world.bodegas:
        x.tenant_inventory = {}
    b.tenant_inventory[a.id] = {"cacao_beans": 1_000.0}
    gold = a.gold
    paid = retornos.load(world, world.turn, {"trades": [], "events": []})
    price = world.market._clamp_price("cacao_beans", world.market.last_price["cacao_beans"])
    taken = 1_000.0 - b.tenant_inventory[a.id]["cacao_beans"]
    assert taken > 0 and a.gold - gold == pytest.approx(taken * price)
    assert paid == pytest.approx(config.RETORNO_BUDGET)  # one good, plenty: its even share, then the rest


def test_the_fleet_pays_no_house_that_has_failed(world, monkeypatch):
    a, b = _estate(world), _bodega(world)
    a.inventory["tobacco_leaf"] = 100.0
    a.bankrupt = True
    gold = a.gold
    paid, tl = _load(world, monkeypatch, [OrderEntry(a.id, "tobacco_leaf", 100.0, 1.5)])
    b.tenant_inventory[a.id] = {"tobacco_leaf": 100.0}  # and not from the bodegas either
    paid += retornos.load(world, world.turn, {"trades": [], "events": []})
    assert paid == 0.0 and a.gold == gold


def test_the_budget_is_shared_evenly_among_the_goods_first(world, monkeypatch):
    a, b = _estate(world), _bodega(world)
    monkeypatch.setattr(agua, "fleet_sails_after", lambda sim: True)
    world.market.unsold, world.market.fleet_trades = [], []
    for x in world.bodegas:
        x.tenant_inventory = {}
    gs = retornos.goods(world)
    b.tenant_inventory[a.id] = {g: 10_000.0 for g in gs}
    tl = {"trades": [], "events": []}
    paid = retornos.load(world, world.turn, tl)
    spent = {}
    for t in tl["trades"]:
        spent[t["resource"]] = spent.get(t["resource"], 0.0) + t["qty"] * t["price"]
    assert paid == pytest.approx(config.RETORNO_BUDGET)
    for g in gs:
        assert spent[g] == pytest.approx(config.RETORNO_BUDGET / len(gs), rel=0.02)


def test_raw_cane_is_not_shipped_and_nothing_is_bought_off_the_fleets_last_turn(world, monkeypatch):
    a = _estate(world, "Cañaveral de Ríos")
    a.inventory["sugar_cane"] = 100.0
    paid, tl = _load(world, monkeypatch, [OrderEntry(a.id, "sugar_cane", 100.0, 1.0)])
    assert paid == 0.0 and "sugar_cane" not in config.RETORNO_GOODS
    a.inventory["tobacco_leaf"] = 50.0
    paid, tl = _load(world, monkeypatch, [OrderEntry(a.id, "tobacco_leaf", 50.0, 2.0)], sails=False)
    assert paid == 0.0 and tl["trades"] == []


def test_switched_off_the_fleet_takes_nothing(world, monkeypatch):
    monkeypatch.setattr(config, "RETORNO_ON", False)
    a = _estate(world)
    a.inventory["tobacco_leaf"] = 50.0
    paid, _ = _load(world, monkeypatch, [OrderEntry(a.id, "tobacco_leaf", 50.0, 2.0)])
    assert paid == 0.0


def test_a_run_through_fleet_years_balances_its_money(monkeypatch):
    with golden.clean_room():
        e = SimEngine(seed=42, verbose=False, scenario="cartagena_1600")
        loaded = 0.0
        for _ in range(24):
            m0 = e.money_stock()
            tl = e.run_turn()
            assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6
            loaded += sum(x.get("paid", 0.0) for x in tl["events"] if x.get("name") == "RETORNOS")
        assert loaded > 0                                # at least one fleet loaded in six years
