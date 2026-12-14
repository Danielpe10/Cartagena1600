"""The bake-off's statistics (tools/bake_off_stats.py) and the four ledgers in the score (tools/agent_eval.py)."""
import json
import math
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import agent_eval      # noqa: E402
import bake_off        # noqa: E402
import bake_off_stats as st  # noqa: E402


def test_the_interval_is_students_t_on_the_mean():
    iv = st.interval([1, 2, 3])
    assert iv["n"] == 3 and iv["mean"] == 2 and iv["sd"] == 1
    assert iv["high"] - iv["mean"] == pytest.approx(4.303 / math.sqrt(3), abs=1e-3), "two degrees of freedom: t = 4.303"
    assert st.interval([5])["low"] is None and st.interval([]) is None, "one run has no interval; none has nothing"
    assert st.t975(1000) == pytest.approx(1.96, abs=0.005) and st.t975(31) == pytest.approx(2.040, abs=0.005)


def test_the_verdict_says_whether_zero_is_left_out():
    assert st.verdict(st.interval([10, 12, 11])) == "above"
    assert st.verdict(st.interval([-10, -12, -11])) == "below"
    assert st.verdict(st.interval([-10, 12, 1])) == "within noise"
    assert st.verdict(st.interval([3])) == "one run: no interval"


def _sheet(runs):
    """runs: [(seed, {house: worth_vs_rules_pct})]"""
    return {"runs": [{"seed": s, "agents": dict({h: {"worth_vs_rules_pct": v} for h, v in a.items()}, **{"El Gobernador": {}})}
                     for s, a in runs]}


def test_a_run_is_the_mean_of_its_houses_and_repeats_meet_their_own_repeat():
    a = _sheet([(7, {"A": 10, "B": 30}), (7, {"A": 0, "B": 0}), (42, {"A": 4, "B": 6})])
    assert st.run_values(a) == {("7", 0): 20, ("7", 1): 0, ("42", 0): 5}, "the Governor, unscored, is left out"
    b = _sheet([(7, {"A": 0, "B": 0}), (42, {"A": 0, "B": 0}), (1700, {"A": 9, "B": 9})])
    iv = st.paired(st.run_values(a), st.run_values(b))
    assert iv["n"] == 2 and iv["mean"] == pytest.approx(12.5), "only the runs both played are paired"


def test_runs_needed_follows_the_spread_and_the_difference():
    assert st.runs_needed(10, 10) == 10                    # (2.80 x 1)^2 + 1.92 = 9.77
    assert st.runs_needed(20, 10) > st.runs_needed(10, 10) > st.runs_needed(10, 20)
    assert st.runs_needed(0, 5) is None and st.runs_needed(5, 0) is None


def test_a_place_in_the_city_counts_ties_at_their_middle():
    assert agent_eval._rank_pct([1, 2, 3, 4, 5], 5) == 100 and agent_eval._rank_pct([1, 2, 3, 4, 5], 1) == 0
    assert agent_eval._rank_pct([0, 0, 0, 0, 0], 0) == 50, "a ledger nobody has scored in places everyone in the middle"
    assert agent_eval._rank_pct([7], 7) is None
    table = {"A": {"worth": 9, "mando": 5, "honra": 0, "sombra": 0}, "B": {"worth": 1, "mando": 0, "honra": 2, "sombra": 0},
             "C": {"worth": 5, "mando": 0, "honra": 1, "sombra": 0}}
    s = agent_eval.standing(table, "A")
    assert s == {"caudal": 100, "mando": 100, "honra": 0, "sombra": 50, "balance": 0}, "balance is the weakest ledger"
    assert "balance" not in agent_eval.standing({"A": {"worth": 1}, "B": {"worth": 2}}, "A"), "older tables: Caudal alone"


def test_a_scored_run_carries_the_four_ledgers_against_the_rules(tmp_path, monkeypatch):
    for k in [k for k in os.environ if k.startswith("CEREBRO_")] + ["CEREBRO_PRICE_IN", "CEREBRO_PRICE_OUT"]:
        monkeypatch.setenv(k, os.environ.get(k, ""))
        if not os.environ[k]:
            monkeypatch.delenv(k)
    stem = str(tmp_path / "script")
    monkeypatch.setattr(sys, "argv", ["agent_eval.py", "--provider", "script", "--seeds", "1700", "--turns", "6", "--out", stem])
    agent_eval.main()
    sheet = json.loads((tmp_path / "script.json").read_text(encoding="utf-8"))
    a = sheet["runs"][0]["agents"]["Casa Aguirre"]
    for k in ("mando", "honra", "sombra"):
        assert a[k + "_vs_rules"] == pytest.approx(a[k] - a[k + "_rules"])
    assert set(a["standing"]) == {"caudal", "mando", "honra", "sombra", "balance"} and a["balance"] == min(
        v for k, v in a["standing"].items() if k != "balance")
    assert isinstance(a["deeds_rules"], dict)
    s = sheet["summary"]["agents"]["Casa Aguirre"]
    assert "balance_vs_rules_mean" in s and "place_honra_rules_mean" in s
    assert "## The four ledgers" in (tmp_path / "script.md").read_text(encoding="utf-8")


def test_the_comparison_says_what_stands_and_what_is_noise(tmp_path):
    def sheet(vals, ledgers=True):
        runs = []
        for seed, v in zip((1700, 7, 42, 1), vals):
            row = {"worth_vs_rules_pct": v}
            if ledgers:
                row.update(mando_vs_rules=1.0, honra_vs_rules=2.0, sombra_vs_rules=0.0, balance_vs_rules=v / 10)
            runs.append({"seed": seed, "agents": {"Casa Aguirre": row, "El Gobernador": {}}})
        return {"runs": runs}
    rows = [{"name": "lead", "runs": 4, "worth_mean": 40.0}, {"name": "near", "runs": 4, "worth_mean": 38.0},
            {"name": "far", "runs": 4, "worth_mean": -10.0}, {"name": "old", "runs": 4, "worth_mean": 0.0}]
    sheets = {"lead": sheet([40, 50, 30, 40]), "near": sheet([45, 30, 40, 37]), "far": sheet([-12, -8, -10, -10]),
              "old": sheet([1, -1, 2, -2], ledgers=False)}
    text = "\n".join(bake_off.statistics(rows, sheets))
    assert "| far | 4 | -50.0 [" in text and "behind, and it stands" in text
    assert "| near | 4 | -2.0 [" in text and "within noise" in text
    assert "not recorded for old" in text, "a sheet from before the ledgers says so"
    assert "| lead | 4 | +40.0 [" in text
