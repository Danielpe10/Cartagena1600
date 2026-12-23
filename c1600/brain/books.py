# -*- coding: utf-8 -*-
"""c1600/brain/books.py -- the books of one play, in a store a house can query (the agent loop, step L0).

docs/agents/AGENT_LOOP_DESIGN.md §4 (ruled A31). One SQLite file per play, written by the host after every turn from
the turn log the engine already wrote, for every house in the turn log (the rule houses included; a player's casa is
not among them); and one row for every order the gates decide, passed or refused, from any actor
(agent_actions.DECISION_LISTENERS). The brain only reads it: from step L1 its tools
answer a house's questions from here, so the briefing no longer has to carry every figure on every turn.

    house_turn     house x turn: cash, worth as the score sheet counts it, hands, takings and costs, the four ledgers
    house_good     house x turn x good: stock, made, sold, the house's asking price
    building_turn  house x turn x building: kind, chain, hands, room, state, what it made
    market_turn    good x turn: the market price, and what traded (pieces, value, trades)
    trades         each trade of the turn: good, pieces, price, buyer, seller
    orders         each order the gates decided: turn, house, the order as written and typed, passed or not, gate, answer
    letters        each letter between houses, by its id: kind, from, to, terms, words, outcome
    cabildo_turn   the council each turn: seats, candidates, ballots, next election, last result, motions
    events         the turn's events and the chronicle

Facts only, written by the engine's side; a house's own undertakings come with step L4. Standard library only.
The repository is public: nothing here reads the environment or the machine."""
import json
import os
import sqlite3
import threading
import weakref
from typing import Any, Dict, Iterable, List, Optional

SCHEMA_VERSION = 1
BUSY_WAIT_S = 0.05   # how long a write waits for a file another connection holds; then it is counted failed and
                     # the play goes on (QA 2026-12-21, F1: sqlite's own 5 s stalled a turn for 96 s under the step lock).
                     # After one write finds the file held, the orders are not tried again until a turn's write
                     # gets through (round 2, N3: each try still cost about a tenth of a second)

_TABLES = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS house_turn (
    turn INTEGER, house TEXT, cash REAL, worth REAL, hands INTEGER, bankrupt INTEGER,
    revenue REAL, cost REAL, mando REAL, honra REAL, sombra REAL, PRIMARY KEY (turn, house));
CREATE TABLE IF NOT EXISTS house_good (
    turn INTEGER, house TEXT, good TEXT, stock REAL, made REAL, sold REAL, ask REAL, PRIMARY KEY (turn, house, good));
CREATE TABLE IF NOT EXISTS building_turn (
    turn INTEGER, house TEXT, idx INTEGER, kind TEXT, chain TEXT, hands INTEGER, room INTEGER, state TEXT, made TEXT,
    PRIMARY KEY (turn, house, idx));
CREATE TABLE IF NOT EXISTS market_turn (
    turn INTEGER, good TEXT, price REAL, qty REAL, value REAL, trades INTEGER, PRIMARY KEY (turn, good));
CREATE TABLE IF NOT EXISTS trades (turn INTEGER, good TEXT, qty REAL, price REAL, buyer TEXT, seller TEXT);
CREATE TABLE IF NOT EXISTS orders (
    turn INTEGER, house TEXT, text TEXT, verb TEXT, args TEXT, passed INTEGER, gate TEXT, message TEXT);
CREATE TABLE IF NOT EXISTS letters (
    id INTEGER PRIMARY KEY, turn INTEGER, kind TEXT, sender TEXT, recipient TEXT, terms TEXT, words TEXT,
    outcome TEXT, answered INTEGER);
CREATE TABLE IF NOT EXISTS cabildo_turn (
    turn INTEGER PRIMARY KEY, seats TEXT, candidates TEXT, ballots TEXT, next_election INTEGER, last_result TEXT,
    motions TEXT);
