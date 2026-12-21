"""What the run's record keeps of the brain: its part of the journal across a rotation, its cost report, and the
houses' memory beside the world (moved from tests/view/test_run_record.py and tests/agents/test_memory_persistence.py:
each needs the server's record and the brain together, which only tests/whole may hold)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.server import run_record
from c1600.brain.house_memory import HouseMemory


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


def _rec(sim, out, **meta):
    return run_record.RunRecorder(sim, dict({"start": "1600", "provider": "offline"}, **meta), root=out)


def test_the_journal_slice_is_the_runs_own_part_even_across_a_rotation(out, monkeypatch):
    from c1600.brain import cerebro_cartagena as cerebro
    journal = os.path.join(out, "logs", "cerebro_journal.txt")
    os.makedirs(os.path.dirname(journal))
    with open(journal, "w", encoding="utf-8") as f:
        f.write("an earlier run's lines\n" * 50)
    monkeypatch.setattr(cerebro, "JOURNAL_FILE", journal)
    sim = _sim()
    rec = _rec(sim, os.path.join(out, "runs"))
    with open(journal, "a", encoding="utf-8") as f:
        f.write("ours 1\n")
    assert cerebro.rotate_journal(journal, max_mb=0) is not None   # set aside mid-run
    with open(journal, "w", encoding="utf-8") as f:
        f.write("ours 2\n")
    folder = rec.finish("test")
    with open(os.path.join(folder, "brain_journal.txt"), encoding="utf-8") as f:
        assert f.read() == "ours 1\nours 2\n"


def test_a_served_run_records_its_model_cost(out):
    """QA 2026-12-05 (land-1586, finding 6): the record carries Cerebro.run_report as run_report.md and in run.json."""
    from c1600.brain import cerebro_cartagena as c
    brain = c.Cerebro(provider="offline", background=False)
    sim = _sim()
    rec = run_record.RunRecorder(sim, {"start": "1600", "map": "standard", "provider": "offline"},
                                 brain_status=brain.status, brain_report=brain.run_report, root=out)
    rec.turn(sim.run_turn(), {"year": 1600})
    folder = rec.finish("test")
    text = open(os.path.join(folder, "run_report.md"), encoding="utf-8").read()
    assert "| Cost per decision, USD |" in text
    meta = json.load(open(os.path.join(folder, "run.json"), encoding="utf-8"))
    assert meta["cost"]["provider"] == "offline" and "cost_per_100_turns_usd" in meta["cost"]


def test_run_record_writes_memory_json(tmp_path):
    from c1600.server import run_record
    from c1600.sim.engine import SimEngine
    sim = SimEngine(seed=1700)
    rec = run_record.RunRecorder(sim, {"start": "1600", "map": "standard", "provider": "offline"},
                                 root=str(tmp_path), brain_memory=lambda: {"version": 1, "houses": {"A": HouseMemory("A").to_dict()}})
    rec._try("memory.json", rec._memory)
    with open(os.path.join(rec.folder, "memory.json"), encoding="utf-8") as f:
        assert list(json.load(f)["houses"]) == ["A"]


def test_the_record_writes_memory_at_a_save_turn_with_the_world_it_belongs_to(tmp_path, monkeypatch):
    from c1600.server import run_record
    from c1600.sim import config
    from c1600.sim.engine import SimEngine
    monkeypatch.setattr(config, "RECORD_SAVE_EVERY", 2)
    sim = SimEngine(seed=1700)
    rec = run_record.RunRecorder(sim, {"start": "1600", "map": "standard", "provider": "offline", "scenario": "cartagena_1600"},
                                 root=str(tmp_path), brain_memory=lambda: {"version": 1, "turn": sim.turn, "houses": {}})
    path = os.path.join(rec.folder, "memory.json")
    rec.turn(sim.run_turn())
    assert not os.path.exists(path)
    rec.turn(sim.run_turn())
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    assert (d["turn"], d["seed"], d["scenario"]) == (2, 1700, "cartagena_1600")
