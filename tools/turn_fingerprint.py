# -*- coding: utf-8 -*-
"""The proof that a change to the engine moved code and changed nothing (docs/project/PARTITION_PLAN.md, phase 5).

Runs a set of worlds and records, for every turn, a hash of the whole turn log, and at the end a hash of the
saved world (its body: the header carries a hash of the code, which any edit changes) and of the end-of-run report
(build_html, c1600/server/export_html.py). Record it on the commit before the change, run it again after: the same
hashes, turn for turn, mean the change is a pure move (ruling C20: a pure move needs no c16-qa note). The golden run alone is not enough
for this: it keeps headline figures, not every key of every turn, and only one world.

    python tools/turn_fingerprint.py --write before        # on the commit before the change
    python tools/turn_fingerprint.py --compare before      # after it: exit 0 when every hash is the same

The worlds: three seeds on the 1600 start, two on the 1586 start, the default scenario, every switch that is off
by default turned on, a player with a building, a contract and a ship, and the prologue of 1585. Each runs in a
process of its own, so nothing a world leaves in a module reaches the next, and they run side by side.
Fingerprints go to scriptoutputs/fingerprints/ (ignored by git).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scriptoutputs", "fingerprints")

# name -> (seed, turns, scenario, settings to set in config, extras)
WORLDS = {
    "1600_s1700":  (1700, 40, "cartagena_1600", {}, ()),
    "1600_s42":    (42, 40, "cartagena_1600", {}, ()),
    "1600_s123":   (123, 40, "cartagena_1600", {}, ()),
    "1586_s1700":  (1700, 40, "cartagena_1600", {"START_1586_THIRDS": True}, ()),
    "1586_s7":     (7, 40, "cartagena_1600", {"START_1586_THIRDS": True}, ()),
    "default_s1700": (1700, 30, "default", {}, ()),
    "switches_on": (1700, 40, "cartagena_1600", {"NEEDS_DEMAND": True, "RULE_FOUND_ON": True, "SKILLS_ENABLED": True,
                                                 "SUBST_AFTER_ALL": True, "START_1586_THIRDS": True,
                                                 "START_1586_SAME_FOR_ALL": True}, ()),
    "player":      (1700, 30, "cartagena_1600", {}, ("player",)),
    "prologue":    (1700, 10, "cartagena_1600", {}, ("prologue",)),   # the prologue is ten turns long
}

# The world itself, run in a fresh interpreter: argv[1] is the world's JSON, the hashes are printed as JSON.
CHILD = r'''
import hashlib, json, os, sys, tempfile
spec = json.loads(sys.argv[1]); root = sys.argv[2]
sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, "tools"))
os.environ.pop("CEREBRO_CAST", None)
from c1600.sim import config
for k, v in spec["settings"].items():
    setattr(config, k, v)
import golden
from c1600.sim.engine import SimEngine
def h(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=repr, ensure_ascii=True).encode()).hexdigest()[:16]
with golden.clean_room():
    e = SimEngine(seed=spec["seed"], verbose=False, scenario=spec["scenario"], prologue="prologue" in spec["extras"])
    if "player" in spec["extras"]:
        from c1600.houses.player import BUILDING_CATALOGUE
        p = e.add_player("Don Diego", "hacendado")
        p.gold = 5000.0                     # enough for the ship
        p.add_player_building(e, next(k for k in sorted(BUILDING_CATALOGUE) if k.startswith("farm:")), operating_budget=50.0)
        seller = next(a for a in e.agents if not a.bankrupt and a.inventory)
        p.add_contract(sorted(seller.inventory)[0], seller.id, seller.name, 5, 10.0)
        p.buy_ship("La Esperanza")
    turns = [h(e.run_turn()) for _ in range(spec["turns"])]
    fd, path = tempfile.mkstemp(suffix=".json", dir=spec["tmp"]); os.close(fd)
    try:
        world = e.save(path)["body_sha1"][:16]   # the world, not the header: it names the code's own hash
    finally:
        os.remove(path)
    try:                                    # the report: needs matplotlib for its Caribbean map
        from c1600.server.export_html import build_html
        page = build_html(log=e.log, agents=e.agents, market=e.market, town=e.town, governor=e.governor)
        report = hashlib.sha256(page.encode("utf-8")).hexdigest()[:16]
    except ImportError as exc:
        report = "unavailable: %s" % exc
print(json.dumps({"turns": turns, "world": world, "report": report}))
'''


def run_world(name: str) -> dict:
    seed, turns, scenario, settings, extras = WORLDS[name]
    spec = {"seed": seed, "turns": turns, "scenario": scenario, "settings": settings, "extras": list(extras),
            "tmp": OUT}
    r = subprocess.run([sys.executable, "-c", CHILD, json.dumps(spec), ROOT], capture_output=True, text=True,
                       cwd=ROOT, env=dict(os.environ, PYTHONHASHSEED="0"))
    if r.returncode != 0:
        return {"error": (r.stderr or r.stdout)[-2000:]}
    return json.loads(r.stdout.strip().splitlines()[-1])


def fingerprint(jobs: int) -> dict:
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        return dict(zip(WORLDS, ex.map(run_world, WORLDS)))


def compare(got: dict, want: dict) -> list:
    out = []
    for name in WORLDS:
        g, w = got.get(name, {}), want.get(name, {})
        if "error" in g or "error" in w:
            out.append("%s: a run failed: %s" % (name, (g.get("error") or w.get("error"))[-400:]))
            continue
        first = next((i for i, (a, b) in enumerate(zip(g["turns"], w["turns"])) if a != b), None)
        if first is not None:
            out.append("%s: turn %d is the first that differs" % (name, first + 1))
        elif len(g["turns"]) != len(w["turns"]):
            out.append("%s: %d turns against %d" % (name, len(g["turns"]), len(w["turns"])))
        elif g["world"] != w["world"]:
            out.append("%s: every turn log is the same, the saved world is not" % name)
        elif str(g.get("report")).startswith("unavailable") or str(w.get("report")).startswith("unavailable"):
            out.append("%s: the report could not be built (%s)" % (name, g.get("report") or w.get("report")))
        elif g.get("report") != w.get("report"):
            out.append("%s: the world is the same, its report is not" % name)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", metavar="NAME", help="record the fingerprints of this tree as NAME")
    ap.add_argument("--compare", metavar="NAME", help="compare this tree with the fingerprints recorded as NAME")
    ap.add_argument("--jobs", type=int, default=max(1, min(len(WORLDS), (os.cpu_count() or 2) - 1)))
    a = ap.parse_args(argv)
    if not (a.write or a.compare):
        ap.error("give --write NAME or --compare NAME")
    got = fingerprint(a.jobs)
    failed = [n for n, v in got.items() if "error" in v]
    if a.write:
        if failed:
            for n in failed:
                print("%s failed:\n%s" % (n, got[n]["error"]))
            return 2
        with open(os.path.join(OUT, a.write + ".json"), "w", encoding="utf-8") as f:
            json.dump(got, f, indent=1)
        print("recorded %d worlds, %d turns, as %s" % (len(got), sum(len(v["turns"]) for v in got.values()), a.write))
        return 0
    with open(os.path.join(OUT, a.compare + ".json"), encoding="utf-8") as f:
        want = json.load(f)
    diffs = compare(got, want)
    for d in diffs:
        print("DIFFERS  " + d)
    if not diffs:
        print("the same: %d worlds, %d turns, every saved world and every report" % (len(got), sum(len(v["turns"]) for v in got.values())))
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
