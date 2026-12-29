"""Debts, gifts and the Governor's court (politics.py, docs/core/POLITICS_DESIGN.md, phases P1 and P2)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim import config
from c1600.systems import politics
from c1600.sim.engine import SimEngine

A, B, C = "Casa Aguirre", "Compañía de Algodón", "Taller Moreau"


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


def _lend(e, aa, lender, borrower, amount, due):
    la, ba = aa._find_agent(e, lender), aa._find_agent(e, borrower)
    la.gold -= amount
    ba.gold += amount
    return e.politics.lend(e.turn, lender, borrower, amount, 0.05, due, "offer", la.id)


def test_a_loan_is_offered_accepted_and_repaid_when_due_with_money_conserved(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {A, B}                       # neither answers by rule
    a, b = aa._find_agent(e, A), aa._find_agent(e, B)
    a.gold, b.gold = 3000.0, 400.0
    r = aa.apply_order(e, A, {"verb": "OFFER", "to": B, "terms": {"verb": "LOAN", "amount": 200, "rate": 5, "turns": 2}}, e.turn)
    assert r["applied"], r
    ref = max(e.messages.open)
    assert aa.apply(e, B, "ACCEPT {}".format(ref), e.turn)[0]
    assert a.gold == 2800.0 and b.gold == 600.0
    loan = e.politics.owed_by(B, A)[0]
    assert loan["due"] == e.turn + 2 and b._active_loans and b._active_loans[0]["lender"] == A
    logs = [e.run_turn() for _ in range(3)]
    assert loan["status"] == "paid" and loan["paid"] > 200          # principal and interest
    assert all(abs(tl["flows"]["unexplained"]) < 1.0 for tl in logs)
    assert any(x.get("kind") == "paid_off" for tl in logs for x in tl["politics"]["events"])


def test_the_gates_on_loans(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {A, B}
    aa._find_agent(e, A).gold = 100.0
    offer = lambda **t: aa.apply_order(e, A, {"verb": "OFFER", "to": B, "terms": dict({"verb": "LOAN", "amount": 20, "rate": 5, "turns": 3}, **t)}, e.turn)
    assert offer(amount=50)["gate"] == "means"                       # more than 30% of its cash
    assert offer(rate=40)["gate"] == "rate"
    assert offer(turns=99)["gate"] == "rate"
    assert aa.apply_order(e, A, {"verb": "OFFER", "to": aa.GOVERNOR, "terms": {"verb": "LOAN", "amount": 20, "rate": 5, "turns": 3}}, e.turn)["gate"] == "standing"
    assert aa.parse_action("OFFER Taller Moreau | LOAN 150 4% 6 | a su servicio")["terms"] == {"verb": "LOAN", "amount": 150.0, "rate": 0.04, "turns": 6}


def test_an_overdue_debt_is_demanded_and_the_governor_seizes_for_the_creditor(world):
    e, aa = world
    b = aa._find_agent(e, B)
    loan = _lend(e, aa, A, B, 200.0, e.turn - 3)
    b.gold = 50.0
    a_before = aa._find_agent(e, A).gold
    assert aa.rule_house_debts(e, e.turn) == 1                       # the rule creditor demands
    case = e.politics.open_cases()[0]
    assert case["by"] == A and case["against"] == B
    assert aa.rule_governor(e, e.turn) >= 1                          # heard, ruled
    assert case["status"] == "ruled"
    a = aa._find_agent(e, A)
    assert b.gold == 0.0 and a.gold == a_before + 50.0               # cash first ...
    assert loan["paid"] > 50.0                                       # ... then goods at the market price


def test_a_debtor_who_has_courted_the_governor_is_let_lie(world):
    e, aa = world
    b = aa._find_agent(e, B)
    b.gold = 2000.0
    assert aa.apply_order(e, B, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 100}, e.turn)["applied"]
    loan = _lend(e, aa, A, B, 200.0, e.turn - 3)
    b.gold = 10.0
    aa.rule_house_debts(e, e.turn)
    aa.rule_governor(e, e.turn)
    case = list(e.politics.cases.values())[0]
    assert case["status"] == "dismissed" and loan["status"] == "open" and b.gold == 10.0
    assert aa.apply(e, A, "DEMAND " + B, e.turn + 1)[0] is False                 # not refiled at once
    assert aa.apply(e, A, "DEMAND " + B, e.turn + politics._cfg("DEMAND_RETRY"))[0]


def test_the_governor_hears_those_who_stand_best_with_him_first(world):
    e, aa = world
    houses = [a.name for a in e.agents if not a.bankrupt and a.name not in (A, B)][:3]
    for h in houses:
        aa._find_agent(e, h).gold = 2000.0
    for h in houses:
        _lend(e, aa, h, B, 50.0, e.turn - 3)
    aa._find_agent(e, B).gold = 0.0
    aa.apply_order(e, houses[2], {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 40}, e.turn)
    aa.rule_house_debts(e, e.turn)
    heard = e.politics.heard(e.turn, e.petitions.open)
    assert len(e.politics.open_cases()) == 3 and len(heard) == politics._cfg("GOV_HEAR_PER_TURN") == 2
    assert heard[0]["house"] == houses[2]                            # the giver first, then the oldest
    lines = politics.governor_lines(e.politics.snapshot(e.turn, e.petitions.open), e.turn)
    assert any("Waiting: 1 more" in l for l in lines)


def test_a_favoured_petition_is_granted_and_an_unfavoured_one_waits(world):
    e, aa = world
    aa._find_agent(e, A).gold = 3000.0
    assert aa.apply(e, A, "PETITION TARIFF cloth 20%", e.turn)[0] or aa.apply(e, A, "PETITION TAX 4%", e.turn)[0]
    assert aa.apply(e, C, "PETITION TAX 4%", e.turn)[0]
    aa.apply_order(e, A, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 60}, e.turn)
    aa.rule_governor(e, e.turn)
    assert A not in e.petitions.open and any(p["house"] == A and p["outcome"].startswith("granted") for p in e.petitions.closed)
    assert C in e.petitions.open or any(p["house"] == C for p in e.petitions.closed)


def test_gifts_are_seen_only_by_giver_and_receiver_and_the_money_is_named(world):
    e, aa = world
    aa._find_agent(e, A).gold = 1000.0
    high = e.ledger.pending["high"]
    assert aa.apply_order(e, A, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 50}, e.turn)["applied"]
    assert e.ledger.pending["high"] == high + 50
    assert aa.apply_order(e, A, {"verb": "GIFT", "house": B, "amount": 10}, e.turn)["gate"] == "rate"   # one a turn
    tl = e.run_turn()
    assert abs(tl["flows"]["unexplained"]) < 1.0
    assert aa.apply_order(e, A, {"verb": "GIFT", "house": B, "amount": 30}, e.turn)["applied"]
    tl = e.run_turn()
    me = "\n".join(politics.lines_for(tl["politics"], A, tl["turn"]))
    them = "\n".join(politics.lines_for(tl["politics"], B, tl["turn"]))
    third = "\n".join(politics.lines_for(tl["politics"], C, tl["turn"]))
    assert "Gifts you gave" in me and "Gifts you received" in them and "Gift" not in third
    assert not any("regal" in l.lower() for l in tl["chronicle"])
    from c1600.systems import relations
    mine = "\n".join(relations.lines_for(tl["relations"], A))
    assert "gifts: you 1, it 0" in mine and C not in "\n".join(relations.lines_for(tl["relations"], B))
    assert aa.apply_order(e, A, {"verb": "GIFT", "house": B, "amount": 10 ** 6}, e.turn)["gate"] == "means"


def test_the_governor_grants_revokes_fines_seizes_and_pardons(world, monkeypatch):
    for _s in ("RULE_GREMIO_ON", "RULE_BORROW_ON", "RULE_SMUGGLE_ON", "RULE_DENOUNCE_ON", "RULE_PETITION_ON"):
        monkeypatch.setattr(config, _s, False)        # only the moves this test makes (the rule houses' openings: tests/core/test_rule_openers.py)
    monkeypatch.setattr(config, "CROWN_REVOKE_ON", False)     # REVOKE at his will, as before E83 (tests/core/test_crown_revoke.py)
    e, aa = world
    gov = lambda o: aa.apply_order(e, aa.GOVERNOR, o, e.turn)
    c = aa._find_agent(e, C)
    lic = sorted(set(politics.LICENCES) - c.licenses)[0]
    assert gov({"verb": "GRANT", "house": C, "licence": lic})["applied"] and lic in c.licenses
    assert gov({"verb": "GRANT", "house": C, "licence": lic})["gate"] == "standing"
    assert gov({"verb": "REVOKE", "house": C, "licence": lic})["applied"] and lic not in c.licenses
    assert gov({"verb": "GRANT", "house": C, "licence": lic})["applied"]
    assert gov({"verb": "FINE", "house": C, "amount": 50})["gate"] == "rate"                 # three acts a turn
    assert gov({"verb": "REVOKE", "house": C, "licence": lic})["gate"] == "rate"
    e.run_turn()
    c.gold, t0 = 30.0, e.governor.treasury
    assert gov({"verb": "FINE", "house": C, "amount": 100})["applied"]
    assert c.gold == 0.0 and e.governor.treasury == t0 + 30.0
    assert e.politics.owed_by(C, politics.CROWN)[0]["balance"] == 70.0                       # owed to the Crown
    c.inventory["cloth"] = float(c.inventory.get("cloth", 0.0)) + 10.0
    held = {g: float(q or 0.0) for g, q in c.inventory.items()}
    assert gov({"verb": "SEIZE", "house": C, "amount": 20})["applied"]                       # no case: for the Crown
    taken = e.politics.impounded.get(C)
    assert taken and all(float(c.inventory[g]) < held[g] for g in taken)
    assert gov({"verb": "PARDON", "house": C})["applied"]
    assert not e.politics.owed_by(C, politics.CROWN) and C not in e.politics.impounded
    assert all(abs(float(c.inventory.get(g, 0.0) or 0.0) - q) < 1e-6 for g, q in held.items())   # goods returned
    assert aa.apply_order(e, A, {"verb": "FINE", "house": C, "amount": 10}, e.turn)["gate"] == "standing"
    tl = e.run_turn()
    assert abs(tl["flows"]["unexplained"]) < 1.0


def test_a_bankrupt_borrowers_debt_is_settled_and_written_off(world):
    e, aa = world
    loan = _lend(e, aa, A, B, 300.0, None)
    b = aa._find_agent(e, B)
    b.gold, b.bankrupt = 25.0, True
    a_gold = aa._find_agent(e, A).gold
    e._credit_step(e.turn)
    assert loan["status"] in ("written_off", "paid")
    assert aa._find_agent(e, A).gold == a_gold + 25.0
    assert not e.politics.owed_by(B) and b._active_loans == []


def test_rule_credit_fires_when_a_house_runs_dry(world, monkeypatch):
    # The convent lends first when censos are on (tests/core/test_censos.py); here, the merchants' rule credit alone.
    monkeypatch.setattr(config, "CENSOS_ON", False)
    e, aa = world
    c = aa._find_agent(e, C)
    c.gold = -5.0
    e._credit_step(e.turn)
    assert e.politics.owed_by(C) and e.politics.owed_by(C)[0]["kind"] == "rule" and c.gold > 0


def test_a_dry_run_leaves_no_trace(world):
    e, aa = world
    aa._find_agent(e, A).gold = 1000.0
    c = aa._find_agent(e, C)
    before = (aa._find_agent(e, A).gold, c.gold, set(c.licenses), e.governor.treasury, e.ledger.pending["high"], len(e.politics.gifts))
    res = aa.preview(e, A, [{"verb": "GIFT", "house": aa.GOVERNOR, "amount": 50}], e.turn)
    assert res[0]["applied"]
    res = aa.preview(e, aa.GOVERNOR, [{"verb": "FINE", "house": C, "amount": 50},
                                      {"verb": "GRANT", "house": C, "licence": sorted(set(politics.LICENCES) - c.licenses)[0]}], e.turn)
    assert all(r["applied"] for r in res)
    after = (aa._find_agent(e, A).gold, aa._find_agent(e, C).gold, set(aa._find_agent(e, C).licenses), e.governor.treasury,
             e.ledger.pending["high"], len(e.politics.gifts))
    assert before == after and not e.politics.loans


def test_the_prompt_and_schema_offer_the_new_forms(world):
    e, aa = world
    aa._find_agent(e, A).gold = 1000.0
    h = aa.orders_open(e, A)
    assert "GIFT" in h["verbs"] and aa.GOVERNOR in h["houses"]
    g = aa.orders_open(e, aa.GOVERNOR)
    assert {"GRANT", "REVOKE", "FINE", "SEIZE"} <= set(g["verbs"])
    assert "licence" in aa.decision_schema(e, aa.GOVERNOR, ["calm"])["properties"]["orders"]["items"]["properties"]
    assert "licence" not in aa.decision_schema(e, A, ["calm"])["properties"]["orders"]["items"]["properties"]
    terms = aa.decision_schema(e, A, ["calm"])["properties"]["messages"]["items"]["properties"]["terms"]["properties"]
    assert {"LOAN", "BORROW"} <= set(terms["verb"]["enum"])
    for v in ("GIFT", "REPAY", "DEMAND", "FORGIVE", "GRANT", "REVOKE", "SEIZE", "FINE", "PARDON", "DISMISS"):
        assert v in aa.VERBS


def test_no_debt_outlives_a_bankruptcy_over_a_long_run(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    # The default city on seed 1: La Casa Flamenca borrows and fails within 80 turns (seed 7 had it until the rule
    # houses founded, E82, 2026-12-22; seed 42 had several until the needs went on and the works made what they
    # sold, N6, 2026-12-21; seed 123 had two until the casabe houses came in, E80 S3; cartagena_1600 on this seed
    # has had no failure since the construction goods came in, which left this test checking nothing).
    e = SimEngine(seed=1, verbose=False, scenario="default")
    worst = 0.0
    for _ in range(80):
        worst = max(worst, abs(e.run_turn()["flows"]["unexplained"]))
    # A house that fails in a turn is settled at the next turn's credit step,
    # so the failures counted are those standing before one more turn is run.
    broke = {a.name for a in e.agents if a.bankrupt}
    worst = max(worst, abs(e.run_turn()["flows"]["unexplained"]))
    assert worst < 1.0
    broke_borrowers = broke & {l["borrower"] for l in e.politics.loans.values()}
    assert broke_borrowers, "no borrowing house failed, so the test checks nothing"
    assert not [l for l in e.politics.open_loans() if l["borrower"] in broke]
    assert all(l["status"] in ("written_off", "paid")
               for l in e.politics.loans.values() if l["borrower"] in broke_borrowers)
