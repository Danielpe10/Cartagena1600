# -*- coding: utf-8 -*-
"""
c1600/map/ashes_layer.py -- the 1586 layer on a plan map: what the map shows in a given year
===================================================================================
The game starts in 1586, just after Drake's raid, and the city grows back into today's plan
(studio/maps/cartagena_real.json) over the century.  The plan is not copied: one geometry, and a block of data,
'ashes' in studio/maps/<name>.world.json, saying by year what is hidden, added, or set to a stage
(docs/view/MAP_1586.md section 8, option B; Daniel's decisions D1-D15 of 2026-12-04).

Two pure functions, stdlib only, nothing in the simulation reads them:

    show(placements, plan, world, year, turn=None, seed=None)
        placements  plan_lots.place(...) output (picture tiles)
        returns     {"items": one entry per placement {show, stage, sprite, kind, area, from},
                     "added": field works, wrecks, the well... (picture tiles), "wall": stage per town,
                     "counts": ...}
    ground(grid, plan, world, year)
        returns a copy of the tile grid with the year's patches: the La Caleta neck as land, open ground where the
        town had not reached, no wall where none stood, the hill without its castle.

Stages are those of tools/art/ashes.py (en_pie, descuidada, chamuscada, en_ruinas, solar, en_obra); the wall's
are none, empalizada (Antonelli's timber line), cimientos, a_medio_alzar, acabada.  Every number is in the
data; this file holds only the rules for reading it.  A year is a calendar year; 'turn' matters only for the
harbour, which is empty on the first turn (the summer fleet arrives on the second).
"""
from __future__ import annotations

import copy
import json
import math
import os
import zlib
from typing import Any, Dict, List, Optional, Tuple

from c1600 import ROOT as _ROOT

# tile codes (build_map.py / real_map.py / city_map.py), by the names the data uses
CODES = {"WATER": 0, "STREET": 1, "BUILDING": 2, "WALL": 3, "DOCK": 4, "FIELD": 5, "PLAZA": 6, "MARKET": 7,
         "BEACH": 8, "GRASS": 9, "MANGROVE": 10, "BRIDGE": 11, "FORT": 12, "HILL": 13, "GATE": 14, "AVENUE": 15,
         "GARDEN": 16, "ROAD": 17}
STAGES = ("en_pie", "descuidada", "chamuscada", "en_ruinas", "solar", "en_obra")
WALL_STAGES = ("none", "empalizada", "cimientos", "a_medio_alzar", "acabada")
NEVER = 9999


def load(name: str = "cartagena_real") -> dict:
    """The whole world file of a plan map, with its 'ashes' layer read in.  The world file names the layer's own
    file (studio/maps/<name>.ashes.json) or holds the block itself."""
    maps = os.path.join(_ROOT, "studio", "maps")
    with open(os.path.join(maps, name + ".world.json"), encoding="utf-8") as f:
        world = json.load(f)
    if isinstance(world.get("ashes"), str):
        with open(os.path.join(maps, world["ashes"]), encoding="utf-8") as f:
            world["ashes"] = json.load(f)
    return world


def not_before(world: dict) -> Tuple[Dict[str, int], Dict[str, int]]:
    """(by sprite, by place name): the first year each may be shown."""
    nb = (world.get("ashes") or {}).get("not_before") or {}
    return dict(nb.get("sprites") or {}), dict(nb.get("places") or {})


# ── small helpers ─────────────────────────────────────────────────────────────────────────────────────────────

def _u(*key) -> float:
    """A fixed number in [0, 1) for a key: the same item always gets the same draw."""
    return zlib.crc32("|".join(str(k) for k in key).encode("utf-8")) / 4294967296.0


