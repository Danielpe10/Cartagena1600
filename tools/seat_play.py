# -*- coding: utf-8 -*-
"""tools/seat_play.py -- starts the seat's host in the browser (c1600/server/seat_play.py, where the code is since 2026-12-23).

    python tools/seat_play.py --help

Kept so the command people know still works; everything it takes is the module's own.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    from c1600.server import seat_play
    seat_play.main()
