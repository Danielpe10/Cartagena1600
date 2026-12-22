"""Censos: the convent lends against a building (plan step 4, docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §5; rulings E41,
E52: the convent is a fund founded with the world, and sells what it seizes at auction).

A house pledges a building (CENSO <building> <pesos>) and pays interest without end, no due date, until it redeems
(REDIMIR <building>). A year of interest unpaid, or its quiebra, and the convent takes the building and sells it at a
remate (BID remate-<n> <pesos>): the highest bid wins, the convent keeps what it is owed, the rest goes to the old
owner. The interest pays the clergy (middle) and church works (poor). Off (config.CENSOS_ON = False): no fund."""
import os
import pickle
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden
from c1600.orders import agent_actions as aa
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import censos, obras

MILL_HOUSE = "Taller Moreau"         # runs a telar (a mill), timber, sound, in the 1600 city
OTHER_MILL = "Bodega Castillo"       # runs a telar too
RICH = "Minas del Chocó"


@pytest.fixture()
def world():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        yield e


def _house(e, name):
    return aa._find_agent(e, name)


def _telar(e, name=MILL_HOUSE):
    return next(b for b in _house(e, name).buildings if obras.place_of(b) == "telar")


def _take(e, name=MILL_HOUSE, amount=None):
    b = _telar(e, name)
    amount = amount if amount is not None else int(e.censos.most_on(b))
    ok, msg = aa.apply(e, name, "CENSO telar {}".format(amount), e.turn)
    assert ok, msg
    return e.censos.on_building(b)


def _pending(e):
    return dict(e.ledger.pending)


# ---------------------------------------------------------------------------- the fund
def test_the_fund_is_founded_with_the_world_and_counted_in_the_money_stock(world):
    e = world
    assert isinstance(e.censos, censos.CensoBook) and e.censos.fund == config.CENSO_FUND_START
    without = (sum(a.gold for a in e.agents) + e.governor.treasury + e.governor.housing_build_fund
               + sum(e.town.strata_gold.values()) + sum(e.ledger.pending.values()))
    assert e.money_stock() == pytest.approx(without + e.censos.fund)


