# -*- coding: utf-8 -*-
"""
c1600/server/spectate.py -- stream-ready spectator view for Cartagena 1600
=============================================================
Adds the spectator's routes to the play server without touching the game UI (the full list: grep
`@bp.route` below; /vista3d, voxels, stages, map and thoughts are not drawn here). Among them:

    GET  /spectate               full-screen view (static/spectate.html)
    GET  /api/spectate/state     city + agents + thoughts, no side effects
    POST /api/spectate/step      advance one turn, feed the brain, return state
    GET  /api/spectate/sprite/<sprite>/<stage>.png
                                 a building in a stage of the 1586 layer (burned, ruined, under works),
                                 derived from its approved art by tools/art/ashes.py, as the layer's preview does

The view is meant to be captured by OBS as a browser source:
    http://localhost:5000/spectate?speed=12

What this module decides server-side, once per turn:
  - where each trading house LIVES on the 80x48 city map (stable for the run)
  - what ERRAND it runs this turn (market / dock / palace / work at home),
    derived from what the house actually did in the simulation
The browser does the walking (path-finding and animation).
"""

from __future__ import annotations

import math
import os
import random
import sys
import threading
import weakref
import zlib
from collections import deque
from typing import Any, Callable, Dict, List, Optional, Tuple

from flask import Blueprint, abort, current_app, jsonify, request, send_file, send_from_directory

from c1600.orders import agent_actions
from c1600.map import city_map
from c1600.sim import config as cfg
from c1600.sim import resources

from c1600 import ROOT as _ROOT
from c1600.brain import cerebro_cartagena as cerebro  # noqa: E402

bp = Blueprint("spectate", __name__)

_get_sim: Callable[[], Any] = lambda: None
_brain: Optional[cerebro.Cerebro] = None
_step_lock = threading.Lock()
on_turn: Optional[Callable[..., None]] = None   # play_server's run recorder: on_turn(turn_log, map_state)
max_turns: Optional[int] = None                 # play_server --turns: the run ends there
on_end: Optional[Callable[[str], Any]] = None   # play_server: finish the run's record
view_record: Optional[Any] = None               # replay.ViewWriter: keeps what the view is told, turn by turn
replay: Optional[Any] = None                    # replay.Replay: the routes answer from a recorded run, no simulation
_homes: Dict[str, Tuple[int, int]] = {}
_seats: Dict[str, Tuple[int, int]] = {}         # the richest houses' seats round the Plaza Mayor: where their heads live (_assign_seats)
_seats_given = False
_sites: "weakref.WeakKeyDictionary[Any, Tuple[int, int]]" = weakref.WeakKeyDictionary()   # building -> where it stands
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
        _brain._wired_by_server = True       # a brain set from outside (the seat game's plaza, which gives no orders
    if getattr(_brain, "_wired_by_server", False):       # to anyone) is left as its host made it
        _wire(_brain)
    return _brain


_wired_sim: Any = None
_wire_lock = threading.Lock()


def _wire(b: cerebro.Cerebro) -> None:
    """Give the server's brain every way into the simulation that agent_actions.wire gives the tools' brains: typed
    orders (up to three a turn), their preview, letters, and what each house may order (its options, its buildings).
    Until 2026-12-07 the server set the text order alone, so a live run played on the old one-order path and a house
    was never told which buildings it had.  Each way in takes the step lock, as the text order does; done again
    when the simulation is replaced."""
    global _wired_sim
    sim = _get_sim() if _get_sim else None
    if sim is None or sim is _wired_sim or not getattr(b, "actions_enabled", True):
        return                         # CEREBRO_ACTIONS=0: no orders, so the plain briefing, as before (QA 2026-12-07)
    with _wire_lock:                   # two requests at once must not wrap a hook twice: the step lock is not reentrant
        if sim is _wired_sim:
            return
        agent_actions.wire(b, sim, cerebro.GOOD_ES)
        def locked(fn):
            def call(*a, **k):
                with _step_lock:
                    return fn(*a, **k)
            return call
        for hook in ("on_orders", "on_preview", "on_messages", "order_help", "on_project"):
            setattr(b, hook, locked(getattr(b, hook)))
        b.on_action = _apply_action
        _wired_sim = sim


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
    streets = getattr(city_map, "STREETS", (city_map.STREET,))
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
        elif code == getattr(city_map, "GARDEN", -1):
            pools["field"].append((c, r))
        elif code in streets and _next_to(c, r, city_map.BUILDING):
            if zone == city_map.ZONE_PUERTO:
                pools["port"].append((c, r))
            elif zone in (city_map.ZONE_INTERIOR, city_map.ZONE_BARRIO_ESCLAVO):
                pools["town"].append((c, r))
    pc, pr = city_map.PALACE_COORD
    pools["palace"] = [(c, r) for (c, r) in reach if abs(c - pc) <= 2 and abs(r - pr) <= 2] or [city_map.PALACE_COORD]
    rad = _WORLD.get("home_radius")              # on a big map the houses live within a walk of the market
    if rad:
        mc, mr = city_map.MARKET_COORD
        for k in ("field", "town", "port"):
            pools[k] = [(c, r) for (c, r) in pools[k] if abs(c - mc) + abs(r - mr) <= rad]
    dc, dr = city_map.DOCK_START_COORD
    if not pools["dock"]:                        # a map with no quay tiles: ships are met round the dock landmark
        pools["dock"] = [(c, r) for (c, r) in reach if abs(c - dc) <= 3 and abs(r - dr) <= 3]
    for k in ("port", "dock"):
        if not pools[k]:
            pools[k] = [city_map.DOCK_START_COORD]
    for k in ("field", "town", "market", "plaza"):
        if not pools[k]:
            pools[k] = pools["town"] or [city_map.PLAZA_COORD]
    return pools


_POOLS: Dict[str, List[Coord]] = {}           # filled once studio/world.json is read, further down


def _crc(*parts: Any) -> int:
    return zlib.crc32("|".join(str(p) for p in parts).encode("utf-8"))


def _pick(pool: List[Coord], *key: Any) -> Coord:
    return pool[_crc(*key) % len(pool)]


def _place_class(btype: str, chain: str) -> str:
    """The district a works of this kind stands in: fishing and bodegas by the harbour, farms in the fields, the
    rest in town."""
    if "fish" in chain:
        return "port"
    if btype == "farm":
        return "field"
    if btype == "bodega":
        return "port"
    return "town"


def _home_class(agent: dict) -> str:
    if agent.get("agent_type") == "merchant":
        return "dock"
    b = (agent.get("buildings") or [{}])[0]
    return _place_class(str(b.get("building_type", "")), str(b.get("chain", "")))


PORT_HOUSES = 40     # the standing houses nearest the quay are the harbour's: merchants, bodegas and fisheries take them
DOOR_REACH = 6       # how far from a building's walls its door tile (the nearest street tile) may be

_stand: Optional[Dict[str, List[Coord]]] = None      # _standing_pools(), once a map
_plots: Dict[Coord, Coord] = {}                      # door tile -> the corner (c, r) of the building it belongs to


def _standing_pools() -> Dict[str, List[Coord]]:
    """On the 1586 layer, the places a house may take: the door of every house of the map that the layer's own
    start has standing (sound, neglected or scorched; not a ruin, not an empty lot), so a home or a works is at a
    building the view draws (Daniel, 2026-12-23; docs/view/SEAT_UI_PLAN.md, S3). The running game may draw such a
    house under works, since the layer ties each map house to a building of the simulation by its own rule. The PORT_HOUSES nearest the quay are the harbour's,
    the rest the town's. The fields keep their open tiles: the estates that stand in 1586 are far beyond the walk
    to the market (home_radius), and a farm is a field. From the map alone, so a game stopped and started again
    gives every house the same door."""
    global _stand
    if _stand is not None:
        return _stand
    from c1600.map import ashes_layer, ashes_view
    placements = _placements()
    layer = _ASHES_WORLD.get("ashes") or {}
    items = ashes_layer.show(placements, city_map.plan, _ASHES_WORLD, int(layer.get("start_year", 1586)), turn=1)["items"]
    reach = _reachable_from(city_map.MARKET_COORD)
    rad = _WORLD.get("home_radius")
    mc, mr = city_map.MARKET_COORD
    quay = _POOLS["dock"]
    doors: List[Tuple[int, Coord]] = []                  # (tiles to the quay, door)
    _plots.clear()
    for it in items:
        if it.get("kind") != "house" or not it.get("show") or it.get("stage0", "en_pie") in ashes_view.RAZED:
            continue
        o = placements[it["i"]]
        c0, r0, w, d = int(o["c"]), int(o["r"]), int(o.get("w", 1)), int(o.get("d", 1))
        door = None
        for ring in range(1, DOOR_REACH + 1):            # the nearest street tile, the side that faces the camera first
            edge = [(c, r) for r in range(r0 + d - 1 + ring, r0 - ring - 1, -1) for c in range(c0 + w - 1 + ring, c0 - ring - 1, -1)
                    if max(c0 - c, c - (c0 + w - 1), r0 - r, r - (r0 + d - 1)) == ring]
            door = next((t for t in edge if t in reach and t not in _plots), None)
            if door:
                break
        if door is None or (rad and abs(door[0] - mc) + abs(door[1] - mr) > rad):
            continue
        _plots[door] = (c0, r0)
        doors.append((min(abs(door[0] - a) + abs(door[1] - b) for a, b in quay), door))
    port = sorted(t for _, t in sorted(doors)[:PORT_HOUSES])
    town = sorted(t for _, t in sorted(doors)[PORT_HOUSES:])
    _stand = {"town": town, "port": port, "dock": port} if town and port else {}
    return _stand


