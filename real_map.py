# -*- coding: utf-8 -*-
"""
real_map.py -- a map traced from the real plan, offered under the same names as city_map
=========================================================================================
The spectator view (spectate.py) reads its map through a handful of names: grid, zone_map, walkable,
MAP_COLS, the tile codes, four landmark coordinates and snapshot().  load("cartagena_real") returns an
object with those names, built from

    studio/maps/<name>.json        the plan, written by hand (walls, plazas, streets, roles)
    studio/maps/<name>.grid.json   the tiles, built from the plan by tools/maps/build_map.py

Nothing here is used by the simulation, and city_map.py (the standard map) is not touched.
Tile codes 0-7 mean what they mean in city_map; 8 and up exist on plan maps only.
"""
from __future__ import annotations

import importlib.util
import json
import os
import zlib
from collections import deque
from typing import Any, Dict, List, Tuple

import city_map as _std

_ROOT = os.path.dirname(os.path.abspath(__file__))
_MAPS = os.path.join(_ROOT, "studio", "maps")

BEACH, GRASS, MANGROVE, BRIDGE, FORT, HILL, GATE, AVENUE, GARDEN = 8, 9, 10, 11, 12, 13, 14, 15, 16
_PLAN_GARDEN = 5                      # the plan builder's code for a garden; 5 is FIELD in city_map
Coord = Tuple[int, int]


def available() -> List[str]:
    try:
        return sorted(f[:-5] for f in os.listdir(_MAPS) if f.endswith(".json") and f.count(".") == 1)
    except OSError:
        return []