def test_switched_off_there_is_no_fund_and_no_censo(monkeypatch):
    monkeypatch.setattr(config, "CENSOS_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        tl = e.run_turn()
        assert e.censos is None and "censos" not in tl
        assert not any(ev.get("name") == "CENSO" for ev in tl["events"])
        ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar 100", e.turn)
        assert not ok and "no hay censos" in msg
        assert "CENSO" not in aa.orders_open(e, MILL_HOUSE)["verbs"]


def test_a_world_without_a_fund_gets_it_from_outside_and_every_peso_is_explained(monkeypatch):
    """A save from before censos, or a world run with them off: on its first turn with them on, the fund comes in
    from outside the city (ledger CAMPO)."""
    monkeypatch.setattr(config, "CENSOS_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        del e.censos                                             # a save from before censos has no attribute at all
        monkeypatch.setattr(config, "CENSOS_ON", True)
        m0 = e.money_stock()
        tl = e.run_turn()
        assert e.censos.fund + e.censos.snapshot(e.turn)["lent_out"] == pytest.approx(config.CENSO_FUND_START)
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6 and tl["flows"]["unexplained"] == 0.0
        assert e.ledger.total_out.get("CAMPO:the convent's fund in an older world") == config.CENSO_FUND_START


# ---------------------------------------------------------------------------- CENSO and its gates
def test_a_censo_moves_money_from_the_fund_to_the_house(world):
    e = world
    h, f0 = _house(e, MILL_HOUSE), e.censos.fund
    g0 = h.gold
    c = _take(e, amount=150)
    assert c["principal"] == 150 and c["house"] == MILL_HOUSE and c["status"] == "open"
    assert h.gold == pytest.approx(g0 + 150) and e.censos.fund == pytest.approx(f0 - 150)


def test_the_appraisal_is_the_works_at_base_prices_and_a_farms_fields():
    from c1600.buildings.farm import Farm
    from c1600.buildings.mill import Mill
    from c1600.sim.resources import COMMODITY_CHAINS
    mill = Mill(chain=COMMODITY_CHAINS["textiles"])
    works = obras.cost(obras.plan("mill", obras.material_of(mill), "new"))
    assert censos.appraisal(mill) == pytest.approx(works)
    mill.condition = "damaged"
    assert censos.appraisal(mill) == pytest.approx(works * config.CENSO_DAMAGED_SHARE)
    farm = Farm(chain=COMMODITY_CHAINS["grain"], land=5)
    assert censos.appraisal(farm) == pytest.approx(obras.cost(obras.plan("farm", obras.material_of(farm), "new"))
                                                   + 5 * config.CENSO_FIELD_VALUE)


def test_the_gates_refuse_too_much_too_little_twice_and_after_unpaid_interest(world):
    e = world
    b = _telar(e)
    top = config.CENSO_MAX_SHARE * censos.appraisal(b)
    ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar {:.0f}".format(top + 10), e.turn)
    assert not ok and "da hasta" in msg
    ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar {:.0f}".format(config.CENSO_MIN - 5), e.turn)
    assert not ok and "menos de" in msg
    c = _take(e, amount=100)
    ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar 50", e.turn)
    assert not ok and "ya está dada en censo" in msg
    c["arrears"] = 5.0                                           # interest unpaid: no new censo on anything
    assert any(c2["house"] == MILL_HOUSE for c2 in e.censos.open_censos())
    assert not aa._censo(e, _house(e, MILL_HOUSE), MILL_HOUSE, aa._npc_buildings(_house(e, MILL_HOUSE)),
                         {"verb": "CENSO", "where": "farm", "amount": 50}, e.turn)[0]


def test_unpaid_interest_on_one_censo_shuts_the_convent_to_every_other_building(world):
    """QA 2026-12-17, F2: the rate gate, on a house with three buildings it may pledge (the order above was refused at
    standing whatever the rate gate did)."""
    e = world
    name = "Compañía de Algodón"
    assert aa.apply(e, name, "CENSO telar 100", e.turn)[0]
    c = e.censos.of(name)[0]
    c["arrears"] = 5.0
    act = aa.parse_action("CENSO sastrería 50")
    ok, msg = aa._censo(e, _house(e, name), name, aa._npc_buildings(_house(e, name)), act, e.turn)
    assert not ok and act["_gate"] == "rate" and "debe 5 pesos" in msg
    c["arrears"] = 0.0
    assert aa.apply(e, name, "CENSO sastrería 50", e.turn)[0] and len(e.censos.of(name)) == 2


def test_a_building_under_works_is_not_taken_in_pledge(world):
    """QA 2026-12-17, F2."""
    e = world
    b = _telar(e)
    b.work = {"kind": "repair", "turns_left": 2}
    assert censos.unfit(b) is not None
    ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar 100", e.turn)
    assert not ok and not e.censos.of(MILL_HOUSE)
    assert "CENSO" not in aa.orders_open(e, MILL_HOUSE)["verbs"]
    b.work = None
    assert aa.apply(e, MILL_HOUSE, "CENSO telar 100", e.turn)[0]


def test_the_rate_is_the_legal_censo_a_year(world):
    assert config.CENSO_RATE * config.TURNS_PER_YEAR == pytest.approx(0.0714)


def test_the_convent_lends_only_what_its_fund_holds(world):
    e = world
    e.censos.fund = 40.0
    ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar 100", e.turn)
    assert not ok and "le quedan 40" in msg


@pytest.mark.parametrize("which", ["bodega", "cistern", "razed", "player"])
def test_a_bodega_a_cistern_a_ruin_and_a_players_building_are_not_pledged(world, which):
    e = world
    if which == "bodega":
        b = next(b for a in e.agents for b in getattr(a, "buildings", []) if obras.kind_of(b) == "bodega")
    elif which == "cistern":
        from c1600.systems import agua
        b = next(b for a in e.agents for b in getattr(a, "buildings", []) if agua.is_cistern(b))
    else:
        b = _telar(e)
        if which == "razed":
            b.condition = "razed"
        else:
            b.is_player_owned = True
    assert censos.unfit(b) is not None


def test_text_and_json_orders_read_the_same(world):
    assert aa.parse_action("CENSO telar 150") == {"verb": "CENSO", "amount": 150.0, "where": "mill", "place": "telar"}
    assert aa.parse_action("CENSO molino de harina 120 pesos")["place"] == "molino de harina"
    assert aa.parse_action("REDIMIR telar") == {"verb": "REDIMIR", "where": "mill", "place": "telar"}
    assert aa.parse_action("CENSO telar") is None and aa.parse_action("REDIMIR") is None
    assert aa.order_from_json({"verb": "CENSO", "where": "telar", "amount": 150})[0] == aa.parse_action("CENSO telar 150")
    assert aa.order_from_json({"verb": "REDIMIR", "where": "telar"})[0] == aa.parse_action("REDIMIR telar")
    assert aa.parse_action("BID remate-3 240") == {"verb": "BID", "obra": "remate-3", "price": 240.0}
    assert aa.order_from_json({"verb": "BID", "obra": "remate-3", "price": 240})[0]["obra"] == "remate-3"
    assert aa.order_text(aa.parse_action("CENSO telar 150")) == "CENSO telar 150"


# ---------------------------------------------------------------------------- interest
def test_interest_is_paid_each_turn_to_the_clergy_and_church_works(world):
    e = world
    c = _take(e, amount=160)
    h = _house(e, MILL_HOUSE)
    h.gold = 500.0
    p0, g0 = _pending(e), h.gold
    aa.censo_collect(e, e.turn)
    i = round(160 * config.CENSO_RATE, 2)
    clergy = round(i * config.CENSO_CLERGY_SHARE, 2)
    assert h.gold == pytest.approx(g0 - i) and c["arrears"] == 0 and c["paid"] == pytest.approx(i)
    p1 = _pending(e)
    assert p1["middle"] - p0["middle"] == pytest.approx(clergy) and p1["poor"] - p0["poor"] == pytest.approx(i - clergy)


def test_no_interest_while_the_slow_clock_is_held(world):
    e = world
    c = _take(e, amount=160)
    h = _house(e, MILL_HOUSE)
    g0 = h.gold
    e.censos.collect(e, e.turn, held=True)
    assert h.gold == g0 and c["arrears"] == 0


def test_a_run_with_censos_keeps_every_peso(world):
    e = world
    _take(e, amount=160)
    for _ in range(12):
        m0 = e.money_stock()
        tl = e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6 and tl["flows"]["unexplained"] == 0.0
        assert "censos" in tl


# ---------------------------------------------------------------------------- seizure
def test_a_year_of_interest_unpaid_and_the_convent_takes_the_building(world):
    e = world
    c = _take(e, amount=160)
    h, b = _house(e, MILL_HOUSE), c["building"]
    for k in range(config.CENSO_ARREARS_TURNS):
        h.gold = config.CENSO_PAY_RESERVE                        # nothing above the reserve: pays nothing
        assert c["status"] == "open"
        aa.censo_collect(e, e.turn + k)
    assert c["status"] == "seized" and c["why"] == "rezago"
    assert b not in h.buildings and b.owner is None and b.workers == 0
    r = e.censos.open_remates()[-1]
    assert r["building"] is b and r["from"] == MILL_HOUSE
    assert r["floor"] == pytest.approx(censos.appraisal(b) * config.CENSO_REMATE_FLOOR_SHARE, abs=0.01)


def test_a_house_that_pays_part_of_its_interest_falls_behind_more_slowly(world):
    e = world
    c = _take(e, amount=160)
    h = _house(e, MILL_HOUSE)
    i = e.censos.interest(c)
    for k in range(config.CENSO_ARREARS_TURNS):
        h.gold = config.CENSO_PAY_RESERVE + i / 2                 # half of each turn's interest
        aa.censo_collect(e, e.turn + k)
    assert c["status"] == "open" and c["arrears"] == pytest.approx(config.CENSO_ARREARS_TURNS * i / 2, abs=0.05)


def test_a_quiebra_seizes_the_pledged_building_and_the_censo_is_not_written_off(world):
    e = world
    c = _take(e, amount=160)
    h = _house(e, MILL_HOUSE)
    h.gold, h.bankrupt = -200.0, True
    e._credit_step(e.turn)
    assert c["status"] == "seized" and c["why"] == "quiebra" and c["building"] not in h.buildings
    # not written off: what the house owed rides on the remate, to be paid from its price (QA 2026-12-17, F2)
    r = next(r for r in e.censos.remates.values() if r["censo"] == c["id"])
    assert r["status"] == "open" and r["from"] == MILL_HOUSE and r["principal"] == c["principal"] and r["arrears"] == c["arrears"]


def test_a_building_under_works_is_taken_when_its_work_ends(world):
    e = world
    c = _take(e, amount=160)
    h, b = _house(e, MILL_HOUSE), c["building"]
    b.work = {"kind": "repair"}                                  # a work open on it (obras.open_work reads b.work)
    h.gold, h.bankrupt = -200.0, True
    assert obras.open_work(b) is not None
    aa.censo_collect(e, e.turn)
    assert c["status"] == "open" and c.get("waiting") == "quiebra" and b in h.buildings
    b.work = None
    aa.censo_collect(e, e.turn + 1)
    assert c["status"] == "seized"


# ---------------------------------------------------------------------------- the remate
def _seized(e, amount=160):
    c = _take(e, amount=amount)
    h = _house(e, MILL_HOUSE)
    h.gold, h.bankrupt = -200.0, True
    e.censos.collect(e, e.turn)                                  # the seizure alone: no rule house bids yet
    h.bankrupt, h.gold = False, 0.0
    return c, e.censos.open_remates()[-1]


def test_the_highest_bid_wins_and_the_convent_keeps_what_it_is_owed(world):
    e = world
    c, r = _seized(e)
    rich, other = _house(e, RICH), _house(e, OTHER_MILL)
    rich.gold, other.gold = 5000.0, 5000.0
    floor = int(r["floor"] + 1)
    assert aa.apply(e, OTHER_MILL, "BID remate-{} {}".format(r["id"], floor), e.turn)[0]
    assert aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], floor + 50), e.turn)[0]
    ok, msg = aa.apply(e, OTHER_MILL, "BID remate-{} {}".format(r["id"], floor), e.turn)
    assert not ok and "sólo más alta" in msg
    fund0, old0, rich0, p0 = e.censos.fund, _house(e, MILL_HOUSE).gold, rich.gold, _pending(e)
    m0 = e.money_stock()
    e.censos.step(e, r["closes"])
    price = floor + 50
    assert r["status"] == "sold" and r["winner"] == RICH and c["building"] in rich.buildings and c["building"].owner is rich
    assert rich.gold == pytest.approx(rich0 - price)
    assert e.censos.fund == pytest.approx(fund0 + c["principal"])
    church = sum(_pending(e).values()) - sum(p0.values())
    assert church == pytest.approx(min(price - c["principal"], r["arrears"]))
    assert _house(e, MILL_HOUSE).gold == pytest.approx(old0 + price - c["principal"] - church)
    assert e.money_stock() == pytest.approx(m0)                  # every peso moved inside the city
    assert "industry" in rich.licenses and c["building"].licence["how"] == "remate"


