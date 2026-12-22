"""The run's record (run_record.py): what a played or watched run leaves behind, written as it goes and finished
once at the end, with a failing export noted rather than stopping the others."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.server import run_record


@pytest.fixture
def out():
    """A folder inside the project (logs/ is ignored by git), emptied after the test."""
    import shutil, uuid
    path = os.path.join(ROOT, "logs", "_test_runs", uuid.uuid4().hex[:8])
    os.makedirs(path)
    yield path
    shutil.rmtree(path, ignore_errors=True)


def _sim():
    from c1600.sim.engine import SimEngine
    return SimEngine(seed=1700)


def test_every_turn_is_written_and_the_end_writes_the_rest(out, monkeypatch):
    from c1600.sim import config
    monkeypatch.setattr(config, "RECORD_SAVE_EVERY", 2)
    sim = _sim()
    rec = run_record.RunRecorder(sim, {"start": "1600", "map": "standard", "provider": "offline"},
                                 thoughts=lambda: [{"id": 1, "voice": "x"}], brain_status=lambda: {"provider": "offline"},
                                 root=out)
    for _ in range(2):
        tl = sim.run_turn()
        rec.turn(tl, {"year": 1600})
    with open(os.path.join(rec.folder, "turns.jsonl"), encoding="utf-8") as f:
        assert [json.loads(l)["turn"] for l in f] == [1, 2]
    assert os.path.exists(os.path.join(rec.folder, "world_latest.sav"))      # saved on turn 2
    def no_run_txt(self, path):
        raise RuntimeError("no run.txt")
    monkeypatch.setattr(type(sim), "export_txt", no_run_txt)               # one export fails ...
    folder = rec.finish("test")
    assert rec.finish("again") == folder                                    # ... finish runs once
    files = set(os.listdir(folder))
    assert {"run.json", "turns.jsonl", "map.jsonl", "world_latest.sav", "world_final.sav",
            "thoughts.json", "summary.md"} <= files
    assert "run.txt" not in files and "report.html" not in files           # the report is retired (V20)
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["reason"] == "test" and meta["turns"] == 2 and meta["seed"] == 1700
    assert any(e.startswith("run.txt: RuntimeError") for e in meta["errors"])       # ... and is noted, the rest written
    assert meta["files"] == sorted(files)                            # ... and what was written is listed
    from c1600.sim.engine import SimEngine
    assert SimEngine.load(os.path.join(folder, "world_final.sav")).turn == 2


def test_the_record_is_finished_when_the_process_exits(out):
    code = ("import sys, atexit; sys.path[:0] = [{root!r}]\n"
            "from c1600.server import run_record\nfrom c1600.sim.engine import SimEngine\n"
            "sim = SimEngine(seed=1700)\n"
            "rec = run_record.RunRecorder(sim, {{'start': '1600'}}, root={tmp!r})\n"
            "atexit.register(rec.finish, 'server stopped')\n"
            "rec.turn(sim.run_turn())\n"
            "print(rec.folder)\n").format(root=ROOT, tmp=out)
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300,
                         env=dict(os.environ, PYTHONIOENCODING="utf-8"), cwd=ROOT)
    folder = [l for l in res.stdout.splitlines() if l.startswith(out)][0]
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["reason"] == "server stopped" and meta["turns"] == 1
    assert os.path.exists(os.path.join(folder, "world_final.sav"))


def _rec(sim, out, **meta):
    return run_record.RunRecorder(sim, dict({"start": "1600", "provider": "offline"}, **meta), root=out)


def test_a_checkpoint_writes_the_record_and_the_run_goes_on(out):
    sim = _sim()
    rec = _rec(sim, out)
    rec.turn(sim.run_turn())
    folder = rec.checkpoint("Guardar log")
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert "reason" not in meta and "ended" not in meta and meta["checkpoints"][0]["turn"] == 1
    assert os.path.exists(os.path.join(folder, "run.txt"))
    rec.turn(sim.run_turn())                                      # still recording
    with open(os.path.join(folder, "turns.jsonl"), encoding="utf-8") as f:
        assert [json.loads(l)["turn"] for l in f] == [1, 2]
    rec.finish("server stopped")
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["reason"] == "server stopped" and meta["last_turn"] == 2
    rec.turn(sim.run_turn())                                      # after the end nothing more is written
    assert rec.checkpoint("late") == folder
    with open(os.path.join(folder, "turns.jsonl"), encoding="utf-8") as f:
        assert len(f.readlines()) == 2


def test_two_runs_in_one_second_never_share_a_folder(out):
    sim = _sim()
    a, b = _rec(sim, out), _rec(sim, out)
    assert a.folder != b.folder and os.path.isdir(a.folder) and os.path.isdir(b.folder)
    a.finish("test over")             # a recorder never finished keeps its books.sqlite open (QA 2026-12-21, F5)
    b.finish("test over")


def test_the_game_page_end_run_is_a_checkpoint_and_turns_stop_at_max(out, monkeypatch):
    pytest.importorskip("flask")
    from c1600.server import play_server as ps
    from c1600.server import spectate
    sim = _sim()
    rec = _rec(sim, out)
    ended = []
    monkeypatch.setattr(ps, "_sim", sim)
    monkeypatch.setattr(ps, "_recorder", rec)
    monkeypatch.setattr(ps, "_ROOT", out)                          # its old run.txt lands in out/logs
    monkeypatch.setattr(spectate, "max_turns", 2)
    monkeypatch.setattr(rec, "finish", lambda reason, _f=rec.finish: ended.append(reason) or _f(reason))
    locked = []                                                    # both routes hold the spectator's step lock
    cls = type(sim)
    monkeypatch.setattr(cls, "run_turn", lambda self, _f=cls.run_turn: locked.append(("turn", spectate._step_lock.locked())) or _f(self))
    monkeypatch.setattr(cls, "export_txt", lambda self, path, _f=cls.export_txt: locked.append(("txt", spectate._step_lock.locked())) or _f(self, path))
    c = ps.app.test_client()
    assert c.post("/turn").status_code == 200
    r = c.post("/end_run").get_json()
    assert r["ok"] and r["folder"] == rec.folder and not ended
    assert c.post("/turn").status_code == 200                      # the game goes on after "Guardar log"
    r = c.post("/turn")
    assert r.status_code == 409 and r.get_json()["ended"] and ended == ["turns reached"]
    assert sim.turn == 2
    assert locked and all(held for _, held in locked) and {k for k, _ in locked} == {"turn", "txt"}
    with open(os.path.join(rec.folder, "turns.jsonl"), encoding="utf-8") as f:
        assert [json.loads(l)["turn"] for l in f] == [1, 2]


def test_port_in_use():
    pytest.importorskip("flask")
    import socket
    from c1600.server import play_server as ps
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    s.listen(1)
    port = s.getsockname()[1]
    try:
        assert ps.port_in_use(port)
    finally:
        s.close()
    assert not ps.port_in_use(port)


def test_the_1586_start_plays_the_cartagena_1600_roster():
    pytest.importorskip("flask")
    from c1600.server import play_server as ps
    from c1600.sim import config
    assert ps.scenario_for("1586") == "cartagena_1600" and ps.scenario_for("1600") == "default"   # Daniel, 2026-12-04
    assert ps.scenario_for("1586", "default") == "default"                                         # --scenario wins
    assert "cartagena_1600" in config.SCENARIO_CONFIGS


def test_an_ending_cut_off_in_the_slow_exports_still_leaves_the_record(out, monkeypatch):
    sim = _sim()
    rec = run_record.RunRecorder(sim, {"start": "1586"}, thoughts=lambda: [{"id": 1}], root=out)
    rec.turn(sim.run_turn())
    def killed(self, path):
        raise SystemExit("window closed")                          # not an Exception: nothing after it runs
    monkeypatch.setattr(type(sim), "export_txt", killed)
    with pytest.raises(SystemExit):
        rec.finish("server stopped")
    files = set(os.listdir(rec.folder))
    assert {"run.json", "summary.md", "world_final.sav", "thoughts.json"} <= files and "run.txt" not in files
    meta = json.load(open(os.path.join(rec.folder, "run.json"), encoding="utf-8"))
    assert meta["reason"] == "server stopped" and meta["last_turn"] == 1


def test_the_branch_and_commit_are_read_without_git(out, monkeypatch):
    """In the Docker image there is no git, and the worktree's .git names a Windows path: the recorder reads the
    repository's files from the read-only mount instead (compose.yaml, /repo.git)."""
    real = run_record._git("rev-parse", "--short", "HEAD")
    if not real or not os.path.exists(os.path.join(ROOT, ".git")):
        pytest.skip("not a git checkout's top level (an exported copy, QA 2026-12-04 D6)")
    assert run_record._head_from_files(ROOT) == (run_record._git("branch", "--show-current"), real)
    gitdir = run_record._git("rev-parse", "--git-dir")
    common = os.path.abspath(os.path.join(ROOT, run_record._git("rev-parse", "--git-common-dir")))
    tail = os.path.relpath(os.path.abspath(os.path.join(ROOT, gitdir)), common).replace("\\", "/")
    fake = os.path.join(out, "tree")
    os.makedirs(fake)
    with open(os.path.join(fake, ".git"), "w", encoding="utf-8") as f:
        f.write("gitdir: C:/somewhere/else/.git/" + (tail if tail != "." else ""))
    monkeypatch.setenv("CARTAGENA_GITDIR_MOUNT", common)
    assert run_record._head_from_files(fake)[1] == real


