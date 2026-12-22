"""Licences to open a business (ruling E38): the order FOUND, its gates, the fee to the Real Caja,
and the building as a work. docs/archive/ECONOMY_REVIEW_2026-12-09.md §8; docs/core/ECONOMY_JOURNAL.md."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.sim import config
from c1600.systems import obras, politics as P
from c1600.orders import agent_actions as aa
from c1600.sim.engine import SimEngine
from c1600.houses.casa import Casa
from c1600.houses.player import new_building_work_cost


def _engine(seed=1700):
    e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    return e


def _house(e, without=("workshop", "grain")):
    """A live house with buildings, none of them the kind and trade about to be founded."""
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt and a.buildings \
                and all((obras.kind_of(b), b.chain.name) != without for b in a.buildings):
            return a
    raise AssertionError("no such house")


def _in_favour(e, a, pesos=200.0, gold=4000.0):
    a.gold += gold
    e.politics.gift(e.turn, a.name, P.GOVERNOR, pesos)      # the record of a gift: favour is reckoned from it


# --------------------------------------------------------------------------- the order's shape
def test_found_is_read_from_words_and_from_a_typed_order():
    assert aa.parse_action("FOUND panadería") == {"verb": "FOUND", "place": "panadería", "material": None}
    assert aa.parse_action("FOUND panaderia") == {"verb": "FOUND", "place": "panadería", "material": None}
    assert aa.parse_action("FOUND molino de harina cal y canto") == {"verb": "FOUND", "place": "molino de harina", "material": "stone"}
    for bad in ("FOUND", "FOUND taller", "FOUND telar oro", "FOUND telar stone más", "FOUND 3"):
        assert aa.parse_action(bad) is None, bad       # a stage word names no trade; a leftover word is not an order
    act, err = aa.order_from_json({"verb": "FOUND", "where": "telar", "material": "timber"})
    assert act == {"verb": "FOUND", "place": "telar", "material": "timber"} and not err
    assert aa.order_from_json({"verb": "FOUND", "where": "mill"})[0] is None
    assert aa.order_from_json({"verb": "FOUND", "where": "telar", "material": "oro"})[0] is None
    assert "FOUND" in aa.VERBS and set(aa.VERBS["FOUND"]) >= {"args", "standing", "limit", "es"}


# --------------------------------------------------------------------------- the gates
def test_no_licence_without_the_governors_favour_and_nothing_is_paid():
    e = _engine()
    a = _house(e)
    a.gold += 4000
    gold, chest, works = a.gold, e.governor.treasury, len(e.obras.works)
    ok, msg = aa.apply(e, a.name, "FOUND panadería", e.turn)
    assert not ok and "favor" in msg
    assert (a.gold, e.governor.treasury, len(e.obras.works)) == (gold, chest, works)
    res = aa.apply_order(e, a.name, {"verb": "FOUND", "where": "panadería"}, e.turn)
    assert not res["applied"] and res["gate"] == "legality"


def test_the_favour_asked_is_the_rule_governors_threshold():
    e = _engine()
    a = _house(e)
    need = float(P._cfg("GOV_RULE_FAVOUR_LICENCE"))
    _in_favour(e, a, pesos=need - 1)
    assert not aa.apply(e, a.name, "FOUND panadería", e.turn)[0]
    e.politics.gift(e.turn, a.name, P.GOVERNOR, 1.0)
    assert aa.apply(e, a.name, "FOUND panadería", e.turn)[0]


def test_the_licence_costs_what_the_building_costs_and_goes_to_the_real_caja():
    e = _engine()
    a = _house(e)
    _in_favour(e, a)
    gold, chest, money = a.gold, e.governor.treasury, e.money_stock()
    kinds = set(a.licenses)
    ok, msg = aa.apply(e, a.name, "FOUND panadería stone", e.turn)
    assert ok, msg
    fee = new_building_work_cost("finisher", "stone")           # what a player's new workshop in stone is charged for its work
    assert fee == pytest.approx(obras.cost(obras.plan("workshop", "stone", "new")) * config.LICENCE_FEE_MULT)
    assert a.gold == pytest.approx(gold - fee) and e.governor.treasury == pytest.approx(chest + fee)
    assert e.money_stock() == pytest.approx(money)             # house -> Real Caja: no money made or lost
    w = e.obras.pending_new(a)
    assert len(w) == 1 and w[0]["target"] == "workshop" and w[0]["material"] == "stone" and w[0]["chain"] == "grain"
    assert w[0]["_building"].licence == {"turn": e.turn, "fee": fee, "house": a.name}
    assert w[0]["_building"] not in a.buildings                 # not in service until its work is done
    assert a.licenses >= kinds | {"industry"}
    assert any(g["house"] == a.name and g["what"].startswith("negocio") and not g["revoked"] for g in e.politics.grants)


def test_means_and_rate():
    e = _engine()
    a = _house(e)
    e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
    fee = aa.licence_fee("workshop", config.BUILD_NEW_MATERIAL)
    a.gold = fee + 1.0                                          # the licence, and not the first turn of the work
    gold = a.gold
    ok, msg = aa.apply(e, a.name, "FOUND panadería", e.turn)
    assert not ok and "licencia cuesta" in msg and a.gold == gold
    a.gold = 5000.0
    assert aa.apply(e, a.name, "FOUND panadería", e.turn)[0]
    ok, msg = aa.apply(e, a.name, "FOUND telar", e.turn)        # FOUND_MAX_OPEN: one at a time
    assert not ok and "uno a la vez" in msg and len(e.obras.pending_new(a)) == 1


def test_a_dry_run_opens_nothing_and_takes_no_fee():
    e = _engine()
    a = _house(e)
    _in_favour(e, a)
    gold, chest = a.gold, e.governor.treasury
    grants = len(e.politics.grants)
    res = aa.preview(e, a.name, [{"verb": "FOUND", "where": "panadería", "material": None}], e.turn)
    assert res[0]["applied"], res
    assert (a.gold, e.governor.treasury, len(e.politics.grants)) == (gold, chest, grants) and not e.obras.pending_new(a)


def test_the_switch_off_refuses_every_licence(monkeypatch):
    monkeypatch.setattr(config, "LICENCES_ON", False)
    e = _engine()
    a = _house(e)
    _in_favour(e, a)
    ok, msg = aa.apply(e, a.name, "FOUND panadería", e.turn)
    assert not ok and not e.obras.pending_new(a)
    assert "FOUND" not in aa.orders_open(e, a.name)["verbs"]


def test_a_trade_outside_the_era_is_refused():
    e = _engine()
    a = _house(e, without=("workshop", "quina"))
    _in_favour(e, a)
    if e.goods_allowed is None or "quina_extract" in e.goods_allowed:
        pytest.skip("this scenario's era has quina")
    ok, msg = aa.apply(e, a.name, "FOUND botica", e.turn)
    assert not ok and "época" in msg


def test_a_trade_sold_here_but_not_yet_made_here_is_refused(monkeypatch):
    """Tools are sold in 1600 but made here only from 1650 (IMPORT_ONLY_BEFORE): no smithy is founded, by an order
    or by the rule (E82, found when the rule was switched on: the rule founded a smithy on every seed)."""
    from c1600.sim.resources import BASE_PRICES
    e = _engine()
    assert e.era == 1600 and "tools" in e.goods_allowed
    a = _house(e, without=("workshop", "iron"))
    _in_favour(e, a, gold=50000.0)
    ok, msg = aa.apply(e, a.name, "FOUND herrería", e.turn)
    assert not ok and "época" in msg and not e.obras.pending_new(a)
    assert "herrería" not in aa.orders_open(e, a.name)["where"]          # the briefing never offers it
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    for g in list(e.market.price_history):
        e.market.price_history[g] = [0.0] * config.RULE_FOUND_TURNS
    e.market.price_history["tools"] = [BASE_PRICES["tools"] * 5.0] * config.RULE_FOUND_TURNS
    assert aa.rule_house_founds(e, e.turn) == 0


def test_only_a_house_that_runs_buildings_of_its_own_may_found():
    """The standing gate (QA 2026-12-10, finding 4): a merchant house, a house with no building, and a house whose
    only buildings are a player's are refused, and nothing is paid."""
    from c1600.houses.merchant import Merchant
    e = _engine()
    m = next(a for a in e.agents if isinstance(a, Merchant) and not a.bankrupt)
    bare = _house(e)
    for a in (m, bare):
        _in_favour(e, a)
    kept, bare.buildings[:] = list(bare.buildings), []
    try:
        for a in (m, bare):
            gold = a.gold
            res = aa.apply_order(e, a.name, {"verb": "FOUND", "where": "panadería"}, e.turn)
            assert not res["applied"] and res["gate"] == "standing" and a.gold == gold, (a.name, res)
    finally:
        bare.buildings[:] = kept
    for b in bare.buildings:
        b.is_player_owned = True
    res = aa.apply_order(e, bare.name, {"verb": "FOUND", "where": "panadería"}, e.turn)
    assert not res["applied"] and res["gate"] == "standing"


