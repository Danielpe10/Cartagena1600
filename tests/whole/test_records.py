# -*- coding: utf-8 -*-
"""Records are not in the game's repository (docs/project/PARTITION_PLAN.md, phase 4b; ruling C16).

Screenshots, art previews and a bake-off's folder are evidence, not code: they are kept in the sibling repository
Cartagena1600-records, each at the path it had here.  Two rules hold that: no tracked file in a folder of records, and
no tracked file over 1 MB outside static/, which is what the browser loads.  A file that fails here is copied to the
records repository and pushed, not committed here.
"""
import os
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LIMIT = 1024 * 1024
RECORD_FOLDERS = ("docs/shots/", "docs/archive/claude-outputs/", "scriptoutputs/bakeoff_")
KEPT = ("scriptoutputs/bakeoff_20261214/",)       # tests/agents/test_bake_off.py reads its score sheet


def _tracked():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        pytest.skip("git is not here to list the tracked files")
    if out.returncode != 0 or not out.stdout.strip():
        pytest.skip("not a git checkout")
    return out.stdout.splitlines()


def test_no_tracked_file_is_in_a_folder_of_records():
    there = [f for f in _tracked() if f.startswith(RECORD_FOLDERS) and not f.startswith(KEPT)]
    assert not there, "records belong in ../Cartagena1600-records at the same path: %r" % there[:10]


def test_no_tracked_file_outside_static_is_over_one_megabyte():
    big = []
    for f in _tracked():
        path = os.path.join(ROOT, f)
        if not f.startswith("static/") and os.path.isfile(path) and os.path.getsize(path) > LIMIT:
            big.append("%s (%.1f MB)" % (f, os.path.getsize(path) / LIMIT))
    assert not big, "a file this large is a record, or belongs in static/: %r" % big


def test_git_ignores_the_folders_of_records():
    """A tool may still write a shot here; it must not show as a file to add."""
    lines = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read().splitlines()
    for folder in ("docs/shots/", "docs/archive/claude-outputs/"):
        assert folder in lines, folder
    assert "!scriptoutputs/bakeoff_20261214/" in lines and "!scriptoutputs/bakeoff_*/" not in lines
