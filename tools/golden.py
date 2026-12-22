# -*- coding: utf-8 -*-
"""tools/golden.py -- the golden run (docs/project/FOUNDATION_PLAN.md, step 1).

Fixed runs that cost no tokens, reduced to figures kept in
tests/golden/rule_city.json. tests/core/test_worldstate.py compares a fresh run with
that file, so a change that moves the city shows up at once.

  rule city   cartagena_1600, seeds 1700 and 42, 40 turns, every house on its rules
  scripted    seed 1700, 30 turns, with a fixed list of orders put through the same
              gates the agents use (guild, petitions, a price cut, a standing buy,
              spying, a letter, an offer, a gift, hiring, the Cabildo, the Governor's
              tax), and two houses in the cast. It is there so that the systems the
              rules alone never touch are in the figures too.

Figures per run: nine headline numbers, and for every key of the turn log three
sizes over the whole run ("abs" the sum of the absolute value of every number
under that key, "leaves" how many values, "chars" the length of all text). The
sizes say nothing by themselves; they move when anything a system writes moves.

    python tools/golden.py            # compare; exit 1 if a figure moved
    python tools/golden.py --update "why the figures moved"

If a change moves the figures on purpose, run --update with the reason and
commit the file with the change. The reasons are the record of every change
to the balance (the "history" list in the file).

What it does not cover: the other scenarios, goods and houses later than 1600,
the player's paths, and verbs not in SCRIPT. A system that writes nothing to the
turn log is invisible here.
"""
from __future__ import annotations

import contextlib
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

PATH = os.path.join(ROOT, "tests", "golden", "rule_city.json")
SCENARIO, SEEDS, TURNS = "cartagena_1600", (1700, 42), 40
SCRIPT_SEED, SCRIPT_TURNS = 1700, 30
A, B, C, GOV = "Casa Aguirre", "Compañía de Algodón", "Molino del Río", "El Gobernador"
SCRIPT_CAST = (A, B)
SCRIPT = {      # turn the city is at when the order is given -> (house, order)
    3: [(A, "GREMIO clothing 24"), (B, "JOIN clothing"), (A, "PETITION TAX 3%"), (C, "PETITION TARIFF cloth 20%")],
    4: [(A, "STOCK cloth 20"), (B, "PRICE clothing -10%"), (A, "SPY " + B), (B, "SAY " + A + " | buen día"),
        (A, "GIFT " + GOV + " 100"),
        (C, "PRICE flour -10%")],                      # a house outside the cast: its order lapses after AGENT_ACTION_TTL
    # The offer was 5 cloth until the fleet brought people (E42, 2026-12-16): the fleet in on turn 3 sells more
    # clothing, and Aguirre's workshop holds 3.5 cloth on turn 5, not 7.5. The script tests the gates, not the amount.
    5: [(B, "HIRE 2"), (A, "OFFER " + B + " | sell cloth 3 16"), (A, "STAND"), (B, "LEAVE clothing"), (GOV, "TAX 5%")],
}
# A figure may differ from the file by this share of its value, or by ABS when it
# is near zero: room for the last digits of a float on another machine, not for a
# change in behaviour. Whole numbers must match exactly.
REL, ABS = 1e-6, 1e-4


@contextlib.contextmanager
def clean_room(cast=()):
    """Run with a known cast and no orders left by an earlier world, and put back
    what was there. The cast and the order table live in agent_actions, for the
    whole process: without this the figures depend on CEREBRO_CAST and on what ran before."""
    from c1600.orders import agent_actions as aa
    kept = (set(aa.PERSISTENT_HOUSES), dict(aa._overrides), aa.DECISIONS_FILE)
    aa.PERSISTENT_HOUSES = set(cast)
    aa._overrides.clear()
    aa.DECISIONS_FILE = os.devnull
    try:
        yield aa
    finally:
        aa.PERSISTENT_HOUSES = kept[0]
        aa._overrides.clear(); aa._overrides.update(kept[1])
        aa.DECISIONS_FILE = kept[2]


