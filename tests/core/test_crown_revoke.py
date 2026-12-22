"""Revocation for cause (rulings E38, E83; config.CROWN_REVOKE_ON): the Governor's REVOKE needs a cause (a conviction
lately, or a fine to the Crown unpaid REVOKE_DEBT_TURNS turns), and REVOKE <house> building sends a building to the
Crown, which cries it at a remate (censos.py) and keeps the whole price; the house's fines are cleared."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import censos, obras, politics

B = "Compañía de Algodón"          # a cotton farm (425), a loom (350) and a tailor's (500) in the 1600 world
C = "Taller Moreau"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(4):
        e.run_turn()
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def _gov(e, aa, **o):
    return aa.apply_order(e, aa.GOVERNOR, dict(o, verb="REVOKE"), e.turn)


def _fine(e, aa, house, amount, age):
    """A fine the house cannot pay, laid `age` turns ago."""
    a = aa._find_agent(e, house)
    a.gold, keep = 0.0, a.gold
    aa._crown_fine(e, a, amount, e.turn)
    a.gold = keep
    loan = e.politics.owed_by(house, politics.CROWN)[-1]
    loan["due"] = loan["issued"] = e.turn - age
    return loan


def _convict(e, aa, house):
    aa._convict(e, aa._find_agent(e, house), [{"good": "cloth", "qty": 0, "cost": 10.0, "status": "hidden"}], e.turn)


def test_the_switch_is_on_by_default():
    assert config.CROWN_REVOKE_ON is True and config.REVOKE_DEBT_TURNS == 6 and config.REVOKE_CONVICTION_TURNS == 8


def test_no_cause_no_revocation_of_a_licence(world):
    e, aa = world
    c = aa._find_agent(e, C)
    lic = sorted(c.licenses)[0]
    r = _gov(e, aa, house=C, licence=lic)
    assert r["gate"] == "standing" and "causa" in r["message"] and lic in c.licenses


def test_a_conviction_answers_one_revocation(world):
    e, aa = world
    c = aa._find_agent(e, C)
    c.licenses |= {"trade", "industry"}
    _convict(e, aa, C)
    assert e.politics.cause(C, e.turn) == "conviction"
    assert _gov(e, aa, house=C, licence="trade")["applied"] and "trade" not in c.licenses
    assert e.politics.cause(C, e.turn) is None                       # the fine was paid from cash: no debt either
    assert _gov(e, aa, house=C, licence="industry")["gate"] == "standing"


def test_a_conviction_is_a_cause_only_for_a_while(world):
    e, aa = world
    _convict(e, aa, C)
    assert e.politics.cause(C, e.turn + config.REVOKE_CONVICTION_TURNS) == "conviction"
    assert e.politics.cause(C, e.turn + config.REVOKE_CONVICTION_TURNS + 1) is None


def test_a_fine_is_a_cause_only_once_it_has_stood_unpaid(world):
    e, aa = world
    loan = _fine(e, aa, C, 100.0, config.REVOKE_DEBT_TURNS - 1)
    assert e.politics.cause(C, e.turn) is None
    loan["due"] -= 1
    assert e.politics.cause(C, e.turn) == "debt"


@pytest.mark.parametrize("owed,place", [(0.0, None), (400.0, "algodonal"), (600.0, "sastrería")])
def test_the_crown_takes_the_smallest_building_that_covers_the_debt(world, owed, place):
    e, aa = world
    if owed:
        _fine(e, aa, B, owed, config.REVOKE_DEBT_TURNS)
    b = aa._crown_pick(e, aa._find_agent(e, B))
    fit = [x for x in aa._find_agent(e, B).buildings if obras.kind_of(x) in censos.PLEDGE_KINDS]
    if place is None:                                                 # nothing owed: the smallest
        assert censos.appraisal(b) == min(censos.appraisal(x) for x in fit)
    else:
        assert obras.place_of(b) == place


def test_a_revoked_building_goes_to_the_crowns_remate_and_the_fines_are_cleared(world):
    e, aa = world
    b_house = aa._find_agent(e, B)
    loan = _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    target = aa._crown_pick(e, b_house)
    gold0 = b_house.gold
    r = _gov(e, aa, house=B, licence="building")
    assert r["applied"], r
    assert target not in b_house.buildings and target.owner is None and b_house.gold == gold0
    assert loan["status"] == "comiso" and not e.politics.owed_by(B, politics.CROWN)
    rem = [x for x in e.censos.open_remates() if x.get("seller") == censos.CROWN]
    assert len(rem) == 1 and rem[0]["building"] is target and rem[0]["from"] == B
    assert rem[0]["floor"] == round(censos.appraisal(target) * config.CENSO_REMATE_FLOOR_SHARE, 2)
    assert any(g["revoked"] and g["house"] == B and g["what"].startswith("edificio") for g in e.politics.grants)
    assert e.politics.cause(B, e.turn) is None                       # the fine is cleared: no cause left


def test_the_crown_keeps_the_whole_price_and_the_old_house_gets_nothing(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {B}
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    assert _gov(e, aa, house=B, licence="building")["applied"]
    rem = [x for x in e.censos.open_remates() if x.get("seller") == censos.CROWN][0]
    buyer = aa._find_agent(e, "Hacienda San Marcos")
    buyer.gold = max(buyer.gold, 5000.0)
    aa.PERSISTENT_HOUSES = {B, buyer.name}
    price = float(int(rem["floor"]) + 50)
    ok, msg = aa.apply(e, buyer.name, "BID remate-{} {:.0f}".format(rem["id"], price), e.turn)
    assert ok and "Real Hacienda" in msg, msg
    logs = []
    while rem["status"] == "open":
        logs.append(e.run_turn())
    assert rem["status"] == "sold" and rem["winner"] == buyer.name and rem["building"] in buyer.buildings
    assert all(abs(tl["flows"]["unexplained"]) < 1.0 for tl in logs)
    sold = logs[-1]["censos"]["turn"]
    assert sold["crown_sold"] == price and sold["to_owners"] == 0.0 and sold["sold"] == 0.0
    assert any(x.get("kind") == "remate_vendido" and x.get("house") == buyer.name and x.get("surplus") == 0.0
               for x in logs[-1]["events"])


def test_the_crown_never_takes_a_pledged_building_or_a_cistern(world):
    e, aa = world
    house = aa._find_agent(e, "Aljibe de Santo Domingo")
    _fine(e, aa, house.name, 100.0, config.REVOKE_DEBT_TURNS)
    assert aa._crown_pick(e, house) is None
    r = _gov(e, aa, house=house.name, licence="building")
    assert r["gate"] == "standing" and "no tiene edificio" in r["message"]
    b_house = aa._find_agent(e, B)
    for b in b_house.buildings:                                      # pledge all three to the convent
        e.censos.censos[e.censos._id()] = {"id": -1, "house": B, "building": b, "place": obras.place_of(b), "kind": obras.kind_of(b),
                                           "principal": 1.0, "rate": 0.0, "issued": e.turn, "arrears": 0.0,
                                           "arrears_turns": 0, "paid": 0.0, "status": "open"}
    assert aa._crown_pick(e, b_house) is None


def test_the_rule_governor_revokes_a_building_for_a_fine_unpaid_six_turns(world):
    e, aa = world
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS - 1)
    assert aa.rule_governor(e, e.turn) == 0 or not any(x.get("seller") == censos.CROWN for x in e.censos.open_remates())
    e.politics.acts = {}
    for l in e.politics.owed_by(B, politics.CROWN):
        l["due"] -= 1
    aa.rule_governor(e, e.turn)
    rem = [x for x in e.censos.open_remates() if x.get("seller") == censos.CROWN]
    assert len(rem) == 1 and rem[0]["from"] == B and obras.place_of(rem[0]["building"]) == "algodonal"


def test_the_rule_governor_does_not_revoke_for_a_conviction(world):
    e, aa = world
    _convict(e, aa, C)
    aa.rule_governor(e, e.turn)
    assert not any(x.get("seller") == censos.CROWN for x in e.censos.open_remates())


def test_switched_off_revoke_is_at_his_will_and_takes_no_building(world, monkeypatch):
    monkeypatch.setattr(config, "CROWN_REVOKE_ON", False)
    e, aa = world
    c = aa._find_agent(e, C)
    lic = sorted(c.licenses)[0]
    assert _gov(e, aa, house=C, licence=lic)["applied"]
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    r = _gov(e, aa, house=B, licence="building")
    assert not r["applied"] and all(x.get("seller") != censos.CROWN for x in e.censos.open_remates())
    aa.rule_governor(e, e.turn)
    assert all(x.get("seller") != censos.CROWN for x in e.censos.open_remates())


def test_grant_takes_no_building_and_the_text_form_reads_one(world):
    e, aa = world
    assert aa.parse_action("GRANT {} building".format(C)) is None
    assert aa.parse_action("REVOKE {} edificio".format(C)) == {"verb": "REVOKE", "house": C, "licence": "building"}
    r = aa.apply_order(e, aa.GOVERNOR, {"verb": "GRANT", "house": C, "licence": "building"}, e.turn)
    assert not r["applied"]


def test_the_remate_line_names_the_crown(world):
    e, aa = world
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    assert _gov(e, aa, house=B, licence="building")["applied"]
    out, lines = {"obras": [], "help": []}, []
    buyer = aa._find_agent(e, "Hacienda San Marcos")
    buyer.gold = 5000.0
    aa._remate_open(e, buyer.name, buyer, out, lambda v, form, text: lines.append(text))
    assert any(t.startswith("Real Hacienda's remate of the algodonal that was {}'s".format(B)) for t in lines), lines


def test_a_book_saved_before_revocation_has_no_convictions_and_no_cause(world):
    e, aa = world
    del e.politics.__dict__["convictions"]
    assert e.politics.cause(C, e.turn) is None
    _convict(e, aa, C)
    assert e.politics.cause(C, e.turn) == "conviction"


# ---------------------------------------------------------------- QA 2026-12-22 (revocation), F2, and Daniel's answers to it

def _revoke_b(e, aa, owed=400.0):
    _fine(e, aa, B, owed, config.REVOKE_DEBT_TURNS)
    target = aa._crown_pick(e, aa._find_agent(e, B))
    r = _gov(e, aa, house=B, licence="building")
    assert r["applied"], r
    return target, [x for x in e.censos.open_remates() if x.get("seller") == censos.CROWN][-1]


def test_at_the_sale_the_real_caja_gets_the_whole_price_and_the_old_house_nothing(world):
    e, aa = world
    target, rem = _revoke_b(e, aa)
    buyer = aa._find_agent(e, "Hacienda San Marcos")
    buyer.gold = 5000.0
    aa.PERSISTENT_HOUSES = {buyer.name, B}
    price = float(int(rem["floor"]) + 50)
    assert aa.apply(e, buyer.name, "BID remate-{} {:.0f}".format(rem["id"], price), e.turn)[0]
    old = aa._find_agent(e, B)
    t0, g0, b0 = e.governor.treasury, old.gold, buyer.gold
    rem["closes"] = e.turn
    assert e.censos.step(e, e.turn) == [target]
    assert e.governor.treasury == t0 + price and old.gold == g0 and buyer.gold == b0 - price


def test_the_house_it_was_taken_from_may_not_bid_for_it(world):
    e, aa = world
    _target, rem = _revoke_b(e, aa)
    aa._find_agent(e, B).gold = 5000.0
    r = aa.apply_order(e, B, {"verb": "BID", "obra": "remate-{}".format(rem["id"]), "price": rem["floor"] + 10}, e.turn)
    assert r["gate"] == "standing" and not rem["bids"]


def test_fines_are_cleared_only_up_to_the_buildings_value(world):
    e, aa = world
    target, rem = _revoke_b(e, aa, owed=15000.0)
    assert obras.place_of(target) == "sastrería"                      # none covers it: the largest
    left = e.politics.owed_by(B, politics.CROWN)
    assert len(left) == 1 and left[0]["balance"] == 15000.0 - censos.appraisal(target)


def test_a_debt_allows_one_revocation_every_six_turns(world):
    e, aa = world
    c = aa._find_agent(e, C)
    c.licenses |= {"trade", "industry", "farm"}
    _fine(e, aa, C, 100000.0, config.REVOKE_DEBT_TURNS)
    assert _gov(e, aa, house=C, licence="trade")["applied"]
    assert _gov(e, aa, house=C, licence="farm")["gate"] == "standing"
    assert e.politics.cause(C, e.turn + config.REVOKE_DEBT_TURNS - 1) is None
    assert e.politics.cause(C, e.turn + config.REVOKE_DEBT_TURNS) == "debt"


def test_each_conviction_answers_one_revocation_no_more_no_less(world):
    e, aa = world
    c = aa._find_agent(e, C)
    c.licenses |= {"trade", "industry", "farm"}
    _convict(e, aa, C)
    _convict(e, aa, C)
    assert _gov(e, aa, house=C, licence="trade")["applied"]
    assert _gov(e, aa, house=C, licence="farm")["applied"]
    assert _gov(e, aa, house=C, licence="industry")["gate"] == "standing"


def test_a_building_under_works_is_taken_and_its_work_stops(world):
    e, aa = world
    house = aa._find_agent(e, B)
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    b = aa._crown_pick(e, house)
    w = e.obras.open(house, b, "repair", obras.material_of(b), e.turn)
    assert obras.open_work(b) is w
    assert _gov(e, aa, house=B, licence="building")["applied"]
    assert obras.open_work(b) is None and w not in e.obras.works and w not in (getattr(house, "open_works", None) or [])


def test_the_crown_never_takes_a_ruin_or_a_players_building(world):
    e, aa = world
    house = aa._find_agent(e, B)
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    first = aa._crown_pick(e, house)
    first.condition = "razed"
    second = aa._crown_pick(e, house)
    assert second is not first
    second.is_player_owned = True
    third = aa._crown_pick(e, house)
    assert third not in (first, second) and third is not None


def test_a_revoked_building_keeps_no_hands_and_no_order_of_its_old_house(world):
    e, aa = world
    house = aa._find_agent(e, B)
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    b = aa._crown_pick(e, house)
    b.workers = 7
    aa._overrides[(id(b), "price", "cloth")] = (9.0, e.turn)
    assert _gov(e, aa, house=B, licence="building")["applied"]
    assert b.workers == 0 and not any(k[0] == id(b) for k in aa._overrides)


def test_the_rate_gate_holds_a_building_revocation(world):
    e, aa = world
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    e.politics.acts = {e.turn: int(politics._cfg("GOV_ACTS_PER_TURN"))}
    assert _gov(e, aa, house=B, licence="building")["gate"] == "rate"
    assert not any(x.get("seller") == censos.CROWN for x in e.censos.open_remates())


def test_the_rule_governor_takes_one_building_a_turn(world):
    e, aa = world
    _fine(e, aa, B, 400.0, config.REVOKE_DEBT_TURNS)
    _fine(e, aa, C, 100.0, config.REVOKE_DEBT_TURNS)
    aa.rule_governor(e, e.turn)
    assert len([x for x in e.censos.open_remates() if x.get("seller") == censos.CROWN]) == 1


def test_the_remate_is_recorded_with_its_seller(world):
    e, aa = world
    _target, rem = _revoke_b(e, aa)
    snap = e.censos.snapshot(e.turn)
    assert [m["seller"] for m in snap["remates"] if m["id"] == rem["id"]] == [censos.CROWN]
    assert snap["turn"]["crown_taken"] == 1


def test_a_turn_begun_by_older_code_takes_a_building_without_failing(world):
    e, aa = world
    e.censos.this_turn = {k: v for k, v in e.censos.this_turn.items() if not k.startswith("crown")}
    _target, _rem = _revoke_b(e, aa)
    assert e.censos.this_turn["crown_taken"] == 1


def test_a_house_the_crown_emptied_may_found_and_bid_again(world):
    e, aa = world
    c = aa._find_agent(e, C)                                          # one building: the telar
    _fine(e, aa, C, 100.0, config.REVOKE_DEBT_TURNS)
    assert _gov(e, aa, house=C, licence="building")["applied"] and not c.buildings
    r = aa.apply_order(e, C, {"verb": "FOUND", "where": "telar"}, e.turn)
    assert r["gate"] == "legality" and "favor" in r["message"], r      # past the standing gate: only the favour stops it
    _target, rem = _revoke_b(e, aa)                                   # B's algodonal: no rule house but C may bid
    c.gold = 50000.0
    aa.PERSISTENT_HOUSES = {a.name for a in e.agents if a.name != C}
    assert aa.censo_turn(e, e.turn, close=False) >= 1 and C in rem["bids"]
