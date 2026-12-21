# -*- coding: utf-8 -*-
"""tools/review_rounds.py -- how many times each piece of work has been reviewed, and how each round ended.

Reads the crew's notes in docs/archive/reviews/ (the crew's guide in crew/, "The note") and counts the rounds on each topic: a first
review and every re-check of it.  A topic that reaches its third round is marked, because by then the approach
is in question and not the patch (Daniel, 2026-12-15; docs/project/DECISIONS.md C15).

    python tools/review_rounds.py                # every topic with more than one round, the longest first
    python tools/review_rounds.py --all          # single reviews too
    python tools/review_rounds.py --topic agent-cases
    python tools/review_rounds.py --agent c16-qa

A round is one note.  Notes are named YYYY-MM-DD_<agent>_<topic>.md; a later round of one topic keeps the topic and
ends in -r2, -r3 ... (older notes end in -recheck, -third-pass and the like, which are read the same way).
Status, level and minutes come from the note's first lines when it states them; a note that does not is shown "?".

What it cannot see, since it reads names: a re-check filed under another topic than its first review, and two
rounds written into one note.  So the count is a floor.  A later round whose first note is not found under its
topic is still counted as its round ("-recheck" alone is round 2) and marked "earlier round not found".
Files that are not notes by name (a README, the papers in a dated subfolder) are counted and said, not read.
"""
from __future__ import annotations

import argparse, os, re, sys
from typing import Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTES = os.path.join(ROOT, "docs", "archive", "reviews")    # the notes are in one folder a month: reviews/YYYY-MM/
_MONTH = re.compile(r"^\d{4}-\d{2}$")
FLAG_AT = 3                              # rounds on one topic at which the approach is in question (C15)

_NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})_([a-z0-9-]+?)_(.+)\.md$")
_OLD_NAME = re.compile(r"^([A-Za-z0-9]+)_(\d{4}-\d{2}-\d{2})_(.+)\.md$")       # the first notes: QA_<date>_<topic>
_LATER = re.compile(r"(?:[-_](?:and[-_])?(?:re-?check|second-pass|third-pass|fourth-pass|fifth-pass|r)(?:[-_]?\d+)?)+$")
_MARK = re.compile(r"(re-?check|second-pass|third-pass|fourth-pass|fifth-pass|r)[-_]?(\d+)?$")
_PASS = {"second-pass": 2, "third-pass": 3, "fourth-pass": 4, "fifth-pass": 5}
_STATUS = re.compile(r"^\*\*Status\b[^\n]*?\b(RED|AMBER|GREEN)\b", re.M)       # "**Status:** PR #11 **AMBER**", "**Status (re-check):** AMBER"
_VERDICT = re.compile(r"^\*\*Verdict\b[^\n]*?:\*\*\s*([A-Z][A-Z ]*[A-Z])\b", re.M)   # the studio's reviewer: "SHIP WITH FIXES"
AGENTS = {"QA": "c16-qa"}                # the first notes named the agent by its trade
_LEVEL = re.compile(r"\*\*Level:?\*\*:?\s*([123])")
_TOOK = re.compile(r"\*\*Took:?\*\*:?\s*(?:about\s+)?(\d+)\s*min", re.I)
HEAD_LINES = 12                          # the status, level and time are stated at the top of a note


def topic_of(rest: str) -> str:
    """The topic without what marks a later round: 'abasto-brake-third-pass' and 'abasto-brake-r3' are 'abasto-brake'."""
    return _LATER.sub("", rest) or rest


def round_named(rest: str) -> int:
    """The round a note's name states: 1 with no mark, 2 for -recheck or -r2, 3 for -third-pass, -r3 or -recheck-2."""
    if topic_of(rest) == rest:
        return 1
    m = _MARK.search(rest)
    word, n = m.group(1), m.group(2)
    if word in _PASS:
        return _PASS[word]
    if word == "r":
        return int(n) if n else 2
    return 1 + int(n) if n else 2                        # -recheck is round 2, -recheck-2 the second re-check


