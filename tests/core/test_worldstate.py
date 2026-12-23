"""Step 1 of docs/project/FOUNDATION_PLAN.md: a world can be saved and loaded, a run is the
same in any process and beside another world, and the city has not moved (the golden run).
Several tests here exist because of the QA review of 2026-12-03 (docs/project/FOUNDATION_PLAN.md)."""
import hashlib, json, math, os, pickle, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.sim import worldstate
import golden

CITY = "cartagena_1600"


@pytest.fixture(autouse=True)
def _clean_room():
    """No cast, no orders left by another test, nothing written to logs/."""
    with golden.clean_room() as aa:
        yield aa


def _step(e, n, aa=None):
    for _ in range(n):
        if aa is not None:
            aa.expire(e, e.turn)          # what a host does before each turn
        e.run_turn()


def _logs(e, since):
    return json.dumps(e.log[since:], sort_keys=True, default=str)


# --------------------------------------------------------------------------- save and load
def test_save_load_then_run_equals_never_stopping(tmp_path):
    path = str(tmp_path / "t20.world")
    straight = SimEngine(seed=1700, verbose=False, scenario=CITY)
    _step(straight, 30)

    e = SimEngine(seed=1700, verbose=False, scenario=CITY)
    _step(e, 20)
    header = e.save(path)
    assert header["turn"] == 20 and header["seed"] == 1700
    assert worldstate.read_header(path) == header

    other = SimEngine(seed=7, verbose=False)      # another world is built and run in between
    _step(other, 5)
    loaded = SimEngine.load(path)
    assert loaded.turn == 20 and len(loaded.log) == 20
    _step(loaded, 10)
    assert _logs(loaded, 20) == _logs(straight, 20)


def test_standing_orders_survive_a_save(tmp_path, _clean_room):
    """Agent orders are kept in agent_actions._overrides by building identity; they
    must still be in force, and still lift on time, after a load."""
    aa = _clean_room
    path = str(tmp_path / "orders.world")

    def start():
        aa._overrides.clear()
        e = SimEngine(seed=1700, verbose=False, scenario=CITY)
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


def test_the_cast_is_saved_with_the_world(tmp_path, _clean_room):
    """Which houses a model decides for lives in agent_actions.PERSISTENT_HOUSES. A world
    saved with a cast and loaded where it is not set must still run as it would have."""
    aa = _clean_room
    path = str(tmp_path / "cast.world")
    cast = {"Casa Aguirre", "Compañía de Algodón"}

    def start():
        aa._overrides.clear()
        aa.PERSISTENT_HOUSES = set(cast)
        e = SimEngine(seed=1700, verbose=False, scenario=CITY)
        _step(e, 3, aa)
        assert aa.apply(e, "Casa Aguirre", "PRICE clothing -10%", e.turn)[0]
        assert aa.apply(e, "Compañía de Algodón", "STOCK raw_cotton 30", e.turn)[0]
        _step(e, 2, aa)
        return e

    a = start()
    _step(a, 10, aa)
    want = _logs(a, 5)

    b = start()
    b.save(path)
    aa.PERSISTENT_HOUSES = set()                  # as in a new process without CEREBRO_CAST
    aa._overrides.clear()
    without = SimEngine.load(path, force=True)
    aa.PERSISTENT_HOUSES = set()                  # undo the restore: what the first version of load did
    _step(without, 10, aa)
    assert _logs(without, 5) != want, "the cast makes no difference in this run, so the test below proves nothing"

    aa._overrides.clear()
    c = SimEngine.load(path)
    assert aa.PERSISTENT_HOUSES == cast
    _step(c, 10, aa)
    assert _logs(c, 5) == want


def test_load_restores_each_piece_of_module_state(tmp_path, _clean_room):
    aa = _clean_room
    from c1600.systems import market; from c1600.sim import ledger
    from c1600.houses.player import PlayerCasa
    path = str(tmp_path / "pieces.world")
    aa.PERSISTENT_HOUSES = {"Casa Aguirre"}
    e = SimEngine(seed=1700, verbose=False, scenario=CITY)
    _step(e, 3, aa)
    assert aa.apply(e, "Casa Aguirre", "PRICE clothing -10%", e.turn)[0]
    market.set_alcabala_rate(0.07); market.set_alcabala_rates({"cloth": 0.02})
    PlayerCasa._id_counter = 9005
    ships, houses = e.shipment_ids.next, e._agent_id_high
    standing = sorted((k[1], k[2]) for k in aa._overrides)         # the price order, and the cast house's hands held
    assert ("price", "clothing") in standing and ("workers", "") in standing     # (hold_cast_hands, 2026-12-07)
    e.save(path)

    aa.PERSISTENT_HOUSES = set(); aa._overrides.clear()
    market.set_alcabala_rate(0.5); market.set_alcabala_rates({})
    PlayerCasa._id_counter = 9000
    ledger.use(ledger.Ledger())
    try:
        got = SimEngine.load(path)
        assert aa.PERSISTENT_HOUSES == {"Casa Aguirre"}
        assert sorted((k[1], k[2]) for k in aa._overrides) == standing
        assert {k[0] for k in aa._overrides} <= {id(b) for a in got.agents for b in getattr(a, "buildings", [])}
        assert market._effective_alcabala_ordinaria == 0.07 and market._player_alcabala_rates == {"cloth": 0.02}
        assert PlayerCasa._id_counter == 9005
        assert ledger.CURRENT is got.ledger
        assert got.shipment_ids.next == ships and got._agent_id_high == houses
    finally:
        PlayerCasa._id_counter = 9000
        market.set_alcabala_rate(config.ALCABALA_ORDINARIA); market.set_alcabala_rates({})


