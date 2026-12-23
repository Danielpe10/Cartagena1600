"""Ruling E80, steps S1 and S2 (docs/core/STAPLES_DESIGN.md §8): maize from the encomiendas for the poor, wheat
only by sea. c1600/systems/encomienda.py and c1600/systems/trigo.py, with their hooks in the engine and market."""
import os, sys
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from c1600.sim import config, ledger
from c1600.sim.engine import SimEngine
from c1600.sim.resources import BASE_PRICES, RESOURCE_DECAY_RATES
from c1600.systems import encomienda, trigo
from c1600.systems import market as market_mod
from c1600.systems.market import OrderEntry


@pytest.fixture(scope="module")
def run():
    """Twenty turns of the cartagena_1600 scenario (its 1600 start), every turn's log kept."""
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    logs = [e.run_turn() for _ in range(20)]
    return e, logs


def _engine():
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


# ── S1: the encomiendas ─────────────────────────────────────────────────────────

def test_the_towns_are_held_by_the_houses_named_and_a_missing_holder_leaves_his_to_the_crown(monkeypatch):
    e = _engine()
    towns = encomienda.found(e)
    assert [t["town"] for t in towns] == [r["town"] for r in config.ENCOMIENDAS]
    assert {t["holder"] for t in towns} == {r["holder"] for r in config.ENCOMIENDAS}
    monkeypatch.setattr(config, "ENCOMIENDAS", ({"town": "X", "holder": "Casa Que No Existe", "people": 10},
                                                 {"town": "Y", "holder": "Rancho del Norte", "people": 10}))
    assert encomienda.found(e)[0]["holder"] == config.ENCOMIENDA_CROWN
    monkeypatch.setattr(config, "ENCOMIENDAS", ({"town": "X", "holder": "Casa Que No Existe", "people": 10},))
    assert encomienda.found(e) == []                                   # none of the city's landed houses: no towns
    monkeypatch.setattr(config, "ENCOMIENDA_ON", False)
    assert encomienda.found(e) == []


def test_a_holder_gets_the_tasa_in_kind_on_its_book_and_pays_the_doctrinero():
    e = _engine()
    e.encomiendas = encomienda.found(e)
    t = next(t for t in e.encomiendas if t["holder"] != config.ENCOMIENDA_CROWN)
    house = next(a for a in e.agents if a.name == t["holder"])
    e.active_events = []
    inv = {g: house.inventory.get(g, 0.0) for g in config.ENCOMIENDA_TASA}
    gold = house.gold
    ledger.use(ledger.Ledger()); ledger.CURRENT.begin_turn()
    paid = encomienda.tribute(e, 1)
    assert set(paid[t["town"]]) == {"maize", "casabe"}                     # part in casabe (S3)
    for g, per in config.ENCOMIENDA_TASA.items():
        q = t["people"] * per
        assert paid[t["town"]][g] == pytest.approx(q, abs=0.01)
        assert house.inventory[g] == pytest.approx(inv[g] + q) and house.tribute_stock[g] == pytest.approx(q)
    assert house.gold == pytest.approx(gold - config.ENCOMIENDA_DOCTRINA)
    assert ledger.CURRENT.pending["middle"] >= config.ENCOMIENDA_DOCTRINA - 1e-9          # the clergy's stipend, a named flow


def test_the_crown_s_tasa_goes_to_its_granary_and_never_overfills_it():
    e = _engine()
    e.active_events = []
    e.encomiendas = [{"town": "Bayunca", "holder": config.ENCOMIENDA_CROWN, "people": 250.0, "start": 250.0}]
    e.town.endowment["maize"] = e.town.endowment["casabe"] = 0.0
    encomienda.tribute(e, 1)
    q = 250.0 * config.ENCOMIENDA_TASA["maize"]
    assert e.town.endowment["maize"] == pytest.approx(q) and e.town.crown_held("maize") == pytest.approx(q)
    c = 250.0 * config.ENCOMIENDA_TASA["casabe"]
    assert e.town.endowment["casabe"] == pytest.approx(c) and e.town.crown_held("casabe") == pytest.approx(c)
    room = (q + config.TOWN_MAIZE_REGEN) * config.TOWN_ENDOWMENT_CAP_TURNS
    e.town.endowment["maize"] = room - 1.0
    encomienda.tribute(e, 2)
    assert e.town.endowment["maize"] == pytest.approx(room)                    # what would overfill it stays in the town


