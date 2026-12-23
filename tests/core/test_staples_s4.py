# -*- coding: utf-8 -*-
"""E80, S4: the words, the player's buildings and the 1585 stores for wheat by sea (docs/core/STAPLES_DESIGN.md §10).
No farm grows wheat: a house's FOUND, the briefing's offers, the rule houses and the player's BUILD all refuse a
labranza while it comes by sea; the player builds a milpa, a yucal and a casabería instead."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."))

from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.houses.casa import Casa
from c1600.houses.player import ARCHETYPES, BUILDING_CATALOGUE
from c1600.orders import agent_actions as aa
from c1600.orders import player_gates
from c1600.systems import obras, politics as P, prologo, trigo


@pytest.fixture(autouse=True)
def _no_player_licence(monkeypatch):
    """These tests are about the player's buildings, not their licence (tests/core/test_player_licence.py, E38)."""
    monkeypatch.setattr(config, "PLAYER_LICENCE_ON", False)


def _engine():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    return e


def _founder(e):
    """A live house with buildings of its own, in the Governor's favour and with cash to found."""
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt and a.buildings:
            a.gold += 6000.0
            e.politics.gift(e.turn, a.name, P.GOVERNOR, 200.0)
            return a
    raise AssertionError("no such house")


# --------------------------------------------------------------------------- the rule
def test_wheat_is_not_grown_while_it_comes_by_sea(monkeypatch):
    assert not trigo.grown_here("grain")
    for good in ("maize", "cassava", "raw_cotton", "flour"):
        assert trigo.grown_here(good)
    monkeypatch.setattr(config, "SEA_WHEAT_ON", False)
    assert trigo.grown_here("grain")                                     # the rule is wheat by sea's, not grain's


# --------------------------------------------------------------------------- a house's FOUND
def test_a_house_may_not_found_a_labranza_and_is_told_why():
    e = _engine()
    a = _founder(e)
    gold = a.gold
    ok, msg = aa.apply(e, a.name, "FOUND labranza", e.turn)
    assert not ok and msg == trigo.NOT_GROWN_MSG
    assert a.gold == gold and not e.obras.pending_new(a)                 # nothing paid, nothing begun
    res = aa.preview(e, a.name, [{"verb": "FOUND", "where": "milpa"}], e.turn)
    assert res[0]["applied"], res                                       # a milpa passes


def test_the_briefing_never_offers_a_labranza():
    e = _engine()
    a = _founder(e)
    assert "labranza" not in aa.orders_open(e, a.name)["where"]
    assert aa._found_what(e, "labranza") is None
    assert aa._found_what(e, "molino de harina") is not None             # the mill and the bakery stay
    assert aa._found_what(e, "panadería") is not None


def test_a_rule_house_does_not_found_a_labranza_when_grain_is_dear(monkeypatch):
    from c1600.sim.resources import BASE_PRICES
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    e = _engine()
    for good in list(e.market.price_history):                            # nothing else dear: only grain
        e.market.price_history[good] = [BASE_PRICES.get(good, 1.0)] * config.RULE_FOUND_TURNS
    e.market.price_history["grain"] = [BASE_PRICES["grain"] * 5.0] * config.RULE_FOUND_TURNS
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt:
            a.gold += 6000.0
    aa.rule_house_founds(e, e.turn)
    for a in e.agents:
        for w in e.obras.pending_new(a, "farm") if isinstance(a, Casa) else []:
            assert w["_building"].chain.name != "grain"


# --------------------------------------------------------------------------- the player's buildings
def test_the_player_builds_a_milpa_a_yucal_and_a_casaberia_and_no_wheat_farm():
    assert "farm:grain" not in BUILDING_CATALOGUE
    for key, label in (("farm:maize", "Milpa"), ("farm:cassava", "Yucal"), ("processor:cassava", "Casabería")):
        assert BUILDING_CATALOGUE[key]["label"] == label
    assert "processor:grain" in BUILDING_CATALOGUE and "finisher:grain" in BUILDING_CATALOGUE
    assert "grain" not in ARCHETYPES["hacendado"]["licenses"] and "maize" in ARCHETYPES["hacendado"]["licenses"]


