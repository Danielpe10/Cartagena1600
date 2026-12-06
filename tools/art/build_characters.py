#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_characters.py -- generate static/characters.png + static/characters.json
==============================================================================
Placeholder walk-cycle sprites for the spectate view, drawn in code so the
game runs with no external art.  Replace the PNG with generated or commissioned
art at any frame size: keep the layout below and update characters.json.

Layout (read by static/spectate.html through characters.json):
    kinds are stacked top to bottom, in the order listed in "kinds"
    each kind is 4 rows   : facing down, left, right, up
    each row is 4 frames  : stand, step A, stand, step B

Run: python build_characters.py
"""

import json
import os

from PIL import Image

FW = FH = 16
FRAMES = 4
DIRS = ("down", "left", "right", "up")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "static")

SKIN_A = (224, 172, 125)
SKIN_B = (156, 104, 70)
SKIN_C = (104, 68, 46)
OUTLINE = (28, 20, 24, 255)

# kind -> look.  hat: "brim" wide hat, "straw", "cap", "tricorn", "bandana", "none"
KINDS = {
    "hacendado":      dict(skin=SKIN_A, tunic=(238, 232, 214), trim=(150, 30, 40),  legs=(60, 44, 36),  hat="brim",    hatc=(52, 40, 34),   hair=(60, 40, 30)),
    "campesino":      dict(skin=SKIN_B, tunic=(214, 198, 160), trim=(120, 98, 60),  legs=(120, 98, 70), hat="straw",   hatc=(222, 190, 96), hair=(40, 28, 22)),
    "artesano":       dict(skin=SKIN_B, tunic=(126, 86, 52),   trim=(196, 160, 110), legs=(70, 60, 60),  hat="cap",     hatc=(150, 60, 44),  hair=(40, 28, 22)),
    "mercader":       dict(skin=SKIN_A, tunic=(44, 84, 150),   trim=(226, 190, 80), legs=(40, 40, 60),  hat="brim",    hatc=(36, 36, 52),   hair=(80, 52, 30)),
    "monopolista":    dict(skin=SKIN_A, tunic=(110, 36, 110),  trim=(240, 206, 90), legs=(36, 30, 44),  hat="tricorn", hatc=(30, 26, 34),   hair=(200, 200, 200)),
    "contrabandista": dict(skin=SKIN_C, tunic=(64, 70, 66),    trim=(170, 40, 40),  legs=(44, 40, 36),  hat="bandana", hatc=(170, 40, 40),  hair=(20, 16, 16)),
    "gobernador":     dict(skin=SKIN_A, tunic=(170, 28, 36),   trim=(246, 214, 96), legs=(240, 236, 224), hat="tricorn", hatc=(24, 24, 30), hair=(230, 230, 230)),
    "vecino":         dict(skin=SKIN_C, tunic=(190, 184, 170), trim=(140, 132, 118), legs=(96, 84, 70), hat="none",    hatc=(0, 0, 0),      hair=(24, 18, 16)),
}


def _px(img, x, y, c):
    if 0 <= x < FW and 0 <= y < FH:
        img.putpixel((x, y), c + (255,) if len(c) == 3 else c)


def _rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            _px(img, x, y, c)


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def draw_frame(look, direction, frame):
    img = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    bob = 1 if frame in (1, 3) else 0
    side = direction in ("left", "right")

    # legs (rows 12-14)
    lx = (6, 8) if side else (5, 9)
    for i, x in enumerate(lx):
        lifted = (frame == 1 and i == 0) or (frame == 3 and i == 1)
        bottom = 13 if lifted else 14
        _rect(img, x, 12, x + 1, bottom, look["legs"])
        _rect(img, x, bottom, x + 1, bottom, _shade(look["legs"], 0.6))   # shoe

    # body (rows 7-11)
    y0 = 7 + bob
    _rect(img, 4, y0, 11, 11, look["tunic"])
    _rect(img, 4, 11, 11, 11, look["trim"])                               # belt / hem
    if direction == "down":
        _rect(img, 7, y0, 8, 10, _shade(look["tunic"], 0.85))             # front fold
    # arms, swinging opposite the legs
    swing = 1 if frame == 1 else (-1 if frame == 3 else 0)
    if side:
        _rect(img, 7 + swing, y0 + 1, 8 + swing, y0 + 3, _shade(look["tunic"], 0.8))
        _px(img, 7 + swing, y0 + 4, look["skin"])
    else:
        _rect(img, 3, y0 + 1, 3, y0 + 3 + (1 if swing > 0 else 0), look["tunic"])
        _rect(img, 12, y0 + 1, 12, y0 + 3 + (1 if swing < 0 else 0), look["tunic"])
        _px(img, 3, y0 + 4, look["skin"])
        _px(img, 12, y0 + 4, look["skin"])

    # head (rows 3-6)
    hy = 3 + bob
    _rect(img, 5, hy, 10, hy + 3, look["skin"])
    if direction == "up":
        _rect(img, 5, hy, 10, hy + 2, look["hair"])
    else:
        _rect(img, 5, hy, 10, hy, look["hair"])
        eye = (30, 22, 26)
        if direction == "down":
            _px(img, 6, hy + 2, eye)
            _px(img, 9, hy + 2, eye)
        elif direction == "left":
            _px(img, 6, hy + 2, eye)
            _rect(img, 9, hy, 10, hy + 2, look["hair"])
        else:
            _px(img, 9, hy + 2, eye)
            _rect(img, 5, hy, 6, hy + 2, look["hair"])

    # hat
    hat, hc = look["hat"], look["hatc"]
    if hat == "brim":
        _rect(img, 3, hy, 12, hy, hc)
        _rect(img, 5, hy - 2, 10, hy - 1, hc)
        _rect(img, 5, hy - 1, 10, hy - 1, look["trim"])
    elif hat == "straw":
        _rect(img, 2, hy, 13, hy, hc)
        _rect(img, 5, hy - 2, 10, hy - 1, _shade(hc, 0.9))
    elif hat == "cap":
        _rect(img, 5, hy - 1, 10, hy, hc)
    elif hat == "tricorn":
        _rect(img, 3, hy, 12, hy, hc)
        _rect(img, 5, hy - 1, 10, hy - 1, hc)
        _px(img, 3, hy - 1, hc)
        _px(img, 12, hy - 1, hc)
        _rect(img, 4, hy, 11, hy, look["trim"])
    elif hat == "bandana":
        _rect(img, 5, hy - 1, 10, hy, hc)
        if direction != "down":
            _px(img, 11 if direction != "right" else 4, hy + 1, hc)

    # 1px outline
    src = img.copy()
    for y in range(FH):
        for x in range(FW):
            if src.getpixel((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < FW and 0 <= ny < FH and src.getpixel((nx, ny))[3]:
                    img.putpixel((x, y), OUTLINE)
                    break
    return img


def main():
    kinds = list(KINDS)
    sheet = Image.new("RGBA", (FW * FRAMES, FH * len(DIRS) * len(kinds)), (0, 0, 0, 0))
    for k, kind in enumerate(kinds):
        for d, direction in enumerate(DIRS):
            for f in range(FRAMES):
                sheet.paste(draw_frame(KINDS[kind], direction, f),
                            (f * FW, (k * len(DIRS) + d) * FH))
    os.makedirs(OUT_DIR, exist_ok=True)
    sheet.save(os.path.join(OUT_DIR, "characters.png"))
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(
        os.path.join(OUT_DIR, "characters_preview.png"))
    with open(os.path.join(OUT_DIR, "characters.json"), "w", encoding="utf-8") as f:
        json.dump({"image": "characters.png", "frame_w": FW, "frame_h": FH, "frames": FRAMES,
                   "directions": list(DIRS), "kinds": kinds,
                   "layout": "kinds stacked vertically; per kind one row per direction; columns are frames"},
                  f, indent=2)
    print("wrote characters.png ({}x{}), characters_preview.png, characters.json".format(*sheet.size))


if __name__ == "__main__":
    main()
