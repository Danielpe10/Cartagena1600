# -*- coding: utf-8 -*-
"""tools/censo_probe.py -- the convent's own figures over several seeds (censos.py; plan step 4, E41, E52).

    python tools/censo_probe.py                                   # six seeds, 200 turns, 1586 start, cartagena_1600
    python tools/censo_probe.py --set CENSOS_ON=False             # the same seeds with censos off
    python tools/censo_probe.py --seeds 1700,42 --turns 100 --start 1600

Rule-only runs, each seed in its own process, in golden.clean_room. For each seed: censos taken and redeemed;
buildings seized (for interest unpaid, for a quiebra), sold at a remate, still in the convent's hands at the end;
the interest paid in all; the fund and what is lent out at the end; houses failed (bankrupt) and houses left with no
building of their own (a house whose only building was seized is not bankrupt, but it no longer makes anything);
houses that bought at a remate; unexplained money, worst turn.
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


def one(seed: int, turns: int, start: str, scenario: str, sets: str = "") -> dict:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import golden
    from c1600.sim import config
    config.START_1586_THIRDS = start == "1586"
    for kv in [x for x in sets.split(",") if x]:
        k, v = kv.split("=", 1)
        assert hasattr(config, k), k
        setattr(config, k, ast.literal_eval(v))
    from c1600.houses.casa import Casa
    from c1600.sim.engine import SimEngine
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        had = {a.name for a in e.agents if isinstance(a, Casa) and a.buildings}
        unexpl, kinds, interest, why, buyers = 0.0, {}, 0.0, {"rezago": 0, "quiebra": 0}, set()
        for _ in range(turns):
            tl = e.run_turn()
            unexpl = max(unexpl, abs(tl["flows"]["unexplained"]))
            for ev in tl["events"]:
                if ev.get("name") == "CENSO":
                    kinds[ev["kind"]] = kinds.get(ev["kind"], 0) + 1
                    if ev["kind"] == "censo_embargo":
                        why[ev["why"]] += 1
                    if ev["kind"] == "remate_vendido":
                        buyers.add(ev["house"])
            rec = tl.get("censos")
            if rec:
                interest += rec["turn"]["interest"]
        cb = getattr(e, "censos", None)
        snap = cb.snapshot(e.turn) if cb is not None else None
        casas = [a for a in e.agents if isinstance(a, Casa) and a.name in had]
        return {"seed": seed, "unexplained_max": round(unexpl, 4),
                "taken": kinds.get("censo", 0), "redeemed": kinds.get("redimido", 0),
                "seized_arrears": why["rezago"], "seized_quiebra": why["quiebra"],
                "sold": kinds.get("remate_vendido", 0),
                "held_end": sum(1 for r in (cb.remates.values() if cb else []) if r["status"] != "sold"),
                "interest": round(interest, 1),
                "fund_end": round(snap["fund"], 1) if snap else None, "lent_end": round(snap["lent_out"], 1) if snap else None,
                "open_end": snap["open"] if snap else 0,
                "failed_end": sum(1 for a in e.agents if getattr(a, "bankrupt", False)),
                "emptied": sorted(a.name for a in casas if not a.buildings and not a.bankrupt),
                "failed_or_emptied": sum(1 for a in casas if a.bankrupt or not a.buildings)
                + sum(1 for a in e.agents if getattr(a, "bankrupt", False) and a not in casas),
                "buyers": len(buyers)}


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
    print("`python tools/censo_probe.py --seeds {} --turns {} --start {} --scenario {}{}`\n".format(
        args.seeds, args.turns, args.start, args.scenario, " --set " + args.sets if args.sets else ""))
    print("| Seed | Censos taken | Redeemed | Seized: unpaid / quiebra | Sold at remate | Held at the end | Interest paid | "
          "Fund / lent out at the end | Houses failed | Left with no building | Failed or left with none | Unexplained |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| {} | {} | {} | {} / {} | {} | {} | {} | {} / {} | {} | {} | {} | {} |".format(
            r["seed"], r["taken"], r["redeemed"], r["seized_arrears"], r["seized_quiebra"], r["sold"], r["held_end"],
            r["interest"], r["fund_end"], r["lent_end"], r["failed_end"], ", ".join(r["emptied"]) or "-",
            r["failed_or_emptied"], r["unexplained_max"]))
    mean = lambda k: st.mean(r[k] for r in rows if r[k] is not None)    # noqa: E731
    print("| **Mean** | {:.1f} | {:.1f} | {:.1f} / {:.1f} | {:.1f} | {:.1f} | {:.0f} | | {:.2f} | {:.2f} | {:.2f} | {:.4f} |".format(
        mean("taken"), mean("redeemed"), mean("seized_arrears"), mean("seized_quiebra"), mean("sold"), mean("held_end"),
        mean("interest"), mean("failed_end"), st.mean(len(r["emptied"]) for r in rows), mean("failed_or_emptied"),
        mean("unexplained_max")))


if __name__ == "__main__":
    main()
