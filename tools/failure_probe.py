# -*- coding: utf-8 -*-
"""tools/failure_probe.py -- why houses fail: each failure's money, by the code that moved it.

    python tools/failure_probe.py                                  # six seeds, 200 turns, 1586 start, cartagena_1600
    python tools/failure_probe.py --seeds 1700,42 --turns 100 --start 1600
    python tools/failure_probe.py --set AGUADA_ON=False --pin-rain  # a switch off, with the rains of the switch on
    python tools/failure_probe.py --json scriptoutputs/x.json       # the rows as JSON too

Rule-only runs, each seed in its own process, in golden.clean_room. Every change to a house's gold is attributed to
the function that made it (file:function), as tools/econ_ledger.py does for the city's money: money in and money
out are kept apart, so a sale and a purchase in one function do not cancel. For each house that goes bankrupt
(gold under config.BANKRUPTCY_THRESHOLD), the probe keeps the turn, the house's kind and buildings, its gold at
the start and at its peak, and its money in and out by function over the WINDOW turns before it failed and over
its life (its buildings as it began: a censo's seizure can take them later). A house that recovers and fails again counts once for each failure. --pin-rain draws the year's rain as
tools/water_probe.py does, so two runs that differ by a switch get the same rains.
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import os
import statistics as st
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def _site(frame) -> str:
    return "{}:{}".format(os.path.basename(frame.f_code.co_filename).replace(".py", ""), frame.f_code.co_name)


def one(seed: int, turns: int, start: str, scenario: str, sets: str = "", pin_rain: bool = False,
        window: int = 20) -> dict:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import golden
    from c1600.sim import config
    config.START_1586_THIRDS = start == "1586"
    for kv in [x for x in sets.split(",") if x]:
        k, v = kv.split("=", 1)
        assert hasattr(config, k), k
        setattr(config, k, ast.literal_eval(v))
    if pin_rain:
        import water_probe
        water_probe.pin_rain_of(seed)
    from c1600.houses import base
    from c1600.sim.engine import SimEngine

    now = {"turn": 0}
    # house id -> turn -> site -> [in, out]
    moves: dict = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0])))
    orig = base.Agent.__setattr__

    def setattr_(self, name, value, _o=orig):
        if name == "gold" and "gold" in self.__dict__:
            d = float(value) - float(self.__dict__["gold"])
            if abs(d) > 1e-9:
                cell = moves[id(self)][now["turn"]][_site(sys._getframe(1))]
                cell[0 if d > 0 else 1] += d
        _o(self, name, value)

    base.Agent.__setattr__ = setattr_
    failures, recoveries = [], 0
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        first = {id(a): float(a.gold) for a in e.agents}
        peak = {id(a): (float(a.gold), 0) for a in e.agents}
        was = {id(a): bool(getattr(a, "bankrupt", False)) for a in e.agents}
        born = {id(a): 0 for a in e.agents}
        held = {id(a): _buildings(a) for a in e.agents}         # at the start: a censo's seizure can take them (tracer F4)
        for t in range(1, turns + 1):
            now["turn"] = t
            e.run_turn()
            for a in e.agents:
                k = id(a)
                if k not in first:                                   # founded during the run
                    first[k], peak[k], was[k], born[k], held[k] = float(a.gold), (float(a.gold), t), False, t, _buildings(a)
                if float(a.gold) > peak[k][0]:
                    peak[k] = (float(a.gold), t)
                b = bool(getattr(a, "bankrupt", False))
                if b and not was[k]:
                    failures.append((a, t))
                elif was[k] and not b:
                    recoveries += 1
                was[k] = b

        def sums(k, lo, hi):
            out: dict = collections.defaultdict(lambda: [0.0, 0.0])
            for tt, sites in moves[k].items():
                if lo <= tt <= hi:
                    for s, (i, o) in sites.items():
                        out[s][0] += i
                        out[s][1] += o
            return {s: [round(i, 1), round(o, 1)] for s, (i, o) in out.items()}

        rows = []
        for a, t in failures:
            k = id(a)
            blds = held[k]
            rows.append({"seed": seed, "house": a.name, "kind": getattr(a, "archetype", "") or getattr(a, "agent_type", ""),
                         "type": type(a).__name__, "buildings": blds, "failed": t, "born": born[k],
                         "start_gold": round(first[k], 1), "peak": [round(peak[k][0], 1), peak[k][1]],
                         "end_gold": round(float(a.gold), 1), "bankrupt_at_end": bool(getattr(a, "bankrupt", False)),
                         "window": sums(k, max(1, t - window + 1), t), "life": sums(k, 1, t)})
        everyone = {a.name: {"type": type(a).__name__, "kind": getattr(a, "archetype", "") or getattr(a, "agent_type", ""),
                             "buildings": held[id(a)], "buildings_end": _buildings(a), "bankrupt": bool(getattr(a, "bankrupt", False)),
                             "start_gold": round(first[id(a)], 1), "end_gold": round(float(a.gold), 1),
                             "life": sums(id(a), 1, turns)} for a in e.agents}
        return {"seed": seed, "failures": rows, "recoveries": recoveries, "houses_life": everyone,
                "failed_end": sum(1 for a in e.agents if getattr(a, "bankrupt", False)), "houses": len(e.agents)}


def _buildings(a) -> list:
    out = []
    for b in (getattr(a, "buildings", None) or []):
        chain = getattr(b, "chain", None)
        out.append("{}:{}".format(getattr(b, "building_type", type(b).__name__), getattr(chain, "name", chain) or getattr(b, "output", "")))
    return sorted(out) or [type(a).__name__]


def _top(sites: dict, n: int, side: int) -> str:
    items = sorted(((s, v[side]) for s, v in sites.items() if abs(v[side]) > 0.5), key=lambda kv: -abs(kv[1]))[:n]
    return ", ".join("{} {:+.0f}".format(s, v) for s, v in items) or "—"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1700,42,7,11,99,123")
    ap.add_argument("--turns", type=int, default=200)
    ap.add_argument("--start", choices=("1586", "1600"), default="1586")
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--set", default="", dest="sets")
    ap.add_argument("--pin-rain", action="store_true", dest="pin_rain")
    ap.add_argument("--window", type=int, default=20)
    ap.add_argument("--json", default="")
    ap.add_argument("--one", type=int, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.one is not None:
        print(json.dumps(one(args.one, args.turns, args.start, args.scenario, args.sets, args.pin_rain, args.window),
                         ensure_ascii=False))
        return
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--one", s, "--turns", str(args.turns),
                               "--start", args.start, "--scenario", args.scenario, "--set", args.sets,
                               "--window", str(args.window)] + (["--pin-rain"] if args.pin_rain else []),
                              stdout=subprocess.PIPE, cwd=ROOT, env=dict(os.environ, PYTHONUTF8="1"))
             for s in args.seeds.split(",")]
    runs = [json.loads(p.communicate()[0].decode("utf-8").strip().splitlines()[-1]) for p in procs]
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(runs, f, ensure_ascii=False, indent=1)
    print("`python tools/failure_probe.py --seeds {} --turns {} --start {} --scenario {}{}{} --window {}`\n".format(
        args.seeds, args.turns, args.start, args.scenario, " --set " + args.sets if args.sets else "",
        " --pin-rain" if args.pin_rain else "", args.window))
    print("| Seed | Houses | Failures | Recoveries | Bankrupt at the end |")
    print("|---|---|---|---|---|")
    for r in runs:
        print("| {} | {} | {} | {} | {} |".format(r["seed"], r["houses"], len(r["failures"]), r["recoveries"], r["failed_end"]))
    print("\n## Each failure (money in and out over the {} turns before it, by function)\n".format(args.window))
    print("| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in runs:
        for f in r["failures"]:
            w = f["window"]
            print("| {} | {} | {} | {} | {} | {:.0f} / {:.0f} ({}) | {:.0f} | {:.0f} | {} | {} |".format(
                f["seed"], f["house"], f["kind"], ", ".join(f["buildings"]) or "—", f["failed"], f["start_gold"],
                f["peak"][0], f["peak"][1], sum(v[0] for v in w.values()), sum(v[1] for v in w.values()),
                _top(w, 3, 0), _top(w, 3, 1)))
    agg: dict = collections.defaultdict(lambda: [0.0, 0.0])
    n = 0
    for r in runs:
        for f in r["failures"]:
            n += 1
            for s, (i, o) in f["window"].items():
                agg[s][0] += i
                agg[s][1] += o
    if n:
        print("\n## All {} failures together: money by function over the window, a failure's mean\n".format(n))
        print("| Function | In | Out | Net |")
        print("|---|---|---|---|")
        for s, (i, o) in sorted(agg.items(), key=lambda kv: -(abs(kv[1][0]) + abs(kv[1][1])))[:25]:
            print("| {} | {:.1f} | {:.1f} | {:.1f} |".format(s, i / n, o / n, (i + o) / n))
        kinds = collections.Counter(f["kind"] for r in runs for f in r["failures"])
        print("\n**By kind:** " + ", ".join("{} {}".format(k, c) for k, c in kinds.most_common()))
        print("\n**Mean failures a seed:** {:.2f}; bankrupt at the end {:.2f}".format(
            st.mean(len(r["failures"]) for r in runs), st.mean(r["failed_end"] for r in runs)))


if __name__ == "__main__":
    main()
