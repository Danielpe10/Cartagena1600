# -*- coding: utf-8 -*-
"""tools/golden.py -- the golden run (docs/FOUNDATION_PLAN.md, step 1).

The rule-driven city (no model, no tokens) on fixed seeds, reduced to a few
figures kept in tests/golden/rule_city.json. tests/test_worldstate.py compares
a fresh run with that file, so a change that moves the economy shows up at once.

    python tools/golden.py            # compare; exit 1 if a figure moved
    python tools/golden.py --update "why the figures moved"

If a change moves the figures on purpose, run --update with the reason and
commit the file with the change. The reasons are the record of every change
to the balance (the "history" list in the file).
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

PATH = os.path.join(ROOT, "tests", "golden", "rule_city.json")
SCENARIO, SEEDS, TURNS = "cartagena_1600", (1700, 42), 40
# A figure may differ from the file by this share of its value (or by ABS for
# figures near zero) before the check fails: room for the last digits of a
# float on another machine, not for a change in behaviour.
REL, ABS = 1e-6, 0.01


def figures(seed: int, turns: int = TURNS, scenario: str = SCENARIO) -> dict:
    from engine import SimEngine
    e = SimEngine(seed=seed, verbose=False, scenario=scenario)
    unexplained = 0.0
    for _ in range(turns):
        log = e.run_turn()
        unexplained = max(unexplained, abs(float((log.get("flows") or {}).get("unexplained", 0.0) or 0.0)))
    last = e.log[-1]
    prices = [float(p) for p in last["market"].values()]
    return {
        "money_stock":        round(e.money_stock(), 2),
        "houses_gold":        round(sum(a.gold for a in e.agents), 2),
        "treasury":           round(e.governor.treasury, 2),
        "household_gold":     round(sum(e.town.strata_gold.values()), 2),
        "failed_houses":      int(sum(1 for a in e.agents if a.bankrupt)),
        "workers":            int(sum(getattr(b, "workers", 0) or 0 for a in e.agents
                                      for b in (getattr(a, "buildings", None) or []))),
        "happiness":          round(float(last["town"]["happiness"]), 4),
        "mean_price":         round(sum(prices) / len(prices), 4),
        "largest_unexplained_money_move": round(unexplained, 2),
    }


def run() -> dict:
    return {str(seed): figures(seed) for seed in SEEDS}


def compare(got: dict, want: dict) -> list:
    """Lines describing each figure that moved; empty when the run matches."""
    out = []
    for seed in sorted(set(got) | set(want)):
        g, w = got.get(seed, {}), want.get(seed, {})
        for k in sorted(set(g) | set(w)):
            if k not in g or k not in w:
                out.append("seed {} {}: {}".format(seed, k, "new figure, not in the file" if k in g else "in the file, no longer measured"))
            elif abs(g[k] - w[k]) > max(ABS, REL * abs(w[k])):
                out.append("seed {} {}: file {} now {} ({:+.2f})".format(seed, k, w[k], g[k], g[k] - w[k]))
    return out


def load() -> dict:
    with open(PATH, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv: list) -> int:
    got = run()
    if argv and argv[0] == "--update":
        reason = " ".join(argv[1:]).strip()
        if not reason:
            print("Give the reason the figures moved: python tools/golden.py --update \"...\"")
            return 2
        history = load().get("history", []) if os.path.exists(PATH) else []
        history.append(reason)
        doc = {"about": "Written by tools/golden.py --update. Do not edit by hand.",
               "scenario": SCENARIO, "turns": TURNS, "figures": got, "history": history}
        with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(doc, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        print("golden run written:", os.path.relpath(PATH, ROOT))
        return 0
    moved = compare(got, load()["figures"])
    if moved:
        print("The golden run moved:")
        for line in moved:
            print("  " + line)
        print("If this is intended: python tools/golden.py --update \"why\"")
        return 1
    print("golden run unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
