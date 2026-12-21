# -*- coding: utf-8 -*-
"""The tests are filed by area (docs/project/PARTITION_PLAN.md, phase 1b; ruling C16): tests/core, tests/agents, tests/view,
tests/whole.  This holds what a file of each area may import, the way the ontology check holds the layers of c1600.

A file was filed by what most of its tests are about, whole, on 2026-12-18.  Some files of tests/core still have a test
or two that reads the brain or the view (the briefing's line for a system, a report's page): they are listed in
STILL_MIXED, the way c1600.LAYER_EXCEPTIONS lists the imports that go up a layer.  The list only shrinks: move such a
test to its area and take its line out.  A new import across areas fails here, and so does a line that no longer holds.
"""
import ast
import os

TESTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BRAIN = ("c1600.brain", "bake_off", "bake_off_stats", "agent_eval", "agent_cases", "agent_trial", "machine_sampler")
VIEW = ("c1600.server", "c1600.map", "seat_desk", "seat_play", "tools.art", "tools.maps", "tools.voxel", "tools.qa")

# area -> what its files may not import
FORBIDDEN = {"core": BRAIN + VIEW, "agents": VIEW, "view": BRAIN, "whole": ()}

# file -> the imports across areas it still has (see the docstring)
STILL_MIXED = {
    "agents/test_memory_persistence.py": ["c1600.server"],
    "core/test_agua.py": ["c1600.brain"],
    "core/test_building_names.py": ["c1600.brain"],
    "core/test_cabildo.py": ["c1600.brain"],
    "core/test_calendar.py": ["c1600.brain"],
    "core/test_calidad.py": ["c1600.brain"],
    "core/test_defects_1204.py": ["c1600.brain"],
    "core/test_laurels_and_wants.py": ["c1600.brain"],
    "view/test_run_record.py": ["c1600.brain"],
}


def _names(module):
    """The dotted names a module imports, at any depth: `from a.b import c` gives a.b and a.b.c."""
    out = set()
    for n in ast.walk(module):
        if isinstance(n, ast.ImportFrom) and n.module:
            out.add(n.module)
            out.update(n.module + "." + a.name for a in n.names)
        elif isinstance(n, ast.Import):
            out.update(a.name for a in n.names)
    return out


def _hits(name, marks):
    return [m for m in marks if name == m or name.startswith(m + ".") or name.endswith("." + m)]


def crossings():
    found = {}
    for area, marks in sorted(FORBIDDEN.items()):
        folder = os.path.join(TESTS, area)
        for f in sorted(os.listdir(folder)):
            if not (f.startswith("test_") and f.endswith(".py")):
                continue
            tree = ast.parse(open(os.path.join(folder, f), encoding="utf-8").read())
            got = sorted({m for name in _names(tree) for m in _hits(name, marks)})
            if got:
                found[area + "/" + f] = got
    return found


def test_a_test_file_imports_only_what_its_area_may():
    found = crossings()
    new = {f: g for f, g in found.items() if g != STILL_MIXED.get(f)}
    gone = sorted(f for f in STILL_MIXED if f not in found)
    assert not new, "imports across areas that STILL_MIXED does not list (move the test to its area): %r" % new
    assert not gone, "STILL_MIXED lists files that no longer cross: take the lines out: %r" % gone


def test_every_area_has_its_folder_and_no_file_has_a_twin():
    names = {}
    for area in FORBIDDEN:
        assert os.path.isdir(os.path.join(TESTS, area)), area
        for f in os.listdir(os.path.join(TESTS, area)):
            if f.startswith("test_") and f.endswith(".py"):
                names.setdefault(f, []).append(area)
    twins = {f: a for f, a in names.items() if len(a) > 1}
    assert not twins, "pytest imports a test file by its bare name, so one name in two areas hides one of them: %r" % twins


if __name__ == "__main__":
    for f, g in crossings().items():
        print('    "%s": %s,' % (f, str(g).replace("'", '"')))