def test_a_town_shrinks_while_a_fever_is_abroad_and_comes_back_after():
    e = _engine()
    e.encomiendas = [{"town": "Turbaco", "holder": config.ENCOMIENDA_CROWN, "people": 500.0, "start": 500.0}]
    e.active_events = [SimpleNamespace(name="Yellow Fever")]
    for t in range(10):
        encomienda.tribute(e, t)
    low = e.encomiendas[0]["people"]
    assert low == pytest.approx(500.0 * (1 - config.ENCOMIENDA_FEVER_LOSS) ** 10)
    e.active_events = []
    for t in range(60):
        encomienda.tribute(e, t)
    assert low < e.encomiendas[0]["people"] < 500.0 and e.encomiendas[0]["people"] > 0.95 * 500.0


def test_a_failed_holder_s_towns_return_to_the_crown():
    e = _engine()
    e.active_events = []
    e.encomiendas = encomienda.found(e)
    t = next(t for t in e.encomiendas if t["holder"] != config.ENCOMIENDA_CROWN)
    house = next(a for a in e.agents if a.name == t["holder"])
    house.bankrupt = True
    encomienda.tribute(e, 1)
    assert t["holder"] == config.ENCOMIENDA_CROWN


def test_the_tribute_and_the_towns_maize_are_priced_down_when_left_unsold():
    m = SimpleNamespace(get_price=lambda g: 1.2)
    sold = encomienda._ask(m, "maize", 100.0, 100.0)
    assert sold == pytest.approx(BASE_PRICES["maize"] + 0.5 * (1.2 - BASE_PRICES["maize"]))   # halfway from base to the market
    unsold = encomienda._ask(m, "maize", 100.0, 10.0)
    assert unsold == pytest.approx(1.2 * (1 - config.ENCOMIENDA_ASK_CUT)) and unsold < sold
    floor = encomienda._ask(SimpleNamespace(get_price=lambda g: 0.01), "maize", 100.0, 0.0)
    assert floor == pytest.approx(BASE_PRICES["maize"] * config.PRICE_FLOOR_MULT)


def test_the_towns_takings_are_spent_in_the_city_as_ruled(monkeypatch):
    ledger.use(ledger.Ledger()); ledger.CURRENT.begin_turn()
    encomienda.towns_paid(100.0)                                       # Daniel, 2026-12-21: half poor, half middle
    assert ledger.CURRENT.pending["poor"] == pytest.approx(50.0) and ledger.CURRENT.pending["middle"] == pytest.approx(50.0)
    assert ledger.CURRENT.net_outside == 0
    monkeypatch.setattr(config, "ENCOMIENDA_TOWNS_SPEND", {"campo": 1.0})
    encomienda.towns_paid(40.0)
    assert ledger.CURRENT.net_outside == pytest.approx(-40.0)          # taken home: it leaves the city


def test_in_a_run_the_poor_buy_maize_from_the_towns_and_the_holders_and_no_peso_is_unexplained(run):
    e, logs = run
    assert all(abs(L["flows"]["unexplained"]) < 1e-6 for L in logs)
    sellers = {r.seller for r in e.market.trade_log if r.resource == "maize"}
    assert "PUEBLOS" in sellers                                        # the towns' own maize
    assert sellers & {r["holder"] for r in config.ENCOMIENDAS}         # a holder's tribute
    assert "grain" not in {r.resource for r in e.market.trade_log if r.seller == "ENDOWMENT"}   # no wheat from the countryside


# ── S2: wheat by sea ───────────────────────────────────────────────────────────

