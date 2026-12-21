# -*- coding: utf-8 -*-
"""tools/econ_scorecard.py -- the economy's acceptance targets, measured: the evidence a change to
the economy is judged by (docs/core/ECONOMY_JOURNAL.md; targets from WORKSTREAM_ECONOMY_REVIEW.md §5).

    python tools/econ_scorecard.py                              # six seeds, 200 turns, 1586 start, cartagena_1600
    python tools/econ_scorecard.py --label pr58 --write         # also write scriptoutputs/eval_econ_<label>.md (kept in git)
    python tools/econ_scorecard.py --seeds 1700,42 --turns 100 --start 1600 --scenario default
    python tools/econ_scorecard.py --set RULE_FOUND_ON=True --label found-on --write   # a switch of config.py set for the runs

Rule-only runs (no model, free), each seed in its own process, in golden.clean_room (no agent cast,
nothing written to logs/). For each seed and on average:
  unexplained money (worst turn), houses failed at turn 100 and at the end, goods held at their
  floor or ceiling 10 turns running or more, contentment on average from turn 50 (town and each
  class), what households spent against what they asked for at the day's prices, the staples'
  baskets got, money in the city and the houses' share of it, hands at work against room for them,
  population at the end.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import statistics as st
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

STAPLES = ("grain", "flour", "bread", "fresh_fish", "salted_fish")
CLASSES = ("poor", "middle", "high")


def one(seed: int, turns: int, start: str, scenario: str, sets: str = "") -> dict:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import ast
    import golden
    from c1600.sim import config
    config.START_1586_THIRDS = start == "1586"
    for kv in [x for x in sets.split(",") if x]:        # NAME=value, a Python literal; the name must exist in config.py
        k, v = kv.split("=", 1)
        assert hasattr(config, k), k
        setattr(config, k, ast.literal_eval(v))
    from c1600.sim.engine import SimEngine
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        m = e.market
        run_at = {}                     # good -> turns running at a bound
        pinned = set()
        unexpl = 0.0
        happy, cls = [], {c: [] for c in CLASSES}
        basic, food = [], {c: [] for c in CLASSES}            # N3: needs met, with NEEDS_DEMAND on
        asked_val = spent = 0.0
        want = {g: 0.0 for g in STAPLES}
        got = {g: 0.0 for g in STAPLES}
        failed_100 = None
        for t in range(turns):
            log = e.run_turn()
            tw = log["town"]
            unexpl = max(unexpl, abs(log["flows"]["unexplained"]))
            for g, p in log["market"].items():
                lo, hi = m._clamp_price(g, 0.0), m._clamp_price(g, 1e12)
                at = p <= lo * 1.001 or p >= hi * 0.999
                run_at[g] = run_at.get(g, 0) + 1 if at else 0
                if run_at[g] >= 10 and g in (e.town._last_demand or {}):
                    pinned.add(g)
            if t + 1 >= 50:
                happy.append(tw["happiness"])
                for c in CLASSES:
                    cls[c].append(tw["strata_happiness"][c])
                if tw.get("basic_met") is not None:
                    basic.append(tw["basic_met"])
                    for c in CLASSES:
                        if "basic_food" in (tw.get("needs_met") or {}).get(c, {}):
                            food[c].append(tw["needs_met"][c]["basic_food"])
                asked_val += sum(q * m.get_price(g) for g, q in (e.town._last_demand or {}).items())
                spent += sum(tw["strata_spent"].values())
            for c in tw["strata_demand"]:
                for g in STAPLES:
                    want[g] += tw["strata_demand"][c].get(g, 0.0)
                    got[g] += tw["strata_filled"][c].get(g, 0.0)
            if t + 1 == 100:
                failed_100 = sum(1 for a in e.agents if getattr(a, "bankrupt", False))
        houses = [a for a in e.agents if hasattr(a, "buildings")]
        hands = sum(getattr(b, "workers", 0) for a in houses for b in a.buildings)
        room = sum(getattr(b, "_capacity_top", 0) or 0 for a in houses for b in a.buildings)
        money = log["flows"]["money_stock"]
        in_houses = sum(a.gold for a in houses)
        return {"seed": seed, "unexplained_max": round(unexpl, 4),
                "failed_100": failed_100, "failed_end": sum(1 for a in e.agents if getattr(a, "bankrupt", False)),
                "failed_names": sorted(a.name for a in e.agents if getattr(a, "bankrupt", False)),
                "pinned": sorted(pinned), "contentment": round(st.mean(happy), 3) if happy else None,
                "class_contentment": {c: round(st.mean(v), 3) for c, v in cls.items() if v},
                "basic_met": round(st.mean(basic), 3) if basic else None,
                "food_met": {c: round(st.mean(v), 3) for c, v in food.items() if v},
                "spent_over_asked": round(spent / asked_val, 3) if asked_val else None,
                "basket": {g: round(got[g] / want[g], 2) for g in STAPLES if want[g] > 0},
                "money": round(money), "houses_share": round(in_houses / money, 3) if money else None,
                "hands_over_room": round(hands / room, 3) if room else None,
                "pop": tw["population"], "houses": len(houses)}


def table(rows: list, label: str, args) -> str:
    mean = lambda k: st.mean(r[k] for r in rows if r[k] is not None)            # noqa: E731
    L = ["# Economy scorecard: {}".format(label), "",
         "{} · commit `{}` · scenario `{}`, {} start, {} turns, seeds {} · `python tools/econ_scorecard.py{}`".format(
             _dt.date.today().isoformat(), args.commit, args.scenario, args.start, args.turns, args.seeds,
             "" if args.seeds == "1700,42,7,11,99,123" and args.turns == 200 else " --seeds {} --turns {}".format(args.seeds, args.turns)),
         "", "| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |", "|---|---|---|---|"]
    def row(name, thr, k, fmt="{:.3f}"):
        vals = [r[k] for r in rows]
        L.append("| {} | {} | {} | {} |".format(name, thr, fmt.format(mean(k)), " / ".join(str(v) for v in vals)))
    row("Unexplained money, worst turn", "< 1.0 a turn (E9)", "unexplained_max", "{:.4f}")
    row("Houses failed at turn 100", "≤ 5 of 56 (≈ 4 of the houses here)", "failed_100", "{:.2f}")
    row("Houses failed at the end", "", "failed_end", "{:.2f}")
    L.append("| Goods held at a bound 10 turns running | ≤ 3 | {:.2f} | {} |".format(
        st.mean(len(r["pinned"]) for r in rows), " / ".join(str(len(r["pinned"])) for r in rows)))
    row("Contentment, turn 50 on", "≥ 0.55", "contentment")
    row("Households' spending ÷ what they asked at the day's prices", "≥ 0.6", "spent_over_asked")
    row("Hands at work ÷ room for them", "≥ 0.6", "hands_over_room")
    row("Houses' share of the city's money", "(circulation, review §10)", "houses_share")
    row("Population at the end", "", "pop", "{:.0f}")
    L += ["", "**Contentment by class (turn 50 on):** " + ", ".join(
        "{} {:.3f}".format(c, st.mean(r["class_contentment"][c] for r in rows)) for c in CLASSES),
        ] + ([] if rows[0].get("basic_met") is None else [
        "", "**Needs (N3), turn 50 on:** basic needs met over the people {:.3f}; basic food met, poor / middle / high: {}".format(
            st.mean(r["basic_met"] for r in rows),
            " / ".join("{:.3f}".format(st.mean(r["food_met"][c] for r in rows if c in r["food_met"])) for c in CLASSES))]) + [
        "", "**Staples' baskets got:** " + ", ".join(
        "{} {:.2f}".format(g, st.mean(r["basket"][g] for r in rows)) for g in STAPLES if g in rows[0]["basket"]),
        "", "**Goods held at a bound:** " + "; ".join("{}: {}".format(r["seed"], ", ".join(r["pinned"]) or "none") for r in rows),
        "", "**Houses failed:** " + "; ".join("{}: {}".format(r["seed"], ", ".join(r["failed_names"]) or "none") for r in rows), ""]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1700,42,7,11,99,123")
    ap.add_argument("--turns", type=int, default=200)
    ap.add_argument("--start", choices=("1586", "1600"), default="1586")
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--label", default="")
    ap.add_argument("--set", default="", dest="sets", help="config switches for the runs: NAME=value[,NAME=value]")
    ap.add_argument("--write", action="store_true", help="write scriptoutputs/eval_econ_<label>.md (kept in git)")
    ap.add_argument("--one", type=int, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.one is not None:
        print(json.dumps(one(a.one, a.turns, a.start, a.scenario, a.sets)))
        return
    try:
        a.commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True,
                                  text=True).stdout.strip() or "?"
    except OSError:
        a.commit = "?"
    args = [sys.executable, os.path.abspath(__file__), "--turns", str(a.turns), "--start", a.start, "--scenario", a.scenario, "--set", a.sets]
    procs = [subprocess.Popen(args + ["--one", s], stdout=subprocess.PIPE, text=True) for s in a.seeds.split(",")]
    rows = [json.loads(p.communicate()[0].strip().splitlines()[-1]) for p in procs]
    md = table(rows, a.label or a.commit, a)
    if a.sets:
        md += "\n**Set for these runs:** `{}`\n".format(a.sets)
    sys.stdout.buffer.write((md + "\n").encode("utf-8", "replace"))    # a Windows console's code page has no ≤
    if a.write:
        out = os.path.join(ROOT, "scriptoutputs", "eval_econ_{}.md".format(a.label or a.commit))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(md)
        with open(out[:-3] + ".json", "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1)
        print("written:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
