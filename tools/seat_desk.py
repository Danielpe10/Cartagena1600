# -*- coding: utf-8 -*-
"""tools/seat_desk.py -- starts the seat's desk at the console (c1600/server/seat_desk.py, where the code is since 2026-12-23).

    python tools/seat_desk.py --help

Kept so the command people know still works; everything it takes is the module's own.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    from c1600.server import seat_desk
    seat_desk.main()