def test_the_stop_waits_for_a_turn_under_way_before_it_writes_the_record(monkeypatch):
    """QA 2026-12-04, D1: a stop that landed during a turn wrote a world half way through it."""
    pytest.importorskip("flask")
    import threading, time
    from c1600.server import play_server as ps
    from c1600.server import spectate
    done = []
    monkeypatch.setattr(ps, "_recorder", type("R", (), {"finish": lambda self, reason: done.append(reason)})())
    spectate._step_lock.acquire()                                  # a turn under way
    try:
        t = threading.Thread(target=ps.finish_on_exit)
        t.start()
        time.sleep(0.3)
        assert not done                                            # waits for the turn
    finally:
        spectate._step_lock.release()
    t.join(5)
    assert done == ["server stopped"]


def test_finish_run_writes_only_what_is_missing_and_refuses_a_finished_run(out):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import finish_run
    sim = _sim()
    rec = run_record.RunRecorder(sim, {"start": "1600"}, thoughts=lambda: [{"id": 1}], root=out)
    rec.turn(sim.run_turn())
    folder = rec.finish("server stopped")
    with pytest.raises(SystemExit):
        finish_run.finish(folder)                                  # finished: refused, nothing rewritten
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    del meta["reason"], meta["files"], meta["ended"]               # as if the ending had been cut off ...
    json.dump(meta, open(os.path.join(folder, "run.json"), "w", encoding="utf-8"))
    os.remove(os.path.join(folder, "run.txt"))                     # ... before run.txt
    kept = [os.path.join(folder, n) for n in ("summary.md", "world_final.sav")]   # files finish_run could rewrite
    for p in kept:                                                 # (QA 2026-12-04, N4: thoughts.json it never writes)
        os.utime(p, (1_000_000_000, 1_000_000_000))
    finish_run.finish(folder)
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["reason"].startswith("server stopped") and os.path.exists(os.path.join(folder, "run.txt"))
    assert [os.path.getmtime(p) for p in kept] == [1_000_000_000] * 2   # kept as they were
    assert "not recoverable" not in meta["errors"][-1]               # thoughts and slices were there