def test_load_refuses_other_code_other_config_and_damaged_files(tmp_path, monkeypatch):
    path = str(tmp_path / "old.world")
    e = SimEngine(seed=1700, verbose=False)
    _step(e, 2)
    e.save(path)
    version = worldstate.code_version()
    assert len(version) == 10 and int(version, 16) >= 0 and version == worldstate.code_version()

    monkeypatch.setattr(config, "AGENT_ACTION_TTL", config.AGENT_ACTION_TTL + 1)      # a switch changed in memory
    with pytest.raises(ValueError, match="AGENT_ACTION_TTL"):
        worldstate.load(path)
    assert worldstate.load(path, force=True).turn == 2
    monkeypatch.undo()
    assert worldstate.load(path).turn == 2

    monkeypatch.setattr(worldstate, "code_version", lambda: "0000000000")
    with pytest.raises(ValueError, match="code version"):
        worldstate.load(path)
    assert worldstate.load(path, force=True).turn == 2
    monkeypatch.undo()

    raw = open(path, "rb").read()
    cut = str(tmp_path / "cut.world")
    open(cut, "wb").write(raw[:-200])
    with pytest.raises(ValueError, match="does not match"):
        worldstate.load(cut)
    edited = str(tmp_path / "edited.world")
    head, body = raw.split(b"\n", 1)
    open(edited, "wb").write(head + b"\n" + body[:-1] + bytes([body[-1] ^ 1]))
    with pytest.raises(ValueError):
        worldstate.load(edited)
    junk = str(tmp_path / "junk.world")
    for first_line in (b"not a world", b"[]", b"null", b"12", b""):        # every bad header: the same kind of error
        open(junk, "wb").write(first_line + b"\n\x00\x01")
        with pytest.raises(ValueError):
            worldstate.load(junk)
    for wrong in ([1, 2], {"sim": e}, {"sim": e, "config": {}, "modules": []}):   # a body that is not a saved world
        blob = pickle.dumps(wrong)
        fake = dict(json.loads(head), body_sha1=hashlib.sha1(blob).hexdigest())
        open(junk, "wb").write(json.dumps(fake).encode() + b"\n" + blob)
        with pytest.raises(ValueError, match="not a saved world"):
            worldstate.load(junk)
    relabelled = dict(json.loads(head), turn=7, seed=1)                    # a header that does not describe its body
    open(junk, "wb").write(json.dumps(relabelled).encode() + b"\n" + body)
    with pytest.raises(ValueError, match="header says"):
        worldstate.load(junk)
    assert not [f for f in os.listdir(str(tmp_path)) if f.endswith(".tmp")]


# --------------------------------------------------------------------------- two worlds in one process
def _alone(turns, scenario="default"):
    e = SimEngine(seed=1700, verbose=False, scenario=scenario)
    _step(e, turns)
    return e


@pytest.mark.parametrize("at", [2, 3, 6])
def test_a_second_world_does_not_change_the_first(at, tmp_path):
    """Shipment and house IDs come from counters outside the engine. Building, running,
    saving or loading another world must not move the first one's counters: in the first
    version of step 1 it gave the first world duplicate shipment IDs and changed its money."""
    want = _alone(25)
    e = SimEngine(seed=1700, verbose=False, scenario="default")
    path = str(tmp_path / "other.world")
    for i in range(25):
        if i == at:
            other = SimEngine(seed=7, verbose=False)          # built
            _step(other, 3)                                   # run
            other.save(path)
            SimEngine.load(path)                              # and loaded, beside the first
        e.run_turn()
        ids = [c.shipment_id for a in e.agents for c in getattr(a, "cargo", [])]
        assert len(ids) == len(set(ids)), "duplicate shipment IDs at turn {}".format(e.turn)
    assert _logs(e, 0) == _logs(want, 0)
    ids = [a.id for a in e.agents]
    assert len(ids) == len(set(ids))


