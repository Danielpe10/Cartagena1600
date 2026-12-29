"""Contraband and denunciation (P4) and the residencia's integrity count (P5); docs/core/POLITICS_DESIGN.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim import config
from c1600.systems import politics
from c1600.systems import residencia
from c1600.sim.engine import SimEngine

A, B, C = "Casa Aguirre", "Compañía de Algodón", "Taller Moreau"


@pytest.fixture
def world(tmp_path, monkeypatch):
    from c1600.orders import agent_actions as aa
    for _s in ("RULE_GREMIO_ON", "RULE_BORROW_ON", "RULE_SMUGGLE_ON", "RULE_DENOUNCE_ON", "RULE_PETITION_ON"):
        monkeypatch.setattr(config, _s, False)        # only the landings and cases these tests make (the rule houses' openings: tests/core/test_rule_openers.py)
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def _sea_good(aa, e, name):
    a = aa._find_agent(e, name)
    goods = sorted({g for b in aa._npc_buildings(a) for g in (aa._output_good(b), aa._input_good(b)) if g} & set(config.FOB_PRICES))
    return goods[0]


def test_smuggling_is_cheaper_than_the_customs_house_and_the_money_is_named(world, monkeypatch):
    e, aa = world
    monkeypatch.setattr(config, "SMUGGLE_DETECT", 0.0, raising=False)
    a = aa._find_agent(e, A)
    a.gold = 3000.0
    good = _sea_good(aa, e, A)
    held = float(a.inventory.get(good, 0.0) or 0.0)
    r = aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 10}, e.turn)
    assert r["applied"], r
    cost = 10 * config.FOB_PRICES[good]
    assert a.gold == 3000.0 - cost and float(a.inventory[good]) == held + 10
    assert e.ledger.turn_out.get("EXTERIOR:contrabando") == -cost
    assert aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 5}, e.turn)["gate"] == "rate"     # one a turn
    tl = e.run_turn()
    assert abs(tl["flows"]["unexplained"]) < 1.0
    assert not any("contrabando" in c for c in tl["chronicle"])                                          # secret
    assert any("off the books" in l for l in politics.lines_for(tl["politics"], A, tl["turn"]))
    assert not any("off the books" in l for l in politics.lines_for(tl["politics"], B, tl["turn"]))


def test_the_gates_on_smuggling(world):
    e, aa = world
    a = aa._find_agent(e, A)
    a.gold = 50.0
    good = _sea_good(aa, e, A)
    assert aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 40}, e.turn)["gate"] == "means"
    assert aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 999}, e.turn)["gate"] == "rate"
    assert aa.parse_action("SMUGGLE {} 12".format(good)) == {"verb": "SMUGGLE", "good": good, "n": 12}


def test_officers_who_catch_a_landing_take_the_goods_and_fine_the_house(world, monkeypatch):
    e, aa = world
    monkeypatch.setattr(config, "SMUGGLE_DETECT", 1.0, raising=False)
    a = aa._find_agent(e, A)
    a.gold = 3000.0
    good = _sea_good(aa, e, A)
    held = float(a.inventory.get(good, 0.0) or 0.0)
    t0 = e.governor.treasury
    assert aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 10}, e.turn)["applied"]
    cost = 10 * config.FOB_PRICES[good]
    assert abs(float(a.inventory[good]) - held) < 1e-6 and e.politics.impounded[A][good] == 10
    assert e.governor.treasury == t0 + cost                                                           # the fine
    tl = e.run_turn()
    assert any("contrabando de {}".format(A) in c for c in tl["chronicle"])


def test_a_true_denunciation_convicts_and_a_false_one_costs_the_accuser(world, monkeypatch):
    e, aa = world
    monkeypatch.setattr(config, "SMUGGLE_DETECT", 0.0, raising=False)
    aa.PERSISTENT_HOUSES = {A, B, C}
    a, c = aa._find_agent(e, A), aa._find_agent(e, C)
    a.gold, c.gold = 3000.0, 3000.0
    good = _sea_good(aa, e, A)
    aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 10}, e.turn)
    assert aa.apply(e, B, "DENOUNCE " + A, e.turn)[0]
    assert aa.apply(e, B, "DENOUNCE " + C, e.turn)[0] is False                         # one open denunciation
    assert aa.apply_order(e, aa.GOVERNOR, {"verb": "INQUIRE", "house": A}, e.turn)["applied"]
    assert e.politics.impounded[A][good] > 0 and e.politics.owed_by(A, politics.CROWN) == [] and a.gold < 3000.0 - 10 * config.FOB_PRICES[good]
    assert aa.apply(e, B, "DENOUNCE " + C, e.turn)[0]
    b_gold = aa._find_agent(e, B).gold
    aa.rule_governor(e, e.turn)                                                        # heard and inquired by rule
    assert aa._find_agent(e, B).gold < b_gold                                          # nothing found: the accuser pays
    tl = e.run_turn()
    assert any("denuncia falsa" in x for x in tl["chronicle"]) or any(ev.get("kind") == "false_accusation"
                                                                       for ev in tl["politics"]["events"])


def test_a_house_that_courts_the_governor_is_shielded_from_a_denunciation(world, monkeypatch):
    e, aa = world
    monkeypatch.setattr(config, "SMUGGLE_DETECT", 0.0, raising=False)
    aa.PERSISTENT_HOUSES = {A, B}
    aa._find_agent(e, A).gold = 3000.0
    good = _sea_good(aa, e, A)
    aa.apply_order(e, A, {"verb": "SMUGGLE", "good": good, "n": 10}, e.turn)
    aa.apply_order(e, A, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 200}, e.turn)
    aa.apply(e, B, "DENOUNCE " + A, e.turn)
    aa.rule_governor(e, e.turn)
    case = [c for c in e.politics.cases.values() if c.get("kind") == "denounce"][0]
    assert case["status"] == "dismissed" and A not in e.politics.impounded


def test_a_councillor_convicted_of_contraband_loses_the_seat(world, monkeypatch):
    e, aa = world
    monkeypatch.setattr(config, "SMUGGLE_DETECT", 1.0, raising=False)
    e.cabildo.seats = {A: "alcalde", B: "regidor"}
    aa._find_agent(e, A).gold = 3000.0
    aa.apply_order(e, A, {"verb": "SMUGGLE", "good": _sea_good(aa, e, A), "n": 5}, e.turn)
    e.run_turn()
    assert A not in e.cabildo.seats and B in e.cabildo.seats


def test_the_residencia_counts_gifts_and_favours_to_givers():
    r = residencia.Residencia(seed=1)
    gift = lambda h, n: {"kind": "gift", "frm": h, "to": "El Gobernador", "amount": n}
    r._court({"politics": {"events": [gift(A, 100)]}})
    r.rows = [{"turn": 1, "garrison": 1, "guard": 1, "happy": 1, "pop": 1, "bankrupt": 0, "treasury": 10, "spend": 10}]
    r.pop_at_start = r.failed_at_start = 0
    assert r.standing()["counts"]["integrity"]
    r._court({"politics": {"events": [{"kind": "granted", "house": A, "what": "trade"},
                                      {"kind": "case_dismissed", "by": B, "against": A}]},
              "petitions": {"events": [{"kind": "granted", "house": A}]}})
    s = r.standing()
    assert s["favours"] == 3 and not s["counts"]["integrity"]
    r2 = residencia.Residencia(seed=1)
    r2._court({"politics": {"events": [gift(A, 200), gift(B, 150)]}})
    r2.rows, r2.pop_at_start, r2.failed_at_start = list(r.rows), 0, 0
    assert r2.standing()["gifts"] == 350 and not r2.standing()["counts"]["integrity"]
    assert any("integrity" in l for l in residencia.lines({"standing": s, "turns_left": 3, "audit_turn": 12}))


def test_a_corrupt_rule_governor_fails_integrity_at_his_residencia(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {A}
    aa._find_agent(e, A).gold = 20000.0
    for i in range(3):                                         # three petitions, each bought
        aa.apply_order(e, A, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 150}, e.turn)
        aa.apply(e, A, "PETITION TAX {}%".format(4 + i), e.turn)
        e.run_turn()
    st = e.residencia.standing()
    assert st["gifts"] >= 450 and not st["counts"]["integrity"]


def test_the_prompt_offers_the_new_forms(world):
    e, aa = world
    aa._find_agent(e, A).gold = 3000.0
    v = aa.orders_open(e, A)["verbs"]
    assert "SMUGGLE" in v and "DENOUNCE" in v
    aa.apply(e, B, "DENOUNCE " + A, e.turn)
    assert "INQUIRE" in aa.orders_open(e, aa.GOVERNOR)["verbs"]
