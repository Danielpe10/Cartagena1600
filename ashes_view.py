# -*- coding: utf-8 -*-
"""
ashes_view.py -- the 1586 map driven by a running simulation (the live view's side; the simulation never reads it)
================================================================================================================
ashes_layer.show() says what the plan map shows in a year when nothing drives it.  With a simulation that began
with the 1586 start (config.START_1586_THIRDS) the view takes three things from the simulation instead:

  the year     1586 + (turn - 1) // config.TURNS_PER_YEAR (turn 0, before the first turn, is 1586 too).  The
               layer's schedules (which houses stand yet, landmarks not built, field works, Getsemani) read it.
  the houses   every house the map shows standing in 1586 is tied, once, to one of the simulation's buildings of
               the same third (razed with razed, damaged with damaged, sound with sound; obras.start_1586 draws
               the same thirds over the same buildings).  The house shows that building's state: razed (en
               ruinas, or a cleared solar), damaged (chamuscada or descuidada), sound (en pie), and while a work
               is open on it, en obra; the houses tied to one building come out of their works one by one as the
               work advances, so the city does not change in blocks of eight.  A building that wears after the
               fire (obras.wear) shows descuidada.  The layer's placeholder pace (burn.recovery) is not used.
  the wall     Daniel's E23: the view draws what the simulation's wall reports.  The city's wall line (the plan's
               polygon) is cut into config.MURALLA_STRETCHES equal lengths numbered from the polygon's first
               corner; a stretch is drawn when the simulation reports it built.  Its tiles are strand until then
               (the layer's 'gone_as'), and wall art on it (bastions, gatehouses) shows at cimientos while it is
               under works.  Getsemani's wall keeps the layer's years (the simulation builds the city's only).

What a house stands for: the simulation's town has some sixty buildings that burned, the map 460 houses; each
building drives about eight.  The tie is fixed for a run (one Driver per simulation), so the same houses follow
the same building from turn to turn.  Nothing here changes the simulation, its log or its golden run.
"""
from __future__ import annotations

import hashlib
import math
from typing import Any, Dict, List, Optional, Tuple

import ashes_layer
import config
import obras

RAZED = ("en_ruinas", "solar")
DAMAGED = ("chamuscada", "descuidada")
WALL_WORKS = ("remate", "administracion")          # a stretch under works (muralla.py states)


def year_of(turn: int, start: int = 1586) -> int:
    return int(start) + max(0, int(turn) - 1) // max(1, int(config.TURNS_PER_YEAR))


def active(world: dict, sim: Any) -> bool:
    """The layer applies and a simulation drives it: a plan map with an 'ashes' block, a 1586 start."""
    return bool((world or {}).get("ashes")) and sim is not None and bool(config.START_1586_THIRDS)


def _third(stage0: Optional[str]) -> str:
    return "razed" if stage0 in RAZED else "damaged" if stage0 in DAMAGED else "sound"


def burned_buildings(sim: Any) -> List[Tuple[str, Any]]:
    """The buildings obras.start_1586 draws its thirds over, in a fixed order: (house name, building)."""
    out = [(str(getattr(a, "name", "")), b) for a in getattr(sim, "agents", []) or []
           for b in (getattr(a, "buildings", None) or [])
           if not getattr(b, "is_player_owned", False) and not obras.spared_1586(b)]
    out.sort(key=lambda hb: (hb[0], str(getattr(hb[1], "name", ""))))
    return out


def house_stage(b: Any, stage0: str, j: int, k: int) -> str:
    """The stage of house j of the k houses tied to building b."""
    cond = obras.condition_of(b)
    w = obras.open_work(b)
    if w and cond != "sound":
        turns = max(1, int(w.get("turns") or 1))
        done = 1.0 - max(0, int(w.get("turns_left") or 0)) / float(turns)
        return "en_pie" if j < int(done * k) else "en_obra"
    if cond == "razed":
        return stage0 if stage0 in RAZED else "en_ruinas"
    if cond == "damaged":
        return stage0 if stage0 in DAMAGED else "descuidada"
    return "en_pie"


# ── the wall line ─────────────────────────────────────────────────────────────────────────────────────────────

