"""tools/agent_cases.py: one decision asked in a frozen moment (docs/AGENT_LITERATURE_REVIEW.md, section 2.1)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
        {"orders": [{"verb": "PRICE", "good": "clothing", "pct": -10}]},
        {"orders": []},
        "no decision here",
    ])
    def stand_in(prompt, model, schema=None):
        a = next(answers)
        return a if isinstance(a, str) else json.dumps(dict({"plan": "KEEP", "avoid": "-", "messages": [], "expect": None,
                                                              "mood": "calculador", "say": "Sea."}, **a))
    monkeypatch.setitem(brain_mod.PROVIDER_CALLS, "stand_in", stand_in)
    before = getattr(config, "START_1586_THIRDS", False)
    r = agent_cases.run_case(case, "stand_in", 4)
    assert getattr(config, "START_1586_THIRDS", False) == before, "the recipe's start must not leak into the next case"
    assert (r["asks"], r["broke"], r["passed"], r["invalid"]) == (4, 2, 1, 1), r
    assert r["answers"][0]["why"][0].startswith("no_refused: HIRE sastrería")
    assert r["answers"][1]["why"] == ["forbid: PRICE clothing -10"]
    text = agent_cases.table([r], "stand_in", "", 4)
    assert "| razed | Obraje de Getsemaní | 2 | 4 | 1 | 2 | 1 | 0 |" in text
