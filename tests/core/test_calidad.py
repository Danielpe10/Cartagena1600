"""S1 calidad: nación, lineage, fama and limpieza de sangre (people.py; docs/core/SOCIETY_FAITH_INQUISITION.md)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim import config
from c1600.systems import people
from c1600.sim.engine import SimEngine

A, B = "Casa Aguirre", "Compañía de Algodón"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(2):
        e.run_turn()
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def _set(e, house, linaje, fama="limpio", secreto=False):
    h = e.people.households[house]
    for p in h["members"]:
        p["linaje"] = linaje
    h["fama"], h["secreto"], h["probanza"] = fama, secreto, None


def test_every_house_has_a_nacion_a_fama_and_a_lineage(world):
    e, _ = world
    hh = e.people.households
    assert all(h.get("nacion") and h.get("fama") in people.FAMA_ORDER for h in hh.values())
    assert all(e.people.linaje(k) in ("viejo", "nuevo") for k in hh)
    named = {"La Casa Flamenca": "flamenca", "Casa de los Genoveses": "genovesa", "Finca Rodrigues": "portuguesa",
             "La Compañía Sevillana": "andaluza", "El Armador Criollo": "criolla"}
    for house, nacion in named.items():
        if house in hh:
            assert hh[house]["nacion"] == nacion, house


def test_the_lineage_has_its_own_dice(world):
    """Drawing the lineage never moves the families' births and deaths."""
    e, _ = world
    a = people.PeopleBook(seed=1700)
    b = people.PeopleBook(seed=1700)
    b._calidad = lambda house, members: None
    a.ensure(e.agents, 0)
    b.ensure(e.agents, 0)
    assert a.rng.getstate() == b.rng.getstate()


def test_a_child_of_a_new_christian_mother_is_a_new_christian_and_marriage_carries_fama(world):
    e, aa = world
    ppl = e.people
    groom_house = next(k for k in sorted(ppl.households) if ppl.eligible(k, "m"))
    bride_house = next(k for k in sorted(ppl.households) if k != groom_house and ppl.eligible(k, "f"))
    _set(e, groom_house, "viejo", "limpio")
    _set(e, bride_house, "nuevo", "se murmura")
    ppl.marry(groom_house, bride_house, 0.0, e.turn)
    assert ppl.fama(groom_house) == "se murmura"                 # the city reckons the match against the groom's house
    wife = next(p for p in ppl.households[groom_house]["members"] if p["role"] == "wife")
    assert wife["linaje"] == "nuevo" and wife["origin"] == bride_house
    wife["age"] = 25
    old_chance = config.BIRTH_CHANCE_PER_YEAR
    config.BIRTH_CHANCE_PER_YEAR = 1.0
    try:
        ppl.tick(config.TURNS_PER_YEAR * 50, {groom_house, bride_house})
    finally:
        config.BIRTH_CHANCE_PER_YEAR = old_chance
    babies = [p for p in ppl.households[groom_house]["members"] if p["role"] == "child" and p["age"] == 0]
    assert babies and all(x["linaje"] == "nuevo" and x["mother_from"] == bride_house for x in babies)


def test_first_cousins_need_a_dispensation(world):
    e, aa = world
    ppl = e.people
    g = next(k for k in sorted(ppl.households) if ppl.eligible(k, "m"))
    bride_house = next(k for k in sorted(ppl.households) if k != g and ppl.eligible(k, "f"))
    ppl.eligible(g, "m")["mother_from"] = bride_house
    assert "primos" in ppl.blood_kin(g, bride_house)
    assert ppl.blood_kin(g, g)
    ppl.eligible(g, "m")["mother_from"] = None
    assert ppl.blood_kin(g, bride_house) is None


@pytest.mark.parametrize("linaje,bribe,status,fama,forged", [
    ("viejo", 0, "proved", "limpio", False),
    ("nuevo", 0, "failed", "nuevo", False),
    ("nuevo", 150, "proved", "limpio", True),
])
def test_a_probanza_follows_the_truth_unless_the_witnesses_are_bought(world, linaje, bribe, status, fama, forged):
    e, aa = world
    _set(e, A, linaje, "se murmura")
    a = aa._find_agent(e, A)
    a.gold = max(a.gold, 1000.0)
    r = aa.apply_order(e, A, {"verb": "PROBANZA", "amount": bribe}, e.turn)
    assert r["applied"], r
    assert aa.apply_order(e, A, {"verb": "PROBANZA", "amount": 0}, e.turn)["gate"] == "standing"   # one under way
    for _ in range(config.PROBANZA_TURNS + 1):
        e.run_turn()
    pr = e.people.households[A]["probanza"]
    assert pr["status"] == status and pr["forged"] is forged and e.people.fama(A) == fama


