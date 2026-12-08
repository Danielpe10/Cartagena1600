# -*- coding: utf-8 -*-
"""tools/seat_ledgers.py -- the four ledgers of a house, for the human seat.

The ledgers live in the game since 2026-12-08 (c1600/systems/laurels.py): the engine counts them for every
house and the brain shows a model-played house its own. The seat keeps its own count as before; this file
only passes the names on.
"""
from c1600.systems.laurels import GOVERNOR, LEDGERS, NAMES, POINTS, Ledgers      # noqa: F401
