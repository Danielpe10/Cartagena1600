"""Cartagena 1600: the game, one importable package (docs/project/STRUCTURE.md, phase 1).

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


# The layers of the game, lowest first (docs/project/STRUCTURE.md, docs/project/ARCHITECTURE.md). A module may import a
# module of its own layer or of a lower one, never of a higher one. tools/build_ontology.py writes this
# table, every module's layer and the imports between layers into studio/ontology.json ("code_layout"),
# and its consistency check (run by the tests) fails on an import that goes up and is not listed below.
# Members are dotted prefixes under c1600; the longest prefix that matches a module decides its layer.
LAYERS = [
    ("foundations", "Numbers, goods and chains, period words, the named money flows. Import nothing of the game.",
     ["c1600", "c1600.sim.config", "c1600.sim.resources", "c1600.sim.glossary", "c1600.sim.ledger"]),
    ("world", "Houses, buildings and the systems of the city: what exists and how it moves in a turn.",
     ["c1600.houses", "c1600.buildings", "c1600.systems", "c1600.sim.events", "c1600.sim.chronicle"]),
    ("orders", "Every order any house, the Governor or the player gives: parsed, gated, applied, recorded (A4).",
     ["c1600.orders"]),
    ("run", "The turn engine that calls the world in order, and the save of a whole world.",
     ["c1600.sim.engine", "c1600.sim.worldstate", "c1600.sim"]),
    ("brain", "The agent brain: briefings, model calls, memory. Returns orders; never touches the world.",
     ["c1600.brain"]),
    ("view", "What people see and drive: the maps, the server, the stream view, the run record.",
     ["c1600.map", "c1600.server"]),
]

# Imports that go up a layer today, each with its reason. An entry is removed when the import is.
LAYER_EXCEPTIONS = {
    ("c1600.systems.obras", "c1600.orders.agent_actions"):
        "the book of works reads the standing order a house gave its building (repair, rebuild)",
    ("c1600.systems.muralla", "c1600.orders.agent_actions"):
        "the wall's auction reads the BID orders the houses gave",
    ("c1600.sim.engine", "c1600.server.export_html"):
        "SimEngine.write_html builds the HTML report; it belongs in the view layer (phase 2)",
}


def layer_of(module: str) -> str:
    """The layer a dotted module name under c1600 belongs to."""
    best, name = -1, "view"
    for layer, _, members in LAYERS:
        for m in members:
            if (module == m or module.startswith(m + ".")) and len(m) > best:
                best, name = len(m), layer
    return name
