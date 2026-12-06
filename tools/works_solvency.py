# -*- coding: utf-8 -*-
"""tools/works_solvency.py -- the construction producers over a long run, with the
book of works (obras.py), the 1586 start off and on.

    python tools/works_solvency.py                  # seeds 1700 and 42, 100 turns
    python tools/works_solvency.py --turns 60 --seeds 1700
    python tools/works_solvency.py --old-depot      # as before 2026-12-03: the reserve cut back to regen x 6

For each producer of a construction good: cash at the end, its lowest cash, the turn
it failed (if it did). For the city: what the royal depot spent, the treasury at the
end, works finished and the share of buildings sound; buildings worn (step A); the wall
(muralla.py, step D): the turn the first stretch was cried, stretches built by remate
and por administración, contracts failed, what the treasury paid the builders and spent
on the Crown's own materials.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

PRODUCERS = ("Cantera", "Calera", "Tejar", "Aserradero", "Horno", "Madereros", "Arcillares")


def run(seed: int, turns: int, start: bool) -> dict:
    from c1600.sim import config
    from c1600.sim.engine import SimEngine
    was = config.START_1586_THIRDS
    config.START_1586_THIRDS = start
    try:
        e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
        houses = {p: next((a for a in e.agents if a.name.startswith(p)), None) for p in PRODUCERS}
        low = {p: (a.gold if a else None) for p, a in houses.items()}
        failed = {p: None for p in PRODUCERS}
        depot = worn = wall_paid = wall_materials = 0.0
        first_cried = None
        for _ in range(turns):
            log = e.run_turn()
            wall_paid += float((log.get("muralla") or {}).get("paid_this_turn", 0.0) or 0.0)
            for ev in log["events"]:
                if ev.get("name") == "DEPOT":
                    m = re.search(r"total ([0-9.]+) PoE", ev.get("description", ""))
                    depot += float(m.group(1)) if m else 0.0
                elif ev.get("kind") == "worn":
                    worn += 1
                elif ev.get("name") == "MURALLA_CRIED" and first_cried is None:
                    first_cried = e.turn
                elif ev.get("name") == "MURALLA_MATERIALS":
                    m = re.search(r"por ([0-9.]+) pesos", ev.get("description", ""))
                    wall_materials += float(m.group(1)) if m else 0.0
            for p, a in houses.items():
                if a is None:
                    continue
                low[p] = min(low[p], a.gold)
                if a.bankrupt and failed[p] is None:
                    failed[p] = e.turn
        return {"houses": {p: None if a is None else {"gold": round(a.gold), "low": round(low[p]), "failed": failed[p],
                                                     "fabric": ", ".join("{} {}".format(b.condition, b.material) for b in a.buildings)}
                           for p, a in houses.items()},
                "depot": round(depot), "treasury": round(e.governor.treasury), "works_done": e.obras.done,
                "works_open": len(e.obras.works), "works_abandoned": e.obras.abandoned, "rebuilt_share": log["city"]["rebuilt_share"],
                "bankrupt": sum(1 for a in e.agents if a.bankrupt), "worn": int(worn),
                "wall": dict((log.get("muralla") or {}), paid=round(wall_paid), materials=round(wall_materials), first_cried=first_cried)}
    finally:
        config.START_1586_THIRDS = was


def main(argv: list) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--turns", type=int, default=100)
    ap.add_argument("--seeds", type=int, nargs="+", default=[1700, 42])
    ap.add_argument("--old-depot", action="store_true")
    args = ap.parse_args(argv)
    from c1600.systems import town
    regen = town.Town.regenerate
    if args.old_depot:
        from c1600.sim import config
        def cut_back(self, *a, **k):
            regen(self, *a, **k)
            for g, r in config.TOWN_DEPOT_GOODS.items():
                self.endowment[g] = min(self.endowment.get(g, 0.0), r * config.TOWN_ENDOWMENT_CAP_TURNS)
        town.Town.regenerate = cut_back
    try:
        _report(args)
    finally:
        town.Town.regenerate = regen
    return 0


def _report(args) -> None:
    for start in (False, True):
        for seed in args.seeds:
            r = run(seed, args.turns, start)
            print("\n## seed {}, 1586 start {}, {} turns".format(seed, "ON" if start else "OFF", args.turns))
            print("| Producer | Cash at end | Lowest cash | Failed at turn | Buildings at end |")
            print("|---|---|---|---|---|")
            for p, h in r["houses"].items():
                if h is None:
                    print("| {} | not in this scenario | | | |".format(p))
                else:
                    print("| {} | {} | {} | {} | {} |".format(p, h["gold"], h["low"], h["failed"] or "-", h["fabric"]))
            print("Depot spent {}; treasury {}; works done {}, open {}, abandoned {}; sound share {}; houses failed {}".format(
                r["depot"], r["treasury"], r["works_done"], r["works_open"], r["works_abandoned"], r["rebuilt_share"],
                r["bankrupt"]))
            w = r["wall"]
            print("Worn {}; wall first cried at turn {}; built {} of {} (remate {}, administración {}), under works {}, "
                  "contracts failed {}; paid to builders {}, Crown's materials {}".format(
                      r["worn"], w.get("first_cried") or "-", w.get("built"), w.get("total"), w.get("by_remate"),
                      w.get("by_administracion"), w.get("in_progress"), w.get("failed"), w.get("paid"), w.get("materials")))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
