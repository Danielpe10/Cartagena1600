# -*- coding: utf-8 -*-
"""The documents are filed by area, and a cited document exists (docs/project/PARTITION_PLAN.md, phase 3; ruling C19).

docs/ holds README.md (the map) and six folders: core, agents, view, world, project, archive. A path to a
document, written anywhere in the repository, must lead to a file: that is what made moving them safe, and
what keeps a later move or rename from leaving comments that point nowhere.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOLDERS = {"core", "agents", "view", "world", "project", "archive"}
TEXT = (".py", ".md", ".json", ".html", ".js", ".yml", ".yaml", ".ps1", ".txt", ".toml", ".css")
SKIP_DIRS = {"logs", "__pycache__", "node_modules", "scriptoutputs", "vendor"}
CITED = re.compile(r"docs/[A-Za-z0-9_./-]*[A-Za-z0-9_-]\.md\b")
# A path may name a file that is not here, when the text says so right after it, or stands for many.
NOT_HERE = re.compile(r"\s*\((?:on )?branch |\s*\((?:gone|removed|deleted|never written|not written)")


def _files():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith(".") or x in (".claude", ".github")]
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith("_")]
        for f in files:
            if f.endswith(TEXT):
                yield os.path.join(d, f)


def test_docs_holds_the_map_and_the_six_folders():
    here = set(os.listdir(os.path.join(ROOT, "docs")))
    assert here - {"shots"} == FOLDERS | {"README.md"}, (
        "docs/ is filed by area: put a document in core, agents, view, world or project, a dated page in archive, "
        "a crew note in archive/reviews/YYYY-MM (docs/README.md): {}".format(sorted(here - FOLDERS - {"README.md", "shots"})))


def test_a_cited_document_exists():
    missing = []
    for path in _files():
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        src = open(path, encoding="utf-8", errors="replace").read()
        for m in CITED.finditer(src):
            cited = m.group(0)
            if any(mark in cited for mark in ("YYYY", "NNN", "...")) or os.path.exists(os.path.join(ROOT, cited)):
                continue
            if cited.startswith(RECORDS) or cited in NEVER_WRITTEN:
                continue
            if NOT_HERE.match(src[m.end():m.end() + 40].lstrip("`*) ,.")) or NOT_HERE.match(src[m.end():m.end() + 40]):
                continue
            missing.append("{}: {}".format(rel, cited))
    assert not missing, "{} citations of a document that is not there:\n{}".format(len(missing), "\n".join(sorted(set(missing))))


# In the records repository, where a record keeps the path it had here (tests/whole/test_records.py).
RECORDS = ("docs/shots/", "docs/archive/claude-outputs/")
# Named in a plan or an old brief as a page to write, and never written. Not a list to add to: a new citation
# names a document that exists.
NEVER_WRITTEN = {"docs/" + name + ".md" for name in (
    "LOG_AGENTS", "BACKLOG", "CODE_REVIEW", "STREAMING", "econ_after", "econ_baseline_2026-12", "archive/reviews/OPEN")}
