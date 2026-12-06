"""Preview of the 1586 layer (ashes_layer.py) on the real-plan map, drawn in Python for review; the live spectator
view is not touched (wiring the layer into it is a later, gated step).

    python tools/maps/preview_ashes.py 1586 1 docs/shots/map_1586_turn1.png
    python tools/maps/preview_ashes.py 1600 - docs/shots/map_1600.png
    python tools/maps/preview_ashes.py 1586 1 docs/shots/map_1586_turn1_core.png --core

The ground is the plan's tiles (as build_map.view draws them) with the year's patches, seen by the game's camera;
the buildings are plan_lots' placements as the view stands them (anchor and footprint from static/buildings.json),
filtered and staged by the layer.  A stage is baked by tools/art/ashes.py from the approved sprite; where no stage
art exists yet (a burnt shell whose ruin sheet is not published here, the field works of ruinas-2) a plain marker
stands on the footprint: a diamond in a flat colour, with the item's name for the field works.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
sys.path.insert(0, os.path.join(ROOT, "tools", "maps"))

import ashes                      # noqa: E402  (stage art, derived in code)
from c1600.map import ashes_layer as L           # noqa: E402
import build_map                  # noqa: E402
from c1600.map import plan_lots                  # noqa: E402
from c1600.map import real_map                   # noqa: E402

COLOUR = dict(build_map.COLOUR)
COLOUR.update({16: (120, 146, 74), 17: (172, 146, 104), 5: (176, 168, 96), 7: (226, 206, 150)})
SEA = COLOUR[0]
WALL_FRAC = {"cimientos": 0.22, "a_medio_alzar": 0.55}
MARK = {"en_ruinas": ((44, 34, 30), (150, 60, 40)), "works": ((150, 96, 54), (60, 40, 30))}
CORE = (-15, 150, 160, 150)       # plan box for the close view: the 1586 town, the neck and the bridge


def _font(size):
    for name in ("DejaVuSans.ttf", "arial.ttf"):              # a font with Spanish letters, where one is installed
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


class Painter:
    def __init__(self, sprites, hw):
        self.sprites, self.hw, self.hh, self.f = sprites, hw, hw / 2.0, hw / 32.0
        self.cache = {}

    def image(self, sid, stage="en_pie", scale=1.0, flip=False):
        """The sprite at preview size, in its stage, or None when no art exists for that stage."""
        key = (sid, stage, scale, flip)
        if key in self.cache:
            return self.cache[key]
        sp = self.sprites.get(sid)
        out = None
        if sp:
            img = Image.open(os.path.join(ROOT, "static", sp["image"])).convert("RGBA")
            if stage in WALL_FRAC:
                img = ashes.wall_stage(img, WALL_FRAC[stage], sid)
            elif stage == "en_ruinas":
                ruin = next((r for r, of in ashes.RUIN_OF.items() if sid in of and r in self.sprites), None)
                img = Image.open(os.path.join(ROOT, "static", self.sprites[ruin]["image"])).convert("RGBA") if ruin else None
            elif stage != "en_pie":
                img = ashes.stage(img, sid, stage)
            if img is not None:
                w, h = max(1, round(sp["w"] * scale * self.f)), max(1, round(sp["h"] * scale * self.f))
                img = img.resize((w, h), Image.LANCZOS)
                out = img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img
        self.cache[key] = out
        return out


def render(year, turn, out_path, core=False, seed=None):
    m = real_map.load("cartagena_real")
    with open(os.path.join(ROOT, "static", "buildings.json"), encoding="utf-8") as f:
        sprites = json.load(f)["sprites"]
    world = L.load("cartagena_real")
    placements = plan_lots.place(m, world["lots_plan"], sprites)
    res = L.show(placements, m.plan, world, year, turn, seed)
    grid = L.ground(m.grid, m.plan, world, year)
    ox, oy = m.plan["offset"]
    C, R = m.MAP_COLS, m.MAP_ROWS
    hw = 10 if core else 3
    pt = Painter(sprites, hw)
    hh = pt.hh
    if core:
        c0, r0 = CORE[0] + ox, CORE[1] + oy
        c1, r1 = c0 + CORE[2], r0 + CORE[3]
    else:
        c0, r0, c1, r1 = 0, 0, C, R
    top = int(70 * hw)                                       # room above the land for tall buildings and the title
    X0, Y0 = (c0 - r1) * hw, (c0 + r0) * hh - top
    W, H = int((c1 - r0) * hw - X0), int((c1 + r1) * hh - Y0)

    # the ground: one pixel per tile, turned into the camera's diamond
    flat = Image.new("RGB", (C, R))
    flat.putdata([COLOUR.get(t, (255, 0, 255)) for row in grid for t in row])
    a, b = 1 / (2.0 * hw), 1 / (2.0 * hh)
    pic = flat.transform((W, H), Image.AFFINE, (a, b, (X0 / hw + Y0 / hh) / 2.0, -a, b, (Y0 / hh - X0 / hw) / 2.0),
                         resample=Image.NEAREST, fillcolor=SEA).convert("RGBA")
    d = ImageDraw.Draw(pic)
    iso = lambda c, r: ((c - r) * hw - X0, (c + r) * hh - Y0)
    inview = lambda c, r: c0 - 8 <= c <= c1 + 8 and r0 - 8 <= r <= r1 + 8

    def diamond(c, r, w, dd, fill, outline):
        d.polygon([iso(c, r), iso(c + w, r), iso(c + w, r + dd), iso(c, r + dd)], fill=fill, outline=outline)

    # Antonelli's timber line: stakes along the plan's wall line
    for town, st in res["wall"].items():
        if st == "empalizada":
            poly = [(c + ox, r + oy) for c, r in m.plan[town]["wall"]]
            for (pc, pr), (qc, qr) in zip(poly, poly[1:] + poly[:1]):
                n = max(1, int(max(abs(qc - pc), abs(qr - pr)) / 1.5))
                for k in range(n):
                    x, y = iso(pc + (qc - pc) * k / n, pr + (qr - pr) * k / n)
                    d.line([(x, y), (x, y - max(2, 0.9 * hw))], fill=(96, 66, 40), width=max(1, hw // 4))

    # everything standing, back to front
    things = []
    for it, o in zip(res["items"], placements):
        if it["show"] and inview(o["c"], o["r"]):
            things.append(dict(sprite=it["sprite"], stage=it["stage"], c=o["c"], r=o["r"], w=o["w"], d=o["d"],
                               scale=o.get("scale", 1.0), flip=bool(o.get("flip")), label=""))
    for a_ in res["added"]:
        if inview(a_["c"], a_["r"]):
            gw, gd = a_["ground"]
            sp = sprites.get(a_["sprite"])
            w, dd = (sp["footprint"] if sp and gw * gd == 1 else (gw, gd))
            things.append(dict(sprite=a_["sprite"], stage=a_["stage"], c=a_["c"], r=a_["r"], w=w, d=dd, scale=1.0,
                               flip=bool(a_.get("mirror")), label=a_.get("label", ""), name=a_.get("name", ""), added=True))
    things.sort(key=lambda t: (t["c"] + t["w"] - 1) + (t["r"] + t["d"] - 1))
    labels, missing = [], set()
    for t in things:
        sp = sprites.get(t["sprite"])
        img = pt.image(t["sprite"], t["stage"], t["scale"], t["flip"]) if sp else None
        if img is None:                                       # no art for this stage yet: a plain marker
            fill, line = MARK["en_ruinas"] if t["stage"] == "en_ruinas" else MARK["works"]
            diamond(t["c"], t["r"], t["w"], t["d"], fill, line)
            missing.add(t["sprite"] if not sp else "%s@%s" % (t["sprite"], t["stage"]))
        else:
            k = t["scale"]
            ax = (sp["w"] - sp["anchor_x"] if t["flip"] else sp["anchor_x"]) * k * pt.f
            nx, ny = iso(t["c"] + t["w"], t["r"] + t["d"])
            pic.alpha_composite(img, (int(round(nx - ax)), int(round(ny - img.height))))
        if t.get("added") and t["label"]:
            labels.append((iso(t["c"] + t["w"] / 2.0, t["r"] + t["d"] / 2.0), t["label"], t["name"]))

    # names of the field works, then the title and the counts
    small = _font(max(11, int(hw * 1.4)))
    seen = set()
    for (x, y), text, name in labels:
        if name in seen:                                  # one name for a row of pieces
            continue
        seen.add(name)
        tw = d.textlength(text, font=small)
        d.rectangle((x + 4, y - 8, x + 10 + tw, y + small.size), fill=(20, 16, 22))
        d.text((x + 7, y - 7), text, fill=(255, 226, 150), font=small)
    # crop to the land (and what stands on it) with a margin of sea, then a band for the title and the counts
    sea = Image.new("RGBA", pic.size, SEA + (255,))
    from PIL import ImageChops
    box = ImageChops.difference(pic, sea).convert("L").point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0, W, H)
    m_ = 12 * hw
    pic = pic.crop((max(0, box[0] - m_), max(0, box[1] - m_), min(W, box[2] + m_), min(H, box[3] + m_)))
    c = res["counts"]
    big, mid = _font(max(20, int(hw * 3))), _font(max(13, int(hw * 1.7)))
    title = "Cartagena de Indias, %d%s" % (year, (" · turno %d" % turn) if turn else "")
    lines = ["casas en pie de dibujo: %d de %d del plano" % (c["houses"], c["houses_all"]),
             "en pie %d · descuidadas %d · chamuscadas %d · en ruinas %d · solares %d · en obra %d" % tuple(
                 c["stages"][s] for s in ("en_pie", "descuidada", "chamuscada", "en_ruinas", "solar", "en_obra")),
             "muralla: ciudad %s, Getsemani %s · trincheras, restos y pozos añadidos: %d" % (c["wall"]["city"], c["wall"]["getsemani"], c["added"]),
             "rombo oscuro = casa en ruinas (su ruina no está publicada aquí) · rombo pardo = obra sin arte publicado"]
    band = int(big.size * 1.6 + len(lines) * mid.size * 1.35 + 14)
    sheet = Image.new("RGBA", (pic.width, pic.height + band), (20, 16, 22, 255))
    sheet.alpha_composite(pic, (0, band))
    pic, d = sheet, ImageDraw.Draw(sheet)
    d.text((12, 8), title, fill=(242, 193, 78), font=big)
    for i, line in enumerate(lines):
        d.text((12, 8 + big.size * 1.5 + i * mid.size * 1.35), line, fill=(230, 226, 214), font=mid)
    pic.convert("RGB").save(out_path, optimize=True)
    return out_path, c, sorted(missing)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    yr, tn = int(sys.argv[1]), (None if sys.argv[2] == "-" else int(sys.argv[2]))
    path, counts, missing = render(yr, tn, sys.argv[3], core="--core" in sys.argv)
    print(path, json.dumps(counts, ensure_ascii=False))
    print("markers (no art for that stage here):", ", ".join(missing) or "none")