def _sizes(node, acc):
    if isinstance(node, dict):
        for k, v in node.items():
            acc["chars"] += len(str(k)); _sizes(v, acc)
    elif isinstance(node, (list, tuple, set, frozenset)):
        for v in (sorted(node, key=str) if isinstance(node, (set, frozenset)) else node):
            _sizes(v, acc)
    elif isinstance(node, bool) or node is None:
        acc["leaves"] += 1
    elif isinstance(node, (int, float)):
        acc["leaves"] += 1; acc["abs"] += abs(float(node))
    else:
        acc["leaves"] += 1; acc["chars"] += len(str(node))


def figures(seed: int, turns: int = TURNS, scenario: str = SCENARIO, script=None, cast=()) -> dict:
    from c1600.sim.engine import SimEngine
    with clean_room(cast) as aa:
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        unexplained, passed, given = 0.0, 0, 0
        for _ in range(turns):
            for who, text in (script or {}).get(e.turn, ()):
                ok, _msg = aa.apply(e, who, text, e.turn)
                given += 1; passed += 1 if ok else 0
            if script:
                aa.expire(e, e.turn)
            log = e.run_turn()
            unexplained = max(unexplained, abs(float((log.get("flows") or {}).get("unexplained", 0.0) or 0.0)))
    last = e.log[-1]
    prices = [float(p) for p in last["market"].values()]
    out = {
        "money_stock":        round(e.money_stock(), 4),
        "houses_gold":        round(sum(a.gold for a in e.agents), 4),
        "treasury":           round(e.governor.treasury, 4),
        "household_gold":     round(sum(e.town.strata_gold.values()), 4),
        "failed_houses":      int(sum(1 for a in e.agents if a.bankrupt)),
        "workers":            int(sum(getattr(b, "workers", 0) or 0 for a in e.agents
                                      for b in (getattr(a, "buildings", None) or []))),
        "happiness":          round(float(last["town"]["happiness"]), 6),
        "mean_price":         round(sum(prices) / len(prices), 6),
        "largest_unexplained_money_move": round(unexplained, 4),
    }
    if script:
        out["orders_given"], out["orders_passed"] = given, passed
    log_sizes = {}
    for turn_log in e.log:
        for key, value in turn_log.items():
            _sizes(value, log_sizes.setdefault(key, {"abs": 0.0, "leaves": 0, "chars": 0}))
    for key in sorted(log_sizes):
        s = log_sizes[key]
        out["log." + key + ".abs"], out["log." + key + ".leaves"], out["log." + key + ".chars"] = (
            round(s["abs"], 4), s["leaves"], s["chars"])
    return out


def run() -> dict:
    out = {"rules seed {}".format(seed): figures(seed) for seed in SEEDS}
    out["scripted seed {}".format(SCRIPT_SEED)] = figures(SCRIPT_SEED, SCRIPT_TURNS, script=SCRIPT, cast=SCRIPT_CAST)
    return out


def compare(got: dict, want: dict) -> list:
    """Lines describing each figure that moved; empty when the run matches."""
    out = []
    for name in sorted(set(got) | set(want)):
        g, w = got.get(name, {}), want.get(name, {})
        for k in sorted(set(g) | set(w)):
            if k not in g or k not in w:
                out.append("{} {}: {}".format(name, k, "new figure, not in the file" if k in g else "in the file, no longer measured"))
                continue
            a, b = g[k], w[k]
            if not (math.isfinite(a) and math.isfinite(b)):
                out.append("{} {}: not a finite number (file {}, now {})".format(name, k, b, a))
            elif isinstance(a, int) and isinstance(b, int):
                if a != b:
                    out.append("{} {}: file {} now {} ({:+d})".format(name, k, b, a, a - b))
            elif abs(a - b) > max(ABS, REL * abs(b)):
                out.append("{} {}: file {} now {} ({:+.4f})".format(name, k, b, a, a - b))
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
               "scenario": SCENARIO, "figures": got, "history": history}
        with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(doc, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        print("golden run written:", os.path.relpath(PATH, ROOT))
        return 0
    moved = compare(got, load()["figures"])
    if moved:
        print("The golden run moved ({} figures):".format(len(moved)))
        for line in moved[:40]:
            print("  " + line)
        print("If this is intended: python tools/golden.py --update \"why\"")
        return 1
    print("golden run unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
