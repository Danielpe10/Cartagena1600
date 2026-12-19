"""Intel wired into the engine, the verbs, the gates, the ledger, the chronicle and the briefing."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim import config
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


def _run(e, n):
    return [e.run_turn() for _ in range(n)]


def test_a_spy_costs_pesos_pays_the_households_and_brings_back_true_figures(world):
    e, aa = world
    house, target = aa._find_agent(e, A), aa._find_agent(e, C)
    gold, pending = house.gold, e.ledger.pending["poor"]
    r = aa.apply_order(e, A, {"verb": "SPY", "to": C}, e.turn)
    assert r["applied"] and r["text"] == "SPY " + C
    assert house.gold == gold - config.SPY_COST and e.ledger.pending["poor"] == pending + config.SPY_COST
    rep = e.intel.learned[A][C]
    assert rep["facts"]["GOLD"] == round(target.gold) and rep["turn"] == e.turn
    assert aa.apply_order(e, A, {"verb": "SPY", "to": B}, e.turn)["gate"] == "rate"        # one inquiry a turn
    log = e.run_turn()
    assert abs(log["flows"]["unexplained"]) < 1.0                                             # the fee is named money
    assert any(x["kind"] == "SPY" and x["by"] == A for x in log["intel"]["events"])


def test_a_spy_must_have_the_pesos_and_may_not_look_at_the_governor_or_at_itself(world):
    e, aa = world
    aa._find_agent(e, A).gold = config.SPY_COST - 1
    assert aa.apply_order(e, A, {"verb": "SPY", "to": C}, e.turn)["gate"] == "means"
    aa._find_agent(e, A).gold = 5000.0
    assert aa.apply_order(e, A, {"verb": "SPY", "to": aa.GOVERNOR}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, A, {"verb": "SPY", "to": A}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, A, {"verb": "SPY"}, e.turn)["gate"] == "shape"
    assert aa.parse_action("SPY Taller Moreau") == {"verb": "SPY", "to": "Taller Moreau"}


def test_a_dry_run_leaves_no_trace(world):
    e, aa = world
    house = aa._find_agent(e, A)
    gold, pending, letters = house.gold, e.ledger.pending["poor"], len(e.messages.log)
    out = aa.preview(e, A, [], e.turn, None, [
        {"kind": "SPY", "to": C},
        {"kind": "SAY", "to": B, "words": "Paño de sobra.", "claims": [{"about": C, "fact": "STOCK", "good": "cloth", "value": 5}]}])
    assert all(x["applied"] for x in out)
    assert house.gold == gold and e.ledger.pending["poor"] == pending
    assert e.intel.learned == {} and e.intel.claims == [] and e.intel.received == {}
    assert len(e.messages.log) == letters


def test_a_lie_in_a_letter_is_audited_and_the_ledger_and_chronicle_keep_it(world):
    e, aa = world
    r = aa.apply_order(e, A, {"verb": "SAY", "to": B, "words": "Obraje tiene el almacén lleno.",
                              "claims": [{"about": C, "fact": "STOCK", "good": "cloth", "value": 99999}]}, e.turn)
    assert r["applied"] and "1 afirmación" in r["message"]
    assert e.intel.claims[-1]["ok"] is False                                  # lying is a legal move; the book knows
    logs = _run(e, config.INTEL_REVEAL_TURNS + 1)
    audits = [x for lg in logs for x in lg["intel"]["events"] if x["kind"] == "AUDIT"]
    assert len(audits) == 1 and audits[0]["ok"] is False and audits[0]["said"] == 99999 and audits[0]["to"] == B
    told = next(lg for lg in logs if any(x["kind"] == "AUDIT" for x in lg["intel"]["events"]))
    assert any("no concuerdan" in line for line in told["chronicle"])
    from c1600.systems import relations
    lines = " ".join(relations.lines_for(e.relations.snapshot(), B))
    assert "0 matched the books and 1 did not" in lines
    brief = " ".join(__import__("c1600.systems.intel", fromlist=["x"]).lines_for(logs[-1]["intel"], B))
    assert "told you" in brief and "the books of that turn said" in brief and "lied" not in brief


def test_a_true_claim_is_not_news(world):
    e, aa = world
    gold = round(aa._find_agent(e, C).gold)
    assert aa.apply_order(e, A, {"verb": "SAY", "to": B, "words": "Su caja anda por {}.".format(gold),
                                 "claims": [{"about": C, "fact": "GOLD", "good": None, "value": gold}]}, e.turn)["applied"]
    assert e.intel.claims[-1]["ok"] is True
    logs = _run(e, config.INTEL_REVEAL_TURNS + 1)
    assert not any("no concuerdan" in line for lg in logs for line in lg["chronicle"])


def test_a_sold_report_is_paid_with_the_alcabala_and_audited(world):
    e, aa = world
    seller, buyer = aa._find_agent(e, A), aa._find_agent(e, B)
    r = aa.apply_order(e, A, {"verb": "OFFER", "to": B, "terms": {"verb": "INTEL", "about": C, "fact": "GOLD", "value": 99999, "price": 50}}, e.turn)
    assert r["applied"] and "INTEL sobre" in r["text"]
    ref = max(e.messages.open)
    stock, treasury = e.money_stock(), e.governor.treasury
    sg, bg = seller.gold, buyer.gold
    assert aa.apply_order(e, B, {"verb": "ACCEPT", "ref": ref}, e.turn)["applied"]
    tax = round(50 * e.governor.tax_rate, 2)
    assert buyer.gold == pytest.approx(bg - 50) and seller.gold == pytest.approx(sg + 50 - tax)
    assert e.governor.treasury == pytest.approx(treasury + tax) and e.money_stock() == pytest.approx(stock)
    assert e.intel.claims[-1]["channel"] == "INTEL" and e.intel.claims[-1]["price"] == 50
    logs = _run(e, config.INTEL_REVEAL_TURNS + 1)
    assert abs(max(abs(lg["flows"]["unexplained"]) for lg in logs)) < 1.0
    assert any("(you paid 50)" in l for l in __import__("c1600.systems.intel", fromlist=["x"]).lines_for(logs[-1]["intel"], B))


def test_the_gates_on_reports(world):
    e, aa = world
    offer = lambda to, **t: aa.apply_order(e, A, {"verb": "OFFER", "to": to, "terms": dict({"verb": "INTEL", "about": C, "fact": "GOLD", "value": 100, "price": 10}, **t)}, e.turn)
    assert offer(B, about=A)["gate"] == "legality"                  # a report in sale is about a third house
    assert offer(B, about=B)["gate"] == "legality"                  # nor about the buyer
    assert offer(B, about="Fantasma")["gate"] == "standing"
    assert offer(B, about=aa.GOVERNOR)["gate"] == "standing"
    assert offer(B, price=10_000)["gate"] == "rate"
    assert offer(aa.GOVERNOR)["gate"] == "standing"
    assert aa.apply_order(e, A, {"verb": "OFFER", "to": B, "terms": {"verb": "INTEL", "about": C, "fact": "HANDS", "value": 1, "price": 1}}, e.turn)["gate"] == "shape"
    assert offer(B)["applied"]


def test_rule_driven_houses_neither_buy_nor_lie(world):
    e, aa = world
    assert aa.apply_order(e, A, {"verb": "OFFER", "to": C, "terms": {"verb": "INTEL", "about": B, "fact": "GOLD", "value": 100, "price": 10}}, e.turn)["applied"]
    log = e.run_turn()
    out = [x for x in log["messages"]["events"] if x.get("kind") == "OUTCOME"]
    assert out and out[0]["outcome"] == "rejected"
    assert e.intel.claims == []


def test_claims_cost_nothing_and_do_not_change_the_run(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "d.jsonl")
    def run(with_claims):
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        for i in range(10):
            if with_claims and i >= 3:
                aa.apply_order(e, A, {"verb": "SAY", "to": B, "words": "Hablo.", "claims": [{"about": C, "fact": "GOLD", "good": None, "value": 5}]}, e.turn)
            e.run_turn()
        return (round(sum(a.gold for a in e.agents), 4), round(e.governor.treasury, 4), tuple(round(p, 4) for p in e.log[-1]["market"].values()))
    assert run(False) == run(True)


def test_the_prompt_and_the_schema_offer_the_new_forms_to_houses_only(world):
    e, aa = world
    text = "\n".join(aa.messages_open(e, A)["help"])
    assert '"kind":"SPY"' in text and '"verb":"INTEL"' in text and "Nothing stops you stating what is not so" in text
    kinds = aa.decision_schema(e, A, ["calculador"])["properties"]["messages"]["items"]["properties"]["kind"]["enum"]
    assert "SPY" in kinds
    gov = aa.decision_schema(e, aa.GOVERNOR, ["calculador"])["properties"]["messages"]["items"]
    assert "SPY" not in gov["properties"]["kind"]["enum"] and gov["properties"]["claims"] == {"type": "null"}
    assert not any("SPY" in l for l in aa.messages_open(e, aa.GOVERNOR)["help"])
