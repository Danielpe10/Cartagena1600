"""The books of a play (c1600/brain/books.py; the agent loop, step L0, docs/agents/AGENT_LOOP_DESIGN.md §4, ruling A31):
written from each turn's log for every house, and at each order the gates decide; never at a preview; one
simulation's store hears no other; a kept store opens only for its own world, without the turns after it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.brain import books as books_mod
from c1600.orders import agent_actions as aa
from c1600.sim import config, resources
from c1600.sim.engine import SimEngine

A = "Casa Aguirre"
SCEN = "cartagena_1600"


@pytest.fixture
def clean():
    aa.PERSISTENT_HOUSES = set()
    before = list(aa.DECISION_LISTENERS)
    yield
    aa.DECISION_LISTENERS[:] = before
    aa.PERSISTENT_HOUSES = set()


def _world(turns=0):
    e = SimEngine(seed=1700, verbose=False, scenario=SCEN)
    tls = [e.run_turn() for _ in range(turns)]
    return e, tls


def _trial_worth():
    """The score sheet's worth (tools/agent_trial.worth), which the store must agree with."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_trial
    return agent_trial.worth


def test_the_books_agree_with_the_turn_log_and_the_score_every_turn(clean):
    worth = _trial_worth()
    e, _ = _world()
    b = books_mod.Books(":memory:", e.seed, SCEN).attach(e)
    for _ in range(8):
        tl = e.run_turn()
        b.write_turn(tl, e.market.last_price)                                  # as the hosts write it
        t = int(tl["turn"])
        rows = {r[0]: r[1:] for r in b.query("SELECT house, cash, worth, hands, mando FROM house_turn WHERE turn = ?", (t,))}
        assert set(rows) == {a["name"] for a in tl["agents"]}                  # every house, the rule houses too
        px = dict(resources.BASE_PRICES)
        px.update(e.market.last_price)
        for a in e.agents:
            cash, w, hands, mando = rows[a.name]
            # the turn log's figures: cash to the hundredth, each good's stock to the tenth
            assert cash == pytest.approx(a.gold, abs=0.006) and hands == int(a.workers or 0)
            rounding = 0.006 + config.AGENT_WORTH_STOCK_FACTOR * sum(0.05 * px.get(g, 0.0) for g, q in a.inventory.items() if q)
            assert w == pytest.approx(worth(a, px), abs=rounding)              # worth as the score sheet counts it
            assert mando == pytest.approx(float((tl["laurels"].get(a.name) or {}).get("mando") or 0.0))
        for g, qty, n in b.query("SELECT good, qty, trades FROM market_turn WHERE turn = ? AND trades > 0", (t,)):
            mine = [x for x in tl["trades"] if x["resource"] == g]
            assert n == len(mine) and qty == pytest.approx(sum(float(x["qty"]) for x in mine))
        sold = b.query("SELECT SUM(sold) FROM house_good WHERE turn = ? AND house = ?", (t, A))[0][0] or 0.0
        me = next(a for a in tl["agents"] if a["name"] == A)
        assert sold == pytest.approx(sum(float(v) for v in (me.get("sold_last_turn") or {}).values()))
    assert b.last_turn() == 8 and b.failed == 0
    b.close()


def test_every_order_the_gates_decide_is_kept_with_its_answer_and_no_preview_is(clean):
    e, _ = _world(3)
    b = books_mod.Books(":memory:", e.seed, SCEN).attach(e)
    aa.preview(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -5}], e.turn)
    assert b.query("SELECT COUNT(*) FROM orders")[0][0] == 0                   # a dry run leaves no trace
    res = aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -5}, {"verb": "PRICE", "good": "rum", "pct": -5}], e.turn)
    rows = b.query("SELECT turn, house, verb, passed, message FROM orders ORDER BY rowid")
    assert len(rows) == len(res) == 2
    for (turn, house, verb, passed, message), r in zip(rows, res):
        assert (turn, house, verb) == (e.turn, A, "PRICE")
        assert bool(passed) == bool(r["applied"]) and message == r["message"]
    assert rows[0][3] == 1 and rows[1][3] == 0                                 # the refusal is kept, reason and all
    b.close()
    assert b._on_decision not in aa.DECISION_LISTENERS                         # closed: no longer listening


def test_a_store_hears_its_own_simulation_and_no_other(clean):
    e1, _ = _world(2)
    e2, _ = _world(2)
    b = books_mod.Books(":memory:", e1.seed, SCEN).attach(e1)
    aa.apply_orders(e2, A, [{"verb": "PRICE", "good": "clothing", "pct": -5}], e2.turn)
    assert b.query("SELECT COUNT(*) FROM orders")[0][0] == 0
    aa.apply_orders(e1, A, [{"verb": "PRICE", "good": "clothing", "pct": -5}], e1.turn)
    assert b.query("SELECT COUNT(*) FROM orders")[0][0] == 1
    b.close()


