"""Build a map from a plan file (studio/maps/<name>.json) and draw it flat, for checking before any art goes on it.

    python tools/maps/build_map.py cartagena_real            -> studio/maps/cartagena_real.grid.json
                                                                studio/maps/cartagena_real.sketch.png (flat, labelled)
                                                                studio/maps/cartagena_real.view.png   (as the camera sees it)

The plan is polygons and points traced from a historical plan; this turns them into tiles.  Needs Pillow.
Tile codes match city_map.py where they overlap (0 water, 1 street, 2 block, 3 wall, 4 quay, 5 garden, 6 plaza)
and add 8 beach, 9 grass, 10 mangrove, 11 bridge, 12 fort, 13 hill, 14 gate, 15 main street.
"""
import json
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
WATER, STREET, BLOCK, WALL, QUAY, GARDEN, PLAZA, BEACH, GRASS, MANGROVE, BRIDGE, FORT, HILL, GATE, AVENUE = 0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15
COLOUR = {WATER: (47, 147, 166), STREET: (190, 172, 138), BLOCK: (158, 96, 70), WALL: (96, 96, 92), QUAY: (150, 120, 84),
          GARDEN: (112, 150, 72), PLAZA: (226, 206, 150), BEACH: (222, 202, 146), GRASS: (128, 158, 76),
          MANGROVE: (70, 112, 62), BRIDGE: (120, 88, 56), FORT: (70, 70, 68), HILL: (150, 150, 96),
          GATE: (230, 120, 60), AVENUE: (214, 198, 160)}


def crc(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode())


