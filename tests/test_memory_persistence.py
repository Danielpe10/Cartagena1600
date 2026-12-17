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


def _full_memory():
    """A memory with every saved field filled (QA 2026-12-07, PR #42, finding 4: an empty field hid a dropped one)."""
    brain, _ = _memory_after(12)
    m = brain.mem["Casa Aguirre"]
    m.lessons_refused = [{"turn": 5, "text": "no fiar"}]
    m.calendar_quiet = m.calendar_quiet or [3]
    m.calendar_seen = m.calendar_seen or {"flota": 4}
    m.lessons = m.lessons or [{"turn": 6, "text": "vender antes de la flota"}]
    m.expectations = m.expectations or [{"turn": 7, "rival": "X", "call": "CUT", "right": None}]
    m.remember(7, 1, "Taller Moreau vendió bajo la postura del gremio de cloth")
    m.creed, m.creed_turn = m.creed or "cuentas claras", m.creed_turn or 8
    d = m.to_dict()
    empty = [k for k, v in d.items() if v in ([], {}, "", 0, None)]
    assert not empty, empty
    return brain


def test_no_saved_field_is_lost(tmp_path):
    brain = _full_memory()
    brain.__dict__.setdefault("_tempers", {})["Casa Aguirre"] = "Cautious Merchant"     # a new head took the seat
    brain.memory["Casa Aguirre"].append("Una línea ya dicha")
    path = str(tmp_path / "memory.json")
    brain.save_memory(path)
    fresh = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    assert fresh.load_memory(path, world={"turn": 12, "seed": 1700, "scenario": "cartagena_1600"}) == ["Casa Aguirre"]
    assert fresh.mem["Casa Aguirre"].to_dict() == brain.mem["Casa Aguirre"].to_dict()
    assert fresh._tempers == {"Casa Aguirre": "Cautious Merchant"}                       # the "Who:" line stays his
    assert list(fresh.memory["Casa Aguirre"]) == list(brain.memory["Casa Aguirre"])     # and the lines not to repeat


def test_a_memory_from_another_turn_seed_or_scenario_is_refused(tmp_path):
    """QA 2026-12-07 (PR #42, finding 1): a memory of turn 40 beside a world at turn 0 kept the house asleep for 39
    turns and then showed it two runs' books as one."""
    brain, _ = _memory_after(12)
    state = dict(brain.memory_state(), seed=1700, scenario="cartagena_1600")
    assert state["turn"] == 12 and state["cast"] == ["Casa Aguirre"]
    fresh = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    same = {"turn": 12, "seed": 1700, "scenario": "cartagena_1600"}
    for world, word in ((dict(same, turn=0), "turn 12"), (dict(same, seed=42), "seed"), (dict(same, scenario="otra"), "scenario")):
        assert fresh.load_memory_state(state, world) == [] and word in fresh.memory_refused, (world, fresh.memory_refused)
        assert fresh.mem == {}
    old = {"version": 1, "houses": state["houses"]}                 # a file from before "turn" was written: its rows say
    assert fresh.load_memory_state(old, dict(same, turn=0)) == [] and "turn 12" in fresh.memory_refused
    assert fresh.load_memory_state(state, same) == ["Casa Aguirre"] and fresh.memory_refused == ""


def test_a_file_of_the_wrong_shape_neither_stops_the_load_nor_breaks_the_turns():
    """QA 2026-12-07 (PR #42, finding 3): each of these either raised at load or loaded and failed every turn."""
    fresh = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    good = HouseMemory("A").to_dict()
    for bad in ({"version": [1], "houses": {}}, {"version": 1, "houses": ["A"]}, ["A"], None,
                {"version": 1, "houses": {"A": dict(good, rows=[1, 2])}},
                {"version": 1, "houses": {"A": dict(good, orders=[{"turn": 3, "text": "HOLD"}])}},
                {"version": 1, "houses": {"A": dict(good, rows=[{"turn": "tres"}])}}):
        assert fresh.load_memory_state(bad) == [], bad
    assert fresh.mem == {}
    gov = dict(OfficeMemory(c.GOVERNOR).to_dict())
    gov.pop("kind", None)                                           # the Governor's entry without its kind
    assert fresh.load_memory_state({"version": 1, "houses": {c.GOVERNOR: gov}}) == [c.GOVERNOR]
    assert isinstance(fresh.mem[c.GOVERNOR], OfficeMemory)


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


def test_a_memory_that_trails_the_world_it_was_saved_beside_still_loads():
    """QA re-check 2026-12-07 (PR #42, N1): the brain thinks on its own thread, so at a save turn its newest row can be
    a turn or two behind the world; the record's world_turn says which world the file belongs to."""
    brain, _ = _memory_after(12)
    state = dict(brain.memory_state(), seed=1700, scenario="cartagena_1600", world_turn=14)
    fresh = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    assert fresh.load_memory_state(state, {"turn": 12, "seed": 1700}) == [] and "turn 14" in fresh.memory_refused
    assert fresh.load_memory_state(state, {"turn": 14, "seed": 1700}) == ["Casa Aguirre"]
    ahead = dict(state, world_turn=10)                              # a memory that knows more than its world: not that world's
    assert c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0).load_memory_state(
        ahead, {"turn": 10, "seed": 1700}) == []
