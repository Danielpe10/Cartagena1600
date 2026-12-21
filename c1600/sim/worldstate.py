# -*- coding: utf-8 -*-
"""c1600/sim/worldstate.py -- save a running world and load it back (docs/project/FOUNDATION_PLAN.md, step 1).

    info = worldstate.save(sim, "runs/saves/turn40.world")
    sim  = worldstate.load("runs/saves/turn40.world")

The rule this module keeps: a world saved at turn N and loaded gives, from N+1 on,
exactly the turns it would have given had it never stopped (tests/core/test_worldstate.py).

What is saved
  - the engine and everything it holds: houses, buildings, market, town, Governor,
    fleets, the books of each system (guilds, debts and favour, intel, Cabildo,
    people, residencia), the random generators, its ID counters and the turn log;
  - the state that lives in modules, outside the engine (MODULE STATE below);
  - the value of every constant in config.py at the time, so that a world made with
    a switch changed in memory (config.SKILLS_ENABLED = True) is not resumed without it.

A new piece of module-level state must be added to MODULE STATE by hand. The tests
check that each piece listed is restored; they cannot find one that is missing
(QA review 2026-12-03 found the cast that way). Step 2 moves this state into the engine.

What is not saved: the agent brain (cerebro) and its memory, which belong to the
host that wires a brain to a sim. HouseMemory has its own to_dict.

The file: one line of JSON (the header: turn, seed, code version, a checksum of the
body), then the body as a Python pickle. A pickle can run code when it is read:
load only files this project wrote on this machine. A save is tied to the code that
wrote it; load() refuses a file from other code or other config values unless
force=True. The whole turn log is in the body (about 95 KB a turn). A format that
outlives code changes comes with the system registry (step 2).
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import io
import pickle
import platform
from typing import Any, Dict, List

FORMAT = 2
from c1600 import ROOT


def code_version() -> str:
    """A hash of the simulation's code: every .py in the c1600 package but the brain's.
    Wider than it need be (the server and the maps are in it too), never narrower.
    c1600/brain/ is left out: the brain is not in a save."""
    h = hashlib.sha1()
    files: List[str] = []
    for path in glob.glob(os.path.join(ROOT, "c1600", "**", "*.py"), recursive=True):
        if os.path.join("c1600", "brain") not in os.path.relpath(path, ROOT):
            files.append(path)
    for path in sorted(files, key=lambda p: os.path.relpath(p, ROOT).replace("\\", "/")):
        with open(path, "rb") as fh:
            h.update(fh.read().replace(b"\r\n", b"\n"))     # the same on Windows and Linux
    return h.hexdigest()[:10]


def config_values() -> Dict[str, str]:
    """Every constant in config.py as it stands in memory now."""
    from c1600.sim import config
    return {k: _canon(v) for k, v in sorted(vars(config).items()) if k.isupper()}


def _canon(v: Any) -> str:
    """repr, with sets and dicts in sorted order: a set's own order changes from one process to the next."""
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(sorted(_canon(x) for x in v)) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join(sorted("{}: {}".format(_canon(k), _canon(x)) for k, x in v.items())) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_canon(x) for x in v) + "]"
    return repr(v)


def _buildings(sim: Any) -> List[Any]:
    out = []
    for a in list(getattr(sim, "agents", None) or []):
        out += list(getattr(a, "buildings", None) or [])
    return out


# --------------------------------------------------------------------------- MODULE STATE
def _collect_module_state(sim: Any) -> Dict[str, Any]:
    from c1600.orders import agent_actions; from c1600.systems import market
    from c1600.houses.player import PlayerCasa
    mine = {id(b): b for b in _buildings(sim)}
    return {
        # agent_actions._overrides is keyed by id(building); an id does not survive a
        # save, so the building itself is stored (the pickle keeps it the same object
        # as the one inside the engine) and the key is rebuilt on load.
        "overrides": [(mine[k[0]], k[1], k[2], v) for k, v in agent_actions._overrides.items() if k[0] in mine],
        # the cast: the houses a model decides for; the rules stand aside for them
        "cast": sorted(agent_actions.PERSISTENT_HOUSES),
        "player_id_counter": PlayerCasa._id_counter,
        "alcabala_ordinaria": market._effective_alcabala_ordinaria,
        "alcabala_rates": dict(market._player_alcabala_rates),
    }


def _apply_module_state(sim: Any, state: Dict[str, Any]) -> None:
    """These live in modules, so they are set for the whole process: load a world
    beside a running one only if both are meant to share the cast. Standing orders of
    another world still alive stay in the table (it is one table per process); only
    entries whose id a loaded building took are removed."""
    from c1600.orders import agent_actions; from c1600.sim import ledger; from c1600.systems import market
    from c1600.houses.player import PlayerCasa
    here = {id(b) for b in _buildings(sim)}
    for key in [k for k in agent_actions._overrides if k[0] in here]:
        del agent_actions._overrides[key]        # an entry left by a world now gone, whose id a loaded building took
    for b, kind, good, value in state["overrides"]:
        agent_actions._overrides[(id(b), kind, good)] = value
    agent_actions.PERSISTENT_HOUSES = set(state["cast"])
    PlayerCasa._id_counter = state["player_id_counter"]
    market.set_alcabala_rate(state["alcabala_ordinaria"])
    market.set_alcabala_rates(state["alcabala_rates"])
    ledger.use(sim.ledger)
    sim._use_counters()


