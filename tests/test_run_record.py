"""The run's record (run_record.py): what a played or watched run leaves behind, written as it goes and finished
once at the end, with a failing export noted rather than stopping the others."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "cerebro"))
import pytest
import run_record


@pytest.fixture
def out():
    """A folder inside the project (logs/ is ignored by git), emptied after the test."""
    import shutil, uuid
    path = os.path.join(ROOT, "logs", "_test_runs", uuid.uuid4().hex[:8])
    os.makedirs(path)
    yield path
    shutil.rmtree(path, ignore_errors=True)


def _sim():
    from engine import SimEngine
    return SimEngine(seed=1700)


def test_every_turn_is_written_and_the_end_writes_the_rest(out, monkeypatch):
    monkeypatch.setattr(run_record, "RECORD_SAVE_EVERY", 2)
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
    def no_charts(self, path):
        raise RuntimeError("no charts")
    monkeypatch.setattr(type(sim), "export_html", no_charts)               # one export fails ...
    folder = rec.finish("test")
    assert rec.finish("again") == folder                                    # ... finish runs once
    files = set(os.listdir(folder))
    assert {"run.json", "turns.jsonl", "map.jsonl", "world_latest.sav", "world_final.sav", "run.txt",
            "thoughts.json", "summary.md"} <= files
    assert "report.html" not in files
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["reason"] == "test" and meta["turns"] == 2 and meta["seed"] == 1700
    assert any(e.startswith("report.html: RuntimeError") for e in meta["errors"])   # ... and is noted, the rest written
    from engine import SimEngine
    assert SimEngine.load(os.path.join(folder, "world_final.sav")).turn == 2


def test_the_record_is_finished_when_the_process_exits(out):
    code = ("import sys, atexit; sys.path[:0] = [{root!r}, {cer!r}]\n"
            "import run_record\nfrom engine import SimEngine\n"
            "sim = SimEngine(seed=1700)\n"
            "rec = run_record.RunRecorder(sim, {{'start': '1600'}}, root={tmp!r})\n"
            "atexit.register(rec.finish, 'server stopped')\n"
            "rec.turn(sim.run_turn())\n"
            "print(rec.folder)\n").format(root=ROOT, cer=os.path.join(ROOT, "cerebro"), tmp=out)
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300,
                         env=dict(os.environ, PYTHONIOENCODING="utf-8"), cwd=ROOT)
    folder = [l for l in res.stdout.splitlines() if l.startswith(out)][0]
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["reason"] == "server stopped" and meta["turns"] == 1
    assert os.path.exists(os.path.join(folder, "world_final.sav"))
