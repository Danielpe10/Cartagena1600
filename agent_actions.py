# -*- coding: utf-8 -*-
"""
agent_actions.py -- let the brain's ACTION line change what a house does
========================================================================
The brain (cerebro/) proposes one action per speaker.  This module validates
it and applies it through the SAME hooks the human player uses:

    Building.player_price_targets[good]   asking-price override
    Building.player_worker_target         head-count override

Nothing else in the simulation is touched, so an agent can never do something
a player could not.  Overrides are temporary: after config.AGENT_ACTION_TTL
turns they are lifted and the house's rule-based behaviour resumes, unless the
brain speaks for that house again.

Grammar (one per speaker):
    HOLD                      lift this house's overrides, let the rules run
    PRICE <good> <+/-N>%      move the asking price of something it sells
    DUMP <good>               undercut the market to clear stock
    HIRE <n>  |  FIRE <n>     change head-count in its main building

Buildings owned by the human player are never touched.
"""

from __future__ import annotations

import os

import re
from typing import Any, Dict, List, Optional, Tuple

import config
from resources import BASE_PRICES

# (building id, kind, good) -> (value we set, turn it expires)
_overrides: Dict[Tuple[int, str, str], Tuple[float, int]] = {}

_OUTPUT_ATTR = {"farm": "raw", "mill": "intermediate", "workshop": "finished"}


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_action(text: str, good_aliases: Optional[Dict[str, str]] = None) -> Optional[dict]:
    """Turn 'PRICE rum -10%' into {'verb': 'PRICE', 'good': 'rum', 'pct': -10}.
    Returns None when the text is not a valid action."""
    if not text:
        return None
    s = text.strip().strip("[].").strip()
    m = re.match(r"^(HOLD|PRICE|DUMP|HIRE|FIRE)\b\s*(.*)$", s, flags=re.I)
    if not m:
        return None
    verb, rest = m.group(1).upper(), m.group(2).strip()
    if verb == "HOLD":
        return {"verb": "HOLD"}
    if verb in ("HIRE", "FIRE"):
        n = re.search(r"\d+", rest)
        return {"verb": verb, "n": int(n.group())} if n else None
    pct = None
    pm = re.search(r"([+\-−]?\s*\d+(?:\.\d+)?)\s*%", rest)
    if pm:
        pct = float(pm.group(1).replace("−", "-").replace(" ", ""))
        rest = rest[:pm.start()].strip()
    good = _resolve_good(rest, good_aliases or {})
    if not good:
        return None
    if verb == "PRICE":
        return {"verb": "PRICE", "good": good, "pct": pct} if pct is not None else None
    return {"verb": "DUMP", "good": good}


def _resolve_good(token: str, aliases: Dict[str, str]) -> Optional[str]:
    t = token.strip().lower().strip("<>\"'")
    if not t:
        return None
    key = t.replace(" ", "_")
    if key in BASE_PRICES:
        return key
    for good, alias in aliases.items():
        if alias.lower() == t:
            return good
    return None


# ---------------------------------------------------------------------------
# Applying
# ---------------------------------------------------------------------------

def _find_agent(sim: Any, name: str) -> Any:
    for a in getattr(sim, "agents", []) or []:
        if getattr(a, "name", None) == name:
            return a
    return None


def _output_good(b: Any) -> Optional[str]:
    attr = _OUTPUT_ATTR.get(str(getattr(b, "building_type", "")))
    chain = getattr(b, "chain", None)
    return getattr(chain, attr, None) if attr and chain is not None else None


def _npc_buildings(agent: Any) -> List[Any]:
    return [b for b in (getattr(agent, "buildings", None) or [])
            if not getattr(b, "is_player_owned", False)]


def _price_bounds(good: str) -> Tuple[float, float]:
    base = BASE_PRICES[good]
    ceil_mult = getattr(config, "PRICE_CEIL_" + good.upper(), config.PRICE_CEIL_MULT)
    return base * config.PRICE_FLOOR_MULT, base * ceil_mult


def _market_price(sim: Any, good: str) -> float:
    log = getattr(sim, "log", None) or []
    if log:
        p = (log[-1].get("market") or {}).get(good)
        if isinstance(p, (int, float)):
            return float(p)
    return BASE_PRICES[good]


# Houses whose orders stay in force until they change them (the model-driven cast).
# For them HOLD means "change nothing"; for everyone else it hands the house back
# to its rules and orders lapse after AGENT_ACTION_TTL turns.
PERSISTENT_HOUSES = {c.strip() for c in os.environ.get("CEREBRO_CAST", "").split(",") if c.strip()}


