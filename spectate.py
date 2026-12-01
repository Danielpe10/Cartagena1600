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
    resp = send_from_directory(os.path.join(_ROOT, "static"), "spectate.html")
    resp.headers["Cache-Control"] = "no-store"          # always the current view, never a cached one
    return resp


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

# The spectator view draws every simulation tile as VISUAL_SCALE x VISUAL_SCALE tiles.
# The simulation's 80x48 map is untouched; only the picture gets room: streets become
# two tiles wide and every block keeps a yard around its buildings.
# These values and the zone pools above are the fallback; studio/world.json overrides them.
VISUAL_SCALE = 2
BLOCK_MARGIN = 1
_MARKET_STALLS = ["puesto_fruta", "puesto_pan", "puesto_tela"]
_WORLD: Dict[str, Any] = {}          # studio/world.json as read


def _load_world() -> None:
    """Read studio/world.json (the city's look as data).  Missing or broken file: keep the defaults."""
    global VISUAL_SCALE, BLOCK_MARGIN, _MARKET_STALLS
    import json
    try:
        with open(os.path.join(_ROOT, "studio", "world.json"), encoding="utf-8") as f:
            w = json.load(f)
    except (OSError, ValueError):
        return
    _WORLD.update(w)
    VISUAL_SCALE = max(1, int(w.get("visual_scale", VISUAL_SCALE)))
    BLOCK_MARGIN = max(0, int(w.get("block_margin", BLOCK_MARGIN)))
    for zone, names in (w.get("zone_sprites") or {}).items():
        if isinstance(names, list):
            _ZONE_SPRITES[zone] = [str(n) for n in names]
    if isinstance(w.get("market_stalls"), list):
        _MARKET_STALLS = [str(n) for n in w["market_stalls"]]


_load_world()


def _rects_of(code: int) -> List[Tuple[int, int, int, int, str]]:
    """Every rectangular block of one tile code as (col, row, width, height, zone)."""
    seen = [[False] * city_map.MAP_COLS for _ in range(city_map.MAP_ROWS)]
    hit = lambda c, r: (c < city_map.MAP_COLS and r < city_map.MAP_ROWS
                        and city_map.grid[r][c] == code and not seen[r][c])
    rects = []
    for r in range(city_map.MAP_ROWS):
        for c in range(city_map.MAP_COLS):
            if not hit(c, r):
                continue
            w = 1
            while hit(c + w, r):
                w += 1
            h = 1
            while all(hit(c + i, r + h) for i in range(w)):
                h += 1
            for rr in range(r, r + h):
                for cc in range(c, c + w):
                    seen[rr][cc] = True
            rects.append((c, r, w, h, city_map.zone_map[r][c]))
    return rects


def _building_rects() -> List[Tuple[int, int, int, int, str]]:
    return _rects_of(city_map.BUILDING)


def _options(names: List[str], sprites: dict) -> List[tuple]:
    """(sprite id, mirrored, tiles wide, tiles deep, cap) for each name, both ways round."""
    out = []
    for entry in names:
        sid, _, cap = str(entry).partition(":")
        if sid not in sprites:
            continue
        fw, fd = sprites[sid]["footprint"]
        out.append((sid, False, fw, fd, int(cap) if cap else 0))
        if fw != fd:
            out.append((sid, True, fd, fw, int(cap) if cap else 0))
    return out


