"""
c1600/systems/intel.py — what agents know of one another, what they sell, and whether it was true
(docs/core/INTEL_AND_LIES.md; docs/agents/AGENTS_AND_WORLD.md, line B).

Three things, all bookkeeping, none of them a model call:

  SPY     a house pays to have another house's books looked into. It learns the true figures
          as of that turn (cash, stock, price). The target may find out who asked.
  CLAIM   a statement of fact about a house (its price, its stock, its cash). It rides on a
          letter (SAY) or is sold (INTEL). The engine checks it against the real books at the
          moment it is made, and says nothing.
  AUDIT   a few turns later, news arrives, as it did by ship: the recipient is told the figure
          it was given and the figure the books held that turn. Figures only, no verdict.

Lying is never refused. A false claim is a legal move; the gates check shape, standing and rate,
never truth. What the engine adds is the record: the pair ledger counts claims that matched and
claims that did not, so trust is learned from the record and not handed out.

This module imports nothing from the simulation. The caller supplies two small functions:
    truth(name, fact, good) -> float | None      one figure from the real books (None: unknown)
    look(name) -> {"GOLD": x, "STOCK": {good: n}, "PRICE": {good: p}} | None
It draws no numbers from the simulation's dice, so a run is identical with or without it.
"""
from __future__ import annotations

import hashlib
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    from c1600.sim import config
except Exception:                                    # pragma: no cover - stand-alone use
    config = None

FACTS = {"PRICE": "precio", "STOCK": "existencias", "GOLD": "caja"}

DEFAULTS = {
    "INTEL_REVEAL_TURNS": 3,        # turns before the recipient is told what the books held
    "INTEL_TOLERANCE": 0.20,        # a claim within this share of the figure (or 1 unit) matches
    "INTEL_MAX_CLAIMS_PER_TURN": 3,
    "INTEL_MAX_PRICE": 300.0,       # most a report may be sold for
    "SPY_COST": 40.0,               # pesos, paid by the caller to the households (informants)
    "SPY_DETECT": 0.25,             # chance the target learns who asked
    "SPY_COOLDOWN": 3,              # turns before the same house may look at the same target again
}


def _cfg(name: str):
    return getattr(config, name, DEFAULTS[name]) if config is not None else DEFAULTS[name]


def matches(said: float, was: float) -> bool:
    """A claim matches when it is within tolerance of the figure, or within one unit."""
    return abs(said - was) <= max(1.0, _cfg("INTEL_TOLERANCE") * abs(was))


def _num(x: Any) -> Optional[float]:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) != float("inf") else None


def phrase(fact: str, good: str, value: float, label: Callable[[str], str] = lambda g: g) -> str:
    if fact == "PRICE":
        return "sold {} at {:g}".format(label(good), value)
    if fact == "STOCK":
        return "held {:g} of {}".format(value, label(good))
    return "held {:g} pesos in cash".format(value)


def phrase_es(fact: str, good: str, value: float) -> str:
    if fact == "PRICE":
        return "vendía {} a {:g}".format(good, value)
    if fact == "STOCK":
        return "tenía {:g} de {}".format(value, good)
    return "tenía {:g} pesos en caja".format(value)


def _round_fact(fact: str, x: Optional[float]) -> Optional[float]:
    return None if x is None else round(x, {"GOLD": 0, "STOCK": 1}.get(fact, 2))


def terms_text(t: dict) -> str:
    return "INTEL sobre {}: {} {}{} por {:g} pesos".format(
        t["about"], FACTS.get(t["fact"], t["fact"]), (t.get("good") + " ") if t.get("good") else "",
        "= {:g}".format(t["value"]), t["price"])


