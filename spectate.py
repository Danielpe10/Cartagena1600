# -*- coding: utf-8 -*-
"""
spectate.py -- stream-ready spectator view for Cartagena 1600
=============================================================
Adds three routes to the play server without touching the game UI:

    GET  /spectate               full-screen view (static/spectate.html)
    GET  /api/spectate/state     city + agents + thoughts, no side effects
    POST /api/spectate/step      advance one turn, feed the brain, return state

The view is meant to be captured by OBS as a browser source:
    http://localhost:5000/spectate?speed=12

What this module decides server-side, once per turn:
  - where each trading house LIVES on the 80x48 city map (stable for the run)
  - what ERRAND it runs this turn (market / dock / palace / work at home),
    derived from what the house actually did in the simulation
The browser does the walking (path-finding and animation).
"""

from __future__ import annotations

import os
import sys
import threading
import zlib
from collections import deque
from typing import Any, Callable, Dict, List, Optional, Tuple

from flask import Blueprint, jsonify, request, send_from_directory

import agent_actions
import city_map

_ROOT = os.path.dirname(os.path.abspath(__file__))
if os.path.join(_ROOT, "cerebro") not in sys.path:
    sys.path.insert(0, os.path.join(_ROOT, "cerebro"))
import cerebro_cartagena as cerebro  # noqa: E402

bp = Blueprint("spectate", __name__)

_get_sim: Callable[[], Any] = lambda: None
_brain: Optional[cerebro.Cerebro] = None
_step_lock = threading.Lock()
_homes: Dict[str, Tuple[int, int]] = {}
_last_fleet_state: Dict[str, str] = {}

Coord = Tuple[int, int]


def init(app, get_sim: Callable[[], Any]) -> None:
    """Register the spectate routes on *app*.  *get_sim* returns the SimEngine."""
    global _get_sim
    _get_sim = get_sim
    app.register_blueprint(bp)


def brain() -> cerebro.Cerebro:
    global _brain
    if _brain is None:
        _brain = cerebro.Cerebro()
        _brain.on_action = _apply_action
    return _brain


def _apply_action(name: str, action: str, turn: int):
    """Called from the brain's thread.  Takes the step lock so an order is
    never applied half-way through a turn."""
    sim = _get_sim()
    if sim is None:
        return False, "sin simulación"
    with _step_lock:
        return agent_actions.apply(sim, name, action, sim.turn, cerebro.GOOD_ES)


# ---------------------------------------------------------------------------
# Map helpers
# ---------------------------------------------------------------------------

def _reachable_from(start: Coord) -> set:
    seen = {start}
    q = deque([start])
    while q:
        c, r = q.popleft()
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c + dc, r + dr)
            if (0 <= n[0] < city_map.MAP_COLS and 0 <= n[1] < city_map.MAP_ROWS
                    and city_map.walkable[n[1]][n[0]] and n not in seen):
                seen.add(n)
                q.append(n)
    return seen


def _next_to(c: int, r: int, code: int) -> bool:
    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nc, nr = c + dc, r + dr
        if 0 <= nc < city_map.MAP_COLS and 0 <= nr < city_map.MAP_ROWS and city_map.grid[nr][nc] == code:
            return True
    return False


def _build_pools() -> Dict[str, List[Coord]]:
    reach = _reachable_from(city_map.MARKET_COORD)
    pools: Dict[str, List[Coord]] = {k: [] for k in
                                     ("field", "town", "port", "dock", "market", "palace", "plaza")}
    for (c, r) in sorted(reach):
        code = city_map.grid[r][c]
        zone = city_map.zone_map[r][c]
        if code == city_map.FIELD:
            pools["field"].append((c, r))
        elif code == city_map.DOCK:
            pools["dock"].append((c, r))
        elif code == city_map.MARKET:
            pools["market"].append((c, r))
        elif code == city_map.PLAZA:
            pools["plaza"].append((c, r))
        elif code == city_map.STREET and _next_to(c, r, city_map.BUILDING):
            if zone == city_map.ZONE_PUERTO:
                pools["port"].append((c, r))
            elif zone in (city_map.ZONE_INTERIOR, city_map.ZONE_BARRIO_ESCLAVO):
                pools["town"].append((c, r))
    pc, pr = city_map.PALACE_COORD
    pools["palace"] = [(c, r) for (c, r) in reach if abs(c - pc) <= 2 and abs(r - pr) <= 2] or [city_map.PALACE_COORD]
    for k in ("port", "dock"):
        if not pools[k]:
            pools[k] = [city_map.DOCK_START_COORD]
    return pools