CREATE TABLE IF NOT EXISTS events (turn INTEGER, name TEXT, kind TEXT, house TEXT, good TEXT, description TEXT);
CREATE INDEX IF NOT EXISTS orders_by_house ON orders (house, verb, turn);
CREATE INDEX IF NOT EXISTS trades_by_good ON trades (good, turn);
"""
# The tables written whole each turn, so a turn written twice is written once (a replay, a turn run again)
_BY_TURN = ("house_turn", "house_good", "building_turn", "market_turn", "trades", "cabildo_turn", "events")


class BooksRefused(ValueError):
    """A store that belongs to another world (seed or scenario), or ends before the world it is opened for."""


def _mark_key(turn: Any, save: str) -> str:
    return "saved:{}:{}".format(int(turn), save)


def _held(e: BaseException) -> bool:
    """The file is held by another connection (sqlite answers "database is locked" or "busy")."""
    return isinstance(e, sqlite3.OperationalError) and ("locked" in str(e) or "busy" in str(e))


def _j(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False, sort_keys=True, default=str)


def _f(v: Any) -> float:
    try:
        return float(v or 0.0)
    except (TypeError, ValueError):
        return 0.0


def worth(agent: dict, prices: Dict[str, float]) -> float:
    """Worth as the score sheet counts it (tools/agent_trial.worth): cash in full, stock at
    config.AGENT_WORTH_STOCK_FACTOR of the market price, the usual price where the market has none."""
    from c1600.sim import config
    stock = sum(_f(q) * float(prices.get(g, 0.0)) for g, q in (agent.get("inventory") or {}).items())
    return _f(agent.get("gold")) + float(config.AGENT_WORTH_STOCK_FACTOR) * stock


class Books:
    """The store of one play. `path` is a file, or ':memory:' for a play nobody keeps.

    Written by one host thread (after each turn) and by the gates (each order, from whichever thread gives it);
    read by the brain's thread. One connection, one lock."""

    def __init__(self, path: str = ":memory:", seed: Any = None, scenario: Any = None):
        self.path = path
        if path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self._lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False, timeout=BUSY_WAIT_S)
        self.failed = 0
        self._held = False                        # the file was found held: orders wait for the next turn's write
        self._sim: Optional[Any] = None           # a weak reference to the simulation heard
        if path != ":memory:":
            try:          # a reader with a read left open then no longer holds the writer up (F1)
                self.db.execute("PRAGMA journal_mode=WAL")
            except sqlite3.Error:
                pass
        with self._lock, self.db:
            self.db.executescript(_TABLES)
            have = dict(self.db.execute("SELECT key, value FROM meta").fetchall())
            if not have:
                self.db.executemany("INSERT INTO meta VALUES (?, ?)", [
                    ("schema", str(SCHEMA_VERSION)), ("seed", _j(seed)), ("scenario", _j(scenario))])
        why = ""
        if have and have.get("schema") != str(SCHEMA_VERSION):
            why = "the store {} is of schema {}, this code writes {}".format(path, have.get("schema"), SCHEMA_VERSION)
        elif have and ((seed is not None and have.get("seed") != _j(seed))
                       or (scenario is not None and have.get("scenario") != _j(scenario))):
            # another world's file is never written into (F4); open_for, which names no world, checks it itself
            why = "the store {} is of seed {} and scenario {}, not seed {} and scenario {}".format(
                path, have.get("seed"), have.get("scenario"), _j(seed), _j(scenario))
        elif have and seed is not None and self._turns():
            # a new play is never written over an old one (round 2, N5); a world loaded from a save reopens its
            # store with open_for, which names no world here
            why = "the store {} already holds a play to turn {}: open it with Books.open_for".format(path, self._turns())
        if why:
            self.db.close()
            raise BooksRefused(why)

    def _turns(self) -> int:
        row = self.db.execute("SELECT MAX(turn) FROM house_turn").fetchone()
        return int(row[0]) if row and row[0] is not None else 0

    # -- opening a kept store for a world -------------------------------------------------------------------------
    @classmethod
    def open_for(cls, path: str, seed: Any, scenario: Any, turn: int, save: str = "") -> "Books":
        """A kept store, for a world loaded at `turn`: refused unless seed and scenario match and the store reaches
        that turn; the turns written after it are struck out, as the memory is (Cerebro.load_memory). A letter
        sent by then keeps only what was known by then (F2). `save` names the file the world was loaded from: the
        orders and letters given at `turn` after that save are struck too when it was marked (mark(); F3, round 2
        N1, N2); with no save named, or one never marked, the whole of `turn` is kept. The file itself is cut: the
        play goes on from the save, as the memory does."""
        if not os.path.exists(path):
            raise BooksRefused("no store at {}".format(path))
        try:
            b = cls(path)
        except sqlite3.Error as e:                    # a file held or damaged (round 2, N4)
            raise BooksRefused("the store {} cannot be opened: {}".format(path, e))
        meta = b.meta()
        if meta.get("seed") != _j(seed) or meta.get("scenario") != _j(scenario):
            b.close()
            raise BooksRefused("the store is of seed {} and scenario {}, the world of seed {} and scenario {}".format(
                meta.get("seed"), meta.get("scenario"), _j(seed), _j(scenario)))
        last = b.last_turn()
        if last < int(turn):
            b.close()
            raise BooksRefused("the store ends at turn {}, the world is at turn {}".format(last, turn))
        try:
            with b._lock, b.db:
                for t in _BY_TURN + ("orders",):
                    b.db.execute("DELETE FROM {} WHERE turn > ?".format(t), (int(turn),))
                b.db.execute("DELETE FROM letters WHERE turn > ?", (int(turn),))
                # an answer that came after the load turn is not known yet: the letter reads as an open one does
                b.db.execute("UPDATE letters SET outcome = '', answered = NULL WHERE answered > ?", (int(turn),))
                row = b.db.execute("SELECT value FROM meta WHERE key = ?", (_mark_key(turn, save),)).fetchone() if save else None
                if row is not None:
                    at = json.loads(row[0])
                    b.db.execute("DELETE FROM orders WHERE turn = ? AND rowid > ?", (int(turn), int(at["orders"])))
                    b.db.execute("DELETE FROM letters WHERE turn = ? AND id > ?", (int(turn), int(at["letters"])))
                for (key,) in b.db.execute("SELECT key FROM meta WHERE key LIKE 'saved:%'").fetchall():
                    if int(key.split(":")[1]) > int(turn):            # saves of a future that is no longer played
                        b.db.execute("DELETE FROM meta WHERE key = ?", (key,))
        except sqlite3.Error as e:
            b.close()
            raise BooksRefused("the store {} cannot be cut back to turn {}: {}".format(path, turn, e))
        return b

    def mark(self, turn: int, save: str) -> None:
        """The world was saved at `turn` to the file `save`: remember how far the orders and letters had reached, so
        a world loaded from that file gets back the books it had (open_for). Each save file has its own mark: two
        saves at one turn (a checkpoint, the end of a run) are two worlds (round 2, N2). The host calls it with
        each save."""
        try:
            with self._lock, self.db:
                orders = self.db.execute("SELECT COALESCE(MAX(rowid), 0) FROM orders").fetchone()[0]
                letters = self.db.execute("SELECT COALESCE(MAX(id), 0) FROM letters").fetchone()[0]
                self.db.execute("INSERT INTO meta VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                                (_mark_key(turn, save), json.dumps({"orders": int(orders), "letters": int(letters)})))
        except Exception:
            self.failed += 1

    def meta(self) -> Dict[str, str]:
        with self._lock:
            return dict(self.db.execute("SELECT key, value FROM meta").fetchall())

    def last_turn(self) -> int:
        with self._lock:
            row = self.db.execute("SELECT MAX(turn) FROM house_turn").fetchone()
        return int(row[0]) if row and row[0] is not None else 0

    # -- writing ----------------------------------------------------------------------------------------------------
    def write_turn(self, tl: dict, prices: Optional[Dict[str, float]] = None) -> None:
        """Everything one turn's log says, in one transaction. A turn written again replaces itself. A write that
        fails is counted and the play goes on, as the run record does (run_log.RunLog).

        `prices`: the market's own last prices (sim.market.last_price), which a host that has the simulation gives.
        The turn log rounds prices to the hundredth and leaves some goods out (thread, 2026-12-21), so worth is
        reckoned exactly as the score sheet reckons it only with them; a store rebuilt from a recorded run's turn
        logs alone values stock at the logged prices."""
        try:
            self._write_turn(tl, prices)
            self._held = False
        except Exception as e:
            self.failed += 1
            self._held = self._held or _held(e)

    def _write_turn(self, tl: dict, given: Optional[Dict[str, float]] = None) -> None:
        from c1600.sim import resources
        turn = int(tl.get("turn") or 0)
        market = {g: _f(v.get("price") if isinstance(v, dict) else v) for g, v in (tl.get("market") or {}).items()}
        market.update({g: _f(p) for g, p in (given or {}).items()})
        prices = dict(resources.BASE_PRICES)
        prices.update(market)
        laurels = tl.get("laurels") or {}
        houses, goods, blds = [], [], []
        for a in tl.get("agents") or []:
            name = a.get("name")
            if not name:
                continue
            led = laurels.get(name) or {}
            houses.append((turn, name, round(_f(a.get("gold")), 4), round(worth(a, prices), 4), int(a.get("workers") or 0),
                           int(bool(a.get("bankrupt"))), _f(a.get("revenue_this_turn")), _f(a.get("cost_this_turn")),
                           _f(led.get("mando")), _f(led.get("honra")), _f(led.get("sombra"))))
            made: Dict[str, float] = {}
            asks: Dict[str, float] = {}
            for i, b in enumerate(a.get("buildings") or []):
                out = b.get("production_this_turn") or {}
                for g, q in out.items():
                    made[g] = made.get(g, 0.0) + _f(q)
                for g, p in (b.get("player_price_targets") or {}).items():
                    asks[g] = _f(p)                  # an order's price stands over the building's own ask
                for g, p in (b.get("ask_prices") or {}).items():
                    asks.setdefault(g, _f(p))
                blds.append((turn, name, i, b.get("building_type"), b.get("chain"), int(b.get("workers") or 0),
                             int(b.get("capacity_top") or 0), b.get("condition"), _j(out)))
            inv, sold = a.get("inventory") or {}, a.get("sold_last_turn") or {}
            for g in sorted(set(inv) | set(sold) | set(made)):
                if _f(inv.get(g)) or _f(sold.get(g)) or made.get(g):
                    goods.append((turn, name, g, _f(inv.get(g)), made.get(g, 0.0), _f(sold.get(g)),
                                  asks.get(g) if g in made or g in sold else None))
        trade_rows, by_good = [], {}
        for t in tl.get("trades") or []:
            g, q, p = str(t.get("resource")), _f(t.get("qty")), _f(t.get("price"))
            trade_rows.append((turn, g, q, p, t.get("buyer"), t.get("seller")))
            s = by_good.setdefault(g, [0.0, 0.0, 0])
            s[0] += q
            s[1] += q * p
            s[2] += 1
        mk = [(turn, g, p) + tuple(by_good.get(g, (0.0, 0.0, 0))) for g, p in market.items()]
        mk += [(turn, g, None) + tuple(v) for g, v in by_good.items() if g not in market]
        cab = tl.get("cabildo") or {}
        events = [(turn, e.get("name"), e.get("kind"), e.get("house"), e.get("good"), e.get("description"))
                  for e in tl.get("events") or [] if isinstance(e, dict)]
        events += [(turn, "CHRONICLE", "chronicle", None, None, str(line)) for line in tl.get("chronicle") or []]
        letters = [(m.get("id"), m.get("turn"), m.get("kind"), m.get("from"), m.get("to"), _j(m.get("terms")),
                    m.get("words") or "", m.get("outcome"), m.get("answered"))
                   for m in ((tl.get("messages") or {}).get("recent") or []) + ((tl.get("messages") or {}).get("open") or [])
                   if isinstance(m, dict) and m.get("id") is not None]
        with self._lock, self.db:
            for t in _BY_TURN:
                self.db.execute("DELETE FROM {} WHERE turn = ?".format(t), (turn,))
            self.db.executemany("INSERT INTO house_turn VALUES (?,?,?,?,?,?,?,?,?,?,?)", houses)
            self.db.executemany("INSERT INTO house_good VALUES (?,?,?,?,?,?,?)", goods)
            self.db.executemany("INSERT INTO building_turn VALUES (?,?,?,?,?,?,?,?,?)", blds)
            self.db.executemany("INSERT INTO market_turn VALUES (?,?,?,?,?,?)", mk)
            self.db.executemany("INSERT INTO trades VALUES (?,?,?,?,?,?)", trade_rows)
            if cab:
                self.db.execute("INSERT INTO cabildo_turn VALUES (?,?,?,?,?,?,?)", (
                    turn, _j(cab.get("seats") or {}), _j(cab.get("candidates") or []), _j(cab.get("ballots") or {}),
                    cab.get("next_election"), _j(cab.get("last_result") or {}), _j(cab.get("motions") or [])))
            self.db.executemany("INSERT INTO events VALUES (?,?,?,?,?,?)", events)
            # a letter keeps its first turn; its outcome and answer are brought up to date
            self.db.executemany("INSERT INTO letters VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET "
                                "outcome = excluded.outcome, answered = excluded.answered", letters)

    def record_order(self, row: dict) -> None:
        """One order the gates decided (agent_actions._decide's record). Previews and projections never arrive here."""
        if self._held:                    # the file was held at the last try: this row is lost, not waited for
            self.failed += 1
            return
        try:
            order = row.get("order") or {}
            with self._lock, self.db:
                self.db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?)", (
                    int(row.get("turn") or 0), row.get("house"), row.get("text"), order.get("verb"), _j(order),
                    int(bool(row.get("passed"))), row.get("gate"), row.get("message")))
        except Exception as e:
            self.failed += 1
            self._held = _held(e)

    # -- hearing the gates ----------------------------------------------------------------------------------------
    def attach(self, sim: Any) -> "Books":
        """Hear every order the gates decide for this simulation, and no other in the same process."""
        from c1600.orders import agent_actions
        self._sim = weakref.ref(sim)
        if self._on_decision not in agent_actions.DECISION_LISTENERS:
            agent_actions.DECISION_LISTENERS.append(self._on_decision)
        return self

    def detach(self) -> None:
        from c1600.orders import agent_actions
        while self._on_decision in agent_actions.DECISION_LISTENERS:
            agent_actions.DECISION_LISTENERS.remove(self._on_decision)
        self._sim = None

    def _on_decision(self, sim: Any, row: dict) -> None:
        if self._sim is not None and self._sim() is sim:      # a simulation gone is never mistaken for a new one
            self.record_order(row)

    # -- reading (the tools of step L1 build on this) ---------------------------------------------------------------
    def query(self, sql: str, params: Iterable[Any] = ()) -> List[tuple]:
        """Rows of one read-only statement. For the brain's own tools and the tests, never for text a model wrote."""
        if not sql.lstrip().upper().startswith("SELECT"):
            raise ValueError("the books are read with SELECT only")
        with self._lock:
            return self.db.execute(sql, tuple(params)).fetchall()

    def close(self) -> None:
        self.detach()
        with self._lock:
            try:
                self.db.close()
            except Exception:
                pass


def from_turns(rows: Iterable[dict], path: str = ":memory:", seed: Any = None, scenario: Any = None,
               decisions: Optional[Iterable[dict]] = None) -> Books:
    """A store rebuilt from a recorded run: its turn logs (a server run's turns.jsonl) and, if given, its decision
    record (the run folder's decisions.jsonl slice), so a run recorded before the store existed has its books."""
    b = Books(path, seed, scenario)
    for tl in rows:
        b.write_turn(tl)
    for d in decisions or []:
        if (seed is None or d.get("seed") == seed) and (scenario is None or d.get("scenario") == scenario):
            b.record_order(d)
    return b
