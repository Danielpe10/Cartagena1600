"""
c1600/systems/petitions.py — what houses ask of the Governor (design doc, section 22).

A petition is a structured request: the house names the exact order it wants the
Governor to give (TAX 5%, TARIFF cloth 30%, CAP guards 20). The Governor answers
by giving such an order (granted, in full or in part) or with DENY <house>.
Unanswered petitions lapse. State and rules only; orders arrive through
agent_actions, so houses and Governor pass the same gates as everyone.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config


class PetitionBook:
    def __init__(self) -> None:
        self.open: Dict[str, dict] = {}     # house -> {"turn", "verb", "subject", "want", "base", "text"}
        self.closed: List[dict] = []        # most recent last
        self.events: List[dict] = []        # since the last snapshot

    def _close(self, house: str, turn: int, outcome: str, note: str = "") -> dict:
        p = self.open.pop(house)
        p.update({"house": house, "outcome": outcome, "answered": turn, "note": note})
        self.closed = (self.closed + [p])[-30:]
        self.events.append({"turn": turn, "house": house, "kind": outcome, "text": p["text"], "note": note})
        return p

    def file(self, house: str, verb: str, subject: str, want: Optional[float], base: Optional[float],
             text: str, turn: int) -> None:
        self.open[house] = {"turn": turn, "verb": verb, "subject": subject, "want": want, "base": base, "text": text}
        self.events.append({"turn": turn, "house": house, "kind": "filed", "text": text, "note": ""})

    def deny(self, house: str, turn: int) -> dict:
        return self._close(house, turn, "denied")

    def resolve(self, verb: str, subject: str, new: Optional[float], turn: int) -> List[str]:
        """The Governor gave an order: every open petition on that matter is answered by it."""
        done = []
        for house in [h for h, p in self.open.items() if p["verb"] == verb and p["subject"] == subject]:
            p = self.open[house]
            want, base = p["want"], p["base"]
            if want is None or new is None:
                outcome = "granted" if want is None and new is None else "denied"
            elif abs(new - want) <= 1e-6 or (base is not None and (new - want) * (base - want) <= 0):
                outcome = "granted"                       # reached or passed what was asked
            elif base is not None and abs(new - want) < abs(base - want):
                outcome = "granted in part"
            else:
                outcome = "denied"
            self._close(house, turn, outcome, "now {}".format("rule" if new is None else round(new, 4)))
            done.append("{}: {}".format(house, outcome))
        return done

    def sweep(self, alive: set, turn: int) -> None:
        for house in [h for h, p in self.open.items()
                      if h not in alive or turn - p["turn"] > config.GOV_PETITION_TTL]:
            self._close(house, turn, "lapsed")

    def snapshot(self) -> dict:
        ev, self.events = self.events, []
        return {"open": {h: dict(p) for h, p in self.open.items()}, "closed": [dict(p) for p in self.closed[-8:]],
                "events": ev}
