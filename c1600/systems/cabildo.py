"""
c1600/systems/cabildo.py -- the city council: seats, elections, motions, the Governor's veto (docs/core/POLITICS_DESIGN.md, P3).

Eight seats: two alcaldes ordinarios and six regidores. Each year (CABILDO_TERM turns) the
houses elect them: a house that STANDs is a candidate; every live house has one vote. The
two with most votes are the alcaldes. Seats are won by votes, not bought; wealth wins votes
only through what the record shows: kin, gifts, deals.

Candidates declare before the vote: rule-driven houses stand CABILDO_CANVASS_TURNS turns ahead,
so the names are public while there is still time to vote for them or to court them. A rule
voter with no record of a candidate votes its trade: for one on its own side of the prices the
council sets, against one on the other side (the regidores of 1586 set the posturas and were
accused of setting them to suit themselves: docs/world/LORE_1586.md, the offices table).

Seated houses move motions (a tasa on a good, breaking a guild, recommending a house for a
trade licence) and vote AYE or NAY. A motion carried by a majority of the seated waits one
turn for the Governor, who may VETO it; otherwise it takes effect. An election does not end
a motion whose mover keeps a seat: the new council votes on it. A house loses its seat when
it fails, when goods are seized from it to pay a debt, when the Governor fines it, or when it
is expelled from a guild.

State and rules only; orders arrive through agent_actions, so houses pass the same gates as everyone.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config

OFFICES = ["alcalde"] * 2 + ["regidor"] * 6
OFFICE_ES = {"alcalde": "alcalde ordinario", "regidor": "regidor"}

DEFAULTS = {
    "CABILDO_TERM": 4,                 # turns between elections (a year)
    "CABILDO_FIRST_ELECTION": 5,       # turn of the first election
    "CABILDO_MOTION_TTL": 2,           # turns a motion stays open for votes
    "CABILDO_TASA_TURNS": 8,           # turns a tasa stays in force
    "CABILDO_CANVASS_TURNS": 2,        # turns before an election on which rule-driven houses declare: the names are public
    "CABILDO_RULE_STAND_TOP": 12,      # this many rule-driven houses stand (more than there are seats): the heads who want an office, then the richest
    "CABILDO_RULE_INTEREST": 1.0,      # a rule voter's leaning for each good that puts a candidate on its side of a tasa, or against
    "CABILDO_RULE_FOE": 5.0,           # ... and against the rival whose fall its head wants (character.py)
    "CABILDO_RULE_TASA_TRIGGER": 1.30, # a rule councillor moves a tasa on its input when the market is this far over base
    "CABILDO_RULE_TASA_AT": 1.10,      # ... at this multiple of base
    # The abasto: the food of the poor's table. When the plaza sells one of these over the trigger, a rule councillor
    # who neither makes it nor sells it as tribute moves a tasa on it, whoever's trade it is, and moves it again before
    # it lapses while it still binds (Daniel, 2026-12-13, ruling A27). The poor's other goods (agent_actions._poor_table:
    # their needs' mix, since E80 S3) are left to the trades: a councillor still agrees to a cap on them, he does not
    # move one unasked.
    # Casabe since E80, S3 (Daniel, 2026-12-21: "Casabe"): the brake follows the poor's loaf; wheat bread, now the
    # middle's and the high's, is left to its price. Bread before.
    "CABILDO_ABASTO_GOODS": ("casabe",),
    # ... when the plaza sells it above this many times its usual price. A brake against a house that corners a
    # staple, not the city's usual price: in the rule-driven city grain and fish sit near 1.3 for most of a run, and a
    # cap moved there held them for 90 of 100 turns and cost their makers a fifth of their cash (QA, 2026-12-13).
    "CABILDO_ABASTO_TRIGGER": 2.0,
    "CABILDO_ABASTO_AT": 1.3,          # the council's cap, in times the usual price
    "CABILDO_ABASTO_BINDS": 0.95,      # its cap still binds while the plaza quoted this part of it or more in the last term
    "CABILDO_RULE_HONRA_PER": 10.0,    # points of Honra (laurels.py) worth one point of a rule voter's or councillor's leaning
    "CABILDO_RULE_HONRA_MAX": 3.0,     # ... and the most Honra can weigh, for or against
    "CABILDO_ASK_TURNS": 8,            # turns a rule-driven Governor keeps what he granted the city, before his own rule returns
    "CABILDO_RULE_TAX_TRIGGER": 0.08,  # a rule councillor moves that the city ask for a lower alcabala when it stands at or above this
    "CABILDO_RULE_CHEST_TURNS": 2.0,   # a rule Governor grants the city a costly request only with this many turns of his spending in the chest
    "CABILDO_BRIEFING_TALLY": 3,       # candidates of the last election named with their votes in a house's Cabildo tab
}


def _cfg(key: str):
    return getattr(config, key, DEFAULTS[key])


class CabildoBook:
    def __init__(self) -> None:
        self.seats: Dict[str, str] = {}             # house -> office
        self.term_from = 0
        self.candidates: List[str] = []
        self.lasting: List[str] = []                # candidacies that last until withdrawn (A31): declared again at each canvass
        self.ballots: Dict[str, str] = {}           # voter -> candidate (this election)
        self.last_result: Dict[str, int] = {}       # candidate -> votes, last election
        self.next_id = 1
        self.motions: Dict[int, dict] = {}
        self.tasas: Dict[str, float] = {}           # good -> cap (the market reads this)
        self._tasa_until: Dict[str, int] = {}
        self._canvassed = 0                         # the election the rule-driven houses last declared for
        self._granted: Dict[str, list] = {}         # "TAX|" or "SPEND|line" -> [the turn the grant to the city ends, the value granted]
        self.events: List[dict] = []
        self.book: Dict[str, dict] = {}             # house -> what the Cabildo's book holds on it (book_of)

    def book_of(self, house: str) -> dict:
        """The Cabildo's book on one house: candidacies stood and withdrawn, seats won (as alcalde or regidor) and
        lost, its motions by how they ended, and its votes for and against as a councillor on others' motions (the
        mover's own aye, set when it moves, is not counted: as laurels' motion_voted; QA #187, F5). Counts and turns only,
        one entry per house, so it is bounded; it outlives the seat (ruling A29 (3): after the guild, the Cabildo)."""
        if "book" not in self.__dict__:          # a world saved before the book was kept
            self.book = {}
        return self.book.setdefault(house, {})

    def _write_book(self, e: dict, turn: int) -> None:
        def add(house: str, key: str, n: int = 1) -> dict:
            b = self.book_of(house)
            b[key] = b.get(key, 0) + n
            return b
        k = e.get("kind")
        if k in ("stood", "withdrew"):
            add(e["house"], k)
        elif k == "elected":
            for h, office in (e.get("seats") or {}).items():
                b = add(h, "alcalde" if office == "alcalde" else "regidor")
                b.setdefault("first_seated", turn)
                b["last_seated"] = turn
        elif k == "unseated":
            add(e["house"], "unseated")["unseated_why"] = e.get("why")
        elif k in ("carried", "failed", "vetoed", "enacted", "lapsed"):
            add(e["by"], "motions_" + k)
            for h, aye in (e.get("votes") or {}).items():
                if h != e["by"]:
                    add(h, "aye" if aye else "nay")
        elif k == "moved":
            add(e["by"], "motions_moved")

    def _ev(self, turn: int, kind: str, **kw: Any) -> dict:
        e = dict(kw, turn=turn, kind=kind)
        self.events.append(e)
        return e

    # ---- elections
    def next_election(self, turn: int) -> int:
        first, term = int(_cfg("CABILDO_FIRST_ELECTION")), int(_cfg("CABILDO_TERM"))
        first = int(getattr(self, "first_election", None) or first)   # a prologue world moves it (prologo.start)
        if turn <= first:
            return first
        return first + ((turn - first + term - 1) // term) * term

    def holds(self, election: int) -> bool:
        """Whether the world will hold this election: a prologue world holds none after its one
        (last_election, set by prologo.start); every other world holds them all."""
        last = getattr(self, "last_election", None)
        return last is None or election <= int(last)

    def election_due(self, turn: int) -> bool:
        return turn == self.next_election(turn) and self.holds(turn)

    def canvass_open(self, turn: int) -> bool:
        """The turns before an election on which candidates are expected to have declared."""
        n = self.next_election(turn)
        return self.holds(n) and n - turn <= int(_cfg("CABILDO_CANVASS_TURNS"))

    def canvassed(self, turn: int) -> bool:
        return getattr(self, "_canvassed", 0) == self.next_election(turn)      # getattr: a world saved before this field

    def canvass_done(self, turn: int) -> None:
        self._canvassed = self.next_election(turn)

    def stand(self, house: str, turn: int, lasting: bool = False) -> None:
        """A candidacy for the next election; `lasting` (A31, Daniel 2026-12-21): it holds, election after election,
        until withdrawn. A rule-driven house decides again at each canvass, so its candidacy is not kept."""
        if house not in self.candidates:
            self.candidates.append(house)
            self._ev(turn, "stood", house=house)
        kept = self.__dict__.setdefault("lasting", [])          # setdefault: a world saved before this field
        if lasting and house not in kept:
            kept.append(house)

    def withdraw(self, house: str, turn: int) -> None:
        """The candidacy ends, now and for the elections to come. Ballots cast for it are void: those voters may vote again."""
        if house in self.candidates:
            self.candidates.remove(house)
        kept = self.__dict__.setdefault("lasting", [])
        if house in kept:
            kept.remove(house)
        voided = sorted(v for v, c in self.ballots.items() if c == house)
        for voter in voided:
            del self.ballots[voter]
        self._ev(turn, "withdrew", house=house, voided=voided)     # the voters are told (QA 2026-12-21, F2)

    def redeclare(self, turn: int, keep: set) -> None:
        """At the canvass: every lasting candidacy stands again. `keep`: the houses whose candidacy may last, the live
        ones not played by the rules (a house that left the cast decides again at each canvass: QA 2026-12-21, F4)."""
        self.lasting = [h for h in self.__dict__.get("lasting", []) if h in keep]
        for h in self.lasting:
            self.stand(h, turn)

    def stands_lasting(self, house: str) -> bool:
        return house in self.__dict__.get("lasting", [])

    def lose_standing(self, house: str, turn: int, why: str) -> None:
        """A31 (7): a lasting candidacy ends when the house loses its standing, on the events that cost a seat. The
        house stays a candidate for the election under way, as a rule house would; it is not declared again after."""
        kept = self.__dict__.get("lasting") or []
        if house in kept:
            kept.remove(house)
            self._ev(turn, "lasting_ended", house=house, why=why)

    def _fall(self, house: str, turn: int, why: str) -> None:
        self.unseat(house, turn, why)
        self.lose_standing(house, turn, why)

    def vote(self, voter: str, candidate: str) -> None:
        self.ballots[voter] = candidate

    def elect(self, turn: int, alive: set, tiebreak: Dict[str, float]) -> List[str]:
        """Count the ballots of live houses for live candidates. Most votes win; ties go to the richer."""
        cands = [c for c in self.candidates if c in alive]
        tally = {c: 0 for c in cands}
        for voter, c in self.ballots.items():
            if voter in alive and c in tally:
                tally[c] += 1
        order = sorted(cands, key=lambda c: (-tally[c], -tiebreak.get(c, 0.0), c))[:len(OFFICES)]
        old = dict(self.seats)
        self.seats = {h: OFFICES[i] for i, h in enumerate(order)}
        self.term_from, self.last_result = turn, dict(tally)
        self._ev(turn, "elected", seats=dict(self.seats), tally=dict(tally),
                 new=[h for h in self.seats if h not in old], out=[h for h in old if h not in self.seats],
                 voters=sorted(v for v, c in self.ballots.items() if v in alive and c in tally))
        self.candidates, self.ballots = [], {}
        for m in self.motions.values():
            if m["status"] == "open" and m["by"] not in self.seats:   # its mover is out: the motion falls, and is told
                m["status"] = "lapsed"
                self._ev(turn, "lapsed", id=m["id"], by=m["by"], text=m["text"])
        return order

    def unseat(self, house: str, turn: int, why: str) -> None:
        if house in self.seats:
            office = self.seats.pop(house)
            self._ev(turn, "unseated", house=house, office=office, why=why)

    # ---- motions
    def move(self, turn: int, by: str, kind: str, args: dict, text: str) -> dict:
        m = {"id": self.next_id, "by": by, "kind": kind, "args": dict(args), "text": text, "filed": turn,
             "votes": {by: True}, "status": "open"}
        self.next_id += 1
        self.motions[m["id"]] = m
        self._ev(turn, "moved", id=m["id"], by=by, text=text)
        return m

    def open_motions(self) -> List[dict]:
        return [m for m in self.motions.values() if m["status"] == "open"]

    def awaiting(self) -> List[dict]:
        return [m for m in self.motions.values() if m["status"] == "passed"]

    def tally(self, turn: int) -> List[dict]:
        """Carry or fail open motions. Returns those carried this turn."""
        n, carried = len(self.seats), []
        for m in self.open_motions():
            seated = {h: v for h, v in m["votes"].items() if h in self.seats}
            ayes, nays = sum(1 for v in seated.values() if v), sum(1 for v in seated.values() if not v)
            if n and ayes * 2 > n:
                m["status"], m["passed"], m["closed"] = "passed", turn, turn
                self._ev(turn, "carried", id=m["id"], by=m["by"], text=m["text"], ayes=ayes, nays=nays, votes=dict(seated))
                carried.append(m)
            elif (n and nays * 2 >= n) or turn - m["filed"] >= int(_cfg("CABILDO_MOTION_TTL")):
                m["status"], m["closed"] = "failed", turn
                self._ev(turn, "failed", id=m["id"], by=m["by"], text=m["text"], ayes=ayes, nays=nays, votes=dict(seated))
        return carried

    def veto(self, m: dict, turn: int, shielded: Optional[List[str]] = None) -> None:
        m["status"] = "vetoed"
        self._ev(turn, "vetoed", id=m["id"], by=m["by"], text=m["text"], shielded=list(shielded or []))

    def enacted(self, m: dict, turn: int, note: str) -> None:
        m["status"] = "enacted"
        self._ev(turn, "enacted", id=m["id"], by=m["by"], text=m["text"], note=note)

    def granted(self, verb: str, subject: str, turn: int, value: float) -> None:
        """A rule-driven Governor granted the city's petition (the alcabala or a line of spending): it runs
        CABILDO_ASK_TURNS turns. `value` is what he set, so the end of the term undoes that order and no later one."""
        self.__dict__.setdefault("_granted", {})["{}|{}".format(verb, subject)] = [turn + int(_cfg("CABILDO_ASK_TURNS")), value]

    def grants_due(self, turn: int) -> List[tuple]:
        """(verb, subject, value granted) of each grant whose term is over; each is forgotten here."""
        g = self.__dict__.setdefault("_granted", {})
        due = sorted(k for k, v in g.items() if turn >= v[0])
        return [tuple(k.split("|")) + (g.pop(k)[1],) for k in due]

    def grant_ended(self, turn: int, verb: str, subject: str, lifted: bool) -> None:
        """`lifted`: the Governor went back to his rule. False when a later order had already replaced the grant."""
        self._ev(turn, "grant_ended", what=verb, subject=subject, lifted=lifted)

    def set_tasa(self, good: str, cap: float, turn: int) -> None:
        self.tasas[good] = round(cap, 2)
        self._tasa_until[good] = turn + int(_cfg("CABILDO_TASA_TURNS"))

    def sweep(self, turn: int, alive: set) -> None:
        for good in [g for g, t in self._tasa_until.items() if turn >= t]:
            self.tasas.pop(good, None)
            self._tasa_until.pop(good, None)
            self._ev(turn, "tasa_lapsed", good=good)
        for h in [h for h in self.seats if h not in alive]:
            self.unseat(h, turn, "quiebra")
        for h in [h for h in self.__dict__.get("lasting") or [] if h not in alive]:
            self.lose_standing(h, turn, "quiebra")

    def absorb(self, tl: dict) -> None:
        """A seated house that had goods seized for a debt, was fined, or was expelled from a guild loses its seat; a
        house whose candidacy lasts loses that too (A31 (7), "or loses its standing")."""
        turn = int(tl.get("turn", 0))
        for e in (tl.get("politics") or {}).get("events") or []:
            if e.get("kind") == "seized" and e.get("to") != "La Real Hacienda":
                self._fall(e["house"], turn, "embargado por deudas")
            elif e.get("kind") == "fined":
                self._fall(e["borrower"], turn, "multado por el Gobernador")
            elif e.get("kind") in ("convicted", "caught"):
                self._fall(e["house"], turn, "contrabando")
        for e in (tl.get("gremios") or {}).get("events") or []:
            if e.get("kind") == "expelled":
                self._fall(e.get("by"), turn, "expulsado del gremio")

    def snapshot(self, turn: int) -> dict:
        ev, self.events = self.events, []
        for e in ev:                                 # the book takes the turn's events, stamped with the log's turn
            self._write_book(e, turn)
        return {"book": {h: dict(b) for h, b in self.__dict__.get("book", {}).items() if b},"seats": dict(self.seats), "term_from": self.term_from, "next_election": self.next_election(turn + 1) if self.holds(self.next_election(turn + 1)) else None,
                "candidates": list(self.candidates), "ballots": dict(self.ballots), "last_result": dict(self.last_result),
                **({"lasting": list(self.lasting)} if self.__dict__.get("lasting") else {}),
                "motions": [dict(m, votes=dict(m["votes"])) for m in self.motions.values()
                            if m["status"] in ("open", "passed") or turn - m.get("passed", m["filed"]) < 4],
                "tasas": {g: {"cap": c, "until": self._tasa_until.get(g)} for g, c in self.tasas.items()},
                "events": ev}


# ---------------------------------------------------------------------------
# Reading the record
# ---------------------------------------------------------------------------

def lines_for(cab: dict, name: str, turn: int, laurels: Optional[dict] = None) -> List[str]:
    """The Cabildo tab: public (seats, candidates, motions and how each councillor voted), plus this house's own ballot.
    The seats are as many as config gives; the candidates, motions, votes and tasas are capped (config.BRIEFING_MAX_*).
    With `laurels` (the turn log's), a candidate and a mover are shown with their Honra: it weighs in the votes they get."""
    from c1600.sim.glossary import capped, names, more_line
    cab = cab or {}
    hon = lambda h: "{} (Honra {:g})".format(h, laurels[h]["honra"]) if laurels and (laurels.get(h) or {}).get("honra") else h   # none shown: none yet
    seats = cab.get("seats") or {}
    alc = [h for h, o in sorted(seats.items()) if o == "alcalde"]
    reg = [h for h, o in sorted(seats.items()) if o != "alcalde"]
    L = ["Cabildo ({} seats, elected every {} turns, one vote a house; caps prices (tasa), breaks guilds, recommends "
         "licences, petitions the Governor for the city. Honra wins votes and ayes): ".format(len(OFFICES), int(_cfg("CABILDO_TERM")))
         + ("alcaldes {}; regidores {}.".format(", ".join(alc), ", ".join(reg) or "-") if seats else "no council yet.")
         + (" You hold a seat: TASA, BREAK, NOMINATE, RESOLVE; AYE/NAY on motions." if name in seats else "")]
    cands = cab.get("candidates") or []
    mine = (cab.get("ballots") or {}).get(name)
    L.append("  Election turn {}; standing: {}.{}{}".format(cab.get("next_election") or "none to come", names([hon(c) for c in cands], config.BRIEFING_MAX_NAMES) or "nobody yet",
             " You stand (until you WITHDRAW)." if name in cands else (
                 " Your candidacy lasts: you stand again when the names come out (WITHDRAW ends it)."
                 if name in (cab.get("lasting") or []) else " You may STAND (it lasts until you WITHDRAW)."),
             " You voted {}.".format(mine) if mine else ""))
    last = cab.get("last_result") or {}
    if last:
        top = sorted(last.items(), key=lambda kv: (-kv[1], kv[0]))[:int(_cfg("CABILDO_BRIEFING_TALLY"))]
        L.append("  Last election (turn {}), votes: {}{}.".format(
            cab.get("term_from", "?"), ", ".join("{} {}".format(h, v) for h, v in top),
            "; you {}".format(last[name]) if name in last and name not in dict(top) else ""))
    motions, motions_more = capped([m for m in cab.get("motions") or [] if m["status"] in ("open", "passed")],
                                   config.BRIEFING_MAX_RECORDS)
    for m in motions:
        ayes = sum(1 for v in m["votes"].values() if v)
        mine_v = m["votes"].get(name)
        L.append("  Motion #{} by {}: {} -- {}; aye {}, nay {}{}.".format(           # counted (budget review 2026-12-21)
            m["id"], hon(m["by"]), m["text"], "open" if m["status"] == "open" else "CARRIED, before the Governor",
            ayes, len(m["votes"]) - ayes, "" if mine_v is None else "; you voted {}".format("aye" if mine_v else "nay")))
    L += more_line(motions_more, "motions before the Cabildo")
    tasas, tasas_more = capped(sorted((cab.get("tasas") or {}).items()), config.BRIEFING_MAX_RECORDS)
    for g, t in tasas:
        L.append("  Tasa: {} at most {:.2f} until turn {}.".format(g, t["cap"], t["until"]))
    L += more_line(tasas_more, "tasas in force")
    return L


def governor_lines(cab: dict) -> List[str]:
    from c1600.sim.glossary import capped, more_line
    out = []
    passed, passed_more = capped([m for m in (cab or {}).get("motions") or [] if m["status"] == "passed"], config.BRIEFING_MAX_RECORDS)
    for m in passed:
        out.append("  The Cabildo carried motion #{} ({}, moved by {}). It takes effect next turn unless you VETO {{\"verb\":\"VETO\",\"n\":{}}}.".format(
            m["id"], m["text"], m["by"], m["id"]))
    out += more_line(passed_more, "carried motions")
    seats = (cab or {}).get("seats") or {}
    head = ["The Cabildo: " + ("; ".join("{} ({})".format(h, o) for h, o in sorted(seats.items(), key=lambda kv: (kv[1] != "alcalde", kv[0]))) or "no council yet") + "."]
    return head + out


def relation_counts(e: dict) -> List[tuple]:
    out = []
    if e.get("kind") == "ballot":
        out.append((e["voter"], e["candidate"], "voted_for", "votó por él en el Cabildo"))
    return out


def chronicle_lines(events: Optional[List[dict]]) -> List[str]:
    out: List[str] = []
    stood = [e["house"] for e in events or [] if e.get("kind") == "stood"]
    if stood:
        cap = int(config.BRIEFING_MAX_NAMES)
        out.append("Se presentan a la elección del Cabildo: {}{}.".format(
            ", ".join(stood[:cap]), " y {} más".format(len(stood) - cap) if len(stood) > cap else ""))
    for e in events or []:
        k = e.get("kind")
        if k == "elected":
            alc = [h for h, o in e["seats"].items() if o == "alcalde"]
            reg = [h for h in e["new"] if h not in alc]
            out.append("Elecciones del Cabildo: {} {}{}.".format(
                "resulta alcalde" if len(alc) == 1 else "resultan alcaldes", " y ".join(alc) or "nadie",
                "; {} {}".format("entra de regidor" if len(reg) == 1 else "entran de regidores", ", ".join(reg)) if reg else ""))
            if e.get("out"):
                out.append("Pierden su asiento en el Cabildo: {}.".format(", ".join(e["out"])))
        elif k == "withdrew":
            out.append("{} retira su candidatura al Cabildo.".format(e["house"]))
        elif k == "unseated":
            out.append("{} pierde su asiento de {} en el Cabildo ({}).".format(e["house"], OFFICE_ES.get(e["office"], e["office"]), e["why"]))
        elif k == "moved":
            out.append("En el Cabildo, {} propone: {}.".format(e["by"], e["text"]))
        elif k == "carried":
            out.append("El Cabildo aprueba la moción de {} ({} a {}): {}.".format(e["by"], e["ayes"], e["nays"], e["text"]))
        elif k == "failed":
            out.append("El Cabildo rechaza la moción de {}: {}.".format(e["by"], e["text"]))
        elif k == "lapsed":
            out.append("Con el Cabildo nuevo decae la moción de {}, que ya no tiene asiento: {}.".format(e["by"], e["text"]))
        elif k == "vetoed":
            out.append("El Gobernador veta lo que aprobó el Cabildo: {}.".format(e["text"]))
        elif k == "enacted":
            out.append("Entra en vigor por acuerdo del Cabildo: {}.".format(e["note"] or e["text"]))
        elif k == "tasa_lapsed":
            from c1600.sim.chronicle import _g                # the good by its name, not its id (here: chronicle imports this module)
            out.append("Vence la tasa del Cabildo sobre {}.".format(_g(e["good"])))
        elif k == "grant_ended" and e.get("lifted", True):
            out.append("Cumplido el plazo de lo concedido a la ciudad, el Gobernador vuelve a su regla ({}).".format(
                "la alcabala" if e["what"] == "TAX" else "el gasto en " + e["subject"]))
    return out
