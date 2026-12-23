# -*- coding: utf-8 -*-
"""c1600/brain/loop_tools.py -- the tools a house reaches for before it orders (the agent loop, step L1).

docs/agents/AGENT_LOOP_DESIGN.md §5 (ruled A31). A `Desk` is what one house can reach for one decision:

    read        books     its own figures over the last turns
                orders    its own orders of one kind, each with the gates' answer, and how many
                market    one good's price and trade, and who sold it at what price (the plaza is public)
                house     another house's public face: its buildings, what it sells and asks, its office, letters
                rules     what one order does, who may give it, and its limits (the verb table)
                affairs   its own standing business: petitions, household, its record with other houses, intel
    look ahead  check     what the gates would do with some orders now (the preview: nothing is kept)
                project   some orders played a few turns ahead on a copy of the city, on cash and worth

The read tools answer from the play's books (c1600/brain/books.py) up to the turn the house was woken on. The two
that look ahead go through the hooks the host wires (agent_actions.wire: on_preview, on_project): the brain still has
no way into the simulation but its hooks. No tool returns another house's cash, worth, stock, hands or ledgers
(ruling A31, 5); the model never writes SQL (A31, 3). An order that reaches another house (an OFFER, an ACCEPT, a
GIFT...) makes the gates or the copy's play consult that house's books, so its yes or no is a probe: each one costs a
look of the decision's (A32). The host sets `probe_room` to the looks left; a call that would go past it is refused. Every call answers a JSON-able dict and never raises: a bad
argument comes back as {"error": ...}, which the model reads and may correct. Standard library only."""
from typing import Any, Callable, Dict, List, Optional

from c1600.sim import config

# the limits are config's (LOOP_READ_MAX_TURNS, LOOP_ROWS_MAX, AGENT_PROJECT_MAX_TURNS), read when used

BOOK_FIGURES = ("cash", "worth", "hands", "takings", "costs", "mando", "honra", "sombra")
GOOD_FIGURES = ("made", "sold", "stock", "price")
_HOUSE_COLUMN = {"cash": "cash", "worth": "worth", "hands": "hands", "takings": "revenue", "costs": "cost",
                 "mando": "mando", "honra": "honra", "sombra": "sombra"}
_GOOD_COLUMN = {"made": "made", "sold": "sold", "stock": "stock", "price": "ask"}
_PROBE_NOTE = ("Each order that reaches another house (an offer, an answer to a letter, a gift, a vote...) costs one of "
               "your looks.")


def _num(v: Any) -> Any:
    return round(float(v), 2) if isinstance(v, (int, float)) and not isinstance(v, bool) else v


