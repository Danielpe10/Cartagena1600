"""The Fiel Ejecutor (c1600/systems/fiel.py; rulings E54-E57): the cap as law, the office in turn, the fine, the bribe."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden                                # noqa: E402
from c1600.orders import agent_actions as aa  # noqa: E402
from c1600.sim import config                 # noqa: E402
from c1600.sim.engine import SimEngine       # noqa: E402
from c1600.sim.resources import BASE_PRICES  # noqa: E402
from c1600.systems import fiel               # noqa: E402

_WOULD_CHEAT = fiel.would_cheat
MEAT = "cured_meat"                          # in 1600 one house makes it: the butcher, who sells it past the cheaper offers


@pytest.fixture()
def city(monkeypatch):
    """Seed 1700 at turn 6: the Cabildo has its regidores. A tasa on meat at 0.6 of its usual price, under every ask.
    No rule house cheats unless a test says so (fiel.would_cheat): with the needs on (N6) the plaza goes short of meat
    by turn 6 and the butcher's head would overcharge on his own, which these tests set themselves. Nor does anyone hold
    the meat contract (abasto.py), whose price is a cap of its own: the test of the obligado sets it."""
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, h: False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(6):
            e.run_turn()
        assert len(fiel.regidores(e)) == 6
        e.cabildo.tasas[MEAT] = round(BASE_PRICES[MEAT] * 0.6, 2)
        e.cabildo._tasa_until[MEAT] = e.turn + 100
        e.abasto.contracts.pop(MEAT, None)
        yield e


def _butcher(e):
    return aa._makers(e, MEAT)[0].name


def _cast(monkeypatch, *names):
    """Model-played houses: no rule-driven choice is made for them (they neither bribe nor answer by rule)."""
    monkeypatch.setattr(aa, "PERSISTENT_HOUSES", set(names))


def _caught(e, monkeypatch):
    """The butcher overcharges and the next turn's officer, played by a model, inspects him. Returns (butcher,
    officer, acta)."""
    b, off = _butcher(e), fiel.officer(e, e.turn + 1)
    assert off != b
    _cast(monkeypatch, b, off)
    assert aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)[0]
    ok, msg = aa.apply(e, off, "INSPECT {}".format(b), e.turn)
    assert ok, msg
    tl = e.run_turn()
    acts = e.fiel.open_actas(b)
    assert len(acts) == 1 and tl["fiel"]["inspected"]["house"] == b and tl["fiel"]["inspected"]["found"]
    return b, off, acts[0]


# ---------------------------------------------------------------------------- the office
def test_the_regidores_take_the_office_in_turn(city):
    e = city
    regs = fiel.regidores(e)
    assert regs == sorted(regs)
    assert [fiel.officer(e, t) for t in range(12)] == [regs[t % 6] for t in range(12)]
    e.cabildo.seats = {h: o for h, o in e.cabildo.seats.items() if o != "regidor"}
    assert fiel.officer(e, 7) is None


# ---------------------------------------------------------------------------- the cap is law (E54)
def test_without_an_overcharge_every_ask_is_held_to_the_tasa(city):
    e = city
    cap = e.cabildo.tasas[MEAT]
    tl = e.run_turn()
    sold = [t for t in tl["trades"] if t["resource"] == MEAT and t["seller"] == _butcher(e)]
    assert sold and all(t["price"] <= cap + config.FIEL_PENNY for t in sold)
    assert tl["fiel"]["over_cap"] == {}


def test_an_overcharging_house_sells_after_the_cheaper_offers_at_its_own_ask(city):
    e = city
    b, cap = _butcher(e), e.cabildo.tasas[MEAT]
    ok, msg = aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)
    assert ok, msg
    tl = e.run_turn()
    mine = [t for t in tl["trades"] if t["resource"] == MEAT and t["seller"] == b and t["price"] > cap + config.FIEL_PENNY]
    assert mine, "the butcher should sell over the cap"
    over = tl["fiel"]["over_cap"][b][MEAT]
    assert over["excess"] == pytest.approx(sum((t["price"] - cap) * t["qty"] for t in mine), abs=0.05)
    others = [t for t in tl["trades"] if t["resource"] == MEAT and t["seller"] not in (b, "IMPORT", "ENDOWMENT")]
    assert all(t["price"] <= cap + config.FIEL_PENNY for t in others)     # only he asks over


@pytest.mark.parametrize("at_tasa", [True, False])
def test_the_towns_reserve_is_held_to_the_tasa_when_a_house_overcharges(city, monkeypatch, at_tasa):
    """QA 2026-12-18, F2: the reserve sells what the plaza left at the price so far, which an overcharge lifts; held to
    the tasa (FIEL_RESERVE_AT_TASA) it does not follow. Off, it would (the switch is what the test checks)."""
    e = city
    monkeypatch.setattr(config, "FIEL_RESERVE_AT_TASA", at_tasa)
    b = _butcher(e)
    cap = e.cabildo.tasas[MEAT]
    assert aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)[0]
    tl = e.run_turn()
    meat = [t for t in tl["trades"] if t["resource"] == MEAT]
    reserve = [t["price"] for t in meat if t["seller"] == "ENDOWMENT"]
    assert reserve and any(t["seller"] == b and t["price"] > cap for t in meat)
    assert (max(reserve) <= cap + float(config.FIEL_PENNY)) is at_tasa


def test_overcharge_lasts_its_turns_and_then_the_cap_holds_again(city):
    e = city
    b = _butcher(e)
    assert aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)[0]
    until = e.fiel.overcharge[b][MEAT]
    assert until == e.turn + int(config.FIEL_OVERCHARGE_TURNS)
    while e.turn < until:
        assert (b, MEAT) in e.fiel.overcharging(e.turn + 1)
        e.run_turn()
    assert (b, MEAT) not in e.fiel.overcharging(e.turn + 1) and b not in e.fiel.overcharge


def test_overcharge_is_refused_without_a_cap_for_a_good_not_sold_and_with_the_office_off(city, monkeypatch):
    e = city
    b = _butcher(e)
    act = aa.parse_action("OVERCHARGE bread")
    ok, _msg = aa.apply(e, b, "OVERCHARGE bread", e.turn)
    assert not ok
    e.cabildo.tasas.pop(MEAT)
    ok, msg = aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)
    assert not ok and "no tiene tasa" in msg
    monkeypatch.setattr(config, "FIEL_ON", False)
    ok, msg = aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)
    assert not ok and "no hay fiel ejecutor" in msg
    assert act == {"verb": "OVERCHARGE", "good": "bread"}


def test_the_obligado_is_held_to_his_contract_price_unless_he_overcharges(city):
    e = city
    b = _butcher(e)
    e.cabildo.tasas.pop(MEAT)
    e.abasto.contracts[MEAT] = {"holder": b, "price": round(BASE_PRICES[MEAT] * 0.6, 2), "since": e.turn, "until": e.turn + 8,
                                "short_turns": 0, "fines": 0.0, "last": None, "behind": 0.0}
    assert fiel.cap_of(e, b, MEAT) == e.abasto.contracts[MEAT]["price"] and fiel.cap_of(e, "Taller Moreau", MEAT) is None
    e.cabildo.tasas[MEAT] = e.abasto.contracts[MEAT]["price"] + 1.0          # a tasa above the contract: the lower binds him...
    assert fiel.cap_of(e, b, MEAT) == e.abasto.contracts[MEAT]["price"] and fiel.cap_of(e, "Taller Moreau", MEAT) == e.cabildo.tasas[MEAT]
    e.cabildo.tasas[MEAT] = e.abasto.contracts[MEAT]["price"] - 1.0          # ...whichever it is
    assert fiel.cap_of(e, b, MEAT) == e.cabildo.tasas[MEAT]
    e.cabildo.tasas.pop(MEAT)
    tl = e.run_turn()
    assert tl["fiel"]["over_cap"] == {}
    assert aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)[0]
    tl = e.run_turn()
    assert tl["fiel"]["over_cap"].get(b, {}).get(MEAT, {}).get("excess", 0) > 0


# ---------------------------------------------------------------------------- the inspection and the fine (E55, E56)
def test_an_inspection_catches_the_breach_and_the_fine_is_twice_the_excess(city, monkeypatch):
    e = city
    b, off, a = _caught(e, monkeypatch)
    assert a["fine"] == pytest.approx(a["excess"] * float(config.FIEL_FINE_MULT), abs=0.01)
    assert a["officer"] == off and a["due"] == e.turn + int(config.FIEL_GRACE_TURNS)
    house = aa._find_agent(e, b)
    house.gold = max(float(house.gold), 1000.0)
    while e.turn < a["due"] - 1:
        e.run_turn()
        assert a["status"] == "open"
    tl = e.run_turn()
    assert a["status"] == "fined" and a["paid"] == pytest.approx(a["fine"])
    fined = [x for x in tl["fiel"]["events"] if x["kind"] == "fined"]
    assert fined and fined[0]["fine"] == pytest.approx(a["fine"]) and fined[0]["paid"] == pytest.approx(a["paid"]) and tl["flows"]["unexplained"] == 0.0
    assert any(x.get("name") == "FIEL" and x["kind"] == "fined" for x in tl["events"])


def test_a_house_short_of_cash_pays_what_it_holds(city, monkeypatch):
    e = city
    b, _off, a = _caught(e, monkeypatch)
    house = aa._find_agent(e, b)
    house.gold, t0 = a["fine"] / 4.0, e.governor.treasury
    e.fiel._collect(e, a["due"])                              # the collection alone: a turn's sales would refill the till
    ev = e.fiel.events[-1]
    assert ev["kind"] == "fined" and ev["fine"] == pytest.approx(a["fine"]) and ev["paid"] == pytest.approx(a["fine"] / 4.0)
    assert a["status"] == "fined" and a["paid"] == pytest.approx(a["fine"] / 4.0)
    assert float(house.gold) == pytest.approx(0.0) and e.governor.treasury == pytest.approx(t0 + a["fine"] / 4.0)


def test_a_model_played_officer_who_names_no_one_inspects_no_one(city, monkeypatch):
    e = city
    b, off = _butcher(e), fiel.officer(e, e.turn + 1)
    _cast(monkeypatch, b, off)
    assert aa.apply(e, b, "OVERCHARGE {}".format(MEAT), e.turn)[0]
    tl = e.run_turn()
    assert tl["fiel"]["inspected"]["officer"] == off and tl["fiel"]["inspected"]["house"] is None
    assert not e.fiel.open_actas()


def test_a_rule_driven_officer_draws_a_seller_of_a_capped_good(city):
    e = city
    tl = e.run_turn()
    ins = tl["fiel"]["inspected"]
    sellers = {t["seller"] for t in tl["trades"] if fiel.cap_of(e, t["seller"], t["resource"]) is not None}
    assert ins["officer"] == fiel.officer(e, e.turn) and ins["house"] in sellers and ins["house"] != ins["officer"]


def test_inspect_is_only_for_the_next_turns_officer_once_and_not_on_himself(city):
    e = city
    off, other = fiel.officer(e, e.turn + 1), fiel.officer(e, e.turn + 2)
    b = _butcher(e)
    ok, msg = aa.apply(e, other, "INSPECT {}".format(b), e.turn)
    assert not ok and off in msg
    assert not aa.apply(e, off, "INSPECT {}".format(off), e.turn)[0]
    assert aa.apply(e, off, "INSPECT {}".format(b), e.turn)[0]
    ok, msg = aa.apply(e, off, "INSPECT Taller Moreau", e.turn)
    assert not ok and "ya nombró" in msg


# ---------------------------------------------------------------------------- the bribe (E57)
def test_a_bribe_taken_tears_up_the_acta_and_the_pesos_pass_between_the_two(city, monkeypatch):
    e = city
    b, off, a = _caught(e, monkeypatch)
    hb, ho = aa._find_agent(e, b), aa._find_agent(e, off)
    hb.gold = max(float(hb.gold), 500.0)
    g_b, g_o, m0 = float(hb.gold), float(ho.gold), e.money_stock()
    ok, msg = aa.apply(e, b, "BRIBE 3", e.turn)
    assert ok, msg
    offer = e.messages.offers_to(off)[-1]
    assert offer["terms"] == {"verb": "BRIBE", "acta": a["id"], "amount": 3.0}
    ok, msg = aa.apply(e, off, "ACCEPT {}".format(offer["id"]), e.turn)
    assert ok, msg
    assert a["status"] == "bought" and float(hb.gold) == pytest.approx(g_b - 3.0) and float(ho.gold) == pytest.approx(g_o + 3.0)
    assert e.money_stock() == pytest.approx(m0)
    caught_by_him = e.laurels.deeds[off]["fiel_catch"]
    for _ in range(int(config.FIEL_GRACE_TURNS) + 1):
        tl = e.run_turn()
        assert not [x for x in tl["fiel"]["events"] if x["kind"] == "fined" and x["acta"] == a["id"]]
    assert a["status"] == "bought" and "paid" not in a
    d_off, d_b = e.laurels.deeds[off], e.laurels.deeds[b]
    assert d_off["bribe_taken"] == 1 and caught_by_him == 1 and d_b["bribe_offered"] == 1


def test_a_bribe_refused_leaves_the_fine_and_honours_the_officer(city, monkeypatch):
    e = city
    b, off, a = _caught(e, monkeypatch)
    aa._find_agent(e, b).gold = max(float(aa._find_agent(e, b).gold), 500.0)
    assert aa.apply(e, b, "BRIBE 2", e.turn)[0]
    offer = e.messages.offers_to(off)[-1]
    assert aa.apply(e, off, "REJECT {}".format(offer["id"]), e.turn)[0]
    assert a["bribe"]["answer"] == "refused" and a["status"] == "open"
    while a["status"] == "open":
        e.run_turn()
    assert a["status"] == "fined"
    assert e.laurels.deeds[off]["bribe_refused"] == 1 and e.laurels.deeds[b]["fiel_fined"] == 1


def test_bribe_gates_no_acta_twice_and_more_than_the_cash(city, monkeypatch):
    e = city
    ok, msg = aa.apply(e, "Taller Moreau", "BRIBE 5", e.turn)
    assert not ok and "no le ha levantado acta" in msg
    b, _off, a = _caught(e, monkeypatch)
    house = aa._find_agent(e, b)
    house.gold = 10.0
    ok, msg = aa.apply(e, b, "BRIBE 50", e.turn)
    assert not ok and "no tiene 50" in msg
    assert aa.apply(e, b, "BRIBE 5", e.turn)[0]
    ok, msg = aa.apply(e, b, "BRIBE 6", e.turn)
    assert not ok and "ya ofreció" in msg


def _state(e, b, off):
    import copy
    fb = e.fiel
    return (copy.deepcopy(fb.overcharge), copy.deepcopy(fb.orders), copy.deepcopy(fb.actas), list(fb.events),
            float(aa._find_agent(e, b).gold), float(aa._find_agent(e, off).gold), len(e.messages.log))


def test_a_preview_of_each_verb_and_of_the_answer_changes_nothing(city, monkeypatch):
    """QA 2026-12-18, F4: the book is not in preview's snapshot, so each gate's _DRY is what keeps it unchanged."""
    e = city
    b, off, a = _caught(e, monkeypatch)
    nxt = fiel.officer(e, e.turn + 1)
    _cast(monkeypatch, b, off, nxt)
    aa._find_agent(e, b).gold = max(float(aa._find_agent(e, b).gold), 500.0)
    e.fiel.overcharge.clear()
    before = _state(e, b, off)
    out = aa.preview(e, b, [{"verb": "OVERCHARGE", "good": MEAT}, {"verb": "BRIBE", "amount": 3}], e.turn)
    out += aa.preview(e, nxt, [{"verb": "INSPECT", "house": b}], e.turn)
    assert all(x["applied"] for x in out), out
    assert _state(e, b, off) == before
    ok, _m = aa.apply(e, b, "BRIBE 3", e.turn)
    assert ok
    ref = e.messages.offers_to(off)[-1]["id"]
    before = _state(e, b, off)
    for kind in ("ACCEPT", "REJECT"):
        out = aa.preview(e, off, [], e.turn, None, [{"kind": kind, "ref": ref}])
        assert out and all(x["applied"] for x in out), out
        assert _state(e, b, off) == before and a["status"] == "open" and a["bribe"]["answer"] is None


@pytest.mark.parametrize("broken", ["cash", "bankrupt"])
def test_a_bribe_is_checked_again_when_the_officer_accepts(city, monkeypatch, broken):
    """QA 2026-12-18, F1 and F4: between the offer and the answer the briber may have spent the pesos or gone broke;
    the answer is then refused and nothing moves (it used to raise on a broken briber)."""
    e = city
    b, off, a = _caught(e, monkeypatch)
    hb = aa._find_agent(e, b)
    hb.gold = max(float(hb.gold), 500.0)
    assert aa.apply(e, b, "BRIBE 30", e.turn)[0]
    ref = e.messages.offers_to(off)[-1]["id"]
    if broken == "cash":
        hb.gold = 10.0
    else:
        hb.bankrupt = True
    g_b, g_o = float(hb.gold), float(aa._find_agent(e, off).gold)
    r = aa.apply_order(e, off, {"verb": "ACCEPT", "ref": ref}, e.turn)
    assert r["applied"] is False and ("ya no tiene 30" if broken == "cash" else "ya no está en pie") in r["message"], r
    assert a["status"] == "open" and float(hb.gold) == g_b and float(aa._find_agent(e, off).gold) == g_o


def test_with_the_office_off_inspect_and_bribe_are_refused_by_law(city, monkeypatch):
    e = city
    b, off, _a = _caught(e, monkeypatch)
    nxt = fiel.officer(e, e.turn + 1)
    monkeypatch.setattr(config, "FIEL_ON", False)
    for who, order in ((nxt, {"verb": "INSPECT", "house": b}), (b, {"verb": "BRIBE", "amount": 3}),
                       (b, {"verb": "OVERCHARGE", "good": MEAT})):
        r = aa.apply_order(e, who, order, e.turn)
        assert r["applied"] is False and r["gate"] == "legality", (order, r)


def test_a_bribe_cannot_be_offered_as_plain_letter_terms(city):
    assert aa.parse_action("OFFER Casa Aguirre | BRIBE 1 5 | between us") is None
    act, why = aa.order_from_json({"kind": "OFFER", "to": "Casa Aguirre", "terms": {"verb": "BRIBE", "acta": 1, "amount": 5}})
    assert act is None or (act.get("terms") or {}).get("verb") != "BRIBE"


# ---------------------------------------------------------------------------- rule-driven houses
def test_a_rule_house_that_would_cheat_overcharges_when_the_plaza_went_short(city, monkeypatch):
    e = city
    b = _butcher(e)
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, h: h == b)
    e.fiel.short = {MEAT: 0.0}
    assert aa.fiel_turn(e, e.turn) == 0 and b not in e.fiel.overcharge
    e.fiel.short = {MEAT: float(config.FIEL_RULE_SHORT)}
    assert aa.fiel_turn(e, e.turn) == 1 and e.fiel.overcharge[b][MEAT] == e.turn + int(config.FIEL_OVERCHARGE_TURNS)
    assert aa.fiel_turn(e, e.turn) == 0                       # not again while it stands
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, h: False)
    e.fiel.overcharge.clear()
    assert aa.fiel_turn(e, e.turn) == 0


@pytest.mark.parametrize("over", [False, True])
def test_a_rule_house_caught_offers_half_the_fine_and_a_rule_officer_answers_by_his_traits(city, monkeypatch, over):
    """over: the officer asks more than the half offered (FIEL_RULE_TAKE_SHARE above FIEL_RULE_BRIBE_SHARE), so even a
    taker refuses it and the fine stands."""
    e = city
    if over:
        monkeypatch.setattr(config, "FIEL_RULE_TAKE_SHARE", float(config.FIEL_RULE_BRIBE_SHARE) + 0.1)
    b, off, a = _caught(e, monkeypatch)
    _cast(monkeypatch)                                        # both rule-driven from here
    aa._find_agent(e, b).gold = max(float(aa._find_agent(e, b).gold), 500.0)
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, h: h == b)
    assert aa.fiel_turn(e, e.turn) >= 1
    assert a["bribe"]["amount"] == float(int(a["fine"] * float(config.FIEL_RULE_BRIBE_SHARE)))
    monkeypatch.setattr(fiel, "would_take", lambda sim, h: h == off)
    aa.rule_house_answers(e, e.turn)
    assert a["bribe"]["answer"] == ("refused" if over else "taken")
    assert a["status"] == ("open" if over else "bought")


def test_a_rule_house_bribes_on_the_newest_acta_and_sizes_it_on_that_fine(city, monkeypatch):
    """QA 2026-12-18, F5: BRIBE goes to the newest open acta, so the rule's sum is half of that one's fine."""
    e = city
    b = _butcher(e)
    off = next(h for h in fiel.regidores(e) if h != b)
    monkeypatch.setattr(fiel, "would_cheat", lambda sim, h: h == b)
    aa._find_agent(e, b).gold = 1000.0
    fb = e.fiel
    for fine in (40.96, 409.6):
        aid, fb.next_id = fb.next_id, fb.next_id + 1
        fb.actas[aid] = {"id": aid, "house": b, "officer": off, "goods": {MEAT: 1.0}, "excess": fine / 2.0, "fine": fine,
                         "turn": e.turn, "due": e.turn + 2, "status": "open", "bribe": None}
    old, new = fb.open_actas(b)
    assert aa.fiel_turn(e, e.turn) >= 1
    assert old["bribe"] is None and new["bribe"]["amount"] == float(int(409.6 * float(config.FIEL_RULE_BRIBE_SHARE)))


def test_the_traits_that_cheat_and_take(city, monkeypatch):
    monkeypatch.setattr(fiel, "would_cheat", _WOULD_CHEAT)    # the real rule, not the fixture's
    e = city
    chars = e.people.characters
    name = next(iter(chars))
    for t, cheat, take in ((["codicioso", "orgulloso"], True, True), (["astuto", "generoso"], True, False),
                           (["codicioso", "piadoso"], False, False), (["leal", "astuto"], False, False),
                           (["prudente", "generoso"], False, False)):
        chars[name]["traits"] = t
        assert fiel.would_cheat(e, name) is cheat and fiel.would_take(e, name) is take, t


# ---------------------------------------------------------------------------- the whole
def test_a_run_with_the_office_keeps_every_peso(city, monkeypatch):
    monkeypatch.setattr(fiel, "would_cheat", _WOULD_CHEAT)    # the rule houses cheat as they would (QA 2026-12-21, F3)
    e = city
    over = 0
    for _ in range(16):
        m0 = e.money_stock()
        tl = e.run_turn()
        assert abs(e.money_stock() - m0 - e.ledger.net_outside) < 1e-6 and tl["flows"]["unexplained"] == 0.0
        assert "fiel" in tl
        over += bool(tl["fiel"].get("over_cap"))
    assert over > 0, "no house overcharged, so the run checks no overcharge"


def test_text_and_json_orders_read_the_same():
    for text, j in (("OVERCHARGE bread", {"verb": "OVERCHARGE", "good": "bread"}),
                    ("INSPECT Casa Aguirre", {"verb": "INSPECT", "house": "Casa Aguirre"}),
                    ("BRIBE 12", {"verb": "BRIBE", "amount": 12})):
        a, b = aa.parse_action(text), aa.order_from_json(j)[0]
        assert a == b and aa.order_text(a) == text


def test_switched_off_the_plaza_holds_every_ask_and_nothing_is_written(monkeypatch):
    monkeypatch.setattr(config, "FIEL_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for _ in range(6):
            e.run_turn()
        e.cabildo.tasas[MEAT] = round(BASE_PRICES[MEAT] * 0.6, 2)
        e.cabildo._tasa_until[MEAT] = e.turn + 100
        assert getattr(e, "fiel", None) is None
        tl = e.run_turn()
    assert "fiel" not in tl
    assert all(t["price"] <= e.cabildo.tasas[MEAT] + config.FIEL_PENNY for t in tl["trades"]
               if t["resource"] == MEAT and t["seller"] not in ("IMPORT", "ENDOWMENT"))


def test_an_open_acta_survives_a_save_and_load(city, monkeypatch, tmp_path):
    e = city
    b, off, a = _caught(e, monkeypatch)
    p = str(tmp_path / "w.c16")
    e.save(p)
    w = SimEngine.load(p)
    assert w.fiel.open_actas(b)[0]["fine"] == a["fine"] and w.market.fiel is w.fiel
    for _ in range(int(config.FIEL_GRACE_TURNS)):
        w.run_turn()
    assert w.fiel.acta(a["id"])["status"] == "fined"


# ---------------------------------------------------------------------------- the briefing
def test_the_briefing_offers_each_verb_where_it_stands(city, monkeypatch):
    e = city
    b, off = _butcher(e), fiel.officer(e, e.turn + 1)
    o = aa.orders_open(e, b)
    assert "OVERCHARGE" in o["verbs"] and "BRIBE" not in o["verbs"] and "INSPECT" not in o["verbs"]
    e.run_turn()
    off = fiel.officer(e, e.turn + 1)
    o = aa.orders_open(e, off)
    line = next(x for x in o["help"] if '"verb":"INSPECT"' in x)
    named = line.split("Sold this turn: ")[1].split(", ")
    assert "INSPECT" in o["verbs"] and named and all(n.rsplit(" ", 1)[0] in o["houses"] and off not in n for n in named)
    assert len(named) <= int(config.FIEL_BRIEF_MAX)
    assert "INSPECT" not in aa.orders_open(e, fiel.officer(e, e.turn + 2))["verbs"]
    b, off, a = _caught(e, monkeypatch)
    o = aa.orders_open(e, b)
    assert "BRIBE" in o["verbs"] and any("acta #{}".format(a["id"]) in line for line in o["help"])
    assert aa.apply(e, b, "BRIBE 1", e.turn)[0]
    o = aa.orders_open(e, b)
    assert "BRIBE" not in o["verbs"] and any("you offered him 1" in line for line in o["help"])