def test_the_cargo_follows_the_middle_and_the_high():
    t = SimpleNamespace(population=config.DEMAND_SCALE_POP,
                        strata_fracs={"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE,
                                      "high": config.STRATA_HIGH_SHARE})
    c = trigo.cargo(t)
    assert c == {g: pytest.approx(q * config.SEA_WHEAT_TURNS) for g, q in config.SEA_WHEAT_PER_TURN.items()}
    t.population *= 2
    assert trigo.cargo(t)["flour"] == pytest.approx(2 * c["flour"])


def test_the_game_opens_with_a_cargo_and_one_lands_only_the_turn_the_fleet_comes_in():
    e = _engine()
    assert trigo.land(e, False) == {} and e.sea_wheat == {g: pytest.approx(q) for g, q in trigo.cargo(e.town).items()}
    before = dict(e.sea_wheat)
    got = trigo.land(e, True)
    assert got and all(e.sea_wheat[g] == pytest.approx(before[g] + got[g]) for g in got)
    assert trigo.land(e, True) == {}                                  # still in port: no second cargo
    trigo.land(e, False)
    assert trigo.land(e, True)                                        # the next fleet


def test_the_households_ask_is_offered_to_them_alone_and_the_rest_to_all():
    e = _engine()
    e.sea_wheat = {"grain": 100.0, "flour": 50.0}
    e.town._last_demand = {"grain": 30.0, "flour": 80.0}
    e.market.sell_orders = []
    posted = trigo.offer(e)
    grain = [o for o in posted if o.resource == "grain"]
    assert sorted((o.quantity, o.households_only) for o in grain) == [(30.0, True), (70.0, False)]
    (flour,) = [o for o in posted if o.resource == "flour"]
    assert flour.quantity == 50.0 and flour.households_only                     # they asked for more than there is
    for o in posted:
        price, tariff = trigo.import_price(e, o.resource)
        assert o.is_import and o.agent_id == -1 and o.ask_price == pytest.approx(price) and o.tariff_rate == tariff
        assert price == pytest.approx(config.FOB_PRICES[o.resource] * config.IMPORT_MARKUP_FACTOR * (1 + tariff))


def test_the_works_wholesale_matching_never_takes_the_households_part():
    e = _engine()
    mill = next(a for a in e.agents if a.name == "Molino del Río")
    m = e.market
    m.sell_orders = [OrderEntry(-1, "grain", 40.0, 1.5, is_import=True, households_only=True)]
    m.buy_orders = []
    m.post_buy_order(mill.id, mill.name, "grain", 30.0, 2.5)
    assert m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, 1) == []
    m.sell_orders = [OrderEntry(-1, "grain", 40.0, 1.5, is_import=True, tariff_rate=0.10, to_works=True)]
    m.buy_orders = []
    m.post_buy_order(mill.id, mill.name, "grain", 30.0, 2.5)
    ledger.use(ledger.Ledger()); ledger.CURRENT.begin_turn()
    gold, customs0 = mill.gold, m.tariff_revenue.get("grain", 0.0)
    (rec,) = m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, 1)
    assert rec.seller == "IMPORT" and rec.buyer == mill.name and rec.quantity == 30.0
    cost = 30.0 * rec.price
    customs = cost * 0.10 / 1.10
    assert m.tariff_revenue["grain"] - customs0 == pytest.approx(customs)                    # the Crown's share
    assert ledger.CURRENT.net_outside == pytest.approx(-(cost - customs))                    # the rest leaves the city
    assert mill.gold == pytest.approx(gold - cost - rec.tax_paid)


