"""Act I "Ashes" (1586): damage stages derived in code from the approved sprites.

Studio rule "derive, don't regenerate": every stage here is made from a published sprite
(static/buildings/<id>.png) by masks, tints, crops and code-drawn rubble. No model is asked
for "the same but burnt". Deterministic: the same sprite id and stage give the same pixels.

Stages for a building (STAGES):
    0 en_pie        standing: the approved sprite as it is
    1 descuidada    neglected: faded, grimy, stained, a few roof tiles gone
    2 chamuscada    scorched: soot over doors and windows, a burnt hole in the roof
    3 en_ruinas     burnt shell: roof gone, walls broken off, charred top, rubble at the foot
    4 solar         cleared lot: rubble mound and charred beams only
    "en_obra"       rebuilding: the shell with a hoist (crop of the approved `cabria`)

Stages for the wall (WALL_STAGES), as a fraction of its height: in 1586 the stone wall was
not yet built; it rises over the century as the city pays for it.

    python tools/art/ashes.py preview            # contact sheet -> docs/shots/ashes_stages_v0.png
"""
import os
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPRITES = os.path.join(ROOT, "static", "buildings")

STAGES = ["en_pie", "descuidada", "chamuscada", "en_ruinas", "solar"]
STAGE_ES = {"en_pie": "en pie", "descuidada": "descuidada", "chamuscada": "chamuscada",
            "en_ruinas": "en ruinas", "solar": "solar", "en_obra": "en obra"}
WALL_STAGES = [("trazada", 0.0), ("cimientos", 0.22), ("a medio alzar", 0.55), ("acabada", 1.0)]

SOOT = np.array([28, 22, 20], dtype=np.float32)
INTERIOR = np.array([22, 16, 14], dtype=np.float32)
ASH = np.array([120, 112, 104], dtype=np.float32)


def _rng(sprite_id, stage):
    return np.random.default_rng(zlib.crc32(f"{sprite_id}:{stage}".encode()))


def _noise(h, w, rng, blur):
    """Smooth noise in 0..1, same size as the sprite."""
    n = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8), "L")
    n = np.asarray(n.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float32)
    n -= n.min()
    return n / max(n.max(), 1.0)