def test_between_equal_bids_the_first_wins_and_a_bid_under_the_floor_or_the_cash_is_refused(world):
    e = world
    _c, r = _seized(e)
    a, b = _house(e, RICH), _house(e, OTHER_MILL)
    a.gold, b.gold = 5000.0, 5000.0
    floor = int(r["floor"] + 1)
    ok, msg = aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], int(r["floor"]) - 5), e.turn)
    assert not ok and "postura mínima" in msg
    b.gold = 10.0
    ok, msg = aa.apply(e, OTHER_MILL, "BID remate-{} {}".format(r["id"], floor), e.turn)
    assert not ok and "la caja tiene" in msg
    b.gold = 5000.0
    assert aa.apply(e, OTHER_MILL, "BID remate-{} {}".format(r["id"], floor), e.turn)[0]
    assert aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], floor), e.turn)[0]
    e.censos.step(e, r["closes"])
    assert r["winner"] == OTHER_MILL


def test_unsold_it_waits_and_is_cried_again_cheaper_down_to_its_least(world, monkeypatch):
    e = world
    _c, r = _seized(e)
    monkeypatch.setattr(aa, "_rule_house", lambda sim, name: False)     # no rule bidder
    least = r["appraisal"] * config.CENSO_REMATE_FLOOR_MIN
    floors, t = [r["floor"]], r["closes"]
    for _ in range(12):
        aa.censo_turn(e, t)
        if r["status"] == "idle":
            floors.append(r["floor"])
            t = r["next_cry"]
        else:
            t = r["closes"]
    assert all(b <= a for a, b in zip(floors, floors[1:])) and floors[-1] == pytest.approx(least, abs=0.01)
    assert r["cries"] > 2


