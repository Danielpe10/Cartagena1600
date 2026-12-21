"""Needs, step N1 (docs/core/NEEDS_DESIGN.md): today's demand read as needs.

  python tools/needs_calibrate.py            the tables config.NEEDS_AMOUNT and NEEDS_MIX are calibrated on
  python tools/needs_calibrate.py --runs     six seeds x 200 turns: what the needs ask against
                                             what today's demand asks, turn by turn

The first reads what each class asks for today at base prices (a new 1586-start city, no prices
applied) as needs, with needs.today_as_needs. The second runs today's economy unchanged and, each
turn, values today's demand at base prices and compares it with needs.asked at that turn's prices.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from c1600.sim import config                       # noqa: E402
from c1600.sim.engine import SimEngine             # noqa: E402
from c1600.systems import needs                    # noqa: E402
from c1600.sim.resources import BASE_PRICES        # noqa: E402

SEEDS = (1700, 42, 7, 11, 99, 123)


def at_base(seed=1700):
    e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
    for c in e.town.strata_gold:                   # no purse, so no boost on any good
        e.town.strata_gold[c] = 0.0
    return e, needs.today_as_needs(e.town, e.town.consumer_demand(market=None))


def table():
    _e, today = at_base()
    print("NEEDS_AMOUNT: dict = {")
    for c in needs.CLASSES:
        row = {n: round(today[c].get(n, 0.0), 1) for n in config.NEEDS if today[c].get(n, 0.0) > 0}
        print('    "{}": {},'.format(c, row).replace("'", '"'))
    print("}")
    print("NEEDS_MIX: dict = {")
    parts = _e.town.class_parts(_e.town._last_demand)
    allowed = _e.town.allowed_goods
    for c in needs.CLASSES:
        print('    "{}": {{'.format(c))
        mine = {n: needs.goods_of(n, allowed) for n in needs.needs_of(c)}
        for n, goods in mine.items():
            v = {g: parts[c].get(g, 0.0) * BASE_PRICES[g] / sum(1 for m in mine.values() if g in m) for g in goods}
            tot = sum(v.values())
            print('        "{}": {},'.format(n, {g: round(x / tot, 3) for g, x in v.items()} if tot else {}).replace("'", '"'))
        print("    },")
    print("}")
    for c in needs.CLASSES:
        tot = sum(today[c].values())
        print("{:7s} total {:8.1f}  no need: {:6.1f}  shares: {}".format(
            c, tot, today[c].get("(none)", 0.0),
            ", ".join("{} {:.0%}".format(n, v / tot) for n, v in today[c].items())))


def runs(turns):
    sums = {}
    for seed in SEEDS:
        e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
        for _ in range(turns):
            e.run_turn()
            today = needs.today_as_needs(e.town, e.town._last_demand)
            ask = needs.asked(e.town, e.market)        # end-of-turn prices, no events' demand_mult (QA, findings 2 and 7)
            for c in needs.CLASSES:
                for n in set(today[c]) | set(ask[c]):
                    s = sums.setdefault((c, n), [0.0, 0.0])
                    s[0] += today[c].get(n, 0.0)
                    s[1] += ask[c].get(n, 0.0)
        print("seed {} done".format(seed), file=sys.stderr)
    print("| Class | Need | Today asks | The needs ask | Needs / today |")
    print("|---|---|---|---|---|")
    k = len(SEEDS) * turns
    tot = [0.0, 0.0]
    left = 0.0
    for c in needs.CLASSES:
        for n in list(config.NEEDS) + ["(none)"]:
            if (c, n) not in sums:
                continue
            a, b = sums[(c, n)]
            if n == "(none)":
                left += a
            else:
                tot[0] += a
                tot[1] += b
            print("| {} | {} | {:.1f} | {:.1f} | {} |".format(c, n, a / k, b / k, "{:.2f}".format(b / a) if a else "-"))
    print("| all | all needs | {:.1f} | {:.1f} | {:.3f} |".format(tot[0] / k, tot[1] / k, tot[1] / tot[0]))
    print("\nLeft out of the needs (paper, livestock): {:.1f} a turn, {:.1%} of today's asked value.".format(
        left / k, left / (left + tot[0])))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", action="store_true")
    ap.add_argument("--turns", type=int, default=200)
    a = ap.parse_args()
    runs(a.turns) if a.runs else table()
