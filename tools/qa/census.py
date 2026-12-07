"""census.py -- the map by quadrant, from its data, for the QA reviewer (studio/crew/qc.md)
======================================================================================
The screenshots show a few fixed views.  This reads every placement the spectator view is
sent (/api/spectate/map) and says, square by square, what stands there, in which stage, and
how its picture is made:

    drawn     approved art (the standing sprite, or the approved ruin for its family)
    code ok   a stage made in code that reads well (descuidada, the wall's stages)
    code bad  a stage made in code that is known to read badly (chamuscada: the roof holes
              fall on walls; en ruinas / en obra of a building with no approved ruin)
    stand-in  other art used until the thing's own sprite is published

Squares are lettered west to east and numbered north to south (A1 is the north-west), each
--cell tiles on a side.  The worst squares come first, with the tile to point the camera at
(tools/qa/shots.py takes a column and a row), so the reviewer looks where the trouble is.

    python tools/qa/census.py                      # a running server on port 5000
    python tools/qa/census.py --cell 32 --out scriptoutputs/census.md
    python tools/qa/census.py --json               # the same as data

Read-only: one GET.  Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))

CODE_OK = ("descuidada", "cimientos", "a_medio_alzar", "empalizada")
SOURCES = ("drawn", "code ok", "code bad", "stand-in")


def families() -> dict:
    """Stage -> {standing sprite: the approved art that stands for it in that stage} (tools/art/ashes)."""
    try:
        import ashes
        flat = lambda d: {s: k for k, of in d.items() for s in of}
        ruin = flat(ashes.RUIN_OF)
        return {"en_ruinas": ruin, "chamuscada": flat(ashes.SCORCHED_OF), "en_obra": dict(ruin, **flat(ashes.WORKS_OF))}
    except Exception:                      # numpy or pillow missing: every stage counts as code
        return {}


def source(p: dict, ruin_of: dict, published: dict) -> str:
    stage = p.get("stage", "en_pie")
    if p.get("stand_in"):
        return "stand-in"
    if stage == "en_pie":
        return "drawn"
    if stage in CODE_OK:
        return "code ok"
    if ruin_of.get(stage, {}).get(p["sprite"]) in published:
        return "drawn"
    return "code bad"


def overlaps(items: list) -> list:
    """Pairs of placements whose ground rectangles share a tile."""
    out = []
    boxes = [(p["c"], p["r"], p["c"] + int(p.get("w", 1)), p["r"] + int(p.get("d", 1)), p) for p in items]
    boxes.sort(key=lambda b: b[0])
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if b[0] >= a[2]:
                break
            if a[1] < b[3] and b[1] < a[3]:
                out.append((a[4], b[4]))
    return out


def census(m: dict, cell: int, published: dict) -> dict:
    ruin_of = families()
    pl = m.get("placements", [])
    name = lambda c, r: "{}{}".format(chr(ord("A") + c // cell) if c // cell < 26 else "Z{}".format(c // cell), r // cell + 1)
    squares: dict = defaultdict(lambda: {"n": 0, "sources": Counter(), "stages": Counter(), "bad": Counter(),
                                         "overlaps": [], "unpublished": Counter(), "tiles": []})
    for p in pl:
        s = squares[name(p["c"], p["r"])]
        src = source(p, ruin_of, published)
        s["n"] += 1
        s["sources"][src] += 1
        s["stages"][p.get("stage", "en_pie")] += 1
        s["tiles"].append((p["c"], p["r"]))
        if src == "code bad":
            s["bad"]["{} {}".format(p["sprite"], p.get("stage"))] += 1
        if p["sprite"] not in published:
            s["unpublished"][p["sprite"]] += 1
    solid = [p for p in pl if not p.get("stand_in") and not p.get("works")]
    for a, b in overlaps(solid):
        squares[name(a["c"], a["r"])]["overlaps"].append(
            "{} [{},{}] over {} [{},{}]".format(a["sprite"], a["c"], a["r"], b["sprite"], b["c"], b["r"]))
    rows = []
    for k, s in squares.items():
        cs, rs = zip(*s["tiles"])
        rows.append({"square": k, "n": s["n"], "sources": dict(s["sources"]), "stages": dict(s["stages"]),
                     "bad": dict(s["bad"]), "overlaps": s["overlaps"], "unpublished": dict(s["unpublished"]),
                     "look_at": [int(sum(cs) / len(cs)), int(sum(rs) / len(rs))],
                     "score": 3 * len(s["overlaps"]) + 3 * sum(s["unpublished"].values())
                              + s["sources"]["code bad"] + s["sources"]["stand-in"]})
    rows.sort(key=lambda r: (-r["score"], r["square"]))
    total = Counter()
    for r in rows:
        total.update(r["sources"])
    bad = Counter()
    for r in rows:
        bad.update(r["bad"])
    return {"year": m.get("year"), "cols": m.get("cols"), "rows": m.get("rows"), "cell": cell,
            "placements": len(pl), "sources": dict(total), "bad": dict(bad.most_common()), "squares": rows}


def markdown(c: dict) -> str:
    L = ["# Map census, year {}: {} placements, squares of {} tiles".format(c["year"], c["placements"], c["cell"]), "",
         "How each picture is made: " + ", ".join("{} {}".format(k, c["sources"].get(k, 0)) for k in SOURCES), ""]
    if c["bad"]:
        L += ["Made in code and reading badly, by sprite and stage:", ""]
        L += ["- {}: {}".format(k, v) for k, v in c["bad"].items()] + [""]
    L += ["| square | look at (c,r) | things | drawn | code ok | code bad | stand-in | overlaps | not published |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in c["squares"]:
        s = r["sources"]
        L.append("| {} | {},{} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["square"], r["look_at"][0], r["look_at"][1], r["n"], s.get("drawn", 0), s.get("code ok", 0),
            s.get("code bad", 0), s.get("stand-in", 0), len(r["overlaps"]), sum(r["unpublished"].values())))
    over = [(r["square"], o) for r in c["squares"] for o in r["overlaps"]]
    if over:
        L += ["", "Ground rectangles that share a tile (a terrace sharing a side wall passes; see qc.md A1):", ""]
        L += ["- {}: {}".format(k, o) for k, o in over[:60]]
        if len(over) > 60:
            L.append("- ... and {} more (use --json)".format(len(over) - 60))
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--url", default="http://127.0.0.1:5000")
    ap.add_argument("--cell", type=int, default=48, help="tiles on a side of a square")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", help="write here instead of printing")
    a = ap.parse_args()
    with urllib.request.urlopen(a.url.rstrip("/") + "/api/spectate/map", timeout=120) as f:
        m = json.load(f)
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        published = json.load(f)["sprites"]
    c = census(m, a.cell, published)
    text = json.dumps(c, ensure_ascii=False, indent=1) if a.json else markdown(c)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", a.out)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
