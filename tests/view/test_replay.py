# -*- coding: utf-8 -*-
"""The view on a recorded run (c1600/server/replay.py, docs/project/PARTITION_PLAN.md phase 2).

These tests build no world: they read tests/view/fixtures/view_1586_s1700.jsonl.gz, twenty turns of the 1586
start as the spectator view was told them (tools/record_view.py records it)."""
import gzip
import os
import subprocess
import sys

import pytest

from c1600.server import replay

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXTURE = os.path.join(ROOT, "tests", "view", "fixtures", "view_1586_s1700.jsonl.gz")


def test_the_fixture_plays_from_before_its_first_turn_to_its_last():
    r = replay.Replay(FIXTURE)
    assert r.meta["start"] == "1586" and r.meta["seed"] == 1700 and len(r.frames) == 20
    s = r.state()
    assert s["turn"] == 0 and s["ready"] and s["agents"] == [] and s["thoughts"] == []   # as a live server before turn 1
    assert r.map()["year"] == 1586 and len(r.map()["tiles"]) == r.map()["cols"] * r.map()["rows"]
    seen = []
    for _ in range(20):
        s, status = r.step()
        assert status == 200 and s["agents"] and s["prices"] and s["brain"]["replay"]
        assert s["map_rev"] == r.map()["rev"]                       # the map on show is the turn's own
        seen.append(s["turn"])
    assert seen == list(range(1, 21))
    over, status = r.step()
    assert status == 409 and over["ended"] and "20" in over["error"]   # what the views stop on (--turns answers so)
    assert r.state()["turn"] == 20                                  # and the last turn stays on show


def test_the_city_is_rebuilt_as_the_record_goes():
    """The 1586 layer changes the map most turns: the replay must serve each turn's, not the first one's."""
    r = replay.Replay(FIXTURE)
    first = r.map()
    revs = set()
    for _ in range(20):
        r.step()
        revs.add(r.map()["rev"])
    assert len(revs) > 10 and len(r.maps) < 22
    assert r.map()["placements"] != first["placements"]


def test_thoughts_are_shown_no_earlier_than_their_turn():
    r = replay.Replay(FIXTURE)
    assert r.all_thoughts and r.thoughts()["thoughts"] == []
    r.step()
    one = r.thoughts()["thoughts"]
    assert one and {t["turn"] for t in one} == {1}
    assert r.thoughts(since=one[-1]["id"])["thoughts"] == []        # the view's cursor: nothing told twice
    r.seek(5)
    assert r.turn == 5 and max(t["turn"] for t in r.thoughts()["thoughts"]) == 5
    r.seek(0)
    assert r.state()["turn"] == 0


def _answers(turn, rev, tiles):
    state = {"turn": turn, "map_rev": rev, "agents": [{"name": "Casa"}], "thoughts": ["live only"], "brain": {"provider": "offline"}}
    return state, {"rev": rev, "tiles": tiles, "placements": [turn]}


def test_a_record_written_turn_by_turn_reads_back_the_same(tmp_path):
    path = str(tmp_path / replay.FILE)
    w = replay.ViewWriter(path, {"seed": 7, "start": "1586"})
    w.map(0, {"rev": "a", "tiles": [1, 2, 3], "placements": [0]})
    asked = []
    for turn, rev, tiles in ((1, "a", [1, 2, 3]), (2, "b", [1, 2, 3]), (3, "c", [9, 9, 9]), (4, "c", [9, 9, 9])):
        state, m = _answers(turn, rev, tiles)
        w.frame(state, lambda m=m, turn=turn: asked.append(turn) or m)
        w.thoughts([{"id": turn, "turn": turn, "voice": "v"}, {"id": turn - 1, "turn": turn - 1, "voice": "old"}])
    assert asked == [2, 3]                                          # the map is asked for only when its revision moved
    kept = [ln["map"] for ln in replay.lines(path) if ln["kind"] == "map"]
    assert ["tiles" in m for m in kept] == [True, False, True] and kept[1]["tiles_of"] == 0   # tiles once per ground
    r = replay.Replay(str(tmp_path))                                # a run's folder is enough
    assert r.meta["seed"] == 7 and [t["id"] for t in r.all_thoughts] == [1, 2, 3, 4]
    for turn, rev, tiles in ((1, "a", [1, 2, 3]), (2, "b", [1, 2, 3]), (3, "c", [9, 9, 9]), (4, "c", [9, 9, 9])):
        s, status = r.step()
        assert (status, s["turn"], s["agents"]) == (200, turn, [{"name": "Casa"}])
        assert s["thoughts"] != ["live only"] and s["brain"]["provider"] == "offline"
        assert (r.map()["rev"], r.map()["tiles"]) == (rev, tiles)


