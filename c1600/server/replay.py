# -*- coding: utf-8 -*-
"""
c1600/server/replay.py -- the view on a recorded run (docs/project/PARTITION_PLAN.md, phase 2)
======================================================================================
The stream view and the city in blocks ask the server four things: the map, the state of the turn, the
thoughts, and the next turn. A live run answers them from the simulation. This module keeps those answers
as the run gives them, and serves them back later with no simulation at all:

    python play_server.py --spectate --start 1586        # a live run; its folder gets view.jsonl.gz
    python play_server.py --replay logs/runs/<folder>    # the same run again, from the file

Work on the view (static/, the 3D city, the art) then needs no world, no brain and no model: a recorded
run plays the same every time, and starts at once.

The file is lines of JSON, gzip-compressed, one member per line written so a run that is killed leaves a
file that still reads. Four kinds of line:

    {"kind": "run", "format": 1, ...}             the run: seed, start, scenario, map
    {"kind": "map", "turn": n, "map": {...}}      the answer of /api/spectate/map, when it is new. On the
                                                  1586 layer that is most turns, so the ground tiles (most
                                                  of the answer) are left out when they have not changed:
                                                  "tiles_of" names the turn whose map holds them.
    {"kind": "state", "turn": n, "state": {...}, "brain": {...}}
                                                  the answer of /api/spectate/step, less the thoughts
    {"kind": "thoughts", "thoughts": [...]}       the thoughts that arrived since the last line (the brain
                                                  answers on its own thread, so a turn's thoughts come late)

A replay never loads the engine or the simulation's systems, houses and buildings (a test checks it in a
fresh process). It does load what c1600/server/spectate.py imports, whose routes it serves through: the
config, the order gates and the brain's module, none of which builds a world.
"""

from __future__ import annotations

import gzip
import json
import os
import threading
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple

FORMAT = 1
FILE = "view.jsonl.gz"
_LATER = ("thoughts", "brain")     # asked of the brain when an answer is sent: not part of the turn's state


def _dump(line: dict) -> bytes:
    return (json.dumps(line, ensure_ascii=False, separators=(",", ":"), default=str) + "\n").encode("utf-8")


# ---------------------------------------------------------------------------
# Writing: a live run keeps what its view was told
# ---------------------------------------------------------------------------

class ViewWriter:
    """Appends the view's answers to *path* as the run goes. A write that fails stops the record, not the run."""

    def __init__(self, path: str, meta: Optional[dict] = None):
        self.path = path
        self.error = ""
        self.has_map = False
        self.thought_id = 0                    # the last thought written
        self._map_rev: Any = None
        self._tiles: Optional[list] = None
        self._tiles_turn: Optional[int] = None
        self._lock = threading.Lock()
        self._write(dict(meta or {}, kind="run", format=FORMAT))

    def _write(self, line: dict) -> None:
        if self.error:
            return
        try:
            with gzip.open(self.path, "ab") as f:
                f.write(_dump(line))
        except OSError as e:
            self.error = str(e)
            print("  La vista deja de grabarse ({}): {}".format(self.path, e))

    def map(self, turn: int, data: dict) -> None:
        """The map as answered on *turn*; its tiles only when they differ from the last ones written."""
        with self._lock:
            d = dict(data)
            tiles = d.get("tiles")
            if tiles is not None and tiles == self._tiles:
                del d["tiles"]
                d["tiles_of"] = self._tiles_turn
            else:
                self._tiles, self._tiles_turn = tiles, turn
            self._map_rev = d.get("rev")
            self.has_map = True
            self._write({"kind": "map", "turn": turn, "map": d})

    def frame(self, state: dict, map_data: Callable[[], dict]) -> None:
        """One turn's answer. *map_data* is called only when the map is new (the state's map_rev moved)."""
        turn = int(state.get("turn") or 0)
        if not self.has_map or state.get("map_rev") != self._map_rev:
            self.map(turn, map_data())
        with self._lock:
            self._write({"kind": "state", "turn": turn, "brain": state.get("brain"),
                         "state": {k: v for k, v in state.items() if k not in _LATER}})

    def thoughts(self, new: List[dict]) -> None:
        """Thoughts not yet written (the caller asks the brain for those after thought_id)."""
        with self._lock:
            new = [t for t in new or [] if isinstance(t, dict) and int(t.get("id") or 0) > self.thought_id]
            if new:
                self.thought_id = max(int(t.get("id") or 0) for t in new)
                self._write({"kind": "thoughts", "thoughts": new})


