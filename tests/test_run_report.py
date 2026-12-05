# -*- coding: utf-8 -*-
"""The run report (docs/TOKEN_ECONOMY.md, T7): every model call is in the ledger, and the report's
totals agree with the brain's own spend counter."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "cerebro"))

import cerebro_cartagena as c          # noqa: E402
from engine import SimEngine            # noqa: E402

CAST = ["Casa Aguirre"]


def _run(fn, turns=6, budget=5.0):
    c.PROVIDER_CALLS["fake"] = fn
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        brain = c.Cerebro(provider="fake", background=False, cast=CAST, governor_every=0, budget_usd=budget)
        brain.decide_every = 1
        for _ in range(turns):
            brain.submit(e.run_turn())
        return brain
    finally:
        c.PROVIDER_CALLS.pop("fake", None)


def _holds(prompt, model):
    import re
    names = re.search(r"Answer now, for: (.*)", prompt).group(1).split(", ")
    return "\n".join("### %s\nPLAN: x\nAVOID: x\nACTION: HOLD\nEXPECT: HOLD x\nMOOD: x\nVOICE: x" % n for n in names)


def test_report_matches_the_spend_counter():
    brain = _run(_holds)
    r = brain.run_report()
    st = brain.status()
    assert r["calls"] == st["calls"] > 0
    assert r["errors"] == 0
    assert abs(r["cost_usd"] - st["cost_usd"]) < 1e-4
    assert r["tokens_in"] == st["tokens_in"] and r["tokens_out"] == st["tokens_out"]
    a = r["agents"]["Casa Aguirre"]
    assert a["decisions"] == r["decisions"] > 0
    assert a["hold_share"] == 1.0
    assert r["cost_per_100_turns_usd"] == round(r["cost_usd"] * 100.0 / r["turns"], 4)
    assert r["latency_s"]["p50"] is not None


def test_failed_calls_are_counted_and_cost_nothing():
    def boom(prompt, model):
        raise RuntimeError("provider limit")
    brain = _run(boom, turns=3)
    r = brain.run_report()
    assert r["calls"] == r["errors"] == brain.status()["errors"] > 0
    assert r["cost_usd"] == 0 and r["error_share"] == 1.0
    assert r["decisions"] == 0


def test_report_formats_as_tables():
    text = c.format_run_report(_run(_holds, turns=3).run_report())
    assert "| Cost per decision, USD |" in text and "| Casa Aguirre |" in text
