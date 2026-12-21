# -*- coding: utf-8 -*-
"""tools/prologue_run.py -- watch a season open in the console (docs/world/PROLOGUE_1585.md, step P3).

Plays the prologue of 1585 with the rule-driven city (ten turns, 1 Oct 1585 to 15 Feb 1586),
printing each turn's date, its news and the price of food that keeps; then the raid and the
reset to the 1586 start; then a few turns of Act I. No model is called and nothing is written.

    python tools/prologue_run.py                 # seed 1700, 4 turns of Act I
    python tools/prologue_run.py --seed 42 --after 8

The game page, the seat and the stream view do not open with a prologue yet (steps P4, P5).
"""
from __future__ import annotations

import argparse
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--after", type=int, default=4, help="turns of Act I to play after the reset")
    args = ap.parse_args(argv)

    from c1600.sim import config
    config.START_1586_THIRDS = True              # a prologue leads to the same 1586 start for all
    config.START_1586_SAME_FOR_ALL = True
    from c1600.sim.prologue import Prologue

    p = Prologue(seed=args.seed, scenario=args.scenario, verbose=False)
    print("Cartagena de Indias, before the fire. Seed {}, {} houses.\n".format(args.seed, len(p.sim.agents)))
    while not p.done:
        log = p.run_turn()
        pro = log["prologue"]
        stores = "  ".join("{} {:.2f}".format(g, log["market"].get(g, 0.0)) for g in config.PROLOGUE_STORES)
        hoard = max(pro["stores"].values()) if pro["stores"] else None
        print("P{:<2} {:<24} {}{}".format(pro["turn"], pro["date"], stores,
                                          "  (hoarding x{:g})".format(hoard) if hoard else ""))
        for e in log["events"]:
            if e.get("kind") == "prologo":
                print("      {} {}".format("·" if e.get("certain") else "?", e["description"]))
    worth = sum(a.gold for a in p.sim.agents)
    after = p.finish()
    print("\n19 February - 24 April 1586: the English land at La Caleta, take the city and burn it "
          "until the ransom is paid.")
    print("Before the fire the houses held {:,.0f} pesos; after it {:,.0f}, and owe {:,.0f} to the Real Caja."
          .format(worth, sum(a.gold for a in after.agents),
                  after.rescate.total_owed() if after.rescate else 0.0))
    print("\nActo I: Cenizas.")
    for _ in range(args.after):
        log = after.run_turn()
        broke = sum(1 for a in after.agents if a.bankrupt)
        print("T{:<3} rebuilt {:>4.0%}  houses' cash {:>9,.0f}  bankrupt {}".format(
            log["turn"], log.get("city", {}).get("rebuilt_share", 0.0) if isinstance(log.get("city"), dict) else 0.0,
            sum(a.gold for a in after.agents), broke))
    return 0


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    raise SystemExit(main())