def test_a_turn_written_twice_is_kept_once(clean):
    e, tls = _world(3)
    b = books_mod.Books(":memory:", e.seed, SCEN)
    for tl in tls + [tls[-1]]:
        b.write_turn(tl)
    n = len(tls[-1]["agents"])
    assert b.query("SELECT COUNT(*) FROM house_turn WHERE turn = 3")[0][0] == n
    assert b.query("SELECT COUNT(*) FROM trades WHERE turn = 3")[0][0] == len(tls[-1]["trades"])
    b.close()


def test_the_books_are_read_with_select_only(clean):
    b = books_mod.Books(":memory:", 1700, SCEN)
    with pytest.raises(ValueError):
        b.query("DELETE FROM orders")
    b.close()


@pytest.fixture
def folder():
    """A folder inside the project (logs/ is ignored by git), removed after the test: never a temp folder."""
    import shutil, uuid
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                        "logs", "_test_runs", uuid.uuid4().hex[:8])
    os.makedirs(path)
    yield path
    shutil.rmtree(path, ignore_errors=True)


def _letter(tl, outcome="", answered=None, more=()):
    """The turn log with one letter in it: sent at turn 3 from Casa Aguirre, answered as given; and `more`."""
    m = {"id": 8, "turn": 3, "kind": "OFFER", "from": A, "to": "Casa Rios", "terms": {"verb": "SELL"},
         "words": "", "outcome": outcome, "answered": answered}
    return dict(tl, messages={"recent": [m] + list(more), "open": []})


LATE = {"id": 9, "turn": 4, "kind": "SAY", "from": A, "to": "Casa Rios", "terms": None, "words": "after the save",
        "outcome": "", "answered": None}


def test_a_kept_store_opens_only_for_its_world_and_without_the_turns_after_it(clean, folder):
    path = os.path.join(folder, "books.sqlite")
    e, _ = _world()
    b = books_mod.Books(path, e.seed, SCEN).attach(e)
    for _ in range(6):
        tl = e.run_turn()
        t = int(tl["turn"])
        b.write_turn(_letter(tl, *(("rejected", 5) if t >= 5 else ("", None)), more=[LATE] if t >= 5 else ())
                     if t >= 3 else tl)   # letter 9 was sent at turn 4 after the save: the log of turn 5 shows it
        aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -1}], e.turn)    # before the save
        if t == 4:
            b.mark(4, "world_latest.sav")                                      # the world saved at the end of turn 4
            aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -2}], e.turn)  # after it
    b.close()
    for seed, scen, turn in ((1701, SCEN, 4), (1700, "cartagena_1586", 4), (1700, SCEN, 7)):
        with pytest.raises(books_mod.BooksRefused):
            books_mod.Books.open_for(path, seed, scen, turn)
    with pytest.raises(books_mod.BooksRefused):
        books_mod.Books.open_for(os.path.join(folder, "none.sqlite"), 1700, SCEN, 1)
    whole = books_mod.Books.open_for(path, 1700, SCEN, 4)                      # no save named: the whole turn is kept
    assert len(whole.query("SELECT 1 FROM orders WHERE turn = 4 AND house = ? AND verb = 'PRICE'", (A,))) == 2
    assert whole.query("SELECT COUNT(*) FROM letters WHERE id = 9")[0][0] == 1
    whole.close()
    k = books_mod.Books.open_for(path, 1700, SCEN, 4, "world_latest.sav")      # a world loaded from that save
    assert k.last_turn() == 4
    mine = k.query("SELECT json_extract(args, '$.pct') FROM orders WHERE turn = 4 AND house = ? AND verb = 'PRICE'", (A,))
    assert mine == [(-1,)], "the order given after the save is struck, the one before it kept (QA 2026-12-21, F3)"
    assert k.query("SELECT MAX(turn) FROM orders")[0][0] == 4
    assert k.query("SELECT COUNT(*) FROM trades WHERE turn > 4")[0][0] == 0
    assert k.query("SELECT outcome, answered FROM letters WHERE id = 8") == [("", None)], \
        "a letter answered after the save reads as an open one (QA 2026-12-21, F2; round 2)"
    assert k.query("SELECT COUNT(*) FROM letters WHERE id = 9")[0][0] == 0, "a letter sent after the save is struck (N1)"
    k.close()