def _grid_file(name: str) -> dict:
    """The built tiles; rebuilt when missing or older than the plan (it is not kept in git)."""
    plan_path = os.path.join(_MAPS, name + ".json")
    grid_path = os.path.join(_MAPS, name + ".grid.json")
    if not os.path.exists(grid_path) or os.path.getmtime(grid_path) < os.path.getmtime(plan_path):
        print("  [map] building %s from its plan (once, about 15 s)..." % name, flush=True)
        spec = importlib.util.spec_from_file_location(
            "_build_map", os.path.join(_ROOT, "tools", "maps", "build_map.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.main(name)
    with open(grid_path, encoding="utf-8") as f:
        return json.load(f)


def _inside(poly: List[Coord], c: float, r: float) -> bool:
    hit, n = False, len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > r) != (y1 > r) and c < (x1 - x0) * (r - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


class PlanMap:
    """One plan map, with city_map's names."""
    WATER, STREET, BUILDING, WALL, DOCK, FIELD, PLAZA, MARKET = (
        _std.WATER, _std.STREET, _std.BUILDING, _std.WALL, _std.DOCK, _std.FIELD, _std.PLAZA, _std.MARKET)
    BEACH, GRASS, MANGROVE, BRIDGE, FORT, HILL, GATE, AVENUE, GARDEN = (
        BEACH, GRASS, MANGROVE, BRIDGE, FORT, HILL, GATE, AVENUE, GARDEN)
    ZONE_PUERTO, ZONE_PLAZA_MAYOR, ZONE_BARRIO_ESCLAVO = _std.ZONE_PUERTO, _std.ZONE_PLAZA_MAYOR, _std.ZONE_BARRIO_ESCLAVO
    ZONE_HACIENDAS, ZONE_MURALLAS, ZONE_INTERIOR = _std.ZONE_HACIENDAS, _std.ZONE_MURALLAS, _std.ZONE_INTERIOR
    WALKABLE = frozenset((_std.STREET, _std.DOCK, _std.PLAZA, _std.MARKET, BRIDGE, GATE, AVENUE, GARDEN))
    STREETS = frozenset((_std.STREET, AVENUE, GATE))

    def __init__(self, name: str):
        with open(os.path.join(_MAPS, name + ".json"), encoding="utf-8") as f:
            plan = json.load(f)
        built = _grid_file(name)
        self.name, self.plan = name, plan
        self.MAP_COLS, self.MAP_ROWS = C, R = built["cols"], built["rows"]
        flat = [GARDEN if t == _PLAN_GARDEN else t for t in built["tiles"]]
        self.grid = [flat[r * C:(r + 1) * C] for r in range(R)]
        for q in plan.get("quays", []):                      # a paved wharf outside the wall, on the bay side
            for r in range(q["rows"][0] + plan["offset"][1], q["rows"][1] + plan["offset"][1] + 1):
                cs = [c for c in range(q["near_c"][0] + plan["offset"][0], q["near_c"][1] + plan["offset"][0] + 1)
                      if self.grid[r][c] in (self.WALL, GATE)]
                for c in range(max(cs) + 1, max(cs) + 1 + q["width"]) if cs else ():
                    if self.grid[r][c] in (self.WATER, BEACH):
                        self.grid[r][c] = self.DOCK
        self._edge_sea(plan.get("edge_sea"))
        self._pave_scraps(int(plan.get("min_block", 0)))
        ox, oy = plan["offset"]
        roles = plan.get("roles") or {}
        towns = [plan[k] for k in ("city", "getsemani") if k in plan]

        def spot(ref) -> Coord:                              # a role: a name on the plan, or [c, r] on the plan
            if isinstance(ref, str):
                for t in towns:
                    if ref in t.get("plazas", {}):
                        c, r, w, h = t["plazas"][ref]
                        return (c + w // 2 + ox, r + h // 2 + oy)
                    if ref in t.get("landmarks", {}):
                        c, r = t["landmarks"][ref]
                        return (c + ox, r + oy)
                raise KeyError("map %s: role names '%s', which is not a plaza or landmark on the plan" % (name, ref))
            return (int(ref[0]) + ox, int(ref[1]) + oy)

        # the market is one of the plan's plazas
        market_name = roles.get("market")
        for t in towns:
            if market_name in t.get("plazas", {}):
                c, r, w, h = t["plazas"][market_name]
                for y in range(r + oy, r + oy + h):
                    for x in range(c + ox, c + ox + w):
                        if self.grid[y][x] == self.PLAZA:
                            self.grid[y][x] = self.MARKET
        self.walkable = [[t in self.WALKABLE for t in row] for row in self.grid]

        self.MARKET_COORD = self._walkable_near(spot(roles.get("market", [C // 2 - ox, R // 2 - oy])))
        reach = self._reach(self.MARKET_COORD)
        self.reachable_tiles = len(reach)
        near = lambda p: min(reach, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
        self.PLAZA_COORD = near(spot(roles.get("plaza", market_name)))
        self.PALACE_COORD = near(spot(roles.get("palace", roles.get("plaza", market_name))))
        self.DOCK_START_COORD = near(spot(roles.get("dock", market_name)))

        # zones: the suburb, the wall, then rings round the main plaza and the harbour plaza
        zr = roles.get("zones") or {}
        suburb = [(c + ox, r + oy) for c, r in plan.get("getsemani", {}).get("wall", [])]
        city = [(c + ox, r + oy) for c, r in plan.get("city", {}).get("wall", [])]
        rings = [(spot(ref), rad, zone) for zone, (ref, rad) in
                 ((self.ZONE_PLAZA_MAYOR, zr.get("plaza_mayor", [roles.get("plaza", market_name), 0])),
                  (self.ZONE_PUERTO, zr.get("puerto", [roles.get("dock", market_name), 0])))]
        box = lambda poly: (min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly))
        sb, cb = (box(suburb) if suburb else None), (box(city) if city else None)
        self.zone_map = []
        for r in range(R):
            row = []
            for c in range(C):
                t = self.grid[r][c]
                z = self.ZONE_HACIENDAS
                if t in (self.WALL, FORT, GATE):
                    z = self.ZONE_MURALLAS
                elif sb and sb[0] <= c <= sb[2] and sb[1] <= r <= sb[3] and _inside(suburb, c, r):
                    z = self.ZONE_BARRIO_ESCLAVO
                elif cb and cb[0] <= c <= cb[2] and cb[1] <= r <= cb[3] and _inside(city, c, r):
                    z = self.ZONE_INTERIOR
                    for (pc, pr), rad, zone in rings:
                        if abs(c - pc) <= rad and abs(r - pr) <= rad:
                            z = zone
                            break
                row.append(z)
            self.zone_map.append(row)

        self.labels = []                                     # names on the plan, for the view to show
        for t in towns:
            for kind in ("plazas", "landmarks", "bastions", "gates"):
                for label, v in t.get(kind, {}).items():
                    c, r = (v[0] + v[2] // 2, v[1] + v[3] // 2) if len(v) == 4 else v
                    self.labels.append({"name": label, "kind": kind, "c": c + ox, "r": r + oy})

    def _edge_sea(self, band) -> None:
        """Land that would run off the plan ends in a coast instead: within [lo, hi] tiles of the edge (the
        width wanders) it is sea, with a strand where grass meets it.  A cut edge reads as the end of the world."""
        if not band:
            return
        lo, hi = band
        C, R, g = self.MAP_COLS, self.MAP_ROWS, self.grid
        h = lambda x, y: (zlib.crc32(("%d,%d" % (x, y)).encode()) % 1000) / 1000.0

        def noise(c, r, s=14):
            x, y = c / s, r / s
            x0, y0 = int(x), int(y)
            fx, fy = x - x0, y - y0
            return (h(x0, y0) * (1 - fx) + h(x0 + 1, y0) * fx) * (1 - fy) + (h(x0, y0 + 1) * (1 - fx) + h(x0 + 1, y0 + 1) * fx) * fy
        cut = []
        for r in range(R):
            for c in range(C):
                ec, er = min(c, C - 1 - c), min(r, R - 1 - r)
                e = min(ec, er) - max(0, 70 - max(ec, er)) * 0.5      # more sea in the corners, so no point of land aims at one
                if e < hi and g[r][c] != self.WATER and e < lo + (hi - lo) * noise(c, r):
                    g[r][c] = self.WATER
                    cut.append((c, r))
        for c, r in cut:                                     # a strand along the new shore
            for j in range(-2, 3):
                for i in range(-2, 3):
                    cc, rr = c + i, r + j
                    if 0 <= cc < C and 0 <= rr < R and g[rr][cc] in (GRASS, HILL):
                        g[rr][cc] = BEACH

    def _pave_scraps(self, least: int) -> None:
        """Where plazas and main streets cut the grid they leave scraps of block: too small or too thin to
        build on, they read as vacant lots in the paving.  They become street."""
        if not least:
            return
        C, R, g = self.MAP_COLS, self.MAP_ROWS, self.grid
        seen = [[False] * C for _ in range(R)]
        for r0 in range(R):
            for c0 in range(C):
                if g[r0][c0] != self.BUILDING or seen[r0][c0]:
                    continue
                tiles, q = [], deque([(c0, r0)])
                seen[r0][c0] = True
                while q:
                    c, r = q.popleft()
                    tiles.append((c, r))
                    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        x, y = c + dc, r + dr
                        if 0 <= x < C and 0 <= y < R and g[y][x] == self.BUILDING and not seen[y][x]:
                            seen[y][x] = True
                            q.append((x, y))
                wide = max(t[0] for t in tiles) - min(t[0] for t in tiles) + 1
                deep = max(t[1] for t in tiles) - min(t[1] for t in tiles) + 1
                if len(tiles) < least or min(wide, deep) < 5:
                    for c, r in tiles:
                        g[r][c] = self.STREET

    def _walkable_near(self, p: Coord) -> Coord:
        c0, r0 = p
        for rad in range(0, 60):
            for r in range(r0 - rad, r0 + rad + 1):
                for c in range(c0 - rad, c0 + rad + 1):
                    if 0 <= c < self.MAP_COLS and 0 <= r < self.MAP_ROWS and self.walkable[r][c]:
                        return (c, r)
        raise ValueError("map %s: nothing walkable near %s" % (self.name, p))

    def _reach(self, start: Coord) -> set:
        seen, q = {start}, deque([start])
        while q:
            c, r = q.popleft()
            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c + dc, r + dr)
                if 0 <= n[0] < self.MAP_COLS and 0 <= n[1] < self.MAP_ROWS and self.walkable[n[1]][n[0]] and n not in seen:
                    seen.add(n)
                    q.append(n)
        return seen

    def snapshot(self) -> Dict[str, Any]:
        return {
            "kind": "plan", "name": self.name,
            "cols": self.MAP_COLS, "rows": self.MAP_ROWS,
            "tiles": [t for row in self.grid for t in row],
            "labels": self.labels,
            "gates": [[c + self.plan["offset"][0], r + self.plan["offset"][1]] for k in ("city", "getsemani") if k in self.plan
                      for c, r in self.plan[k].get("gates", {}).values()],
            "walls": [[[c + self.plan["offset"][0], r + self.plan["offset"][1]] for c, r in self.plan[k]["wall"]]
                      for k in ("city", "getsemani") if k in self.plan],
            "bridges": [{"name": b.get("name", ""), "from": [b["from"][0] + self.plan["offset"][0], b["from"][1] + self.plan["offset"][1]],
                         "to": [b["to"][0] + self.plan["offset"][0], b["to"][1] + self.plan["offset"][1]],
                         "width": b.get("width", 3)} for b in self.plan.get("bridges", [])],
            "landmarks": {"palace": list(self.PALACE_COORD), "dock": list(self.DOCK_START_COORD),
                          "plaza": list(self.PLAZA_COORD), "market": list(self.MARKET_COORD)},
        }


def load(name: str) -> PlanMap:
    if name not in available():
        raise SystemExit("No map called '%s'.  Maps: standard, %s" % (name, ", ".join(available()) or "(none)"))
    return PlanMap(name)
