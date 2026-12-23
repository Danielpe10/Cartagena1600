# -*- coding: utf-8 -*-
"""
c1600/map/ashes_view.py -- the 1586 map driven by a running simulation (the live view's side; the simulation never reads it)
================================================================================================================
ashes_layer.show() says what the plan map shows in a year when nothing drives it.  With a simulation that began
with the 1586 start (config.START_1586_THIRDS) the view takes three things from the simulation instead:

  the year     1586 + (turn - 1) // config.TURNS_PER_YEAR (turn 0, before the first turn, is 1586 too).  The
               layer's schedules (which houses stand yet, landmarks not built, field works, Getsemani) read it.
  the houses   every house the map shows standing in 1586 is tied, once, to one of the simulation's buildings of
               the same third (razed with razed, damaged with damaged, sound with sound), by the buildings'
               condition in 1586 as obras.start_1586 keeps it (sim.burned_1586, saved with the world), so a
               world loaded from a save ties the same houses to the same buildings.  A world saved before that
               list existed ties by the buildings' condition when the view first sees it.  The house shows that building's state: razed (en
               ruinas, or a cleared solar), damaged (chamuscada or descuidada), sound (en pie), and while a work
               is open on it, its houses go through the works a few at a time (config.ASHES_WORKS_AT_ONCE): those
               done stand, the crew's are en obra, the rest keep their fire damage until the works reach them, so
               the town shows burnt and rebuilding side by side, never in blocks of eight.  A building that wears after it
               stood sound again (obras.wear) shows descuidada, whatever its 1586 stage was (the Driver remembers which
               buildings it has seen sound; after a load it has seen none until they are sound again).  The layer's placeholder pace (burn.recovery) is not used.
  the wall     Daniel's E31: the view draws what the simulation's wall reports.  The city's wall line (the plan's
               polygon) is cut into config.MURALLA_STRETCHES equal lengths numbered from the polygon's first
               corner; a stretch is drawn when the simulation reports it built.  Its tiles are strand until then
               (the layer's 'gone_as'), and wall art on it (bastions, gatehouses) shows at cimientos while it is
               under works.  Getsemani's wall keeps the layer's years (the simulation builds the city's only).

Field works without their own art yet (STAND_IN): the layer's cask trench, El Boqueron blown up, the burnt galleys
and the rubble are ruinas-2 art, approved but not published in every copy.  Until a copy publishes them the view
draws a stand-in from published art (casks filling the trench's ground over a dug-earth ditch; stone for rubble;
a ruined tower; a scorched hull).  Once the sprite is published it is drawn instead, with no change here.

A stretch of wall under works is a building site on the line: stakes along it and stone at its ends
(config.ASHES_WORKS_STAKE_EVERY, the published 'cerca' and 'piedras_obra').

What a house stands for: the simulation's town has some sixty buildings that burned, the map 460 houses; each
building drives about eight.  The tie is fixed for a run (one Driver per simulation), so the same houses follow
the same building from turn to turn.  Nothing here changes the simulation, its log or its golden run.
"""
from __future__ import annotations

import hashlib
import math
from typing import Any, Dict, List, Optional, Tuple

from c1600.map import ashes_layer
from c1600.sim import config
from c1600.systems import obras

# Unpublished field-work art -> what stands in for it.  "fill": that sprite on every tile of the work's ground;
# "ditch": the ground under it dug (dirt track tiles, on land only); "sprite"/"stage": one sprite in a stage.
STAND_IN = {
    "trinchera_pipas": {"fill": "barriles", "ditch": True},
    "escombros":       {"fill": "piedras_obra"},
    "boqueron_ruina":  {"sprite": "torreon", "stage": "en_ruinas"},
    "galera_quemada":  {"sprite": "patache", "stage": "chamuscada"},
}
_published: Optional[Dict[str, dict]] = None


def published() -> Dict[str, dict]:
    """The sprites this copy has (static/buildings.json), read once."""
    global _published
    if _published is None:
        import json, os
        try:
            with open(os.path.join(__import__("c1600").ROOT, "static", "buildings.json"), encoding="utf-8") as f:
                _published = json.load(f)["sprites"]
        except (OSError, ValueError, KeyError):
            _published = {}
    return _published


def point_at(poly, share: float) -> Tuple[float, float]:
    """The point at a share of the closed polygon's length from its first corner."""
    cum, total = _cum(poly)
    d = (share % 1.0) * total
    for i in range(len(poly)):
        if d <= cum[i + 1] or i == len(poly) - 1:
            a, b = poly[i], poly[(i + 1) % len(poly)]
            L = (cum[i + 1] - cum[i]) or 1e-9
            u = max(0.0, min(1.0, (d - cum[i]) / L))
            return a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])
    return tuple(poly[0])