def noise(c, r, k, s=9):
    """Soft noise in -1..1, so coasts are not ruler-straight."""
    x, y = c / s, r / s
    x0, y0 = int(x // 1), int(y // 1)
    fx, fy = x - x0, y - y0
    v = lambda i, j: (crc(k, x0 + i, y0 + j) % 1000) / 500.0 - 1
    return (v(0, 0) * (1 - fx) + v(1, 0) * fx) * (1 - fy) + (v(0, 1) * (1 - fx) + v(1, 1) * fx) * fy


def wobble(mask, amount, salt):
    """Bend the edge of a drawn shape: each tile looks up the shape a few tiles away, by noise."""
    W, H = mask.size
    src, out = mask.load(), Image.new("1", (W, H), 0)
    o = out.load()
    box = mask.getbbox() or (0, 0, 0, 0)                     # only the shape's own neighbourhood: the whole map is slow
    pad = int(amount) + 2
    for r in range(max(0, box[1] - pad), min(H, box[3] + pad)):
        for c in range(max(0, box[0] - pad), min(W, box[2] + pad)):
            x = min(W - 1, max(0, int(round(c + noise(c, r, salt) * amount))))
            y = min(H - 1, max(0, int(round(r + noise(c, r, salt + "y") * amount))))
            o[c, r] = src[x, y]
    return out


def build(plan):
    ox, oy = plan["offset"]
    W, H = plan["size"]
    P = lambda pts: [(c + ox, r + oy) for c, r in pts]
    img = Image.new("L", (W, H), WATER)
    d = ImageDraw.Draw(img)
    # 1. open land, with a beach where it meets the water
    wob = plan.get("coast_wobble", 0)

    def shape(poly, code, salt):
        m = Image.new("1", (W, H), 0)
        ImageDraw.Draw(m).polygon(P(poly), fill=1)
        if wob:
            m = wobble(m, wob, salt)
        img.paste(code, (0, 0), m)
    for i, land in enumerate(plan.get("land", [])):
        shape(land["poly"], GRASS, "land%d" % i)
    for key in ("city", "getsemani"):
        d.line(P(plan[key]["wall"]) + P(plan[key]["wall"][:1]), fill=BEACH, width=9)     # the strand outside the wall
        d.polygon(P(plan[key]["wall"]), fill=STREET)
    for i, poly in enumerate(plan.get("mangrove", [])):
        shape(poly, MANGROVE, "mangrove%d" % i)
    d = ImageDraw.Draw(img)
    px = img.load()
    land_like = (GRASS,)
    rim = [(c, r) for r in range(H) for c in range(W) if px[c, r] in land_like and any(
        0 <= c + i < W and 0 <= r + j < H and px[c + i, r + j] == WATER for i in (-2, 0, 2) for j in (-2, 0, 2))]
    for c, r in rim:
        px[c, r] = BEACH
    # 2. the fort on its hill
    fort = plan.get("fort")
    if fort:
        fc, fr, rad = fort["at"][0] + ox, fort["at"][1] + oy, fort["radius"]
        d.ellipse((fc - rad * 2, fr - rad * 1.6, fc + rad * 2, fr + rad * 1.6), fill=HILL)
        star = [(fc, fr - rad), (fc + rad * 0.45, fr - rad * 0.4), (fc + rad, fr - rad * 0.3), (fc + rad * 0.6, fr + rad * 0.3),
                (fc + rad * 0.8, fr + rad), (fc, fr + rad * 0.55), (fc - rad * 0.8, fr + rad), (fc - rad * 0.6, fr + rad * 0.3),
                (fc - rad, fr - rad * 0.3), (fc - rad * 0.45, fr - rad * 0.4)]
        d.polygon(star, fill=FORT)
    # 3. the two walled towns: streets on a grid with uneven blocks, plazas, gardens, then the wall on top
    for key in ("city", "getsemani"):
        t = plan[key]
        inside = Image.new("1", (W, H), 0)
        ImageDraw.Draw(inside).polygon(P(t["wall"]), fill=1)
        ins = inside.load()
        cs = [c for c, _ in t["wall"]]
        rs = [r for _, r in t["wall"]]
        bw, bh = t["block"]
        sw = t["street"]

        def lines(lo, hi, pitch, salt):                      # street positions: an even grid, each line nudged
            out, v = [], lo + 4 + pitch // 2
            while v < hi - 4:
                out.append(v + crc(key, salt, len(out)) % 5 - 2)
                v += pitch + sw + crc(key, salt, "p", len(out)) % 5 - 2
            return out
        street_c = lines(min(cs), max(cs), bw, "c")
        street_r = lines(min(rs), max(rs), bh, "r")
        for r in range(min(rs), max(rs) + 1):
            for c in range(min(cs), max(cs) + 1):
                x, y = c + ox, r + oy
                if not (0 <= x < W and 0 <= y < H and ins[x, y]):
                    continue
                on_street = any(s <= c < s + sw for s in street_c) or any(s <= r < s + sw for s in street_r)
                # the ring just inside the wall is a street; keep 5 tiles clear of the wall line
                near_wall = not all(0 <= x + i < W and 0 <= y + j < H and ins[x + i, y + j] for i in (-5, 0, 5) for j in (-5, 0, 5))
                px[x, y] = STREET if (on_street or near_wall) else BLOCK
        for (c, r, w, h) in t.get("gardens", []):
            for y in range(r + oy, r + oy + h):
                for x in range(c + ox, c + ox + w):
                    if ins[x, y] and px[x, y] == BLOCK:
                        px[x, y] = GARDEN
        for name, (c, r, w, h) in t.get("plazas", {}).items():
            for y in range(r + oy - 1, r + oy + h + 1):
                for x in range(c + ox - 1, c + ox + w + 1):
                    if ins[x, y]:
                        px[x, y] = PLAZA if (c + ox <= x < c + ox + w and r + oy <= y < r + oy + h) else STREET
        for name, (c0, r0, c1, r1) in t.get("avenues", {}).items():      # the main streets, placed by hand, three tiles wide
            for r in range(min(r0, r1) - 1, max(r0, r1) + 2):
                for c in range(min(c0, c1) - 1, max(c0, c1) + 2):
                    x, y = c + ox, r + oy
                    if 0 <= x < W and 0 <= y < H and ins[x, y] and px[x, y] in (BLOCK, STREET, GARDEN):
                        px[x, y] = AVENUE
        d.line(P(t["wall"]) + P(t["wall"][:1]), fill=WALL, width=3)
        for name, (c, r) in t.get("bastions", {}).items():
            d.regular_polygon((c + ox, r + oy, 5), 5, rotation=crc(name) % 72, fill=WALL)
        for name, (c, r) in t.get("gates", {}).items():
            d.rectangle((c + ox - 2, r + oy - 2, c + ox + 2, r + oy + 2), fill=GATE)
    # 4. bridges and causeways, then quays where a walled town meets the harbour
    for b in plan.get("bridges", []):
        d.line(P([b["from"], b["to"]]), fill=BRIDGE, width=b.get("width", 3))
    px = img.load()
    return img


def sketch(plan, grid, path):
    ox, oy = plan["offset"]
    z = 3
    W, H = grid.size
    out = Image.new("RGB", (W * z + 330, H * z), (24, 20, 26))
    flat = Image.new("RGB", (W, H))
    flat.putdata([COLOUR.get(v, (255, 0, 255)) for v in grid.tobytes()])
    out.paste(flat.resize((W * z, H * z), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(out)
    font = ImageFont.load_default()

    taken = []

    def label(name, c, r, colour=(255, 255, 255), dot=True):
        x, y = (c + ox) * z, (r + oy) * z
        if dot:
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(20, 20, 20), outline=colour)
        tw = d.textlength(name, font=font)
        ly = y                                                   # never over another label: step down, then up
        for step in (0, 16, -16, 32, -32, 48, -48, 64):
            ly = y + step
            if not any(x + 6 < bx1 and x + 10 + tw > bx0 and ly - 7 < by1 and ly + 7 > by0 for bx0, by0, bx1, by1 in taken):
                break
        taken.append((x + 6, ly - 7, x + 10 + tw, ly + 7))
        if ly != y:
            d.line((x, y, x + 6, ly), fill=colour)
        d.rectangle((x + 6, ly - 7, x + 10 + tw, ly + 7), fill=(20, 16, 22))
        d.text((x + 8, ly - 6), name, fill=colour, font=font)
    for key in ("city", "getsemani"):
        t = plan[key]
        for name, (c, r) in t.get("landmarks", {}).items():
            label(name, c, r, (255, 230, 150))
        for name, (c, r, w, h) in t.get("plazas", {}).items():
            label(name, c + w / 2, r + h / 2, (255, 255, 255), dot=False)
        for name, (c, r) in t.get("bastions", {}).items():
            label("B. " + name, c, r, (200, 200, 200))
        for name, (c, r) in t.get("gates", {}).items():
            label("Puerta " + name, c, r, (255, 170, 120))
    for b in plan.get("bridges", []):
        label(b["name"], (b["from"][0] + b["to"][0]) / 2, (b["from"][1] + b["to"][1]) / 2, (255, 200, 150), dot=False)
    for land in plan.get("land", []):
        cx = sum(p[0] for p in land["poly"]) / len(land["poly"])
        cy = sum(p[1] for p in land["poly"]) / len(land["poly"])
        label(land["name"], cx, cy, (210, 240, 190), dot=False)
    if plan.get("fort"):
        label(plan["fort"]["name"], *plan["fort"]["at"], colour=(255, 230, 150))
    for name, (c, r) in plan.get("hamlets", {}).items():
        label(name, c, r, (255, 230, 150))
    for name, (c, r) in plan.get("water", {}).items():
        label(name, c, r, (170, 225, 240), dot=False)
    # legend
    x0, y = W * z + 16, 16
    d.text((x0, y), "CARTAGENA - plano base (borrador)", fill=(242, 193, 78), font=font)
    y += 26
    names = {WATER: "agua", STREET: "calle", AVENUE: "calle principal", BLOCK: "manzana", WALL: "muralla", GATE: "puerta", GARDEN: "huerta",
             PLAZA: "plaza", BEACH: "playa", GRASS: "tierra", MANGROVE: "manglar", BRIDGE: "puente", FORT: "fuerte", HILL: "cerro"}
    for code, name in names.items():
        d.rectangle((x0, y, x0 + 18, y + 12), fill=COLOUR[code], outline=(0, 0, 0))
        d.text((x0 + 26, y), name, fill=(230, 230, 230), font=font)
        y += 20
    y += 14
    for line in ("{} x {} casillas".format(W, H), "", "Orientacion del juego:", "arriba-izq = Mar Caribe", "abajo-izq  = Bocagrande, bahia",
                 "abajo-der  = Getsemani, Manga", "arriba-der = San Diego, laguna", "", "(en este dibujo plano:", " izquierda = mar, abajo = suroeste)"):
        d.text((x0, y), line, fill=(200, 200, 200), font=font)
        y += 16
    out.save(path)


def view(grid, path):
    """The same map as the game's camera sees it (small): c runs down-right, r runs down-left."""
    W, H = grid.size
    k = 2
    out = Image.new("RGB", ((W + H) * k + 20, (W + H) * k // 2 + 20), (39, 121, 140))
    o = out.load()
    g = grid.load()
    for s in range(W + H - 1):
        for c in range(max(0, s - H + 1), min(W - 1, s) + 1):
            r = s - c
            col = COLOUR.get(g[c, r], (255, 0, 255))
            x, y = (c - r + H) * k + 10, (c + r) * k // 2 + 10
            for i in range(k * 2):
                for j in range(k):
                    if 0 <= x + i - k < out.width and 0 <= y + j < out.height:
                        o[x + i - k, y + j] = col
    out.save(path)


def write_grid(name):
    """Build the tiles and write <name>.grid.json only (git-ignored).  real_map.py calls this when the grid is
    missing or older than the plan, so loading a map never rewrites the committed pictures."""
    plan = json.loads((ROOT / "studio" / "maps" / (name + ".json")).read_text(encoding="utf-8"))
    grid = build(plan)
    W, H = grid.size
    (ROOT / "studio" / "maps" / (name + ".grid.json")).write_text(json.dumps(
        {"cols": W, "rows": H, "tiles": list(grid.tobytes()), "about": "Built by tools/maps/build_map.py from {}.json; do not edit by hand.".format(name)}), encoding="utf-8")
    return plan, grid


def main(name):
    plan, grid = write_grid(name)
    W, H = grid.size
    data = list(grid.tobytes())
    sketch(plan, grid, ROOT / "studio" / "maps" / (name + ".sketch.png"))
    view(grid, ROOT / "studio" / "maps" / (name + ".view.png"))
    from collections import Counter
    n = Counter(data)
    print("{} x {} = {} tiles; blocks {}, streets {}, plaza {}, garden {}, water {}".format(
        W, H, W * H, n[BLOCK], n[STREET], n[PLAZA], n[GARDEN], n[WATER]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "cartagena_real")
