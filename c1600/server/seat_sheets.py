"""c1600/server/seat_sheets.py -- the seat's sheets as data (docs/view/SEAT_UI_PLAN.md, stage S4).

What the brain reads as lines of English text, the person's screen lays out from the same record: the family
(the turn log's `people`), the dealings with each other house (`relations`), and the books' projection (the
table agent_actions.options writes). Nothing here decides anything and nothing is written back: these are
readers. The words are Spanish, as the rest of the seat's screen.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from c1600.server import seat_cards
from c1600.sim import config

GOVERNOR = "El Gobernador"

# The record between two houses, count by count: (key in the pair's `by`, what the count is). The order is the
# sheet's order. A key the list does not know is shown under its own name, so a new kind of dealing is never lost.
COUNTS = (
    ("wrote", "cartas escritas"), ("accepted", "ofertas de la otra aceptadas"), ("rejected", "ofertas de la otra rechazadas"),
    ("married_into", "bodas en la otra casa"),
    ("lent", "préstamos dados"), ("repaid", "deudas pagadas"), ("defaulted", "deudas sin pagar"),
    ("gave_gift", "regalos"), ("forgave", "deudas perdonadas"), ("demanded", "deudas reclamadas ante el Gobernador"),
    ("denounced", "denuncias"), ("accused_falsely", "denuncias falsas"), ("voted_for", "votos en el Cabildo por la otra"),
    ("joined_guild", "entradas en un gremio con la otra"), ("broke_floor", "veces que rompió el precio del gremio"), ("left_guild", "veces que dejó el gremio"),
    ("was_expelled", "veces expulsada del gremio"), ("spied_on", "veces que mandó mirar los libros de la otra"),
    ("told_true", "cosas que dijo y resultaron ciertas"), ("told_false", "cosas que dijo y resultaron falsas"),
    ("petitioned", "peticiones"), ("granted", "peticiones concedidas"), ("granted_in_part", "concedidas en parte"),
    ("denied", "peticiones negadas"), ("ruined", "quiebras"),
)

# The head's temper, as the people's book names it, in the screen's words.
TEMPER = {"Aggressive Speculator": "especulador audaz", "Cautious Merchant": "mercader prudente",
          "Efficient Producer": "productor aplicado", "Smuggler": "contrabandista", "Royal Monopolist": "monopolista del Rey",
          "Grande Hacienda": "gran hacendado", "Pequeño Agricultor": "pequeño labrador"}


def temper(t: Any) -> str:
    return TEMPER.get(str(t or ""), str(t or ""))


def family(people: Optional[dict], name: str) -> Optional[Dict[str, Any]]:
    """The house's own family and its blood and name, from the turn log's `people`. Its own truth is the
    house's to see (people.calidad_lines gives the brain the same)."""
    hh = (people or {}).get("households") or {}
    h = hh.get(name)
    if not h or not h.get("head"):
        return None
    hd, priv, pr = h["head"], h.get("private") or {}, h.get("probanza")
    blood = None
    if h.get("nacion"):
        blood = {"nacion": h["nacion"], "fama": h.get("fama", "limpio"), "linaje": priv.get("linaje") or "",
                 "secreto": bool(priv.get("secreto")), "forged": bool(priv.get("forged")),
                 "probanza": {"status": pr.get("status"), "due": pr.get("due")} if pr else None,
                 "kin": [{"name": k, "nacion": hh[k].get("nacion"), "fama": hh[k].get("fama")}
                         for k in h.get("kin") or [] if k in hh and hh[k].get("nacion")],
                 "cost": float(config.PROBANZA_COST), "turns": int(config.PROBANZA_TURNS),
                 "bribe_min": float(config.PROBANZA_BRIBE_MIN)}
    return {"year": int((people or {}).get("year", 0) or 0), "turns_per_year": int(config.TURNS_PER_YEAR),
            "surname": h.get("surname", ""), "title": h.get("title", ""), "steward": bool(h.get("steward")),
            "successions": int(h.get("successions", 0) or 0),
            "head": {"name": hd.get("name", ""), "age": hd.get("age", ""), "temper": temper(hd.get("temper"))},
            "spouse": {"name": h["spouse"].get("name", ""), "age": h["spouse"].get("age", "")} if h.get("spouse") else None,
            "children": [{"name": c.get("name", ""), "sex": c.get("sex", ""), "age": c.get("age", ""),
                          "married": bool(c.get("married"))} for c in h.get("children") or []],
            "married_out": [{"name": x.get("name", ""), "into": x.get("into", "")} for x in h.get("married_out") or []],
            "kin": list(h.get("kin") or []), "blood": blood}


