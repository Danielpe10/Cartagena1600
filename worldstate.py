# -*- coding: utf-8 -*-
"""worldstate.py -- save a running world and load it back (docs/FOUNDATION_PLAN.md, step 1).

    info = worldstate.save(sim, "runs/saves/turn40.world")
    sim  = worldstate.load("runs/saves/turn40.world")

The rule this module keeps: a world saved at turn N and loaded gives, from N+1 on,
exactly the turns it would have given had it never stopped (tests/test_worldstate.py).

What is saved
  - the engine and everything it holds: houses, buildings, market, town, Governor,
    fleets, the books of each system (guilds, debts and favour, intel, Cabildo,
    people, residencia), the random generators and the turn log;
  - the state that lives in modules, outside the engine (MODULE STATE below).
    A new piece of module-level state must be added there, or the test above fails.

What is not saved: the agent brain (cerebro) and its memory, which belong to the
host that wires a brain to a sim. HouseMemory has its own to_dict.

The file: one line of JSON (the header: turn, seed, code version), then the body
as a Python pickle. A pickle can run code when it is read: load only files this
project wrote. A save is tied to the code that wrote it; load() refuses a file
from other code unless force=True. A format that outlives code changes comes
with the system registry (step 2), where each system declares its own state.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import pickle
from typing import Any, Dict, List

FORMAT = 1
ROOT = os.path.dirname(os.path.abspath(__file__))


def code_version() -> str:
    """A hash of the simulation's code: every .py in the root, agents/ and buildings/."""
    h = hashlib.sha1()
    files: List[str] = []
    for pattern in ("*.py", os.path.join("agents", "*.py"), os.path.join("buildings", "*.py")):
        files += glob.glob(os.path.join(ROOT, pattern))
    for path in sorted(files, key=lambda p: os.path.relpath(p, ROOT).replace("\\", "/")):
        with open(path, "rb") as fh:
            h.update(fh.read().replace(b"\r\n", b"\n"))     # the same on Windows and Linux
    return h.hexdigest()[:10]


def _buildings(sim: Any) -> List[Any]:
    out = []
    for a in list(getattr(sim, "agents", None) or []):
        out += list(getattr(a, "buildings", None) or [])
    return out


# --------------------------------------------------------------------------- MODULE STATE
def _collect_module_state(sim: Any) -> Dict[str, Any]:
    import agent_actions, market
    import agents.merchant as merchant
    from agents.base import Agent
    from player import PlayerCasa
    mine = {id(b): b for b in _buildings(sim)}
    return {
        # agent_actions._overrides is keyed by id(building); an id does not survive a
        # save, so the building itself is stored (the pickle keeps it the same object
        # as the one inside the engine) and the key is rebuilt on load.
        "overrides": [(mine[k[0]], k[1], k[2], v) for k, v in agent_actions._overrides.items() if k[0] in mine],
        "shipment_next": merchant.shipment_counter(),
        "agent_id_counter": Agent._id_counter,
        "player_id_counter": PlayerCasa._id_counter,
        "alcabala_ordinaria": market._effective_alcabala_ordinaria,
        "alcabala_rates": dict(market._player_alcabala_rates),
    }


def _apply_module_state(sim: Any, state: Dict[str, Any]) -> None:
    import agent_actions, ledger, market
    import agents.merchant as merchant
    from agents.base import Agent
    from player import PlayerCasa
    for b, kind, good, value in state["overrides"]:
        agent_actions._overrides[(id(b), kind, good)] = value
    merchant.set_shipment_counter(state["shipment_next"])
    Agent._id_counter = state["agent_id_counter"]
    PlayerCasa._id_counter = state["player_id_counter"]
    market.set_alcabala_rate(state["alcabala_ordinaria"])
    market.set_alcabala_rates(state["alcabala_rates"])
    ledger.use(sim.ledger)


# --------------------------------------------------------------------------- save / load
def save(sim: Any, path: str) -> dict:
    """Write the world to `path`. Returns the header."""
    header = {
        "format": FORMAT,
        "code_version": code_version(),
        "turn": int(getattr(sim, "turn", 0) or 0),
        "seed": getattr(sim, "seed", None),
        "houses": len(getattr(sim, "agents", None) or []),
    }
    body = pickle.dumps({"sim": sim, "modules": _collect_module_state(sim)}, protocol=pickle.HIGHEST_PROTOCOL)
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(json.dumps(header, sort_keys=True).encode("utf-8") + b"\n")
        fh.write(body)
    os.replace(tmp, path)                    # a half-written save never replaces a good one
    return header


def read_header(path: str) -> dict:
    with open(path, "rb") as fh:
        return json.loads(fh.readline().decode("utf-8"))


def load(path: str, force: bool = False) -> Any:
    """Read a world written by save(). Only load files this project wrote."""
    with open(path, "rb") as fh:
        header = json.loads(fh.readline().decode("utf-8"))
        if header.get("format") != FORMAT:
            raise ValueError("{}: save format {} (this code reads {})".format(path, header.get("format"), FORMAT))
        if header.get("code_version") != code_version() and not force:
            raise ValueError(
                "{}: saved by code version {}, this is {}. The world may not run on the same way; "
                "load(path, force=True) to try.".format(path, header.get("code_version"), code_version()))
        data = pickle.loads(fh.read())
    sim = data["sim"]
    _apply_module_state(sim, data["modules"])
    return sim
