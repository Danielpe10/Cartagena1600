"""
c1600/systems/relations.py — what has passed between each pair of agents (docs/agents/AGENTS_AND_WORLD.md, A1).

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
# Deeds kept for good, the gravest first (ruling A29 (4): the engine alone chooses what is memorable). A pair's last
# events age out (KEEP_EVENTS); a mark does not: who, what, on what subject, first and last turn, how often. Written to
# the turn log for any reader (the agent loop's books, A31); the single-pass page does not show them (A31 (1), Daniel,
# 2026-12-22: the engine half only).
MEMORABLE = ("ruined", "was_expelled", "broke_floor", "defaulted", "accused_falsely", "denounced", "failed_to_keep", "told_false",
             "forgave", "married_into", "left_guild")


def gravity(what: str) -> int:
    """A memorable deed's place in MEMORABLE: the lower, the graver."""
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

    def _count(self, actor: str, other: str, what: str, turn: int, text: str = "", n: float = 1, subject: str = "",
               told: bool = True) -> None:
        """Count one deed of `actor` toward `other`; a memorable one also marks the pair. With `told`, its text joins the
        pair's last events, which the page reads (lines_for orders the tab by them); a ruin is not told (QA 2026-12-22,
        #187, finding 1: the page is frozen, A31 (1))."""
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
        if text and told:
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
        # ---- a ruin, last: it marks every pair the ruined house is in, those its letters of this turn made included.
        # A mark only: not among the pair's last events, so the page is as before. Pairs are keyed by name, and a chain
        # re-founded after a ruin keeps the name (_ruined): its new house shares the old one's pairs and marks, and its
        # own ruin is never told, since the engine decides a failure by the name and finds the old failed house first
        # (engine._was_bankrupt; older than the marks; QA #187, F2 and round 2, point A).
        for e in tl.get("events") or []:
            if e.get("name") == "BANKRUPTCY" and e.get("house"):
                for p in list(self.pairs.values()):
                    if e["house"] in (p["a"], p["b"]):
                        self._count(e["house"], p["b"] if p["a"] == e["house"] else p["a"], "ruined", turn, "quebró", told=False)

    def absorb_people(self, tl: dict) -> None:
        for e in (tl.get("people") or {}).get("events") or []:
            if e.get("kind") == "marriage":
                self._count(e["house"], e["other"], "married_into", int(tl.get("turn", 0)), "emparentó por matrimonio (dote {:.0f})".format(e.get("dowry", 0)))
                self._pair(e["house"], e["other"], int(tl.get("turn", 0)))["kin"] = True

    def snapshot(self) -> dict:
        return {k: {"a": p["a"], "b": p["b"], "since": p["since"], "guild_turns": p["guild_turns"], "deals": p["deals"], "kin": bool(p.get("kin")),
                    "by": {n: dict(v) for n, v in p["by"].items()}, "events": list(p["events"]),
                    **({"marks": [dict(m) for m in p["marks"].values()]} if p.get("marks") else {})}   # no key on a pair
                for k, p in self.pairs.items()}                                                          # without marks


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


def _cut(text: str, room: int) -> str:
    """A text at most `room` characters long, cut at a word with "..." when it is longer."""
    text = str(text)
    if len(text) <= room:
        return text
    return text[:max(0, room - 3)].rsplit(" ", 1)[0].rstrip(" ,;(") + "..."


# The counts a line writes as "<word>: you N, it M". Loans made, debts repaid and defaults come right after the
# offers, in that order (a loan, then how it ended): the offers part is never longer than about 110 characters, so
# these three are always counted, never only named, however full the line (Daniel, 2026-12-22, twice: loans and
# defaults, then debts repaid). The rest come last, in this order.
_CREDIT = (("lent", "loans made"), ("repaid", "debts repaid"), ("defaulted", "defaults"))
_WORDS = (("gave_gift", "gifts"), ("forgave", "debts forgiven"),
          ("demanded", "debts demanded before the Governor"), ("denounced", "denunciations"),
          ("accused_falsely", "false denunciations"), ("voted_for", "Cabildo votes for the other"))