def record(relations: Optional[dict], name: str, events: int = 4) -> List[Dict[str, Any]]:
    """The record between the house and every other it has dealt with, the most recent first: each count once
    for each side, and the last things written. From the turn log's `relations`; every pair, not the few the
    briefing has room for."""
    mine = [p for p in (relations or {}).values() if name in (p.get("a"), p.get("b"))]
    mine.sort(key=lambda p: -(p["events"][-1]["turn"] if p.get("events") else p.get("since", 0)))
    out = []
    for p in mine:
        other = p["b"] if p["a"] == name else p["a"]
        me, them = (p.get("by") or {}).get(name, {}), (p.get("by") or {}).get(other, {})
        offers = lambda d: int(sum(v for k, v in d.items() if k.startswith("offered_")))
        rows = []
        if offers(me) or offers(them):
            rows.append({"what": "ofertas hechas", "mine": offers(me), "theirs": offers(them)})
        known = set()
        for key, what in COUNTS:
            known.add(key)
            if me.get(key) or them.get(key):
                rows.append({"what": what, "mine": int(me.get(key, 0)), "theirs": int(them.get(key, 0))})
        for key in sorted(set(me) | set(them)):
            if key not in known and not key.startswith("offered_") and (me.get(key) or them.get(key)):
                rows.append({"what": key.replace("_", " "), "mine": int(me.get(key, 0)), "theirs": int(them.get(key, 0))})
        last = [{"turn": e.get("turn"), "mine": e.get("by") == name, "text": str(e.get("text", ""))}
                for e in (p.get("events") or [])[-max(1, events):]]
        if not rows and not last and not p.get("kin") and not p.get("deals") and not p.get("guild_turns"):
            continue
        out.append({"other": other, "since": p.get("since"), "kin": bool(p.get("kin")), "deals": int(p.get("deals", 0) or 0),
                    "guild_turns": int(p.get("guild_turns", 0) or 0), "rows": rows, "last": last[::-1]})
    return out


# A row of the table: the move, six figures, then what options() may add (a note in brackets) and what the brain's
# seen_before adds to a "rivals answer" row ("2 of your 6 cuts"). The heading may carry seen_before's extra column.
_ROW = re.compile(r"^  (.+?)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+([+-]\d+)\s+(-?\d+)\s+(\S+)"
                  r"(?:\s+\((.*?)\))?(?:\s+(\d+) of your (\d+) (?:cuts|rises))?\s*$")
_NOT = re.compile(r"^  (.+?)\s+not possible: (.*)$")
_HEAD = re.compile(r"^\s*move\s+made\s+sold\s+takings\s+cash change\s+unsold at end\s+hands(\s+rivals did so before)?\s*$")


def _move(label: str) -> str:
    """The projection's move in the screen's words: "PRICE clothing -10%" -> "Bajar el precio de la ropa un 10 %"."""
    s = label.strip()
    m = re.match(r"^PRICE (\S+) ([+-])(\d+)%$", s)
    if m:
        return "{} el precio {} un {} %".format("Bajar" if m.group(2) == "-" else "Subir", seat_cards.de(seat_cards.good(m.group(1))), m.group(3))
    m = re.match(r"^\.\.\.and rivals (cut|raise) (\d+)% too$", s)
    if m:
        return "…y los rivales lo {} también".format("bajan" if m.group(1) == "cut" else "suben")
    m = re.match(r"^(HIRE|FIRE) (\d+) (.+)$", s)
    if m:
        return "{} {} brazos · {}".format("Tomar" if m.group(1) == "HIRE" else "Despedir", m.group(2), m.group(3))
    return {"change nothing": "No cambiar nada", "(projection failed)": "(la cuenta no salió)"}.get(s, s)


def projection(lines: Optional[List[str]]) -> Optional[Dict[str, Any]]:
    """The books' projection as rows. agent_actions.options writes it as a table of text for the brain; this
    reads that table back (the same columns tools/agent_quiz.py reads). None when the table is not there or its
    heading is not the one known, so a change of the table shows as a missing sheet, never as wrong figures."""
    lines = [str(x) for x in lines or []]
    at = next((i for i, l in enumerate(lines) if _HEAD.match(l)), None)
    if at is None:
        return None
    m = re.search(r"next (\d+) turns", " ".join(lines[:at]))
    rows = []
    for l in lines[at + 1:]:
        if not l.strip():
            continue
        no, ok = _NOT.match(l), _ROW.match(l)
        label = (no or ok).group(1) if (no or ok) else l.strip()
        row: Dict[str, Any] = {"move": _move(label), "answer": label.strip().startswith("...")}
        if no:
            row["no"] = seat_cards.es_text(no.group(2))
        elif ok:
            row.update(made=int(ok.group(2)), sold=int(ok.group(3)), takings=int(ok.group(4)), cash=int(ok.group(5)),
                       unsold=int(ok.group(6)), hands=ok.group(7), note=seat_cards.es_text(ok.group(8) or ""))
            if ok.group(9):                                # how often the rivals have in fact answered so
                row["followed"] = [int(ok.group(9)), int(ok.group(10))]
        else:
            row["no"] = ""
        rows.append(row)
    return {"horizon": int(m.group(1)) if m else None, "rows": rows}
