# -*- coding: utf-8 -*-
"""tools/ci_areas.py -- which test suites a change needs (docs/project/PARTITION_PLAN.md, phase 1d; ruling C17).

The tests are filed by area (tests/README.md).  This reads the files a change touches and names the suites to run:

    a file of core (c1600/sim, systems, houses, buildings, orders)   core, agents, view, whole
    files of agents only (c1600/brain, the evaluation tools)          agents, whole
    files of view only (c1600/server, c1600/map, static, studio)      view, whole
    documents only                                                    docs: the tests that read the tree's layout and its size
    a file no rule names (CI, requirements, tests/conftest.py, ...)   everything

    python tools/ci_areas.py                    # this worktree against origin/main: what to run before a pull request
    python tools/ci_areas.py --diff A B         # the files that differ between two commits
    python tools/ci_areas.py --all              # everything, as on a push to main
    python tools/ci_areas.py --github           # also write `suites` and `lint` to $GITHUB_OUTPUT (the workflow)

A core change runs every suite because agents and view stand on core.  An agents change does not run tests/view, and
a view change does not run tests/agents: the server's use of the brain is tested in tests/whole, which always runs,
and a push to main runs everything.  A path that fits no rule runs everything: a new folder is safe before it is quick.
"""
from __future__ import annotations

import argparse, json, os, subprocess, sys
from typing import Dict, Iterable, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# First match wins.  A rule is a path prefix; one that ends in a file name matches that file only.
RULES = [
    ("none", ["studio/ontology.json"]),          # generated; `build_ontology.py --check` holds it, and runs with the lint
    ("agents", ["c1600/brain/", "tests/agents/", "tests/agent_cases/", "tools/bake_off", "tools/agent_",
                "tools/machine_sampler.py", "tools/local_model_check.py", "scriptoutputs/bakeoff_"]),
    ("view", ["c1600/server/", "c1600/map/", "static/", "studio/", "tests/view/", "tools/art/", "tools/maps/",
              "tools/voxel/", "tools/qa/", "tools/seat_", "tools/record_view.py"]),
    ("core", ["c1600/sim/", "c1600/systems/", "c1600/houses/", "c1600/buildings/", "c1600/orders/", "tests/core/",
              "tests/golden/", "tools/golden.py", "tools/econ_", "tools/needs_calibrate.py", "tools/works_solvency.py",
              "tools/staples_probe.py", "tools/water_probe.py", "tools/censo_probe.py", "tools/politics_count.py",
              "tools/skill_effect.py", "tools/prologue_run.py"]),
    ("docs", ["docs/", "crew/", ".claude/", "scriptoutputs/", ".vscode/", "CREDITS.md"]),
]

# suite -> what pytest is given.  Together core, agents, view and whole are `pytest tests`: whole takes every test
# that is not in an area's folder, so a test file left flat in tests/ by an older branch still runs.
SUITES = {
    "core": "tests/core",
    "agents": "tests/agents",
    "view": "tests/view",
    "whole": "tests --ignore=tests/core --ignore=tests/agents --ignore=tests/view",
    "docs": "tests/whole/test_guardrails.py tests/whole/test_areas.py tests/whole/test_records.py "
            "tests/whole/test_doc_links.py tests/whole/test_review_rounds.py tests/whole/test_state_pages.py",
}
EVERYTHING = ["core", "agents", "view", "whole"]


def area_of(path: str) -> str:
    """The area one changed file belongs to: core, agents, view, docs, none, or all when no rule names it."""
    path = path.replace("\\", "/")
    for area, prefixes in RULES:
        if any(path.startswith(p) for p in prefixes):
            return area
    if path.endswith(".md") and not path.startswith(("c1600/", "tests/", "tools/")):
        return "docs"
    return "all"


def suites_for(paths: Iterable[str]) -> List[str]:
    """The suites a change to these files needs, in the order they are listed in SUITES."""
    areas = {area_of(p) for p in paths}
    if areas & {"all", "core"}:
        return list(EVERYTHING)
    wanted = [a for a in ("agents", "view") if a in areas]
    if wanted:
        return wanted + ["whole"]
    return ["docs"] if "docs" in areas else []


def needs_lint(paths: Iterable[str]) -> bool:
    """Lint and the ontology check run unless the change is documents alone."""
    return any(area_of(p) != "docs" for p in paths)


def plan(paths: List[str], everything: bool = False) -> Dict[str, object]:
    suites = list(EVERYTHING) if everything else suites_for(paths)
    return {"suites": [{"suite": s, "paths": SUITES[s]} for s in suites],
            "lint": everything or needs_lint(paths),
            "areas": sorted({area_of(p) for p in paths})}


def _git(*args: str) -> List[str]:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return [line for line in out.splitlines() if line.strip()]


def changed(diff: List[str] | None) -> List[str]:
    """The files of a change: between two commits, or this worktree (committed or not) against origin/main."""
    if diff:
        return _git("diff", "--name-only", diff[0], diff[1])
    base = _git("merge-base", "origin/main", "HEAD")[0]
    return sorted(set(_git("diff", "--name-only", base)) | set(_git("ls-files", "--others", "--exclude-standard")))


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Which test suites a change needs.")
    ap.add_argument("--diff", nargs=2, metavar=("A", "B"), help="the files that differ between two commits")
    ap.add_argument("--all", action="store_true", help="everything, as on a push to main")
    ap.add_argument("--github", action="store_true", help="also write suites and lint to $GITHUB_OUTPUT")
    a = ap.parse_args(argv)
    paths = [] if a.all else changed(a.diff)
    p = plan(paths, everything=a.all)
    print("files changed: %d   areas: %s" % (len(paths), ", ".join(p["areas"]) or "-"))
    print("lint and ontology check: %s" % ("yes" if p["lint"] else "no"))
    for s in p["suites"]:
        print("python -m pytest %s -q" % s["paths"])
    if not p["suites"]:
        print("no tests to run")
    if a.github:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("suites=%s\n" % json.dumps(p["suites"]))
            f.write("lint=%s\n" % ("true" if p["lint"] else "false"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