def test_a_record_cut_short_still_plays_what_it_holds(tmp_path):
    """A run that is killed leaves a file whose last line may be half written."""
    path = str(tmp_path / replay.FILE)
    w = replay.ViewWriter(path, {})
    for turn in (1, 2, 3):
        state, m = _answers(turn, "r%d" % turn, [turn])
        w.frame(state, lambda m=m: m)
    whole = open(path, "rb").read()
    with open(path, "wb") as f:
        f.write(whole[:-9])
    r = replay.Replay(path)
    assert [f["turn"] for f in r.frames] == [1, 2]
    small = str(tmp_path / "small.jsonl.gz")
    replay.compact(path, small, turns=1)                            # the fixture's form: one stream, cut to N turns
    assert [f["turn"] for f in replay.Replay(small).frames] == [1] and len(replay.Replay(small).maps) == 1
    assert gzip.open(small, "rb").read().count(b"\n") == 3


def test_a_folder_without_a_view_record_says_why(tmp_path):
    with pytest.raises(FileNotFoundError, match="view.jsonl.gz"):
        replay.Replay(str(tmp_path))
    empty = str(tmp_path / replay.FILE)
    replay.ViewWriter(empty, {})
    with pytest.raises(ValueError, match="no recorded turn"):
        replay.Replay(empty)


def test_the_routes_answer_from_the_record():
    pytest.importorskip("flask")
    from c1600.server import spectate
    was = spectate.replay, spectate._get_sim
    try:
        c = replay.make_app(FIXTURE).test_client()
        for page in ("/spectate", "/vista3d", "/api/spectate/voxels", "/static/buildings.json"):
            assert c.get(page).status_code == 200, page
        assert c.get("/").status_code == 302
        m = c.get("/api/spectate/map")
        assert m.get_json()["map"] == "cartagena_real" and m.headers["Cache-Control"] == "no-store"
        assert c.get("/api/spectate/state").get_json()["turn"] == 0
        s = c.post("/api/spectate/step").get_json()
        assert s["turn"] == 1 and s["thoughts"] and s["replay"]["last_turn"] == 20
        last = s["thoughts"][-1]["id"]
        assert c.get("/api/spectate/state?since=%d" % last).get_json()["thoughts"] == []
        assert c.get("/api/spectate/thoughts?since=%d" % last).get_json() == {"thoughts": [], "brain": s["brain"]}
        for _ in range(19):
            assert c.post("/api/spectate/step").status_code == 200
        end = c.post("/api/spectate/step")
        assert end.status_code == 409 and end.get_json()["ended"]
    finally:
        spectate.replay, spectate._get_sim = was


def test_a_replay_never_loads_the_simulation():
    """The point of the replay: the view runs with c1600.sim.engine never imported (PARTITION_PLAN, phase 2)."""
    pytest.importorskip("flask")
    code = ("import sys; sys.path.insert(0, {root!r})\n"
            "from c1600.server import replay\n"
            "c = replay.make_app({fixture!r}).test_client()\n"
            "assert c.get('/api/spectate/map').status_code == 200\n"
            "assert c.post('/api/spectate/step').get_json()['turn'] == 1\n"
            "assert c.get('/vista3d').status_code == 200\n"
            "bad = sorted(m for m in sys.modules if m.startswith(('c1600.sim.engine', 'c1600.systems', 'c1600.houses', 'c1600.buildings')))\n"
            "assert not bad, bad\n"
            "print('no simulation')\n").format(root=ROOT, fixture=FIXTURE)
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0 and "no simulation" in done.stdout, done.stderr[-2000:]