# --------------------------------------------------------------------------- save / load
def save(sim: Any, path: str) -> dict:
    """Write the world to `path`. Returns the header."""
    body = pickle.dumps({"sim": sim, "modules": _collect_module_state(sim), "config": config_values()},
                        protocol=pickle.HIGHEST_PROTOCOL)
    header = {
        "format": FORMAT,
        "code_version": code_version(),
        "python": platform.python_version(),
        "turn": int(getattr(sim, "turn", 0) or 0),
        "seed": getattr(sim, "seed", None),
        "houses": len(getattr(sim, "agents", None) or []),
        "body_sha1": hashlib.sha1(body).hexdigest(),
    }
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    tmp = "{}.{}.tmp".format(path, os.getpid())
    with open(tmp, "wb") as fh:
        fh.write(json.dumps(header, sort_keys=True).encode("utf-8") + b"\n")
        fh.write(body)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)                    # a half-written save never replaces a good one
    return header


def read_header(path: str) -> dict:
    with open(path, "rb") as fh:
        try:
            header = json.loads(fh.readline().decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            header = None
    if not isinstance(header, dict):
        raise ValueError("{}: not a saved world (no header)".format(path))
    return header


# A save written before the modules moved into the c1600 package (docs/project/STRUCTURE.md, phase 1,
# 2026-12-05) names classes by their old module: engine.SimEngine, agents.casa.Casa. Such a save
# is refused by the code-version check unless forced (K3); forced, it still loads.
_OLD_PACKAGES = {"agents": "c1600.houses", "buildings": "c1600.buildings", "cerebro": "c1600.brain"}
_OLD_MODULES = {
    **{m: "c1600.sim." + m for m in ("engine", "config", "ledger", "resources", "glossary", "events",
                                      "chronicle", "worldstate")},
    **{m: "c1600.systems." + m for m in ("market", "town", "governor", "gremios", "politics", "cabildo",
                                          "residencia", "intel", "messages", "petitions", "relations", "people",
                                          "obras", "muralla", "fleet", "world", "trade_policy")},
    **{m: "c1600.orders." + m for m in ("agent_actions", "player_gates")},
    **{m: "c1600.map." + m for m in ("city_map", "real_map", "plan_lots", "maps", "ashes_layer", "ashes_view")},
    **{m: "c1600.server." + m for m in ("play_server", "spectate", "run_record", "export_html")},
    "player": "c1600.houses.player",
    "cerebro_cartagena": "c1600.brain.cerebro_cartagena", "house_memory": "c1600.brain.house_memory",
}


def new_module_name(module: str) -> str:
    """The module a class lives in now, for a name a save written before phase 1 carries."""
    head, _, rest = module.partition(".")
    if head in _OLD_PACKAGES:
        return _OLD_PACKAGES[head] + ("." + rest if rest else "")
    return _OLD_MODULES.get(module, module)


class _Unpickler(pickle.Unpickler):
    def find_class(self, module: str, name: str) -> Any:
        return super().find_class(new_module_name(module), name)


def load(path: str, force: bool = False) -> Any:
    """Read a world written by save(). Only load files this project wrote.
    Raises ValueError for a file that is not a save, is damaged, whose header does not
    describe its body, or that was written by other code or under other config values
    (the last two: force=True to try)."""
    header = read_header(path)
    if header.get("format") != FORMAT:
        raise ValueError("{}: save format {} (this code reads {})".format(path, header.get("format"), FORMAT))
    if header.get("code_version") != code_version() and not force:
        raise ValueError(
            "{}: saved by code version {}, this is {}. The world may not run on the same way; "
            "load(path, force=True) to try.".format(path, header.get("code_version"), code_version()))
    with open(path, "rb") as fh:
        fh.readline()
        body = fh.read()
    if hashlib.sha1(body).hexdigest() != header.get("body_sha1"):
        raise ValueError("{}: the body does not match its header (cut short or changed)".format(path))
    try:
        data = _Unpickler(io.BytesIO(body)).load()
    except Exception as ex:                  # a pickle can fail in many ways; one kind of error for the caller
        raise ValueError("{}: cannot be read ({}: {})".format(path, type(ex).__name__, ex))
    if not (isinstance(data, dict) and isinstance(data.get("config"), dict)
            and isinstance(data.get("modules"), dict) and "sim" in data):
        raise ValueError("{}: the body is not a saved world".format(path))
    sim = data["sim"]
    said = (header.get("turn"), header.get("seed"), header.get("houses"))
    held = (int(getattr(sim, "turn", 0) or 0), getattr(sim, "seed", None), len(getattr(sim, "agents", None) or []))
    if said != held:
        raise ValueError("{}: the header says turn, seed, houses {} and the world holds {}".format(path, said, held))
    then, now = data["config"], config_values()
    moved = sorted(k for k in set(then) | set(now) if then.get(k) != now.get(k))
    if moved and not force:
        raise ValueError(
            "{}: config differs from when the world was saved: {}{}. Set the same values, or "
            "load(path, force=True).".format(path, ", ".join(
                "{} was {} now {}".format(k, then.get(k), now.get(k)) for k in moved[:5]),
                "" if len(moved) <= 5 else " and {} more".format(len(moved) - 5)))
    try:
        _apply_module_state(sim, data["modules"])
    except (KeyError, TypeError, AttributeError) as ex:
        raise ValueError("{}: the saved module state cannot be used ({}: {})".format(path, type(ex).__name__, ex))
    return sim