def test_a_hacendado_who_founds_a_workshop_pays_alcabala_like_any_workshop():
    """QA 2026-12-10, finding 5: the tax tier is derived from the licences, and FOUND adds one."""
    e = _engine()
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.buildings and x.licenses == {"farm"})
    assert a.agent_type == "farmer"
    _in_favour(e, a)
    assert aa.apply(e, a.name, "FOUND panadería", e.turn)[0]
    assert a.licenses == {"farm", "industry"} and a.agent_type == "resident"


# --------------------------------------------------------------------------- the building
def test_the_founded_building_comes_into_service_works_and_money_keeps_its_names(monkeypatch):
    monkeypatch.setattr(config, "RULE_FOUND_ON", False)   # this house's own order alone: the rule would found more
    e = _engine()
    a = _house(e)
    _in_favour(e, a, gold=6000.0)
    n = len(a.buildings)
    assert aa.apply(e, a.name, "FOUND panadería", e.turn)[0]
    new = e.obras.pending_new(a)[0]["_building"]
    made = 0.0
    for _ in range(25):
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 0.01
        made += sum(new.production_this_turn.values()) if new in a.buildings else 0.0
    assert new in a.buildings and len(a.buildings) == n + 1 and not e.obras.pending_new(a)
    assert new.work is None and obras.condition_of(new) == "sound" and new.licence["house"] == a.name
    assert made > 0, "the founded bakery never baked"


