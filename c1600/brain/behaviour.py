# -*- coding: utf-8 -*-
"""
c1600/brain/behaviour.py -- how an agent behaved, counted from its saved memory
================================================================================
The measures of docs/agents/AGENT_MEMORY_DESIGN.md, section 6.  They read one house's memory as
`HouseMemory.state()` or a run's memory.json holds it (its orders and its turn rows) and
nothing else, so a live run's record, a trial and a score sheet are all scored the same way.

  refused_run        the longest run of one kind of order refused with none of its kind passing between
  idle_orders        orders given on a turn the house had no hands at work, other than to rebuild or repair
  cut_run            the longest run of price cuts none of which was followed by higher takings (a cut whose turn or
                     next turn has no row in the books is left out: it cannot be judged)
  reversals          a hiring undone by a dismissal (or the reverse) in the same works within REVERSAL_TURNS
  plans_per_ten      plans written for every ten decisions

Stdlib only.  Facts only: nothing here is shown to a model.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

REVERSAL_TURNS = 2
WORKS_VERBS = ("REBUILD", "REPAIR")          # what a house with nothing standing can usefully order
QUIET_VERBS = ("HOLD",)
TARGETS = {"refused_run": 2, "idle_orders": 2, "cut_run": 3, "reversals": 0, "plans_per_ten": 2.0}
LABELS = {"refused_run": "Longest run of one order refused",
          "idle_orders": "Orders with no hands at work (not rebuilding)",
          "cut_run": "Longest run of price cuts with takings not rising",
          "reversals": "Hire undone by dismiss (or reverse) within {} turns".format(REVERSAL_TURNS),
          "plans_per_ten": "Plans written per ten decisions"}

_ARG_WORDS = ("max", "auto")                 # "STOCK cloth 40 max 5.5" and "STOCK cloth auto max 9" are one kind of order
_NUMBER = re.compile(r"^[+-]?\d+(\.\d+)?%?$")


def _text(action: str) -> str:
    """An order as words.  A typed order the gates could not read is kept as its JSON: its verb and place are read
    out of it, so it counts with the others of its kind."""
    a = str(action).strip()
    if a.startswith("{"):
        try:
            d = json.loads(a)
            return " ".join(str(d[k]) for k in ("verb", "good", "where", "house") if d.get(k))
        except ValueError:                                    # cut off: read what is whole
            found = (re.search(r'"%s"\s*:\s*"([^"]+)"' % k, a) for k in ("verb", "good", "where", "house"))
            return " ".join(x.group(1) for x in found if x)
    return a


def order_kind(action: str) -> str:
    """ "HIRE 4 workshop" and "HIRE 1 workshop" are one order asked twice: the words without the numbers."""
    return " ".join(w for w in _text(action).split() if not _NUMBER.match(w) and w not in _ARG_WORDS)


def order_args(action: str) -> str:
    """What was asked this time: the numbers of the order ("-15%", "40 max 5.5")."""
    words = [w for w in _text(action).split() if _NUMBER.match(w) or w in _ARG_WORDS]
    while words and words[-1] == "max":
        words.pop()
    return " ".join(words)


def _verb(action: str) -> str:
    return (_text(action).split() or [""])[0].upper()


def price_move(action: str) -> Optional[int]:
    """-1 a cut, +1 a rise, 0 a price left where it was; None when the order is not a price."""
    w = str(action).split()
    if len(w) < 3 or w[0].upper() != "PRICE":
        return None
    try:
        v = float(w[2].rstrip("%"))
    except ValueError:
        return None
    return -1 if v < 0 else 1 if v > 0 else 0


def score(memory: Dict[str, Any]) -> Dict[str, Any]:
    """The five measures for one house, from its memory's orders and rows."""
    orders: List[dict] = [o for o in memory.get("orders") or [] if not o.get("standing")]   # a vote the brain kept is no decision
    rows = {int(r["turn"]): r for r in memory.get("rows") or [] if "turn" in r}
    decisions = len({int(o["turn"]) for o in orders})

    refused: Dict[str, int] = {}
    refused_run, refused_what = 0, ""
    for o in orders:
        k = order_kind(o["action"])
        if o.get("applied"):
            refused[k] = 0
            continue
        refused[k] = refused.get(k, 0) + 1
        if refused[k] > refused_run:
            refused_run, refused_what = refused[k], k

    office = "Office" in str(memory.get("kind") or "")           # an office has no works: the measure does not apply
    idle_orders: Optional[int] = None if office else 0
    for o in ([] if office else orders):
        r = rows.get(int(o["turn"]))
        if r is not None and not r.get("hands") and not r.get("made") \
                and _verb(o["action"]) not in WORKS_VERBS + QUIET_VERBS:
            idle_orders += 1

    cut_run = run = 0
    for o in orders:
        mv = price_move(o["action"]) if o.get("applied") else None
        if mv is None or mv == 0:
            continue
        if mv > 0:
            run = 0
            continue
        now, nxt = rows.get(int(o["turn"])), rows.get(int(o["turn"]) + 1)
        if now is None or nxt is None:                        # the books of that turn or the next are missing (the brain
            continue                                          # was not briefed, or the run ended): it cannot be judged
        rose = float(nxt.get("takings") or 0) > float(now.get("takings") or 0)
        run = 0 if rose else run + 1
        cut_run = max(cut_run, run)

    reversals, last = 0, {}
    for o in orders:
        v = _verb(o["action"])
        if v not in ("HIRE", "FIRE") or not o.get("applied"):
            continue
        where = (order_kind(o["action"]).split(" ", 1) + [""])[1]    # the works by its whole name (molino de harina); "" unnamed
        prev = last.get(where)
        if prev is not None and prev[0] != v and int(o["turn"]) - prev[1] <= REVERSAL_TURNS:
            reversals += 1
        last[where] = (v, int(o["turn"]))

    plans = memory.get("plans_made")
    return {"decisions": decisions, "orders": len(orders),
            "refused_run": refused_run, "refused_what": refused_what,
            "idle_orders": idle_orders, "cut_run": cut_run, "reversals": reversals,
            "plans_per_ten": None if not decisions or plans is None else round(10.0 * float(plans) / decisions, 1)}