class IntelBook:
    def __init__(self, seed: int = 0) -> None:
        self.seed = int(seed)
        self.next_id = 1
        self.claims: List[dict] = []                  # every claim, capped; the truth stays in here
        self.received: Dict[str, List[dict]] = {}     # holder -> what it was told (latest few)
        self.learned: Dict[str, Dict[str, dict]] = {} # holder -> target -> report from its own inquiry
        self.watched: Dict[str, List[dict]] = {}      # target -> who was found asking after it
        self.audits: List[dict] = []                  # revealed claims, capped
        self.events: List[dict] = []                  # since the last snapshot
        self._turn = -1
        self._said: Dict[str, int] = {}
        self._spied: Dict[str, int] = {}
        self._last_spy: Dict[Tuple[str, str], int] = {}

    # ---- housekeeping ------------------------------------------------------------------
    def _count_turn(self, turn: int) -> None:
        if turn != self._turn:
            self._turn, self._said = turn, {}

    def _roll(self, turn: int, by: str, target: str) -> float:
        """A number in [0,1) that depends only on seed, turn and names: never the simulation's dice."""
        h = hashlib.sha256("{}|{}|{}|{}".format(self.seed, turn, by, target).encode()).hexdigest()
        return int(h[:8], 16) / 16 ** 8

    # ---- gates (shape, standing, rate): never truth --------------------------------------
    def check(self, turn: int, by: str, to: str, about: str, fact: str, good: str, value: Any,
              alive: set, channel: str = "SAY") -> Tuple[Optional[str], str]:
        """Shape, standing, legality and rate. Reads the books, writes nothing (safe to call from a dry run)."""
        if fact not in FACTS:
            return "shape", "hecho desconocido: {} (use PRICE, STOCK o GOLD)".format(fact)
        if fact in ("PRICE", "STOCK") and not good:
            return "shape", "{} necesita un bien".format(fact)
        v = _num(value)
        if v is None or v < 0:
            return "shape", "el valor debe ser un número no negativo"
        if about not in alive:
            return "standing", "casa desconocida o quebrada: {}".format(about)
        if about == to:
            return "legality", "no se informa a una casa de sus propios libros"
        if channel == "INTEL" and about == by:
            return "legality", "un informe en venta trata de otra casa"
        if (self._said.get(by, 0) if self._turn == turn else 0) >= _cfg("INTEL_MAX_CLAIMS_PER_TURN"):
            return "rate", "ya hizo {} afirmaciones esta vuelta".format(_cfg("INTEL_MAX_CLAIMS_PER_TURN"))
        return None, ""

    # ---- claims ----------------------------------------------------------------------------
    def claim(self, turn: int, by: str, to: str, about: str, fact: str, good: str, value: float,
              truth: Callable[[str, str, str], Optional[float]], alive: set,
              channel: str = "SAY", price: float = 0.0) -> Tuple[Optional[dict], str, str]:
        """Record a claim. Returns (claim, gate, why); the verdict stays inside the book."""
        gate, why = self.check(turn, by, to, about, fact, good, value, alive, channel)
        if gate:
            return None, gate, why
        self._count_turn(turn)
        value = float(value)
        was = _round_fact(fact, truth(about, fact, good if fact != "GOLD" else ""))
        c = {"id": self.next_id, "turn": turn, "by": by, "to": to, "about": about, "fact": fact,
             "good": good if fact != "GOLD" else "", "value": value, "channel": channel, "price": float(price),
             "was": was, "ok": None if was is None else matches(value, was),
             "reveal_at": turn + int(_cfg("INTEL_REVEAL_TURNS")), "revealed": False}
        self.next_id += 1
        self._said[by] = self._said.get(by, 0) + 1
        self.claims = (self.claims + [c])[-400:]
        self.received[to] = (self.received.get(to, []) + [{
            "id": c["id"], "turn": turn, "from": by, "about": about, "fact": fact, "good": c["good"],
            "value": value, "channel": channel, "price": float(price), "audited": False}])[-8:]
        self.events.append({"kind": "CLAIM", "id": c["id"], "turn": turn, "by": by, "to": to, "about": about,
                            "fact": fact, "good": c["good"], "value": value, "channel": channel, "price": float(price)})
        return c, "", ""

    def sell(self, turn: int, seller: str, buyer: str, terms: dict,
             truth: Callable[[str, str, str], Optional[float]], alive: set,
             pay: Callable[[str, str, float, int], Tuple[bool, str]]) -> Tuple[bool, str, str]:
        """Carry out an accepted INTEL offer. `pay(buyer, seller, amount, turn)` moves the money through
        the caller's gates (alcabala and all); nothing is recorded unless it succeeds."""
        price = _num(terms.get("price"))
        if price is None or price < 0 or price > _cfg("INTEL_MAX_PRICE"):
            return False, "shape", "el precio de un informe va de 0 a {:g}".format(_cfg("INTEL_MAX_PRICE"))
        gate, why = self.check(turn, seller, buyer, terms.get("about"), terms.get("fact"), terms.get("good", ""),
                               terms.get("value"), alive, "INTEL")
        if gate:
            return False, gate, why
        ok, msg = pay(buyer, seller, price, turn)
        if not ok:
            return False, "means", msg
        c, gate, why = self.claim(turn, seller, buyer, terms["about"], terms["fact"], terms.get("good", ""),
                                  terms["value"], truth, alive, "INTEL", price)
        return True, "", "{} vende a {} un informe sobre {} ({:g} pesos)".format(seller, buyer, terms["about"], price)

    # ---- inquiries -------------------------------------------------------------------------
    def spy(self, turn: int, by: str, target: str, look: Callable[[str], Optional[dict]],
            alive: set) -> Tuple[Optional[dict], str, str]:
        """Have another house's books looked into. Returns (report, gate, why). The caller charges SPY_COST."""
        self._count_turn(turn)
        if target == by or target not in alive:
            return None, "standing", "casa desconocida o quebrada: {}".format(target)
        if self._spied.get(by) == turn:
            return None, "rate", "ya mandó averiguar a alguien esta vuelta"
        last = self._last_spy.get((by, target))
        if last is not None and turn - last < _cfg("SPY_COOLDOWN"):
            return None, "rate", "averiguó sobre {} hace {} vuelta(s); espere".format(target, turn - last)
        snap = look(target)
        if not snap:
            return None, "means", "no se pudo averiguar nada de {}".format(target)
        self._spied[by] = turn
        self._last_spy[(by, target)] = turn
        report = {"about": target, "turn": turn, "facts": snap}
        self.learned.setdefault(by, {})[target] = report
        detected = self._roll(turn, by, target) < _cfg("SPY_DETECT")
        if detected:
            self.watched[target] = (self.watched.get(target, []) + [{"turn": turn, "by": by}])[-3:]
        self.events.append({"kind": "SPY", "turn": turn, "by": by, "target": target, "detected": detected})
        return report, "", ""

    # ---- news arrives ----------------------------------------------------------------------
    def reveal(self, turn: int) -> int:
        """Tell each recipient what the books held on the turn it was told. Figures only."""
        n = 0
        for c in self.claims:
            if c["revealed"] or c["reveal_at"] > turn:
                continue
            c["revealed"] = True
            for r in self.received.get(c["to"], []):
                if r["id"] == c["id"]:
                    r["audited"] = True
            if c["ok"] is None:
                continue
            a = {"claim": c["id"], "claim_turn": c["turn"], "turn": turn, "by": c["by"], "to": c["to"],
                 "about": c["about"], "fact": c["fact"], "good": c["good"], "said": c["value"], "was": c["was"],
                 "ok": c["ok"], "channel": c["channel"], "price": c["price"]}
            self.audits = (self.audits + [a])[-60:]
            self.events.append(dict(a, kind="AUDIT"))
            n += 1
        return n

    def snapshot(self) -> dict:
        ev, self.events = self.events, []
        return {"events": ev, "audits": [dict(a) for a in self.audits[-20:]],
                "received": {k: [dict(r) for r in v] for k, v in self.received.items()},
                "learned": {k: {t: dict(r) for t, r in v.items()} for k, v in self.learned.items()},
                "watched": {k: [dict(w) for w in v] for k, v in self.watched.items()}}


