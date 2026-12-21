# -*- coding: utf-8 -*-
"""The drift alarm of the view's fixture (docs/project/PARTITION_PLAN.md, phase 2).

tests/view and `play_server.py --replay` read a recorded run in place of a world. That is only safe while
the record says what a live server says. Two checks, on a few live turns of the run the fixture was made
from (the 1586 start, seed 1700):

  - a record written by the live routes reads back as exactly what those routes answered;
  - the live answers carry the same fields as the fixture's. When this one fails the view's contract has
    changed: record the fixture again (python tools/record_view.py) and commit it with the change.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
TURNS = 3
AGAIN = "the view's answers changed shape: record the fixture again (python tools/record_view.py) and commit it"


@pytest.fixture(scope="module")
def live(tmp_path_factory):
    for mod in ("flask", "PIL", "numpy"):
        pytest.importorskip(mod)
    import record_view
    from c1600.server import replay
    out = str(tmp_path_factory.mktemp("view") / replay.FILE)
    maps, states, _size = record_view.record(out, turns=TURNS)
    return maps, states, replay.Replay(out), replay.Replay(record_view.FIXTURE)


def _fields(rows):
    """Every field any of *rows* carries."""
    return sorted({k for row in rows if isinstance(row, dict) for k in row})


def _shape(state, the_map, thoughts):
    return {"state": sorted(k for k in state if k != "replay"),
            "city": sorted(state.get("city") or {}),
            "agent": _fields(state.get("agents") or []),
            "building": _fields(b for a in state.get("agents") or [] for b in a.get("buildings") or []),
            "price": _fields(state.get("prices") or []),
            "trade": _fields(state.get("trades") or []),
            "fleets": sorted(state.get("fleets") or {}),
            "crowd": sorted(state.get("crowd") or {}) if isinstance(state.get("crowd"), dict) else type(state.get("crowd")).__name__,
            "weather": sorted(state.get("weather") or {}),
            "wall": sorted(state.get("wall") or {}),
            "map": sorted(k for k in the_map),
            "placement": _fields(the_map.get("placements") or []),
            "thought": _fields(thoughts)}


def test_a_live_record_reads_back_as_what_the_routes_answered(live):
    maps, states, mine, _ = live
    assert mine.map() == maps[0]                                    # the map the view opens on
    for i, said in enumerate(states):
        back, status = mine.step()
        assert status == 200
        for k in said:
            if k not in ("thoughts", "brain"):                      # the brain's, kept apart in the record
                assert back[k] == said[k], "turn {}: {}".format(said["turn"], k)
        assert mine.map() == maps[i + 1], "the map after turn {}".format(said["turn"])
    assert mine.step()[1] == 409


def test_the_fixture_has_the_fields_a_live_run_has(live):
    maps, states, mine, fixture = live
    assert fixture.meta["seed"] == mine.meta["seed"] and fixture.meta["start"] == mine.meta["start"]
    for i, said in enumerate(states):
        kept, _ = fixture.step()
        mine.seek(said["turn"])
        fixture_thoughts = fixture.thoughts()["thoughts"]
        assert fixture_thoughts, "the fixture has no thoughts by turn {}".format(said["turn"])
        got = _shape(said, maps[i + 1], mine.thoughts()["thoughts"])
        want = _shape(kept, fixture.map(), fixture_thoughts)
        for part in got:
            assert got[part] == want[part], "{} (turn {}, {})".format(AGAIN, said["turn"], part)


def test_a_record_that_cannot_be_written_does_not_stop_the_run(monkeypatch):
    """The record serves the run, never the other way: the turn is played and answered, the recording ends."""
    for mod in ("flask", "PIL", "numpy"):
        pytest.importorskip(mod)
    from flask import Flask
    from c1600.brain import cerebro_cartagena as cerebro
    from c1600.server import spectate
    from c1600.sim.engine import SimEngine

    class Broken:
        has_map, thought_id = False, 0

        def map(self, turn, data):
            raise RuntimeError("disk gone")

        frame = thoughts = map

    sim = SimEngine(seed=1700, verbose=False)
    app = Flask("broken_record")
    for name, value in (("_brain", cerebro.Cerebro(provider="offline", background=False)), ("view_record", Broken()),
                        ("replay", None), ("on_turn", None), ("max_turns", None), ("_get_sim", spectate._get_sim)):
        monkeypatch.setattr(spectate, name, value)
    spectate.init(app, lambda: sim)
    r = app.test_client().post("/api/spectate/step")
    assert r.status_code == 200 and r.get_json()["turn"] == 1 and sim.turn == 1
    assert spectate.view_record is None