def lines(path: str) -> Iterator[dict]:
    """The lines of a view record, gzip or plain. A last line cut short (a run that was killed) ends the reading."""
    with open(path, "rb") as probe:
        packed = probe.read(2) == b"\x1f\x8b"
    f = gzip.open(path, "rb") if packed else open(path, "rb")
    try:
        while True:
            try:
                raw = f.readline()
            except (EOFError, OSError):            # a member cut short
                return
            if not raw:
                return
            try:
                yield json.loads(raw.decode("utf-8"))
            except ValueError:
                return
    finally:
        f.close()


def compact(src: str, dst: str, turns: Optional[int] = None) -> int:
    """Write *src* again as one gzip stream with no time stamp (smaller, and the same bytes every time), up to
    *turns* recorded turns when given. For a record kept in the repository as a test fixture. Returns its size."""
    seen: List[int] = []
    out: List[bytes] = []
    for line in lines(src):
        t = line.get("turn")
        if line.get("kind") == "state" and t not in seen:
            seen.append(t)
        if turns is not None and (len(seen) > turns or (line.get("kind") == "map" and len(seen) >= turns)):
            break                                  # a turn past the last one kept, or the map written ahead of it
        if line.get("kind") == "thoughts" and turns is not None:
            line = dict(line, thoughts=[x for x in line["thoughts"] if not seen or int(x.get("turn") or 0) <= seen[-1]])
        out.append(_dump(line))
    with open(dst, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as f:
            f.write(b"".join(out))
    return os.path.getsize(dst)


# ---------------------------------------------------------------------------
# Reading: the same answers, from the file
# ---------------------------------------------------------------------------

def find(path: str) -> str:
    """The view record of *path*: the file itself, or the one in a run's folder."""
    if os.path.isdir(path):
        inside = os.path.join(path, FILE)
        if not os.path.exists(inside):
            raise FileNotFoundError(
                "{} has no {}: the run was made before the view was recorded, or was played from the game page "
                "(only turns the spectator view asked for are recorded)".format(path, FILE))
        return inside
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return path


class Replay:
    """A recorded run, answering as the live routes do. The cursor starts before the first recorded turn, as a
    live server starts before its first: each step shows the next turn, and after the last the run is over."""

    def __init__(self, path: str):
        self.path = find(path)
        self.meta: dict = {}
        self.maps: List[Tuple[int, dict]] = []
        self.frames: List[dict] = []
        self.brains: List[Optional[dict]] = []
        self.all_thoughts: List[dict] = []
        self.cursor = -1
        self._lock = threading.Lock()
        tiles_at: Dict[Any, list] = {}
        for line in lines(self.path):
            kind = line.get("kind")
            if kind == "run":
                self.meta = line
                if int(line.get("format") or 0) > FORMAT:
                    raise ValueError("{} is format {}; this code reads up to {}".format(self.path, line.get("format"), FORMAT))
            elif kind == "map":
                m = line["map"]
                if "tiles" in m:
                    tiles_at[line["turn"]] = m["tiles"]
                elif "tiles_of" in m:
                    m["tiles"] = tiles_at[m.pop("tiles_of")]
                self.maps.append((int(line["turn"]), m))
            elif kind == "state":
                self.frames.append(line["state"])
                self.brains.append(line.get("brain"))
            elif kind == "thoughts":
                self.all_thoughts.extend(line["thoughts"])
        if not self.frames or not self.maps:
            raise ValueError("{} holds no recorded turn".format(self.path))
        self.all_thoughts.sort(key=lambda t: int(t.get("id") or 0))

    # -- where the replay is ---------------------------------------------------------------------------------
    @property
    def turn(self) -> int:
        """The turn on show; one before the first recorded turn while nothing has been shown."""
        if self.cursor < 0:
            return int(self.frames[0].get("turn") or 0) - 1
        return int(self.frames[self.cursor].get("turn") or 0)

    @property
    def last_turn(self) -> int:
        return int(self.frames[-1].get("turn") or 0)

    def seek(self, turn: int) -> None:
        """Show the recorded turn *turn* (the nearest one before it; before the first, nothing)."""
        with self._lock:
            self.cursor = max((i for i, f in enumerate(self.frames) if int(f.get("turn") or 0) <= turn), default=-1)

    # -- the four answers ------------------------------------------------------------------------------------
    def _brain(self) -> dict:
        b = self.brains[max(self.cursor, 0)] or {}
        return dict(b, replay=True)

    def _thoughts(self, since: int) -> List[dict]:
        now = self.turn
        return [t for t in self.all_thoughts if int(t.get("id") or 0) > since and int(t.get("turn") or 0) <= now]

    def _state(self, since: int) -> dict:
        about = {"turn": self.turn, "last_turn": self.last_turn, "file": os.path.basename(os.path.dirname(self.path))}
        if self.cursor < 0:
            return {"turn": 0, "ready": True, "city": {}, "prices": [], "events": [], "agents": [], "trades": [],
                    "fleets": {"sailing": 0, "docked": 0, "attacked": 0}, "thoughts": [], "brain": self._brain(),
                    "replay": about}
        return dict(self.frames[self.cursor], thoughts=self._thoughts(since), brain=self._brain(), replay=about)

    def state(self, since: int = 0) -> dict:
        with self._lock:
            return self._state(since)

    def step(self, since: int = 0) -> Tuple[dict, int]:
        """The next recorded turn, and the status to answer with: 409 and "ended" after the last, as a live run
        that reached --turns answers."""
        with self._lock:
            if self.cursor + 1 >= len(self.frames):
                return {"error": "La grabación termina en el turno {}".format(self.last_turn), "ended": True}, 409
            self.cursor += 1
            return self._state(since), 200

    def map(self) -> dict:
        """The map as it stood on the turn on show (the first one recorded, before that)."""
        with self._lock:
            now, chosen = self.turn, self.maps[0][1]
            for t, m in self.maps:
                if t > now:
                    break
                chosen = m
            return chosen

    def thoughts(self, since: int = 0) -> dict:
        with self._lock:
            return {"thoughts": self._thoughts(since), "brain": self._brain()}


# ---------------------------------------------------------------------------
# The server: spectate's routes, answered from the record
# ---------------------------------------------------------------------------

def make_app(path: str):
    """A Flask app that serves /spectate and /vista3d from the record at *path*. No simulation is built."""
    from flask import Flask, redirect
    from c1600 import ROOT
    from c1600.server import spectate
    rep = Replay(path)
    app = Flask(__name__, static_folder=os.path.join(ROOT, "static"))
    spectate.init(app, lambda: None)
    spectate.replay = rep

    @app.route("/")
    def _home():
        return redirect("/spectate")

    return app


def _port_in_use(port: int) -> bool:
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", int(port))) == 0


def main(argv: Optional[List[str]] = None) -> None:
    import argparse
    import sys
    p = argparse.ArgumentParser(description="Cartagena 1600: play a recorded run in the spectator view, with no simulation")
    p.add_argument("--replay", required=True, metavar="RUN", help="a run's folder (logs/runs/...) or a view.jsonl.gz file")
    p.add_argument("--port", type=int, default=5000)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--view", choices=["spectate", "vista3d"], default="spectate", help="the page to open")
    p.add_argument("--speed", type=float, default=None, help="seconds per turn, as the live view's ?speed=")
    p.add_argument("--from-turn", type=int, default=None, help="start with this recorded turn on show")
    p.add_argument("--no-browser", action="store_true")
    args = p.parse_args(argv)
    if _port_in_use(args.port):
        print("\n  ERROR: something is already serving http://127.0.0.1:{}. Stop it, or use --port <another>.\n".format(args.port))
        sys.exit(1)
    try:
        app = make_app(args.replay)
    except (OSError, ValueError) as e:
        print("\n  ERROR: {}\n".format(e))
        sys.exit(1)
    from c1600.server import spectate
    rep = spectate.replay
    if args.from_turn is not None:
        rep.seek(args.from_turn)
    url = "http://127.0.0.1:{}/{}".format(args.port, args.view) + ("?speed={:g}".format(args.speed) if args.speed else "")
    print("  Grabación: {}".format(rep.path))
    print("  Turnos {} a {}  |  semilla {}  |  arranque {}  |  mapa {}".format(
        rep.frames[0].get("turn"), rep.last_turn, rep.meta.get("seed"), rep.meta.get("start"), rep.meta.get("map")))
    print("  Sin simulación: la vista lee la grabación. Abriendo {} ...".format(url))
    if not args.no_browser:
        import webbrowser
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(debug=False, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