def _placements() -> List[dict]:
    """The whole city as a list of sprites on the picture grid.  Deterministic: same map, same city.

    Order matters: landmarks take the best plots of the Plaza Mayor first, then every block is packed with
    the sprites its zone allows (largest that fits; a mirrored sprite swaps its footprint), then each field
    gets one farm building, then props are scattered in the yards, then ships are moored.
    Everything it needs to know about the look comes from studio/world.json."""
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

    vs, m = VISUAL_SCALE, BLOCK_MARGIN
    used: Dict[str, int] = {}
    out: List[dict] = []

    def put(o, c, r, **extra):
        sid, flip, fw, fd = o[0], o[1], o[2], o[3]
        used[sid] = used.get(sid, 0) + 1
        d = {"sprite": sid, "flip": flip, "c": c, "r": r, "w": fw, "d": fd}
        d.update(extra)
        out.append(d)

    # every block, in picture tiles, with its own map of free cells
    blocks = []
    for (sc, sr, sw, sh, zone) in _building_rects():
        c0, r0, w, h = sc * vs + m, sr * vs + m, sw * vs - 2 * m, sh * vs - 2 * m
        if w >= 1 and h >= 1:
            blocks.append({"c0": c0, "r0": r0, "w": w, "h": h, "zone": zone,
                           "free": [[True] * w for _ in range(h)]})

    def fits(b, o, c, r):
        return (c + o[2] <= b["w"] and r + o[3] <= b["h"]
                and all(b["free"][r + j][c + i] for j in range(o[3]) for i in range(o[2])))

    def take(b, o, c, r):
        for j in range(o[3]):
            for i in range(o[2]):
                b["free"][r + j][c + i] = False

    # 1. landmarks: one each, on the largest plaza blocks
    px, py = city_map.PLAZA_COORD[0] * vs, city_map.PLAZA_COORD[1] * vs
    near = lambda b: abs(b["c0"] + b["w"] / 2 - px) + abs(b["r0"] + b["h"] / 2 - py)
    plaza = (sorted((b for b in blocks if b["zone"] == city_map.ZONE_PLAZA_MAYOR), key=lambda b: -b["w"] * b["h"])
             + sorted((b for b in blocks if b["zone"] != city_map.ZONE_PLAZA_MAYOR), key=near))   # no room on the plaza: nearest block
    for o_pair in [_options([name], sprites) for name in _WORLD.get("landmarks", [])]:
        placed = False
        for b in plaza:
            for o in o_pair:
                if b["free"][0][0] and fits(b, o, 0, 0) and not used.get(o[0]):
                    take(b, o, 0, 0)
                    put(o, b["c0"], b["r0"])
                    placed = True
                    break
            if placed:
                break

    # 2. pack every block from its zone's pool
    for b in blocks:
        options = _options(_ZONE_SPRITES.get(b["zone"], _ZONE_SPRITES[city_map.ZONE_INTERIOR]), sprites)
        for r in range(b["h"]):
            for c in range(b["w"]):
                if not b["free"][r][c]:
                    continue
                ok = [o for o in options if fits(b, o, c, r) and (not o[4] or used.get(o[0], 0) < o[4])]
                if not ok:
                    continue
                biggest = max(o[2] * o[3] for o in ok)
                ok = [o for o in ok if o[2] * o[3] >= biggest - 2]
                least = min(used.get(o[0], 0) for o in ok)                   # spread the kinds evenly
                ok = [o for o in ok if used.get(o[0], 0) <= least + 1]
                o = ok[_crc(b["c0"] + c, b["r0"] + r, b["zone"]) % len(ok)]
                take(b, o, c, r)
                put(o, b["c0"] + c, b["r0"] + r)

    # 3. one farm building at the back corner of each field
    farm = _options(_WORLD.get("field_buildings", []), sprites)
    if farm:
        for n, (sc, sr, sw, sh, _zone) in enumerate(sorted(_rects_of(city_map.FIELD))):
            ok = [o for o in farm if o[2] + 2 <= sw * vs and o[3] + 2 <= sh * vs
                  and (not o[4] or used.get(o[0], 0) < o[4])]
            if not ok:
                continue
            least = min(used.get(o[0], 0) for o in ok)
            ok = [o for o in ok if used.get(o[0], 0) == least]
            o = ok[_crc(sc, sr, "farm") % len(ok)]
            put(o, sc * vs + 1, sr * vs + 1)

    # 4. props in the yards (the free margin of each block); people walk around them
    props = [p for p in _WORLD.get("props", []) if p in sprites]
    if props:
        for b in blocks:
            share = _WORLD.get("prop_share", {}).get(b["zone"], 0.0)
            for r in range(-m, b["h"] + m):
                for c in range(-m, b["w"] + m):
                    inside = 0 <= r < b["h"] and 0 <= c < b["w"]
                    if (inside and not b["free"][r][c]) or (_crc(b["c0"] + c, b["r0"] + r, "prop") % 1000) / 1000.0 >= share:
                        continue
                    sid = props[_crc(c, r, b["c0"]) % len(props)]
                    out.append({"sprite": sid, "flip": _crc(r, c) % 2 == 1, "c": b["c0"] + c, "r": b["r0"] + r,
                                "w": 1, "d": 1, "walk": True})

    # 5. market stalls on the ring around the plaza
    stalls = [s for s in _MARKET_STALLS if s in sprites]
    if stalls:
        for r in range(city_map.MAP_ROWS):
            for c in range(city_map.MAP_COLS):
                if city_map.grid[r][c] == city_map.MARKET and (c * 2 + r) % 3 == 0:
                    out.append({"sprite": stalls[_crc(c, r) % len(stalls)], "flip": _crc(r, c) % 2 == 1,
                                "c": c * vs, "r": r * vs, "w": 1, "d": 1, "walk": True})

    # 6. ships at their moorings (simulation tile coordinates in world.json)
    for ship in _WORLD.get("ships", []):
        if ship.get("sprite") in sprites:
            fw, fd = sprites[ship["sprite"]]["footprint"]
            out.append({"sprite": ship["sprite"], "flip": bool(ship.get("flip")), "c": int(ship["c"] * vs),
                        "r": int(ship["r"] * vs), "w": fw, "d": fd, "walk": True, "ship": True})

    _placements_cache = out
    return out


@bp.route("/api/spectate/map")
def spectate_map():
    data = dict(city_map.snapshot())
    data["placements"] = _placements()
    data["vs"] = VISUAL_SCALE
    resp = jsonify(data)
    resp.headers["Cache-Control"] = "no-store"
    return resp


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