def test_a_rule_house_of_that_trade_bids_the_floor(world):
    e = world
    _c, r = _seized(e)
    _house(e, OTHER_MILL).gold = 50000.0                         # runs a telar, and is the richest that does
    assert aa.censo_turn(e, e.turn) == 1
    assert OTHER_MILL in r["bids"] and r["bids"][OTHER_MILL]["price"] >= r["floor"]


def test_a_seized_building_keeps_no_order_of_its_old_house_nor_of_the_time_it_stood_idle(world):
    """QA 2026-12-17, F2: the seizure and the sale each clear the building's standing orders."""
    e = world
    c = _take(e, amount=160)
    h, b = _house(e, MILL_HOUSE), c["building"]
    def give_orders():
        b.player_worker_target, b.player_price_targets, b.player_input_orders = 3, {"textiles": 9.0}, {"cotton": 5}
        aa._overrides[(id(b), "workers", "")] = (3.0, 10 ** 9)
        aa._overrides[(id(b), "price", "textiles")] = (9.0, 10 ** 9)
    def no_orders():
        assert b.player_worker_target is None and not b.player_price_targets and not b.player_input_orders
        assert not any(k[0] == id(b) for k in aa._overrides)
    give_orders()
    h.gold, h.bankrupt = -200.0, True
    aa.censo_collect(e, e.turn)
    h.bankrupt, h.gold = False, 0.0
    r = next(r for r in e.censos.remates.values() if r["censo"] == c["id"])
    no_orders()
    give_orders()                                                # what the building might carry while it waits
    rich = _house(e, RICH)
    rich.gold = 50000.0
    assert aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], int(r["floor"]) + 200), e.turn)[0]
    aa.censo_collect(e, r["closes"])
    assert r["status"] == "sold" and b in rich.buildings
    no_orders()