def test_the_player_gate_refuses_a_wheat_farm_and_passes_the_new_ones():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", "hacendado")
    p.gold = 5000.0
    ok, gate, msg, _ = player_gates.building(e, p, "farm:grain", 100)
    assert not ok and gate == "legality" and msg == trigo.NOT_GROWN_MSG
    for key in ("farm:maize", "farm:cassava", "processor:cassava"):
        assert player_gates.building(e, p, key, 100)[0], key
    for key in ("processor:maize", "finisher:cassava"):                  # not in the catalogue: the engine would refuse
        ok, gate, _msg, _ = player_gates.building(e, p, key, 100)        # it, so the gate does (QA 2026-12-22, finding 6)
        assert not ok and gate == "shape", key


@pytest.mark.parametrize("key,kind,good", [("farm:maize", "farm", "maize"), ("farm:cassava", "farm", "cassava"),
                                           ("processor:cassava", "mill", "casabe")])
def test_each_new_building_is_built_as_its_kind_on_its_chain(key, kind, good):
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", "hacendado")
    p.gold = 5000.0
    money = e.money_stock()
    pb = p.add_player_building(e, key, operating_budget=200)
    assert e.money_stock() == pytest.approx(money)                       # paid inside the city
    [b] = list(pb.agent.buildings) + [w["_building"] for w in e.obras.pending_new(pb.agent)]
    assert obras.kind_of(b) == kind
    stage = {"farm": "raw", "mill": "intermediate"}[kind]
    assert getattr(b.chain, stage) == good


# --------------------------------------------------------------------------- the 1585 stores
def test_the_city_lays_in_maize_casabe_and_flour_before_the_fire(monkeypatch):
    """Daniel, 2026-12-22: "Maize and casabe for grain"."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "START_1586_SAME_FOR_ALL", True)
    assert config.PROLOGUE_STORES == ("salted_fish", "cured_meat", "maize", "casabe", "flour")
    from c1600.sim.prologue import Prologue
    pro = Prologue(seed=1700, verbose=False)
    log = {"events": []}
    prologo.step(pro.sim, 9, log)
    assert {"maize", "casabe", "flour"} <= set(pro.sim.town.hoard) and "grain" not in pro.sim.town.hoard
    said = [ev["description"] for ev in log["events"] if ev["name"] == "ACOPIO"][0]
    assert "maíz" in said and "casabe" in said and "grano" not in said


# --------------------------------------------------------------------------- the words
def test_wheat_has_one_name_in_every_label_table():
    """The brain's table is checked in tests/agents/test_staples_words.py."""
    from c1600.sim import chronicle
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..")
    server = open(os.path.join(root, "c1600", "server", "play_server.py"), encoding="utf-8").read()
    page = open(os.path.join(root, "static", "game.js"), encoding="utf-8").read()
    assert '"grain":"Trigo"' in server and "grain:'Trigo'" in page and "'Grano'" not in page and '"Grano"' not in server
    assert chronicle.GOOD_ES["grain"] == "trigo"


def test_the_players_casaberia_buys_yuca_and_sells_casabe_and_the_milpa_sells_maize():
    """QA 2026-12-22, finding 7: the new buildings work, not only stand."""
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", "hacendado")
    p.gold = 5000.0
    milpa = p.add_player_building(e, "farm:maize", operating_budget=200).agent.name
    casaberia = p.add_player_building(e, "processor:cassava", operating_budget=200).agent.name
    seen = set()
    for _ in range(24):
        for t in e.run_turn()["trades"]:
            if t["qty"] > 0:
                seen.add((t["seller"], t["resource"]))
                seen.add((t["buyer"], "bought " + t["resource"]))
    assert (milpa, "maize") in seen
    assert (casaberia, "bought cassava") in seen and (casaberia, "casabe") in seen
