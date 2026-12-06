"""Cartagena 1600: the game, one importable package (docs/STRUCTURE.md, phase 1).

    sim/      the turn engine and its foundations: engine, config, ledger, resources, worldstate ...
    systems/  one area of the world each: market, town, governor, guilds, Cabildo, intel, works ...
    houses/   the houses: rule-driven ones, merchants, the player's
    buildings/ what a house owns and works
    orders/   every order any house gives passes here (ruling A4)
    brain/    the agent brain
    map/      the city's maps and the 1586 layer
    server/   the game server, the stream view, the run record
"""
import os

# The repository root: static/, studio/, logs/, docs/ are found from here, wherever a module sits.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