def read_note(folder: str, name: str) -> Optional[dict]:
    m, old = _NAME.match(name), _OLD_NAME.match(name)
    if not (m or old):
        return None
    date, agent, rest = (m.group(1), m.group(2), m.group(3)) if m else (old.group(2), old.group(1), old.group(3))
    try:
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            head = "".join(f.readline() for _ in range(HEAD_LINES))
    except OSError:
        head = ""
    status, level, took = _STATUS.search(head) or _VERDICT.search(head), _LEVEL.search(head), _TOOK.search(head)
    return {"file": name, "date": date, "agent": AGENTS.get(agent, agent), "topic": topic_of(rest), "named": round_named(rest),
            "status": status.group(1) if status else "?", "level": level.group(1) if level else "?",
            "minutes": int(took.group(1)) if took else None}


def note_folders(folder: str = NOTES) -> List[str]:
    """The folder itself and its month folders (YYYY-MM): where a note may be."""
    months = sorted(d for d in os.listdir(folder) if _MONTH.match(d) and os.path.isdir(os.path.join(folder, d)))
    return [folder] + [os.path.join(folder, d) for d in months]


def rounds(folder: str = NOTES) -> List[dict]:
    """One entry per agent and topic, its notes in the order they were written."""
    by: Dict[tuple, List[dict]] = {}
    for where in note_folders(folder):
        for name in sorted(os.listdir(where)):
            note = read_note(where, name)
            if note:
                by.setdefault((note["agent"], note["topic"]), []).append(note)
    out = []
    for (agent, topic), notes in by.items():
        notes.sort(key=lambda n: (n["date"], n["named"], n["file"]))          # within a day, by the round the name states
        known = [n["minutes"] for n in notes if n["minutes"] is not None]
        count = max(len(notes), max(n["named"] for n in notes))                # a -r3 with one note missing is still round 3
        out.append({"agent": agent, "topic": topic, "rounds": count, "first": notes[0]["date"], "last": notes[-1]["date"],
                    "statuses": [n["status"] for n in notes], "levels": [n["level"] for n in notes],
                    "missing": count - len(notes),
                    "minutes": sum(known) if known else None, "flag": count >= FLAG_AT, "files": [n["file"] for n in notes]})
    out.sort(key=lambda r: (-r["rounds"], r["last"], r["topic"]))
    return out


def table(rows: List[dict]) -> str:
    lines = ["| Topic | Agent | Rounds | How each ended | Level | Minutes stated | First | Last | |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["topic"], r["agent"], r["rounds"], " → ".join(r["statuses"]), r["levels"][-1],
            "" if r["minutes"] is None else r["minutes"], r["first"], r["last"],
            " ".join(x for x in ("**round {}: the approach is in question**".format(r["rounds"]) if r["flag"] else "",
                                 "earlier round not found under this topic" if r["missing"] else "") if x)))
    return "\n".join(lines)


def not_notes(folder: str = NOTES) -> List[str]:
    """Markdown files under the folder that are not notes by name, so are not in the count. Each is named from
    the folder its notes would be in: the month folder, for the notes filed by month."""
    out = []
    for where in note_folders(folder):
        for d, dirs, files in os.walk(where):
            if d == folder:
                dirs[:] = [x for x in dirs if not _MONTH.match(x)]      # a month folder is read in its own turn
            for f in sorted(files):
                if f.endswith(".md") and (d != where or read_note(where, f) is None):
                    out.append(os.path.relpath(os.path.join(d, f), where).replace(os.sep, "/"))
    return sorted(out)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Count the review rounds on each topic in docs/archive/reviews/.")
    ap.add_argument("--all", action="store_true", help="topics reviewed once too")
    ap.add_argument("--topic", default=None, help="topics containing this text")
    ap.add_argument("--agent", default=None, help="one agent, by the name in its notes (c16-qa)")
    ap.add_argument("--folder", default=NOTES)
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    rows = rounds(args.folder)
    notes = sum(len(r["files"]) for r in rows)
    left = not_notes(args.folder)
    if args.agent:
        rows = [r for r in rows if r["agent"] == args.agent]
    if args.topic:
        rows = [r for r in rows if args.topic in r["topic"]]
    elif not args.all:
        rows = [r for r in rows if r["rounds"] > 1]
    print(table(rows))
    print("\n{} notes read; {} topic(s) shown, {} at round {} or later.".format(
        notes, len(rows), sum(1 for r in rows if r["flag"]), FLAG_AT))
    if left:
        print("Not notes by name, so not counted: {}.".format(", ".join(left)))
    print("The count is a floor: a re-check filed under another topic, or written into the first note, is not seen.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