def test_a_save_carries_the_licence_and_the_work(tmp_path):
    e = _engine()
    a = _house(e)
    _in_favour(e, a)
    assert aa.apply(e, a.name, "FOUND panadería", e.turn)[0]
    path = str(tmp_path / "w.c16")
    e.save(path)
    got = SimEngine.load(path)
    b = next(x for x in got.agents if x.name == a.name)
    w = got.obras.pending_new(b)
    assert len(w) == 1 and w[0]["_building"].licence["fee"] == aa.licence_fee("workshop", config.BUILD_NEW_MATERIAL)
    for _ in range(4):
        e.run_turn(); got.run_turn()
    assert round(got.money_stock(), 2) == round(e.money_stock(), 2)


# --------------------------------------------------------------------------- the briefing
def test_the_briefing_offers_found_only_to_a_house_that_could_pass():
    e = _engine()
    a = _house(e)
    assert "FOUND" not in aa.orders_open(e, a.name)["verbs"]            # no cash to spare: not a word
    a.gold += 6000
    o = aa.orders_open(e, a.name)
    assert "FOUND" not in o["verbs"] and any("FOUND" in h and "favour" in h for h in o["help"])   # the cash, not the favour
    e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
    o = aa.orders_open(e, a.name)
    lines = [h for h in o["help"] if '"verb":"FOUND"' in h]
    assert "FOUND" in o["verbs"] and 1 <= len(lines) <= config.FOUND_OFFER_MAX
    for h in lines:                                                      # every offered order passes when sent
        place = h.split('"where":"')[1].split('"')[0]
        assert place in o["where"]
        res = aa.preview(e, a.name, [{"verb": "FOUND", "where": place}], e.turn)
        assert res[0]["applied"], (place, res)


# --------------------------------------------------------------------------- the rule-driven houses (ruling A3)
def _dear(e, good, mult=3.0):
    from c1600.sim.resources import BASE_PRICES
    e.market.price_history[good] = list(e.market.price_history.get(good) or []) + [BASE_PRICES[good] * mult] * config.RULE_FOUND_TURNS


def test_a_rule_house_gives_for_the_favour_and_founds_what_is_dear(monkeypatch):
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    e = _engine()
    for g in e.market.price_history:                        # nothing else dear: the test names the one good
        e.market.price_history[g] = [0.0] * config.RULE_FOUND_TURNS
    _dear(e, "bread")
    rich = _house(e)
    rich.gold += 20000
    chest = e.governor.treasury
    assert aa.rule_house_founds(e, e.turn) == 1
    w = e.obras.pending_new(rich)
    assert len(w) == 1 and (w[0]["target"], w[0]["chain"]) == ("workshop", "grain")
    assert e.politics.favour(rich.name, e.turn) >= float(P._cfg("GOV_RULE_FAVOUR_LICENCE"))     # it gave first
    # the licence to the Real Caja; the gift is the Governor's own purse, spent among the notables (ledger.household)
    assert e.governor.treasury == pytest.approx(chest + aa.licence_fee("workshop", config.BUILD_NEW_MATERIAL))
    assert aa.rule_house_founds(e, e.turn) == 0             # no second bakery within RULE_FOUND_COOLDOWN turns
    assert abs(e.run_turn()["flows"]["unexplained"]) < 0.01


