"""The bake-off's statistics (tools/bake_off_stats.py) and the four ledgers in the score (tools/agent_eval.py)."""
import json
import math
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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


def test_a_run_is_the_mean_of_its_houses_and_the_repeats_of_a_seed_are_one_seed():
    a = _sheet([(7, {"A": 10, "B": 30}), (7, {"A": 0, "B": 0}), (42, {"A": 4, "B": 6})])
    assert st.run_values(a) == {"7": 10, "42": 5}, "the Governor, unscored, is left out; a seed's repeats are averaged"
    assert st.repeats(a) == 2 and st.repeats(_sheet([(7, {"A": 1})])) == 1
    b = _sheet([(7, {"A": 0, "B": 0}), (42, {"A": 0, "B": 0}), (1700, {"A": 9, "B": 9})])
    iv = st.paired(st.run_values(a), st.run_values(b))
    assert iv["n"] == 2 and iv["mean"] == pytest.approx(7.5), "only the seeds both played are paired"


def test_one_seed_played_three_times_is_one_seed_not_three():
    once = _sheet([(7, {"A": 10}), (7, {"A": 14}), (7, {"A": 12})])
    assert st.interval(st.run_values(once).values())["low"] is None, "three replays of one world give no interval"


def test_t_quantiles_and_wider_levels():
    for df, v in st.T975.items():
        assert st.t_quantile(0.975, df) == pytest.approx(v, abs=1e-3)
    assert st.t_quantile(0.995, 2) == pytest.approx(9.925, abs=1e-3)
    assert st.t_cdf(0.0, 5) == pytest.approx(0.5) and st.t_cdf(-2.571, 5) == pytest.approx(0.025, abs=1e-4)
    wide, narrow = st.interval([1, 2, 3], 0.99), st.interval([1, 2, 3])
    assert wide["high"] - wide["mean"] == pytest.approx(9.925 / math.sqrt(3), abs=1e-3) and wide["high"] > narrow["high"]


def test_runs_needed_follows_the_spread_and_the_difference():
    assert st.runs_needed(10, 10) == 10
    assert st.runs_needed(20, 10) > st.runs_needed(10, 10) > st.runs_needed(10, 20)
    assert st.runs_needed(0, 5) is None and st.runs_needed(5, 0) is None
    for sd, d in [(30, 46), (10, 25), (10, 10)]:            # the smallest number of seeds whose power reaches 80%, also at two to five
        n = st.runs_needed(sd, d)
        assert st.power(n, sd, d) >= 0.8 and (n == 2 or st.power(n - 1, sd, d) < 0.8)
    assert st.runs_needed(10, 10, 0.99) > st.runs_needed(10, 10), "a stricter level needs more seeds"


def test_a_place_in_the_city_counts_ties_at_their_middle():
    assert agent_eval._rank_pct([1, 2, 3, 4, 5], 5) == 100 and agent_eval._rank_pct([1, 2, 3, 4, 5], 1) == 0
    assert agent_eval._rank_pct([0, 0, 0, 0, 0], 0) == 50, "a ledger nobody has scored in places everyone in the middle"
    assert agent_eval._rank_pct([7], 7) is None
    table = {"A": {"worth": 9, "mando": 5, "honra": 0, "sombra": 0}, "B": {"worth": 1, "mando": 0, "honra": 2, "sombra": 0},
             "C": {"worth": 5, "mando": 0, "honra": 1, "sombra": 0}}
    s = agent_eval.standing(table, "A")
    assert s == {"caudal": 100, "mando": 100, "honra": 0, "sombra": 50, "balance": 0}, "balance is the weakest ledger"
    first = agent_eval.standing({"A": {"worth": 9, "mando": 9, "honra": 9, "sombra": 0}, "B": {"worth": 1, "mando": 0, "honra": 0, "sombra": 0},
                                 "C": {"worth": 2, "mando": 1, "honra": 1, "sombra": 0}}, "A")
    assert first["sombra"] == 50 and first["balance"] == 100, "Sombra is beside balance, not in it: a tie nobody scored caps nothing"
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
        a["standing"][k] for k in ("caudal", "mando", "honra"))
    assert isinstance(a["deeds_rules"], dict)
    s = sheet["summary"]["agents"]["Casa Aguirre"]
    assert "balance_vs_rules_mean" in s and "place_honra_rules_mean" in s
    assert "## The four ledgers" in (tmp_path / "script.md").read_text(encoding="utf-8")
    tl = sheet["runs"][0]["timeline"]
    for play, end in (("model", a["worth"]), ("rules", a["worth_rules"])):
        rows = [x for x in tl[play] if x["house"] == "Casa Aguirre"]
        assert [x["turn"] for x in rows] == [1, 2, 3, 4, 5, 6], play + ": one row a turn for each house of the cast"
        assert rows[-1]["worth"] == pytest.approx(end, abs=0.11), play + ": the last turn is the worth the run was scored on"
        assert {"cash", "hands", "stock", "mando", "honra", "sombra"} <= set(rows[0])
    assert {x["house"] for x in tl["rules"]} == {x["house"] for x in tl["model"]} == {"Casa Aguirre", "Compañía de Algodón"}, \
        "the rules' play watches the houses of the cast (the Governor is not a house)"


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
    assert "98.33% (Bonferroni)" in text and "picked from these same runs" in text, "three comparisons; leader chosen afterwards"
    named = "\n".join(bake_off.statistics(rows, sheets, "near"))
    assert "Each contestant against near (named in the plan" in named and "| lead | 4 | +2.0 [" in named