def _pools() -> Dict[str, List[Coord]]:
    """The pools homes and lots are drawn from: the map's open tiles (_POOLS), and on the 1586 layer the doors of
    the buildings that stand (_standing_pools) in their place."""
    from c1600.map import ashes_view
    if _ASHES_WORLD is None or not ashes_view.active(_ASHES_WORLD, _get_sim()):
        return _POOLS
    return {**_POOLS, **_standing_pools()}


def _assign_homes(agents: List[dict]) -> None:
    """Give every house a stable home tile, spread evenly over its district."""
    new = [a for a in agents if a.get("name") not in _homes]
    if not new:
        return
    by_class: Dict[str, List[dict]] = {}
    for a in new:
        by_class.setdefault(_home_class(a), []).append(a)
    used = set(_homes.values())
    pools = _pools()
    for cls, group in by_class.items():
        pool = pools[cls]
        step = max(1, len(pool) // (len(group) + 1))
        for i, a in enumerate(group):
            if all(t in used for t in pool) and pool is not _POOLS[cls]:
                pool = _POOLS[cls]               # every standing door taken: the district's open tiles (c16-qa, 2026-12-23)
                step = max(1, len(pool) // (len(group) + 1))
            idx = ((i + 1) * step + _crc(a.get("name")) % max(1, step // 2)) % len(pool)
            for _ in range(len(pool)):
                if pool[idx] not in used:
                    break
                idx = (idx + 1) % len(pool)
            _homes[a["name"]] = pool[idx]
            used.add(pool[idx])


def _seat_doors() -> List[Coord]:
    """The doors of the casas principales, in seat order: the map's placements with a 'seat' (the casonas round the
    Plaza Mayor, studio/maps/<map>.world.json, plaza_set), each the street tile before its front ('face')."""
    out = []
    for p in sorted((p for p in _placements() if p.get("seat")), key=lambda p: int(p["seat"])):
        c, r, w, d = int(p["c"]), int(p["r"]), int(p.get("w", 1)), int(p.get("d", 1))
        out.append({"n": (c + w // 2, r - 1), "w": (c - 1, r + d // 2), "e": (c + w, r + d // 2)}.get(
            str(p.get("face") or ""), (c + w // 2, r + d)))
    return out


def _assign_seats(agents: List[dict]) -> None:
    """Daniel, 2026-12-23: the big houses round the Plaza Mayor belong to the most important houses. Once a run, when
    the view first sees the houses, seat n goes to the n-th richest (gold; bankrupt ones left out), and that house's
    head lives there: the house's 'home' in the view. Its works keep their own site in its district (_homes), so
    their smoke stays where they stand. The seats are kept for the run, as the homes are."""
    global _seats_given
    if _seats_given or not agents:
        return
    _seats_given = True
    ranked = sorted((a for a in agents if a.get("name") and not a.get("bankrupt")),
                    key=lambda a: (-float(a.get("gold") or 0), str(a.get("name"))))
    for a, door in zip(ranked, _seat_doors()):
        _seats[a["name"]] = door


def _home_of(name: Any) -> Coord:
    """Where a house's head lives in the view: its seat on the Plaza Mayor if it has one, else its home."""
    return _seats.get(name) or _homes.get(name, city_map.PLAZA_COORD)


LOT_GAP = 4          # tiles between a new lot and every home and lot already given, at least (when the pool allows)


def _lot(name: str, building: Any, held: List[Any]) -> Coord:
    """A place of its own for one building (docs/view/SEAT_UI_PLAN.md, stage S3; ruling V21, answer 2). The first
    building of a house stands at the house's home; each further one takes a lot in the district its kind belongs
    to (_place_class), the free tile nearest the home that keeps LOT_GAP from every home and lot given so far. The
    view's own, as the homes are: the simulation knows nothing of it."""
    home = _homes[name]
    mine = {_sites[b] for b in held if b is not building and b in _sites}
    if home not in mine:
        return home
    cls = _place_class(str(getattr(building, "building_type", "")), str(getattr(building, "chain", "")))
    used = set(_homes.values()) | set(_sites.values())
    free = [t for t in _pools()[cls] if t not in used] or [t for t in _POOLS[cls] if t not in used]
    if not free:
        return home

    def clear(t: Coord) -> int:
        return min(max(abs(t[0] - u[0]), abs(t[1] - u[1])) for u in used)

    def far(t: Coord) -> int:
        return abs(t[0] - home[0]) + abs(t[1] - home[1])

    apart = [t for t in free if clear(t) >= LOT_GAP]
    if apart:
        return min(apart, key=lambda t: (far(t), t))
    return max(free, key=lambda t: (clear(t), -far(t), t))


def _building_sites(agents: List[dict], sim: Any) -> Dict[str, List[Optional[Coord]]]:
    """Where each house's buildings stand on the stream's map, in the order of the turn log's `buildings`: the place
    the view gave the building when it first saw it (_lot: the home of the house that held it then, or a lot of its
    own if that house already had a building at home). A building that changes house (sold at a remate, censos.py)
    keeps its site, so its smoke stays where it stood, not at the buyer's door. Read from the live sim's building
    objects; a house the sim does not hold as the log does gets no sites (its smoke goes by its home)."""
    houses = {getattr(h, "name", None): h for h in getattr(sim, "agents", None) or []}
    out: Dict[str, List[Optional[Coord]]] = {}
    # The lots are kept on the world (sim.view_lots), as the 1586 layer keeps what it has seen (ashes_view._seen_sound),
    # so a game saved and continued finds every works where it stood: a lot depends on the order the works were first
    # seen in, and a fresh view would see them all at once (c16-qa, 2026-12-23; ruling V21, answer 2: fixed for the run).
    kept = getattr(sim, "view_lots", None)
    kept = kept if isinstance(kept, dict) and kept.get("map") == MAP_NAME else None
    for b, at in (kept or {}).get("lots") or []:
        try:
            _sites.setdefault(b, tuple(at))
        except TypeError:
            pass
    for a in agents:
        name = a.get("name")
        h, logged = houses.get(name), a.get("buildings") or []
        held = list(getattr(h, "buildings", None) or [])
        if name not in _homes or len(held) != len(logged) or any(
                getattr(b, "building_type", None) != d.get("building_type") for b, d in zip(held, logged)):
            continue
        sites: List[Optional[Coord]] = []
        for b in held:
            try:
                if b not in _sites:
                    _sites[b] = _lot(name, b, held)
                    if sim is not None:
                        if kept is None:
                            kept = {"map": MAP_NAME, "lots": []}
                            try:
                                sim.view_lots = kept
                            except AttributeError:      # a world that takes no new attribute: the lots last the sitting
                                pass
                        kept["lots"].append((b, _sites[b]))
                sites.append(_sites[b])
            except TypeError:                      # an object that cannot be weakly held: no site of its own
                sites.append(None)
        out[name] = sites
    return out


def _works_name(b: dict) -> str:
    """A logged building's own name: telar, trapiche, sastrería... (the name an order calls it by)."""
    kind = str(b.get("building_type") or "")
    named = resources.place_es(kind, b.get("chain"))
    return named[0] if named else _BUILDING_ES.get(kind, kind)


def _places(agents: List[dict], sim: Any) -> List[dict]:
    """Every house's home and the place of each works it holds, for the map's marks (stage S3). A house whose
    buildings the sim does not hold as the log does has its works at its home."""
    sites = _building_sites(agents, sim)
    out = []
    for a in agents:
        name = a.get("name")
        if name not in _homes:
            continue
        home, mine = _homes[name], sites.get(name) or []
        works = []
        for i, b in enumerate(a.get("buildings") or []):
            at = mine[i] if i < len(mine) and mine[i] else home
            works.append({"n": i, "name": _works_name(b), "type": str(b.get("building_type") or ""), "at": list(at),
                          "plot": list(_plots[at]) if at in _plots else None})
        out.append({"id": a.get("id"), "name": name, "home": list(home), "bankrupt": bool(a.get("bankrupt")),
                    "plot": list(_plots[home]) if home in _plots else None,
                    "kind": cerebro.SPRITE_KIND.get(str(a.get("archetype") or ""), "mercader"), "works": works})
    return out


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
        home = _home_of(name)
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
        elif no_building(a):                                   # its last building seized or sold: not at work (c16-tracer F1)
            out[name] = ("home", home, "sin edificio: vive de su caja")
        else:
            out[name] = ("work", home, "trabaja en su casa")
    return out


# ---------------------------------------------------------------------------
# State payload
# ---------------------------------------------------------------------------

# Engine pseudo-parties, as the audience should read them
_PARTY = {"TOWN": "la ciudad", "MERCADO": "el mercado", "ENDOWMENT": "la subsistencia", "CROWN": "la Corona",
          "CORONA": "la Corona", "EXTERIOR": "el exterior", "CAMPO": "el campo",    # the ledger's outside accounts (studio QA, 2026-12-17: "CORONA" reached the deals)
          "IMPORT": "la importación", "STOCK": "su almacén", "FLOTA": "la flota",    # the market's imports, a house's own store (engine, the bodega's paper),
          "AGUADORES": "los aguadores"}                                               # and the ships' water (agua.py) (c16-qa, 2026-12-19: "IMPORT" reached the deals)
_GOOD_RE = None


def _goods_es(text):
    """Raw good ids left in a line for viewers (molasses, cut_timber) put in Spanish, and the log's "@" as "a".
    The ticker and the cards' refused orders carried them (studio QA, 2026-12-17)."""
    global _GOOD_RE
    if not isinstance(text, str) or not text:
        return text
    import re
    if _GOOD_RE is None:
        keys = sorted(cerebro.GOOD_ES, key=len, reverse=True)
        _GOOD_RE = re.compile(r"\b(del |de )?(" + "|".join(map(re.escape, keys)) + r")\b")
    # "del tools" would become "del herramientas" (the pirates' line, fleet.py: c16-qa, 2026-12-19): "de" before a good
    text = _GOOD_RE.sub(lambda m: ("de " if m.group(1) else "") + cerebro.GOOD_ES[m.group(2)], text)
    return re.sub(r"\s@\s", " a ", text)


def _thoughts_es(ts):
    """The thoughts as the cards show them: a refused order's reason with its goods in Spanish."""
    return [dict(t, action_result=_goods_es(t.get("action_result"))) if isinstance(t, dict) else t for t in ts]


def no_building(a: dict) -> bool:
    """A house (not a merchant) that holds no building: it is not bankrupt, and it has nothing to work (a censo's
    building seized, say). c16-tracer 2026-12-17, F1: it read as "trabaja en su casa"."""
    return a.get("agent_type") != "merchant" and isinstance(a.get("buildings"), list) and not a["buildings"] \
        and not a.get("bankrupt")


TICKER_LINES = 8          # world events a turn shows in the ticker
TICKER_CHARS = 140        # a line longer than this is cut at a word, with an ellipsis


def ticker(events: List[dict], n: int = TICKER_LINES) -> List[str]:
    """The ticker's lines: n at most, shared out by kind of event (its name and kind) one of each in turn, so one kind
    of news cannot crowd out the rest; shown in the log's order. c16-tracer 2026-12-17, F2: the first 8 of the log
    were kept, and the convent's events, written last, seldom reached the ticker."""
    by: Dict[Any, List[Tuple[int, dict]]] = {}
    for i, e in enumerate(events):
        if e.get("name") not in ("CROWN",):
            by.setdefault((e.get("name"), e.get("kind")), []).append((i, e))
    pick: List[Tuple[int, dict]] = []
    k = 0
    while len(pick) < n and any(k < len(v) for v in by.values()):
        pick.extend(v[k] for v in by.values() if k < len(v))
        k += 1
    return [_event_line(e) for _, e in sorted(pick[:n], key=lambda x: x[0])]


def _clip(text: str, n: int = TICKER_CHARS) -> str:
    """A ticker line at most n characters, cut at a word (c16-tracer F2: "... postura 23" was a cut figure)."""
    if len(text) <= n:
        return text
    return text[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"


def _event_line(e: dict) -> str:
    """One ticker line for a world event, in Spanish, with no raw good id left in it, cut to the ticker's length
    after the goods are named (a Spanish name is longer than its id: c16-qa, 2026-12-19)."""
    line, cut = _event_line_raw(e)
    line = _goods_es(line)
    return _clip(line) if cut else line


def _event_line_raw(e: dict) -> Tuple[str, bool]:
    """One ticker line for a world event, in Spanish.  The simulation writes its events in English and with raw
    ids; the wording for viewers lives in studio/world.json ('events'), and what is not there is cleaned up.
    Returns the line and whether it is to be cut to the ticker's length (once its goods are in Spanish)."""
    import re
    name, desc = str(e.get("name", "")), str(e.get("description", ""))
    known = (_WORLD.get("events") or {}).get(name)
    if known:
        return known, False
    def qty(m):
        n = float(m.group(1))
        return "{} de {}".format(int(n) if n == int(n) else round(n, 1),
                                 cerebro.GOOD_ES.get(m.group(2), m.group(2).replace("_", " ")))
    desc = re.sub(r"(\d+(?:\.\d+)?)\s*[×x]\s*([a-z_]+)", qty, desc)
    name = {"IMPORT": "Importación", "EXPORT": "Exportación"}.get(name, name)
    if re.fullmatch(r"[A-Z][A-Z0-9_]+", name):                # a raw event id: the description speaks for itself
        name = ""
    desc = re.sub(r"\s*\[[^\]]*\]", "", desc)                 # developer figures in square brackets
    desc = re.sub(r"\s*\((?:stock=|llega |costo )[^)]*\)", "", desc)   # bookkeeping: "(costo ..., llega vuelta ..., spread 36%)" reached the ticker (studio QA)
    grew = re.match(r"Population grew \+?(-?\d+) to ([\d,.]+)", desc)
    if grew:                                                   # the simulation's own English lines
        return "La ciudad crece: ya son {} vecinos.".format(grew.group(2).replace(",", ".")), False
    if desc.startswith("Growth stalled"):
        return "La ciudad no crece: el contento está bajo.", False
    desc = re.sub(r",?\s*tasa=[^)\]]*", "", desc)
    for raw, said in (("portobelo/havana", "Portobelo y La Habana"), ("portobelo", "Portobelo"), ("havana", "La Habana"),
                      ("veracruz", "Veracruz"), ("sevilla", "Sevilla"), ("maracaibo", "Maracaibo")):          # the fleets' route ids
        desc = re.sub(r"\b%s\b" % raw, said, desc)
    desc = re.sub(r"^(Retorno flete|Reabastecimiento \(flete\)|Reabastecimiento)\s*:\s*", "", desc)   # the log's own labels
    desc = re.sub(r"\s*\(valor[^)]*\)?.*$", "", desc).rstrip(" ,;")                                     # and its bookkeeping
    if name in ("Importación", "Exportación"):
        return desc, True
    return ("{}: {}".format(name, desc) if name else desc), True


def _empty_state() -> dict:
    return {"turn": 0, "ready": _get_sim() is not None, "city": {}, "prices": [], "events": [],
            "agents": [], "trades": [], "fleets": {"sailing": 0, "docked": 0, "attacked": 0},
            "thoughts": [], "brain": brain().status()}


def _ashes_state() -> dict:
    """The year and the map's revision, when the 1586 layer is driven: the view fetches the map again on a change."""
    v = _ashes_view()
    if v is None:
        return {}
    return {"year": v["year"], "map_rev": v["rev"], "wall": {"built": v["built"], "total": v["stretches"]},
            "houses_stage": v["houses"], "works_busy": v.get("busy", [])}


# Smoke (docs/view/FX_PLAN.md, stage 2): what is made with a fire, and what the fire looks like.  "dark" is a forge, a
# kiln or a smokehouse; "pale" is a copper boiling (sugar, rum, quina) or an oven.  A good not here makes no smoke.
_FIRE_GOODS = {
    "molasses": "pale", "rum": "pale", "quina_extract": "pale", "bread": "pale", "cacao_paste": "pale",
    "cured_meat": "dark", "sausages": "dark", "smoked_fish": "dark", "gold_bar": "dark", "gold_coin": "dark",
    "iron_ingots": "dark", "tools": "dark", "fired_brick": "dark", "cal": "dark", "teja": "dark",
}


def _smoke(agents: List[dict], market: dict, sites: Optional[Dict[str, List[Optional[Coord]]]] = None) -> List[dict]:
    """The houses whose mill or workshop made something over a fire this turn: one entry each, with the good, the
    kind of smoke and how much (0..1, from the value made: about 10 PoE a faint thread, config.SMOKE_FULL_PLUME_POE a full plume),
    and `at`, the tile the building that made it stands on (_building_sites) when it is known; the page looks for a
    chimney near `at`, or near the house's home without one."""
    out = []
    for a in agents:
        if a.get("bankrupt"):
            continue
        best, tone, value, where = None, None, 0.0, None
        mine = (sites or {}).get(a.get("name")) or []
        for i, b in enumerate(a.get("buildings") or []):
            if b.get("building_type") in ("farm", "bodega", "housing"):
                continue
            for good, qty in (b.get("production_this_turn") or {}).items():
                t = _FIRE_GOODS.get(good)
                if not t:
                    continue
                v = float(qty or 0) * float(cerebro._price_of(market, good) or cerebro._BASE.get(good) or cfg.SMOKE_UNPRICED_POE)
                if v > value:
                    best, tone, value, where = good, t, v, (mine[i] if i < len(mine) else None)
        if best and value > 0:
            entry = {"name": a.get("name"), "good": best, "tone": tone,
                     "n": round(max(cfg.SMOKE_STRENGTH_FLOOR,
                                    min(1.0, math.log10(1.0 + value) / math.log10(cfg.SMOKE_FULL_PLUME_POE))), 2)}
            if where is not None:
                entry["at"] = list(where)
            out.append(entry)
    return out


def _trade_value(tl: dict) -> float:
    return sum(float(t.get("qty") or 0) * float(t.get("price") or 0) for t in tl.get("trades") or [])


def _crowd(tl: dict, log: List[dict]) -> dict:
    """What draws the townsfolk out, for the stream view: the market's pull (this turn's trade against the city's
    usual), the wharf's (fleets home this turn) and the city's contentment.  Read from the turn logs alone, so a
    second look at the same turn gives the same answer."""
    turn = tl.get("turn", 0)
    past = [e for e in log[-(cfg.CROWD_TRADE_MEMORY + 1):] if e.get("turn", 0) < turn][-cfg.CROWD_TRADE_MEMORY:]
    now = _trade_value(tl)
    usual = sum(_trade_value(e) for e in past) / len(past) if past else now
    market = min(1.0, 0.5 * now / usual) if usual > 0 else 0.5
    home = 0
    if past:                                     # a fleet bound here that is gone from the log has come in
        here = {str(f.get("id")) for f in tl.get("fleets") or []}
        home = sum(1 for f in past[-1].get("fleets") or []
                   if f.get("destination") == "cartagena" and str(f.get("id")) not in here)
    return {"market": round(market, 3), "wharf": round(min(1.0, home / cfg.CROWD_FLEETS_FULL), 3),
            "fleets_home": home, "content": round(float((tl.get("town") or {}).get("happiness") or 0), 3)}


def _weather(turn: int, seed: Any) -> dict:
    """The sky of a turn's day, for the stream view: the season and its squalls, each [start, end, strength] as
    shares of the day.  Drawn from the seed and the turn alone, so every viewer and every second look agree; the
    simulation never reads it."""
    from c1600.sim.events import season_of
    season = season_of(turn)
    odds = cfg.RAIN_ODDS_BY_SEASON
    rng = random.Random(zlib.crc32(("%s:%s:rain" % (seed, turn)).encode()))
    rain: List[List[float]] = []
    if turn > 0 and rng.random() < odds[min(season, len(odds)) - 1]:
        for _ in range(2 if rng.random() < cfg.RAIN_SECOND_SQUALL_ODDS else 1):
            start = rng.uniform(0.05, 0.8)
            end = min(0.98, start + rng.uniform(*cfg.RAIN_SQUALL_LENGTH))
            rain.append([round(start, 3), round(end, 3), round(rng.uniform(0.5, 1.0), 2)])
    return {"season": season, "rain": sorted(rain)}


def _build_state(tl: dict, since: int) -> dict:
    agents = tl.get("agents") or []
    _assign_homes(agents)
    _assign_seats(agents)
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
        errand, target, doing = errands.get(name, ("work", _home_of(name), ""))
        out_agents.append({
            "id": a.get("id"), "name": name, "kind": kind, "archetype": arche,
            "type": a.get("agent_type"), "gold": round(float(a.get("gold") or 0)),
            "flow": round(float(a.get("true_cash_flow") or 0)),
            "bankrupt": bool(a.get("bankrupt")), "ships": int(a.get("ships_owned") or 0),
            "home": list(_home_of(name)),
            "errand": errand, "target": list(target), "doing": doing,
        })

    trades = sorted(tl.get("trades") or [],
                    key=lambda t: -float(t.get("qty", 0) or 0) * float(t.get("price", 0) or 0))[:6]
    fleets = tl.get("fleets") or []
    events = ticker(tl.get("events") or [])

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
        "smoke": _smoke(agents, market, _building_sites(agents, _get_sim())),
        "crowd": _crowd(tl, getattr(_get_sim(), "log", None) or [tl]),
        "weather": _weather(int(tl.get("turn", 0) or 0), getattr(_get_sim(), "seed", None)),
        **_ashes_state(),
        "thoughts": _thoughts_es(brain().thoughts_since(since)),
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


@bp.route("/vista3d")
def vista3d_page():
    """The city in blocks (docs/view/VISTA_3D_PLAN.md): a second view that reads the same routes as /spectate."""
    resp = send_from_directory(os.path.join(_ROOT, "static"), "vista3d.html")
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/api/spectate/voxels")
def spectate_voxels():
    """studio/voxels.json, the 3D view's look, read on every call so an edit shows on reload."""
    import json
    with open(os.path.join(_ROOT, "studio", "voxels.json"), encoding="utf-8") as f:
        resp = jsonify(json.load(f))
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/api/spectate/stages")
def spectate_stages():
    """For the 3D view: which drawn family a building takes in each stage of the 1586 layer, as the stage pictures
    of /spectate do (spectate_stage_sprite): burnt -> the scorched house of its family, in ruins -> the ruin of its
    family, going up -> its drawn works, else its plain shell. A building with no family is not listed and stays
    as it is. Read-only; the tables are tools/art/ashes.py's, so the two views cannot drift apart."""
    try:
        art = os.path.join(_ROOT, "tools", "art")
        added = art not in sys.path
        if added:
            sys.path.insert(0, art)
        try:
            import ashes
        finally:                                              # the art folder is not left on the server's path (c16-qa, 2026-12-19)
            if added and art in sys.path:
                sys.path.remove(art)

        def table(*families):
            out = {}
            for fam in families:                              # the first table that names a building wins
                for family, of in fam.items():
                    for sid in of:
                        out.setdefault(sid, family)
            return out
        return jsonify({"chamuscada": table(ashes.SCORCHED_OF), "en_ruinas": table(ashes.RUIN_OF),
                        "en_obra": table(ashes.WORKS_OF, ashes.RUIN_OF)})
    except Exception as exc:                                  # no art pipeline in this copy: the view draws as before
        current_app.logger.warning("/api/spectate/stages: no stage tables (%s); the 3D view draws the 1586 layer as before", exc)
        return jsonify({})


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


def _load_world(path: Optional[str] = None) -> None:
    """Read studio/world.json (the city's look as data).  Missing or broken file: keep the defaults."""
    global VISUAL_SCALE, BLOCK_MARGIN, _MARKET_STALLS
    import json
    try:
        with open(path or os.path.join(_ROOT, "studio", "world.json"), encoding="utf-8") as f:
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
_POOLS = _build_pools()
MAP_NAME = "standard"
_ASHES_WORLD: Optional[dict] = None   # the plan map's world file with its 1586 layer read in (ashes_layer.load)
_driver = None                        # ashes_view.Driver of the running simulation


def use_map(name: str) -> None:
    """Show another map in the spectator view (play_server.py --map <name>).  The simulation never reads the
    map, so this changes the picture only.  "standard" is city_map.py with studio/world.json, as before; any
    other name is a plan map: studio/maps/<name>.json, with its look in studio/maps/<name>.world.json.
    People and event lines stay those of studio/world.json."""
    global city_map, _POOLS, _placements_cache, MAP_NAME, VISUAL_SCALE, BLOCK_MARGIN, _ASHES_WORLD, _stand, _seats_given
    if not name or name == "standard":
        return
    from c1600.map import real_map
    city_map = real_map.load(name)
    from c1600.map import ashes_layer
    w = ashes_layer.load(name)
    _ASHES_WORLD = w if w.get("ashes") else None
    shared = {k: _WORLD[k] for k in ("people", "events") if k in _WORLD}
    _WORLD.clear()
    _WORLD.update(shared)
    VISUAL_SCALE, BLOCK_MARGIN = 1, 1
    _load_world(os.path.join(_ROOT, "studio", "maps", name + ".world.json"))
    _homes.clear()
    _seats.clear()
    _seats_given = False
    _sites.clear()
    _plots.clear()
    _stand = None
    _placements_cache = None
    _POOLS = _build_pools()
    MAP_NAME = name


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


def _options(names: List[Any], sprites: dict, mirror: bool = False) -> List[tuple]:
    """(sprite id, mirrored, tiles wide, tiles deep, cap) for each name.
    Buildings are never mirrored unless asked: a mirrored sprite has its light coming from the wrong side."""
    out = []
    for entry in names:
        sid, _, cap = str(entry).partition(":")
        if sid not in sprites:
            continue
        fw, fd = sprites[sid]["footprint"]
        out.append((sid, False, fw, fd, int(cap) if cap else 0))
        if mirror and fw != fd:
            out.append((sid, True, fd, fw, int(cap) if cap else 0))
    return out


def _placements() -> List[dict]:
    """The whole city as a list of sprites on the picture grid.  Deterministic: same map, same city.

    Order matters: landmarks first, each alone on the street front of its own block; then every block is built
    along the two streets that face the camera with the sprites its zone allows, neighbours a gap apart, never
    mirrored, the far side left as a yard; then farm buildings, yards, the wall, harbour fixtures and ships.
    Everything it needs to know about the look comes from studio/world.json."""
    global _placements_cache
    if _placements_cache is not None:
        return _placements_cache
    if _WORLD.get("placements") is False:        # a map still at the ground-only stage
        _placements_cache = []
        return _placements_cache
    import json
    try:
        with open(os.path.join(_ROOT, "static", "buildings.json"), encoding="utf-8") as f:
            sprites = json.load(f)["sprites"]
    except (OSError, ValueError, KeyError):
        _placements_cache = []
        return _placements_cache

    if _WORLD.get("lots_plan"):                  # a plan map is built by its own rules (plan_lots.py)
        from c1600.map import plan_lots
        _placements_cache = plan_lots.place(city_map, _WORLD["lots_plan"], sprites)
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

    lots = _WORLD.get("lots") or {}
    gap = max(0, int(lots.get("gap", 1)))                  # empty tiles between two neighbours
    row_depth = max(1, int(lots.get("row_depth", 3)))      # how deep a row of buildings may be
    mirror = bool(lots.get("mirror", False))

    # every block, in picture tiles, with its own map of built cells
    blocks = []
    for (sc, sr, sw, sh, zone) in _building_rects():
        c0, r0, w, h = sc * vs + m, sr * vs + m, sw * vs - 2 * m, sh * vs - 2 * m
        if w >= 1 and h >= 1:
            blocks.append({"c0": c0, "r0": r0, "w": w, "h": h, "zone": zone,
                           "built": [[False] * w for _ in range(h)]})

    def clear(b, c, r, fw, fd, g):
        """True if a fw x fd footprint at (c, r) is inside the block and nothing is built within g tiles of it."""
        if c < 0 or r < 0 or c + fw > b["w"] or r + fd > b["h"]:
            return False
        return not any(b["built"][j][i]
                       for j in range(max(0, r - g), min(b["h"], r + fd + g))
                       for i in range(max(0, c - g), min(b["w"], c + fw + g)))

    def build(b, o, c, r, **extra):
        for j in range(o[3]):
            for i in range(o[2]):
                b["built"][r + j][c + i] = True
        put(o, b["c0"] + c, b["r0"] + r, **extra)

    # 1. landmarks: one each, alone on the street front of its own block, centred
    px, py = city_map.PLAZA_COORD[0] * vs, city_map.PLAZA_COORD[1] * vs
    near = lambda b: abs(b["c0"] + b["w"] / 2 - px) + abs(b["r0"] + b["h"] / 2 - py)
    by_plaza = (sorted((b for b in blocks if b["zone"] == city_map.ZONE_PLAZA_MAYOR), key=lambda b: -b["w"] * b["h"])
                + sorted((b for b in blocks if b["zone"] != city_map.ZONE_PLAZA_MAYOR), key=near))
    for entry in _WORLD.get("landmarks", []):
        name, zone = (entry, None) if isinstance(entry, str) else (entry.get("sprite"), entry.get("zone"))
        opts = _options([name], sprites)
        if not opts:
            continue
        o = opts[0]
        where = by_plaza
        if zone:                                           # e.g. the customs house belongs by the docks
            where = sorted((b for b in blocks if b["zone"] == zone), key=lambda b: (-b["w"] * b["h"], near(b))) + by_plaza
        for b in where:
            c, r = (b["w"] - o[2]) // 2, b["h"] - o[3]
            if not b.get("landmark") and clear(b, c, r, o[2], o[3], gap):
                b["landmark"] = name
                build(b, o, c, r)
                break

    # 2. street fronts: a block is built only along the two streets that face the camera (its +r and +c
    #    edges), one row on each, `gap` tiles between neighbours.  The far side of the block stays a yard.
    #    Nothing stands behind anything else, so every building shows its whole front.
    pending: Dict[str, int] = {}

    irr = max(0.0, min(1.0, float(lots.get("irregular", 0))))   # 0 = drawn with a ruler, 1 = grown over a century

    def plan_row(b, options, along_c, ulen, v0, depth, g, one=False):
        """One row of buildings: `ulen` tiles long from the block's back corner, `depth` deep, fronts on the street.
        With lots.irregular > 0 the row is uneven on purpose: some houses share a wall (more of them near the
        plaza), the gaps vary, a few houses stand a tile back from the street, the row is not centred, and no
        two neighbours are the same house."""
        ext = (lambda o: (o[2], o[3])) if along_c else (lambda o: (o[3], o[2]))
        count = lambda o: used.get(o[0], 0) + pending.get(o[0], 0)
        dice = lambda u, what: _crc(b["c0"] + u, b["r0"] + v0, what, along_c) % 100
        picks, u, run, prev = [], 0, 0, None
        while u < ulen:
            ok = [o for o in options if ext(o)[0] <= ulen - u and ext(o)[1] <= depth and (not o[4] or count(o) < o[4])]
            if not ok:
                break
            if irr:
                ok = [o for o in ok if o[0] != prev] or ok
            else:
                biggest = max(o[2] * o[3] for o in ok)
                ok = [o for o in ok if o[2] * o[3] >= biggest - 2]
            least = min(count(o) for o in ok)                      # spread the kinds evenly
            ok = [o for o in ok if count(o) <= least + 1]
            o = ok[_crc(b["c0"] + u, b["r0"] + v0, b["zone"], along_c) % len(ok)]
            pending[o[0]] = pending.get(o[0], 0) + 1
            step, touch = g, False
            if irr:
                if run < 2 and dice(u, "wall") < irr * (25 + 55 * b["near"]):
                    step, touch, run = 0, True, run + 1            # the next house shares this one's wall
                else:
                    step, run = max(1, g - 1 + dice(u, "gap") % 3), 0
            picks.append((o, u, touch))
            prev = o[0]
            u += ext(o)[0] + step
        if not picks:
            return
        # A terrace only works with the lower house in front: a taller neighbour on the camera side covers the
        # other's front.  Where the pair is the wrong way round, give them a gap instead.  (QA 2026-12-02)
        push, fixed = 0, []
        for i, (o, u, touch) in enumerate(picks):
            fixed.append((o, u + push, touch))
            if touch and i + 1 < len(picks) and sprites[picks[i + 1][0][0]]["h"] > sprites[o[0]]["h"] - 8:
                fixed[-1] = (o, u + push, False)
                push += g
        picks = fixed
        if one:                                                    # the corner plot only: one house, at the street end
            o = picks[-1][0] if ext(picks[-1][0])[0] <= ulen else picks[0][0]
            for q, _u, _t in picks:
                pending[q[0]] -= 1
            pending[o[0]] = pending.get(o[0], 0) + 1
            picks = [(o, ulen - ext(o)[0], False)]
        spare = max(0, ulen - (picks[-1][1] + ext(picks[-1][0])[0]))   # a row pushed past its end loses its last house below
        shift = 0 if one else (dice(0, "shift") % (spare + 1)) if irr else spare // 2    # centred, or wherever it fell
        joined = False
        for o, u, touch in picks:
            back = 1 if (irr and ext(o)[1] < depth and not joined and not touch and dice(u, "back") < irr * 30) else 0
            v = v0 + depth - ext(o)[1] - back
            c, r = (u + shift, v) if along_c else (v, u + shift)
            pending[o[0]] -= 1
            if clear(b, c, r, o[2], o[3], 0 if joined else g):
                build(b, o, c, r)
            joined = touch

    for b in blocks:
        options = _options(_ZONE_SPRITES.get(b["zone"], _ZONE_SPRITES[city_map.ZONE_INTERIOR]), sprites, mirror)
        if not options:
            continue
        W, H = b["w"], b["h"]
        b["near"] = max(0.0, 1.0 - near(b) / 70.0)                 # 1 beside the Plaza Mayor, 0 out by the walls
        g = int((lots.get("zone_gap") or {}).get(b["zone"], gap))  # a zone may be built tighter or looser
        da, db = min(row_depth, H), min(row_depth, W)              # depth of the +r row and of the +c row
        thin = irr and _crc(b["c0"], b["r0"], "thin") % 100 < irr * 45 * (1 - b["near"])   # outskirts: one row, big yard
        if W >= db + g + 2 and H >= da + g + 2 and not thin:       # room for both fronts: an L
            # The corner plot always goes to the +c row.  Given to the +r row, the house behind it in the +c row
            # had its whole front covered (every sprite's door side faces +r).  QA 2026-12-02.
            if False:
                plan_row(b, options, True, W, H - da, da, g)
                plan_row(b, options, False, H - da - g - 1, W - db, db, g)   # one tile more at the corner: the two rows meet there
            else:
                # The +c row holds ONE house, on the corner.  A second one behind it would have its front (every
                # sprite's door side faces +r) covered by the first.  QA 2026-12-02, twice.
                plan_row(b, options, False, H, W - db, db, g, one=True)
                plan_row(b, options, True, W - db - g - 1, H - da, da, g)
        elif W >= H:
            plan_row(b, options, True, W, H - da, da, g)
        else:
            plan_row(b, options, False, H, W - db, db, g, one=True)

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

    # 4a. yards: trees, wells and the like on the unbuilt ground inside each block
    yard = _options(_WORLD.get("yard", []), sprites)
    if yard:
        for b in blocks:
            share = _WORLD.get("yard_share", {}).get(b["zone"], 0.0)
            for r in range(b["h"]):
                for c in range(b["w"]):
                    if (_crc(b["c0"] + c, b["r0"] + r, "yard") % 1000) / 1000.0 >= share:
                        continue
                    if any(b["built"][j][i] for j in range(r, min(b["h"], r + 4))        # something stands in front
                           for i in range(c, min(b["w"], c + 4))):                       # of this spot: it would hide
                        continue
                    ok = [o for o in yard if clear(b, c, r, o[2], o[3], 1)      # a tile clear of any wall
                          and (not o[4] or used.get(o[0], 0) < o[4])]
                    if ok:
                        build(b, ok[_crc(c, r, b["r0"], "y") % len(ok)], c, r, walk=True)

    # 4b. goods in the yards and on the kerb (crates, barrels, sacks, carts)
    props = [p for p in _WORLD.get("props", []) if p in sprites]
    if props:
        for b in blocks:
            share = _WORLD.get("prop_share", {}).get(b["zone"], 0.0)
            for r in range(-m, b["h"] + m):
                for c in range(-m, b["w"] + m):
                    inside = 0 <= r < b["h"] and 0 <= c < b["w"]
                    if (inside and b["built"][r][c]) or (_crc(b["c0"] + c, b["r0"] + r, "prop") % 1000) / 1000.0 >= share:
                        continue
                    sid = props[_crc(c, r, b["c0"]) % len(props)]
                    out.append({"sprite": sid, "flip": False, "c": b["c0"] + c, "r": b["r0"] + r,
                                "w": 1, "d": 1, "walk": True})

    # 5. market stalls on the ring around the plaza, but never against something set there by hand
    fixed_boxes = []
    for fx in list(_WORLD.get("plaza_mayor", [])) + list(_WORLD.get("fixtures", [])):
        if fx.get("sprite") in sprites:
            k = float(fx.get("scale", 1))
            fw, fd = (int(-(-v * k // 1)) for v in sprites[fx["sprite"]]["footprint"])
            fixed_boxes.append((int(round(fx["c"] * vs)), int(round(fx["r"] * vs)), fw, fd))

    def near_fixed(c, r, g=2):
        return any(bc - g <= c < bc + bw + g and br - g <= r < br + bd + g for bc, br, bw, bd in fixed_boxes)

    stalls = [s for s in _MARKET_STALLS if s in sprites]
    if stalls:
        for r in range(city_map.MAP_ROWS):
            for c in range(city_map.MAP_COLS):
                if city_map.grid[r][c] == city_map.MARKET and (c * 2 + r) % 3 == 0 and not near_fixed(c * vs, r * vs):
                    out.append({"sprite": stalls[_crc(c, r) % len(stalls)], "flip": False,
                                "c": c * vs, "r": r * vs, "w": 1, "d": 1, "walk": True})

    # 5b. the city wall, in art: a bastion on each corner, sections along every run of WALL on the map's
    #     outer edge, a gate in each opening of the south wall.  Sections along the side walls are the same
    #     sprite mirrored (the one case where mirroring is allowed: there is no other way to turn a wall).
    wall = _WORLD.get("wall") or {}
    sec, cor, gate = (sprites.get(wall.get(k)) and wall.get(k) for k in ("section", "corner", "gate"))
    if sec:
        C, R = city_map.MAP_COLS * vs, city_map.MAP_ROWS * vs
        n = sprites[sec]["footprint"][0]
        k = sprites[cor]["footprint"][0] if cor else 0

        def is_wall(c, r):
            return city_map.grid[min(r, R - 1) // vs][min(c, C - 1) // vs] == city_map.WALL

        def run(a0, a1, fixed, along_c, from_start=False):     # sections over picture tiles a0..a1-1 of one edge
            spots = list(range(a0, a1 - n + 1, n))
            if not spots and a1 > a0:                          # shorter than one section: one anyway, lapping its neighbour
                spots = [a0 if from_start else a1 - n]
            if spots and spots[-1] + n < a1:
                spots.append(a1 - n)                           # the last one overlaps its neighbour to close the run
            for a in spots:
                c, r = (a, fixed) if along_c else (fixed, a)
                out.append({"sprite": sec, "flip": not along_c, "c": c, "r": r,
                            "w": n if along_c else 1, "d": 1 if along_c else n, "wall": True})

        def edge(length, fixed, along_c):
            at = (lambda a: is_wall(a, fixed)) if along_c else (lambda a: is_wall(fixed, a))
            a = 0
            while a < length:
                if not at(a):
                    a += 1
                    continue
                e = a
                while e < length and at(e):
                    e += 1
                run(max(a, k), min(e, length - k), fixed, along_c)
                a = e
        edge(C, 0, True); edge(C, R - 1, True); edge(R, 0, False); edge(R, C - 1, False)
        if cor:
            for c, r in ((0, 0), (C - k, 0), (0, R - k), (C - k, R - k)):
                out.append({"sprite": cor, "flip": False, "c": c, "r": r, "w": k, "d": k, "wall": True})
        if gate:                                               # a gate in the middle of each opening of the south wall
            gw, gd = sprites[gate]["footprint"]
            a = k
            while a < C - k:
                if is_wall(a, R - 1):
                    a += 1
                    continue
                e = a
                while e < C - k and not is_wall(e, R - 1):
                    e += 1
                g0 = a + (e - a - gw) // 2
                if e - a >= gw:
                    out.append({"sprite": gate, "flip": False, "c": g0, "r": R - gd, "w": gw, "d": gd, "walk": True, "wall": True})
                    run(a, g0, R - 1, True); run(g0 + gw, e, R - 1, True, True)
                a = e

    # 5c. fixtures: things with a fixed place (piers, cranes, the shipyard, cargo on the quay), in simulation
    #     tile coordinates like the ships
    for fx in list(_WORLD.get("plaza_mayor", [])) + list(_WORLD.get("fixtures", [])):
        if fx.get("sprite") in sprites:
            k = float(fx.get("scale", 1))                      # a landmark may be drawn larger than its sheet size
            fw, fd = (int(-(-v * k // 1)) for v in sprites[fx["sprite"]]["footprint"])
            out.append({"sprite": fx["sprite"], "flip": False, "c": int(round(fx["c"] * vs)), "r": int(round(fx["r"] * vs)),
                        "w": fw, "d": fd, "walk": bool(fx.get("walk")), "scale": k})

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
    if replay is not None:
        data = replay.map()
    else:
        with _step_lock:
            data = _map_data()
    resp = jsonify(data)
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _map_data() -> dict:
    """The map as the view draws it now. Called with _step_lock held: never the map of a turn half run."""
    placements = _placements()                   # first: on a plan map the wall lays strand under itself
    data = dict(city_map.snapshot())
    data["placements"] = placements
    v = _ashes_view()
    if v is not None:                            # the 1586 layer, driven by the simulation (ashes_view.py)
        data["placements"] = v["placements"]
        grid = _driver.tiles(city_map.grid, city_map.plan, _ASHES_WORLD, data["walls"], v)
        data["tiles"] = [t for row in grid for t in row]
        for k in ("year", "rev", "ground_rev", "wall_runs", "stretches", "city_wall"):
            data[k] = v[k]
    data["vs"] = VISUAL_SCALE
    data["people"] = _WORLD.get("people", {})
    data["notables"] = _WORLD.get("notables", [])          # named people of the view (not of the simulation)
    data["sea"] = _WORLD.get("sea", [])
    data["outside"] = _WORLD.get("outside")
    data["map"] = MAP_NAME
    if _WORLD.get("crowd"):
        data["crowd"] = int(_WORLD["crowd"])
    data["wall_art"] = any(p.get("wall") for p in data["placements"])
    data["wall_drawn"] = bool((_WORLD.get("lots_plan") or {}).get("wall", {}).get("drawn"))
    data["wall_texture"] = (_WORLD.get("lots_plan") or {}).get("wall", {}).get("texture")
    # the square paved as the town's heart: its rectangle on the map (plan rectangle plus the plan's offset)
    _plan = getattr(city_map, "plan", None) or {}
    _pm = ((_plan.get("city") or {}).get("plazas") or {}).get((_plan.get("roles") or {}).get("plaza", ""))
    if _pm:
        data["plaza_mayor"] = [_pm[0] + _plan["offset"][0], _pm[1] + _plan["offset"][1], _pm[2], _pm[3]]
    data["fort_art"] = any(p.get("sprite") == "castillo" for p in data["placements"])
    return data


def _ashes_view() -> Optional[dict]:
    """The 1586 layer as the running simulation drives it, for its current turn; None when it does not apply."""
    global _driver
    sim = _get_sim()
    from c1600.map import ashes_view
    if _ASHES_WORLD is None or not ashes_view.active(_ASHES_WORLD, sim):
        return None
    if _driver is None or _driver.sim is not sim:
        _driver = ashes_view.Driver(sim)
    turn = int(getattr(sim, "turn", 0) or 0)
    if _driver._cache_key != turn:
        _driver._cache = _driver.view(_placements(), city_map.plan, _ASHES_WORLD, city_map.snapshot()["walls"], turn)
        _driver._cache_key = turn
    return _driver._cache


_stage_png: Dict[Tuple[str, str], bytes] = {}
_STAGE_FRAC = {"cimientos": 0.22, "a_medio_alzar": 0.55}     # as tools/maps/preview_ashes.py draws the wall


@bp.route("/api/spectate/sprite/<sid>/<stage>.png")
def spectate_stage_sprite(sid: str, stage: str):
    """A sprite in a stage of the 1586 layer. Approved art where this copy has it: the scorched house of its
    family (ashes.SCORCHED_OF), the ruin of its family (RUIN_OF), the drawn works stage (WORKS_OF, else the plain
    ruin). Where there is none, and for descuidada, the neglected house made in code."""
    import io
    import json
    key = (sid, stage)
    if key not in _stage_png:
        try:
            with open(os.path.join(_ROOT, "static", "buildings.json"), encoding="utf-8") as f:
                sprites = json.load(f)["sprites"]
        except (OSError, ValueError, KeyError):
            abort(404)
        if sid not in sprites or stage not in ("descuidada", "chamuscada", "en_ruinas", "en_obra", "cimientos", "a_medio_alzar"):
            abort(404)
        art = os.path.join(_ROOT, "tools", "art")
        if art not in sys.path:
            sys.path.insert(0, art)
        import ashes                              # numpy and pillow: requirements.txt, the art pipeline
        from PIL import Image
        img = Image.open(os.path.join(_ROOT, "static", sprites[sid]["image"])).convert("RGBA")
        if stage in _STAGE_FRAC:
            out = ashes.wall_stage(img, _STAGE_FRAC[stage], sid)
        else:
            # approved art first, where this copy has it; code otherwise
            def drawn(families):
                sp = next((k for k, of in families.items() if sid in of and k in sprites), None)
                if sp is None:
                    return None
                im = Image.open(os.path.join(_ROOT, "static", sprites[sp]["image"])).convert("RGBA")
                if im.size == img.size or im.width != img.width:
                    return im if im.size == img.size else im.resize(img.size, Image.LANCZOS)
                same = Image.new("RGBA", img.size, (0, 0, 0, 0))   # one sheet, one width: stand it on the
                same.paste(im, (0, img.height - im.height))        # same base line, unscaled
                return same
            # Drawn art or the neglected house, never a burn or a shell cut in code and never one picture
            # pasted on another: those read as broken (Daniel, 2026-12-06).
            out = None
            if stage == "chamuscada":
                out = drawn(ashes.SCORCHED_OF)
            elif stage == "en_ruinas":
                out = drawn(ashes.RUIN_OF)
            elif stage == "en_obra":
                out = drawn(ashes.WORKS_OF)                 # the building being rebuilt, as drawn
                if out is None:
                    out = drawn(ashes.RUIN_OF)              # else its shell, plain
            if out is None:
                out = ashes.stage(img, sid, "descuidada")
        buf = io.BytesIO()
        out.save(buf, "PNG")
        _stage_png[key] = buf.getvalue()
    # The browser asks every time and is told "unchanged" by the picture's own hash. (It used to keep a stage
    # picture for an hour, so after new art was published the page went on showing the old one.)
    resp = send_file(io.BytesIO(_stage_png[key]), mimetype="image/png")
    resp.headers["Cache-Control"] = "no-cache"
    resp.set_etag("{:08x}".format(zlib.crc32(_stage_png[key])))
    return resp.make_conditional(request)


@bp.route("/api/spectate/state")
def spectate_state():
    sim = _get_sim()
    since = request.args.get("since", 0, type=int)
    if replay is not None:
        return jsonify(replay.state(since))
    if sim is None or not sim.log:
        return jsonify(_empty_state())
    with _step_lock:
        return jsonify(_build_state(sim.log[-1], since))


@bp.route("/api/spectate/thoughts")
def spectate_thoughts():
    since = request.args.get("since", 0, type=int)
    if replay is not None:
        return jsonify(replay.thoughts(since))
    return jsonify({"thoughts": _thoughts_es(brain().thoughts_since(since)), "brain": brain().status()})


_BUILDING_ES = {"farm": "finca", "mill": "molino", "workshop": "taller", "bodega": "bodega"}


def _goods_list(goods: Any) -> List[dict]:
    """{good: qty} as a list the page can lay out, the most first, each named in Spanish; nothing under half a unit."""
    out = [{"good": g, "name": cerebro.GOOD_ES.get(g, str(g).replace("_", " ")), "qty": round(float(q or 0), 1)}
           for g, q in (goods or {}).items() if float(q or 0) >= 0.5]
    out.sort(key=lambda d: (-d["qty"], d["good"]))
    return out


def _house_room(a: dict, turn: int) -> dict:
    """One house as the inside of a building shows it (plan D): its cash (a chest), the goods in its own store and in
    others' bodegas (crates and sacks), and each building it holds with what it made this turn. Read from the turn
    log's agent and nothing else, so the room shows what the log says (tests/view/test_house_room.py)."""
    name = a.get("name")
    rooms = []
    for b in a.get("buildings") or []:
        kind = str(b.get("building_type") or "")
        room = {"type": kind, "name": _works_name(b), "chain": b.get("chain"),
                "workers": int(b.get("workers") or 0), "room_for": int(b.get("capacity_top") or 0),
                "condition": b.get("condition"), "material": b.get("material"),
                "made": _goods_list(b.get("production_this_turn"))}
        if b.get("land"):
            room["fields"] = int(b.get("land") or 0)
        chain = resources.COMMODITY_CHAINS.get(str(b.get("chain")))
        if chain is not None:                                   # what the works takes in and gives out, by its stage of the chain
            stage = {"farm": (None, chain.raw), "mill": (chain.raw, chain.intermediate),
                     "workshop": (chain.intermediate, chain.finished)}.get(kind, (None, None))
            room["uses"], room["makes"] = stage
        if kind == "bodega":
            room["capacity"] = round(float(b.get("capacity") or 0), 1)
            room["used"] = round(float(b.get("capacity_used") or 0), 1)
            room["dock_workers"] = int(b.get("dock_workers") or 0)        # a bodega's hands are its own (E68)
            room["clerks"] = int(b.get("clerk_count") or 0)
            room["tenants"] = [{"name": t, "goods": _goods_list(g)} for t, g in sorted((b.get("tenant_detail") or {}).items())]
        rooms.append(room)
    return {
        "turn": turn, "id": a.get("id"), "name": name, "archetype": str(a.get("archetype") or ""),
        "kind": cerebro.SPRITE_KIND.get(str(a.get("archetype") or ""), "mercader"),
        "home": list(_home_of(name)) if name in _homes or name in _seats else None,
        "gold": round(float(a.get("gold") or 0)), "bankrupt": bool(a.get("bankrupt")),
        "workers": int(a.get("workers") or 0), "fields": int(a.get("land") or 0),
        "income": round(float(a.get("revenue_this_turn") or 0), 1), "costs": round(float(a.get("cost_this_turn") or 0), 1),
        "loans": len(a.get("active_loans") or []),
        "goods": _goods_list(a.get("inventory")), "stored": _goods_list(a.get("stored")),
        "sold": _goods_list(a.get("sold_last_turn")),
        "buildings": rooms,
    }


_BUDGET_ES = (("guards", "guardias"), ("patrols", "patrullas"), ("sanitation", "sanidad"), ("housing", "vivienda"),
              ("escolta", "escolta"))
_STANDING_ES = {"garrison": "la guarnición pagada", "guard": "la guardia", "contentment": "el contento",
                "growth": "el crecimiento", "houses": "las casas", "treasury": "el tesoro", "integrity": "la honradez"}
_OFFICE_RANK = {"alcalde": 0, "regidor": 1}


def _rates(rates: Any) -> List[dict]:
    """{good: rate} as a list, each good named in Spanish, the rate in hundredths; the highest first."""
    out = [{"good": g, "name": cerebro.GOOD_ES.get(g, str(g).replace("_", " ")), "rate": round(float(r or 0) * 100, 1)}
           for g, r in (rates or {}).items()]
    out.sort(key=lambda d: (-d["rate"], d["good"]))
    return out


_HALL_SPRITE = {"cabildo": "cabildo", "gobernador": "casa_gobierno"}


def _hall_home(which: str) -> Optional[List[int]]:
    """Where the hall stands in the city, for the way back out: the middle of its landmark's sprite."""
    for p in _placements():
        if p.get("landmark") and str(p.get("sprite", "")).startswith(_HALL_SPRITE[which]):
            return [int(p["c"] + p.get("w", 1) // 2), int(p["r"] + p.get("d", 1) // 2)]
    return list(city_map.PALACE_COORD) if which == "gobernador" else None


def _hall(tl: dict, which: str) -> dict:
    """The Cabildo or the Governor's hall as the inside of a building shows it (plan D): read from the turn log's
    `cabildo`, `governor` and `residencia` and nothing else (tests/view/test_hall_room.py)."""
    turn = int(tl.get("turn", 0) or 0)
    if which == "cabildo":
        c = tl.get("cabildo") or {}
        seats = [{"house": h, "office": o} for h, o in (c.get("seats") or {}).items()]
        seats.sort(key=lambda d: (_OFFICE_RANK.get(d["office"], 9), d["house"]))
        votes = [{"house": h, "votes": int(v or 0)} for h, v in (c.get("last_result") or {}).items()]
        votes.sort(key=lambda d: (-d["votes"], d["house"]))
        tasas = [{"good": g, "name": cerebro.GOOD_ES.get(g, str(g).replace("_", " ")),
                  "cap": round(float((t or {}).get("cap") or 0), 2), "until": (t or {}).get("until")}
                 for g, t in sorted((c.get("tasas") or {}).items())]
        arche = {x.get("name"): str(x.get("archetype") or "") for x in tl.get("agents") or []}
        kinds = {h: cerebro.SPRITE_KIND.get(arche.get(h, ""), "mercader")
                 for h in [d["house"] for d in seats] + list(c.get("candidates") or [])}
        return {"turn": turn, "hall": "cabildo", "name": "Cabildo", "seats": seats, "kinds": kinds,
                "term_from": c.get("term_from"), "next_election": c.get("next_election"),
                "candidates": sorted(c.get("candidates") or []), "last_result": votes,
                "motions": len(c.get("motions") or []), "tasas": tasas}
    g = tl.get("governor") or {}
    r = tl.get("residencia") or {}
    st = r.get("standing") or {}
    d = g.get("directives") or {}
    return {"turn": turn, "hall": "gobernador", "name": "Palacio del Gobernador",
            "governor": ((r.get("governor") or {}).get("name")),
            "treasury": round(float(g.get("treasury") or 0), 1), "tax_rate": round(float(g.get("tax_rate") or 0) * 100, 1),
            "situado": round(float(g.get("situado_received") or 0), 1),
            "garrison": round(float(g.get("garrison_spend") or 0), 1),
            "budget": [{"line": es, "spend": round(float(g.get(k + "_spend") or 0), 1),
                        "effect": round(float(g.get(k + "_effectiveness") or 0) * 100)} for k, es in _BUDGET_ES],
            "import_tariffs": _rates(d.get("import_tariffs")), "export_tariffs": _rates(d.get("export_tariffs")),
            "built": list(g.get("built_structures") or []),
            "petitions": len((tl.get("petitions") or {}).get("open") or {}),
            "term": r.get("term"), "turns_left": r.get("turns_left"), "audit_turn": r.get("audit_turn"),
            "standing": [{"what": _STANDING_ES.get(k, k), "ok": bool(v)} for k, v in (st.get("counts") or {}).items()]}


@bp.route("/api/spectate/hall/<which>")
def spectate_hall(which: str):
    """The inside of the Cabildo (`cabildo`) or the Governor's hall (`gobernador`), read-only (plan D)."""
    if which not in ("cabildo", "gobernador"):
        return jsonify({"error": "No hay sala {}".format(which)}), 404
    if replay is not None:
        return jsonify({"error": "Una partida grabada no guarda las salas"}), 404
    sim = _get_sim()
    if sim is None or not sim.log:
        return jsonify({"error": "La partida no ha empezado"}), 503
    with _step_lock:
        out = _hall(sim.log[-1], which)
    out["home"] = _hall_home(which)
    return jsonify(out)


_SAMPLE = {"workers": 20, "capacity_top": 30, "gold": 1500, "uses": 24, "makes": 12, "made": 4}   # a works two-thirds manned


def _sample_room(kind: str, chain: str) -> Optional[dict]:
    """A made-up house of one works, to look at a room no house in the run holds yet (plan D): built by the same
    _house_room as a real house from a made-up agent, never from the log, and marked `sample`."""
    c = resources.COMMODITY_CHAINS.get(chain)
    stage = {"farm": (None, c.raw), "mill": (c.raw, c.intermediate),
             "workshop": (c.intermediate, c.finished)}.get(kind) if c is not None else None
    if stage is None:
        return None
    uses, makes = stage
    inv = {g: q for g, q in ((uses, _SAMPLE["uses"]), (makes, _SAMPLE["makes"])) if g}
    a = {"name": "Muestra", "gold": _SAMPLE["gold"], "inventory": inv,
         "buildings": [{"building_type": kind, "chain": chain, "workers": _SAMPLE["workers"],
                        "capacity_top": _SAMPLE["capacity_top"], "production_this_turn": {makes: _SAMPLE["made"]}}]}
    out = _house_room(a, 0)
    out["sample"] = True
    return out


@bp.route("/api/spectate/sample/<kind>/<chain>")
def spectate_sample(kind: str, chain: str):
    """A works as a room, made up (`_sample_room`): for the view's work on rooms no house holds yet. Not the run."""
    out = _sample_room(kind, chain)
    if out is None:
        return jsonify({"error": "No hay obra {}:{}".format(kind, chain)}), 404
    return jsonify(out)


@bp.route("/api/spectate/house/<hid>")
def spectate_house(hid: str):
    """The inside of one house, by its id or its name (read-only; plan D). A recorded run keeps no houses' goods,
    so it has no rooms to show."""
    if replay is not None:
        return jsonify({"error": "Una partida grabada no guarda el interior de las casas"}), 404
    sim = _get_sim()
    if sim is None or not sim.log:
        return jsonify({"error": "La partida no ha empezado"}), 503
    with _step_lock:
        tl = sim.log[-1]
        a = next((x for x in tl.get("agents") or [] if str(x.get("id")) == hid or x.get("name") == hid), None)
        if a is None:
            return jsonify({"error": "No hay casa {}".format(hid)}), 404
        return jsonify(_house_room(a, int(tl.get("turn", 0) or 0)))


@bp.route("/api/spectate/places")
def spectate_places():
    """Where every house and each of its works stands on the map (read-only; stage S3 of the seat's screen). A
    recorded run keeps no buildings, so it has none to place."""
    if replay is not None:
        return jsonify({"error": "Una partida grabada no guarda las obras de las casas"}), 404
    sim = _get_sim()
    if sim is None or not sim.log:
        return jsonify({"error": "La partida no ha empezado"}), 503
    with _step_lock:
        tl = sim.log[-1]
        agents = tl.get("agents") or []
        _assign_homes(agents)
        return jsonify({"turn": int(tl.get("turn", 0) or 0), "houses": _places(agents, sim)})


def flush_view() -> None:
    """Write the thoughts that arrived since the last recorded turn (the brain answers on its own thread)."""
    _recording(lambda: view_record.thoughts(_thoughts_es(brain().thoughts_since(view_record.thought_id))))


def _recording(write: Callable[[], Any]) -> None:
    """Do one write to the view's record. The record serves the run and never the other way: a write that
    fails, for any reason, ends the recording and is said once; the turn is answered as if nothing happened."""
    global view_record
    if view_record is None:
        return
    try:
        write()
    except Exception as e:
        print("  La vista deja de grabarse: {}: {}".format(type(e).__name__, e))
        view_record = None


@bp.route("/api/spectate/step", methods=["POST"])
def spectate_step():
    since = request.args.get("since", 0, type=int)
    if replay is not None:                       # a recorded run: the next turn of the record
        answer, status = replay.step(since)
        return jsonify(answer), status
    sim = _get_sim()
    if sim is None:
        return jsonify({"error": "Simulation not started"}), 503
    with _step_lock:
        if max_turns is not None and int(sim.turn or 0) >= max_turns:     # the run is over: --turns reached
            flush_view()
            if on_end:
                on_end("turns reached")
            return jsonify({"error": "La partida terminó en el turno {}".format(sim.turn), "ended": True}), 409
        if view_record is not None and not view_record.has_map:
            _recording(lambda: view_record.map(int(sim.turn or 0), _map_data()))   # the map the view opened on
        agent_actions.expire(sim, sim.turn)
        tl = sim.run_turn()
        if getattr(brain(), "books", None) is not None:
            # The agent loop's tools read the books up to the turn the house is woken on: the turn goes in before the
            # brain hears of it (the run record's own write after it replaces it with the same rows).
            brain().books.write_turn(tl, getattr(sim.market, "last_price", None))
        brain().submit(tl)
        state = _build_state(tl, since)
        _recording(lambda: view_record.frame(state, _map_data))
        flush_view()
        if on_turn:
            on_turn(tl, {k: state[k] for k in ("year", "wall", "houses_stage") if k in state} or None)
        return jsonify(state)
