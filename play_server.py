# -*- coding: utf-8 -*-
"""Start the game server: `python play_server.py --spectate`, `--start 1586`, `--player "Don Diego"` ...

The server itself is c1600/server/play_server.py (docs/project/STRUCTURE.md, phase 1). This file keeps the
command everyone knows; it runs that module as the program, exactly as `python -m c1600.server.play_server`.
`python play_server.py --replay <run folder>` is the one exception: it runs c1600/server/replay.py instead.
"""
import os
import runpy
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if "--replay" in sys.argv[1:]:        # a recorded run in the spectator view: no simulation is loaded at all
    from c1600.server import replay
    replay.main(sys.argv[1:])
    sys.exit(0)
runpy.run_module("c1600.server.play_server", run_name="__main__", alter_sys=True)
