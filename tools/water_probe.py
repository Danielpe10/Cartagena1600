# -*- coding: utf-8 -*-
"""tools/water_probe.py -- water's own figures over several seeds (agua.py; plan step 2, E43).

    python tools/water_probe.py                                   # six seeds, 200 turns, 1586 start, cartagena_1600
    python tools/water_probe.py --seeds 1700,42 --turns 100 --start 1600
    python tools/water_probe.py --set ALJIBE_ROSTER_SIZE=6        # a switch of config.py set for the runs
    python tools/water_probe.py --pin-rain --set AGUADA_ON=False   # the year's rain drawn from (seed, turn): compare on and off

Rule-only runs, each seed in its own process, in golden.clean_room. For each seed: water's mean price in the
dry and the wet season and its dearest turn; of the water the town bought, the share the water-carriers sold;
the share of what the town asked that it did not get; the dry years (rain under config.WATER_DRY_YEAR of usual); the cistern
houses' cash at the end and whether they failed; unexplained money, worst turn. The fleet's water (aguada, E61), in a
second table: the sailings, the share of the water it wanted that it took, the carriers' share of what it took, its
mean price and pesos a sailing, and the town's unmet share on the sailing turns. The carriers' share in the first
table is of the town's water only. With --pin-rain the year's rain is drawn from (seed, turn), not from the world's
stream (whose draw is still taken), so runs that differ by a switch get the same rains (QA 2026-12-18, F7). Its dry
season's unmet share is in the second table.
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


def pin_rain_of(seed: int) -> None:
    """Draw the year's rain from (seed, turn), not from the world's stream (whose draw is still taken), for this
    process: runs that differ by a switch then get the same rains (QA 2026-12-18, F7). Also used by failure_probe."""
    import random
    from c1600.sim import config
    from c1600.systems import agua
    _step = agua.WaterBook.step

    def step(self, sim, turn):
        _step(self, sim, turn)
        if agua.on(sim) and agua.season_of(turn) == int(config.WATER_RAIN_ROLL_SEASON):
            g = random.Random(seed * 100003 + int(turn)).gauss(float(config.WATER_YEAR_RAIN_MEAN), float(config.WATER_YEAR_RAIN_STD))
            self.year_rain = round(min(float(config.WATER_YEAR_RAIN_MAX), max(float(config.WATER_YEAR_RAIN_MIN), g)), 3)
            for c in agua.cisterns(sim):
                c.year_rain = self.year_rain
    agua.WaterBook.step = step


def one(seed: int, turns: int, start: str, scenario: str, sets: str = "", pin_rain: bool = False) -> dict:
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
    if pin_rain:
        pin_rain_of(seed)
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        dry, wet, unexpl = [], [], 0.0
        asked = bought = carried = 0.0
        years, dearest = [], (0.0, 0)
        sail = {"n": 0, "want": 0.0, "took": 0.0, "paid": 0.0, "carriers": 0.0, "asked": 0.0, "unmet": 0.0}
        dry_asked = dry_unmet = 0.0
        for _ in range(turns):
            sails = agua.fleet_sails_after(e)            # before the turn: the fleet's last turn in port (E61)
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
            if rec["dry"]:
                dry_asked += a
                dry_unmet += float((e.market.unmet_demand or {}).get(W, 0.0))
            bought += a - float((e.market.unmet_demand or {}).get(W, 0.0))
            ag = rec.get("aguada")
            fleet_carried = float((ag or {}).get("from", {}).get(agua.CARRIERS, 0.0))
            carried += float(rec["carriers"]["sold"])       # the town's: the fleet's is not booked there
            if sails:
                sail["n"] += 1
                sail["want"] += float((ag or {}).get("wanted", agua.aguada_wanted()))
                sail["took"] += float((ag or {}).get("took", 0.0))
                sail["paid"] += float((ag or {}).get("paid", 0.0))
                sail["carriers"] += fleet_carried
                sail["asked"] += a
                sail["unmet"] += float((e.market.unmet_demand or {}).get(W, 0.0))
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
                "failed_end": sum(1 for x in e.agents if getattr(x, "bankrupt", False)),
                "sailings": sail["n"],
                "fleet_took_share": round(sail["took"] / sail["want"], 3) if sail["want"] else None,
                "fleet_carriers_share": round(sail["carriers"] / sail["took"], 3) if sail["took"] else None,
                "fleet_price": round(sail["paid"] / sail["took"], 2) if sail["took"] else None,
                "fleet_paid_per_sailing": round(sail["paid"] / sail["n"], 1) if sail["n"] else None,
                "unmet_on_sailing": round(sail["unmet"] / sail["asked"], 3) if sail["asked"] else None,
                "unmet_dry": round(dry_unmet / dry_asked, 4) if dry_asked else None}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1700,42,7,11,99,123")
    ap.add_argument("--turns", type=int, default=200)
    ap.add_argument("--start", choices=("1586", "1600"), default="1586")
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--set", default="", dest="sets")
    ap.add_argument("--pin-rain", action="store_true", dest="pin_rain")
    ap.add_argument("--one", type=int, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.one is not None:
        print(json.dumps(one(args.one, args.turns, args.start, args.scenario, args.sets, args.pin_rain), ensure_ascii=False))
        return
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--one", s, "--turns", str(args.turns),
                               "--start", args.start, "--scenario", args.scenario, "--set", args.sets]
                              + (["--pin-rain"] if args.pin_rain else []),
                              stdout=subprocess.PIPE, cwd=ROOT, env=dict(os.environ, PYTHONUTF8="1"))
             for s in args.seeds.split(",")]
    rows = [json.loads(p.communicate()[0].decode("utf-8").strip().splitlines()[-1]) for p in procs]
    print("`python tools/water_probe.py --seeds {} --turns {} --start {} --scenario {}{}{}`\n".format(
        args.seeds, args.turns, args.start, args.scenario, " --set " + args.sets if args.sets else "",
        " --pin-rain" if args.pin_rain else ""))
    print("| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| {} | {} | {} | {} ({}) | {} | {} | {} of {} | {} | {} | {} |".format(
            r["seed"], r["dry_price"], r["wet_price"], r["dearest"][0], r["dearest"][1], r["carriers_share"],
            r["unmet_share"], r["dry_years"], r["years"],
            ", ".join("{} {}{}".format(n.replace("Aljibe de ", ""), g, " (failed)" if f else "") for n, (g, f) in r["owners"].items()),
            r["failed_end"], r["unexplained_max"]))
    mean = lambda k: st.mean(r[k] for r in rows if r[k] is not None)    # noqa: E731
    mean0 = lambda k: st.mean([r[k] for r in rows if r[k] is not None] or [0.0])    # noqa: E731
    print("| **Mean** | {:.2f} | {:.2f} | | {:.3f} | {:.3f} | | | {:.2f} | {:.4f} |".format(
        mean("dry_price"), mean("wet_price"), mean("carriers_share"), mean("unmet_share"), mean("failed_end"),
        mean("unexplained_max")))
    print("\n| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns | Town's unmet, dry season |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| {} | {} | {} | {} | {} | {} | {} | {} |".format(r["seed"], r["sailings"], r["fleet_took_share"],
              r["fleet_carriers_share"], r["fleet_price"], r["fleet_paid_per_sailing"], r["unmet_on_sailing"], r["unmet_dry"]))
    print("| **Mean** | | {:.3f} | {:.3f} | {:.2f} | {:.1f} | {:.3f} | {:.4f} |".format(
        mean0("fleet_took_share"), mean0("fleet_carriers_share"), mean0("fleet_price"), mean0("fleet_paid_per_sailing"),
        mean("unmet_on_sailing"), mean("unmet_dry")))


if __name__ == "__main__":
    main()