def _stood_in(a: dict, sprites: Dict[str, dict]) -> List[dict]:
    """A layer 'added' item as placements: its own sprite when published, else its stand-in."""
    gw, gd = a.get("ground", [1, 1])
    c, r = int(a["c"]), int(a["r"])
    base = {"added": a.get("name", "")}
    if a.get("mirror"):
        base["flip"] = True
    sid = a["sprite"]
    si = STAND_IN.get(sid)
    if sid in sprites or not si:
        p = dict(base, sprite=sid, c=c, r=r, w=int(gw), d=int(gd))
        if a.get("stage", "en_pie") != "en_pie":
            p["stage"] = a["stage"]
        if a.get("scale"):
            p["scale"] = a["scale"]
        return [p]
    if "fill" in si and si["fill"] in sprites:
        fw, fd = sprites[si["fill"]]["footprint"]
        return [dict(base, sprite=si["fill"], c=c + i, r=r + j, w=fw, d=fd, stand_in=sid, ditch=bool(si.get("ditch")))
                for j in range(0, max(1, int(gd)), fd) for i in range(0, max(1, int(gw)), fw)]
    if "sprite" in si and si["sprite"] in sprites:
        fw, fd = sprites[si["sprite"]]["footprint"]
        p = dict(base, sprite=si["sprite"], c=c, r=r, w=fw, d=fd, stand_in=sid)
        if si.get("stage"):
            p["stage"] = si["stage"]
        return [p]
    return []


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


