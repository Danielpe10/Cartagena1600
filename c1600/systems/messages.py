"""
c1600/systems/messages.py — what agents say to one another (docs/agents/AGENT_ARCHITECTURE_REVIEW.md, step 4).

Kinds:
  OFFER   terms the engine can carry out if the other side ACCEPTs:
            GREMIO <good> <floor>   form (or join) a guild at that floor price
            SELL <good> <qty> <price>   the sender sells, the recipient buys, once
            BUY  <good> <qty> <price>   the sender buys, the recipient sells, once
  ACCEPT  an open offer addressed to you: the engine carries it out, through the gates
  REJECT  an open offer addressed to you
  SAY     words only; recorded, shown to the recipient as an interested party's words

State and bookkeeping only. Orders arrive through agent_actions (the same gates as
every other order); execution of accepted terms lives there too.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config

MAX_WORDS = 220


def clean_words(text: Any) -> str:
    t = " ".join(str(text or "").replace("\x00", " ").split())
    return t[:MAX_WORDS].replace('"', "'")       # shown inside double quotes in the reader's briefing


def terms_text(t: Optional[dict]) -> str:
    if not t:
        return ""
    v = t.get("verb")
    if v == "GREMIO":
        return "GREMIO {} postura {:g}".format(t["good"], t["floor"])
    if v == "MARRY":
        return "MARRY hijo de {} con hija de la otra casa, dote {:g}".format(t["son_of"], t["dowry"])
    if v == "BRIBE":
        return "BRIBE {:g} pesos por romper el acta #{} del fiel ejecutor".format(t["amount"], t["acta"])
    if v == "INTEL":
        from c1600.systems import intel
        return intel.terms_text(t)
    if v in ("SELL", "BUY"):
        return "{} {} {:g} a {:g} la pieza".format(v, t["good"], t["qty"], t["price"])
    if v in ("LOAN", "BORROW"):
        return "{} {:g} pesos al {:g}% por vuelta, a {} vueltas".format(v, t["amount"], round(t["rate"] * 100, 2), t["turns"])
    return str(v)


class MessageBook:
    def __init__(self) -> None:
        self.next_id = 1
        self.open: Dict[int, dict] = {}        # offers awaiting an answer
        self.log: List[dict] = []              # every message, most recent last (capped)
        self.events: List[dict] = []           # since the last snapshot
        self.said_this_turn: Dict[str, int] = {}
        self._turn = -1

    def _count_turn(self, turn: int) -> None:
        if turn != self._turn:
            self._turn, self.said_this_turn = turn, {}

    def sent_this_turn(self, name: str, turn: int) -> int:
        self._count_turn(turn)
        return self.said_this_turn.get(name, 0)

    def post(self, turn: int, kind: str, frm: str, to: str, terms: Optional[dict] = None,
             words: str = "", ref: Optional[int] = None, outcome: str = "") -> dict:
        self._count_turn(turn)
        m = {"id": self.next_id, "turn": turn, "kind": kind, "from": frm, "to": to,
             "terms": dict(terms) if terms else None, "terms_text": terms_text(terms),
             "words": clean_words(words), "ref": ref, "outcome": outcome, "answered": None}
        self.next_id += 1
        self.said_this_turn[frm] = self.said_this_turn.get(frm, 0) + 1
        if kind == "OFFER":
            self.open[m["id"]] = m
        self.log = (self.log + [m])[-200:]
        self.events.append(dict(m))
        return m

    def close(self, mid: int, outcome: str, turn: int, note: str = "") -> Optional[dict]:
        m = self.open.pop(mid, None)
        if m is None:
            return None
        m.update({"outcome": outcome, "answered": turn, "note": note})
        self.events.append({"id": mid, "turn": turn, "kind": "OUTCOME", "from": m["to"], "to": m["from"],
                            "terms_text": m["terms_text"], "outcome": outcome, "note": note})
        return m

    def offers_to(self, name: str) -> List[dict]:
        return [m for m in self.open.values() if m["to"] == name]

    def open_from(self, name: str) -> List[dict]:
        return [m for m in self.open.values() if m["from"] == name]

    def sweep(self, alive: set, turn: int) -> None:
        for mid, m in list(self.open.items()):
            if turn - m["turn"] > config.MSG_OFFER_TTL or m["from"] not in alive or m["to"] not in alive:
                self.close(mid, "lapsed", turn)

    def snapshot(self) -> dict:
        ev, self.events = self.events, []
        return {"open": [dict(m) for m in self.open.values()], "recent": [dict(m) for m in self.log[-30:]], "events": ev}