class Desk:
    """One house's tools for one decision. `turn` is the turn it was woken on: the books are read up to it."""

    def __init__(self, house: str, turn: int, books: Any, on_preview: Optional[Callable] = None,
                 on_project: Optional[Callable] = None, order_schema: Optional[dict] = None,
                 affairs: Optional[Dict[str, List[str]]] = None):
        self.house, self.turn, self.books = house, int(turn), books
        self.on_preview, self.on_project = on_preview, on_project
        self.order_schema = order_schema or {"type": "object"}    # the house's own; kept for hosts, not sent (below)
        self.affairs = dict(affairs or {})            # subject -> the lines the host wrote for this house (loop_brain)
        self.probe_room: Optional[int] = None       # looks left for probes; None: no limit (the loop sets it, A32)
        self.probes = 0                              # probes answered in this decision
        self._roster: Optional[set] = None           # the other houses in play, names folded (probes_in)

    def probes_in(self, orders: List[Any]) -> int:
        """How many of these orders reach another house by name: an answer to a letter (ACCEPT, REJECT), or an order
        in which any text, in any field and at any depth, is the name of another house the books have held, or in
        which a party's field (`to`, `house`, `son_of`, `about`, at any depth) names anyone but this house and the
        Governor. Names are folded as the gates fold them (accents, case, spaces). Fields are not chosen one by one
        (QA rounds 4 and 5: a good in Spanish, then `to` and `house` both given, each slipped past a count that read
        one field), and the count fails closed: a house the books do not know yet, or an empty store, still costs a
        look when it is named as a party (round 6, 1). A misspelt name costs a look and gives nothing.
        Not counted: orders whose gate reaches a house the order does not name (BRIBE's officer, a BID against the
        cried bids, AYE or NAY on a motion's subject, JOIN's gremio). QA's round 6 found none of them gives a figure."""
        from c1600.orders.agent_actions import ALIASES, as_order
        if self._roster is None:
            self._roster = {_plain(h) for (h,) in self.books.query("SELECT DISTINCT house FROM house_turn")} - {_plain(self.house)}
        me, n = _plain(self.house), 0
        for o in orders:
            o = as_order(o)
            if not isinstance(o, dict):
                continue
            verb = str(o.get("verb") or "").upper().strip()
            verb = ALIASES.get(verb, verb)
            named = [(k, _plain(t)) for k, t in _texts(o)]
            if verb in ("ACCEPT", "REJECT") or any(
                    t in self._roster or (k in _PARTY_KEYS and t and t != me and "gobernador" not in t) for k, t in named):
                n += 1
        return n

    def _probe(self, orders: List[Any]) -> Optional[dict]:
        """Spend the probes these orders cost, or say why not (nothing is spent then)."""
        n = self.probes_in(orders)
        if n and self.probe_room is not None and n > self.probe_room:
            return {"error": "these orders reach {} other house{}: each costs a look, and you have {} left. Ask about "
                             "fewer, or decide".format(n, "" if n == 1 else "s", self.probe_room)}
        if self.probe_room is not None:
            self.probe_room -= n
        self.probes += n
        return None

    def _refund(self, orders: List[Any]) -> None:
        n = self.probes_in(orders)
        if self.probe_room is not None:
            self.probe_room += n
        self.probes -= n

    # -- what the model is told -----------------------------------------------------------------------------------
    def _goods(self) -> List[str]:
        return [g for (g,) in self.books.query("SELECT DISTINCT good FROM market_turn WHERE turn <= ? ORDER BY good",
                                               (self.turn,))]

    def _houses(self) -> List[str]:
        last = self.books.query("SELECT MAX(turn) FROM house_turn WHERE turn <= ?", (self.turn,))[0][0]
        return [h for (h,) in self.books.query("SELECT house FROM house_turn WHERE turn = ? ORDER BY house", (last or 0,))]

    def definitions(self) -> List[dict]:
        """The tools as the providers take them: name, description and a JSON schema for the arguments, narrowed to
        the play (the goods traded, the houses in play, the verbs) and the SAME FOR EVERY HOUSE: nothing here names
        the house or what it alone may do. A provider's cache matches on the prefix and the tools are its first part
        (Anthropic: tools, then system, then messages), so one house's name in a definition would have every house
        pay for these again (the review of 2026-12-22). The house's own limits are in the `decide` tool's schema,
        which is sent after these, and on its page; `house` answers a house asking after itself with an error."""
        from c1600.orders.agent_actions import VERBS
        turns = {"type": "integer", "minimum": 1, "maximum": int(config.LOOP_READ_MAX_TURNS), "description": "how many turns back"}
        # The order's other fields are open: the local server builds a grammar from these schemas and takes a missing
        # additionalProperties as false, which would let the model send only {"verb": ...} (QA, 2026-12-23).
        order = {"type": "object", "description": "one order, written as in the decide tool",
                 "properties": {"verb": {"type": "string", "enum": sorted(VERBS)}}, "required": ["verb"],
                 "additionalProperties": True}
        orders = {"type": "array", "items": order, "minItems": 1, "maxItems": _max_orders()}
        tools = [
            ("books", "Your own figures turn by turn: cash, worth (cash and stock at half the market price, as you are "
                      "scored), hands, takings, costs, your four ledgers; and for each good you make, sell or hold: made, "
                      "sold, stock and your asking price.",
             {"figures": {"type": "array", "items": {"type": "string", "enum": list(BOOK_FIGURES + GOOD_FIGURES)},
                          "minItems": 1}, "turns": turns}, ["figures"]),
            ("orders", "Your own orders of one kind (or ALL), newest last, each with what the gates answered; and how "
                       "many you gave, how many passed and were refused (for PRICE, how many cut and how many raised).",
             {"kind": {"type": "string", "enum": ["ALL"] + sorted(VERBS)},
              "since": {"type": "integer", "minimum": 0, "description": "from this turn on"}}, ["kind"]),
            ("market", "One good in the plaza: its price and how much sold each turn, and who sold it at what price.",
             {"good": {"type": "string", "enum": self._goods() or ["none"]}, "turns": turns}, ["good"]),
            ("house", "Another house as the city sees it: its buildings, what it sells and asks, its seat or "
                      "candidacy on the Cabildo, and the letters between it and you. Never its books.",
             {"name": {"type": "string", "enum": self._houses() or ["none"]}}, ["name"]),
            ("rules", "What one order does: its arguments, who may give it, and its limits.",
             {"verb": {"type": "string", "enum": sorted(VERBS)}}, ["verb"]),
            ("affairs", "Your own standing business, one subject at a time: your petitions to the Governor, your "
                        "household (kin, marriages, heirs), your record with the houses you have dealt with, and what "
                        "your intelligence has told you and found.",
             {"subject": {"type": "string", "enum": list(AFFAIRS)}}, ["subject"]),
        ]
        if self.on_preview:
            tools.append(("check", "What the gates would do with these orders now: passed, trimmed or refused, and why. "
                                   "Nothing is carried out. An ACCEPT is checked on its terms: the deal can still "
                                   "fall through when it is carried out. " + _PROBE_NOTE, {"orders": orders}, ["orders"]))
        if self.on_project:
            most = int(config.AGENT_PROJECT_MAX_TURNS)
            tools.append(("project", "These orders carried out on a copy of the city and played up to {} turns ahead, "
                                     "every other house keeping its orders, against changing nothing: cash, worth, hands, "
                                     "and by good made, sold, takings and unsold. A reckoning, not a promise. ".format(most) + _PROBE_NOTE,
                          {"orders": dict(orders, minItems=0), "turns": {"type": "integer", "minimum": 1, "maximum": most},
                           "rivals_follow": {"type": "boolean", "description": "the other makers answer a PRICE in kind"}},
                          ["orders"]))
        return [{"name": n, "description": d,
                 "input_schema": {"type": "object", "properties": p, "required": r, "additionalProperties": False}}
                for n, d, p, r in tools]

    # -- answering --------------------------------------------------------------------------------------------------
    def call(self, name: str, args: Optional[dict] = None) -> dict:
        if not isinstance(name, str):
            return {"error": "a tool is named by a string"}
        fn = {"books": self.read_books, "orders": self.read_orders, "market": self.read_market, "house": self.read_house,
              "rules": self.read_rules, "affairs": self.read_affairs, "check": self.check,
              "project": self.project}.get(name)
        if fn is None or (name == "check" and not self.on_preview) or (name == "project" and not self.on_project):
            return {"error": "no tool called {!r}".format(name)}
        if not isinstance(args, dict):
            return {"error": "the arguments must be an object"}
        try:
            return fn(**args)
        except TypeError as e:
            return {"error": "wrong arguments for {}: {}".format(name, e)}
        except Exception as e:                      # a tool never stops a decision
            return {"error": "{} failed: {}".format(name, str(e)[:160])}

    def _span(self, turns: Any) -> int:
        try:
            n = int(turns)
        except (TypeError, ValueError):
            n = 5
        return max(1, min(int(config.LOOP_READ_MAX_TURNS), n))

    def read_books(self, figures: List[str], turns: int = 5) -> dict:
        bad = [f for f in figures or [] if f not in BOOK_FIGURES + GOOD_FIGURES]
        if bad or not figures:
            return {"error": "figures must be among: {}".format(", ".join(BOOK_FIGURES + GOOD_FIGURES))}
        first = self.turn - self._span(turns) + 1
        rows = self.books.query("SELECT turn, cash, worth, hands, revenue, cost, mando, honra, sombra FROM house_turn "
                                "WHERE house = ? AND turn BETWEEN ? AND ? ORDER BY turn", (self.house, first, self.turn))
        cols = ("turn", "cash", "worth", "hands", "revenue", "cost", "mando", "honra", "sombra")
        out: Dict[str, Any] = {"turns": [r[0] for r in rows]}
        for f in figures:
            if f in _HOUSE_COLUMN:
                i = cols.index(_HOUSE_COLUMN[f])
                out[f] = [_num(r[i]) for r in rows]
        wanted = [f for f in figures if f in GOOD_FIGURES]
        if wanted:
            goods: Dict[str, Dict[str, list]] = {}
            at = {t: i for i, t in enumerate(out["turns"])}
            for t, g, stock, made, sold, ask in self.books.query(
                    "SELECT turn, good, stock, made, sold, ask FROM house_good WHERE house = ? AND turn BETWEEN ? AND ? "
                    "ORDER BY good, turn", (self.house, first, self.turn)):
                row = goods.setdefault(g, {f: [None] * len(rows) for f in wanted})
                vals = {"stock": stock, "made": made, "sold": sold, "price": ask}
                if t in at:
                    for f in wanted:
                        row[f][at[t]] = _num(vals[f])
            out["goods"] = goods
        return out

    def read_orders(self, kind: str = "ALL", since: int = 0) -> dict:
        from c1600.orders.agent_actions import VERBS
        kind = str(kind or "ALL").upper()
        if kind != "ALL" and kind not in VERBS:
            return {"error": "kind must be ALL or a verb"}
        where, params = "house = ? AND turn BETWEEN ? AND ?", [self.house, int(since or 0), self.turn]
        if kind != "ALL":
            where += " AND verb = ?"
            params.append(kind)
        rows = self.books.query("SELECT turn, text, passed, message, args FROM orders WHERE {} ORDER BY rowid".format(where),
                                params)
        out: Dict[str, Any] = {"kind": kind, "given": len(rows), "passed": sum(1 for r in rows if r[2]),
                               "refused": sum(1 for r in rows if not r[2])}
        if kind == "PRICE":
            import json
            pcts = [float((json.loads(r[4] or "{}") or {}).get("pct") or 0.0) for r in rows if r[2]]
            out.update({"cuts_passed": sum(1 for p in pcts if p < 0), "raises_passed": sum(1 for p in pcts if p > 0)})
        out["rows"] = [{"turn": t, "order": text, "passed": bool(ok), "answer": msg} for t, text, ok, msg, _ in rows[-int(config.LOOP_ROWS_MAX):]]
        if len(rows) > int(config.LOOP_ROWS_MAX):
            out["older_not_shown"] = len(rows) - int(config.LOOP_ROWS_MAX)
        return out

    def read_market(self, good: str, turns: int = 5) -> dict:
        first = self.turn - self._span(turns) + 1
        rows = self.books.query("SELECT turn, price, qty, trades FROM market_turn WHERE good = ? AND turn BETWEEN ? AND ? "
                                "ORDER BY turn", (good, first, self.turn))
        if not rows:
            return {"error": "no market for {!r} in those turns".format(good)}
        sellers = self.books.query("SELECT seller, SUM(qty), SUM(qty * price) FROM trades WHERE good = ? AND turn BETWEEN ? "
                                   "AND ? GROUP BY seller ORDER BY SUM(qty) DESC", (good, first, self.turn))
        return {"good": good, "turns": [r[0] for r in rows], "price": [_num(r[1]) for r in rows],
                "sold": [_num(r[2]) for r in rows], "trades": [r[3] for r in rows],
                "sellers": [{"house": s, "sold": _num(q), "at": _num(v / q) if q else None} for s, q, v in sellers[:int(config.LOOP_ROWS_MAX)]]}

    def read_house(self, name: str) -> dict:
        if name == self.house:
            return {"error": "that is your own house: use books and orders"}
        last = self.books.query("SELECT MAX(turn) FROM house_turn WHERE house = ? AND turn <= ?", (name, self.turn))[0][0]
        if last is None:
            return {"error": "no house called {!r} in play".format(name)}
        bankrupt = self.books.query("SELECT bankrupt FROM house_turn WHERE house = ? AND turn = ?", (name, last))[0][0]
        first = self.turn - 4
        out: Dict[str, Any] = {"name": name, "failed": bool(bankrupt), "buildings": [
            {"kind": k, "chain": c, "state": st} for k, c, st in self.books.query(
                "SELECT kind, chain, state FROM building_turn WHERE house = ? AND turn = ? ORDER BY idx", (name, last))]}
        out["sells_last_5_turns"] = [{"good": g, "sold": _num(q), "at": _num(v / q) if q else None} for g, q, v in
                                     self.books.query("SELECT good, SUM(qty), SUM(qty * price) FROM trades WHERE seller = ? "
                                                      "AND turn BETWEEN ? AND ? GROUP BY good ORDER BY good",
                                                      (name, first, self.turn))]
        out["asks"] = {g: _num(a) for g, a in self.books.query(
            "SELECT good, ask FROM house_good WHERE house = ? AND turn = ? AND ask IS NOT NULL ORDER BY good", (name, last))}
        cab = self.books.query("SELECT seats, candidates FROM cabildo_turn WHERE turn <= ? ORDER BY turn DESC LIMIT 1",
                               (self.turn,))
        if cab:
            import json
            seats, cands = json.loads(cab[0][0] or "{}"), json.loads(cab[0][1] or "[]")
            out["cabildo"] = {"seat": seats.get(name), "candidate": name in cands}
        out["letters_with_you"] = [
            # an answer given after this house's turn is not known yet (the live store can be a turn ahead; F4)
            {"turn": t, "from": f, "to": to, "kind": k, "terms": terms, "words": w,
             "outcome": o if a is None or a <= self.turn else ""}
            for t, f, to, k, terms, w, o, a in self.books.query(
                "SELECT turn, sender, recipient, kind, terms, words, outcome, answered FROM letters WHERE turn <= ? AND "
                "((sender = ? AND recipient = ?) OR (sender = ? AND recipient = ?)) ORDER BY id DESC LIMIT ?",
                (self.turn, name, self.house, self.house, name, int(config.LOOP_ROWS_MAX)))]
        return out

    def read_rules(self, verb: str) -> dict:
        from c1600.orders.agent_actions import ALIASES, VERBS
        v = ALIASES.get(str(verb or "").upper(), str(verb or "").upper())
        if v not in VERBS:
            return {"error": "no order called {!r}".format(verb)}
        e = VERBS[v]
        return {"verb": v, "arguments": e.get("args", ""), "who_may": e.get("standing", ""), "limits": e.get("limit", ""),
                "in_spanish": e.get("es", "")}

    def read_affairs(self, subject: str) -> dict:
        """The house's own lines on one subject, as the host wrote them for this decision (the single pass's tabs)."""
        s = str(subject or "").strip().lower()
        if s not in AFFAIRS:
            return {"error": "subject must be one of: {}".format(", ".join(AFFAIRS))}
        lines, most = list(self.affairs.get(s) or []), int(config.LOOP_AFFAIRS_LINES_MAX)
        out: Dict[str, Any] = {"subject": s, "lines": lines[:most]}
        if not lines:
            out["note"] = "nothing on this subject now"
        if len(lines) > most:
            out["more_not_shown"] = len(lines) - most
        return out

    def check(self, orders: List[Any]) -> dict:
        if not isinstance(orders, list) or not orders:
            return {"error": "orders must be a list of one to {} orders".format(_max_orders())}
        refused = self._probe(orders[:_max_orders()])
        if refused:
            return refused
        try:
            seen = self.on_preview(self.house, orders[:_max_orders()], self.turn)
        except Exception as e:
            self._refund(orders[:_max_orders()])     # nothing was asked of anyone (QA round 4, 3)
            return {"error": "the check failed: {}".format(str(e)[:160])}
        out = {"results": [{"order": r.get("text"), "passed": bool(r.get("applied")), "answer": r.get("message")}
                           for r in seen or []]}
        return dict(out, looks_spent_on_other_houses=self.probes_in(orders[:_max_orders()]))

    def project(self, orders: List[Any], turns: Optional[int] = None, rivals_follow: bool = False) -> dict:
        if not isinstance(orders, list):
            return {"error": "orders must be a list (empty: change nothing)"}
        most = int(config.AGENT_PROJECT_MAX_TURNS)
        if turns is not None and (isinstance(turns, bool) or not isinstance(turns, int) or turns < 1):
            return {"error": "turns must be a whole number, at least 1 (at most {} are played)".format(most)}
        if not isinstance(rivals_follow, bool):                 # "no" is not true (QA round 2, F)
            return {"error": "rivals_follow must be true or false"}
        refused = self._probe(orders[:_max_orders()])
        if refused:
            return refused
        try:
            out = self.on_project(self.house, orders[:_max_orders()], min(most, turns or most), rivals_follow)
        except Exception as e:
            self._refund(orders[:_max_orders()])     # nothing was asked of anyone (QA round 5, 2)
            return {"error": "the projection failed: {}".format(str(e)[:160])}
        n = self.probes_in(orders[:_max_orders()])
        return dict(out, looks_spent_on_other_houses=n) if n and isinstance(out, dict) else out


AFFAIRS = ("petitions", "household", "relations", "intel")     # as loop_brain.AFFAIRS (the host writes the lines)
_PARTY_KEYS = ("to", "house", "son_of", "about")      # the fields the gates resolve to a house (agent_actions._canon)


def _texts(v: Any, key: str = ""):
    """Every text in an order, at any depth, with the key it stands under (a list's items under the list's key)."""
    if isinstance(v, str):
        yield key, v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from _texts(x, str(k))
    elif isinstance(v, (list, tuple)):
        for x in v:
            yield from _texts(x, key)


def _plain(name: Any) -> str:
    import unicodedata
    plain = "".join(c for c in unicodedata.normalize("NFD", str(name or "")) if unicodedata.category(c) != "Mn")
    return " ".join(plain.lower().split())


def _max_orders() -> int:
    from c1600.orders.agent_actions import max_orders
    return max_orders()