def apply(sim: Any, name: str, action_text: str, turn: int,
          good_aliases: Optional[Dict[str, str]] = None) -> Tuple[bool, str]:
    """Validate and apply one action.  Returns (applied, message in Spanish)."""
    act = parse_action(action_text, good_aliases)
    if act is None:
        return False, "orden no reconocida"
    agent = _find_agent(sim, name)
    if agent is None:
        return False, "no dirige una casa"
    if getattr(agent, "bankrupt", False):
        return False, "la casa está en quiebra"
    buildings = _npc_buildings(agent)
    persistent = name in PERSISTENT_HOUSES
    expires = 10 ** 9 if persistent else turn + config.AGENT_ACTION_TTL
    label = lambda g: (good_aliases or {}).get(g, g.replace("_", " "))

    if act["verb"] == "HOLD" and persistent:
        return True, "mantiene sus órdenes"

    if act["verb"] == "HOLD":
        lifted = 0
        for b in buildings:
            for key in [k for k in _overrides if k[0] == id(b)]:
                _lift(b, key)
                lifted += 1
        return True, "deja correr el negocio" if lifted == 0 else "retira sus órdenes y deja correr el negocio"

    if not buildings:
        return False, "no tiene talleres ni tierras que mandar"

    if act["verb"] in ("PRICE", "DUMP"):
        good = act["good"]
        b = next((x for x in buildings if _output_good(x) == good), None)
        if b is None:
            return False, "no vende {}".format(label(good))
        lo, hi = _price_bounds(good)
        current = b.player_price_targets.get(good) or b.ask_prices.get(good, BASE_PRICES[good])
        if act["verb"] == "PRICE":
            step = max(-config.AGENT_ACTION_MAX_PRICE_STEP,
                       min(config.AGENT_ACTION_MAX_PRICE_STEP, act["pct"] / 100.0))
            new = current * (1.0 + step)
        else:
            new = _market_price(sim, good) * config.AGENT_ACTION_DUMP_DISCOUNT
        new = round(max(lo, min(hi, new)), 2)
        b.player_price_targets[good] = new
        _overrides[(id(b), "price", good)] = (new, expires)
        verb = "liquida" if act["verb"] == "DUMP" else ("sube" if new > current else "baja")
        return True, "{} {}: {:.2f} → {:.2f} PoE".format(verb, label(good), current, new)

    # HIRE / FIRE -- the building with the most room (hire) or most hands (fire)
    n = max(1, min(config.AGENT_ACTION_MAX_HEADCOUNT_STEP, act["n"]))
    cap = lambda x: int(getattr(x, "_capacity_top", 0) or 0)
    if act["verb"] == "HIRE":
        b = max(buildings, key=lambda x: cap(x) - int(x.workers))
        target = min(cap(b), int(b.workers) + n)
    else:
        b = max(buildings, key=lambda x: int(x.workers))
        target = max(0, int(b.workers) - n)
    before = int(b.workers)
    if target == before:
        return False, "no hay margen para {} brazos".format("contratar" if act["verb"] == "HIRE" else "despedir")
    b.player_worker_target = target
    _overrides[(id(b), "workers", "")] = (float(target), expires)
    return True, "{} brazos: {} → {}".format("contrata" if target > before else "despide", before, target)


def _lift(b: Any, key: Tuple[int, str, str]) -> None:
    """Remove one override, but only if it is still the value we set --
    a human player's own setting is never undone."""
    value, _ = _overrides.pop(key, (None, 0))
    _, kind, good = key
    if kind == "price":
        if b.player_price_targets.get(good) == value:
            b.player_price_targets.pop(good, None)
    elif b.player_worker_target is not None and float(b.player_worker_target) == value:
        b.player_worker_target = None


def expire(sim: Any, turn: int) -> int:
    """Lift every override whose time is up.  Call once per turn, before run_turn()."""
    due = [k for k, (_, until) in _overrides.items() if until <= turn]
    if not due:
        return 0
    by_id = {id(b): b for a in (getattr(sim, "agents", []) or [])
             for b in (getattr(a, "buildings", None) or [])}
    for key in due:
        b = by_id.get(key[0])
        if b is None:
            _overrides.pop(key, None)
        else:
            _lift(b, key)
    return len(due)


def active_count() -> int:
    return len(_overrides)
