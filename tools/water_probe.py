# -*- coding: utf-8 -*-
"""tools/water_probe.py -- water's own figures over several seeds (agua.py; plan step 2, E43).

    python tools/water_probe.py                                   # six seeds, 200 turns, 1586 start, cartagena_1600
    python tools/water_probe.py --seeds 1700,42 --turns 100 --start 1600
    python tools/water_probe.py --set ALJIBE_ROSTER_SIZE=6        # a switch of config.py set for the runs

Rule-only runs, each seed in its own process, in golden.clean_room. For each seed: water's mean price in the
dry and the wet season and its dearest turn; of the water the town bought, the share the water-carriers sold;
the share of what the town asked that it did not get; the dry years (rain under config.WATER_DRY_YEAR of usual); the cistern
houses' cash at the end and whether they failed; unexplained money, worst turn.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import statistics as st
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

W = "water"


def one(seed: int, turns: int, start: str, scenario: str, sets: str = "") -> dict:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import golden
    from c1600.sim import config
    config.START_1586_THIRDS = start == "1586"
    for kv in [x for x in sets.split(",") if x]:
        k, v = kv.split("=", 1)
        assert hasattr(config, k), k
        setattr(config, k, ast.literal_eval(v))
    from c1600.sim.engine import SimEngine
    from c1600.systems import agua
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        dry, wet, unexpl = [], [], 0.0
        asked = bought = carried = 0.0
        years, dearest = [], (0.0, 0)
        for _ in range(turns):
            tl = e.run_turn()
            unexpl = max(unexpl, abs(tl["flows"]["unexplained"]))
            rec = tl.get("agua")
            if not rec:
                continue
            p = float(tl["market"][W])
            (dry if rec["dry"] else wet).append(p)
            dearest = max(dearest, (p, tl["turn"]))
            a = float((e.town._last_demand or {}).get(W, 0.0))
            asked += a
            bought += a - float((e.market.unmet_demand or {}).get(W, 0.0))
            carried += float(rec["carriers"]["sold"])
            if agua.season_of(tl["turn"]) == config.WATER_RAIN_ROLL_SEASON:
                years.append(rec["year_rain"])
        owners = [x for x in e.agents if any(type(b).__name__ == "Aljibe" for b in getattr(x, "buildings", []))]
        return {"seed": seed, "unexplained_max": round(unexpl, 4),
                "dry_price": round(st.mean(dry), 2) if dry else None, "wet_price": round(st.mean(wet), 2) if wet else None,
                "dearest": [round(dearest[0], 2), dearest[1]],
                "carriers_share": round(carried / bought, 3) if bought else None,
                "unmet_share": round(1.0 - bought / asked, 3) if asked else None,
                "dry_years": sum(1 for y in years if y < config.WATER_DRY_YEAR), "years": len(years),
                "owners": {x.name: (round(x.gold), bool(x.bankrupt)) for x in owners},
                "failed_end": sum(1 for x in e.agents if getattr(x, "bankrupt", False))}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1700,42,7,11,99,123")
    ap.add_argument("--turns", type=int, default=200)
    ap.add_argument("--start", choices=("1586", "1600"), default="1586")
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--set", default="", dest="sets")
    ap.add_argument("--one", type=int, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.one is not None:
        print(json.dumps(one(args.one, args.turns, args.start, args.scenario, args.sets), ensure_ascii=False))
        return
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--one", s, "--turns", str(args.turns),
                               "--start", args.start, "--scenario", args.scenario, "--set", args.sets],
                              stdout=subprocess.PIPE, cwd=ROOT, env=dict(os.environ, PYTHONUTF8="1"))
             for s in args.seeds.split(",")]
    rows = [json.loads(p.communicate()[0].decode("utf-8").strip().splitlines()[-1]) for p in procs]
    print("`python tools/water_probe.py --seeds {} --turns {} --start {} --scenario {}{}`\n".format(
        args.seeds, args.turns, args.start, args.scenario, " --set " + args.sets if args.sets else ""))
    print("| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| {} | {} | {} | {} ({}) | {} | {} | {} of {} | {} | {} | {} |".format(
            r["seed"], r["dry_price"], r["wet_price"], r["dearest"][0], r["dearest"][1], r["carriers_share"],
            r["unmet_share"], r["dry_years"], r["years"],
            ", ".join("{} {}{}".format(n.replace("Aljibe de ", ""), g, " (failed)" if f else "") for n, (g, f) in r["owners"].items()),
            r["failed_end"], r["unexplained_max"]))
    mean = lambda k: st.mean(r[k] for r in rows if r[k] is not None)    # noqa: E731
    print("| **Mean** | {:.2f} | {:.2f} | | {:.3f} | {:.3f} | | | {:.2f} | {:.4f} |".format(
        mean("dry_price"), mean("wet_price"), mean("carriers_share"), mean("unmet_share"), mean("failed_end"),
        mean("unexplained_max")))


if __name__ == "__main__":
    main()