def test_bid_refuses_an_unknown_remate_a_merchant_and_a_house_that_runs_a_players_building(world):
    """QA 2026-12-17, F2: BID remate-<n>'s legality and standing."""
    e = world
    _c, r = _seized(e)
    rich = _house(e, RICH)
    rich.gold = 50000.0
    ok, msg = aa.apply(e, RICH, "BID remate-999 500", e.turn)
    assert not ok and "no remata" in msg
    ok, msg = aa.apply(e, "El Contrabandista", "BID remate-{} {}".format(r["id"], int(r["floor"]) + 1), e.turn)
    assert not ok and "El Contrabandista" not in r["bids"]
    rich.buildings[0].is_player_owned = True
    try:
        ok, msg = aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], int(r["floor"]) + 1), e.turn)
        assert not ok and "sólo una casa que dirige" in msg and RICH not in r["bids"]
    finally:
        rich.buildings[0].is_player_owned = False
    assert aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], int(r["floor"]) + 1), e.turn)[0]


@pytest.mark.parametrize("how", ["failed", "short of cash"])
def test_the_best_bidder_that_has_failed_or_cannot_pay_at_the_close_is_passed_over(world, how):
    """QA 2026-12-17, F2."""
    e = world
    _c, r = _seized(e)
    rich, other = _house(e, RICH), _house(e, OTHER_MILL)
    rich.gold, other.gold = 5000.0, 5000.0
    floor = int(r["floor"] + 1)
    assert aa.apply(e, OTHER_MILL, "BID remate-{} {}".format(r["id"], floor), e.turn)[0]
    assert aa.apply(e, RICH, "BID remate-{} {}".format(r["id"], floor + 50), e.turn)[0]
    if how == "failed":
        rich.bankrupt = True
    else:
        rich.gold = 10.0
    e.censos.step(e, r["closes"])
    assert r["status"] == "sold" and r["winner"] == OTHER_MILL and r["building"] in other.buildings


