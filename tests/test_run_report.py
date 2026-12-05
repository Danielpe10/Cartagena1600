# -*- coding: utf-8 -*-
"""The run report (docs/TOKEN_ECONOMY.md, T7): every model call is in the ledger, and the report's
figures agree with the brain's own counters and with what the model actually answered."""
import logging
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "cerebro"))

import agent_actions                    # noqa: E402
import cerebro_cartagena as c          # noqa: E402
from engine import SimEngine            # noqa: E402

CAST = ["Casa Aguirre"]


@pytest.fixture(autouse=True)
def _quiet_files(tmp_path, monkeypatch):
    """Keep the journal and the decision record of these runs out of logs/."""
    monkeypatch.setattr(c, "JOURNAL_FILE", str(tmp_path / "journal.txt"))
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", str(tmp_path / "decisions.jsonl"))


def _run(fn, turns=6, budget=5.0, cast=CAST, setup=None, **kw):
    c.PROVIDER_CALLS["fake"] = fn
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        brain = c.Cerebro(provider="fake", background=False, cast=cast, governor_every=0, budget_usd=budget, **kw)
        brain.decide_every = 1
        if setup:
            setup(brain)
        for _ in range(turns):
            brain.submit(e.run_turn())
        return brain
    finally:
        c.PROVIDER_CALLS.pop("fake", None)


def _names(prompt):
    return re.search(r"Answer now, for: (.*)", prompt).group(1).split(", ")


def _answer(names, action="HOLD"):
    return "\n".join("### %s\nPLAN: x\nAVOID: x\nACTION: %s\nEXPECT: HOLD x\nMOOD: x\nVOICE: x" % (n, action) for n in names)


def _holds(prompt, model):
    if "Answer with these lines only" in prompt:          # a reflection
        return "LESSON: WHEN x DO y BECAUSE z\nCREED: Libros antes que plaza."
    return _answer(_names(prompt))


def test_report_matches_the_spend_counter():
    brain = _run(_holds)
    r, st = brain.run_report(), brain.status()
    assert r["calls"] == r["calls_answered"] == st["calls"] > 0 and r["errors"] == 0
    assert abs(r["cost_usd"] - st["cost_usd"]) < 1e-4
    assert r["tokens_in"] == st["tokens_in"] and r["tokens_out"] == st["tokens_out"]
    a = r["agents"]["Casa Aguirre"]
    assert a["decisions"] == r["decisions"] == 6 and a["hold_share"] == 1.0
    assert r["cost_per_100_turns_usd"] == round(r["cost_usd"] * 100.0 / r["turns"], 4)
    assert r["latency_s"]["p50"] is not None


def test_a_call_for_two_houses_is_split_evenly():
    brain = _run(lambda p, m: _answer(_names(p)), turns=4, cast=[], speakers_per_turn=2)
    two = [x for x in brain.call_log if len(x["names"]) == 2]
    assert two, "expected calls for two speakers"
    r = brain.run_report()
    for x in two:
        for n in x["names"]:
            mine = sum(y["cost_usd"] / len(y["names"]) for y in brain.call_log if n in y["names"])
            assert r["agents"][n]["cost_usd"] == pytest.approx(mine, abs=1e-5)
    assert abs(sum(a["cost_usd"] for a in r["agents"].values()) - r["cost_usd"]) < 1e-4


def test_only_the_houses_the_model_answered_are_decisions():
    brain = _run(lambda p, m: _answer(_names(p)[:1]), turns=4, cast=[], speakers_per_turn=2)
    r = brain.run_report()
    answered = sum(1 for t in brain.thoughts if t["source"] != "offline")
    assert r["decisions"] == answered == len([x for x in brain.call_log if x["ok"]])


def test_offline_turns_are_not_counted_in_the_hold_share():
    brain = _run(_holds, turns=4, budget=1e-6)                   # stops after the first call
    r = brain.run_report()
    assert r["agents"]["Casa Aguirre"]["decisions"] == 1
    assert r["budget_stopped"] and r["turns_live"] == 1
    assert r["cost_per_100_turns_usd"] == round(r["cost_usd"] * 100.0, 4)


def test_reflections_and_repairs_are_their_own_kind():
    brain = _run(_holds, turns=10, setup=lambda b: setattr(b, "reflect_every", 5))
    r = brain.run_report()
    assert r["by_kind"]["reflect"]["calls"] >= 1
    assert r["agents"]["Casa Aguirre"]["decisions"] == 10       # reflections are not decisions
    assert r["calls"] == 10 + r["by_kind"]["reflect"]["calls"]


def test_failed_calls_are_counted_cost_nothing_and_warn_five_times(caplog):
    def boom(prompt, model):
        raise RuntimeError("provider limit")
    with caplog.at_level(logging.DEBUG, logger="cerebro"):
        brain = _run(boom, turns=8)
    r = brain.run_report()
    assert r["calls"] == r["errors"] == brain.status()["errors"] == 8
    assert r["cost_usd"] == 0 and r["error_share"] == 1.0 and r["decisions"] == 0
    warns = [x for x in caplog.records if x.levelno == logging.WARNING and "model call failed" in x.getMessage()]
    debugs = [x for x in caplog.records if x.levelno == logging.DEBUG and "model call failed" in x.getMessage()]
    assert len(warns) == c.LOG_WARNINGS_PER_RUN and len(debugs) == 8 - c.LOG_WARNINGS_PER_RUN


def test_report_formats_as_tables():
    text = c.format_run_report(_run(_holds, turns=3).run_report())
    assert "| Cost per decision, USD |" in text and "| Casa Aguirre |" in text