def test_the_works_pay_the_households_alcabala_on_the_fleets_wheat(monkeypatch):
    """QA round 2, R2-1: one rule for a sale with no house as seller, in both stages: the good's rate at the
    Governor's level, the player's per-good rates not read."""
    monkeypatch.setitem(config.PRODUCT_ALCABALA, "grain", 0.05)
    monkeypatch.setattr(market_mod, "_effective_alcabala_ordinaria", 2 * config.ALCABALA_ORDINARIA)
    monkeypatch.setattr(market_mod, "_player_alcabala_rates", {"grain": 0.30})
    e = _engine()
    mill = next(a for a in e.agents if a.name == "Molino del Río")
    m = e.market
    m.sell_orders = [OrderEntry(-1, "grain", 40.0, 1.5, is_import=True, to_works=True)]
    m.buy_orders = []
    m.post_buy_order(mill.id, mill.name, "grain", 30.0, 2.5)
    ledger.use(ledger.Ledger()); ledger.CURRENT.begin_turn()
    taxed0 = e.town.tax_collected
    (rec,) = m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, 1)
    assert rec.tax_paid == pytest.approx(30.0 * rec.price * 0.10)                           # 0.05 at twice the usual level
    assert e.town.tax_collected - taxed0 == pytest.approx(rec.tax_paid)
    assert market_mod._no_house_rate("grain") == pytest.approx(0.10)                        # the households' stage's rule


def test_what_is_not_sold_stays_in_the_store_less_its_spoilage():
    e = _engine()
    e.sea_wheat = {"grain": 100.0, "flour": 50.0}
    e.town._last_demand = {}
    e.market.sell_orders = []
    posted = trigo.offer(e)
    for o in posted:
        o.quantity -= 10.0                                                        # ten of each sold
    sold = trigo.settle(e)
    assert sold == {"grain": pytest.approx(10.0), "flour": pytest.approx(10.0)}
    assert e.sea_wheat["grain"] == pytest.approx(90.0 * (1 - RESOURCE_DECAY_RATES["grain"]), abs=1e-3)
    assert e.sea_wheat["flour"] == pytest.approx(40.0 * (1 - RESOURCE_DECAY_RATES["flour"]), abs=1e-3)


def test_the_council_judges_wheat_dear_against_what_it_lands_at():
    e = _engine()
    landed = trigo.import_price(e, "flour")[0]
    assert trigo.usual_price(e, "flour", BASE_PRICES["flour"]) == pytest.approx(landed) and landed > BASE_PRICES["flour"]
    assert trigo.usual_price(e, "cloth", BASE_PRICES["cloth"]) == BASE_PRICES["cloth"]


def test_in_a_run_the_mill_works_wheat_from_the_ships(run):
    e, logs = run
    assert any(r.resource == "grain" and r.seller == "IMPORT" and r.buyer == "Molino del Río" for r in e.market.trade_log)
    assert any(ev.get("name") == "TRIGO" for L in logs for ev in L["events"])          # a fleet came in
    assert e.town.endowment.get("grain", 0.0) == 0.0


# ── QA round 1 (2026-12-21, finding 6): what no test caught ─────────────────────

def test_the_governor_s_stimulus_buys_maize_into_the_reserve_as_the_crown_s():
    e = _engine()
    g, t = e.governor, e.town
    g.treasury = 10_000.0
    t.endowment["maize"] = 0.0
    ledger.use(ledger.Ledger()); ledger.CURRENT.begin_turn()
    cost = g._stimulus_food(t, e.market, [])
    q = config.GOV_STIMULUS_MAIZE_MAX                                     # the budget buys more than the cap
    assert t.endowment["maize"] == pytest.approx(q) and t.crown_held("maize") == pytest.approx(q)
    assert cost == pytest.approx(q * e.market.last_price["maize"]) and g.treasury == pytest.approx(10_000.0 - cost)
    assert ledger.CURRENT.net_outside == pytest.approx(-cost)            # paid to the countryside
    assert t.endowment.get("grain", 0.0) == 0.0 and t.endowment.get("bread", 0.0) == 0.0


