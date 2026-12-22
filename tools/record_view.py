# -*- coding: utf-8 -*-
"""tools/record_view.py -- record a short run as the spectator view sees it, for the view's test fixture.

    python tools/record_view.py                       # 20 turns of the 1586 start, seed 1700, into the fixture
    python tools/record_view.py --turns 40 --out scriptoutputs/view_40.jsonl.gz
    python play_server.py --replay tests/view/fixtures/view_1586_s1700.jsonl.gz    # watch it

The fixture (tests/view/fixtures/view_1586_s1700.jsonl.gz) is what the view's tests and `--replay` read in
place of a world (c1600/server/replay.py, docs/project/PARTITION_PLAN.md phase 2). Record it again when the view's
answers change shape: tests/whole/test_view_drift.py fails and says so. A live server writes the same file
for every run, in the run's folder; this tool only makes a small one the same way every time.

How it is kept the same every time: the brain is the offline writer (no model, no key), runs inside the turn
instead of on its own thread, and gives no orders, so the city is the rule-driven one. It needs flask, as
the server does.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

FIXTURE = os.path.join(ROOT, "tests", "view", "fixtures", "view_1586_s1700.jsonl.gz")
SEED, TURNS, START = 1700, 20, "1586"


def record(out, turns=TURNS, seed=SEED, start=START, scenario=None, keep_parts=None):
    """Run *turns* turns through the spectator's own step route and write what it answered to *out*.
    Returns (maps, states, size of the file): the map before the first turn and after each one, and each turn's
    state, as the routes answered them, for a caller that compares them with what the file gives back."""
    from flask import Flask
    from c1600.brain import cerebro_cartagena as cerebro
    from c1600.server import replay, spectate
    from c1600.sim import config
    from c1600.sim.engine import SimEngine

    was = (config.START_1586_THIRDS, spectate.MAP_NAME, spectate._brain, spectate.view_record, spectate.replay,
           spectate._driver, spectate._get_sim, spectate.on_turn, spectate.max_turns)
    raw = out + ".parts"
    if os.path.exists(raw):
        os.remove(raw)
    try:
        config.START_1586_THIRDS = start == "1586"
        scenario = scenario or "cartagena_1600"
        sim = SimEngine(seed=seed, scenario=scenario, verbose=False)
        app = Flask("record_view")
        spectate._driver, spectate.replay, spectate.on_turn, spectate.max_turns = None, None, None, None
        spectate._brain = cerebro.Cerebro(provider="offline", background=False)      # speaks, gives no orders
        spectate.init(app, lambda: sim)
        map_name = "cartagena_real" if start == "1586" else "standard"
        spectate.use_map(map_name)
        spectate.view_record = replay.ViewWriter(raw, {"seed": seed, "start": start, "scenario": scenario, "map": map_name})
        client = app.test_client()
        maps = [client.get("/api/spectate/map").get_json()]
        states = []
        for _ in range(turns):
            r = client.post("/api/spectate/step")
            assert r.status_code == 200, r.get_data(as_text=True)[:300]
            states.append(r.get_json())
            maps.append(client.get("/api/spectate/map").get_json())
        if spectate.view_record.error:
            raise OSError(spectate.view_record.error)
        size = replay.compact(raw, out)
        return maps, states, size
    finally:
        (config.START_1586_THIRDS, _map, spectate._brain, spectate.view_record, spectate.replay,
         spectate._driver, spectate._get_sim, spectate.on_turn, spectate.max_turns) = was
        spectate.use_map(_map)
        if os.path.exists(raw) and not keep_parts:
            os.remove(raw)


def main(argv=None):
    p = argparse.ArgumentParser(description="Record a short run as the spectator view sees it")
    p.add_argument("--out", default=FIXTURE)
    p.add_argument("--turns", type=int, default=TURNS)
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--start", choices=["1600", "1586"], default=START)
    args = p.parse_args(argv)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    maps, states, size = record(args.out, args.turns, args.seed, args.start)
    print("{}: turns {} to {}, {:.0f} KB".format(args.out, states[0]["turn"], states[-1]["turn"], size / 1024))


if __name__ == "__main__":
    main()
