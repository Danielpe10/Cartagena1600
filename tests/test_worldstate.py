"""Step 1 of docs/FOUNDATION_PLAN.md: a world can be saved and loaded, a run is the
same in any process, and the rule-driven city has not moved (the golden run)."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
import pytest
from engine import SimEngine
import worldstate


def _step(e, n, aa=None):
    for _ in range(n):
        if aa is not None:
            aa.expire(e, e.turn)          # what a host does before each turn
        e.run_turn()


def _logs(e, since):
    return json.dumps(e.log[since:], sort_keys=True, default=str)


def test_save_load_then_run_equals_never_stopping(tmp_path):
    path = str(tmp_path / "t20.world")
    straight = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    _step(straight, 30)

    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    _step(e, 20)
    header = e.save(path)
    assert header["turn"] == 20 and header["seed"] == 1700
    assert worldstate.read_header(path) == header

    other = SimEngine(seed=7, verbose=False)      # another world runs in between and
    _step(other, 5)                               # moves the counters that live in modules
    loaded = SimEngine.load(path)
    assert loaded.turn == 20 and len(loaded.log) == 20
    _step(loaded, 10)
    assert _logs(loaded, 20) == _logs(straight, 20)


def test_standing_orders_survive_a_save(tmp_path):
    """Agent orders are kept in agent_actions._overrides by building identity; they
    must still be in force, and still lift on time, after a load."""
    import agent_actions as aa
    path = str(tmp_path / "orders.world")

    def start():
        aa._overrides.clear()
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        _step(e, 3, aa)
        ok, msg = aa.apply(e, "Casa Aguirre", "PRICE clothing -10%", e.turn)
        assert ok, msg
        _step(e, 1, aa)
        return e

    a = start()
    _step(a, 6, aa)                               # the order lifts inside these turns
    want, left = _logs(a, 4), aa.active_count()

    b = start()
    assert aa.active_count() >= 1
    b.save(path)
    aa._overrides.clear()                         # as in a new process
    c = SimEngine.load(path)
    assert aa.active_count() >= 1
    _step(c, 6, aa)
    assert _logs(c, 4) == want and aa.active_count() == left


def test_load_refuses_a_save_from_other_code(tmp_path, monkeypatch):
    path = str(tmp_path / "old.world")
    e = SimEngine(seed=1700, verbose=False)
    _step(e, 2)
    e.save(path)
    monkeypatch.setattr(worldstate, "code_version", lambda: "0000000000")
    with pytest.raises(ValueError):
        worldstate.load(path)
    assert worldstate.load(path, force=True).turn == 2


_ONE_RUN = """
import hashlib, json, sys
sys.path.insert(0, {root!r})
from engine import SimEngine
e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
for _ in range(25):
    e.run_turn()
print(hashlib.sha1(json.dumps(e.log, sort_keys=True, default=str).encode()).hexdigest())
"""


def test_same_seed_same_log_in_another_process():
    """Python orders sets of strings differently in every process. Nothing in a turn
    log may depend on that order, or a run cannot be replayed or compared."""
    def run(hashseed):
        env = dict(os.environ, PYTHONHASHSEED=str(hashseed))
        out = subprocess.run([sys.executable, "-c", _ONE_RUN.format(root=ROOT)], env=env,
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    assert run(1) == run(2)


def test_golden_run_has_not_moved():
    import golden
    moved = golden.compare(golden.run(), golden.load()["figures"])
    assert not moved, ("The rule-driven city moved:\n  " + "\n  ".join(moved)
                       + "\nIf intended: python tools/golden.py --update \"why\"")