def test_the_trial_table_carries_the_engines_points_and_deeds():
    """A rules play where houses have points: the table must hold the engine's count, rebuilt here from the deeds,
    so that reading no ledgers or recording no deeds fails (seed 1700, 6 turns: Casa Aguirre holds a seat)."""
    import agent_trial
    from c1600.systems.laurels import POINTS
    table = agent_trial.run(1700, "cartagena_1600", 6, quiet=True)[0]
    scored = 0
    for name, row in table.items():
        rebuilt = {"mando": 0.0, "honra": 0.0, "sombra": 0.0}
        for deed, times in row["deeds"].items():
            rebuilt[POINTS[deed][0]] += POINTS[deed][1] * times
        if row["bankrupt"]:
            assert (row["mando"], row["honra"], row["sombra"]) == (0, 0, 0), "a ruined house is remembered for nothing"
            continue
        assert row["honra"] == pytest.approx(rebuilt["honra"]) and row["sombra"] == pytest.approx(rebuilt["sombra"]), name
        assert abs(row["mando"] - rebuilt["mando"]) < 1.0, name + ": Mando is the deeds plus a tenth of the Governor's favour"
        scored += any(row[k] for k in ("mando", "honra", "sombra"))
    assert scored and table["Casa Aguirre"]["mando"] > 0 and table["Casa Aguirre"]["deeds"]


def test_the_ledgers_are_the_models_against_the_rules_with_the_right_sign():
    def table(mando, honra):
        return {"Casa Aguirre": {"worth": 100.0, "gold": 1.0, "workers": 0, "bankrupt": False, "mando": mando, "honra": honra,
                                 "sombra": 0.0, "deeds": {"regidor_turn": 1} if mando else {}},
                "Otra Casa": {"worth": 50.0, "gold": 1.0, "workers": 0, "bankrupt": False, "mando": 4.0, "honra": 1.0,
                              "sombra": 0.0, "deeds": {}}}
    model, rules = table(9.0, 3.0), table(0.0, 1.0)
    run = agent_eval.score_run(1700, rules, model, [], {}, {}, ["Casa Aguirre"])
    a = run["agents"]["Casa Aguirre"]
    assert (a["mando"], a["mando_rules"], a["mando_vs_rules"]) == (9.0, 0.0, 9.0), "the model's play first, the rules' second"
    assert (a["honra"], a["honra_rules"], a["honra_vs_rules"]) == (3.0, 1.0, 2.0)
    assert a["deeds"] == {"regidor_turn": 1} and a["deeds_rules"] == {}
    assert a["standing"]["mando"] == 100 and a["standing_rules"]["mando"] == 0, "places are read from each play's own city"
    s = agent_eval.summary([run], ["Casa Aguirre"])["agents"]["Casa Aguirre"]
    assert (s["mando_mean"], s["mando_rules_mean"], s["mando_vs_rules_mean"]) == (9.0, 0.0, 9.0)
    assert s["place_mando_mean"] == 100 and s["place_mando_rules_mean"] == 0 and s["deeds"] == {"regidor_turn": 1}