# ---- what an agent reads (engine-written facts; no advice, no verdicts) ---------------------------
def lines_for(snap: dict, name: str, label: Callable[[str], str] = lambda g: g, limit: int = 4) -> List[str]:
    out: List[str] = []
    mine = [a for a in (snap or {}).get("audits") or [] if a["to"] == name][-limit:]
    if mine:
        out.append("What you were told, and what the books showed that turn (figures only; judge for yourself):")
        for a in mine:
            out.append("  turn {}: {} told you {} {}{}; the books of that turn said {:g}.".format(
                a["claim_turn"], a["by"], a["about"], phrase(a["fact"], a["good"], a["said"], label),
                " (you paid {:g})".format(a["price"]) if a["price"] else "", a["was"]))
    open_ = [r for r in (snap or {}).get("received", {}).get(name, []) if not r["audited"]][-limit:]
    if open_:
        out.append("Told to you, not yet checked:")
        for r in open_:
            out.append("  turn {}: {} says {} {}{}.".format(
                r["turn"], r["from"], r["about"], phrase(r["fact"], r["good"], r["value"], label),
                " (you paid {:g})".format(r["price"]) if r["price"] else ""))
    mine_l = (snap or {}).get("learned", {}).get(name) or {}
    if mine_l:
        out.append("What your own inquiries found (true as of the turn shown):")
        for t, rep in sorted(mine_l.items(), key=lambda kv: -kv[1]["turn"])[:3]:
            f = rep["facts"]
            bits = ["cash {:.0f}".format(f["GOLD"])] if "GOLD" in f else []
            bits += ["{} in store {:g}".format(label(g), n) for g, n in sorted((f.get("STOCK") or {}).items())[:3]]
            bits += ["{} at {:g}".format(label(g), p) for g, p in sorted((f.get("PRICE") or {}).items())[:3]]
            out.append("  {} (turn {}): {}.".format(t, rep["turn"], "; ".join(bits) or "nothing of note"))
    w = (snap or {}).get("watched", {}).get(name) or []
    if w:
        from c1600.sim.glossary import names                          # capped: the briefing has a bound
        from c1600.sim import config
        out.append("Found asking after your books: {}.".format(names(["{} (turn {})".format(x["by"], x["turn"]) for x in reversed(w)],
                                                                    config.BRIEFING_MAX_RECORDS, "; ")))
    return out


