# -*- coding: utf-8 -*-
"""tools/outlet_probe.py -- where could the houses' idle money go? Rule variants measured side by side
(docs/archive/ECONOMY_REVIEW_2026-12-28.md §6; docs/core/ECONOMY_JOURNAL.md, 2026-12-28).

    python tools/outlet_probe.py                                   # ten variants, seeds 42, 7 and 1700, 150 turns
    python tools/outlet_probe.py --variants base,draw50 --seeds 42 --turns 100
    python tools/outlet_probe.py --label 2026-12-28 --write        # also scriptoutputs/eval_outlets_<label>.md and .json

A probe, not a change: rule-only runs (no model) of the 1586 start of `cartagena_1600`, each in its own process in
golden.clean_room. A variant sets numbers of config.py for its run, or wraps IncomeSteps._owner_draws in memory;
nothing in the game is changed. Measured over turns 51 to the end.

  base          the game as it is (owners draw AGENT_PROFIT_HIGH_FRAC, 0.25, of a house's gain)
  draw50/75     owners draw 0.50 / 0.75 of the gain
  hoard2/5      and each turn 2% / 5% of a house's idle gold goes to its owners (the high purse)
  casa2/5       2% / 5% of the idle gold goes to the great house's household: half to the poor (servants),
                0.3 to the middle, 0.2 to the owners
  casa2_draw50  casa2 with the 0.50 draw
  wage          WORKER_UPKEEP x 1.5
  found         the rule founds sooner: a good dear at 1.2 x base over 4 turns, 6 turns before a trade again

Idle gold is what a house holds above 12 turns of its running costs (obras.running_cost), and above 500.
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

VARIANTS = ["base", "draw50", "draw75", "hoard2", "hoard5", "casa2", "casa5", "casa2_draw50", "wage", "found"]


def one(variant: str, seed: int, turns: int) -> dict:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import golden
    from c1600.sim import config, ledger
    config.START_1586_THIRDS = True
    V = {
        "base": {}, "draw50": {"AGENT_PROFIT_HIGH_FRAC": 0.50}, "draw75": {"AGENT_PROFIT_HIGH_FRAC": 0.75},
        "found": {"RULE_FOUND_PRICE_MULT": 1.2, "RULE_FOUND_TURNS": 4, "RULE_FOUND_COOLDOWN": 6},
        "wage": {"WORKER_UPKEEP": config.WORKER_UPKEEP * 1.5},
        "hoard2": {}, "hoard5": {}, "casa2": {}, "casa5": {}, "casa2_draw50": {"AGENT_PROFIT_HIGH_FRAC": 0.50},
    }
    for k, v in V[variant].items():
        assert hasattr(config, k), k
        setattr(config, k, v)
    from c1600.sim import income_steps
    from c1600.systems import obras
    rate = {"hoard2": 0.02, "hoard5": 0.05, "casa2": 0.02, "casa5": 0.05, "casa2_draw50": 0.02}.get(variant, 0.0)
    split = {"poor": 0.5, "middle": 0.3, "high": 0.2} if variant.startswith("casa") else {"high": 1.0}
    paid = [0.0]
    if rate:
        _orig = income_steps.IncomeSteps._owner_draws

        def _draws(self, solvent_agents, gold_at_start):
            _orig(self, solvent_agents, gold_at_start)
            for a in solvent_agents:
                keep = max(obras.running_cost(a) * 12, 500.0)
                extra = (a.gold - keep) * rate
                if extra > 0:
                    a.gold -= extra
                    paid[0] += extra
                    for c, s in split.items():
                        ledger.household(c, extra * s, "the great house's household")
        income_steps.IncomeSteps._owner_draws = _draws
    from c1600.sim.engine import SimEngine
    A = lambda xs: round(st.mean(xs), 3) if xs else None            # noqa: E731
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
        S = {k: [] for k in ("happy", "hp", "hm", "hh", "net", "imports", "exports", "inc", "incp", "incm", "inch", "spent", "trade", "tax", "emp", "wages",
                             "poor_cloth", "poor_food", "poor_drink", "high_fine", "high_drink", "high_goodfood", "high_cloth", "basic", "merch_gain")}
        unexpl = 0.0; money0 = None; f100 = None
        for t in range(turns):
            log = e.run_turn(); tw = log["town"]; fl = log["flows"]
            if money0 is None: money0 = fl["money_stock"]
            unexpl = max(unexpl, abs(fl["unexplained"]))
            if t + 1 == 100: f100 = sum(1 for a in log["agents"] if a.get("bankrupt"))
            if t + 1 <= 50: continue
            nm = tw.get("needs_met") or {}
            S["happy"].append(tw["happiness"]); S["hp"].append(tw["strata_happiness"]["poor"]); S["hm"].append(tw["strata_happiness"]["middle"]); S["hh"].append(tw["strata_happiness"]["high"])
            S["net"].append(fl["net_outside"]); out = fl["outside"]
            S["imports"].append(-sum(v for k, v in out.items() if "imports" in k)); S["exports"].append(sum(v for k, v in out.items() if "exports" in k or "retornos" in k))
            si = tw["strata_income"]; S["inc"].append(sum(si.values())); S["incp"].append(si["poor"]); S["incm"].append(si["middle"]); S["inch"].append(si["high"])
            S["spent"].append(sum(tw["strata_spent"].values())); S["trade"].append(sum(x["qty"] * x["price"] for x in log["trades"])); S["tax"].append(tw.get("tax_this_turn") or 0)
            S["emp"].append(sum(a.get("workers", 0) for a in log["agents"])); S["wages"].append(sum(v for k, v in fl["households"].items() if k.endswith(":wages")))
            S["poor_cloth"].append(nm.get("poor", {}).get("simple_clothing")); S["poor_food"].append(nm.get("poor", {}).get("basic_food")); S["poor_drink"].append(nm.get("poor", {}).get("drink"))
            hi = nm.get("high", {}); S["high_fine"].append(hi.get("fine_goods")); S["high_drink"].append(hi.get("fine_drink")); S["high_goodfood"].append(hi.get("good_food")); S["high_cloth"].append(hi.get("fine_clothing"))
            S["basic"].append(tw.get("basic_met"))
        live = [a for a in log["agents"]]
        hg = sum(a["gold"] for a in live if not a.get("bankrupt")); mg = sum(a["gold"] for a in live if a.get("agent_type") == "merchant")
        r = {"variant": variant, "seed": seed, "turns": turns, "unexpl": round(unexpl, 3), "money0": round(money0), "money": round(fl["money_stock"]), "houses_share": round(hg / fl["money_stock"], 3),
             "houses_gold": round(hg), "merch_gold": round(mg), "hh_gold": {k: round(v) for k, v in tw["strata_gold"].items()}, "treasury": round(log["governor"]["treasury"]),
             "pop": tw["population"], "failed100": f100, "failed": sum(1 for a in live if a.get("bankrupt")), "buildings": sum(a.get("n_buildings", 0) for a in live),
             "wall": log["muralla"]["built"], "shops": log["tiendas"]["shops"], "levy_paid_a_turn": round(paid[0] / turns), "tax_rate": log["governor"]["tax_rate"]}
        r.update({k: A([x for x in v if x is not None]) for k, v in S.items()})
    return r


ROWS = [("Money in the city at the end", "money", "{:.0f}"), ("Houses' share of the money", "houses_share", "{:.2f}"),
        ("Net money from outside, a turn", "net", "{:.0f}"), ("Imports, a turn", "imports", "{:.0f}"),
        ("Household income, a turn", "inc", "{:.0f}"), ("... poor", "incp", "{:.0f}"), ("... middle", "incm", "{:.0f}"), ("... high", "inch", "{:.0f}"),
        ("Trade value, a turn", "trade", "{:.0f}"), ("Hands employed", "emp", "{:.0f}"),
        ("Contentment, town", "happy", "{:.3f}"), ("... poor", "hp", "{:.3f}"), ("... middle", "hm", "{:.3f}"), ("... high", "hh", "{:.3f}"),
        ("Poor: basic food met", "poor_food", "{:.2f}"), ("Poor: simple clothing met", "poor_cloth", "{:.2f}"), ("Poor: drink met", "poor_drink", "{:.2f}"),
        ("High: good food met", "high_goodfood", "{:.2f}"), ("High: fine clothing met", "high_cloth", "{:.2f}"),
        ("High: fine drink met", "high_drink", "{:.2f}"), ("High: fine goods met", "high_fine", "{:.2f}"),
        ("Houses failed at turn 100", "failed100", "{:.2f}"), ("Houses failed at the end", "failed", "{:.2f}"),
        ("The town at the end", "pop", "{:.0f}"), ("Buildings at the end", "buildings", "{:.0f}"), ("Merchants' gold", "merch_gold", "{:.0f}"),
        ("Treasury", "treasury", "{:.0f}"), ("Paid from idle gold, a turn", "levy_paid_a_turn", "{:.0f}"), ("Unexplained money, worst turn", "unexpl", "{:.2f}")]


def table(rows: list, a) -> str:
    by = {v: [r for r in rows if r["variant"] == v] for v in a.variants}
    L = ["# Outlets for the houses' idle money: {}".format(a.label or a.commit), "",
         "commit `{}` · scenario `cartagena_1600`, 1586 start, {} turns, seeds {}, mean of the seeds, turns 51 on · `python tools/outlet_probe.py`".format(
             a.commit, a.turns, a.seeds), "", "| Measure | " + " | ".join(a.variants) + " |", "|---|" + "---|" * len(a.variants)]
    for name, k, fmt in ROWS:
        L.append("| {} | ".format(name) + " | ".join(fmt.format(st.mean(r[k] for r in by[v] if r[k] is not None)) for v in a.variants) + " |")
    for c in ("poor", "middle", "high"):
        L.append("| Purse at the end, {} | ".format(c) + " | ".join("{:.0f}".format(st.mean(r["hh_gold"][c] for r in by[v])) for v in a.variants) + " |")
    L += ["", "**Houses failed at the end, each seed:** " + "; ".join("{}: {}".format(v, " / ".join(str(r["failed"]) for r in by[v])) for v in a.variants), ""]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default=",".join(VARIANTS))
    ap.add_argument("--seeds", default="42,7,1700")
    ap.add_argument("--turns", type=int, default=150)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--label", default="")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--one", nargs=2, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.one:
        print(json.dumps(one(a.one[0], int(a.one[1]), a.turns)))
        return
    a.variants = a.variants.split(",")
    a.commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "?"
    todo = [(v, s) for v in a.variants for s in a.seeds.split(",")]
    rows, running = [], []
    while todo or running:
        while todo and len(running) < a.jobs:
            v, s = todo.pop(0)
            running.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "--turns", str(a.turns), "--one", v, s],
                                            stdout=subprocess.PIPE, text=True))
        p = running.pop(0)
        rows.append(json.loads(p.communicate()[0].strip().splitlines()[-1]))
    md = table(rows, a)
    sys.stdout.buffer.write((md + "\n").encode("utf-8", "replace"))
    if a.write:
        out = os.path.join(ROOT, "scriptoutputs", "eval_outlets_{}.md".format(a.label or a.commit))
        with open(out, "w", encoding="utf-8") as f:
            f.write(md)
        with open(out[:-3] + ".json", "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1)
        print("written:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