def score_cast(houses: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """{"houses": {name: score}, "worst": the worst figure of each measure over the cast, "met": {measure: bool}}."""
    per = {name: score(m) for name, m in houses.items()}
    worst: Dict[str, Any] = {}
    for key in TARGETS:
        vals = [s[key] for s in per.values() if s.get(key) is not None]
        worst[key] = max(vals) if vals else None
    return {"houses": per, "worst": worst,
            "met": {k: (worst[k] is not None and worst[k] <= TARGETS[k]) for k in TARGETS}}


def markdown(sheet: Dict[str, Any], title: str = "How the cast behaved") -> str:
    """The cast's measures as a table, one row per house, with the worst figure against its target."""
    keys = list(TARGETS)
    L = ["## " + title, "",
         "| House | Decisions | " + " | ".join(LABELS[k] for k in keys) + " |",
         "|---|---|" + "---|" * len(keys)]
    for name, s in sheet["houses"].items():
        cells = []
        for k in keys:
            v = s.get(k)
            cells.append("-" if v is None else "{}{}".format(v, " ({})".format(s["refused_what"]) if k == "refused_run" and v else ""))
        L.append("| {} | {} | {} |".format(name, s["decisions"], " | ".join(cells)))
    L.append("| **Worst** | | " + " | ".join("-" if sheet["worst"][k] is None else "**{}**".format(sheet["worst"][k]) for k in keys) + " |")
    L.append("| Target | | " + " | ".join(("{} or less" if TARGETS[k] else "{}").format(TARGETS[k]) for k in keys) + " |")
    return "\n".join(L) + "\n"
