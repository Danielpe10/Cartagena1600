"""E80, step S3: casabe (docs/core/STAPLES_DESIGN.md §9). Yuca grown by a new farm and baked into casabe by a new
casabe-maker; casabe a third of the poor's starch; the Indian towns pay part of their tribute in casabe and bring
some of their own; the Cabildo's brake (A27) follows the poor's loaf to casabe."""
import os, sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.sim import config, ledger
from c1600.sim.engine import SimEngine
from c1600.sim.resources import CASSAVA_CHAIN, RECIPES, TOWN_SUPPLIES
from c1600.systems import cabildo, encomienda

FARM, MAKER = "Yucal de Ternera", "Casabería de Getsemaní"


@pytest.fixture(scope="module")
def run():
    """Twenty turns of the cartagena_1600 scenario, every turn's log kept."""
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    logs = [e.run_turn() for _ in range(20)]
    return e, logs


def _engine():
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def test_a_yuca_farm_and_a_casabe_maker_stand_in_the_city():
    """Daniel, 2026-12-21: "Two new small houses"."""
    e = _engine()
    by = {a.name: a for a in e.agents}
    farm, maker = by[FARM], by[MAKER]
    assert [b.chain.raw for b in farm.buildings if hasattr(b, "land")] == ["cassava"]
    assert CASSAVA_CHAIN.raw == "cassava" and CASSAVA_CHAIN.intermediate == CASSAVA_CHAIN.finished == "casabe"
    assert RECIPES["casabe"]["inputs"] == {"cassava": CASSAVA_CHAIN.conversion_s2}
    assert any(getattr(b, "chain", None) is CASSAVA_CHAIN and not hasattr(b, "land") for b in maker.buildings)
    assert {"cassava", "casabe"} <= set(TOWN_SUPPLIES)         # the maker buys yuca; the Crown's casabe sells


def test_casabe_is_a_third_of_the_poor_s_starch_and_wheat_none_of_it():
    """Daniel, 2026-12-21: "A third of the starch"."""
    mix = config.NEEDS_MIX["poor"]["basic_food"]
    assert mix["casabe"] == pytest.approx(mix["maize"] / 2) and mix["maize"] + mix["casabe"] == pytest.approx(0.81)
    assert mix["grain"] == mix["flour"] == mix["bread"] == 0.0
    for c in ("middle", "high"):
        m = config.NEEDS_MIX[c]["basic_food"]
        assert m["casabe"] > 0 and m["bread"] > 0                # the better tables eat it beside their wheat


def test_the_towns_bring_their_own_maize_and_casabe_each_priced_on_its_own():
    e = _engine()
    e.encomiendas = encomienda.found(e)
    people = sum(t["people"] for t in e.encomiendas)
    e.market.sell_orders = []
    offered = encomienda.sell_surplus(e)
    assert offered == {g: pytest.approx(people * v) for g, v in config.ENCOMIENDA_SURPLUS.items()}
    orders = {o.resource: o for o in e.market.sell_orders}
    assert set(orders) == {"maize", "casabe"} and all(o.paid_to == "campo" and o.agent_id is None for o in orders.values())
    orders["maize"].quantity = 0.0                              # all the maize sold, none of the casabe
    e.market.sell_orders = []
    encomienda.sell_surplus(e)
    asks = {o.resource: o.ask_price for o in e.market.sell_orders}
    mkt = e.market.get_price("casabe")
    assert asks["casabe"] == pytest.approx(max(6.0 * config.PRICE_FLOOR_MULT, mkt * (1 - config.ENCOMIENDA_ASK_CUT)))


def test_a_world_without_casabe_gets_only_maize_from_the_towns():
    e = _engine()
    e.encomiendas = encomienda.found(e)
    e.goods_allowed = set(e.goods_allowed or config.NEEDS_FILL_ORDER) - {"casabe"}
    e.active_events = []
    paid = encomienda.tribute(e, 1)
    assert all(set(v) == {"maize"} for v in paid.values())
    e.market.sell_orders = []
    assert set(encomienda.sell_surplus(e)) == {"maize"}


def test_the_crown_s_casabe_is_for_sale_from_the_reserve():
    e = _engine()
    e.active_events = []
    e.encomiendas = [{"town": "Bayunca", "holder": config.ENCOMIENDA_CROWN, "people": 250.0, "start": 250.0}]
    e.town.endowment["casabe"] = 0.0
    encomienda.tribute(e, 1)
    q = 250.0 * config.ENCOMIENDA_TASA["casabe"]
    assert e.town.for_sale("casabe") == pytest.approx(q) and e.town.crown_held("casabe") == pytest.approx(q)


def test_the_council_s_brake_is_on_casabe_and_no_longer_on_bread():
    """Daniel, 2026-12-21: "Casabe"; wheat bread is left to its price."""
    from c1600.orders import agent_actions as aa
    from c1600.sim.resources import BASE_PRICES
    assert cabildo._cfg("CABILDO_ABASTO_GOODS") == ("casabe",)
    e = _engine()
    for _ in range(3):
        e.run_turn()
    others = ["Rancho del Norte", "Tejar de Turbaco", "Hacienda San Marcos"]
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate(others)}
    e.log[-1]["market"]["bread"] = BASE_PRICES["bread"] * cabildo._cfg("CABILDO_ABASTO_TRIGGER") * 1.5
    aa.cabildo_step(e, e.turn)
    assert not [m for m in e.cabildo.motions.values() if m["kind"] == "TASA" and m["args"]["good"] == "bread"]
    e.log[-1]["market"]["casabe"] = BASE_PRICES["casabe"] * cabildo._cfg("CABILDO_ABASTO_TRIGGER") * 1.1
    aa.cabildo_step(e, e.turn)
    (m,) = [m for m in e.cabildo.motions.values() if m["kind"] == "TASA" and m["args"]["good"] == "casabe"]
    assert m["by"] in others and m["args"]["amount"] == round(BASE_PRICES["casabe"] * cabildo._cfg("CABILDO_ABASTO_AT"), 2)
    assert aa._abasto(e, "casabe", m["args"]["amount"])         # a councillor with no stake agrees: the poor's loaf


def test_in_a_run_the_maker_bakes_the_farm_s_yuca_and_the_poor_buy_casabe_from_it_and_the_towns(run):
    e, logs = run
    assert all(abs(L["flows"]["unexplained"]) < 1e-6 for L in logs)
    trades = e.market.trade_log
    assert any(r.resource == "cassava" and r.seller == FARM and r.buyer == MAKER for r in trades)
    sellers = {r.seller for r in trades if r.resource == "casabe" and r.buyer == "TOWN"}
    assert MAKER in sellers and "PUEBLOS" in sellers               # the maker's and the towns' own
    assert sellers & {r["holder"] for r in config.ENCOMIENDAS}     # a holder's tribute casabe