def test_a_store_of_another_world_or_play_is_never_written_into(clean, folder):
    path = os.path.join(folder, "books.sqlite")
    books_mod.Books(path, 1700, SCEN).close()
    for seed, scen in ((42, SCEN), (1700, "default")):
        with pytest.raises(books_mod.BooksRefused):
            books_mod.Books(path, seed, scen)
    e, tls = _world(2)
    b = books_mod.Books(path, 1700, SCEN)                                      # its own world, still empty, opens it
    b.write_turn(tls[0])
    b.close()
    with pytest.raises(books_mod.BooksRefused, match="open_for"):
        books_mod.Books(path, 1700, SCEN)                                      # a second play of it does not (N5)


def test_the_two_saves_of_one_turn_keep_two_marks(clean, folder):
    """A checkpoint and the end of a run both save at the last turn: each file gets the books it had (N2)."""
    path = os.path.join(folder, "books.sqlite")
    e, _ = _world()
    b = books_mod.Books(path, e.seed, SCEN).attach(e)
    b.write_turn(e.run_turn())
    b.mark(1, "world_latest.sav")
    aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -1}], e.turn)
    b.mark(1, "world_final.sav")
    b.close()
    mine = "SELECT COUNT(*) FROM orders WHERE house = ? AND verb = 'PRICE'"
    import shutil
    for save, n in (("world_latest.sav", 0), ("world_final.sav", 1)):
        copy = os.path.join(folder, save + ".sqlite")                         # open_for cuts the file it opens
        shutil.copy(path, copy)
        k = books_mod.Books.open_for(copy, e.seed, SCEN, 1, save)
        assert k.query(mine, (A,))[0][0] == n, save
        k.close()


def test_a_held_file_costs_a_row_not_the_turn(clean, folder):
    import sqlite3, time
    path = os.path.join(folder, "books.sqlite")
    e, _ = _world(1)
    b = books_mod.Books(path, e.seed, SCEN).attach(e)
    other = sqlite3.connect(path)
    other.execute("BEGIN IMMEDIATE")                                           # another writer holds the file
    t0 = time.time()
    for _ in range(5):
        aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -1}], e.turn)
    assert time.time() - t0 < 0.5 and b.failed == 5, "the orders are decided at once and the lost rows counted (N3)"
    with pytest.raises(books_mod.BooksRefused):
        books_mod.Books.open_for(path, e.seed, SCEN, 1)                       # held: refused, not an sqlite error (N4)
    other.rollback()
    other.close()
    b.write_turn(e.run_turn())                                                # the file free again: the turn gets
    aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -1}], e.turn)    # through, and the orders
    assert b.query("SELECT COUNT(*) FROM orders WHERE house = ?", (A,))[0][0] == 1
    assert b.db.execute("PRAGMA journal_mode").fetchone()[0] == "wal", "a reader left open holds no writer up"
    b.close()


def test_the_store_does_not_keep_the_simulation_alive(clean):
    import gc, weakref
    e, _ = _world(0)
    b = books_mod.Books(":memory:", e.seed, SCEN).attach(e)
    alive = weakref.ref(e)
    del e
    gc.collect()
    assert alive() is None, "a strong reference would let a later simulation be mistaken for this one"
    b.close()


def test_a_recorded_run_gets_the_books_from_its_turn_logs(clean):
    """A store rebuilt from the turn logs alone has the live store's house figures and goods, but worth: the logs
    round prices and leave some goods out (thread), so stock is valued at the logged prices and the market has fewer
    rows (QA 2026-12-21, F6; round 2)."""
    e, _ = _world()
    live = books_mod.Books(":memory:", e.seed, SCEN)
    tls = []
    for _ in range(5):
        tls.append(e.run_turn())
        live.write_turn(tls[-1], e.market.last_price)                          # as the hosts write it
    again = books_mod.from_turns(tls, seed=e.seed, scenario=SCEN)
    q = "SELECT turn, house, cash, hands, revenue, cost, mando, honra, sombra FROM house_turn ORDER BY turn, house"
    assert again.query(q) == live.query(q) and len(live.query(q)) == 5 * len(tls[0]["agents"])
    q = "SELECT turn, house, worth FROM house_turn ORDER BY turn, house"
    for (t, h, w1), (_t, _h, w2) in zip(again.query(q), live.query(q)):
        assert w1 == pytest.approx(w2, rel=0.02, abs=1.0), (t, h)
    q = "SELECT * FROM house_good ORDER BY turn, house, good"
    assert again.query(q) == live.query(q)
    live.close()
    again.close()
