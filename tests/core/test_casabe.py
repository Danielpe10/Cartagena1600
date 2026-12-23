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


# ── QA round 1 (2026-12-21) ─────────────────────────────────────────────────────

def test_yuca_and_casabe_pay_no_alcabala_and_never_leave_the_city():
    """Finding 5: §9's two claims, each with a test that fails when it breaks."""
    from c1600.sim.resources import LOCAL_ONLY_GOODS
    from c1600.systems import market as market_mod
    for g in ("cassava", "casabe"):
        assert config.PRODUCT_ALCABALA[g] == 0.0 and market_mod._alcabala_rate(None, g) == 0.0
        assert g in LOCAL_ONLY_GOODS
    e = _engine()
    quotes = e.world._prices
    assert quotes and all("maize" in q and "cassava" not in q and "casabe" not in q for q in quotes.values())


def test_each_of_the_towns_goods_is_priced_from_its_own_market():
    """Finding 5: casabe's ask is not maize's."""
    e = _engine()
    e.encomiendas = encomienda.found(e)
    prices = {"maize": 1.2, "casabe": 9.0}
    e.market.get_price = lambda g: prices.get(g, 1.0)
    e.market.sell_orders = []
    encomienda.sell_surplus(e)
    asks = {o.resource: o.ask_price for o in e.market.sell_orders}
    assert asks["maize"] == pytest.approx(1.0 + 0.5 * 0.2) and asks["casabe"] == pytest.approx(6.0 + 0.5 * 3.0)


def test_a_world_where_no_one_makes_casabe_asks_none_and_eats_maize():
    """Daniel, 2026-12-21: "Maize only where none is made" (finding 6): the frontier aldea has no casabe-maker
    and no Indian towns."""
    from c1600.systems import needs
    e = SimEngine(seed=1700, verbose=False, scenario="frontier")
    e.run_turn()
    assert e.town.staples_absent == {"casabe"}
    assert "casabe" not in needs.goods_of("basic_food", needs.allowed_of(e.town))
    assert e.town._last_demand.get("casabe", 0.0) == 0.0 and e.town._last_demand.get("maize", 0.0) > 0
    c = _engine()
    assert not c.town.staples_absent                                # Cartagena makes it and its towns bring it
    maker = next(a for a in c.agents if a.name == MAKER)
    maker.bankrupt = True
    c.encomiendas = []
    assert encomienda.staples_absent(c) == {"casabe"}               # read anew: the maker gone and no towns


def test_the_council_s_poor_table_is_what_the_poor_buy_in_that_world():
    """Daniel, 2026-12-21: "The needs' poor mix" (round 1, finding 2): maize in, wheat out; 2026-12-22: "What the
    poor buy in that world" (round 2, finding 3): rum and cigars where they exist, casabe only where it is made."""
    from c1600.orders import agent_actions as aa
    e = _engine()
    table = aa._poor_table(e)
    assert {"maize", "casabe", "salted_fish", "cloth"} <= table
    assert not {"bread", "flour", "grain", "rum", "cigars"} & table          # 1600: no rum nor cigars yet
    d = SimEngine(seed=1700, verbose=False, scenario="default")
    assert {"rum", "cigars", "casabe"} <= aa._poor_table(d)
    f = SimEngine(seed=1700, verbose=False, scenario="frontier")
    assert "casabe" not in aa._poor_table(f) and "maize" in aa._poor_table(f)
    for _ in range(3):
        e.run_turn()
    from c1600.sim.resources import BASE_PRICES
    e.log[-1]["market"]["flour"] = BASE_PRICES["flour"] * 2.0
    assert not aa._abasto(e, "flour", BASE_PRICES["flour"] * 1.1)    # not the poor's: this rule does not agree to it
    e.log[-1]["market"]["maize"] = BASE_PRICES["maize"] * 2.0
    assert aa._abasto(e, "maize", BASE_PRICES["maize"] * 1.1)


def test_an_encomendero_who_sells_tribute_casabe_has_a_stake_in_its_price():
    """Finding 8: he neither moves the council's cap on it nor votes for one."""
    from c1600.orders import agent_actions as aa
    e = _engine()
    for _ in range(2):
        e.run_turn()
    holder = next(a for a in e.agents if a.name == "Rancho del Norte")
    assert "casabe" in holder.tribute_stock and not aa._makes(holder, "casabe") and aa._sells(holder, "casabe")
    m = {"kind": "TASA", "by": "Tejar de Turbaco", "args": {"good": "casabe", "amount": 7.0}}
    assert aa._rule_aye(e, holder.name, m, e.turn) is False