def test_a_probanza_costs_money_that_reaches_the_households(world):
    e, aa = world
    a = aa._find_agent(e, A)
    a.gold = max(a.gold, 1000.0)
    _set(e, A, "nuevo", "se murmura")
    before = a.gold
    assert aa.apply_order(e, A, {"verb": "PROBANZA", "amount": 150}, e.turn)["applied"]
    assert before - a.gold == pytest.approx(config.PROBANZA_COST + 150)
    for _ in range(3):
        assert abs(e.run_turn()["flows"]["unexplained"]) < 1.0


def test_the_gates_on_a_probanza(world):
    e, aa = world
    a = aa._find_agent(e, A)
    a.gold = 10.0
    assert aa.apply_order(e, A, {"verb": "PROBANZA", "amount": 0}, e.turn)["gate"] == "means"
    a.gold = 1000.0
    assert aa.preview(e, A, [{"verb": "PROBANZA", "amount": 0}], e.turn)
    assert e.people.households[A]["probanza"] is None and a.gold == 1000.0     # a dry run leaves nothing
    assert aa.parse_action("PROBANZA 150") == {"verb": "PROBANZA", "amount": 150.0}


def test_a_bought_proof_can_be_found_out(world):
    e, aa = world
    _set(e, B, "nuevo", "se murmura")
    aa._find_agent(e, B).gold = 1000.0
    aa.apply_order(e, B, {"verb": "PROBANZA", "amount": 200}, e.turn)
    for _ in range(config.PROBANZA_TURNS + 1):
        e.run_turn()
    assert e.people.fama(B) == "limpio"
    assert e.people.expose(B, e.turn, "test")
    assert e.people.fama(B) == "nuevo" and e.people.households[B]["probanza"]["status"] == "exposed"
    assert not e.people.expose(B, e.turn)                         # only once


def test_a_house_sees_its_own_truth_and_only_the_fama_of_others(world):
    e, aa = world
    _set(e, A, "nuevo", "limpio", secreto=True)
    _set(e, B, "viejo", "se murmura")
    e.people.kin.setdefault(B, []).append(A)
    snap = e.people.snapshot()
    mine = "\n".join(people.household_lines(snap, A))
    theirs = "\n".join(people.household_lines(snap, B))
    assert "New Christian (cristiano nuevo)" in mine and "Jewish practice in secret" in mine
    assert "Jewish practice" not in theirs and "{} (".format(A) in theirs          # B sees A as kin, by fama only
    assert "New Christian (cristiano nuevo)" not in theirs


def test_a_clean_house_pays_no_tokens_for_its_blood(world):
    e, aa = world
    _set(e, A, "viejo", "limpio")
    if e.people.households[A]["nacion"] == "portuguesa":
        e.people.households[A]["nacion"] = "castellana"
    assert people.calidad_lines(e.people.snapshot(), A) == []


def test_rule_houses_weigh_the_fama_of_a_match_and_of_a_candidate(world):
    e, aa = world
    _set(e, A, "viejo", "limpio")
    _set(e, B, "viejo", "limpio")
    clean = aa._score(e, A, B, e.turn)
    e.people.households[B]["fama"] = "nuevo"
    assert aa._score(e, A, B, e.turn) == pytest.approx(clean - config.CABILDO_FAMA_PENALTY["nuevo"])
    e.people.households[A]["fama"] = "se murmura"                 # a doubted voter does not hold it against another
    assert aa._score(e, A, B, e.turn) == pytest.approx(clean)
    assert config.MARRIAGE_FAMA_DOWRY_MULT["nuevo"] > config.MARRIAGE_FAMA_DOWRY_MULT["limpio"]


# ---- QA 2026-12-06 (land-society-s1): paths that passed with the feature removed, and the gaps found

def test_a_failed_or_exposed_proof_stays_on_the_record(world):
    """Finding 1 (provisional until Daniel rules): a proof that failed or was found bought is not redone,
    so its mark cannot be bought away; the menu does not offer it either."""
    e, aa = world
    for status, fama in (("failed", "se murmura"), ("exposed", "nuevo")):
        _set(e, B, "nuevo", fama)
        e.people.households[B]["probanza"] = {"start": 0, "due": 1, "bribe": 0, "status": status, "forged": status == "exposed"}
        aa._find_agent(e, B).gold = 5000.0
        r = aa.apply_order(e, B, {"verb": "PROBANZA", "amount": 0}, e.turn)
        assert r["gate"] == "standing", r
        assert e.people.households[B]["probanza"]["status"] == status and e.people.fama(B) == fama
        assert "PROBANZA" not in aa.orders_open(e, B)["verbs"]                 # not offered either


