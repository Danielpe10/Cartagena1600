# -*- coding: utf-8 -*-
"""
c1600/map/plan_lots.py -- houses, institutions and plaza furniture for a plan map (real_map.py)
======================================================================================
The standard map's blocks are small rectangles and spectate._placements() builds them front by front.  A plan
map's blocks are big and cut by slanting walls, so they are built the way a colonial block was: a row of houses
wall to wall along the street the camera looks at, then patios, then further rows behind, to the back of the block.
Every sprite faces the camera's street (+r); nothing is mirrored.

All choices (which sprites in which district, how dense, which landmark gets which sprite) come from the map's
world file, studio/maps/<name>.world.json, key 'lots_plan'.  Coordinates are picture tiles.
"""
from __future__ import annotations

import zlib
from collections import deque
from typing import Dict, List

BEACH = 8                                    # real_map.BEACH


def _h(*parts) -> int:
    return zlib.crc32("|".join(str(p) for p in parts).encode("utf-8"))


def _pick(options, *key):
    total = sum(w for _, w in options)
    n = _h(*key) % total
    for name, w in options:
        if n < w:
            return name
        n -= w
    return options[0][0]


def place(m, cfg: dict, sprites: dict) -> List[dict]:
    C, R, grid = m.MAP_COLS, m.MAP_ROWS, m.grid
    used = [[False] * C for _ in range(R)]
    out: List[dict] = []
    ox, oy = m.plan["offset"]

    def size(name, scale=1.0):
        w, d = sprites[name]["footprint"]
        return max(1, int(round(w * scale))), max(1, int(round(d * scale)))

    def fits(c, r, w, d, code):
        if c < 0 or r < 0 or c + w > C or r + d > R:
            return False
        return all(grid[y][x] == code and not used[y][x] for y in range(r, r + d) for x in range(c, c + w))

    def put(name, c, r, w, d, **extra):
        for y in range(r, r + d):
            for x in range(c, c + w):
                used[y][x] = True
        o = {"sprite": name, "c": c, "r": r, "w": w, "d": d}
        o.update(extra)
        out.append(o)

    def have(options):
        return [(n, w) for n, w in options if n in sprites]

    # 0. a composed square (the Plaza Mayor): its buildings stand exactly where the set puts them, turned to face
    #    it, and the ground under them becomes building ground.  In the isometric view only the sides the camera looks
    #    into (the low-c and low-r sides) can show a front to the square; the 3D view turns an item that says 'face'
    #    (2026-12-23), so the square is ringed on every side.
    ps = cfg.get("plaza_set") or {}
    for it in ps.get("items", []):
        names = str(it["sprite"]).split("|")
        sprite = next((x for x in names if x in sprites), None)
        if not sprite:
            continue
        c, r = it["at"][0] + ox, it["at"][1] + oy
        w, d = it["ground"]                                  # tiles along c and along r, as it stands
        flip = bool(it.get("flip"))
        fw, fd = sprites[sprite]["footprint"]                # as drawn: along c, along r (turned, the two swap)
        scale = round(w / (fd if flip else fw), 3)           # a stand-in is drawn up to the ground it is given
        if it.get("scale"):                                  # ...unless the item says its size (a tree on wider ground)
            scale = float(it["scale"])
        for y in range(r, r + d):
            for x in range(c, c + w):
                if 0 <= x < C and 0 <= y < R:
                    if not it.get("walk"):
                        grid[y][x] = m.BUILDING
                    used[y][x] = True
        o = {"sprite": sprite, "c": c, "r": r, "w": w, "d": d}
        if flip:
            o["flip"] = True
        if abs(scale - 1) > 1e-3:
            o["scale"] = scale
        for k in ("landmark", "walk", "pad", "face", "seat", "stretch"):   # face: the side its front looks to (n, w, e); seat: a house's seat (spectate); stretch: [wide, tall] on a 3D tree
            if it.get(k):
                o[k] = it[k]
        if it.get("centre"):                                 # a tree stands on the middle of its ground, not on its near corner:
            o["w"], o["d"] = w / 2, d / 2                    # the view draws a sprite up from (c + w, r + d); its tiles stay built
            o["centre"] = True                               # the 3D view stands it on (c + w, r + d) too
        out.append(o)
        m0 = int(it.get("margin", 1))                        # keep the houses a step back from it
        for y in range(r - m0, r + d + m0):
            for x in range(c - m0, c + w + m0):
                if 0 <= x < C and 0 <= y < R:
                    used[y][x] = True

    # 1. institutions, each on the block tiles nearest its place on the plan
    places = {}
    for town in ("city", "getsemani"):
        for name, (c, r) in m.plan.get(town, {}).get("landmarks", {}).items():
            places[name] = (c + ox, r + oy)
    places["palace"] = m.PALACE_COORD
    for name, spec in (cfg.get("landmarks") or {}).items():
        sprite = next((x for x in str(spec[0]).split("|") if x in sprites), "")    # "own art|stand-in until it exists"
        scale = float(spec[1]) if len(spec) > 1 and sprite == str(spec[0]).split("|")[0] else 1.0
        if len(spec) > 2:                                    # its own spot on the plan, when the plan's point is not where it should stand
            places[name] = (spec[2][0] + ox, spec[2][1] + oy)
        if name not in places or sprite not in sprites:
            continue
        w, d = size(sprite, scale)
        tc, tr = places[name]
        best = None
        for r in range(tr - 14, tr + 15):
            for c in range(tc - 14, tc + 15):
                if fits(c, r, w, d, m.BUILDING):
                    k = (c + w / 2 - tc) ** 2 + (r + d / 2 - tr) ** 2
                    # an institution fronts a street or a plaza: nothing is built before its door
                    if r + d >= R or any(grid[r + d][x] == m.BUILDING for x in range(c, c + w)):
                        k += 10000
                    if best is None or k < best[0]:
                        best = (k, c, r)
        if best:
            extra = {"scale": scale} if scale != 1.0 else {}
            put(sprite, best[1], best[2], w, d, landmark=name, **extra)
            for y in range(max(0, best[2] - 3), min(R, best[2] + d + 4)):      # room round it: its art is wider than its ground
                for x in range(max(0, best[1] - 3), min(C, best[1] + w + 4)):
                    used[y][x] = True

    # 2. every block: rows of houses from the camera's street to the back
    gap, join = int(cfg.get("row_gap", 2)), float(cfg.get("join", 0.7))
    back_skip = float(cfg.get("back_skip", 0.2))
    zone_opts = {z: have(o) for z, o in (cfg.get("zone_sprites") or {}).items()}
    patio = have(cfg.get("patio") or [])
    patio_share = float(cfg.get("patio_share", 0.0))
    seen = [[False] * C for _ in range(R)]
    for r0 in range(R):
        for c0 in range(C):
            if grid[r0][c0] != m.BUILDING or seen[r0][c0]:
                continue
            tiles, q = [], deque([(c0, r0)])
            seen[r0][c0] = True
            while q:
                c, r = q.popleft()
                tiles.append((c, r))
                for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x, y = c + dc, r + dr
                    if 0 <= x < C and 0 <= y < R and grid[y][x] == m.BUILDING and not seen[y][x]:
                        seen[y][x] = True
                        q.append((x, y))
            cmin, cmax = min(t[0] for t in tiles), max(t[0] for t in tiles)
            rmin, rmax = min(t[1] for t in tiles), max(t[1] for t in tiles)
            opts = zone_opts.get(m.zone_map[tiles[len(tiles) // 2][1]][tiles[len(tiles) // 2][0]]) or zone_opts.get(m.ZONE_INTERIOR) or []
            if not opts:
                continue
            r, row = rmax, 0
            while r >= rmin:
                c, deepest, last = cmin, 0, None
                while c <= cmax:
                    done = False
                    if row == 0 or (_h("skip", c, r) % 100) >= back_skip * 100:
                        for attempt in range(4):
                            name = _pick(opts, c, r, attempt)
                            if name == last:                 # never the same house twice running
                                continue
                            w, d = size(name)
                            if fits(c, r - d + 1, w, d, m.BUILDING):
                                put(name, c, r - d + 1, w, d)
                                deepest, last = max(deepest, d), name
                                c += w + (0 if (_h("join", c, r) % 100) < join * 100 else 1)
                                done = True
                                break
                    if not done:
                        c += 1
                if deepest:
                    r -= deepest + gap
                    row += 1
                else:
                    r -= 1
            if patio:                                        # something growing in the patios
                for c, r in tiles:
                    if not used[r][c] and not (r > 0 and used[r - 1][c]) and (_h("patio", c, r) % 1000) < patio_share * 1000:   # never right before a door
                        name = _pick(patio, "p", c, r)
                        w, d = size(name)
                        if fits(c, r, w, d, m.BUILDING):
                            put(name, c, r, w, d)

    # 3. the plazas: a centrepiece, trees at the corners, stalls on the market
    pz = cfg.get("plazas") or {}
    for town in ("city", "getsemani"):
        for name, (c, r, w, h) in m.plan.get(town, {}).get("plazas", {}).items():
            c, r = c + ox, r + oy
            spec = pz[name] if name in pz else (pz.get("*") or {})        # an empty spec means: nothing added (a composed square)
            centre, tree = spec.get("centre"), spec.get("tree")
            if centre in sprites:
                put(centre, c + w // 2, r + h // 2, 1, 1)
            if tree in sprites:
                tw, td = size(tree)
                for tc, tr in ((c + 1, r + 1), (c + w - 1 - tw, r + 1), (c + 1, r + h - 1 - td), (c + w - 1 - tw, r + h - 1 - td)):
                    if not any(used[y][x] for y in range(tr, tr + td) for x in range(tc, tc + tw)):   # a composed square may hold a stall there
                        put(tree, tc, tr, tw, td)
            stalls = [s for s in spec.get("stalls", []) if s in sprites]
            if stalls:
                for y in range(r + 1, r + h - 1, 3):
                    for x in range(c + 1, c + w - 1, 3):
                        if not used[y][x] and (x, y) != (c + w // 2, r + h // 2) and not any(
                                grid[y + j][x + i] == m.WALL for j in range(0, 8) for i in range(0, 8) if y + j < R and x + i < C) and not any(
                                abs(x - gx - ox) <= 5 and abs(y - gy - oy) <= 5 for gx, gy in m.plan[town].get("gates", {}).values()):
                            put(stalls[_h("stall", x, y) % len(stalls)], x, y, 1, 1)
    _walls(m, cfg.get("wall") or {}, sprites, out)
    ring = cfg.get("ring") or {}                             # the broad walk inside the wall: trees, carts, and a yard by each gate
    if ring:
        dist = [[99] * C for _ in range(R)]
        q = deque((c, r) for r in range(R) for c in range(C) if grid[r][c] == m.WALL)
        for c, r in q:
            dist[r][c] = 0
        while q:
            c, r = q.popleft()
            if dist[r][c] >= 5:
                continue
            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                x, y = c + dc, r + dr
                if 0 <= x < C and 0 <= y < R and dist[y][x] == 99:
                    dist[y][x] = dist[r][c] + 1
                    q.append((x, y))
        trees, yard = have(ring.get("trees") or []), have(ring.get("yard") or [])
        # nothing goes where the wall stands between it and the camera: it would be drawn on top of the wall
        behind = lambda c, r: any(grid[r + j][c + i] == m.WALL for j in range(0, 8) for i in range(0, 8) if r + j < R and c + i < C)
        gate_pts = [(gc + ox, gr + oy) for t in ("city", "getsemani") for gc, gr in m.plan.get(t, {}).get("gates", {}).values()]
        for r in range(R):
            for c in range(C):
                if grid[r][c] != m.STREET or used[r][c] or m.zone_map[r][c] in (m.ZONE_HACIENDAS, m.ZONE_MURALLAS):
                    continue
                if not (2 <= dist[r][c] <= 4) or behind(c, r):
                    continue
                near_gate = min((abs(c - gc) + abs(r - gr) for gc, gr in gate_pts), default=99)
                if dist[r][c] == 3 and trees and near_gate > 8 and (_h("ringtree", c, r) % 100) < ring.get("tree_share", 0.1) * 100:
                    put(_pick(trees, "rt", c, r), c, r, 1, 1)
                elif 2 <= dist[r][c] <= 4 and yard and 6 <= near_gate <= 16 and (_h("yard", c, r) % 100) < ring.get("yard_share", 0.08) * 100:
                    if not any(used[y][x] for y in range(r - 1, r + 2) for x in range(c - 1, c + 2)):
                        put(_pick(yard, "ry", c, r), c, r, 1, 1)
    hb = cfg.get("harbour") or {}                            # piers out from the quay, a ship at each, cargo on the stones
    pier = next((x for x in str(hb.get("pier") or "").split("|") if x in sprites), None)
    crane = hb.get("crane")
    cargo = [x for x in hb.get("cargo", []) if x in sprites]
    taken = set()                                            # quay tiles already holding something: nothing stands in another

    def on_quay(c, r, w, d):
        return all(0 <= x < C and 0 <= y < R and grid[y][x] == m.DOCK and (x, y) not in taken and not used[y][x]
                   for y in range(r, r + d) for x in range(c, c + w))

    def take(c, r, w, d):
        taken.update((x, y) for y in range(r - 1, r + d + 1) for x in range(c - 1, c + w + 1))
    for i, row in enumerate(hb.get("pier_rows", [])):
        r = row + oy
        edge = max((c for c in range(C) if grid[r][c] == m.DOCK), default=None)
        if edge is None or pier not in sprites:
            continue
        fw, fd = sprites[pier]["footprint"]
        flip = fw < fd                                       # the long side runs out into the bay (+c)
        pl, pw = max(fw, fd), min(fw, fd)
        n = int(hb.get("pier_len", 2))
        for k in range(n):
            out.append({"sprite": pier, "flip": flip, "c": edge + 1 + k * pl, "r": r, "w": pl, "d": pw, "walk": True})
        ships = [x for x in hb.get("ships", []) if x in sprites]
        if ships:
            name = ships[i % len(ships)]
            w, d = sprites[name]["footprint"]
            out.append({"sprite": name, "c": edge + 1 + (n * pl - w) // 2 + 1, "r": r + pw + 1, "w": w, "d": d, "ship": True, "walk": True})
        small = [x for x in hb.get("small", []) if x in sprites]
        if small:
            name = small[i % len(small)]
            w, d = sprites[name]["footprint"]
            out.append({"sprite": name, "c": edge + 2, "r": r - 3, "w": w, "d": d, "ship": True, "walk": True})
        if crane in sprites and on_quay(edge, r - 1, 1, 1):
            out.append({"sprite": crane, "c": edge, "r": r - 1, "w": 1, "d": 1})
            take(edge, r - 1, 1, 1)
        shed = hb.get("shed")
        if shed in sprites:                                  # a quay shed along the wall, where the stones are wide enough
            sw, sd = sprites[shed]["footprint"]
            for sr in range(r - 3, r - 7, -1):
                spot = next((sc for sc in range(edge - sw - 1, edge - sw - 5, -1) if on_quay(sc, sr, sw, sd)), None)
                if spot is not None:
                    out.append({"sprite": shed, "c": spot, "r": sr, "w": sw, "d": sd})
                    take(spot, sr, sw, sd)
                    break
        for k, (dc, dr) in enumerate(((-1, 2), (-3, 2), (-2, -2), (-4, -3), (-5, 3), (-4, 0))[:int(hb.get("cargo_spots", 6))]):   # apart, so no pile runs into the next
            if cargo and on_quay(edge + dc, r + dr, 1, 1):
                out.append({"sprite": cargo[_h("cargo", i, k) % len(cargo)], "c": edge + dc, "r": r + dr, "w": 1, "d": 1})
                taken.add((edge + dc, r + dr))
    fs = cfg.get("farmstead") or {}                          # a farmyard on its plot: a house, a barn, trees
    main, side, trees = have(fs.get("main") or []), have(fs.get("side") or []), have(fs.get("trees") or [])
    for i, (c0, r0, pw, ph) in enumerate(getattr(m, "farmsteads", [])):
        if main:
            name = _pick(main, "fm", c0, r0)
            w, d = size(name)
            if fits(c0, r0 + ph - d, w, d, m.GRASS):
                put(name, c0, r0 + ph - d, w, d)
        if side:
            name = _pick(side, "fs", c0, r0)
            w, d = size(name)
            for sc in range(c0 + pw - w, c0 - 1, -1):
                if fits(sc, r0, w, d, m.GRASS):
                    put(name, sc, r0, w, d)
                    break
        for k in range(3):
            if trees:
                tc, tr = c0 + int(_h("ft", i, k) % pw), r0 + int(_h("fr", i, k) % ph)
                if fits(tc, tr, 1, 1, m.GRASS):
                    put(_pick(trees, "fq", tc, tr), tc, tr, 1, 1)
    for o in cfg.get("outside") or []:                       # what stands outside the blocks: the fort, a hamlet
        if o.get("sprite") in sprites:
            w, d = size(o["sprite"], float(o.get("scale", 1.0)))
            c, r = o["at"][0] + ox - w // 2, o["at"][1] + oy - d // 2
            if 0 <= c and 0 <= r and c + w <= C and r + d <= R:
                extra = {"scale": o["scale"]} if o.get("scale") else {}
                if o.get("ship"):                           # a ship lies on water: the nearest spot that is all water
                    wet = lambda cc, rr: 0 <= cc and 0 <= rr and cc + w <= C and rr + d <= R and all(
                        grid[y][x] == m.WATER for y in range(rr - 1, rr + d + 1) for x in range(cc - 1, cc + w + 1)
                        if 0 <= x < C and 0 <= y < R)
                    spot = next(((c + i, r + j) for rad in range(0, 40, 2) for j in range(-rad, rad + 1, 2)
                                 for i in range(-rad, rad + 1, 2) if max(abs(i), abs(j)) == rad and wet(c + i, r + j)), None)
                    if not spot:
                        continue
                    c, r = spot
                    extra.update(ship=True, walk=True)
                if not o.get("ship"):                       # what is built stands on strand, not on water
                    for y in range(max(0, r - 1), min(R, r + d + 1)):
                        for x in range(max(0, c - 1), min(C, c + w + 1)):
                            if grid[y][x] == m.WATER:
                                grid[y][x] = BEACH
                out.append(dict({"sprite": o["sprite"], "c": c, "r": r, "w": w, "d": d}, **extra))
    return out


def _walls(m, wall: dict, sprites: dict, out: List[dict]) -> None:
    """The wall in art.  The sections we have run along the grid, so a slanting stretch of wall is built as a
    saw-tooth of whole sections (as bastioned walls really were), always stepping to the outside of the town.
    Neighbours share a tile, so no slit shows at a joint.  The line passes exactly through every gate, where a
    gatehouse stands in it, turned to the wall; a bastion stands on every corner of the plan, and a section that
    would run into one is slid back to its edge.  Whatever the wall stands on becomes strand, never water."""
    first = lambda v: next((x for x in str(v or "").split("|") if x in sprites), None)
    sec, cor, gate, joint = (first(wall.get(k)) for k in ("section", "corner", "gate", "joint"))
    if not sec:
        return
    run = max(1, int(wall.get("run", 3)))                    # sections in one straight step of a slanting stretch
    joints = []
    drawn = bool(wall.get("drawn"))                          # the curtain wall is drawn by the view along its true line:
    #                                                          only the bastions and gatehouses are art, and nothing is moved
    n = sprites[sec]["footprint"][0]
    k = sprites[cor]["footprint"][0] if cor else 0
    gw, gd = sprites[gate]["footprint"] if gate else (0, 0)
    ox, oy = m.plan["offset"]
    C, R = m.MAP_COLS, m.MAP_ROWS
    made: List[dict] = []
    for town in ("city", "getsemani"):
        t = m.plan.get(town)
        if not t:
            continue
        poly = [(c + ox, r + oy) for c, r in t["wall"]]
        gates = [(c + ox, r + oy) for c, r in t.get("gates", {}).values()] if gate else []
        boxes = [(c + ox - k // 2, r + oy - k // 2) for c, r in t.get("bastions", {}).values()] if cor else []
        mc, mr = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
        for g in gates:                                      # a gate by a corner of the plan: the corner is the gate
            j = min(range(len(poly)), key=lambda i: abs(poly[i][0] - g[0]) + abs(poly[i][1] - g[1]))
            if abs(poly[j][0] - g[0]) + abs(poly[j][1] - g[1]) < 1:     # (the plan gives each gate its own straight stretch)
                poly[j] = g
        placed_gates = {}
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            ec, er = b[0] - a[0], b[1] - a[1]
            L2 = float(ec * ec + er * er)
            on = []                                          # gates along this stretch, in order
            for g in gates:
                tt = ((g[0] - a[0]) * ec + (g[1] - a[1]) * er) / L2
                dist = abs(ec * (g[1] - a[1]) - er * (g[0] - a[0])) / L2 ** 0.5
                if -0.01 <= tt <= 1.01 and dist < 4:
                    on.append((tt, g))
            pts = [a] + [g for _, g in sorted(on) if g not in (a, b)] + [b]
            along = abs(ec) >= abs(er)                       # a gatehouse here stands along this axis
            for g in [g for _, g in on]:
                placed_gates.setdefault(g, along)            # square to the wall's own straight stretch
            for p0, p1 in zip(pts, pts[1:]):
                def trim(p, toward):                         # start or end a leg at the gatehouse's side, not its middle
                    if p not in placed_gates:
                        return p
                    al = placed_gates[p]
                    half0, half1 = gw // 2, gw - gw // 2
                    if al:
                        return (p[0] + (half1 if toward[0] > p[0] else -half0), p[1])
                    return (p[0], p[1] + (half1 if toward[1] > p[1] else -half0))
                s0, s1 = trim(p0, p1), trim(p1, p0)
                ac, ar = s0
                fc, fr = s1[0] - s0[0], s1[1] - s0[1]
                side = lambda c, r: fc * (r - ar) - fr * (c - ac)
                outer = -1 if side(mc, mr) > 0 else 1
                c, r = s0
                guard = 0
                while (c, r) != s1 and guard < 400:
                    guard += 1
                    moves, U = [], run * (n - 1)
                    if c != s1[0]:
                        left = abs(s1[0] - c)
                        moves.append((c + (left if left < U + n else U) * (1 if s1[0] > c else -1), r))
                    if r != s1[1]:
                        left = abs(s1[1] - r)
                        moves.append((c, r + (left if left < U + n else U) * (1 if s1[1] > r else -1)))
                    nc, nr = min(moves, key=lambda p: (side(p[0], p[1]) * outer < 0, abs(side(p[0], p[1]))))
                    along_c = nr == r
                    lo, hi = (min(c, nc), max(c, nc)) if along_c else (min(r, nr), max(r, nr))
                    if hi - lo + 1 >= n and not drawn:       # one straight step: sections end to end, the last lapping back
                        starts = list(range(lo, hi - n + 2, n - 1))
                        if starts[-1] + n - 1 < hi:
                            starts.append(hi - n + 1)
                        for a0 in starts:
                            made.append({"sprite": sec, "flip": not along_c, "c": a0 if along_c else c, "r": r if along_c else a0,
                                         "w": n if along_c else 1, "d": 1 if along_c else n, "wall": True})
                    if (c, r) != s0 and not drawn:
                        joints.append((c, r))                # the wall turns here: a tower covers the two ends
                    c, r = nc, nr
        for bc, br in boxes:                                 # no section runs into a bastion: slide it back to the edge
            for o in made:
                if o["c"] < bc + k and o["c"] + o["w"] > bc and o["r"] < br + k and o["r"] + o["d"] > br:
                    if o["w"] > 1:
                        o["c"] = bc - n + 1 if o["c"] + n / 2 < bc + k / 2 else bc + k - 1
                    else:
                        o["r"] = br - n + 1 if o["r"] + n / 2 < br + k / 2 else br + k - 1
            made.append({"sprite": cor, "flip": False, "c": bc, "r": br, "w": k, "d": k, "wall": True})
        if joint:
            jw = sprites[joint]["footprint"][0]
            for jc, jr in joints:
                if not any(bc - 1 <= jc <= bc + k and br - 1 <= jr <= br + k for bc, br in boxes):
                    made.append({"sprite": joint, "flip": False, "c": jc - (jw - 1) // 2, "r": jr - (jw - 1) // 2, "w": jw, "d": jw, "wall": True})
        joints = []
        gate_names = {(c + ox, r + oy): n for n, (c, r) in t.get("gates", {}).items()}
        for (gc, gr), al in placed_gates.items():
            w, d = (gw, gd) if al else (gd, gw)
            own = first((wall.get("gate_art") or {}).get(gate_names.get((gc, gr)), ""))   # a gate with art of its own
            if own and sprites[own]["footprint"] != sprites[gate]["footprint"]:
                own = None                                   # only a piece of the same size takes the gatehouse's place
            # a tile toward its door, so the doorway stands on the ground in front of the wall, not on its foot
            made.append({"sprite": own or gate, "flip": not al, "c": gc - gw // 2 if al else gc - gd // 2 + 1,
                         "r": gr - gd // 2 + 1 if al else gr - gw // 2, "w": w, "d": d, "walk": True, "wall": True})
    for o in ([] if drawn else made):                        # stone stands on strand, not on water
        for y in range(o["r"] - 1, o["r"] + o["d"] + 1):
            for x in range(o["c"] - 1, o["c"] + o["w"] + 1):
                if 0 <= x < C and 0 <= y < R and m.grid[y][x] == m.WATER:
                    m.grid[y][x] = m.BEACH
    out.extend(made)