def _inside(poly, c: float, r: float) -> bool:
    hit, n = False, len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > r) != (y1 > r) and c < (x1 - x0) * (r - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def _seg_dist(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _poly_dist(poly, p) -> float:
    return min(_seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def _share(schedule, year: float) -> float:
    """A share by year from [[year, share], ...]: flat before the first point and after the last, straight between."""
    pts = sorted(schedule)
    if year <= pts[0][0]:
        return float(pts[0][1])
    for (y0, s0), (y1, s1) in zip(pts, pts[1:]):
        if year < y1:
            return s0 + (s1 - s0) * (year - y0) / float(y1 - y0)
    return float(pts[-1][1])


def _thatch_draw(layer: dict, o: dict, pc: float, pr: float) -> float:
    """A house's draw against its area's thatch share (thatched when below it). With the layer's 'housing' block
    the draw rises toward the Plaza Mayor, so the houses nearest it are the last thatched and the first rebuilt
    in brick and tile as the share falls (Daniel, 2026-12-23: "progress to brick stone as middle income families
    grow"); 'near' is how much of the draw nearness makes, the rest a fixed chance."""
    u = _u("thatch", o["c"], o["r"])
    hz = layer.get("housing") or {}
    centre, near = hz.get("centre"), float(hz.get("near", 0.0))
    if not centre or near <= 0:
        return u
    d = math.hypot(pc - centre[0], pr - centre[1]) / max(1.0, float(hz.get("reach", 120)))
    return near * (1.0 - min(1.0, d)) + (1.0 - near) * u


def thatch_left(layer: dict, start_people: float, people: float) -> Optional[float]:
    """The share of each area's thatch of the start that is left when the families of middle income and up have
    grown from *start_people* to *people*: all of it at the start, none at 'none_at' times as many, straight between,
    in steps of 'step' so a turn's small change does not move a house back and forth. None without a 'housing' block."""
    hz = layer.get("housing") or {}
    if not hz or start_people <= 0:
        return None
    g = float(people) / float(start_people)
    none_at = max(1.01, float(hz.get("none_at", 2.0)))
    left = max(0.0, min(1.0, 1.0 - (g - 1.0) / (none_at - 1.0)))
    step = float(hz.get("step", 0.02))
    return round(round(left / step) * step, 4) if step > 0 else left


def _first_year(schedule, u: float) -> int:
    """The first whole year in which an item with draw u is within the share (u < share)."""
    pts = sorted(schedule)
    if u < pts[0][1]:
        return int(pts[0][0])
    for (y0, s0), (y1, s1) in zip(pts, pts[1:]):
        if s1 > u >= s0:
            return int(math.floor(y0 + (u - s0) / (s1 - s0) * (y1 - y0))) + 1 if s1 != s0 else int(y1)
    return NEVER


def _by_year(steps, year: int, default=None):
    """The value in force in a year, from {"1586": v, "1595": w} or [[1586, v], [1595, w]]."""
    items = sorted((int(k), v) for k, v in (steps.items() if isinstance(steps, dict) else steps))
    out = default
    for y, v in items:
        if year >= y:
            out = v
    return out


def _pick(options, u: float) -> str:
    total = sum(w for _, w in options)
    x = u * total
    for name, w in options:
        if x < w:
            return name
        x -= w
    return options[-1][0]


class _Places:
    """Where a plan point lies: in which town, area, box or polygon (plan tiles)."""

    def __init__(self, plan: dict, layer: dict):
        self.plan = plan
        self.towns = {k: plan[k]["wall"] for k in ("city", "getsemani") if k in plan}
        self.lands = {l["name"]: l["poly"] for l in plan.get("land", [])}
        self.areas = layer.get("areas") or []

    def town(self, c, r) -> Optional[str]:
        for k, poly in self.towns.items():
            if _inside(poly, c, r):
                return k
        return None

    def within(self, spec: dict, c, r) -> bool:
        bx, by, bw, bh = spec.get("box", [-10 ** 6, -10 ** 6, 2 * 10 ** 6, 2 * 10 ** 6])
        if not (bx <= c < bx + bw and by <= r < by + bh):
            return False
        where = spec.get("inside")
        if not where:
            return True
        if where in self.towns:
            return _inside(self.towns[where], c, r)
        if where.startswith("land:"):
            return _inside(self.lands.get(where[5:], []), c, r)
        return False

    def area(self, c, r) -> Optional[dict]:
        return next((a for a in self.areas if self.within(a, c, r)), None)


# ── what is shown ─────────────────────────────────────────────────────────────────────────────────────────────

def _kind(o: dict, town: Optional[str], houses: set, trees: set) -> str:
    if o.get("wall"):
        return "wall"
    if o.get("landmark"):
        return "landmark"
    if o.get("ship"):
        return "ship"
    if o["sprite"] in trees:
        return "tree"
    if town and o["sprite"] in houses:
        return "house"
    return "furniture" if town else "country"


def _burn(houses: List[dict], layer: dict, places: _Places, seed) -> Dict[int, str]:
    """The stage of every house standing at the start: thirds overall (razed, damaged, standing), the razed third
    weighted to the stone core.  Ranked by distance to the nearest fire, with a seeded jitter, so the fires read
    as burnt districts and not as a speckle."""
    b = layer.get("burn") or {}
    fires = b.get("fires") or []
    jitter = float(b.get("jitter", 0))
    n = len(houses)
    n_raze = int(round(n * float(b.get("razed", 1 / 3.0))))
    n_dmg = int(round(n * float(b.get("damaged", 1 / 3.0))))
    core = b.get("stone_core") or {}
    spared = b.get("spared") or []

    def heat(h):
        d = min((math.hypot(h["pc"] - fc, h["pr"] - fr) for fc, fr in fires), default=0.0)
        return d + jitter * _u("burn", seed, h["pc"], h["pr"])
    for h in houses:
        h["heat"] = heat(h)
        h["core"] = bool(core) and places.within(core, h["pc"], h["pr"])
        h["spared"] = any(places.within(s, h["pc"], h["pr"]) for s in spared)
    can_raze = [h for h in houses if not h["spared"]]
    in_core = sorted((h for h in can_raze if h["core"]), key=lambda h: h["heat"])
    outside = sorted((h for h in can_raze if not h["core"]), key=lambda h: h["heat"])
    k_core = min(len(in_core), n_raze, int(round(float(core.get("razed_share", 0.5)) *
                                                 sum(1 for h in houses if h["core"]))))
    k_out = min(len(outside), n_raze - k_core)
    k_core = min(len(in_core), n_raze - k_out)                  # if the edges run short, the core takes the rest
    razed = {id(h) for h in in_core[:k_core] + outside[:k_out]}
    rest = sorted((h for h in houses if id(h) not in razed), key=lambda h: h["heat"])
    damaged = {id(h) for h in rest[:n_dmg]}
    out = {}
    for h in houses:
        u = _u("look", seed, h["pc"], h["pr"])
        if id(h) in razed:
            out[h["i"]] = _pick(b.get("razed_as") or [["en_ruinas", 1]], u)
        elif id(h) in damaged:
            out[h["i"]] = _pick(b.get("damaged_as") or [["chamuscada", 1]], u)
        else:
            out[h["i"]] = "en_pie"
    return out


def _recovered(stage0: str, year: int, start: int, rec: dict, key) -> str:
    """A placeholder pace for the background houses until the simulation's 'condition' drives them
    (REBUILDING_SYSTEM.md): each damaged house is put right in a year drawn from a range; each razed one goes
    'en obra' for a few years from a drawn year, then stands."""
    if year <= start or stage0 == "en_pie":
        return stage0
    if stage0 in ("descuidada", "chamuscada"):
        y0, y1 = rec.get("damaged_back", [start + 1, start + 14])
        return "en_pie" if year >= y0 + int(_u("back", *key) * (y1 - y0 + 1)) else stage0
    y0, y1 = rec.get("razed_works", [start + 4, start + 26])
    begin = y0 + int(_u("works", *key) * (y1 - y0 + 1))
    if year < begin:
        return stage0
    return "en_obra" if year < begin + int(rec.get("works_years", 3)) else "en_pie"


def show(placements: List[dict], plan: dict, world: dict, year: int, turn: Optional[int] = None,
         seed: Any = None, thatch: Optional[float] = None) -> Dict[str, Any]:
    """What the plan map shows in *year*. *thatch*, from a running simulation (thatch_left): the share of each
    area's thatch of the start year that is left; without it the areas' thatch goes by their years."""
    layer = world.get("ashes") or {}
    start = int(layer.get("start_year", 1586))
    seed = layer.get("seed", 0) if seed is None else seed
    ox, oy = plan["offset"]
    places = _Places(plan, layer)
    nb_sprite, nb_place = not_before(world)
    houses_pool = {n for opts in ((world.get("lots_plan") or {}).get("zone_sprites") or {}).values() for n, _ in opts}
    trees = set(layer.get("trees") or [])
    stages = layer.get("stage") or {}
    replace = layer.get("replace") or []
    wall_rules = layer.get("wall") or {}
    hb = layer.get("harbour") or {}
    rec = (layer.get("burn") or {}).get("recovery") or {}
    new_works = int(layer.get("new_house_works_years", 0))
    wall_now = {t: _by_year(wall_rules.get(t) or {"0": "acabada"}, year, "none") for t in ("city", "getsemani")}

    items, start_houses = [], []
    thatchable: Dict[str, List[Tuple[float, int, str, float]]] = {}
    for i, o in enumerate(placements):
        pc, pr = o["c"] + o["w"] / 2.0 - ox, o["r"] + o["d"] / 2.0 - oy     # the middle of its ground, plan tiles
        town = places.town(pc, pr)
        kind = _kind(o, town, houses_pool, trees)
        it = {"i": i, "kind": kind, "sprite": o["sprite"], "stage": "en_pie", "show": True, "from": start,
              "area": None, "town": town}
        for rp in replace:                                   # a stand-in until the real thing is built
            m = rp.get("match") or {}
            if (m.get("landmark") and m["landmark"] == o.get("landmark")) or (m.get("sprite") and m["sprite"] == o["sprite"]):
                if year < int(rp.get("until", NEVER)):
                    it["sprite"] = rp["sprite"]
                    it["replaced"] = o["sprite"]
        first = nb_sprite.get(it["sprite"], start)
        if o.get("landmark") in nb_place:
            first = max(first, nb_place[o["landmark"]])
        if kind in ("house", "furniture", "country"):
            a = places.area(pc, pr)
            if a:
                it["area"] = a["name"]
                first = max(first, _first_year(a["built"], _u("grow", a["name"], o["sprite"], o["c"], o["r"])))
                th = a.get("thatch")
                swap = (layer.get("thatch_sprite") or {}).get("%dx%d" % (o["w"], o["d"]))
                if kind == "house" and th and swap:                # thatched below, once the area's houses are all seen
                    share = _share(th, year) if thatch is None else _share(th, start) * thatch
                    thatchable.setdefault(a["name"], []).append((_thatch_draw(layer, o, pc, pr), i, swap, share))
        if kind == "wall":
            wt = town or min(places.towns, key=lambda k: _poly_dist(places.towns[k], (pc, pr)))
            it["town"] = wt
            st = wall_now[wt]
            first = max(first, min((int(y) for y, v in (wall_rules.get(wt) or {}).items()
                                    if v not in ("none", "empalizada")), default=start))
            it["stage"] = st if st in ("cimientos", "a_medio_alzar") else "en_pie"
            if st in ("none", "empalizada"):
                it["show"] = False
        if kind == "ship" and o["sprite"] in (hb.get("big_ships") or []) and year == start and (turn or 1) <= int(hb.get("empty_turns", 0)):
            it["show"] = False
            first = max(first, start)
        key = o.get("landmark") if o.get("landmark") in stages else o["sprite"] if o["sprite"] in stages else None
        if key and key != "about":
            it["stage"] = _by_year(stages[key], year, "en_pie")
        it["from"] = first
        if year < first:
            it["show"] = False
        elif kind == "house" and first > start and year < first + new_works:
            it["stage"] = "en_obra"                           # a new house is a building site in its first year
        items.append(it)
        if kind == "house" and first <= start:
            start_houses.append({"i": i, "pc": pc, "pr": pr})

    for cands in thatchable.values():                       # each area: its share of the houses that can be, the lowest draws, in thatch
        cands.sort()
        for _d, i, swap, _s in cands[:int(round(cands[0][3] * len(cands)))]:
            items[i]["sprite"] = swap

    burn0 = _burn(start_houses, layer, places, seed)
    for h in start_houses:
        it = items[h["i"]]
        it["stage0"] = burn0[h["i"]]
        if it["show"]:
            it["stage"] = _recovered(burn0[h["i"]], year, start, rec, (seed, placements[h["i"]]["c"], placements[h["i"]]["r"]))

    added = []
    for a in layer.get("add") or []:
        if not (int(a.get("from", start)) <= year < int(a.get("until", NEVER))):
            continue
        n = int(a.get("count", 1))
        dc, dr = a.get("repeat", [0, 0])
        for k in range(n):
            o = {"sprite": a["sprite"], "c": a["at"][0] + ox + k * dc, "r": a["at"][1] + oy + k * dr,
                 "ground": a.get("ground", [1, 1]), "stage": a.get("stage", "en_pie"), "label": a.get("label", ""),
                 "name": a.get("name", "")}
            for key in ("mirror", "on_water", "scale"):
                if a.get(key):
                    o[key] = a[key]
            added.append(o)

    shown = [it for it in items if it["show"]]
    hs = [it for it in shown if it["kind"] == "house"]
    counts = {"year": year, "houses": len(hs), "houses_all": sum(1 for it in items if it["kind"] == "house"),
              "stages": {s: sum(1 for it in hs if it["stage"] == s) for s in STAGES},
              "added": len(added), "wall": dict(wall_now)}
    return {"year": year, "turn": turn, "items": items, "added": added, "wall": wall_now, "counts": counts}


def thirds(result: Dict[str, Any]) -> Dict[str, int]:
    """Razed (en ruinas, solar), damaged (chamuscada, descuidada) and standing among the houses at the start."""
    out = {"razed": 0, "damaged": 0, "standing": 0}
    for it in result["items"]:
        s = it.get("stage0")
        if s is None:
            continue
        out["razed" if s in ("en_ruinas", "solar") else "damaged" if s in ("chamuscada", "descuidada") else "standing"] += 1
    return out


# ── the ground ────────────────────────────────────────────────────────────────────────────────────────────────

def ground(grid: List[List[int]], plan: dict, world: dict, year: int) -> List[List[int]]:
    layer = world.get("ashes") or {}
    ox, oy = plan["offset"]
    R, C = len(grid), len(grid[0])
    g = copy.deepcopy(grid)
    places = _Places(plan, layer)
    code = lambda v: CODES[v] if isinstance(v, str) else int(v)

    # 1. open ground where the town had not reached yet: blocks are huertas, streets dirt tracks, plazas grass
    for a in layer.get("areas") or []:
        og = a.get("open_ground")
        if not og or year >= int(og.get("until", 0)):
            continue
        swap = {code(k): code(v) for k, v in (og.get("tiles") or {}).items()}
        bx, by, bw, bh = a["box"]
        for r in range(max(0, by + oy), min(R, by + bh + oy)):
            for c in range(max(0, bx + ox), min(C, bx + bw + ox)):
                if g[r][c] in swap and places.within(a, c - ox, r - oy):
                    g[r][c] = swap[g[r][c]]

    # 2. no wall where none stood: the wall's tiles are strand, its gates tracks
    walls = layer.get("wall") or {}
    gone = [t for t in places.towns if _by_year(walls.get(t) or {"0": "acabada"}, year, "none") in ("none", "empalizada")]
    if gone:
        wall_tiles = {code("WALL"): code(walls.get("gone_as", "BEACH")), code("GATE"): code(walls.get("gate_gone_as", "ROAD"))}
        for r in range(R):
            row = g[r]
            for c in range(C):
                if row[c] in wall_tiles:
                    p = (c - ox, r - oy)
                    t = min(places.towns, key=lambda k: _poly_dist(places.towns[k], p))
                    if t in gone:
                        row[c] = wall_tiles[row[c]]

    # 3. patches: land where there was land then (the La Caleta neck), a hill without its castle
    for p in layer.get("terrain") or []:
        if not (int(p.get("from", -NEVER)) <= year < int(p.get("until", NEVER))):
            continue
        over = {code(v) for v in p.get("over", [])}
        to = code(p["to"])
        if "poly" in p:
            poly = p["poly"]
            cs, rs = [q[0] for q in poly], [q[1] for q in poly]
            for r in range(max(0, min(rs) + oy), min(R, max(rs) + oy + 1)):
                for c in range(max(0, min(cs) + ox), min(C, max(cs) + ox + 1)):
                    if (not over or g[r][c] in over) and _inside(poly, c - ox + 0.5, r - oy + 0.5):
                        g[r][c] = to
        elif "from_tile" in p:
            src = code(p["from_tile"])
            for row in g:
                for c in range(C):
                    if row[c] == src:
                        row[c] = to
    return g