def test_spying_can_find_out_a_bought_proof_and_only_then(world, monkeypatch):
    e, aa = world
    _set(e, B, "nuevo", "se murmura")
    aa._find_agent(e, B).gold = 1000.0
    aa.apply_order(e, B, {"verb": "PROBANZA", "amount": config.PROBANZA_BRIBE_MIN + 10}, e.turn)
    for _ in range(config.PROBANZA_TURNS + 1):
        e.run_turn()
    assert e.people.households[B]["probanza"]["forged"] and e.people.fama(B) == "limpio"
    aa._find_agent(e, A).gold = 5000.0
    monkeypatch.setattr(config, "PROBANZA_EXPOSE_ON_SPY", 0.0)
    assert aa.apply_order(e, A, {"verb": "SPY", "to": B}, e.turn)["applied"]
    assert e.people.households[B]["probanza"]["status"] == "proved"          # never found out at chance 0
    monkeypatch.setattr(config, "PROBANZA_EXPOSE_ON_SPY", 1.0)
    other = next(a.name for a in e.agents if a.name not in (A, B) and not a.bankrupt and getattr(a, "buildings", None))
    aa._find_agent(e, other).gold = 5000.0
    r = aa.apply_order(e, other, {"verb": "SPY", "to": B}, e.turn)
    assert r["applied"], r
    assert e.people.households[B]["probanza"]["status"] == "exposed" and e.people.fama(B) == "nuevo"


def test_probanza_is_offered_to_a_house_that_may_give_it(world):
    from c1600.brain import cerebro_cartagena as brain
    e, aa = world
    _set(e, A, "viejo", "se murmura")
    aa._find_agent(e, A).gold = 1000.0
    assert "PROBANZA" in aa.orders_open(e, A)["verbs"]
    schema = aa.decision_schema(e, A, list(brain.MOODS))
    assert "PROBANZA" in str(schema)


def test_the_order_is_read_exactly_and_a_bad_sum_is_refused(world):
    e, aa = world
    assert aa.parse_action("PROBANZA") == {"verb": "PROBANZA", "amount": 0.0}
    assert aa.parse_action("PROBANZA 150 pesos") == {"verb": "PROBANZA", "amount": 150.0}
    for bad in ("PROBANZA -150", "PROBANZA 10 20", "PROBANZA mucho"):
        assert aa.parse_action(bad) is None, bad
    aa._find_agent(e, A).gold = 1000.0
    for amt in (-50, float("inf"), float("nan")):
        assert aa.apply_order(e, A, {"verb": "PROBANZA", "amount": amt}, e.turn)["gate"] == "shape", amt


def test_no_family_book_means_no_probanza(world, monkeypatch):
    e, aa = world
    monkeypatch.setattr(e, "people", None)
    assert aa.apply_order(e, A, {"verb": "PROBANZA", "amount": 0}, e.turn)["gate"] == "legality"


def test_rule_houses_prove_a_doubted_clean_line_once_a_year(world):
    e, aa = world
    _set(e, A, "viejo", "se murmura")
    aa._find_agent(e, A).gold = 10 * config.PROBANZA_COST
    turn = config.TURNS_PER_YEAR * 3
    assert aa.rule_house_probanzas(e, turn) >= 1
    assert e.people.households[A]["probanza"]["status"] == "pending"
    _set(e, B, "nuevo", "se murmura")                                   # a doubted New Christian house keeps quiet
    aa._find_agent(e, B).gold = 10 * config.PROBANZA_COST
    aa.rule_house_probanzas(e, turn + config.TURNS_PER_YEAR)
    assert e.people.households[B]["probanza"] is None


def test_kin_in_a_briefing_are_capped(world):
    e, aa = world
    names = sorted(e.people.households)[:config.BRIEFING_KIN_MAX + 5]
    _set(e, A, "nuevo", "se murmura")
    e.people.kin[A] = [n for n in names if n != A]
    lines = "\n".join(people.household_lines(e.people.snapshot(), A))
    shown = lines.split("Kin by marriage, as the city sees them: ")[1].split("\n")[0]
    assert shown.count(";") + 1 <= config.BRIEFING_KIN_MAX


def test_an_old_family_book_gets_a_lineage_stream_when_a_house_is_founded(world):
    e, aa = world
    del e.people.lrng                                                    # as a book saved before S1
    p = e.add_player("Don Diego", "hacendado")
    p.gold = 5000.0
    p.add_player_building(e, "farm:grain", operating_budget=200)
    for _ in range(3):
        e.run_turn()                                                     # no AttributeError


def test_a_typed_probanza_sum_must_be_a_number():
    from c1600.orders import agent_actions as aa
    assert aa.order_from_json({"verb": "PROBANZA"})[0] == {"verb": "PROBANZA", "amount": 0.0}
    assert aa.order_from_json({"verb": "PROBANZA", "amount": 150})[0] == {"verb": "PROBANZA", "amount": 150.0}
    for bad in ("200", True, [1]):
        act, why = aa.order_from_json({"verb": "PROBANZA", "amount": bad})
        assert act is None and why, bad