# ---------------------------------------------------------------------------- REDIMIR
def test_redimir_pays_the_principal_and_the_interest_owed_and_frees_the_building(world):
    e = world
    c = _take(e, amount=160)
    c["arrears"] = 7.0
    h = _house(e, MILL_HOUSE)
    h.gold = 1000.0
    f0, p0 = e.censos.fund, _pending(e)
    ok, msg = aa.apply(e, MILL_HOUSE, "REDIMIR telar", e.turn)
    assert ok, msg
    assert c["status"] == "redeemed" and h.gold == pytest.approx(1000.0 - 167.0)
    assert e.censos.fund == pytest.approx(f0 + 160) and sum(_pending(e).values()) - sum(p0.values()) == pytest.approx(7.0)
    assert e.censos.on_building(c["building"]) is None
    ok, msg = aa.apply(e, MILL_HOUSE, "REDIMIR telar", e.turn)
    assert not ok and "no está dada en censo" in msg


def test_redimir_needs_the_cash(world):
    e = world
    _take(e, amount=160)
    _house(e, MILL_HOUSE).gold = 50.0
    ok, msg = aa.apply(e, MILL_HOUSE, "REDIMIR telar", e.turn)
    assert not ok and "cuesta 160" in msg


def test_redimir_is_refused_with_censos_off(world, monkeypatch):
    """QA 2026-12-17, F2."""
    e = world
    c = _take(e, amount=160)
    _house(e, MILL_HOUSE).gold = 1000.0
    monkeypatch.setattr(config, "CENSOS_ON", False)
    ok, msg = aa.apply(e, MILL_HOUSE, "REDIMIR telar", e.turn)
    assert not ok and "no hay censos" in msg and c["status"] == "open"


# ---------------------------------------------------------------------------- the briefing's bound
def test_the_briefing_shows_the_censos_nearest_to_seizure_and_counts_the_rest(world, monkeypatch):
    """QA 2026-12-17, F1: one line and one REDIMIR per censo had no cap. CENSO_BRIEF_MAX are shown, the nearest to
    seizure first, each with its REDIMIR; the rest are counted in one line."""
    monkeypatch.setattr(config, "CENSO_BRIEF_MAX", 1)
    e = world
    name = "Compañía de Algodón"
    _house(e, name).gold = 5000.0
    for where in ("telar", "sastrería", "algodonal"):
        assert aa.apply(e, name, "CENSO {} 30".format(where), e.turn)[0]
    late = next(c for c in e.censos.of(name) if c["place"] == "sastrería")
    late["arrears"] = 1.0
    L = censos.lines_for(e, name)
    assert [l for l in L if l.startswith("  Censo on your")] == [L[0]] and "sastrería" in L[0] and "1 unpaid" in L[0]
    assert "...and 2 more censos, 60 pesos in all, 0 unpaid." in L[1]
    help_ = aa.orders_open(e, name)["help"]
    assert sum('"verb":"REDIMIR"' in l for l in help_) == 1 and any('"where":"sastrería"' in l for l in help_)