def house_stage(b: Any, stage0: str, j: int, k: int, recovered: bool = False) -> str:
    """The stage of house j of the k houses tied to building b.  `recovered`: b has stood sound since the fire, so
    damage now is wear, not the fire's (descuidada, en ruinas), whatever the house's 1586 stage."""
    cond = obras.condition_of(b)
    w = obras.open_work(b)
    if w and cond != "sound":
        turns = max(1, int(w.get("turns") or 1))
        done = 1.0 - max(0, int(w.get("turns_left") or 0)) / float(turns)
        first = int(done * k)                                    # houses before it stand again
        if j < first:
            return "en_pie"
        if j < first + max(1, round(config.ASHES_WORKS_AT_ONCE * k)):
            return "en_obra"                                     # the crew's houses
        if stage0 in RAZED + DAMAGED and not recovered:
            return stage0                                        # the fire's damage, until the works reach it
        return "en_ruinas" if cond == "razed" else "descuidada"
    if cond == "razed":
        return stage0 if stage0 in RAZED and not recovered else "en_ruinas"
    if cond == "damaged":
        return stage0 if stage0 in DAMAGED and not recovered else "descuidada"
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
        self.recovered: set = set()                                       # id() of tied buildings seen sound again,
        #                                   for a world saved without burned_1586 (else kept on the world: _seen_sound)
        self._cache_key = None
        self._cache: Optional[dict] = None
        # turns_left of every open work, by the turn it was read: a site works in a turn when its turns_left fell
        # since the turn before, which happens only when a turn of labour is paid (obras.advance).  last_progress is
        # no sign: a work opens with it set, and taking in materials alone sets it.
        self._left: Dict[int, Dict[int, int]] = {}

    def _tie(self, items: List[dict]) -> None:
        start = getattr(self.sim, "burned_1586", None)           # [(building, condition in 1586)], saved with the world
        if start:
            pairs = [(b, c) for b, c in start]
        else:                                                    # a world saved before the list was kept
            pairs = [(b, obras.condition_of(b)) for _, b in burned_buildings(self.sim)]
        by_third: Dict[str, List[Any]] = {"razed": [], "damaged": [], "sound": []}
        for b, c in pairs:
            by_third[{"razed": "razed", "damaged": "damaged"}.get(c, "sound")].append(b)
        everyone = [b for b, _ in pairs]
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

    def thatch(self, layer: dict) -> Optional[float]:
        """How much of the start's thatch is left (ashes_layer.thatch_left), by the families of middle income and
        up: the town's people times its middle and high shares. Their number at the start is kept on the world
        (sim.ashes_middle0) the first time the view sees it, so a save and load keeps the same start."""
        town = getattr(self.sim, "town", None)
        fr = getattr(town, "strata_fracs", None)
        if town is None or not fr or not (layer.get("housing") or {}):
            return None
        people = float(getattr(town, "population", 0) or 0) * (float(fr.get("middle", 0)) + float(fr.get("high", 0)))
        if getattr(self.sim, "ashes_middle0", None) is None:
            self.sim.ashes_middle0 = people
        return ashes_layer.thatch_left(layer, float(self.sim.ashes_middle0), people)

    def _seen_sound(self, b: Any) -> Tuple[set, Any]:
        """Where 'b has stood sound since the fire' is kept, and b's key there.  On the world (sim.ashes_recovered,
        by b's place in sim.burned_1586) so a save and load keeps it (QA 2026-12-04 re-check, 3); else here, by id()."""
        start = getattr(self.sim, "burned_1586", None)
        if start:
            if getattr(self, "_index_of", None) is None:
                self._index_of = {id(x): n for n, (x, _c) in enumerate(start)}
            n = self._index_of.get(id(b))
            if n is not None:
                seen = getattr(self.sim, "ashes_recovered", None)
                if seen is None:
                    seen = set()
                    self.sim.ashes_recovered = seen
                return seen, n
        return self.recovered, id(b)

    def view(self, placements: List[dict], plan: dict, world: dict, walls: List[list], turn: int) -> dict:
        """What the live view draws at this turn: placements (sprite, stage), the wall's drawn runs, the year."""
        layer = world.get("ashes") or {}
        start = int(layer.get("start_year", 1586))
        year = year_of(turn, start)
        res = ashes_layer.show(placements, plan, world, year, turn=max(1, int(turn)), thatch=self.thatch(layer))
        if self.ties is None:
            self._tie(res["items"] if year == start else ashes_layer.show(placements, plan, world, start, turn=1)["items"])

        n = max(1, int(config.MURALLA_STRETCHES))
        wstates = wall_states(self.sim)
        ci = city_wall_index(walls, plan, world)
        city_poly = walls[ci] if ci is not None else None

        out: List[dict] = []
        stages: Dict[str, int] = {}
        busy: List[List[int]] = []          # the houses en obra whose work went forward this turn (docs/view/FX_PLAN.md stage 2)
        works_book = getattr(getattr(self.sim, "obras", None), "works", None) or []
        self._left[int(turn)] = {int(w["id"]): int(w.get("turns_left") or 0) for w in works_book if "id" in w}
        before = [t for t in self._left if t < int(turn)]
        left_before = self._left[max(before)] if before else {}
        for t in sorted(self._left)[:-3]:                  # keep the last few turns only
            del self._left[t]
        for it in res["items"]:
            i = it["i"]
            stage = it["stage"]
            show = it["show"]
            working = False
            if i in self.ties and show:
                b, j, k = self.ties[i]
                seen, key = self._seen_sound(b)
                if obras.condition_of(b) == "sound" and it.get("stage0", "en_pie") != "en_pie":
                    seen.add(key)
                stage = house_stage(b, it.get("stage0", "en_pie"), j, k, key in seen)
                w = obras.open_work(b)
                working = (stage == "en_obra" and bool(w) and "id" in w and int(w["id"]) in left_before
                           and int(w.get("turns_left") or 0) < left_before[int(w["id"])])
            if it["kind"] == "wall" and it.get("town") == "city" and city_poly is not None:
                o = placements[i]
                s = stretch_at(arc_of(city_poly, (o["c"] + o["w"] / 2.0, o["r"] + o["d"] / 2.0)), n)
                st = wstates.get(s)
                show = st is not None                     # the simulation's wall has no year (E31)
                stage = "en_pie" if st == "built" else "cimientos"
            if not show or stage == "solar":
                continue
            p = dict(placements[i])
            p["sprite"] = it["sprite"]
            if stage != "en_pie":
                p["stage"] = stage
            if it["kind"] == "house":
                stages[stage] = stages.get(stage, 0) + 1
            if working:
                busy.append([int(p["c"]), int(p["r"]), int(p.get("w", 1)), int(p.get("d", 1))])
            out.append(p)
        sprites = published()
        ditch: List[List[int]] = []
        for a in res["added"]:
            for p in _stood_in(a, sprites):
                if p.pop("ditch", False):
                    ditch.append([p["c"], p["r"], p["w"], p["d"]])
                out.append(p)
        # a stretch under works is a building site on the line: stakes along it, stone at its two ends
        if city_poly is not None and "cerca" in sprites:
            total = _cum(city_poly)[1]
            for sn, st in sorted(wstates.items()):
                if st != "works":
                    continue
                s0, s1 = (sn - 1) / float(n), sn / float(n)
                steps = max(1, int((s1 - s0) * total / max(0.5, float(config.ASHES_WORKS_STAKE_EVERY))))
                for k in range(steps + 1):
                    pc, pr = point_at(city_poly, s0 + (s1 - s0) * k / steps)
                    out.append({"sprite": "cerca", "c": int(pc), "r": int(pr), "w": 1, "d": 1, "works": sn, "walk": True})
                if "piedras_obra" in sprites:
                    for sh in (s0, s1):
                        pc, pr = point_at(city_poly, sh)
                        out.append({"sprite": "piedras_obra", "c": int(pc) + 1, "r": int(pr) + 1, "w": 2, "d": 1, "works": sn})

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

        ground_key = (year, tuple(tuple(tuple(x) for x in r) for r in runs), tuple(tuple(x) for x in ditch))
        rev = hashlib.sha1(repr((turn if year == start else year, ground_key,
                                 [(p["sprite"], p["c"], p["r"], p.get("stage")) for p in out])).encode()).hexdigest()[:12]
        ground_rev = hashlib.sha1(repr(ground_key).encode()).hexdigest()[:12]
        return {"year": year, "placements": out, "wall_runs": runs, "rev": rev, "ground_rev": ground_rev,
                "city_wall": ci, "stretches": n, "houses": stages, "ditch": ditch, "busy": busy,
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
        ROAD, WATER = ashes_layer.CODES["ROAD"], ashes_layer.CODES["WATER"]
        for c0, r0, dw, dd in view.get("ditch") or []:          # the trench's ground dug: dirt, on land only
            for r in range(r0, min(len(g), r0 + dd)):
                for c in range(c0, min(len(g[0]), c0 + dw)):
                    if g[r][c] != WATER:
                        g[r][c] = ROAD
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