def test_an_ending_cut_off_after_a_checkpoint_is_finished_not_refused(out, monkeypatch):
    """QA 2026-12-04, N2: a "Guardar log" checkpoint wrote "files" into run.json and nothing cleared it, so an ending
    cut off later looked finished: finish_run refused it, and run.txt stayed the checkpoint's."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import finish_run
    sim = _sim()
    rec = run_record.RunRecorder(sim, {"start": "1586"}, thoughts=lambda: [{"id": 1}], root=out)
    rec.turn(sim.run_turn())
    rec.checkpoint("Guardar log")
    rec.turn(sim.run_turn())
    def killed(self, path):
        raise SystemExit("window closed")
    with monkeypatch.context() as m:
        m.setattr(type(sim), "export_txt", killed)
        with pytest.raises(SystemExit):
            rec.finish("server stopped")
    path = lambda n: os.path.join(rec.folder, n)
    meta = json.load(open(path("run.json"), encoding="utf-8"))
    assert "files" not in meta and meta["reason"] == "server stopped"      # not finished: the files come last
    meta["ended"] = ended = "2000-01-01T00:00:00"                 # an overwrite would show (QA N9: same second)
    json.dump(meta, open(path("run.json"), "w", encoding="utf-8"))
    for n in ("run.txt",):                                         # the checkpoint's, older than the ending's save
        os.utime(path(n), (1_000_000_000, 1_000_000_000))
    finish_run.finish(rec.folder)
    meta = json.load(open(path("run.json"), encoding="utf-8"))
    assert meta["files"] and meta["ended"] == ended                # finished, and when it ended is kept
    assert os.path.getmtime(path("run.txt")) >= os.path.getmtime(path("world_final.sav"))
    assert not os.path.exists(path("report.html"))                 # the report is retired (V20)


def test_the_record_keeps_the_plays_books_and_closes_them_at_the_end(out):
    """The agent loop's store (c1600/brain/books.py, step L0 of docs/agents/AGENT_LOOP_DESIGN.md): written after
    every turn and at every order the gates decide, beside the world; finished with the record."""
    import sqlite3
    from c1600.orders import agent_actions
    sim = _sim()
    rec = _rec(sim, out)
    for _ in range(3):
        rec.turn(sim.run_turn())
    agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "PRICE", "good": "clothing", "pct": -5}], sim.turn)
    listener = rec.books._on_decision
    folder = rec.finish("test")
    assert listener not in agent_actions.DECISION_LISTENERS                  # finished: the gates are no longer heard
    db = sqlite3.connect(os.path.join(folder, "books.sqlite"))
    try:
        assert [t for (t,) in db.execute("SELECT DISTINCT turn FROM house_turn ORDER BY turn")] == [1, 2, 3]
        orders = db.execute("SELECT house, verb, passed FROM orders").fetchall()
        assert ("Casa Aguirre", "PRICE", 1) in orders
        assert any(v == "STAND" for _, v, _ in orders)                     # the rule houses' orders through the gates too
    finally:
        db.close()
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert "books.sqlite" in meta["files"] and not any(e.startswith("books.sqlite") for e in meta["errors"])


def test_each_save_marks_the_books(out, monkeypatch):
    """The recorder marks the store at each save, by the file saved, so a world loaded from it can get its books."""
    import sqlite3
    from c1600.sim import config
    monkeypatch.setattr(config, "RECORD_SAVE_EVERY", 2)
    sim = _sim()
    rec = _rec(sim, out)
    for _ in range(2):
        rec.turn(sim.run_turn())
    rec.finish("test over")
    db = sqlite3.connect(os.path.join(rec.folder, "books.sqlite"))
    keys = {k for (k,) in db.execute("SELECT key FROM meta WHERE key LIKE 'saved:%'")}
    db.close()
    assert keys == {"saved:2:world_latest.sav", "saved:2:world_final.sav"}


def test_the_record_keeps_each_loop_decision_as_it_is_taken(out):
    """looks.jsonl: the server's brain has no RunLog, so the recorder takes each loop decision (Cerebro.on_looks)."""
    rec = _rec(_sim(), out)
    rec.looks({"turn": 3, "house": "Casa Aguirre", "looks": 2, "calls": [{"name": "books"}]})
    rec.looks({"turn": 4, "house": "Casa Aguirre", "looks": 0, "calls": []})
    folder = rec.finish("test")
    rows = [json.loads(l) for l in open(os.path.join(folder, "looks.jsonl"), encoding="utf-8")]
    assert [r["turn"] for r in rows] == [3, 4] and rows[0]["calls"][0]["name"] == "books"
