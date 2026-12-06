#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_tileset.py — Generate static/tileset.png for Cartagena 1600
==================================================================
Creates a 80×64 pixel PNG (5 cols × 4 rows, each tile 16×16 px).

Layout:
  Row 0 — base terrain:  water, street, field, plaza, dock
  Row 1 — structures:    wall, bld_colonial, bld_hacienda, bld_warehouse, bld_hut
  Row 2 — special:       market, bld_civic, water_dark, dock_edge, wall_corner
  Row 3 — agents:        governor, merchant, farmer, artisan, bodega_keeper

Run: python3 build_tileset.py
Output: static/tileset.png
"""

import os
from PIL import Image, ImageDraw

TS   = 16           # tile size in pixels
COLS = 5
ROWS = 4
OUT  = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "static", "tileset.png")

# ── Palette ─────────────────────────────────────────────────────────────────
C = {
    # terrain
    "water_deep":   (18,  56, 110),
    "water_mid":    (28,  82, 152),
    "water_light":  (45, 118, 188),
    "water_dark1":  (10,  36,  80),
    "water_dark2":  (15,  50, 100),

    "cobble_base":  (108, 100,  88),
    "cobble_dark":  ( 78,  72,  62),
    "cobble_light": (138, 130, 115),

    "field_base":   ( 68, 110,  44),
    "field_dark":   ( 48,  82,  28),
    "field_soil":   ( 90,  65,  38),
    "field_soil2":  (110,  80,  45),

    "plaza_base":   (188, 168, 128),
    "plaza_dark":   (148, 130,  95),
    "plaza_stone":  (168, 150, 110),

    "dock_plank":   (138,  96,  54),
    "dock_dark":    (100,  68,  35),
    "dock_light":   (160, 118,  70),

    # structures
    "wall_gray":    ( 88,  80,  72),
    "wall_dark":    ( 62,  55,  48),
    "wall_light":   (118, 108,  96),

    "colonial_wall":   (238, 222, 190),
    "colonial_roof":   (188,  72,  42),
    "colonial_roof2":  (158,  52,  22),
    "colonial_win":    ( 62,  92, 145),
    "colonial_door":   (100,  68,  35),

    "hacienda_wall":   (210, 190, 145),
    "hacienda_roof":   ( 78, 105,  48),
    "hacienda_ground": ( 88, 130,  55),

    "warehouse_wall":  (148, 130, 110),
    "warehouse_roof":  ( 65,  58,  50),
    "warehouse_door":  ( 45,  38,  30),

    "hut_wall":    (155, 118,  75),
    "hut_roof":    ( 82,  62,  38),
    "hut_dark":    ( 58,  42,  22),

    "market_base":    (188, 168, 128),
    "market_canopy1": (198,  58,  42),
    "market_canopy2": (238, 185,  50),
    "market_pole":    (125,  90,  50),

    "civic_wall":   (235, 228, 210),
    "civic_roof":   ( 75,  85, 105),
    "civic_dome":   (185, 168, 130),
    "civic_win":    ( 85, 120, 175),

    "bastion_base":  ( 95,  88,  75),
    "bastion_dark":  ( 65,  60,  50),
    "bastion_light": (128, 118, 100),

    # agents (top-down dot sprites)
    "gov_gold":     (255, 214,   0),
    "gov_dark":     (180, 140,   0),
    "gov_crown":    (255, 160,  20),
    "merchant_blue":(  40,  80, 200),
    "merchant_dark":(  20,  50, 140),
    "farmer_green": ( 60, 140,  50),
    "farmer_dark":  ( 35,  90,  30),
    "artisan_brn":  (160,  90,  40),
    "artisan_dark": (110,  60,  20),
    "bodega_org":   (210, 110,  30),
    "bodega_dark":  (150,  75,  15),
    "agent_outline":( 20,  20,  20),
    "transparent":  (  0,   0,   0,   0),
}

def px(img, draw, tile_x, tile_y, col, row, color):
    """Draw a single pixel at (col, row) within tile at (tile_x, tile_y)."""
    x = tile_x * TS + col
    y = tile_y * TS + row
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color + (255,) if len(color) == 3 else color)

def fill_tile(img, tx, ty, color):
    x0, y0 = tx * TS, ty * TS
    rgba = color if len(color) == 4 else color + (255,)
    for y in range(y0, y0 + TS):
        for x in range(x0, x0 + TS):
            img.putpixel((x, y), rgba)

def draw_rect(img, tx, ty, c0, r0, c1, r1, color):
    """Draw a filled rect within a tile (col/row offsets within tile)."""
    x0 = tx * TS + c0
    y0 = ty * TS + r0
    x1 = tx * TS + c1
    y1 = ty * TS + r1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < img.width and 0 <= y < img.height:
                img.putpixel((x, y), color + (255,))


# ─── Tile drawing functions ──────────────────────────────────────────────────

def tile_water(img, tx, ty):
    """Deep Caribbean water with wave shimmer."""
    fill_tile(img, tx, ty, C["water_deep"])
    # Horizontal wave lines
    for r in [3, 7, 11]:
        for c in range(0, 16, 2):
            px(img, None, tx, ty, c,     r,   C["water_mid"])
            px(img, None, tx, ty, c + 1, r,   C["water_deep"])
    # Sparkle dots
    for (c, r) in [(2, 1), (10, 5), (5, 9), (13, 13), (7, 2), (1, 14)]:
        px(img, None, tx, ty, c, r, C["water_light"])

def tile_water_dark(img, tx, ty):
    """Deeper open-ocean water."""
    fill_tile(img, tx, ty, C["water_dark1"])
    for r in [4, 9, 14]:
        for c in range(1, 16, 3):
            px(img, None, tx, ty, c, r, C["water_dark2"])
    for (c, r) in [(3, 2), (11, 6), (6, 11), (14, 1)]:
        px(img, None, tx, ty, c, r, C["water_mid"])

def tile_street(img, tx, ty):
    """Cobblestone street — irregular stone pattern."""
    fill_tile(img, tx, ty, C["cobble_base"])
    # Stone grid lines
    for c in [0, 5, 10, 15]:
        for r in range(16):
            px(img, None, tx, ty, c, r, C["cobble_dark"])
    for r in [0, 4, 8, 12]:
        for c in range(16):
            px(img, None, tx, ty, c, r, C["cobble_dark"])
    # Highlight edges on stones
    for (c, r) in [(1,1),(6,1),(11,1),(1,5),(6,5),(11,5),(1,9),(6,9),(11,9),(1,13),(6,13),(11,13)]:
        px(img, None, tx, ty, c, r, C["cobble_light"])

def tile_field(img, tx, ty):
    """Tilled field — alternating soil and grass rows."""
    fill_tile(img, tx, ty, C["field_base"])
    for r in range(0, 16, 3):
        for c in range(16):
            px(img, None, tx, ty, c, r, C["field_soil"])
            if r + 1 < 16:
                px(img, None, tx, ty, c, r + 1, C["field_soil2"])
    # Occasional grass tufts
    for (c, r) in [(2, 2), (8, 5), (12, 2), (4, 8), (14, 8), (6, 14)]:
        px(img, None, tx, ty, c, r, C["field_dark"])

def tile_plaza(img, tx, ty):
    """Stone plaza — large pavers with joint lines."""
    fill_tile(img, tx, ty, C["plaza_base"])
    for c in [0, 7, 15]:
        for r in range(16):
            px(img, None, tx, ty, c, r, C["plaza_dark"])
    for r in [0, 7, 15]:
        for c in range(16):
            px(img, None, tx, ty, c, r, C["plaza_dark"])
    # Paver highlight
    for (c, r) in [(1,1),(8,1),(1,8),(8,8)]:
        draw_rect(img, tx, ty, c, r, c+4, r+4, C["plaza_stone"])

def tile_dock(img, tx, ty):
    """Wooden dock planks running east-west."""
    fill_tile(img, tx, ty, C["dock_plank"])
    # Plank lines (horizontal)
    for r in [0, 3, 6, 9, 12, 15]:
        for c in range(16):
            px(img, None, tx, ty, c, r, C["dock_dark"])
    # Plank grain (lighter)
    for r in [1, 4, 7, 10, 13]:
        for c in range(0, 16, 4):
            px(img, None, tx, ty, c, r, C["dock_light"])
    # Nail dots
    for (c, r) in [(2, 2), (14, 2), (2, 11), (14, 11), (8, 5), (8, 14)]:
        px(img, None, tx, ty, c, r, C["dock_dark"])

def tile_dock_edge(img, tx, ty):
    """Dock edge with water visible below."""
    # Top half = dock planks
    fill_tile(img, tx, ty, C["dock_plank"])
    for r in [0, 3, 6]:
        for c in range(16):
            px(img, None, tx, ty, c, r, C["dock_dark"])
    # Bottom half = water
    for r in range(8, 16):
        for c in range(16):
            color = C["water_mid"] if (r + c) % 3 == 0 else C["water_deep"]
            px(img, None, tx, ty, c, r, color)
    # Edge plank
    for c in range(16):
        px(img, None, tx, ty, c, 8, C["dock_dark"])

def tile_wall(img, tx, ty):
    """Stone defensive wall — top-down view."""
    fill_tile(img, tx, ty, C["wall_gray"])
    # Stone block joints
    for r in [0, 4, 8, 12, 15]:
        for c in range(16):
            px(img, None, tx, ty, c, r, C["wall_dark"])
    # Offset horizontal seams
    for r in [2, 6, 10, 14]:
        for c in range(0, 16, 5):
            px(img, None, tx, ty, c, r, C["wall_dark"])
    # Highlights
    for r in [1, 5, 9, 13]:
        for c in [1, 5, 10]:
            px(img, None, tx, ty, c, r, C["wall_light"])

def tile_wall_corner(img, tx, ty):
    """Bastion corner — slightly raised top-down tower."""
    fill_tile(img, tx, ty, C["bastion_base"])
    # Outer ring
    for c in range(16):
        px(img, None, tx, ty, c, 0,  C["bastion_dark"])
        px(img, None, tx, ty, c, 15, C["bastion_dark"])
    for r in range(16):
        px(img, None, tx, ty, 0,  r, C["bastion_dark"])
        px(img, None, tx, ty, 15, r, C["bastion_dark"])
    # Inner highlights
    draw_rect(img, tx, ty, 3, 3, 12, 12, C["bastion_light"])
    draw_rect(img, tx, ty, 5, 5, 10, 10, C["bastion_base"])
    # Cross-hair detail
    for c in range(5, 11):
        px(img, None, tx, ty, c, 7, C["bastion_dark"])
    for r in range(5, 11):
        px(img, None, tx, ty, 7, r, C["bastion_dark"])

def tile_bld_colonial(img, tx, ty):
    """Colonial town house — terracotta roof, white walls (top-down)."""
    fill_tile(img, tx, ty, C["colonial_wall"])
    # Roof area (top 6 rows)
    draw_rect(img, tx, ty, 1, 1, 14, 6, C["colonial_roof"])
    draw_rect(img, tx, ty, 2, 2, 13, 5, C["colonial_roof2"])
    # Ridge line
    for c in range(3, 13):
        px(img, None, tx, ty, c, 3, C["colonial_roof"])
    # Door (bottom centre)
    draw_rect(img, tx, ty, 6, 11, 9, 14, C["colonial_door"])
    # Windows
    for (wc, wr) in [(2, 8), (11, 8)]:
        draw_rect(img, tx, ty, wc, wr, wc + 2, wr + 2, C["colonial_win"])
    # Outline
    for c in range(16):
        px(img, None, tx, ty, c, 0,  C["cobble_dark"])
        px(img, None, tx, ty, c, 15, C["cobble_dark"])
    for r in range(16):
        px(img, None, tx, ty, 0,  r, C["cobble_dark"])
        px(img, None, tx, ty, 15, r, C["cobble_dark"])

def tile_bld_hacienda(img, tx, ty):
    """Farm building / hacienda (top-down) — green surrounds with barn."""
    fill_tile(img, tx, ty, C["hacienda_ground"])
    # Main barn body
    draw_rect(img, tx, ty, 2, 2, 13, 12, C["hacienda_wall"])
    draw_rect(img, tx, ty, 3, 3, 12, 7,  C["hacienda_roof"])
    # Door
    draw_rect(img, tx, ty, 6, 9, 9, 12, C["dock_dark"])
    # Small window
    draw_rect(img, tx, ty, 3, 9, 5, 11, C["colonial_win"])
    draw_rect(img, tx, ty, 10, 9, 12, 11, C["colonial_win"])
    # Ground texture
    for (c, r) in [(0, 14), (14, 14), (0, 1), (14, 1), (1, 13), (15, 13)]:
        px(img, None, tx, ty, c, r, C["field_dark"])

def tile_bld_warehouse(img, tx, ty):
    """Warehouse / bodega — large utilitarian building."""
    fill_tile(img, tx, ty, C["cobble_base"])
    draw_rect(img, tx, ty, 1, 1, 14, 13, C["warehouse_wall"])
    draw_rect(img, tx, ty, 2, 2, 13, 6,  C["warehouse_roof"])
    # Large doors
    draw_rect(img, tx, ty, 4, 9, 11, 14, C["warehouse_door"])
    # Iron hinges
    for r in [9, 14]:
        for c in [4, 11]:
            px(img, None, tx, ty, c, r, C["wall_light"])
    # Outline
    for c in range(16):
        px(img, None, tx, ty, c, 0, C["wall_dark"])
        px(img, None, tx, ty, c, 15, C["wall_dark"])
    for r in range(16):
        px(img, None, tx, ty, 0, r, C["wall_dark"])
        px(img, None, tx, ty, 15, r, C["wall_dark"])

def tile_bld_hut(img, tx, ty):
    """Small hut / rancho — Barrio Esclavo dwelling."""
    fill_tile(img, tx, ty, C["field_base"])
    # Hut body
    draw_rect(img, tx, ty, 3, 4, 12, 13, C["hut_wall"])
    # Thatched roof (diagonal look)
    draw_rect(img, tx, ty, 2, 2, 13, 7,  C["hut_roof"])
    for c in range(2, 14, 2):
        px(img, None, tx, ty, c, 2, C["hut_dark"])
        px(img, None, tx, ty, c, 4, C["hut_dark"])
        px(img, None, tx, ty, c, 6, C["hut_dark"])
    # Door
    draw_rect(img, tx, ty, 6, 10, 9, 13, C["hut_dark"])

def tile_market(img, tx, ty):
    """Market stall — coloured canopy stripes."""
    fill_tile(img, tx, ty, C["market_base"])
    # Canopy alternating stripes
    for c in range(16):
        col = C["market_canopy1"] if (c // 2) % 2 == 0 else C["market_canopy2"]
        for r in range(0, 7):
            px(img, None, tx, ty, c, r, col)
    # Support poles
    for c in [1, 14]:
        for r in range(5, 15):
            px(img, None, tx, ty, c, r, C["market_pole"])
    # Table beneath
    draw_rect(img, tx, ty, 3, 8, 12, 12, C["plaza_stone"])
    draw_rect(img, tx, ty, 4, 9, 11, 11, C["cobble_light"])
    # Goods dots
    for (c, r) in [(5, 10), (7, 10), (9, 10)]:
        px(img, None, tx, ty, c, r, C["market_canopy1"])
        px(img, None, tx, ty, c, r + 1, C["market_canopy2"])

def tile_bld_civic(img, tx, ty):
    """Civic / church building — grand, white with bell tower."""
    fill_tile(img, tx, ty, C["plaza_base"])
    # Main building
    draw_rect(img, tx, ty, 1, 2, 14, 13, C["civic_wall"])
    # Roof
    draw_rect(img, tx, ty, 2, 3, 13, 7,  C["civic_roof"])
    # Tower (top centre)
    draw_rect(img, tx, ty, 6, 0, 9,  4,  C["civic_wall"])
    draw_rect(img, tx, ty, 7, 0, 8,  2,  C["civic_dome"])
    # Large door
    draw_rect(img, tx, ty, 6, 9, 9, 13, C["colonial_door"])
    # Windows
    for (wc, wr) in [(2, 8), (11, 8), (3, 5), (10, 5)]:
        draw_rect(img, tx, ty, wc, wr, wc + 2, wr + 2, C["civic_win"])
    # Outline
    for c in range(16):
        px(img, None, tx, ty, c, 0, C["wall_dark"])
        px(img, None, tx, ty, c, 15, C["wall_dark"])
    for r in range(16):
        px(img, None, tx, ty, 0, r, C["wall_dark"])
        px(img, None, tx, ty, 15, r, C["wall_dark"])


# ── Agent sprites (top-down circles with detail) ──────────────────────────────

def _agent_dot(img, tx, ty, body_c, dark_c, detail_fn=None):
    """Draw a top-down agent sprite — circle with optional detail."""
    # transparent base (use plaza_base behind agents for visibility)
    fill_tile(img, tx, ty, C["plaza_base"])
    # Shadow
    for (c, r) in [(7, 13), (8, 13), (9, 13), (7, 14), (8, 14)]:
        px(img, None, tx, ty, c, r, (0, 0, 0, 80))
    # Body circle (radius ~5)
    cx, cy = 7, 7
    for r in range(16):
        for c in range(16):
            dist2 = (c - cx) ** 2 + (r - cy) ** 2
            if dist2 <= 24:
                col = dark_c if dist2 >= 18 else body_c
                img.putpixel((tx * TS + c, ty * TS + r), col + (255,))
    # Outline
    for (c, r) in [(3,5),(3,9),(11,5),(11,9),(5,3),(9,3),(5,11),(9,11),(4,4),(10,4),(4,10),(10,10)]:
        px(img, None, tx, ty, c, r, C["agent_outline"])
    if detail_fn:
        detail_fn(img, tx, ty)

def detail_governor(img, tx, ty):
    """Crown on governor."""
    # Crown peaks
    for (c, r) in [(5, 2), (7, 1), (9, 2)]:
        px(img, None, tx, ty, c, r, C["gov_crown"])
        px(img, None, tx, ty, c, r + 1, C["gov_crown"])
    # Crown base
    for c in range(5, 10):
        px(img, None, tx, ty, c, 4, C["gov_crown"])

def detail_merchant(img, tx, ty):
    """Small anchor on merchant."""
    for (c, r) in [(7, 4), (7, 5), (6, 6), (8, 6), (7, 6), (6, 8), (8, 8)]:
        px(img, None, tx, ty, c, r, (255, 220, 0))

def tile_agent_governor(img, tx, ty):
    _agent_dot(img, tx, ty, C["gov_gold"], C["gov_dark"], detail_governor)

def tile_agent_merchant(img, tx, ty):
    _agent_dot(img, tx, ty, C["merchant_blue"], C["merchant_dark"], detail_merchant)

def tile_agent_farmer(img, tx, ty):
    _agent_dot(img, tx, ty, C["farmer_green"], C["farmer_dark"])

def tile_agent_artisan(img, tx, ty):
    _agent_dot(img, tx, ty, C["artisan_brn"], C["artisan_dark"])

def tile_agent_bodega(img, tx, ty):
    _agent_dot(img, tx, ty, C["bodega_org"], C["bodega_dark"])


# ── Main assembly ────────────────────────────────────────────────────────────

TILE_FUNCTIONS = [
    # Row 0: base terrain
    [tile_water,          tile_street,        tile_field,          tile_plaza,        tile_dock       ],
    # Row 1: structures
    [tile_wall,           tile_bld_colonial,  tile_bld_hacienda,   tile_bld_warehouse, tile_bld_hut   ],
    # Row 2: special
    [tile_market,         tile_bld_civic,     tile_water_dark,     tile_dock_edge,    tile_wall_corner],
    # Row 3: agent sprites
    [tile_agent_governor, tile_agent_merchant, tile_agent_farmer,  tile_agent_artisan, tile_agent_bodega],
]

def build():
    img = Image.new("RGBA", (COLS * TS, ROWS * TS), (0, 0, 0, 0))
    for row_idx, row in enumerate(TILE_FUNCTIONS):
        for col_idx, fn in enumerate(row):
            fn(img, col_idx, row_idx)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print(f"Saved {COLS * TS}×{ROWS * TS} tileset → {OUT}")

if __name__ == "__main__":
    build()