def _cum(poly) -> Tuple[List[float], float]:
    cum, s = [0.0], 0.0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        s += math.hypot(b[0] - a[0], b[1] - a[1])
        cum.append(s)
    return cum, s


def arc_of(poly, p) -> float:
    """Where point p lies along the closed polygon, as a share of its length from the first corner (0..1)."""
    cum, total = _cum(poly)
    best, at = None, 0.0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy or 1e-9
        u = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        d = math.hypot(a[0] + u * dx - p[0], a[1] + u * dy - p[1])
        if best is None or d < best:
            best, at = d, (cum[i] + u * math.sqrt(L2)) / (total or 1.0)
    return at


def stretch_at(share: float, n: int) -> int:
    """The stretch (1..n) at a share of the line."""
    return min(n, int(share * n) + 1)


def wall_states(sim: Any) -> Dict[int, str]:
    """Stretch number -> built | works, from the simulation's wall (planned and cried stretches are left out)."""
    m = getattr(sim, "muralla", None)
    out = {}
    for s in (getattr(m, "stretches", None) or []):
        if s.get("state") == "built":
            out[int(s["n"])] = "built"
        elif s.get("state") in WALL_WORKS:
            out[int(s["n"])] = "works"
    return out


def city_wall_index(walls: List[list], plan: dict, world: dict) -> Optional[int]:
    """Which of the map's wall polygons (picture tiles) is the city's."""
    places = ashes_layer._Places(plan, world.get("ashes") or {})
    ox, oy = plan["offset"]
    for i, poly in enumerate(walls or []):
        cx = sum(p[0] for p in poly) / float(len(poly)) - ox
        cy = sum(p[1] for p in poly) / float(len(poly)) - oy
        if places.town(cx, cy) == "city":
            return i
    return None


# ── the driver ────────────────────────────────────────────────────────────────────────────────────────────────

