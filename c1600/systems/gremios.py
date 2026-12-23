"""
c1600/systems/gremios.py — guilds of one trade (design doc, section 20).

A gremio is an agreement among makers of one good:
  * it sets a floor price (the *postura*);
  * while members keep the floor, the city's buying is shared equally among
    them instead of going to the cheapest seller first;
  * a member whose own PRICE order goes under the floor is in breach: it sells
    first, is fined on those takings (to the treasury) and, after
    GREMIO_MAX_BREACHES, is expelled and barred for GREMIO_BAN_TURNS.

This module holds state and rules only. Orders reach it through
agent_actions (GREMIO / JOIN / LEAVE), so every house, rule-driven, model-driven
or human, passes the same gates. The engine calls sweep(), settle() and
snapshot(); the market calls prepare() and shares().
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config

AT_FLOOR = 0.005     # tolerance when comparing a price with the floor


class Gremio:
    def __init__(self, good: str, floor: float, members: List[str], turn: int) -> None:
        self.good = good
        self.floor = float(floor)
        self.members: List[str] = list(members)
        self.since = turn
        self.breaches: Dict[str, int] = {}
        self.fines: Dict[str, float] = {}
        self.motion: Optional[dict] = None      # {"floor", "by", "agreed": [names], "turn"}

    def to_dict(self) -> dict:
        return {"good": self.good, "floor": round(self.floor, 2), "members": list(self.members),
                "since": self.since, "breaches": dict(self.breaches),
                "fines": {k: round(v, 1) for k, v in self.fines.items()},
                "motion": None if not self.motion else dict(self.motion, agreed=list(self.motion["agreed"]))}


class GremioBook:
    def __init__(self) -> None:
        self.gremios: Dict[str, Gremio] = {}
        self.proposals: Dict[str, dict] = {}     # good -> {"floor", "by", "turn", "declined": [names]}
        self.banned: Dict[tuple, int] = {}       # (good, name) -> turn the ban ends
        self.events: List[dict] = []             # since the last snapshot
        self.books: Dict[str, Dict[str, dict]] = {}   # good -> house -> what the guild's book holds on it (book_of)
        self._breach_now: Dict[tuple, bool] = {} # (good, name) seen under the floor this turn

    # ------------------------------------------------------------- orders
    def _event(self, turn: int, good: str, kind: str, by: str, text: str, **more: Any) -> str:
        self.events.append(dict({"turn": turn, "good": good, "kind": kind, "by": by, "text": text}, **more))
        return text

    def book_of(self, good: str) -> Dict[str, dict]:
        """The guild's book for one trade: per house, its breaches and fines, and the turn it left or was
        expelled. One entry per house, so it is bounded; it outlives the member's going and the guild's own
        dissolving, and a guild formed anew in the trade inherits it. Ruling A29 (3): the guild is the first body
        with a book of its own, and only its members may read it (the agent loop's tool will hold to that; the
        single-pass page does not show it, A31 (1))."""
        if not hasattr(self, "books"):           # a world saved before the book was kept
            self.books = {}
        return self.books.setdefault(good, {})

    def propose(self, name: str, good: str, floor: float, turn: int) -> str:
        g = self.gremios.get(good)
        if g is not None and g.motion and abs(g.motion["floor"] - floor) < 0.005:
            return self.join(name, good, turn)   # proposing the motion already open is agreeing to it
        if g is not None:                        # a member moves a new floor
            g.motion = {"floor": round(floor, 2), "by": name, "agreed": [name], "turn": turn}
            return self._event(turn, good, "motion", name,
                               "propone al gremio nueva postura de {:.2f}".format(floor))
        self.proposals[good] = {"floor": round(floor, 2), "by": name, "turn": turn, "declined": []}
        return self._event(turn, good, "proposal", name,
                           "propone formar gremio con postura de {:.2f}".format(floor))

    def join(self, name: str, good: str, turn: int) -> str:
        g = self.gremios.get(good)
        if g is not None and name in g.members:  # seconding a motion
            m = g.motion
            if name not in m["agreed"]:
                m["agreed"].append(name)
            if len(m["agreed"]) * 2 > len(g.members):
                old, g.floor, g.motion = g.floor, float(m["floor"]), None
                return self._event(turn, good, "floor", name,
                                   "el gremio mueve la postura: {:.2f} → {:.2f}".format(old, g.floor))
            return self._event(turn, good, "second", name, "apoya la nueva postura de {:.2f}".format(m["floor"]))
        if g is not None:
            g.members.append(name)
            return self._event(turn, good, "joined", name, "entra al gremio (postura {:.2f})".format(g.floor))
        p = self.proposals.pop(good)
        self.gremios[good] = Gremio(good, p["floor"], [p["by"], name], turn)
        return self._event(turn, good, "formed", name,
                           "acepta: queda formado el gremio con {} (postura {:.2f})".format(p["by"], p["floor"]))

    def decline(self, name: str, good: str) -> None:
        p = self.proposals.get(good)
        if p and name not in p["declined"]:
            p["declined"].append(name)

    def leave(self, name: str, good: str, turn: int) -> str:
        g = self.gremios[good]
        g.members.remove(name)
        text = self._event(turn, good, "left", name, "sale del gremio")
        self._dissolve_if_small(good, turn)
        return text

    def _dissolve_if_small(self, good: str, turn: int) -> None:
        g = self.gremios.get(good)
        if g is not None and len(g.members) < config.GREMIO_MIN_MEMBERS:
            del self.gremios[good]
            self._event(turn, good, "dissolved", "", "el gremio queda disuelto")

    def is_banned(self, name: str, good: str, turn: int) -> bool:
        return self.banned.get((good, name), 0) > turn

    # ------------------------------------------------------------- engine
    def sweep(self, agents: list, turn: int) -> None:
        """Start of turn: failed houses leave; stale proposals lapse."""
        alive = {getattr(a, "name", None) for a in agents if not getattr(a, "bankrupt", False)}
        for good in list(self.gremios):
            g = self.gremios[good]
            for n in [n for n in g.members if n not in alive]:
                g.members.remove(n)
                self._event(turn, good, "left", n, "sale del gremio por quiebra", why="ruin")
            self._dissolve_if_small(good, turn)
        for good in [k for k, p in self.proposals.items()
                     if turn - p["turn"] > config.GREMIO_PROPOSAL_TTL or p["by"] not in alive]:
            del self.proposals[good]

    def snapshot(self, turn: Optional[int] = None) -> dict:
        """The turn's guilds and events for the turn log. The guild's book takes the turn's breaches, leavings and
        expulsions here, stamped with `turn`, the log's own turn (the engine passes it), which is the turn the pair's
        marks give the same deed (relations); a LEAVE order's event carries the turn the order was given, the
        others the turn they were run (QA 2026-12-22, #184, finding 1). Without `turn`, each event's own."""
        ev, self.events = self.events, []
        for e in ev:
            if e.get("by") and e.get("kind") in ("breach", "expelled", "left"):
                entry = self.book_of(e["good"]).setdefault(e["by"], {"breaches": 0, "fines": 0.0})
                if e["kind"] == "breach":
                    entry["breaches"] += 1
                else:                                  # a house gone by ruin is entered as ruined, not as having left
                    entry["ruined" if e.get("why") == "ruin" else e["kind"]] = e["turn"] if turn is None else int(turn)
        return {"gremios": {k: g.to_dict() for k, g in self.gremios.items()},
                "books": {good: {n: dict(e, fines=round(e["fines"], 1)) for n, e in b.items()}
                          for good, b in getattr(self, "books", {}).items() if b},
                "proposals": {k: dict(p, declined=list(p["declined"])) for k, p in self.proposals.items()},
                "events": ev}

    # ------------------------------------------------------------- market
    def prepare(self, sell_orders: list, agent_by_id: Dict[Any, Any], turn: int) -> None:
        """Before clearing: a member's offer is lifted to the floor, unless the
        house itself ordered a price under it, which is a breach."""
        self._breach_now = {}
        if not self.gremios:
            return
        for o in sell_orders:
            g = self.gremios.get(o.resource)
            if g is None or getattr(o, "is_import", False):
                continue
            seller = agent_by_id.get(o.agent_id)
            name = getattr(seller, "name", None)
            if name not in g.members or o.ask_price >= g.floor * (1.0 - AT_FLOOR):
                continue
            ordered = [b.player_price_targets.get(g.good) for b in (getattr(seller, "buildings", None) or [])
                       if getattr(b, "player_price_targets", None)]
            if any(p is not None and p < g.floor * (1.0 - AT_FLOOR) for p in ordered):
                self._breach_now[(g.good, name)] = True
            else:
                o.ask_price = g.floor

    def shares(self, resource: str, offers: list, demand: float, agent_by_id: Dict[Any, Any]) -> Dict[int, float]:
        """The most each floor-keeping member may sell to the city this turn:
        what is left after cheaper sellers, split equally, spare shares passed on."""
        g = self.gremios.get(resource)
        if g is None:
            return {}
        lo, hi = g.floor * (1.0 - AT_FLOOR), g.floor * (1.0 + AT_FLOOR)
        at_floor = [o for o in offers if lo <= o.ask_price <= hi
                    and getattr(agent_by_id.get(o.agent_id), "name", None) in g.members]
        if len(at_floor) < 2:
            return {}
        left = max(0.0, demand - sum(o.quantity for o in offers if o.ask_price < lo))
        caps: Dict[int, float] = {}
        todo = sorted(at_floor, key=lambda o: o.quantity)
        while todo:
            share = left / len(todo)
            o = todo.pop(0)
            caps[id(o)] = min(o.quantity, share)
            left -= caps[id(o)]
        return caps

    def settle(self, trades: list, agents: list, governor: Any, turn: int) -> None:
        """After clearing: fine what was sold under the floor; expel the incorrigible."""
        for (good, name) in list(self._breach_now):
            g = self.gremios.get(good)
            if g is None or name not in g.members:
                continue
            under = sum(tr.quantity * tr.price for tr in trades
                        if tr.resource == good and tr.seller == name and tr.price < g.floor * (1.0 - AT_FLOOR))
            if under <= 0:
                continue
            seller = next((a for a in agents if getattr(a, "name", None) == name), None)
            fine = round(min(max(0.0, getattr(seller, "gold", 0.0)), under * config.GREMIO_BREACH_FINE_RATE), 2)
            if seller is not None and fine > 0:
                seller.gold -= fine
                governor.treasury += fine          # stays inside the city: no outside flow
            g.breaches[name] = g.breaches.get(name, 0) + 1
            g.fines[name] = g.fines.get(name, 0.0) + fine
            self.book_of(good).setdefault(name, {"breaches": 0, "fines": 0.0})["fines"] += fine
            self._event(turn, good, "breach", name,
                        "vendió bajo la postura ({:.0f} PoE); multa de {:.0f} PoE".format(under, fine))
            if g.breaches[name] >= config.GREMIO_MAX_BREACHES:
                g.members.remove(name)
                self.banned[(good, name)] = turn + config.GREMIO_BAN_TURNS
                self._event(turn, good, "expelled", name, "expulsado del gremio por reincidente")
                self._dissolve_if_small(good, turn)
        self._breach_now = {}
