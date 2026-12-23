"""
c1600/systems/cards.py — a house's public card (ruling A29 (2); docs/agents/AGENT_LITERATURE_REVIEW.md §2.4).

The card has two parts:
  the engine's   what the house makes, what its works take, and what it holds: its buildings, by kind, good, name,
                 condition and material. Written from the buildings each turn, so it cannot be false. Only what the
                 city can see: never cash or stock, which are private (A32).
  the house's    one line on what it seeks, written by the SEEK order. Never checked against the books: lying is a
                 legal move, as in docs/core/INTEL_AND_LIES.md; every line is kept, with the turn it was written.

State and bookkeeping only. The order arrives through agent_actions (the same gates as every other order). The
single-pass page does not show the card (A31 (1)); the agent loop's tools will. A failed house has no card. The lines
are kept by the house's name, as the pairs' marks are (relations.py): a chain re-founded under the same name carries
the lines of the house that failed.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config
from c1600.systems import messages, obras

# what a building makes and what it takes, by stage (an aljibe is a farm by stage; a bodega makes nothing)
_MAKES = {"farm": "raw", "mill": "intermediate", "workshop": "finished"}
_TAKES = {"mill": "raw", "workshop": "intermediate"}


def _good(b: Any, table: Dict[str, str]) -> Optional[str]:
    attr = table.get(obras.kind_of(b))
    chain = getattr(b, "chain", None)
    return getattr(chain, attr, None) if attr and chain is not None else None


def engine_part(agent: Any) -> dict:
    """What the engine writes on a house's card: {"makes", "takes", "holds"}. A ruin is held but makes nothing."""
    holds, makes, takes = [], set(), set()
    for b in getattr(agent, "buildings", None) or []:
        good, cond = _good(b, _MAKES), obras.condition_of(b)
        holds.append({"kind": obras.kind_of(b), "name": obras.place_of(b), "good": good,
                      "condition": cond, "material": obras.material_of(b)})
        if cond != "razed":
            if good:
                makes.add(good)
            if _good(b, _TAKES):
                takes.add(_good(b, _TAKES))
    return {"makes": sorted(makes), "takes": sorted(takes), "holds": holds}


class CardBook:
    """The houses' own lines (what each seeks), and every line each has written."""

    def __init__(self) -> None:
        self.lines: Dict[str, List[dict]] = {}     # house -> [{turn, text}], oldest first, capped at BOOK_MAX_ENTRIES
        self.events: List[dict] = []               # lines written since the last snapshot

    def seeks(self, house: str) -> Optional[dict]:
        """The house's line now, {turn, text}, or None if it has written none."""
        kept = self.lines.get(house)
        return dict(kept[-1]) if kept else None

    def lines_of(self, house: str) -> List[dict]:
        return [dict(x) for x in self.lines.get(house, [])]

    def write(self, house: str, text: Any, turn: int) -> tuple:
        """SEEK: (True, the line as kept) or (False, why not, the gate). One line a turn; the words are cleaned
        as a letter's are and cut to CARD_SEEK_MAX_CHARS. Never checked against the books."""
        line = messages.clean_words(text)[:int(config.CARD_SEEK_MAX_CHARS)].strip()
        if not line:
            return False, "SEEK necesita una línea: qué busca su casa", "shape"
        kept = self.lines.setdefault(house, [])
        if kept and kept[-1]["turn"] == turn:
            return False, "ya escribió su línea esta vuelta", "rate"
        kept.append({"turn": turn, "text": line})
        del kept[:-int(config.BOOK_MAX_ENTRIES)]
        self.events.append({"turn": turn, "house": house, "text": line})
        return True, line, "passed"

    def snapshot(self, agents: List[Any]) -> dict:
        """The turn log's "cards": every live house's card, and the lines written this turn. Copies throughout."""
        cards = {}
        for a in agents:
            if getattr(a, "bankrupt", False):
                continue
            card = engine_part(a)
            now = self.seeks(a.name)
            card["seeks"] = now["text"] if now else None
            card["seeks_since"] = now["turn"] if now else None
            cards[a.name] = card
        out = {"cards": cards, "events": [dict(e) for e in self.events]}
        self.events = []
        return out


def book(sim: Any) -> CardBook:
    """The city's card book; a world saved before the cards gets an empty one."""
    b = getattr(sim, "cards", None)
    if b is None:
        b = CardBook()
        sim.cards = b
    return b
