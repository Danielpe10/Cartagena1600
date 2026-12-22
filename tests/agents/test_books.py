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


def test_a_kept_store_opens_only_for_its_world_and_without_the_turns_after_it(clean, tmp_path):
    path = str(tmp_path / "books.sqlite")
    e, _ = _world()
    b = books_mod.Books(path, e.seed, SCEN).attach(e)
    for _ in range(6):
        b.write_turn(e.run_turn())
        aa.apply_orders(e, A, [{"verb": "PRICE", "good": "clothing", "pct": -1}], e.turn)
    b.close()
    for seed, scen, turn in ((1701, SCEN, 4), (1700, "cartagena_1586", 4), (1700, SCEN, 7)):
        with pytest.raises(books_mod.BooksRefused):
            books_mod.Books.open_for(path, seed, scen, turn)
    with pytest.raises(books_mod.BooksRefused):
        books_mod.Books.open_for(str(tmp_path / "none.sqlite"), 1700, SCEN, 1)
    k = books_mod.Books.open_for(path, 1700, SCEN, 4)                          # a world saved at turn 4
    assert k.last_turn() == 4
    assert k.query("SELECT MAX(turn) FROM orders")[0][0] == 4
    assert k.query("SELECT COUNT(*) FROM trades WHERE turn > 4")[0][0] == 0
    k.close()


def test_a_recorded_run_gets_the_same_books_from_its_turn_logs(clean):
    e, tls = _world(5)
    live = books_mod.Books(":memory:", e.seed, SCEN)
    for tl in tls:
        live.write_turn(tl)
    again = books_mod.from_turns(tls, seed=e.seed, scenario=SCEN)
    q = "SELECT * FROM house_turn ORDER BY turn, house"
    assert again.query(q) == live.query(q) and len(live.query(q)) == 5 * len(tls[0]["agents"])
    q = "SELECT * FROM house_good ORDER BY turn, house, good"
    assert again.query(q) == live.query(q)
    live.close()
    again.close()
