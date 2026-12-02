# -*- coding: utf-8 -*-
"""
plan_lots.py -- houses, institutions and plaza furniture for a plan map (real_map.py)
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
            for y in range(max(0, best[2] - 2), min(R, best[2] + d + 3)):      # room round it: its art is wider than its ground
                for x in range(max(0, best[1] - 2), min(C, best[1] + w + 3)):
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
            spec = pz.get(name) or pz.get("*") or {}
            centre, tree = spec.get("centre"), spec.get("tree")
            if centre in sprites:
                put(centre, c + w // 2, r + h // 2, 1, 1)
            if tree in sprites:
                tw, td = size(tree)
                for tc, tr in ((c + 1, r + 1), (c + w - 1 - tw, r + 1), (c + 1, r + h - 1 - td), (c + w - 1 - tw, r + h - 1 - td)):
                    put(tree, tc, tr, tw, td)
            stalls = [s for s in spec.get("stalls", []) if s in sprites]
            if stalls:
                for y in range(r + 1, r + h - 1, 3):
                    for x in range(c + 1, c + w - 1, 3):
                        if not used[y][x] and (x, y) != (c + w // 2, r + h // 2):
                            put(stalls[_h("stall", x, y) % len(stalls)], x, y, 1, 1)
    _walls(m, cfg.get("wall") or {}, sprites, out)
    hb = cfg.get("harbour") or {}                            # piers out from the quay, a ship at each, cargo on the stones
    pier, crane = hb.get("pier"), hb.get("crane")
    cargo = [x for x in hb.get("cargo", []) if x in sprites]
    for i, row in enumerate(hb.get("pier_rows", [])):
        r = row + oy
        edge = max((c for c in range(C) if grid[r][c] == m.DOCK), default=None)
        if edge is None or pier not in sprites:
            continue
        pl = sprites[pier]["footprint"][1]
        n = int(hb.get("pier_len", 2))
        for k in range(n):
            out.append({"sprite": pier, "flip": True, "c": edge + 1 + k * pl, "r": r, "w": pl, "d": 1, "walk": True})
        ships = [x for x in hb.get("ships", []) if x in sprites]
        if ships:
            name = ships[i % len(ships)]
            w, d = sprites[name]["footprint"]
            out.append({"sprite": name, "c": edge + 2, "r": r + 2, "w": w, "d": d, "ship": True, "walk": True})
        small = [x for x in hb.get("small", []) if x in sprites]
        if small:
            name = small[i % len(small)]
            w, d = sprites[name]["footprint"]
            out.append({"sprite": name, "c": edge + 2, "r": r - 3, "w": w, "d": d, "ship": True, "walk": True})
        if crane in sprites:
            out.append({"sprite": crane, "c": edge, "r": r - 1, "w": 1, "d": 1})
        for k, (dc, dr) in enumerate(((-1, 1), (-2, 1), (-1, 2), (-3, -2), (-2, -3), (-4, 3))):
            if cargo and grid[r + dr][edge + dc] == m.DOCK:
                out.append({"sprite": cargo[_h("cargo", i, k) % len(cargo)], "c": edge + dc, "r": r + dr, "w": 1, "d": 1})
    for o in cfg.get("outside") or []:                       # what stands outside the blocks: the fort, a hamlet
        if o.get("sprite") in sprites:
            w, d = size(o["sprite"], float(o.get("scale", 1.0)))
            c, r = o["at"][0] + ox - w // 2, o["at"][1] + oy - d // 2
            if 0 <= c and 0 <= r and c + w <= C and r + d <= R:
                extra = {"scale": o["scale"]} if o.get("scale") else {}
                if o.get("ship"):
                    extra.update(ship=True, walk=True)
                out.append(dict({"sprite": o["sprite"], "c": c, "r": r, "w": w, "d": d}, **extra))
    return out


def _walls(m, wall: dict, sprites: dict, out: List[dict]) -> None:
    """The wall in art.  The sections we have run along the grid, so a slanting stretch of wall is built as a
    saw-tooth of whole sections (as bastioned walls really were), always stepping to the outside of the town;
    a bastion stands on every corner of the plan and a gatehouse on every gate."""
    sec, cor, gate = (wall.get(k) if wall.get(k) in sprites else None for k in ("section", "corner", "gate"))
    if not sec:
        return
    n = sprites[sec]["footprint"][0]
    ox, oy = m.plan["offset"]
    for town in ("city", "getsemani"):
        t = m.plan.get(town)
        if not t:
            continue
        poly = [(c + ox, r + oy) for c, r in t["wall"]]
        gates = [(c + ox, r + oy) for c, r in t.get("gates", {}).values()]
        mc, mr = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            ac, ar = a
            ec, er = b[0] - a[0], b[1] - a[1]
            side = lambda c, r: ec * (r - ar) - er * (c - ac)          # which side of this stretch a point is on
            outer = -1 if side(mc, mr) > 0 else 1
            c, r = a
            while (c, r) != b:
                moves = []
                if c != b[0]:
                    step = min(n, abs(b[0] - c)) * (1 if b[0] > c else -1)
                    moves.append((c + step, r))
                if r != b[1]:
                    step = min(n, abs(b[1] - r)) * (1 if b[1] > r else -1)
                    moves.append((c, r + step))
                # stay on the outer side of the line, as near it as may be
                nc, nr = min(moves, key=lambda p: (side(p[0], p[1]) * outer < 0, abs(side(p[0], p[1]))))
                along_c = nr == r
                lo = min(c, nc) if along_c else min(r, nr)
                hi = max(c, nc) if along_c else max(r, nr)
                if hi - lo < n:                                        # a short last step: a whole section, lapping back
                    lo = hi - n if (nc > c or nr > r) else lo
                pc, pr = (lo, r) if along_c else (c, lo)
                w, d = (n, 1) if along_c else (1, n)
                near_gate = any(pc - 3 <= gc <= pc + w + 2 and pr - 3 <= gr <= pr + d + 2 for gc, gr in gates)
                if not near_gate:
                    out.append({"sprite": sec, "flip": not along_c, "c": pc, "r": pr, "w": w, "d": d, "wall": True})
                c, r = nc, nr
        if cor:
            k = sprites[cor]["footprint"][0]
            for name, (c, r) in t.get("bastions", {}).items():
                out.append({"sprite": cor, "flip": False, "c": c + ox - k // 2, "r": r + oy - k // 2, "w": k, "d": k, "wall": True})
        if gate:
            gw, gd = sprites[gate]["footprint"]
            for gc, gr in gates:
                out.append({"sprite": gate, "flip": False, "c": gc - gw // 2, "r": gr - gd // 2, "w": gw, "d": gd, "walk": True, "wall": True})