class Driver:
    """One per simulation: holds the tie between map houses and buildings, and the last view made."""

    def __init__(self, sim: Any):
        self.sim = sim
        self.ties: Optional[Dict[int, Tuple[Any, int, int]]] = None     # placement index -> (building, j, k)
        self._cache_key = None
        self._cache: Optional[dict] = None

    def _tie(self, items: List[dict]) -> None:
        blds = burned_buildings(self.sim)
        by_third: Dict[str, List[Any]] = {"razed": [], "damaged": [], "sound": []}
        for _, b in blds:
            by_third[{"razed": "razed", "damaged": "damaged"}.get(obras.condition_of(b), "sound")].append(b)
        everyone = [b for _, b in blds]
        ties: Dict[int, Tuple[Any, int]] = {}
        for third in ("razed", "damaged", "sound"):
            pool = by_third[third] or everyone
            houses = sorted(it["i"] for it in items if "stage0" in it and _third(it["stage0"]) == third)
            for k, i in enumerate(houses):
                if pool:
                    ties[i] = pool[k % len(pool)]
        count: Dict[int, int] = {}
        seen: Dict[int, int] = {}
        for i in sorted(ties):
            count[id(ties[i])] = count.get(id(ties[i]), 0) + 1
        self.ties = {}
        for i in sorted(ties):
            b = ties[i]
            j = seen.get(id(b), 0)
            seen[id(b)] = j + 1
            self.ties[i] = (b, j, count[id(b)])

    def view(self, placements: List[dict], plan: dict, world: dict, walls: List[list], turn: int) -> dict:
        """What the live view draws at this turn: placements (sprite, stage), the wall's drawn runs, the year."""
        layer = world.get("ashes") or {}
        start = int(layer.get("start_year", 1586))
        year = year_of(turn, start)
        res = ashes_layer.show(placements, plan, world, year, turn=max(1, int(turn)))
        if self.ties is None:
            self._tie(res["items"] if year == start else ashes_layer.show(placements, plan, world, start, turn=1)["items"])

        n = max(1, int(config.MURALLA_STRETCHES))
        wstates = wall_states(self.sim)
        ci = city_wall_index(walls, plan, world)
        city_poly = walls[ci] if ci is not None else None

        out: List[dict] = []
        stages: Dict[str, int] = {}
        for it in res["items"]:
            i = it["i"]
            stage = it["stage"]
            show = it["show"]
            if i in self.ties and show:
                b, j, k = self.ties[i]
                stage = house_stage(b, it.get("stage0", "en_pie"), j, k)
            if it["kind"] == "wall" and it.get("town") == "city" and city_poly is not None:
                o = placements[i]
                s = stretch_at(arc_of(city_poly, (o["c"] + o["w"] / 2.0, o["r"] + o["d"] / 2.0)), n)
                st = wstates.get(s)
                show = st is not None                     # the simulation's wall has no year (E23)
                stage = "en_pie" if st == "built" else "cimientos"
            if not show or stage == "solar":
                continue
            p = dict(placements[i])
            p["sprite"] = it["sprite"]
            if stage != "en_pie":
                p["stage"] = stage
            if it["kind"] == "house":
                stages[stage] = stages.get(stage, 0) + 1
            out.append(p)
        for a in res["added"]:
            gw, gd = a.get("ground", [1, 1])
            p = {"sprite": a["sprite"], "c": int(a["c"]), "r": int(a["r"]), "w": int(gw), "d": int(gd),
                 "added": a.get("name", "")}
            if a.get("stage", "en_pie") != "en_pie":
                p["stage"] = a["stage"]
            for key in ("mirror", "scale"):
                if a.get(key):
                    p["flip" if key == "mirror" else key] = a[key]
            out.append(p)

        # the wall's drawn runs, per polygon, as shares of its line: the city's from the simulation, others by year
        runs: List[List[List[float]]] = []
        for wi in range(len(walls or [])):
            if wi == ci:
                built = sorted(s for s, st in wstates.items() if st == "built")
                runs.append(_merge([[(s - 1) / float(n), s / float(n)] for s in built]))
            else:
                town = "getsemani"
                stood = res["wall"].get(town, "none") not in ("none", "empalizada")
                runs.append([[0.0, 1.0]] if stood else [])

        ground_key = (year, tuple(tuple(tuple(x) for x in r) for r in runs))
        rev = hashlib.sha1(repr((turn if year == start else year, ground_key,
                                 [(p["sprite"], p["c"], p["r"], p.get("stage")) for p in out])).encode()).hexdigest()[:12]
        ground_rev = hashlib.sha1(repr(ground_key).encode()).hexdigest()[:12]
        return {"year": year, "placements": out, "wall_runs": runs, "rev": rev, "ground_rev": ground_rev,
                "city_wall": ci, "stretches": n, "houses": stages,
                "built": sum(1 for st in wstates.values() if st == "built")}

    def tiles(self, grid: List[List[int]], plan: dict, world: dict, walls: List[list], view: dict) -> List[List[int]]:
        """The ground for this view: the layer's year patches, with the city's wall tiles standing only on the
        stretches built (strand and tracks elsewhere, as the layer shows a town without its wall)."""
        w = dict(world)
        layer = dict(w.get("ashes") or {})
        wall = dict(layer.get("wall") or {})
        wall["city"] = {"0": "acabada"}                     # the city's wall tiles are decided here, by stretch
        layer["wall"] = wall
        w["ashes"] = layer
        g = ashes_layer.ground(grid, plan, w, view["year"])
        ci = view.get("city_wall")
        if ci is None:
            return g
        poly = walls[ci]
        places = ashes_layer._Places(plan, layer)
        ox, oy = plan["offset"]
        WALL, GATE = ashes_layer.CODES["WALL"], ashes_layer.CODES["GATE"]
        code = lambda v: ashes_layer.CODES[v] if isinstance(v, str) else int(v)
        gone = {WALL: code(wall.get("gone_as", "BEACH")), GATE: code(wall.get("gate_gone_as", "ROAD"))}
        runs = view["wall_runs"][ci]
        for r, row in enumerate(g):
            for c, t in enumerate(row):
                if t not in gone:
                    continue
                p = (c - ox, r - oy)
                if min(places.towns, key=lambda k: ashes_layer._poly_dist(places.towns[k], p)) != "city":
                    continue
                s = arc_of(poly, (c + 0.5, r + 0.5))
                if not any(a <= s <= b for a, b in runs):
                    row[c] = gone[t]
        return g


def _merge(spans: List[List[float]]) -> List[List[float]]:
    out: List[List[float]] = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1] + 1e-9:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out
