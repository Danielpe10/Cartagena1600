"""tools/agent_cases.py: one decision asked in a frozen moment (docs/agents/AGENT_LITERATURE_REVIEW.md, section 2.1)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import pytest

import agent_cases


def _seen(*applied):
    return [{"applied": a, "message": "" if a else "primero insumo, después brazos"} for a in applied]


def test_the_cases_file_holds_only_cases_the_tool_can_use():
    cases = agent_cases.load_cases()
    assert len({c["id"] for c in cases}) == len(cases) >= 1
    assert any(c.get("recipe") for c in cases), "at least one case must build anywhere, with no run folder"


@pytest.mark.parametrize("case,word", [
    ({"id": "x", "about": "a", "house": "h", "rules": [{"rule": "no_refused"}]}, "one of"),
    ({"id": "x", "about": "a", "house": "h", "run": "r", "recipe": {"seed": 1, "turns": 1}, "rules": [{"rule": "no_refused"}]}, "one of"),
    ({"id": "x", "about": "a", "house": "h", "run": "r", "rules": [{"rule": "never"}]}, "unknown rule"),
    ({"id": "x", "about": "a", "house": "h", "run": "r", "rules": [{"rule": "forbid"}]}, "verb"),
    ({"id": "x", "about": "a", "house": "h", "run": "r", "rules": [{"rule": "forbid", "verb": "HIRE", "n": 4}]}, "cannot test"),
    ({"id": "x", "about": "a", "house": "h", "run": "r", "rules": [{"rule": "forbid", "verb": "PRICE", "pct": -10}]}, "'cut' or 'rise'"),
    ({"id": "x", "about": "a", "house": "h", "recipe": {"seed": 1}, "rules": [{"rule": "no_refused"}]}, "turns"),
])
def test_a_case_that_cannot_be_used_is_refused_with_its_reason(case, word):
    assert word in agent_cases.check_case(case)


def test_no_refused_breaks_on_the_order_the_gates_would_refuse_and_names_it():
    orders = [{"verb": "PRICE", "good": "clothing", "pct": 5}, {"verb": "HIRE", "n": 4, "where": "sastrería"}]
    broke = agent_cases.judge(orders, _seen(True, False), [{"rule": "no_refused"}])
    assert len(broke) == 1 and "HIRE sastrería" in broke[0] and "primero insumo" in broke[0]
    assert agent_cases.judge(orders, _seen(True, True), [{"rule": "no_refused"}]) == []


def test_forbid_compares_only_what_the_pattern_names():
    cut = {"verb": "PRICE", "good": "sugar_cane", "pct": -10}
    rise = {"verb": "PRICE", "good": "sugar_cane", "pct": 10}
    other = {"verb": "price", "good": "Clothing", "pct": -10}
    rule = {"rule": "forbid", "verb": "PRICE", "good": "sugar_cane", "pct": "cut"}
    assert agent_cases.judge([cut], _seen(True), [rule])
    assert agent_cases.judge([rise], _seen(True), [rule]) == []
    assert agent_cases.judge([other], _seen(True), [rule]) == []
    assert agent_cases.judge([other], _seen(True), [{"rule": "forbid", "verb": "PRICE"}]), "verbs and goods match whatever their case"
    assert agent_cases.judge([{"verb": "PRICE", "good": "sugar_cane", "pct": "a lot"}], _seen(True), [rule]) == []


def test_require_breaks_when_no_order_fits_and_an_answer_with_no_orders_passes_the_other_rules():
    need = [{"rule": "require", "verb": "REBUILD", "where": "sastrería"}]
    assert agent_cases.judge([], [], need)
    assert agent_cases.judge([{"verb": "REBUILD", "where": "Sastrería", "material": "thatch"}], _seen(True), need) == []
    assert agent_cases.judge([], [], [{"rule": "no_refused"}, {"rule": "forbid", "verb": "HIRE"}]) == []


def _price_targets(sim, name):
    house = next(a for a in sim.agents if a.name == name)
    return [dict(getattr(b, "player_price_targets", {}) or {}) for b in house.buildings]


def test_an_alias_of_a_good_does_not_escape_a_rule():
    """The gates read "caña" and "sugar cane" as sugar_cane; so must the judge (QA 2026-12-15, F3)."""
    from c1600.brain import cerebro_cartagena as brain_mod
    rule = [{"rule": "forbid", "verb": "PRICE", "good": "sugar_cane", "pct": "rise"}]
    for spelt in ("caña", "sugar cane", "sugar_cane"):
        order = agent_cases.as_the_gates_read({"verb": "price", "good": spelt, "pct": 5}, brain_mod.GOOD_ES)
        assert (order["verb"], order["good"]) == ("PRICE", "sugar_cane"), spelt
        assert agent_cases.judge([order], _seen(True), rule), spelt
    hire = agent_cases.as_the_gates_read({"verb": "HIRE", "n": 2, "where": "la Sastreria"}, brain_mod.GOOD_ES)
    assert (hire["where"], hire["place"]) == ("workshop", "sastrería")
    for named in ("workshop", "sastrería", "Sastreria"):       # a rule may name the kind of building or its own name
        assert agent_cases.judge([hire], _seen(True), [{"rule": "forbid", "verb": "HIRE", "where": named}]), named
    assert agent_cases.judge([hire], _seen(True), [{"rule": "forbid", "verb": "HIRE", "where": "mill"}]) == []
    odd = {"verb": "DANCE", "good": "caña"}
    assert agent_cases.as_the_gates_read(odd, brain_mod.GOOD_ES) == odd, "what the gates cannot read is left as written"


def test_a_case_that_cannot_be_built_is_skipped_and_the_table_goes_on(tmp_path):
    """An unknown house in a recipe, and a run folder whose save is damaged (QA 2026-12-15, F5)."""
    r = agent_cases.run_case({"id": "x", "about": "a", "house": "Casa de Nadie", "recipe": {"seed": 1700, "turns": 1},
                              "rules": [{"rule": "no_refused"}]}, "script", 1)
    assert r["skipped"].startswith("cannot be built") and r["asks"] == 0
    run = tmp_path / "broken_run"
    run.mkdir()
    (run / "world_latest.sav").write_bytes(b"not a save")
    (run / "memory.json").write_text("{}", encoding="utf-8")
    r = agent_cases.run_case({"id": "y", "about": "a", "house": "Casa Aguirre", "run": "broken_run",
                              "rules": [{"rule": "no_refused"}]}, "script", 1, runs_dir=str(tmp_path))
    assert r["skipped"].startswith("cannot be built") and r["asks"] == 0
    empty = tmp_path / "empty_run"
    empty.mkdir()
    r = agent_cases.run_case({"id": "z", "about": "a", "house": "Casa Aguirre", "run": "empty_run",
                              "rules": [{"rule": "no_refused"}]}, "script", 1, runs_dir=str(tmp_path))
    assert "no saved world" in r["skipped"]


def test_a_run_that_is_not_on_this_machine_is_skipped_and_said(tmp_path):
    case = {"id": "x", "about": "a", "house": "Casa Aguirre", "run": "no_such_run", "rules": [{"rule": "no_refused"}]}
    r = agent_cases.run_case(case, "script", 2, runs_dir=str(tmp_path))
    assert "not on this machine" in r["skipped"] and r["asks"] == 0
    assert "SKIPPED" in agent_cases.table([r], "script", "", 2)


@pytest.mark.slow
def test_a_recipe_case_is_asked_and_judged_and_the_city_is_left_as_it_was(tmp_path, monkeypatch):
    """The whole path with a stand-in model that hires into a razed workshop on one ask and holds on the next."""
    from c1600.brain import cerebro_cartagena as brain_mod
    from c1600.sim import config
    case = {"id": "razed", "about": "a", "house": "Obraje de Getsemaní",
            "recipe": {"seed": 1700, "start": "1586", "turns": 2},
            "rules": [{"rule": "no_refused"}, {"rule": "forbid", "verb": "PRICE", "good": "clothing"}]}
    answers = iter([
        {"orders": [{"verb": "HIRE", "n": 4, "where": "sastrería"}]},
        {"orders": [{"verb": "price", "good": "ropa", "pct": -10}]},       # spelt its own way: the rule must still see it (QA F3)
        {"orders": []},
        "no decision here",
    ])
    def stand_in(prompt, model, schema=None):
        a = next(answers)
        return a if isinstance(a, str) else json.dumps(dict({"plan": "KEEP", "avoid": "-", "messages": [], "expect": None,
                                                              "mood": "calculador", "say": "Sea."}, **a))
    monkeypatch.setitem(brain_mod.PROVIDER_CALLS, "stand_in", stand_in)
    before = getattr(config, "START_1586_THIRDS", False)
    held = {}
    build = agent_cases.build
    def build_and_keep(*a, **k):                     # the city the case was asked in, to look at afterwards
        got = build(*a, **k)
        held["sim"], held["brain"], held["name"] = got[0], got[1], got[3]
        held["targets"] = _price_targets(got[0], got[3])
        return got
    monkeypatch.setattr(agent_cases, "build", build_and_keep)
    r = agent_cases.run_case(case, "stand_in", 4)
    # Nothing is committed: the second ask's PRICE passes the gates, and must leave no price target behind (QA F4).
    assert _price_targets(held["sim"], held["name"]) == held["targets"], "an ask committed an order to the city"
    assert held["sim"].turn == 2, "the city must stand at the case's turn after the asks"
    assert held["brain"].provider == "stand_in"
    assert getattr(config, "START_1586_THIRDS", False) == before, "the recipe's start must not leak into the next case"
    assert (r["asks"], r["broke"], r["passed"], r["invalid"]) == (4, 2, 1, 1), r
    assert r["answers"][0]["why"][0].startswith("no_refused: HIRE sastrería")
    assert r["answers"][1]["why"] == ["forbid: PRICE clothing -10"]
    text = agent_cases.table([r], "stand_in", "", 4)
    assert "| razed | Obraje de Getsemaní | 2 | 4 | 1 | 2 | 1 | 0 |" in text


@pytest.mark.slow
def test_the_recipe_asks_at_its_own_turn_and_the_budget_stops_the_asking(monkeypatch):
    """The briefing asked is the one the game shows at that turn: the house has been left alone on the turns
    before it and not on the turn asked (QA 2026-12-15, F2).  A spent budget asks nothing more (F4)."""
    from c1600.brain import cerebro_cartagena as brain_mod
    case = {"id": "razed", "about": "a", "house": "Obraje de Getsemaní",
            "recipe": {"seed": 1700, "start": "1586", "turns": 3}, "rules": [{"rule": "no_refused"}]}
    calls = []
    def stand_in(prompt, model, schema=None):
        calls.append(prompt)
        return json.dumps({"plan": "KEEP", "avoid": "-", "orders": [], "messages": [], "expect": None,
                           "mood": "calculador", "say": "Sea."})
    monkeypatch.setitem(brain_mod.PROVIDER_CALLS, "local", stand_in)
    r = agent_cases.run_case(case, "local", 1)
    assert (r["turn"], r["asks"], r["passed"]) == (3, 1, 1)
    assert r["cost_usd"] == 0.0, "a model on this machine costs nothing: the brain must carry its provider's prices (QA F1)"
    assert "HOLD: 2 times, T1 to T2." in calls[0] and "T1 to T3" not in calls[0]
    del calls[:]
    r = agent_cases.run_case(case, "local", 5, budget=0.0)
    assert r["asks"] == 0 and calls == [] and "stopped at the budget" in r["note"]