# ---------------------------------------------------------------------------- rule houses
def _history(h, start, step):
    n = config.CENSO_RULE_INCOME_TURNS + 1
    h.gold_history = [start + step * k for k in range(n)]
    h.gold = h.gold_history[-1]


def test_a_rule_house_that_loses_money_takes_no_censo(world):
    e = world
    h = _house(e, MILL_HOUSE)
    _history(h, 400.0, -40.0)                                    # down to 80: short of cash, and losing it
    assert h.gold < config.CENSO_RULE_CASH
    aa.rule_house_censos(e, e.turn)
    assert not e.censos.of(MILL_HOUSE)


def test_a_rule_house_short_of_cash_takes_a_censo_and_redeems_it_when_rich(world):
    e = world
    h = _house(e, MILL_HOUSE)
    _history(h, 10.0, 8.0)                                       # up to 74: short of cash, and making it
    assert h.gold < config.CENSO_RULE_CASH
    aa.rule_house_censos(e, e.turn)
    c = e.censos.of(MILL_HOUSE)
    assert len(c) == config.CENSO_RULE_MAX_OPEN and c[0]["principal"] >= config.CENSO_MIN
    h.gold = c[0]["principal"] + config.CENSO_RULE_REDEEM_KEEP + 10
    aa.rule_house_censos(e, e.turn)
    assert not e.censos.of(MILL_HOUSE)


def test_a_cast_house_is_left_to_its_own_orders(world):
    e = world
    aa.PERSISTENT_HOUSES = {MILL_HOUSE}
    try:
        _house(e, MILL_HOUSE).gold = 10.0
        aa.rule_house_censos(e, e.turn)
        assert not e.censos.of(MILL_HOUSE)
    finally:
        aa.PERSISTENT_HOUSES = set()


# ---------------------------------------------------------------------------- the briefing and the save
def test_the_briefing_offers_a_censo_shows_it_and_offers_a_remate(world):
    e = world
    o = aa.orders_open(e, MILL_HOUSE)
    assert "CENSO" in o["verbs"] and any('"verb":"CENSO"' in x for x in o["help"])
    _c, r = _seized(e)
    _house(e, RICH).gold = 5000.0
    o = aa.orders_open(e, RICH)
    assert "remate-{}".format(r["id"]) in o["obras"] and "BID" in o["verbs"]
    schema = aa.decision_schema(e, RICH, ["calm"])
    assert "remate-{}".format(r["id"]) in str(schema)
    c = _take(e, name=OTHER_MILL, amount=100)
    c["arrears"] = 4.0
    lines = censos.lines_for(e, OTHER_MILL)
    assert lines and "Censo on your telar" in lines[0] and "4 unpaid" in lines[0]


def test_a_saved_world_keeps_its_censos_and_remates(world, tmp_path):
    from c1600.sim import worldstate
    e = world
    _c, r = _seized(e)
    c2 = _take(e, name=OTHER_MILL, amount=100)
    path = str(tmp_path / "w.save")
    e.save(path)
    e2 = SimEngine.load(path)
    b2 = e2.censos.censos[c2["id"]]["building"]
    assert b2 in aa._find_agent(e2, OTHER_MILL).buildings      # the same building object, not a copy
    assert e2.censos.remates[r["id"]]["status"] == "open" and e2.censos.fund == pytest.approx(e.censos.fund)
    assert pickle.dumps(e2.censos.snapshot(e2.turn)["censos"]) == pickle.dumps(e.censos.snapshot(e.turn)["censos"])
    assert worldstate is not None
