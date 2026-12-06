"""The Cabildo: elections, motions, the Governor's veto, tasas, loss of seats (cabildo.py; POLITICS_DESIGN.md, P3)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from c1600.systems import cabildo
from c1600.sim.engine import SimEngine

A, B, C = "Casa Aguirre", "Compañía de Algodón", "Taller Moreau"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def _seat(e, aa, houses):
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate(houses)}
    aa.PERSISTENT_HOUSES = set(houses)            # they vote only when told to


def test_an_election_one_vote_per_house_the_most_voted_are_alcaldes(world):
    e, aa = world
    assert e.cabildo.next_election(e.turn) == 5
    aa.PERSISTENT_HOUSES = {A, B, C}
    assert aa.apply(e, A, "STAND", e.turn)[0] and aa.apply(e, A, "STAND", e.turn)[0] is False      # once
    assert aa.apply(e, B, "VOTE " + C, e.turn)[0] is False                                            # C does not stand
    assert aa.apply(e, B, "VOTE " + A, e.turn)[0] and aa.apply(e, C, "VOTE " + A, e.turn)[0]
    assert aa.apply(e, B, "VOTE " + A, e.turn)[0] is False                                            # one vote
    logs = [e.run_turn() for _ in range(2)]                                                             # turn 5: election
    assert e.cabildo.seats.get(A) == "alcalde" and len(e.cabildo.seats) == len(cabildo.OFFICES)
    tally = next(x for tl in logs for x in tl["cabildo"]["events"] if x["kind"] == "elected")["tally"]
    assert tally[A] >= 2 and sum(tally.values()) <= len([a for a in e.agents if not a.bankrupt])
    assert any("Elecciones del Cabildo" in c for tl in logs for c in tl["chronicle"])
    assert all(abs(tl["flows"]["unexplained"]) < 1.0 for tl in logs)


def test_only_a_councillor_moves_and_the_gates_hold(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    good = "cloth"
    lo, hi = aa._price_bounds(good)
    assert aa.apply_order(e, "Minas del Chocó", {"verb": "TASA", "good": good, "amount": lo + 1}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, A, {"verb": "TASA", "good": good, "amount": hi * 2}, e.turn)["gate"] == "rate"
    assert aa.apply_order(e, A, {"verb": "TASA", "good": good, "amount": lo + 1}, e.turn)["applied"]
    assert aa.apply_order(e, A, {"verb": "BREAK", "good": good}, e.turn)["gate"] in ("rate", "standing")
    m = e.cabildo.open_motions()[0]
    assert m["votes"] == {A: True}
    assert aa.apply_order(e, "Minas del Chocó", {"verb": "AYE", "n": m["id"]}, e.turn)["gate"] == "standing"
    assert aa.parse_action("TASA cloth 9") == {"verb": "TASA", "good": "cloth", "amount": 9.0}


def test_a_carried_tasa_waits_for_the_governor_then_caps_the_plaza(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    good = "cloth"
    lo, _hi = aa._price_bounds(good)
    cap = round(lo * 1.05, 2)
    aa.apply(e, A, "TASA {} {}".format(good, cap), e.turn)
    mid = e.cabildo.open_motions()[0]["id"]
    aa.apply(e, B, "AYE {}".format(mid), e.turn)
    e.cabildo.tally(e.turn)
    assert e.cabildo.motions[mid]["status"] == "passed" and not e.cabildo.tasas
    assert "VETO" in aa.orders_open(e, aa.GOVERNOR)["verbs"]
    e.run_turn()                                                         # next turn: in force
    assert e.cabildo.motions[mid]["status"] == "enacted" and e.cabildo.tasas[good] == cap
    tl = e.run_turn()
    sold = [t for t in tl["trades"] if t["resource"] == good]
    assert sold and all(t["price"] <= cap + 1e-6 for t in sold)
    assert abs(tl["flows"]["unexplained"]) < 1.0


def test_the_governor_may_veto_and_a_rule_governor_shields_his_favourites(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    lo, _hi = aa._price_bounds("cloth")
    aa.apply(e, A, "TASA cloth {}".format(lo + 1), e.turn)
    mid = e.cabildo.open_motions()[0]["id"]
    aa.apply(e, B, "AYE {}".format(mid), e.turn)
    e.cabildo.tally(e.turn)
    assert aa.apply(e, aa.GOVERNOR, "VETO {}".format(mid), e.turn)[0]
    assert e.cabildo.motions[mid]["status"] == "vetoed"
    assert aa.apply(e, A, "VETO {}".format(mid), e.turn)[0] is False                   # only the Governor
    maker = aa._makers(e, "cloth")[0]
    maker.gold = 5000.0
    aa.apply_order(e, maker.name, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 100}, e.turn)
    aa.apply(e, A, "TASA cloth {}".format(lo + 1), e.turn + 1)
    m2 = e.cabildo.open_motions()[0]
    aa.apply(e, B, "AYE {}".format(m2["id"]), e.turn + 1)
    e.cabildo.tally(e.turn + 1)
    aa.cabildo_step(e, e.turn + 2)
    assert m2["status"] == "vetoed" and "cloth" not in e.cabildo.tasas


def test_breaking_a_guild_and_nominating_a_house_for_a_licence(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    makers = [m.name for m in aa._makers(e, "cloth")][:2]
    e.gremios.propose(makers[0], "cloth", 10.0, e.turn)
    e.gremios.join(makers[1], "cloth", e.turn)
    assert "cloth" in e.gremios.gremios
    target = next(a for a in e.agents if not a.bankrupt and isinstance(getattr(a, "licenses", None), set)
                  and "trade" not in a.licenses and a.name not in (A, B, C))
    assert aa.apply(e, A, "BREAK cloth", e.turn)[0]
    assert aa.apply(e, B, "NOMINATE " + target.name, e.turn)[0]
    for m in e.cabildo.open_motions():
        for h in (A, B, C):
            if h not in m["votes"]:
                aa.apply(e, h, "AYE {}".format(m["id"]), e.turn)
    e.cabildo.tally(e.turn)
    aa.cabildo_step(e, e.turn + 1)
    assert "cloth" not in e.gremios.gremios and "trade" in target.licenses


def test_a_councillor_loses_the_seat_when_fined_or_broken(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    assert aa.apply_order(e, aa.GOVERNOR, {"verb": "FINE", "house": A, "amount": 10}, e.turn)["applied"]
    aa._find_agent(e, B).bankrupt = True
    tl = e.run_turn()
    assert A not in e.cabildo.seats and B not in e.cabildo.seats and C in e.cabildo.seats
    assert any("pierde su asiento" in c for c in tl["chronicle"])


def test_a_dry_run_leaves_no_trace(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    lo, _hi = aa._price_bounds("cloth")
    res = aa.preview(e, A, [{"verb": "STAND"}, {"verb": "TASA", "good": "cloth", "amount": lo + 1}], e.turn)
    assert all(r["applied"] for r in res)
    assert not e.cabildo.candidates and not e.cabildo.motions and e.market.tasas is e.cabildo.tasas


def test_the_prompt_offers_the_council_to_those_who_may_use_it(world):
    e, aa = world
    assert "STAND" in aa.orders_open(e, A)["verbs"] and "TASA" not in aa.orders_open(e, A)["verbs"]
    _seat(e, aa, [A, B, C])
    assert {"TASA", "NOMINATE"} <= set(aa.orders_open(e, A)["verbs"])
    aa.apply(e, A, "STAND", e.turn)
    assert "VOTE" in aa.orders_open(e, B)["verbs"]
    tab = "\n".join(cabildo.lines_for(e.cabildo.snapshot(e.turn), A, e.turn))
    assert "You hold a seat" in tab and A in tab and "You may STAND" not in tab
