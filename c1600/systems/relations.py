"""
c1600/systems/relations.py — what has passed between each pair of agents (docs/AGENTS_AND_WORLD.md, A1).

Engine-written facts only, absorbed each turn from the turn log: offers made and how they
were answered, deals done, turns spent in a guild together, floors broken, guilds left,
petitions and how the Governor answered. No scores of "trust": the agent reads the record
and judges for itself. One record per pair; only pairs that have dealt appear.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config
from c1600.systems import intel as _intel
from c1600.systems import politics as _politics
from c1600.systems import cabildo as _cabildo

GOVERNOR = "El Gobernador"
KEEP_EVENTS = 6
# Deeds kept for good, the gravest first (ruling A29: the engine alone chooses what is memorable). The pair's
# last events age out (KEEP_EVENTS); a mark does not: who, what, on what subject, first and last turn, how often.
# Those before HARM_END are harms done to the other party: one of them, not the latest letter, closes the line.
MEMORABLE = ("was_expelled", "broke_floor", "defaulted", "accused_falsely", "denounced", "failed_to_keep", "told_false",
             "forgave", "married_into", "left_guild")
HARM_END = MEMORABLE.index("forgave")


def gravity(what: str) -> int:
    return MEMORABLE.index(what)


def _key(a: str, b: str) -> str:
    return "|".join(sorted((a, b)))


class RelationBook:
    def __init__(self) -> None:
        self.pairs: Dict[str, dict] = {}
        self._members: Dict[str, List[str]] = {}      # last known members of each guild

    def _pair(self, a: str, b: str, turn: int) -> dict:
        k = _key(a, b)
        if k not in self.pairs:
            self.pairs[k] = {"a": sorted((a, b))[0], "b": sorted((a, b))[1], "since": turn, "guild_turns": 0,
                             "deals": 0, "deal_value": 0.0, "by": {a: {}, b: {}}, "events": []}
        return self.pairs[k]

    def _count(self, actor: str, other: str, what: str, turn: int, text: str = "", n: float = 1, subject: str = "") -> None:
        if not actor or not other or actor == other:
            return
        p = self._pair(actor, other, turn)
        p["by"].setdefault(actor, {})
        p["by"][actor][what] = p["by"][actor].get(what, 0) + n
        if what in MEMORABLE:                    # one mark per doer, deed and subject: bounded, and never dropped
            m = p.setdefault("marks", {}).setdefault("{}|{}|{}".format(actor, what, subject), {
                "by": actor, "what": what, "subject": subject, "first": turn, "n": 0})
            m["n"] += 1
            m["last"], m["text"] = turn, text
        if text:
            p["events"] = (p["events"] + [{"turn": turn, "by": actor, "text": text}])[-KEEP_EVENTS:]

    def absorb(self, tl: dict) -> None:
        turn = int(tl.get("turn", 0))
        self.absorb_people(tl)
        for e in (tl.get("intel") or {}).get("events") or []:
            r = _intel.relation_counts(e)
            if r:
                self._count(r[0], r[1], r[2], turn, r[3])
        for e in (tl.get("politics") or {}).get("events") or []:
            r = _politics.relation_counts(e)
            if r:
                self._count(r[0], r[1], r[2], turn, r[3])
        for e in (tl.get("cabildo") or {}).get("events") or []:
            for r in _cabildo.relation_counts(e):
                self._count(r[0], r[1], r[2], turn, r[3])
        # ---- letters
        for e in (tl.get("messages") or {}).get("events") or []:
            k = e.get("kind")
            if k == "OFFER":
                verb = str((e.get("terms") or {}).get("verb", "")).lower()
                self._count(e["from"], e["to"], "offered_" + (verb or "deal"), turn, "ofreció {}".format(e.get("terms_text", "")))
            elif k == "SAY":
                self._count(e["from"], e["to"], "wrote", turn)
            elif k == "OUTCOME":                       # from = who answered, to = who had offered
                out = str(e.get("outcome"))
                what = {"accepted": "accepted", "rejected": "rejected", "failed": "failed_to_keep", "lapsed": "left_unanswered"}.get(out, out)
                self._count(e["from"], e["to"], what, turn, "{} la oferta ({})".format(
                    {"accepted": "aceptó", "rejected": "rechazó", "failed": "no pudo cumplir", "lapsed": "dejó sin respuesta"}.get(out, out),
                    e.get("terms_text", "")))
                if out == "accepted" and (e.get("terms_text", "").startswith(("SELL", "BUY"))):
                    p = self._pair(e["from"], e["to"], turn)
                    p["deals"] += 1
        # ---- guilds
        g_now = (tl.get("gremios") or {}).get("gremios") or {}
        for e in (tl.get("gremios") or {}).get("events") or []:
            good, by, kind = e.get("good"), e.get("by"), e.get("kind")
            members = list(g_now.get(good, {}).get("members") or self._members.get(good) or [])
            others = [m for m in members if m != by]
            if kind == "breach":
                for o in others:
                    self._count(by, o, "broke_floor", turn, "vendió bajo la postura del gremio de {}".format(good), subject=good)
            elif kind == "left":
                for o in others:
                    self._count(by, o, "left_guild", turn, "salió del gremio de {}".format(good), subject=good)
            elif kind == "expelled":
                for o in others:
                    self._count(by, o, "was_expelled", turn, "fue expulsado del gremio de {}".format(good), subject=good)
            elif kind in ("formed", "joined"):
                for o in others:
                    self._count(by, o, "joined_guild", turn, "entró en gremio de {} con {}".format(good, o))
        for good, g in g_now.items():
            ms = list(g.get("members") or [])
            self._members[good] = ms
            for i, a in enumerate(ms):
                for b in ms[i + 1:]:
                    self._pair(a, b, turn)["guild_turns"] += 1
        # ---- petitions
        for e in (tl.get("petitions") or {}).get("events") or []:
            house, kind = e.get("house"), e.get("kind")
            if kind == "filed":
                self._count(house, GOVERNOR, "petitioned", turn, "pidió {}".format(e.get("text", "")))
            elif kind in ("granted", "granted in part", "denied"):
                self._count(GOVERNOR, house, {"granted": "granted", "granted in part": "granted_in_part", "denied": "denied"}[kind],
                            turn, "{} la petición ({})".format({"granted": "concedió", "granted in part": "concedió en parte",
                                                                "denied": "denegó"}[kind], e.get("text", "")))

    def absorb_people(self, tl: dict) -> None:
        for e in (tl.get("people") or {}).get("events") or []:
            if e.get("kind") == "marriage":
                self._count(e["house"], e["other"], "married_into", int(tl.get("turn", 0)), "emparentó por matrimonio (dote {:.0f})".format(e.get("dowry", 0)))
                self._pair(e["house"], e["other"], int(tl.get("turn", 0)))["kin"] = True

    def snapshot(self) -> dict:
        return {k: {"a": p["a"], "b": p["b"], "since": p["since"], "guild_turns": p["guild_turns"], "deals": p["deals"], "kin": bool(p.get("kin")),
                    "by": {n: dict(v) for n, v in p["by"].items()}, "events": list(p["events"]),
                    "marks": [dict(m) for m in (p.get("marks") or {}).values()]}
                for k, p in self.pairs.items()}


def _ruined(tl: dict) -> set:
    """Names with no house left standing. A name is shared when a chain is founded anew after a ruin
    ("Nueva ..."): while one house of the name stands, the name is not ruined."""
    agents = [a for a in (tl or {}).get("agents") or [] if isinstance(a, dict)]
    standing = {a.get("name") for a in agents if not a.get("bankrupt")}
    return {a.get("name") for a in agents if a.get("bankrupt")} - standing


def in_play(tl: dict, name: str, rivals: Optional[List[str]] = None) -> List[str]:
    """Those this agent has business of its own with this very turn, the most pressing first: whoever has an offer
    waiting for its answer, or holds one of its own; the fellows of its guilds; its kin; the rivals the caller
    names (the cheapest first). A ruined house is in nobody's play. Read from the turn log alone.
    The dealings tab shows these before the merely recent (lines_for)."""
    tl, out, gone = tl or {}, [], _ruined(tl)

    def add(n: Any) -> None:
        if n and n != name and n not in out and n not in gone:
            out.append(n)
    for m in (tl.get("messages") or {}).get("open") or []:
        if m.get("to") == name:
            add(m.get("from"))
    for m in (tl.get("messages") or {}).get("open") or []:
        if m.get("from") == name:
            add(m.get("to"))
    up = _guild_goods_up(tl, name)                      # a guild is on the table: who marked that trade with this house
    for p in (tl.get("relations") or {}).values():
        if name in (p["a"], p["b"]):
            for m in sorted(p.get("marks") or [], key=lambda m: gravity(m["what"])):
                if m.get("subject") in up:
                    add(m["by"])
    for _good, g in sorted(((tl.get("gremios") or {}).get("gremios") or {}).items()):
        members = list(g.get("members") or [])
        if name in members:
            for n in members:
                add(n)
    for p in (tl.get("relations") or {}).values():
        if p.get("kin") and name in (p["a"], p["b"]):
            add(p["b"] if p["a"] == name else p["a"])
    for n in rivals or []:
        add(n)
    return out


def _guild_goods_up(tl: dict, name: str) -> set:
    """The goods on which a guild is being made or its floor moved this turn, as far as it touches this agent:
    a proposal standing in the trade, a motion before a guild it sits in, a letter offering it a guild."""
    book = tl.get("gremios") or {}
    up = set(book.get("proposals") or {})
    up |= {good for good, g in (book.get("gremios") or {}).items() if g.get("motion") and name in (g.get("members") or [])}
    up |= {(m.get("terms") or {}).get("good") for m in (tl.get("messages") or {}).get("open") or []
           if m.get("to") == name and str((m.get("terms") or {}).get("verb", "")).upper() == "GREMIO"}
    return up - {None}


def deeds_at(tl: dict, name: str) -> List[dict]:
    """The marks set or renewed this turn on a pair this agent is in, the gravest first; each says who did it
    (`by`), to or beside whom (`other`), what and on what subject. For the house's own page (its chapters)."""
    turn, out = int((tl or {}).get("turn", 0)), []
    for p in ((tl or {}).get("relations") or {}).values():
        if name in (p["a"], p["b"]):
            for m in p.get("marks") or []:
                if m.get("last") == turn:
                    out.append(dict(m, other=p["b"] if p["a"] == name else p["a"]))
    out.sort(key=lambda m: (gravity(m["what"]), m["by"], m["other"]))
    return out


