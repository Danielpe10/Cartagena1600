"""What switching skills on does to the whole city, rules only (no model, free).

  python tools/skill_effect.py --seeds 1700,7,42,99 --turns 40

Runs each seed twice, skills off and on, and writes one table to scriptoutputs/skill_effect_*.md.
"""
from __future__ import annotations

import argparse, contextlib, io, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from c1600.sim import config                                         # noqa: E402
from c1600.sim.engine import SimEngine                          # noqa: E402
from c1600.sim.resources import BASE_PRICES                     # noqa: E402

KINDS = ("farm", "mill", "workshop")


def one(seed: int, turns: int, on: bool) -> dict:
    config.SKILLS_ENABLED = on
    sim = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
    made = {k: 0.0 for k in KINDS}
    wages = 0.0
    tl = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for _ in range(turns):
            tl = sim.run_turn()
            for a in sim.agents:
                for b in getattr(a, "buildings", None) or []:
                    k = str(getattr(b, "building_type", ""))
                    if k in KINDS:
                        made[k] += sum(float(v or 0) for v in (getattr(b, "production_this_turn", None) or {}).values())
                        if not getattr(a, "bankrupt", False):
                            wages += b.workers * config.WORKER_UPKEEP * b.skill_wage_mult()
    live = [a for a in sim.agents if not getattr(a, "bankrupt", False)]
    skill, hands = {k: 0.0 for k in KINDS}, {k: 0 for k in KINDS}
    for a in live:
        for b in getattr(a, "buildings", None) or []:
            k = str(getattr(b, "building_type", ""))
            if k in KINDS and b.workers > 0:
                skill[k] += b.skill * b.workers
                hands[k] += b.workers
    mk = tl.get("market") or {}
    idx = [float(mk[g]) / BASE_PRICES[g] for g in mk if g in BASE_PRICES and isinstance(mk[g], (int, float)) and BASE_PRICES[g] > 0]
    town = tl.get("town") or {}
    return {"made_farm": made["farm"], "made_mill": made["mill"], "made_workshop": made["workshop"],
            "hands": sum(hands.values()), "wages_per_turn": wages / max(1, turns),
            "failed": sum(1 for a in sim.agents if getattr(a, "bankrupt", False)),
            "firm_cash": sum(float(a.gold) for a in live), "money": float(sim.money_stock()),
            "treasury": float(sim.governor.treasury), "contentment": 100.0 * float(town.get("happiness", 0) or 0),
            "price_index": 100.0 * sum(idx) / max(1, len(idx)),
            "unexplained": max(abs(float((t.get("flows") or {}).get("unexplained", 0) or 0)) for t in sim.log),
            **{"skill_" + k: (skill[k] / hands[k] if hands[k] else 0.0) for k in KINDS}}


ROWS = [("made_farm", "Farm output, whole run"), ("made_mill", "Mill output, whole run"), ("made_workshop", "Workshop output, whole run"),
        ("hands", "Hands employed at the end"), ("wages_per_turn", "Wage bill per turn"), ("failed", "Failed houses"),
        ("firm_cash", "Cash of the living houses"), ("money", "All money in the city"), ("treasury", "Treasury"),
        ("contentment", "Contentment"), ("price_index", "Prices against base (100 = base)"),
        ("skill_farm", "Skill at the end: farms"), ("skill_mill", "Skill at the end: mills"), ("skill_workshop", "Skill at the end: workshops"),
        ("unexplained", "Largest unexplained money in a turn")]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default="1700,7,42,99")
    ap.add_argument("--turns", type=int, default=40)
    ap.add_argument("--new-hand", type=float, default=None, help="try another level for a newly hired hand (config.SKILL_NEW_HAND)")
    args = ap.parse_args()
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    was = config.SKILLS_ENABLED
    if args.new_hand is not None:
        config.SKILL_NEW_HAND = args.new_hand
    off, on = [], []
    for s in seeds:
        print("seed {} ...".format(s), flush=True)
        off.append(one(s, args.turns, False))
        on.append(one(s, args.turns, True))
    config.SKILLS_ENABLED = was
    mean = lambda rs, k: sum(r[k] for r in rs) / len(rs)
    L = ["# Skills off against on — rules only, seeds {}, {} turns".format(args.seeds, args.turns), "",
         "Settings: start {}, new hand {}, output {:+.0%} and wage {:+.0%} per level, learning per turn {}.".format(
             config.SKILL_START, config.SKILL_NEW_HAND, config.SKILL_OUTPUT_PER_LEVEL, config.SKILL_WAGE_PER_LEVEL, config.SKILL_LEARN), "",
         "| Mean over seeds | Off | On | Change | Seeds where it rose |", "|---|---|---|---|---|"]
    for k, label in ROWS:
        a, b = mean(off, k), mean(on, k)
        ch = "-" if abs(a) < 1e-9 else "{:+.1f}%".format(100.0 * (b - a) / abs(a))
        L.append("| {} | {:,.1f} | {:,.1f} | {} | {} of {} |".format(label, a, b, ch, sum(1 for x, y in zip(off, on) if y[k] > x[k]), len(seeds)))
    md = "\n".join(L) + "\n"
    out = os.path.join(ROOT, "scriptoutputs")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "skill_effect_{}.md".format(time.strftime("%Y%m%d_%H%M%S")))
    with open(path, "w", encoding="utf-8") as f:
        f.write(md)
    print("\n" + md + "\nsaved: " + path)


if __name__ == "__main__":
    main()