_ONE_RUN = """
import hashlib, json, os, sys
sys.path.insert(0, {root!r})
from c1600.orders import agent_actions
agent_actions.DECISIONS_FILE = os.devnull
agent_actions.PERSISTENT_HOUSES = set()
from c1600.sim.engine import SimEngine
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


def test_a_house_made_after_another_world_gets_an_id_of_its_own(tmp_path, monkeypatch):
    """House IDs come from a class counter. A world of another size built beside this one,
    or a load, must not make the next house reuse an ID."""
    from c1600.houses.player import BUILDING_CATALOGUE
    from c1600.sim import config
    monkeypatch.setattr(config, "PLAYER_LICENCE_ON", False)   # about ids, not the licence (test_player_licence.py)
    kind = sorted(BUILDING_CATALOGUE)[0]

    def world():
        e = SimEngine(seed=1700, verbose=False, scenario=CITY)
        p = e.add_player(); p.gold += 5000
        _step(e, 5)
        return e, p

    e, p = world()
    p.add_player_building(e, kind, operating_budget=200)
    want_id = e.agents[-1].id
    _step(e, 5)
    want_log = _logs(e, 0)

    e, p = world()
    SimEngine(seed=7, verbose=False, scenario="frontier")                 # a smaller world, built beside
    p.add_player_building(e, kind, operating_budget=200)
    ids = [a.id for a in e.agents]
    assert e.agents[-1].id == want_id and len(ids) == len(set(ids))
    _step(e, 5)
    assert _logs(e, 0) == want_log

    e, p = world()
    path = str(tmp_path / "player.world")
    e.save(path)
    SimEngine(seed=7, verbose=False, scenario="frontier")
    got = SimEngine.load(path)
    got.player.add_player_building(got, kind, operating_budget=200)       # a house made straight after a load
    ids = [a.id for a in got.agents]
    assert got.agents[-1].id == want_id and len(ids) == len(set(ids))
    _step(got, 5)
    assert _logs(got, 0) == want_log


def test_load_puts_the_worlds_counters_in_use_and_drops_orders_on_ids_it_took(tmp_path, _clean_room):
    aa = _clean_room
    from c1600.houses import merchant
    from c1600.houses.base import Agent
    path = str(tmp_path / "counters.world")
    e = SimEngine(seed=1700, verbose=False, scenario=CITY)
    _step(e, 3)
    e.save(path)
    other = SimEngine(seed=7, verbose=False, scenario="frontier")         # moves the counters in use
    assert merchant._ids is other.shipment_ids
    got = SimEngine.load(path)
    assert merchant._ids is got.shipment_ids
    assert Agent._id_counter == got._agent_id_high == e._agent_id_high

    b = next(b for a in got.agents for b in getattr(a, "buildings", []))
    aa._overrides[(id(b), "price", "clothing")] = 1.0                     # left by a world now gone, on an id reused
    aa._overrides[(-1, "price", "clothing")] = 2.0                        # another live world's order: not ours to drop
    worldstate._apply_module_state(got, worldstate._collect_module_state(e))
    assert list(aa._overrides) == [(-1, "price", "clothing")]


# --------------------------------------------------------------------------- the golden run
def test_golden_run_has_not_moved(_clean_room):
    aa = _clean_room
    aa.PERSISTENT_HOUSES = {"Casa Aguirre"}                   # the run must not depend on the cast it finds,
    aa._overrides[(-1, "price", "clothing")] = 1.0            # nor on orders left behind
    with golden.clean_room() as inside:
        assert inside.PERSISTENT_HOUSES == set() and not inside._overrides
    assert aa.PERSISTENT_HOUSES == {"Casa Aguirre"} and len(aa._overrides) == 1      # and puts both back
    got = golden.run()
    scripted = got["scripted seed {}".format(golden.SCRIPT_SEED)]
    assert scripted["orders_passed"] == scripted["orders_given"] > 10
    moved = golden.compare(got, golden.load()["figures"])
    assert not moved, ("The city moved ({} figures):\n  ".format(len(moved)) + "\n  ".join(moved[:30])
                       + "\nIf intended: python tools/golden.py --update \"why\"")


def test_golden_compare_is_strict_where_it_should_be():
    want = {"r": {"happiness": 0.761, "money": 77513.98, "workers": 360, "x": 0.0}}
    same = {"r": dict(want["r"])}
    assert golden.compare(same, want) == []
    assert golden.compare({"r": dict(want["r"], money=77513.98 * (1 + 5e-7))}, want) == []      # float noise
    for key, value in (("happiness", 0.7615), ("money", 77514.2), ("workers", 361), ("x", 0.001),
                       ("money", float("nan")), ("happiness", float("inf"))):
        assert len(golden.compare({"r": dict(want["r"], **{key: value})}, want)) == 1, (key, value)
    assert len(golden.compare({"r": {"happiness": 0.761}}, want)) == 3                           # figures gone
    assert math.isfinite(sum(v for run in golden.load()["figures"].values() for v in run.values()))