def _blur(mask, r):
    m = Image.fromarray(np.clip(mask * 255, 0, 255).astype(np.uint8), "L")
    return np.asarray(m.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255.0


def _masks(a):
    """Roof (terracotta or thatch), openings (dark doors and windows) and solid pixels."""
    r, g, b, al = (a[..., i] for i in range(4))
    solid = al > 128
    tile = (r > 140) & (r - g > 45) & (b < 110) & (g < 130)
    thatch = (r > 170) & (g > 140) & (b < 120) & (r - b > 70)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    roof = solid & (tile | thatch)
    walls = solid & ~roof
    # openings are dark against this house's own walls (a timber wall is not an opening)
    thr = min(60.0, 0.45 * float(np.median(lum[walls]))) if walls.any() else 60.0
    openings = walls & (lum < thr)
    return roof, openings, solid


def _rows(solid):
    ys = np.where(solid.any(axis=1))[0]
    return (int(ys[0]), int(ys[-1])) if len(ys) else (0, solid.shape[0] - 1)


def _mix(rgb, color, k):
    k = np.clip(k, 0, 1)[..., None]
    return rgb * (1 - k) + color * k


def _desat(rgb, k):
    grey = rgb.mean(axis=2, keepdims=True)
    return rgb * (1 - k) + grey * k


def neglected(img, sid):
    a = np.asarray(img, dtype=np.float32).copy()
    rgb, al = a[..., :3], a[..., 3]
    h, w = al.shape
    rng = _rng(sid, 1)
    roof, openings, solid = _masks(a)
    top, bot = _rows(solid)
    yy = (np.arange(h, dtype=np.float32)[:, None] - top) / max(bot - top, 1)

    rgb = _desat(rgb, 0.28) * 0.93
    # damp and grime climbing from the foot of the walls
    rgb = _mix(rgb, np.array([70, 60, 48.0]), np.clip((yy - 0.72) * 1.6, 0, 0.45) * _noise(h, w, rng, 3) * 1.6 * ~roof)
    # rain streaks under the eaves
    streak = np.zeros((h, w), np.float32)
    for x in rng.integers(0, w, size=w // 9):
        streak[:, x] = rng.random() * 0.5
    streak = _blur(streak, 1.2) * (~roof) * (yy > 0.25)
    rgb = _mix(rgb, np.array([60, 52, 44.0]), streak * 1.4)
    # a few roof tiles gone: small dark notches
    holes = (_noise(h, w, rng, 1.5) > 0.83) & roof
    rgb[holes] = rgb[holes] * 0.35 + INTERIOR * 0.65
    a[..., :3] = rgb
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def scorched(img, sid):
    a = np.asarray(neglected(img, sid), dtype=np.float32).copy()
    rgb, al = a[..., :3], a[..., 3]
    h, w = al.shape
    rng = _rng(sid, 2)
    roof, openings, solid = _masks(np.asarray(img, dtype=np.float32))
    top, bot = _rows(solid)

    # soot climbing from every opening: smear the openings upward, fading
    soot = np.zeros((h, w), np.float32)
    src = _blur(openings.astype(np.float32), 1.5)
    reach = int(h * 0.18)
    for k in range(1, reach):
        soot[:-k] = np.maximum(soot[:-k], src[k:] * (1 - k / reach) ** 1.5)
    soot = _blur(soot, 6) * (0.5 + 0.5 * _noise(h, w, rng, 6))
    rgb = _mix(rgb, SOOT, np.clip(soot, 0, 0.55) * solid)
    # the fire took part of the roof: an irregular hole, charred at its edge
    n = _noise(h, w, rng, 9)
    hole = roof & (n > np.quantile(n[roof], 0.55)) if roof.any() else roof
    hole = _blur(hole.astype(np.float32), 1.0) > 0.5
    ring = (_blur(hole.astype(np.float32), 5) > 0.08) & ~hole & solid
    rgb = _mix(rgb, SOOT, ring * 0.75)
    rgb[hole] = INTERIOR
    # charred rafters across the hole
    d = ImageDraw.Draw(rafters := Image.new("L", (w, h), 0))
    for x0 in range(int(rng.integers(0, 14)), w, 22):
        d.line([(x0, top), (x0 + w // 5, top + (bot - top) // 2)], fill=255, width=3)
    rf = (np.asarray(rafters) > 0) & hole
    rgb[rf] = np.array([58, 38, 26.0])
    # the whole house greyed by smoke, more towards the top
    yy = (np.arange(h, dtype=np.float32)[:, None] - top) / max(bot - top, 1)
    rgb = _mix(_desat(rgb, 0.25), SOOT, np.clip(0.35 - yy * 0.3, 0, 0.35) * solid)
    a[..., :3] = rgb
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def _rubble(w, h, rng, base_y, width, height, cx):
    """A mound of broken stone, tile and charred beams, drawn in code."""
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    stones = [(150, 136, 118), (118, 104, 92), (176, 160, 140), (164, 84, 52), (128, 66, 44), (92, 84, 78)]
    for _ in range(int(width * height / 18)):
        u = rng.random() * 2 - 1
        x = cx + u * width / 2
        y = base_y - rng.random() * height * (1 - u * u)
        s = rng.integers(3, 8)
        c = stones[rng.integers(0, len(stones))]
        d.polygon([(x - s, y), (x, y - s * 0.6), (x + s, y), (x, y + s * 0.5)], fill=c + (255,),
                  outline=(50, 42, 38, 255))
    for _ in range(4):
        x = cx + (rng.random() * 2 - 1) * width * 0.35
        y = base_y - rng.random() * height * 0.6
        L = rng.integers(18, 34)
        ang = rng.random() * 0.9 - 0.45
        d.line([(x, y), (x + L, y + L * ang - L * 0.3)], fill=(34, 24, 20, 255), width=4)
    return layer


def ruins(img, sid, keep=None):
    """Burnt shell: roof gone, walls broken off along a ragged line, charred top, rubble."""
    a = np.asarray(scorched(img, sid), dtype=np.float32).copy()
    al = a[..., 3]
    h, w = al.shape
    rng = _rng(sid, 3)
    roof, openings, solid = _masks(np.asarray(img, dtype=np.float32))
    top, bot = _rows(solid)
    # the eave line: the lowest roof pixel of each column, smoothed; walls stand below it
    has = roof.any(axis=0)
    eave = np.where(has, h - 1 - np.argmax(roof[::-1], axis=0), 0).astype(np.float32)
    xs = np.arange(w)
    if has.any():
        eave = np.interp(xs, xs[has], eave[has])
    eave = np.convolve(eave, np.ones(9) / 9, mode="same")
    roof_h = float(np.median([(np.ptp(np.where(roof[:, x])[0]) if roof[:, x].any() else 0) for x in xs[has]] or [h * 0.3]))
    # walls broken off a little below the eaves (keep = share of the wall height left)
    keep = keep if keep is not None else 0.8 + rng.random() * 0.1
    wall_h = max(bot - float(np.median(eave[has])) if has.any() else h * 0.5, 10)
    jag = (_noise(1, w, rng, 2.5)[0] - 0.5) * 12 + np.sin(xs / 5.0) * 2
    cut = eave + wall_h * (1 - keep) + jag
    # what lies just above the broken top is the dark, charred inside of the shell
    inside = cut - roof_h * 0.45
    ys = np.arange(h)[:, None].astype(np.float32)
    shell_in = (ys < cut[None, :]) & (ys >= inside[None, :]) & solid
    gone = ys < inside[None, :]
    a[..., :3][shell_in] = INTERIOR
    al[gone] = 0
    # charred beams across the inside, and a burnt band along the broken top
    d = ImageDraw.Draw(beams := Image.new("L", (w, h), 0))
    for x0 in range(int(rng.integers(4, 20)), w, 26):
        y0 = float(np.interp(x0, xs, inside))
        d.line([(x0, y0), (x0 + 18, y0 + roof_h * 0.4)], fill=255, width=3)
    bm = (np.asarray(beams) > 0) & shell_in
    a[..., :3][bm] = np.array([70, 46, 30.0])
    edge = (ys >= cut[None, :]) & (ys < cut[None, :] + 6) & solid
    a[..., :3] = _mix(a[..., :3], SOOT, edge * 0.8)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    out.alpha_composite(_rubble(w, h, rng, bot - 2, w * 0.8, h * 0.12, w / 2))
    return out


def cleared(img, sid):
    al = np.asarray(img)[..., 3] > 128
    h, w = al.shape
    top, bot = _rows(al)
    rng = _rng(sid, 4)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(_rubble(w, h, rng, bot - 4, w * 0.75, h * 0.18, w / 2))
    out.alpha_composite(_rubble(w, h, rng, bot - 14, w * 0.45, h * 0.12, w * 0.45))
    return out


def rebuilding(img, sid):
    """Only for the offline contact sheet and preview. The live view never shows it: one picture pasted on
    another reads as pasted (Daniel, 2026-12-06), so a works stage is drawn art or nothing (WORKS_OF)."""
    shell = ruins(img, sid, keep=0.8)
    hoist = Image.open(os.path.join(SPRITES, "cabria.png")).convert("RGBA")
    s = shell.height * 0.55 / hoist.height
    hoist = hoist.resize((int(hoist.width * s), int(hoist.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", shell.size, (0, 0, 0, 0))
    out.alpha_composite(shell)
    out.alpha_composite(hoist, (int(shell.width * 0.62), shell.height - hoist.height - 4))
    return out


def stage(img, sid, name):
    return {"en_pie": lambda i, s: i, "descuidada": neglected, "chamuscada": scorched,
            "en_ruinas": ruins, "solar": cleared, "en_obra": rebuilding}[name](img, sid)


def wall_stage(img, frac, sid="muralla_alta"):
    """The wall cut to a fraction of its height along a ragged course, with stone at its foot."""
    if frac >= 1.0:
        return img
    a = np.asarray(img, dtype=np.float32).copy()
    al = a[..., 3]
    h, w = al.shape
    solid = al > 128
    rng = _rng(sid, int(frac * 100))
    cut = np.zeros(w, dtype=np.int32)
    jag = (_noise(1, w, rng, 2)[0] - 0.5) * 10
    for x in range(w):
        col = np.where(solid[:, x])[0]
        if len(col):
            # the wall's foot runs on the diagonal: measure the height from each column's own bottom
            span = (col[-1] - col[0])
            cut[x] = int(col[-1] - span * max(frac, 0.04) + jag[x]) if frac > 0 else col[-1] - 3
    ys = np.arange(h)[:, None]
    al[ys < cut[None, :]] = 0
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    if frac == 0:   # traced only: a trench line and stakes
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(out)
        cols = np.where(solid.any(axis=0))[0]
        for x in range(int(cols[0]), int(cols[-1]), 10):
            col = np.where(solid[:, x])[0]
            y = int(col[-1]) - 4
            d.line([(x, y), (x + 1, y - 16)], fill=(92, 64, 40, 255), width=3)
        return out
    stones = Image.open(os.path.join(SPRITES, "piedras_obra.png")).convert("RGBA")
    out.alpha_composite(stones, (int(w * 0.55), h - stones.height - 6))
    return out


def preview(out_path):
    houses = ["casa_alta", "casa_balcon", "casa_baja", "bohio", "taberna", "bodega"]
    cols = STAGES + ["en_obra"]
    cell_w, cell_h = 340, 330
    sheet = Image.new("RGBA", (cell_w * len(cols), cell_h * (len(houses) + 1) + 40), (74, 88, 70, 255))
    d = ImageDraw.Draw(sheet)
    for j, name in enumerate(cols):
        d.text((j * cell_w + 12, 10), STAGE_ES[name], fill=(240, 236, 220, 255))
    for i, sid in enumerate(houses):
        img = Image.open(os.path.join(SPRITES, sid + ".png")).convert("RGBA")
        for j, name in enumerate(cols):
            s = stage(img, sid, name)
            x = j * cell_w + (cell_w - s.width) // 2
            y = 40 + i * cell_h + (cell_h - s.height)
            sheet.alpha_composite(s, (x, y))
    wall = Image.open(os.path.join(SPRITES, "muralla_alta.png")).convert("RGBA")
    y0 = 40 + len(houses) * cell_h
    for j, (label, frac) in enumerate(WALL_STAGES):
        s = wall_stage(wall, frac)
        sheet.alpha_composite(s, (j * cell_w * 7 // 4 + 20, y0 + cell_h - s.height))
        d.text((j * cell_w * 7 // 4 + 20, y0 + 4), "muralla: " + label, fill=(240, 236, 220, 255))
    sheet.convert("RGB").save(out_path)
    return out_path


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "docs", "shots", "ashes_stages_v0.png")
        print(preview(out))
    else:
        print(__doc__)


# Which approved scorched house stands in for each standing sprite (chamuscadas-1, approved 2026-12-06): the same
# families as the shells of ruinas-1. Until a copy publishes them the scorched stage is made in code (scorched).
SCORCHED_OF = {
    "chamuscada_casa_alta": ["casa_alta", "casa_balcon", "casa_esquina", "casona", "casa_tienda", "meson", "posada",
                             "escritorio", "botica", "hospital"],
    "chamuscada_casa_baja": ["casa_baja", "taller", "panaderia", "sastreria", "confiteria", "destileria", "ahumadero",
                             "matadero"],
    "chamuscada_bohio": ["bohio", "bohio_largo", "choza", "choza_larga", "choza_monte", "rancho", "pesquera"],
    "chamuscada_bodega": ["taberna", "bodega_grande", "aduana", "aduana_real", "mercado"],
}

# Which drawn works stage stands in for each standing sprite: the building being rebuilt, its scaffolding part of
# the drawing (obras-2 approved 2026-12-06; obras-3 ordered the same day). The same families as the shells of ruinas-1.
WORKS_OF = {
    # obras-1's catedral_obra is published and not used: too small, too plain, too far built (Daniel, 2026-12-06)
    # catedral-1 (2026-12-07): the church was roofed in 1585 and shot open in 1586, so its works are a repair.
    # Used once the sheet is published; obras-3's catedral_en_obra (a site a third up) contradicts the source.
    "catedral_reparo": ["catedral_sin_torre", "catedral_mayor", "catedral"],
    "obra_iglesia": ["iglesia_santo_domingo", "iglesia_san_francisco", "iglesia_trinidad", "convento",
                     "convento_huerta", "hospital_lazaro"],
    "obra_portales": ["palacio_gobernador", "casa_gobierno", "cabildo", "cabildo_mayor", "portales_a", "portales_b"],
    "obra_madera": ["bodega", "granero", "aserradero", "astillero", "tinglado"],
    "obra_casa_alta": ["casa_alta", "casa_balcon", "casa_esquina", "casona", "casa_tienda", "meson", "posada",
                       "escritorio", "botica", "casa_moneda", "cuartel", "hospital", "palacio"],
    "obra_casa_baja": ["casa_baja", "taller", "panaderia", "sastreria", "confiteria", "destileria", "ahumadero",
                       "saladero", "tinas", "secadero", "matadero", "fundicion"],
    "obra_bohio": ["bohio", "bohio_largo", "choza", "choza_larga", "choza_monte", "rancho", "pesquera"],
    "obra_bodega": ["taberna", "bodega_grande", "aduana", "aduana_real", "mercado"],
}

# Which approved ruin stands in for each standing sprite (ruinas-1, approved 2026-12-03).
# A sprite missing here has no ruin yet: see docs/view/ART_ACT1_ASHES.md §3a.
RUIN_OF = {
    "ruina_casa_alta": ["casa_alta", "casa_balcon", "casa_esquina", "casona", "casa_tienda", "meson", "posada",
                        "escritorio", "botica", "casa_moneda", "cuartel", "hospital", "palacio"],
    "ruina_casa_baja": ["casa_baja", "taller", "panaderia", "sastreria", "confiteria", "destileria", "ahumadero",
                        "saladero", "tinas", "secadero", "matadero", "fundicion"],
    "ruina_bohio": ["bohio", "bohio_largo", "choza", "choza_larga", "choza_monte", "rancho", "pesquera"],
    "ruina_bodega": ["taberna", "bodega_grande", "aduana", "aduana_real", "mercado"],
    # ruinas-3 (approved 2026-12-03)
    "ruina_madera": ["bodega", "granero", "aserradero", "astillero", "tinglado"],
    # catedral-1: the church as Drake's guns left it in 1586, one side shot open (LORE_1586.md §3, §12)
    "catedral_herida": ["catedral_sin_torre", "catedral_mayor", "catedral"],
    "ruina_iglesia": ["iglesia_santo_domingo", "iglesia_san_francisco", "iglesia_trinidad", "convento",
                      "convento_huerta", "hospital_lazaro"],
    "ruina_portales": ["palacio_gobernador", "casa_gobierno", "cabildo", "cabildo_mayor", "portales_a", "portales_b"],
    # ruinas-4 (approved 2026-12-06)
    "ruina_tahona": ["molino"],
    "ruina_trapiche": ["trapiche"],
}

# Built after 1586: not shown until their year. The dates are data now (Daniel's D10, 2026-12-04, checked in
# docs/view/MAP_1586.md section 3): studio/maps/cartagena_real.ashes.json -> not_before.sprites. Dates for one place
# rather than a sprite (Santa Clara and San Diego share convento_huerta) are in not_before.places there.
def _not_before():
    import json
    with open(os.path.join(ROOT, "studio", "maps", "cartagena_real.ashes.json"), encoding="utf-8") as f:
        return dict(json.load(f)["not_before"]["sprites"])


NOT_BEFORE = _not_before()