def test_the_tribute_book_comes_down_by_what_was_sold_and_no_more_than_was_offered():
    house = SimpleNamespace(id=7, inventory={"maize": 100.0}, tribute_stock={"maize": 100.0}, sold_last_turn={})
    posted = []
    m = SimpleNamespace(get_price=lambda g: 1.0, post_sell_order=lambda *a: posted.append(a))
    encomienda.sell_tribute(house, m)
    assert posted[-1][2] == pytest.approx(100.0)
    house.sold_last_turn = {"maize": 60.0}
    house.inventory["maize"] = 40.0 + 30.0                                # 60 sold, 30 more paid in
    house.tribute_stock["maize"] += 30.0
    encomienda.sell_tribute(house, m)
    assert house.tribute_stock["maize"] == pytest.approx(70.0) and posted[-1][2] == pytest.approx(70.0)
    house.sold_last_turn = {"maize": 500.0}                               # it sold its own maize too: the book loses only what was offered
    house.tribute_stock["maize"] += 30.0                                  # 30 more paid in since it offered 70
    house.inventory["maize"] = 50.0
    encomienda.sell_tribute(house, m)
    assert house.tribute_stock["maize"] == pytest.approx(30.0)


def _farm_of(e, good):
    return next(b for a in e.agents for b in getattr(a, "buildings", [])
                if getattr(getattr(b, "chain", None), "raw", "") == good and hasattr(b, "land"))


def test_a_milpa_grows_past_other_farms_sooner_and_at_base_price():
    e = _engine()
    milpa, cotton = _farm_of(e, "maize"), _farm_of(e, "raw_cotton")
    for f in (milpa, cotton):
        f.land, f._grow_lock = config.LAND_MAX_FIELDS, 0
        f.owner.gold = 10_000.0
        f.inventory[f.chain.raw] = 0.0
        e.market.last_price[f.chain.raw] = BASE_PRICES[f.chain.raw] * 1.05   # over base, under 1.15 of it
    milpa.decide_planting(e.market); cotton.decide_planting(e.market)
    assert milpa.land == config.LAND_MAX_FIELDS + 1 and cotton.land == config.LAND_MAX_FIELDS
    assert milpa._grow_lock == config.FARMER_COMMIT_TURNS_BY_GOOD["maize"] < cotton._grow_lock == config.FARMER_COMMIT_TURNS
    milpa.land, milpa._grow_lock = config.LAND_MAX_FIELDS_BY_GOOD["maize"], 0
    milpa.decide_planting(e.market)
    assert milpa.land == config.LAND_MAX_FIELDS_BY_GOOD["maize"]         # its own ceiling holds


def test_a_miller_on_the_council_does_not_ask_a_cap_on_wheat_at_what_it_lands_at(tmp_path):
    from c1600.orders import agent_actions as aa
    from c1600.systems import cabildo
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    try:
        e = _engine()
        for _ in range(3):
            e.run_turn()
        e.cabildo.motions.clear()
        e.cabildo.seats = {"Molino del Río": cabildo.OFFICES[0]}
        e.log[-1]["market"].update(BASE_PRICES)
        landed = trigo.import_price(e, "grain")[0]
        assert landed > BASE_PRICES["grain"] * cabildo._cfg("CABILDO_RULE_TASA_TRIGGER")   # dear against its home price
        e.log[-1]["market"]["grain"] = landed
        aa.cabildo_step(e, e.turn)
        assert not [m for m in e.cabildo.motions.values() if m["kind"] == "TASA"]
        e.log[-1]["market"]["grain"] = landed * cabildo._cfg("CABILDO_RULE_TASA_TRIGGER") * 1.05   # dear against what it lands at
        aa.cabildo_step(e, e.turn)
        (m,) = [m for m in e.cabildo.motions.values() if m["kind"] == "TASA"]
        assert m["args"]["good"] == "grain" and m["by"] == "Molino del Río"
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_only_the_fleet_s_wheat_past_the_households_part_sells_to_a_works_in_the_wholesale_stage():
    e = _engine()
    mill = next(a for a in e.agents if a.name == "Molino del Río")
    m = e.market
    m.sell_orders = [OrderEntry(-1, "grain", 40.0, 1.5, is_import=True)]           # a foreign cargo not of the fleet's order
    m.buy_orders = []
    m.post_buy_order(mill.id, mill.name, "grain", 30.0, 2.5)
    assert m._fill_raw_agent_trades(e.agents, {a.id: a for a in e.agents}, e.town, 1) == []
