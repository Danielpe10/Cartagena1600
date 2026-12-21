# -*- coding: utf-8 -*-
"""tools/staples_probe.py -- the city's food over rule-only runs, with substitution and the staple
works' output a hand as they are, or as they were (docs/archive/ECONOMY_REVIEW_2026-12-09.md).

    python tools/staples_probe.py                            # six seeds, 100 turns, 1586 start, as configured
    python tools/staples_probe.py --old                      # as before 2026-12-09: no substitution, 1.0 a hand
    python tools/staples_probe.py --staple 2.0               # the five staple works at 2.0 a hand
    python tools/staples_probe.py --baker 3.5 --turns 100    # the one baker asks 3.5x the base price of bread
    python tools/staples_probe.py --seeds 1700 --turns 200 --start 1600
    python tools/staples_probe.py --baker 3.5 --found 10     # ...and at turn 10 the richest house founds a second bakery by licence

For each seed: population at the end, contentment on average, houses failed, the houses' cash, the
baker's cash (Panadería La Hogaza), the share of each staple's basket the classes got, and the
staples' prices at the end. Then the means. With --found, the richest house that runs buildings and bakes no
bread gives the Governor what his favour asks (GIFT) and orders FOUND panadería (ruling E38), both from its own
cash and through the gates every house passes; the row then names it, the turn its bakery came into service and
the bread it baked. Each seed runs in its own process (the config is
module-wide); free, no model.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics as st
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

STAPLES = ("grain", "flour", "bread", "fresh_fish", "salted_fish")


def one(seed: int, turns: int, start: str, old: bool, staple: float, baker: float, found: int = 0) -> dict:
    from c1600.sim import config
    config.START_1586_THIRDS = start == "1586"
    if old:
        config.STAPLE_LABOUR_MULT = {}           # (the substitution chain it also turned off is gone since N6)
    if staple > 0:
        config.STAPLE_LABOUR_MULT = {g: staple for g in STAPLES}
    from c1600.sim.engine import SimEngine
    from c1600.sim.resources import BASE_PRICES
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import golden                                    # clean_room: no agent cast, decisions not written to logs/
    with golden.clean_room():
        return _run(seed, turns, baker, SimEngine, BASE_PRICES, found)


def _found(e) -> dict:
    """The richest live house with buildings and no bakery gives for the Governor's favour and founds one."""
    from c1600.orders import agent_actions as aa
    from c1600.systems import politics
    houses = [a for a in e.agents if not getattr(a, "bankrupt", False) and isinstance(getattr(a, "licenses", None), set)
              and getattr(a, "buildings", None) and "Hogaza" not in a.name
              and not any(getattr(getattr(b, "chain", None), "finished", None) == "bread" and b.building_type == "workshop" for b in a.buildings)]
    if not houses:
        return {"by": None, "why": "no house"}
    a = max(houses, key=lambda x: x.gold)
    need = float(politics._cfg("GOV_RULE_FAVOUR_LICENCE")) - e.politics.favour(a.name, e.turn)
    gift = aa.apply(e, a.name, "GIFT El Gobernador {:.0f}".format(need + 1), e.turn) if need > 0 else (True, "")
    ok, msg = aa.apply(e, a.name, "FOUND panadería", e.turn)
    return {"by": a.name, "ok": ok, "why": "" if ok else (msg if gift[0] else gift[1]),
            "_bakery": e.obras.pending_new(a)[0]["_building"] if ok else None, "_house": a}


def _run(seed: int, turns: int, baker: float, SimEngine, BASE_PRICES, found: int = 0) -> dict:
    e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
    bake = next((a for a in e.agents if "Hogaza" in a.name), None)
    happy, want, got = [], {g: 0.0 for g in STAPLES}, {g: 0.0 for g in STAPLES}
    entry, baked = None, 0.0
    for _ in range(turns):
        if found > 0 and entry is None and e.turn >= found:
            entry = _found(e)
        if baker > 0 and bake is not None:
            for b in bake.buildings:
                if "bread" in (getattr(b, "ask_prices", None) or {}):
                    b.player_price_targets["bread"] = BASE_PRICES["bread"] * baker
        log = e.run_turn()
        tw = log["town"]
        if entry and entry.get("_bakery") is not None and entry["_bakery"] in entry["_house"].buildings:
            entry.setdefault("serving_from", e.turn)
            baked += float(entry["_bakery"].production_this_turn.get("bread", 0.0))
        happy.append(tw["happiness"])
        for s in tw["strata_demand"]:
            for g in STAPLES:
                want[g] += tw["strata_demand"][s].get(g, 0.0)
                got[g] += tw["strata_filled"][s].get(g, 0.0)
    extra = {} if entry is None else {"entrant": {k: v for k, v in entry.items() if not k.startswith("_")} | (
        {"baked": round(baked), "cash": round(entry["_house"].gold), "bankrupt": bool(entry["_house"].bankrupt)} if entry.get("ok") else {})}
    return extra | {"seed": seed, "pop": tw["population"], "contentment": round(sum(happy) / len(happy), 3),
            "failed": sum(1 for a in e.agents if getattr(a, "bankrupt", False)),
            "houses_cash": round(sum(a.gold for a in e.agents)),
            "baker": round(bake.gold) if bake is not None else None,
            "basket": {g: round(got[g] / want[g], 2) for g in STAPLES if want[g] > 0},
            "price": {g: round(log["market"][g], 2) for g in STAPLES}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1700,42,7,11,99,123")
    ap.add_argument("--turns", type=int, default=100)
    ap.add_argument("--start", choices=("1586", "1600"), default="1586")
    ap.add_argument("--old", action="store_true", help="no substitution, 1.0 a hand (before 2026-12-09)")
    ap.add_argument("--staple", type=float, default=0.0, help="output a hand for the five staple works")
    ap.add_argument("--baker", type=float, default=0.0, help="the baker asks this multiple of base for bread")
    ap.add_argument("--found", type=int, default=0, help="at this turn the richest house founds a second bakery by licence (E38)")
    ap.add_argument("--one", type=int, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.one is not None:
        print(json.dumps(one(a.one, a.turns, a.start, a.old, a.staple, a.baker, a.found)))
        return
    args = [sys.executable, os.path.abspath(__file__), "--turns", str(a.turns), "--start", a.start,
            "--staple", str(a.staple), "--baker", str(a.baker), "--found", str(a.found)] + (["--old"] if a.old else [])
    procs = [subprocess.Popen(args + ["--one", s], stdout=subprocess.PIPE, text=True)
             for s in a.seeds.split(",")]
    rows = [json.loads(p.communicate()[0].strip().splitlines()[-1]) for p in procs]
    for r in rows:
        print(json.dumps(r))
    m = lambda k: st.mean(r[k] for r in rows)                                    # noqa: E731
    print("mean: pop {:.0f}  contentment {:.3f}  failed {:.2f}  houses' cash {:.0f}  baker {:.0f}".format(
        m("pop"), m("contentment"), m("failed"), m("houses_cash"), m("baker")))
    print("      basket got " + "  ".join("{} {:.2f}".format(g, st.mean(r["basket"][g] for r in rows)) for g in STAPLES))
    print("      price      " + "  ".join("{} {:.2f}".format(g, st.mean(r["price"][g] for r in rows)) for g in STAPLES))


if __name__ == "__main__":
    main()