# ---- two small adapters for the files that own them (relations, chronicle) -------------------------
def relation_counts(e: dict) -> Optional[Tuple[str, str, str, str]]:
    """(actor, other, what, text) for relations.RelationBook._count, or None. Undetected inquiries are not counted."""
    if e.get("kind") == "AUDIT":
        return (e["by"], e["to"], "told_true" if e["ok"] else "told_false",
                "le dijo que {} {}; los libros decían {:g}".format(e["about"], phrase_es(e["fact"], e["good"], e["said"]), e["was"]))
    if e.get("kind") == "SPY" and e.get("detected"):
        return e["by"], e["target"], "spied_on", "mandó averiguar sus libros"
    return None


def intel_parts(them: dict, me: dict) -> List[tuple]:
    """(kind, text) parts for the 'Who you deal with' line of one pair: counts only. The kind names the part when
    the line has no room for its counts (relations.lines_for)."""
    parts = []
    a, b = int(them.get("told_true", 0)), int(them.get("told_false", 0))
    if a + b:
        parts.append(("its word checked",
                      "of {} things it told you that were later checked, {} matched the books and {} did not".format(a + b, a, b)))
    if them.get("spied_on"):
        parts.append(("its spying", "it had your books looked into {} time(s)".format(int(them["spied_on"]))))
    if me.get("spied_on"):
        parts.append(("your spying", "you were found looking into its books {} time(s)".format(int(me["spied_on"]))))
    return parts


def intel_summary(them: dict, me: dict) -> List[str]:
    """Parts for the 'Who you deal with' line of one pair: counts only."""
    return [text for _kind, text in intel_parts(them, me)]


def chronicle_lines(events: List[dict]) -> List[str]:
    """Spanish lines for the chronicle, from the record only. A claim that matched is not news."""
    out = []
    for e in events or []:
        if e.get("kind") == "AUDIT" and not e.get("ok"):
            out.append("Los libros de {} no concuerdan con lo que {} le había dicho a {}: {:g} contra {:g}.".format(
                e["about"], e["by"], e["to"], e["said"], e["was"]))
        elif e.get("kind") == "SPY" and e.get("detected"):
            out.append("Se supo que {} mandó averiguar los libros de {}.".format(e["by"], e["target"]))
    return out