def _pair_parts(p: dict, name: str, other: str) -> List[tuple]:
    """The counts of one pair's dealings line, as (kind, text) in the line's order: the kind names the part when the
    line has no room to count it (_counts)."""
    me, them = p["by"].get(name, {}), p["by"].get(other, {})
    parts: List[tuple] = []                       # (kind, text): the kind names a part the line has no room to count
    def offers(d):
        return int(sum(v for k, v in d.items() if k.startswith("offered_")))
    def words(kinds):
        for key, word in kinds:
            if me.get(key) or them.get(key):
                parts.append((word, "{}: you {}, it {}".format(word, int(me.get(key, 0)), int(them.get(key, 0)))))
    if offers(me) or offers(them):
        sides = []                                    # a side that made no offer is not spelt out as three zeros
        if offers(me):
            sides.append("you made {} (it accepted {}, refused {})".format(
                offers(me), int(them.get("accepted", 0)), int(them.get("rejected", 0))))
        if offers(them):
            sides.append("it made {} (you accepted {}, refused {})".format(
                offers(them), int(me.get("accepted", 0)), int(me.get("rejected", 0))))
        parts.append(("offers", "offers: " + "; ".join(sides)))
    words(_CREDIT)                                    # right after the offers, so a full line still counts them (Daniel, 2026-12-22)
    if p.get("kin"):
        parts.append(("kin", "KIN by marriage"))
    parts.extend(_intel.intel_parts(them, me))
    if p["deals"]:
        parts.append(("sales", "{} sale(s) done between you".format(p["deals"])))
    if p["guild_turns"] or me.get("broke_floor") or them.get("broke_floor"):
        parts.append(("a guild", "{} turns in a guild together; floor broken by you {} times, by it {}".format(
            p["guild_turns"], int(me.get("broke_floor", 0)), int(them.get("broke_floor", 0)))))
    for who, d, word in (("you", me, "left"), ("it", them, "left")):
        if d.get("left_guild"):
            parts.append(("{} left a guild".format(who), "{} left the guild {} time(s)".format(who, int(d["left_guild"]))))
        if d.get("was_expelled"):
            parts.append(("{} {} expelled".format(who, "were" if who == "you" else "was"), "{} {} expelled".format(who, "were" if who == "you" else "was")))
    if me.get("petitioned") or them.get("petitioned"):
        g = them if other == GOVERNOR else me
        parts.append(("petitions", "petitions: {} filed; granted {}, in part {}, denied {}".format(
            int((me if other == GOVERNOR else them).get("petitioned", 0)), int(g.get("granted", 0)),
            int(g.get("granted_in_part", 0)), int(g.get("denied", 0)))))
    words(_WORDS)
    return parts


def _named(kinds: List[str], room: int) -> str:
    """The kinds a line has no room to count, as many by name as fit in `room`, the rest a number:
    "also, not counted: sales, gifts and 3 more"; "" when not even that fits."""
    for k in range(len(kinds), -1, -1):
        rest = len(kinds) - k
        more = "" if not rest else " and {} more".format(rest) if k else "{} more kind{}".format(rest, "" if rest == 1 else "s")
        text = "also, not counted: " + ", ".join(kinds[:k]) + more
        if len(text) <= room:
            return text
    return ""


def _counts(parts: List[tuple]) -> str:
    """One dealings line's counts in config.BRIEFING_DEALINGS_COUNTS_CHARS characters at most: the parts in their
    order while they fit with a word for the rest; each part from the first that does not fit is named by its kind,
    not counted ("also, not counted: sales, gifts and 3 more"), so the house knows there is more between them and the bound
    holds (QA 2026-12-22, PR 92 r4, finding 1)."""
    room = int(config.BRIEFING_DEALINGS_COUNTS_CHARS)
    texts = [text for _k, text in parts]
    for k in range(len(parts), -1, -1):
        said = "; ".join(texts[:k])
        if k == len(parts):
            if len(said) <= room:
                return said
            continue
        also = _named([kind for kind, _t in parts[k:]], room - len(said) - (2 if said else 0))
        if also:
            return (said + "; " + also) if said else also
    return _cut("; ".join(texts), room)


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
        parts = _pair_parts(p, name, other)
        last = p["events"][-1] if p["events"] else None
        said = "" if not last else _cut(last["text"], int(config.BRIEFING_DEALINGS_LAST_CHARS))
        tail = "" if not last else " Last (turn {}): {} {}{}".format(last["turn"], "you" if last["by"] == name else other,
                                                                     said, "" if said.endswith("...") else ".")
        if parts or tail:
            out.append("  {}: {}.{}".format(other, _counts(parts) if parts else "no dealings counted yet", tail))
    return ["Who you deal with (the record between you; judge it yourself):"] + out if out else []