def test_rule_houses_found_nothing_that_is_not_dear_or_that_they_cannot_carry(monkeypatch):
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    e = _engine()
    for g in e.market.price_history:
        e.market.price_history[g] = [0.0] * config.RULE_FOUND_TURNS
    for a in e.agents:
        a.gold += 20000
    assert aa.rule_house_founds(e, e.turn) == 0             # rich houses, nothing dear
    for a in e.agents:
        a.gold = 300.0
    _dear(e, "bread")
    assert aa.rule_house_founds(e, e.turn) == 0             # a dear good, nobody who can carry the licence and the work
    assert not any(w["kind"] == "new" for w in e.obras.works)


def test_the_rule_passes_over_a_house_that_runs_those_works_and_a_trade_still_being_built(monkeypatch):
    """QA 2026-12-10: the baker founds no second bakery (finding 4); and nobody founds a trade while a new works of
    it is being built anywhere, however long the cooldown (finding 3)."""
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    e = _engine()
    for g in e.market.price_history:
        e.market.price_history[g] = [0.0] * config.RULE_FOUND_TURNS
    _dear(e, "bread")
    baker = next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt
                 and any((obras.kind_of(b), b.chain.name) == ("workshop", "grain") for b in a.buildings))
    for a in e.agents:
        a.gold = 300.0
    baker.gold = 50000.0                                    # the only house that could carry it already bakes
    assert aa.rule_house_founds(e, e.turn) == 0
    other = _house(e)
    other.gold = 50000.0
    assert aa.rule_house_founds(e, e.turn) == 1 and e.obras.pending_new(other)
    monkeypatch.setattr(config, "RULE_FOUND_COOLDOWN", 0)   # the cooldown over, the bakery still rising
    third = next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and a.buildings and a not in (baker, other)
                 and all((obras.kind_of(b), b.chain.name) != ("workshop", "grain") for b in a.buildings))
    third.gold = 50000.0
    assert aa.rule_house_founds(e, e.turn) == 0


def test_the_rule_is_on_and_patient_by_default():
    # E82 (2026-12-22): on, a good dear for 12 turns, no second founding of a trade within 24
    assert config.RULE_FOUND_ON is True
    assert (config.RULE_FOUND_TURNS, config.RULE_FOUND_COOLDOWN) == (12, 24)


@pytest.mark.slow
def test_money_keeps_its_names_with_rule_houses_founding(monkeypatch):
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    worst = 0.0
    for _ in range(100):
        worst = max(worst, abs(e.run_turn()["flows"]["unexplained"]))
    assert worst < 0.01
    assert any(g["what"].startswith("negocio") for g in e.politics.grants)


def test_an_abandoned_founded_work_loses_its_licence_fee_and_nothing_is_returned():
    """Daniel, 2026-12-10: no return. The fee stays in the Real Caja and the notice counts it."""
    e = _engine()
    a = _house(e, without=("workshop", "bread"))
    _in_favour(e, a)
    ok, msg = aa.apply(e, a.name, "FOUND panadería", e.turn)
    assert ok, msg
    w = [x for x in e.obras.works if x["_owner"] is a and x["kind"] == "new"][-1]
    fee = w["_building"].licence["fee"]
    gold, chest, events = a.gold, e.governor.treasury, []
    e.obras._abandon(w, events, "stalled", e.turn)
    assert (a.gold, e.governor.treasury) == (gold, chest) and fee > 0
    ev = events[-1]
    assert ev["licence_fee"] == fee and "{:.0f} pesos perdidos".format(w["paid"] + fee) in ev["description"]


def test_an_abandoned_work_without_a_licence_reports_as_before():
    e = _engine()
    a = _house(e, without=("workshop", "bread"))
    _in_favour(e, a)
    assert aa.apply(e, a.name, "FOUND panadería", e.turn)[0]
    w = [x for x in e.obras.works if x["_owner"] is a and x["kind"] == "new"][-1]
    w["_building"].licence = None                       # as a work that never had one
    events = []
    e.obras._abandon(w, events, "stalled", e.turn)
    assert "licence_fee" not in events[-1] and "{:.0f} pesos perdidos".format(w["paid"]) in events[-1]["description"]

