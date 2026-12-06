"""A house's memory survives a restart (architecture review F6): to_dict -> from_dict, the brain's save and load,
and the run record writing memory.json beside the world."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from c1600.brain import cerebro_cartagena as c
from c1600.brain.house_memory import HouseMemory, OfficeMemory, memory_from_dict
from tests.test_sim import _memory_after


def test_memory_round_trips_through_json():
    brain, _ = _memory_after(22)
    m = brain.mem["Casa Aguirre"]
    assert m.rows and m.orders and m.plan and m.reflections == 2
    back = memory_from_dict(json.loads(json.dumps(m.to_dict())))
    assert type(back) is HouseMemory
    assert back.to_dict() == m.to_dict()                       # nothing lost, nothing invented
    assert back.tabs(22) == m.tabs(22)                         # the agent is shown the same thing
    back.rows.append({"turn": 99})
    assert len(m.rows) == 22                                   # a copy, not a shared list


def test_governor_memory_keeps_its_kind_and_old_files_still_load():
    g = OfficeMemory("El Gobernador")
    g.creed, g.creed_turn = "Gobierno por las cuentas", 10
    back = memory_from_dict(json.loads(json.dumps(g.to_dict())))
    assert isinstance(back, OfficeMemory) and back.creed_turn == 10
    old = {"name": "Casa X", "rows": [], "creed": "viejo"}      # a file from before "kind" and "creed_turn"
    assert memory_from_dict(old).creed == "viejo"


def test_brain_saves_and_loads_every_house(tmp_path):
    brain, _ = _memory_after(12)
    path = str(tmp_path / "memory.json")
    brain.save_memory(path)
    assert not os.path.exists(path + ".tmp")
    fresh = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    assert fresh.load_memory(path) == list(brain.mem)
    assert fresh.mem["Casa Aguirre"].to_dict() == brain.mem["Casa Aguirre"].to_dict()


def test_bad_files_are_ignored_not_fatal(tmp_path):
    fresh = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    assert fresh.load_memory(str(tmp_path / "missing.json")) == []
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert fresh.load_memory(str(bad)) == []
    assert fresh.load_memory_state({"version": 99, "houses": {"X": {}}}) == []     # a newer format: leave it alone
    assert fresh.load_memory_state({"version": 1, "houses": {"X": "junk"}}) == []
    assert fresh.mem == {}


def test_run_record_writes_memory_json(tmp_path):
    from c1600.server import run_record
    from c1600.sim.engine import SimEngine
    sim = SimEngine(seed=1700)
    rec = run_record.RunRecorder(sim, {"start": "1600", "map": "standard", "provider": "offline"},
                                 root=str(tmp_path), brain_memory=lambda: {"version": 1, "houses": {"A": HouseMemory("A").to_dict()}})
    rec._try("memory.json", rec._memory)
    with open(os.path.join(rec.folder, "memory.json"), encoding="utf-8") as f:
        assert list(json.load(f)["houses"]) == ["A"]