# ── QA round 2 (2026-12-21/22) ──────────────────────────────────────────────────

def test_no_cap_on_wheat_under_what_it_lands_at():
    """Daniel, 2026-12-22: "Refuse it" (finding 1): the bakery's flour cap carried 8 to 0 on the mover's record and
    name, under what Sevilla's flour lands at; the gate now refuses it, whoever moves it."""
    from c1600.orders import agent_actions as aa
    from c1600.systems import trigo
    e = _engine()
    for _ in range(2):
        e.run_turn()
    mover = "Panadería La Hogaza"
    aa.PERSISTENT_HOUSES = {mover}
    try:
        e.cabildo.seats = {mover: "regidor"}
        for good in ("flour", "grain"):
            landed = trigo.import_price(e, good)[0]
            ok, msg = aa.apply(e, mover, "TASA {} {:.2f}".format(good, landed - 0.5), e.turn)
            assert not ok and "llega de Sevilla" in msg and aa.last_decision["gate"] == "rate"
        landed = trigo.import_price(e, "flour")[0]
        hi = aa._price_bounds("flour")[1]
        if landed + 0.1 < hi:
            ok, msg = aa.apply(e, mover, "TASA flour {:.2f}".format(landed + 0.1), e.turn)
            assert "llega de Sevilla" not in msg
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_where_no_one_makes_casabe_its_share_goes_to_maize_alone():
    """Daniel, 2026-12-22: "To maize alone" (finding 5): the frontier's poor eat as before casabe."""
    from c1600.systems import needs
    f = SimEngine(seed=1700, verbose=False, scenario="frontier")
    shares = needs.mix("poor", "basic_food", None, needs.allowed_of(f.town))
    mix = config.NEEDS_MIX["poor"]["basic_food"]
    assert shares["maize"] == pytest.approx(mix["maize"] + mix["casabe"])
    assert shares["salted_fish"] == pytest.approx(mix["salted_fish"]) and "casabe" not in shares


def test_the_engine_reads_anew_each_turn_who_makes_casabe():
    """Finding 4: the maker's works are gone and no town brings casabe: that same turn the poor ask none (the
    engine reads it at step 4b, before the town's demand)."""
    e = _engine()
    e.run_turn()
    assert not e.town.staples_absent and e.town._last_demand.get("casabe", 0.0) > 0
    next(a for a in e.agents if a.name == MAKER).buildings = []
    e.encomiendas = []
    e.run_turn()
    assert e.town.staples_absent == {"casabe"} and e.town._last_demand.get("casabe", 0.0) == 0.0


def test_the_indian_towns_alone_keep_casabe_on_the_table(monkeypatch):
    """Finding 4: with the maker gone, the towns that pay or bring casabe keep it a good; without casabe in their
    tables, it is gone."""
    e = _engine()
    next(a for a in e.agents if a.name == MAKER).bankrupt = True
    e.encomiendas = encomienda.found(e)
    assert encomienda.staples_absent(e) == frozenset()
    monkeypatch.setitem(config.ENCOMIENDA_TASA, "casabe", 0.0)
    monkeypatch.setitem(config.ENCOMIENDA_SURPLUS, "casabe", 0.0)
    assert encomienda.staples_absent(e) == {"casabe"}


def test_an_encomendero_with_tribute_casabe_never_moves_the_brake_on_it():
    """Finding 4: _sells at the brake's mover: the most honoured councillor who sells tribute casabe stands aside."""
    from c1600.orders import agent_actions as aa
    from c1600.sim.resources import BASE_PRICES
    e = _engine()
    for _ in range(3):
        e.run_turn()
    holder, others = "Rancho del Norte", ["Tejar de Turbaco", "Hacienda San Marcos"]
    assert "casabe" in next(a for a in e.agents if a.name == holder).tribute_stock
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate([holder] + others)}
    e.laurels.deeds[holder]["marriage"] = 3                                  # the most honoured: he would move first
    e.cabildo.motions.clear()
    e.log[-1]["market"]["casabe"] = BASE_PRICES["casabe"] * cabildo._cfg("CABILDO_ABASTO_TRIGGER") * 1.1
    aa.cabildo_step(e, e.turn)
    (m,) = [m for m in e.cabildo.motions.values() if m["kind"] == "TASA" and m["args"]["good"] == "casabe"]
    assert m["by"] != holder and m["by"] in others