_POOLS = _build_pools()


def _crc(*parts: Any) -> int:
    return zlib.crc32("|".join(str(p) for p in parts).encode("utf-8"))


def _pick(pool: List[Coord], *key: Any) -> Coord:
    return pool[_crc(*key) % len(pool)]


def _home_class(agent: dict) -> str:
    if agent.get("agent_type") == "merchant":
        return "dock"
    b = (agent.get("buildings") or [{}])[0]
    btype, chain = str(b.get("building_type", "")), str(b.get("chain", ""))
    if "fish" in chain:
        return "port"
    if btype == "farm":
        return "field"
    if btype == "bodega":
        return "port"
    return "town"


def _assign_homes(agents: List[dict]) -> None:
    """Give every house a stable home tile, spread evenly over its district."""
    new = [a for a in agents if a.get("name") not in _homes]
    if not new:
        return
    by_class: Dict[str, List[dict]] = {}
    for a in new:
        by_class.setdefault(_home_class(a), []).append(a)
    used = set(_homes.values())
    for cls, group in by_class.items():
        pool = _POOLS[cls]
        step = max(1, len(pool) // (len(group) + 1))
        for i, a in enumerate(group):
            idx = ((i + 1) * step + _crc(a.get("name")) % max(1, step // 2)) % len(pool)
            for _ in range(len(pool)):
                if pool[idx] not in used:
                    break
                idx = (idx + 1) % len(pool)
            _homes[a["name"]] = pool[idx]
            used.add(pool[idx])


# ---------------------------------------------------------------------------
# Errands: what did this house do this turn, and where does that take it?
# ---------------------------------------------------------------------------

def _errands(tl: dict) -> Dict[str, Tuple[str, Coord, str]]:
    turn = tl.get("turn", 0)
    traded: Dict[str, float] = {}
    for t in tl.get("trades") or []:
        value = float(t.get("qty", 0) or 0) * float(t.get("price", 0) or 0)
        for side in ("buyer", "seller"):
            name = t.get(side)
            if name:
                traded[name] = traded.get(name, 0.0) + value

    fleet_event: Dict[str, str] = {}
    for f in tl.get("fleets") or []:
        fid, state, owner = str(f.get("id")), str(f.get("state")), f.get("merchant")
        if _last_fleet_state.get(fid) != state and owner:
            fleet_event[owner] = "zarpa" if state == "sailing" else "atraca"
        _last_fleet_state[fid] = state

    out: Dict[str, Tuple[str, Coord, str]] = {}
    for a in tl.get("agents") or []:
        name = a.get("name")
        home = _homes.get(name, city_map.PLAZA_COORD)
        if a.get("bankrupt"):
            if _crc(name, turn) % 5 == 0:
                out[name] = ("palace", _pick(_POOLS["palace"], name, turn), "pide clemencia al Gobernador")
            else:
                out[name] = ("home", home, "en la ruina")
        elif name in fleet_event:
            out[name] = ("dock", _pick(_POOLS["dock"], name, turn), "su flota " + fleet_event[name])
        elif name in traded:
            out[name] = ("market", _pick(_POOLS["market"] + _POOLS["plaza"][::6], name, turn),
                         "negocia en el mercado ({:.0f} PoE)".format(traded[name]))
        elif a.get("agent_type") == "merchant":
            out[name] = ("dock", _pick(_POOLS["dock"], name, turn), "vigila el muelle")
        else:
            out[name] = ("work", home, "trabaja en su casa")
    return out


# ---------------------------------------------------------------------------
# State payload
# ---------------------------------------------------------------------------

# Engine pseudo-parties, as the audience should read them
_PARTY = {"TOWN": "la ciudad", "MERCADO": "el mercado", "ENDOWMENT": "la subsistencia", "CROWN": "la Corona"}


def _empty_state() -> dict:
    return {"turn": 0, "ready": _get_sim() is not None, "city": {}, "prices": [], "events": [],
            "agents": [], "trades": [], "fleets": {"sailing": 0, "docked": 0, "attacked": 0},
            "thoughts": [], "brain": brain().status()}


def _build_state(tl: dict, since: int) -> dict:
    agents = tl.get("agents") or []
    _assign_homes(agents)
    errands = _errands(tl)
    town = tl.get("town") or {}
    gov = tl.get("governor") or {}
    market = tl.get("market") or {}

    prices = []
    for good in market:
        p = cerebro._price_of(market, good)
        base = cerebro._BASE.get(good)
        if p is None or not base:
            continue
        prices.append({"good": good, "name": cerebro.GOOD_ES.get(good, good.replace("_", " ")),
                       "price": round(p, 2), "pct": round(100.0 * (p - base) / base)})
    prices.sort(key=lambda d: -abs(d["pct"]))

    out_agents = []
    for a in agents:
        name = a.get("name")
        arche = str(a.get("archetype") or "")
        kind = cerebro.SPRITE_KIND.get(arche, "mercader")
        errand, target, doing = errands.get(name, ("work", _homes.get(name, city_map.PLAZA_COORD), ""))
        out_agents.append({
            "id": a.get("id"), "name": name, "kind": kind, "archetype": arche,
            "type": a.get("agent_type"), "gold": round(float(a.get("gold") or 0)),
            "flow": round(float(a.get("true_cash_flow") or 0)),
            "bankrupt": bool(a.get("bankrupt")), "ships": int(a.get("ships_owned") or 0),
            "home": list(_homes.get(name, city_map.PLAZA_COORD)),
            "errand": errand, "target": list(target), "doing": doing,
        })

    trades = sorted(tl.get("trades") or [],
                    key=lambda t: -float(t.get("qty", 0) or 0) * float(t.get("price", 0) or 0))[:6]
    fleets = tl.get("fleets") or []
    events = ["{}: {}".format(e.get("name", ""), str(e.get("description", ""))[:140])
              for e in (tl.get("events") or []) if e.get("name") not in ("CROWN",)][:8]

    return {
        "turn": tl.get("turn", 0),
        "ready": True,
        "city": {
            "population": int(town.get("population") or 0),
            "tier": town.get("tier_name", ""),
            "happiness": round(float(town.get("happiness") or 0), 3),
            "idle": int(town.get("available_workers") or 0),
            "slum": round(float(town.get("slum_index") or 0), 3),
            "treasury": round(float(gov.get("treasury") or 0)),
            "tax": round(float(gov.get("tax_rate") or 0), 4),
            "bankrupt": sum(1 for a in agents if a.get("bankrupt")),
            "houses": len(agents),
        },
        "prices": prices[:14],
        "events": events,
        "agents": out_agents,
        "trades": [{"buyer": _PARTY.get(t.get("buyer"), t.get("buyer")),
                    "seller": _PARTY.get(t.get("seller"), t.get("seller")),
                    "good": cerebro.GOOD_ES.get(t.get("resource"), t.get("resource")),
                    "qty": round(float(t.get("qty") or 0), 1), "price": round(float(t.get("price") or 0), 2)}
                   for t in trades],
        "fleets": {"sailing": sum(1 for f in fleets if f.get("state") == "sailing"),
                   "docked": sum(1 for f in fleets if f.get("state") != "sailing"),
                   "attacked": sum(1 for f in fleets if f.get("attack_log"))},
        "palace": list(city_map.PALACE_COORD),
        "thoughts": brain().thoughts_since(since),
        "brain": brain().status(),
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@bp.route("/spectate")
def spectate_page():
    return send_from_directory(os.path.join(_ROOT, "static"), "spectate.html")


# ---------------------------------------------------------------------------
# Buildings as objects: fill every BUILDING block of the map with sprites
# ---------------------------------------------------------------------------

# Which sprites may stand in which zone, until every kind has its own art.
# A trailing number caps how many of that sprite the whole city gets.
_ZONE_SPRITES = {
    city_map.ZONE_INTERIOR:       ["casa_alta", "casa_baja", "casa_baja", "taller", "panaderia", "taberna", "molino:2"],
    city_map.ZONE_PLAZA_MAYOR:    ["aduana:2", "casa_alta"],
    city_map.ZONE_PUERTO:         ["taberna", "casa_baja", "taller"],
    city_map.ZONE_BARRIO_ESCLAVO: ["casa_baja", "panaderia", "casa_alta"],
}
_placements_cache: Optional[List[dict]] = None


def _building_rects() -> List[Tuple[int, int, int, int, str]]:
    """Every rectangular block of BUILDING tiles as (col, row, width, height, zone)."""
    seen = [[False] * city_map.MAP_COLS for _ in range(city_map.MAP_ROWS)]
    is_b = lambda c, r: (c < city_map.MAP_COLS and r < city_map.MAP_ROWS
                         and city_map.grid[r][c] == city_map.BUILDING and not seen[r][c])
    rects = []
    for r in range(city_map.MAP_ROWS):
        for c in range(city_map.MAP_COLS):
            if not is_b(c, r):
                continue
            w = 1
            while is_b(c + w, r):
                w += 1
            h = 1
            while all(is_b(c + i, r + h) for i in range(w)):
                h += 1
            for rr in range(r, r + h):
                for cc in range(c, c + w):
                    seen[rr][cc] = True
            rects.append((c, r, w, h, city_map.zone_map[r][c]))
    return rects


def _placements() -> List[dict]:
    """Deterministic layout: each block is packed with sprites that fit, largest first.
    A mirrored sprite swaps its footprint, which doubles the shapes available."""
    global _placements_cache
    if _placements_cache is not None:
        return _placements_cache
    import json
    try:
        with open(os.path.join(_ROOT, "static", "buildings.json"), encoding="utf-8") as f:
            sprites = json.load(f)["sprites"]
    except (OSError, ValueError, KeyError):
        _placements_cache = []
        return _placements_cache

    used: Dict[str, int] = {}
    out: List[dict] = []
    for (c0, r0, w, h, zone) in _building_rects():
        names = _ZONE_SPRITES.get(zone, _ZONE_SPRITES[city_map.ZONE_INTERIOR])
        options = []
        for entry in names:
            sid, _, cap = entry.partition(":")
            if sid not in sprites:
                continue
            fw, fd = sprites[sid]["footprint"]
            options.append((sid, False, fw, fd, int(cap) if cap else 0))
            if fw != fd:
                options.append((sid, True, fd, fw, int(cap) if cap else 0))
        free = [[True] * w for _ in range(h)]
        for r in range(h):
            for c in range(w):
                if not free[r][c]:
                    continue
                fits = [o for o in options
                        if c + o[2] <= w and r + o[3] <= h
                        and all(free[r + j][c + i] for j in range(o[3]) for i in range(o[2]))
                        and (not o[4] or used.get(o[0], 0) < o[4])]
                if not fits:
                    continue
                biggest = max(o[2] * o[3] for o in fits)
                fits = [o for o in fits if o[2] * o[3] >= biggest - 2]
                sid, flip, fw, fd, _ = fits[_crc(c0 + c, r0 + r, zone) % len(fits)]
                for j in range(fd):
                    for i in range(fw):
                        free[r + j][c + i] = False
                used[sid] = used.get(sid, 0) + 1
                out.append({"sprite": sid, "flip": flip, "c": c0 + c, "r": r0 + r, "w": fw, "d": fd})

    stalls = [s for s in ("puesto_fruta", "puesto_pan", "puesto_tela") if s in sprites]
    if stalls:
        for r in range(city_map.MAP_ROWS):
            for c in range(city_map.MAP_COLS):
                if city_map.grid[r][c] == city_map.MARKET and (c * 2 + r) % 3 == 0:
                    out.append({"sprite": stalls[_crc(c, r) % len(stalls)], "flip": _crc(r, c) % 2 == 1,
                                "c": c, "r": r, "w": 1, "d": 1, "walk": True})
    _placements_cache = out
    return out


@bp.route("/api/spectate/map")
def spectate_map():
    data = dict(city_map.snapshot())
    data["placements"] = _placements()
    return jsonify(data)


@bp.route("/api/spectate/state")
def spectate_state():
    sim = _get_sim()
    since = request.args.get("since", 0, type=int)
    if sim is None or not sim.log:
        return jsonify(_empty_state())
    with _step_lock:
        return jsonify(_build_state(sim.log[-1], since))


@bp.route("/api/spectate/thoughts")
def spectate_thoughts():
    since = request.args.get("since", 0, type=int)
    return jsonify({"thoughts": brain().thoughts_since(since), "brain": brain().status()})


@bp.route("/api/spectate/step", methods=["POST"])
def spectate_step():
    sim = _get_sim()
    if sim is None:
        return jsonify({"error": "Simulation not started"}), 503
    since = request.args.get("since", 0, type=int)
    with _step_lock:
        agent_actions.expire(sim, sim.turn)
        tl = sim.run_turn()
        brain().submit(tl)
        return jsonify(_build_state(tl, since))