def in_the_public_eye(tl: dict, name: str) -> List[str]:
    """Those every house is asked to judge this turn, whether or not it has dealt with them: the candidates when
    an election is to come, and the movers of open motions when this agent holds a seat. They are many (a dozen
    may stand), so the dealings tab gives them config.BRIEFING_DEALINGS_PUBLIC lines and no more: the Cabildo tab already names them all."""
    tl, out, gone = tl or {}, [], _ruined(tl)

    def add(n: Any) -> None:
        if n and n != name and n not in out and n not in gone:
            out.append(n)
    cab = tl.get("cabildo") or {}
    if cab.get("next_election"):
        for n in cab.get("candidates") or []:
            add(n)
    if name in (cab.get("seats") or {}):
        for m in cab.get("motions") or []:
            if m.get("status") == "open":
                add(m.get("by"))
    return out


def lines_for(relations: dict, name: str, limit: int = 4, first: Optional[List[str]] = None,
              public: Optional[List[str]] = None) -> List[str]:
    """The 'Who you deal with' tab for one agent, in plain counts. Those named in `first` (in_play) come before
    the rest, in that order; then the most recent of those in `public` (in_the_public_eye), a set number of them
    at most (config.BRIEFING_DEALINGS_PUBLIC); the most recent counterparts fill what room is left. So a house that broke the floor long ago is on
    the page the turn it matters again, however many others have dealt with this agent since."""
    mine = [p for p in (relations or {}).values() if name in (p["a"], p["b"])]
    mine.sort(key=lambda p: -(p["events"][-1]["turn"] if p["events"] else p["since"]))
    if first or public:
        place = {n: i for i, n in enumerate(first or [])}
        other_of = lambda p: p["b"] if p["a"] == name else p["a"]
        head = sorted((p for p in mine if other_of(p) in place), key=lambda p: place[other_of(p)])
        seen = [p for p in mine if other_of(p) in set(public or []) and other_of(p) not in place][:int(config.BRIEFING_DEALINGS_PUBLIC)]
        mine = head + seen + [p for p in mine if p not in head and p not in seen]
    out: List[str] = []
    for p in mine[:limit]:
        other = p["b"] if p["a"] == name else p["a"]
        me, them = p["by"].get(name, {}), p["by"].get(other, {})
        parts = []
        def offers(d):
            return int(sum(v for k, v in d.items() if k.startswith("offered_")))
        if offers(me) or offers(them):
            sides = []                                    # a side that made no offer is not spelt out as three zeros
            if offers(me):
                sides.append("you made {} (it accepted {}, refused {})".format(
                    offers(me), int(them.get("accepted", 0)), int(them.get("rejected", 0))))
            if offers(them):
                sides.append("it made {} (you accepted {}, refused {})".format(
                    offers(them), int(me.get("accepted", 0)), int(me.get("rejected", 0))))
            parts.append("offers: " + "; ".join(sides))
        if p.get("kin"):
            parts.append("KIN by marriage")
        parts.extend(_intel.intel_summary(them, me))
        if p["deals"]:
            parts.append("{} sale(s) done between you".format(p["deals"]))
        if p["guild_turns"] or me.get("broke_floor") or them.get("broke_floor"):
            parts.append("{} turns in a guild together; floor broken by you {} times, by it {}".format(
                p["guild_turns"], int(me.get("broke_floor", 0)), int(them.get("broke_floor", 0))))
        for who, d, word in (("you", me, "left"), ("it", them, "left")):
            if d.get("left_guild"):
                parts.append("{} left the guild {} time(s)".format(who, int(d["left_guild"])))
            if d.get("was_expelled"):
                parts.append("{} {} expelled".format(who, "were" if who == "you" else "was"))
        if me.get("petitioned") or them.get("petitioned"):
            g = them if other == GOVERNOR else me
            parts.append("petitions: {} filed; granted {}, in part {}, denied {}".format(
                int((me if other == GOVERNOR else them).get("petitioned", 0)), int(g.get("granted", 0)),
                int(g.get("granted_in_part", 0)), int(g.get("denied", 0))))
        for key, word in (("gave_gift", "gifts"), ("lent", "loans made"), ("repaid", "debts repaid"), ("defaulted", "defaults"),
                          ("forgave", "debts forgiven"), ("demanded", "debts demanded before the Governor"),
                          ("denounced", "denunciations"), ("accused_falsely", "false denunciations"),
                          ("voted_for", "Cabildo votes for the other")):
            if me.get(key) or them.get(key):
                parts.append("{}: you {}, it {}".format(word, int(me.get(key, 0)), int(them.get(key, 0))))
        last = p["events"][-1] if p["events"] else None
        tail = "" if not last else " Last (turn {}): {} {}.".format(last["turn"], "you" if last["by"] == name else other, last["text"])
        harms = [m for m in p.get("marks") or [] if gravity(m["what"]) < HARM_END]
        if harms:                                # the gravest harm between the two closes the line, however old;
            m = min(harms, key=lambda m: (gravity(m["what"]), -m["last"]))    # it takes the place of the latest event
            tail = " Of note ({}): {} {}.".format(
                "turn {}".format(m["last"]) if m["n"] == 1 else "turns {}-{}, {} times".format(m["first"], m["last"], int(m["n"])),
                "you" if m["by"] == name else other, m["text"])
        if parts or tail:
            out.append("  {}: {}.{}".format(other, "; ".join(parts) if parts else "no dealings counted yet", tail))
    return ["Who you deal with (the record between you; judge it yourself):"] + out if out else []
