# -*- coding: utf-8 -*-
"""Start the game server: `python play_server.py --spectate`, `--start 1586`, `--player "Don Diego"` ...

The server itself is c1600/server/play_server.py (docs/STRUCTURE.md, phase 1). This file keeps the
command everyone knows; it runs that module as the program, exactly as `python -m c1600.server.play_server`.
"""
import os
import runpy
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
runpy.run_module("c1600.server.play_server", run_name="__main__", alter_sys=True)
