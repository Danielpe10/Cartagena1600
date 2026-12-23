"""
c1600/systems/cards.py — a house's public card (ruling A29 (2); docs/agents/AGENT_LITERATURE_REVIEW.md §2.4).

The card has two parts:
  the engine's   what the house makes, what its works take, and what it holds: its buildings, by kind, good, name,
                 condition and material. Written from the buildings each turn, so it cannot be false. Only what the
                 city can see: never cash or stock, which are private (A32).
  the house's    one line on what it seeks, written by the SEEK order. Never checked against the books: lying is a
                 legal move, as in docs/core/INTEL_AND_LIES.md. Each line is an event in the turn log once, and the
                 book keeps each house's latest BOOK_MAX_ENTRIES lines.

A line is stamped with the turn of the log it first appears in, as the guild's, the Cabildo's and the family's books
stamp a deed (QA 2026-12-23, #196, F9); the decision record keeps the turn the order was given.

Every house in the city's agents has a card while it stands: the rule houses and the cast. The player's house is not
among them, and has none yet. A failed house has none. The lines are kept by the house's name, as the pairs' marks are
(relations.py): a chain re-founded under the same name carries the lines of the house that failed.

State and bookkeeping only. The order arrives through agent_actions (the same gates as every other order). The
single-pass page does not show the card (A31 (1)); the agent loop's tools will.
"""
from __future__ import annotations

import unicodedata
from typing import Any, Dict, List, Optional

from c1600.sim import config
from c1600.systems import messages, obras

# what a building makes and what it takes, by stage (an aljibe is a farm by stage; a bodega makes nothing). The same
# tables as agent_actions._OUTPUT_ATTR and _INPUT_ATTR, which this layer may not import.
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


_DROPPED = ("Cc", "Cf", "Cs", "Co", "Cn")   # control, format, lone surrogate, private use, unassigned


def clean_line(text: Any) -> str:
    """A line as the card keeps it: a letter's cleaning, less every control and format character (an escape, a
    right-to-left mark; QA 2026-12-23, #196, F5) and every character a turn log cannot write as UTF-8 (a lone
    surrogate; round 2, N2), and less one pair of quotes that wraps the whole line, a quote inside it kept (round 2,
    N1); cut to CARD_SEEK_MAX_CHARS."""
    t = "".join(" " if unicodedata.category(ch) in _DROPPED else ch for ch in str(text or ""))
    t = messages.clean_words(t).strip()             # double quotes are single ones from here
    if len(t) >= 2 and t[0] == t[-1] == "'":
        t = t[1:-1].strip()
    return t[:int(config.CARD_SEEK_MAX_CHARS)].strip()


class CardBook:
    """The houses' own lines (what each seeks): each house's latest BOOK_MAX_ENTRIES."""

    def __init__(self) -> None:
        self.lines: Dict[str, List[dict]] = {}     # house -> [{turn, given, text}], oldest first
        self.events: List[tuple] = []              # (house, line) written since the last snapshot; the same dicts

    def seeks(self, house: str) -> Optional[dict]:
        """The house's line now, {turn, text}, or None if it has written none. turn is None until the line is in a log."""
        kept = self.lines.get(house)
        return {"turn": kept[-1]["turn"], "text": kept[-1]["text"]} if kept else None

    def lines_of(self, house: str) -> List[dict]:
        return [dict(x) for x in self.lines.get(house, [])]

    def write(self, house: str, text: Any, turn: int) -> tuple:
        """SEEK at turn `turn`: (True, the line as kept, "passed") or (False, why not, the gate). One line a turn."""
        line = clean_line(text)
        if not line:
            return False, "SEEK necesita una línea: qué busca su casa", "shape"
        kept = self.lines.setdefault(house, [])
        if kept and kept[-1]["given"] == turn:
            return False, "ya escribió su línea esta vuelta", "rate"
        entry = {"turn": None, "given": turn, "text": line}
        kept.append(entry)
        del kept[:-int(config.BOOK_MAX_ENTRIES)]
        self.events.append((house, entry))
        return True, line, "passed"

    def snapshot(self, agents: List[Any], turn: int) -> dict:
        """The turn log's "cards" for turn `turn`: every standing house's card, and the lines written since the last
        log, stamped with this turn. Copies throughout."""
        for _, e in self.events:
            e["turn"] = turn
        cards = {}
        for a in agents:
            if getattr(a, "bankrupt", False):
                continue
            card = engine_part(a)
            now = self.seeks(a.name)
            card["seeks"] = now["text"] if now else None
            card["seeks_since"] = now["turn"] if now else None
            cards[a.name] = card
        events = [{"turn": turn, "house": h, "text": e["text"]} for h, e in self.events]
        self.events = []
        return {"cards": cards, "events": events}


def book(sim: Any) -> CardBook:
    """The city's card book; a world saved before the cards gets an empty one."""
    b = getattr(sim, "cards", None)
    if b is None:
        b = CardBook()
        sim.cards = b
    return b
