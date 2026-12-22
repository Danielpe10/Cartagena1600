# -*- coding: utf-8 -*-
"""tools/politics_count.py -- what the houses and the Governor did with the politics, in the last run.

Reads logs/decisions.jsonl (every order through the gates, rule-driven and model-driven alike).
A candidacy that lasts (A31) is declared again at each canvass without an order, so STAND counts the
decisions to stand, not the candidacies; the turn log's cabildo "lasting" lists those.
The last run is everything after the turn number last went back to 1. Counts, per house, each
political verb tried, how many passed and which gate refused the rest; then the run's totals.

    python tools/politics_count.py
    python tools/politics_count.py --houses "Casa Aguirre,El Gobernador"     # only these
    python tools/politics_count.py --file logs/decisions.jsonl --all         # every run in the file, not just the last
"""
import argparse, collections, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLITICS = ["OFFER:LOAN", "OFFER:BORROW", "GIFT", "REPAY", "DEMAND", "FORGIVE", "SMUGGLE", "DENOUNCE",
            "STAND", "WITHDRAW", "VOTE", "TASA", "BREAK", "NOMINATE", "AYE", "NAY", "PETITION", "SPY", "OFFER:INTEL", "OFFER:MARRY",
            "GRANT", "REVOKE", "SEIZE", "FINE", "PARDON", "DISMISS", "INQUIRE", "VETO", "DENY"]


def verb_of(row):
    o = row.get("order") or {}
    v = str(o.get("verb") or (row.get("text") or "?").split(" ")[0]).upper()
    if v == "OFFER":
        v += ":" + str((o.get("terms") or {}).get("verb", "?")).upper()
    return v


def last_run(rows):
    start = 0
    for i in range(1, len(rows)):
        if rows[i].get("turn", 0) < rows[i - 1].get("turn", 0):
            start = i
    return rows[start:]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", default=os.path.join(ROOT, "logs", "decisions.jsonl"))
    ap.add_argument("--houses", default="", help="comma-separated; default: everyone who used a political verb")
    ap.add_argument("--all", action="store_true", help="every run in the file")
    a = ap.parse_args()
    rows = []
    with open(a.file, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    rows = rows if a.all else last_run(rows)
    want = {h.strip() for h in a.houses.split(",") if h.strip()}
    if not rows:
        print("no decisions in", a.file)
        return
    print("{} decisions, turns {} to {}, seed {}".format(len(rows), rows[0].get("turn"), rows[-1].get("turn"), rows[-1].get("seed")))
    per = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, collections.Counter()]))
    total = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        v, h = verb_of(r), r.get("house", "?")
        if v not in POLITICS or (want and h not in want):
            continue
        c = per[h][v]
        c[0] += 1
        total[v][0] += 1
        if r.get("passed"):
            c[1] += 1
            total[v][1] += 1
        else:
            c[2][r.get("gate", "?")] += 1
    for h in sorted(per):
        print("\n" + h)
        for v in POLITICS:
            if v in per[h]:
                n, ok, refused = per[h][v]
                why = ", ".join("{} {}".format(g, k) for g, k in refused.most_common())
                print("  {:<13} tried {:>3}  passed {:>3}{}".format(v, n, ok, "   refused: " + why if why else ""))
    print("\nAll houses:")
    for v in POLITICS:
        if v in total:
            print("  {:<13} tried {:>4}  passed {:>4}".format(v, *total[v]))
    if not total:
        print("  no political verb was used")


if __name__ == "__main__":
    main()
