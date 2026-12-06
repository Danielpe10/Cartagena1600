"""c1600/map/city_map.py  —  Cartagena 1600  Mapa Abierto  (F2.1)
====================================================
80 × 48 tile grid representing the walled city of Cartagena de Indias, ~1600 AD.

Tile codes (integer constants, also exposed as TILE_* names):
    WATER     = 0   bay / sea  (impassable)
    STREET    = 1   cobblestone road  (walkable)
    BUILDING  = 2   structure footprint  (impassable)
    WALL      = 3   fortification / muralla  (impassable)
    DOCK      = 4   quay / muelle  (walkable, port)
    FIELD     = 5   agricultural plot  (walkable)
    PLAZA     = 6   open civic square  (walkable)
    MARKET    = 7   mercado stall  (walkable)

Zones (string labels assigned per tile):
    "PUERTO"         — SW harbour complex   (cols  0-22, rows 30-47)
    "PLAZA_MAYOR"    — central civic core   (cols 28-52, rows 18-32)
    "BARRIO_ESCLAVO" — NE slave quarters    (cols 55-79, rows  0-22)
    "HACIENDAS"      — N agricultural belt  (cols  0-54, rows  0-17)
    "MURALLAS"       — perimeter walls      (outer 2-tile ring)
    "INTERIOR"       — general urban fabric (all remaining tiles)

Agent-type default spawn coords:
    Merchant     → DOCK row, staggered along the quay
    Casa         → INTERIOR / zone matching their primary building
    Bodega       → PUERTO, near dock entrance
    Governor     → PLAZA_MAYOR, Palace tile

Public API
----------
    grid        : list[list[int]]          — 48 rows × 80 cols, tile codes
    zone_map    : list[list[str]]          — same shape, zone labels
    walkable    : list[list[bool]]         — True if tile is passable
    SPAWN_COORDS: dict[str, (col, row)]    — default spawn by agent-type tag
    agent_start_coord(agent_type, index)   — returns (col, row)
    snapshot()                             — JSON-serialisable dict for front-end
"""

from __future__ import annotations
from typing import List, Tuple, Dict, Any

# ---------------------------------------------------------------------------
# Tile constants
# ---------------------------------------------------------------------------
WATER    = 0
STREET   = 1
BUILDING = 2
WALL     = 3
DOCK     = 4
FIELD    = 5
PLAZA    = 6
MARKET   = 7

TILE_NAMES: Dict[int, str] = {
    WATER:    "water",
    STREET:   "street",
    BUILDING: "building",
    WALL:     "wall",
    DOCK:     "dock",
    FIELD:    "field",
    PLAZA:    "plaza",
    MARKET:   "market",
}

# Tile passability
WALKABLE_TILES = {STREET, DOCK, FIELD, PLAZA, MARKET}

# Colour hints for the canvas renderer (CSS hex, used by play_server.py)
TILE_COLOUR: Dict[int, str] = {
    WATER:    "#1a3a5c",
    STREET:   "#8a7a5a",
    BUILDING: "#5a4a3a",
    WALL:     "#6a5a3a",
    DOCK:     "#7a6a4a",
    FIELD:    "#4a7a3a",
    PLAZA:    "#9a8a6a",
    MARKET:   "#aa8a4a",
}

# ---------------------------------------------------------------------------
# Zone constants
# ---------------------------------------------------------------------------
ZONE_PUERTO         = "PUERTO"
ZONE_PLAZA_MAYOR    = "PLAZA_MAYOR"
ZONE_BARRIO_ESCLAVO = "BARRIO_ESCLAVO"
ZONE_HACIENDAS      = "HACIENDAS"
ZONE_MURALLAS       = "MURALLAS"
ZONE_INTERIOR       = "INTERIOR"

ZONE_COLOUR: Dict[str, str] = {
    ZONE_PUERTO:         "#1e4a6e",
    ZONE_PLAZA_MAYOR:    "#8e7e4e",
    ZONE_BARRIO_ESCLAVO: "#5e3e2e",
    ZONE_HACIENDAS:      "#3e6e2e",
    ZONE_MURALLAS:       "#6e5e3e",
    ZONE_INTERIOR:       "#7e6e4e",
}

# Map dimensions
MAP_COLS = 80
MAP_ROWS = 48

# ---------------------------------------------------------------------------
# Zone boundary helpers
# ---------------------------------------------------------------------------
def _in_murallas(c: int, r: int) -> bool:
    """Outer 2-tile perimeter wall ring."""
    return c < 2 or c >= MAP_COLS - 2 or r < 2 or r >= MAP_ROWS - 2

def _in_puerto(c: int, r: int) -> bool:
    """SW harbour: cols 0-22, rows 30-47 (after murallas override)."""
    return 2 <= c <= 22 and 30 <= r <= 45

def _in_plaza_mayor(c: int, r: int) -> bool:
    """Central plaza / governor's palace area: cols 28-52, rows 18-32."""
    return 28 <= c <= 52 and 18 <= r <= 32

def _in_barrio_esclavo(c: int, r: int) -> bool:
    """NE slave quarters: cols 55-77, rows 2-22."""
    return 55 <= c <= 77 and 2 <= r <= 22

def _in_haciendas(c: int, r: int) -> bool:
    """N agricultural belt: cols 2-54, rows 2-17."""
    return 2 <= c <= 54 and 2 <= r <= 17


def _zone_at(c: int, r: int) -> str:
    """Assign zone to tile (col, row). Priority: Murallas > Puerto > Plaza > Barrio > Haciendas > Interior."""
    if _in_murallas(c, r):
        return ZONE_MURALLAS
    if _in_puerto(c, r):
        return ZONE_PUERTO
    if _in_plaza_mayor(c, r):
        return ZONE_PLAZA_MAYOR
    if _in_barrio_esclavo(c, r):
        return ZONE_BARRIO_ESCLAVO
    if _in_haciendas(c, r):
        return ZONE_HACIENDAS
    return ZONE_INTERIOR


# ---------------------------------------------------------------------------
# Procedural tile generation
# ---------------------------------------------------------------------------
def _tile_at(c: int, r: int, zone: str) -> int:  # noqa: C901  (complexity ok — map gen)
    """Return the tile code for position (c, r) given its zone."""

    # ── Perimeter wall ────────────────────────────────────────────────────
    if zone == ZONE_MURALLAS:
        # Gate openings: S-gate (col 40, row 46-47), W-gate (col 0-1, row 38)
        if r >= MAP_ROWS - 2 and 38 <= c <= 42:
            return STREET   # southern gate road
        if c < 2 and 36 <= r <= 40:
            return STREET   # western sea-gate (Puerta de la Mar)
        return WALL

    # ── Puerto (harbour) ─────────────────────────────────────────────────
    if zone == ZONE_PUERTO:
        # Water in SW corner (cols 0-8, rows 36-45) representing the bay
        if c <= 8 and r >= 36:
            return WATER
        # Dock quay row at r=30 (first harbour row)
        if r == 30:
            return DOCK
        # Dock extension: a secondary quay at r=33, cols 5-18
        if r == 33 and 5 <= c <= 18:
            return DOCK
        # Bodega warehouses (2×2 blocks) at fixed positions
        _bodega_origins = [(10, 31), (14, 31), (18, 31), (10, 35), (15, 35)]
        for bx, by in _bodega_origins:
            if bx <= c <= bx + 2 and by <= r <= by + 2:
                return BUILDING
        return STREET

    # ── Plaza Mayor ───────────────────────────────────────────────────────
    if zone == ZONE_PLAZA_MAYOR:
        # Central open plaza tiles (cols 34-46, rows 22-28)
        if 34 <= c <= 46 and 22 <= r <= 28:
            return PLAZA
        # Market stalls ring around the plaza
        if (33 <= c <= 47 and r in (21, 29)) or (c in (33, 47) and 21 <= r <= 29):
            return MARKET
        # Governor's Palace (top-left of zone, 4×3 building)
        if 28 <= c <= 32 and 18 <= r <= 21:
            return BUILDING
        # Cathedral (top-right, 4×3)
        if 48 <= c <= 52 and 18 <= r <= 21:
            return BUILDING
        # Cabildo (bottom-left, 3×2)
        if 28 <= c <= 31 and 30 <= r <= 32:
            return BUILDING
        return STREET

    # ── Barrio Esclavo ────────────────────────────────────────────────────
    if zone == ZONE_BARRIO_ESCLAVO:
        # Dense row-housing (repeating 3-wide buildings every 5 cols)
        if (c - 55) % 5 in (0, 1, 2) and r % 4 in (0, 1):
            return BUILDING
        return STREET

    # ── Haciendas ─────────────────────────────────────────────────────────
    if zone == ZONE_HACIENDAS:
        # Large farm plots (10×4 fields), separated by dirt roads
        if r % 6 in (0, 1, 2, 3) and (c % 12) not in (0,):
            return FIELD
        return STREET

    # ── Interior (general urban fabric) ───────────────────────────────────
    # A simple grid of blocks separated by streets
    # Block every 6 cols × 5 rows, streets on edges
    if c % 6 == 0 or r % 5 == 0:
        return STREET
    return BUILDING


# ---------------------------------------------------------------------------
# Build the grids
# ---------------------------------------------------------------------------
def _build_grids() -> Tuple[
    List[List[int]],
    List[List[str]],
    List[List[bool]],
]:
    """Construct grid, zone_map, and walkable arrays."""
    grid:     List[List[int]]  = []
    zone_map: List[List[str]]  = []
    walkable: List[List[bool]] = []

    for r in range(MAP_ROWS):
        row_g: List[int]  = []
        row_z: List[str]  = []
        row_w: List[bool] = []
        for c in range(MAP_COLS):
            z = _zone_at(c, r)
            t = _tile_at(c, r, z)
            row_g.append(t)
            row_z.append(z)
            row_w.append(t in WALKABLE_TILES)
        grid.append(row_g)
        zone_map.append(row_z)
        walkable.append(row_w)

    return grid, zone_map, walkable


# Singleton grids built at import time (cheap, ~80×48 = 3840 tiles)
grid, zone_map, walkable = _build_grids()


# ---------------------------------------------------------------------------
# Agent spawn coordinates
# ---------------------------------------------------------------------------

# Named landmark coords (col, row)
PALACE_COORD:     Tuple[int, int] = (33, 20)   # Street just east of Governor's palace
DOCK_START_COORD: Tuple[int, int] = (9,  30)   # First walkable dock tile
PLAZA_COORD:      Tuple[int, int] = (40, 25)   # Centre of Plaza Mayor
MARKET_COORD:     Tuple[int, int] = (40, 21)   # Market ring

# Default spawn positions per high-level agent type
SPAWN_COORDS: Dict[str, Tuple[int, int]] = {
    "governor": PALACE_COORD,
    "merchant": DOCK_START_COORD,
    "bodega":   (11, 32),     # Near bodega warehouses
    "casa":     (42, 24),     # Near Plaza Mayor centre
    "player":   PALACE_COORD,
}

# Staggered spawn offsets so multiple agents of the same type don't stack
_SPAWN_OFFSETS: Dict[str, List[Tuple[int, int]]] = {
    "merchant": [(0,0),(3,0),(6,0),(9,0),(12,0)],  # along dock quay
    "bodega":   [(0,0),(4,0),(0,4),(4,4),(8,0)],
    "casa":     [(0,0),(6,0),(0,5),(6,5),(12,0),(12,5),(0,10),(6,10)],
}


def agent_start_coord(agent_type: str, index: int = 0) -> Tuple[int, int]:
    """
    Return (col, row) spawn position for the *index*-th agent of *agent_type*.

    Falls back to PLAZA_COORD if type is unknown.
    """
    base = SPAWN_COORDS.get(agent_type, PLAZA_COORD)
    offsets = _SPAWN_OFFSETS.get(agent_type, [(0, 0)])
    off = offsets[index % len(offsets)]
    col = min(MAP_COLS - 1, max(0, base[0] + off[0]))
    row = min(MAP_ROWS - 1, max(0, base[1] + off[1]))
    # Snap to nearest walkable tile if spawn landed on impassable ground
    if not walkable[row][col]:
        col, row = _nearest_walkable(col, row)
    return col, row


def _nearest_walkable(c: int, r: int, max_radius: int = 5) -> Tuple[int, int]:
    """BFS spiral search for the closest walkable tile to (c, r)."""
    for radius in range(1, max_radius + 1):
        for dc in range(-radius, radius + 1):
            for dr in range(-radius, radius + 1):
                nc, nr = c + dc, r + dr
                if 0 <= nc < MAP_COLS and 0 <= nr < MAP_ROWS and walkable[nr][nc]:
                    return nc, nr
    return PLAZA_COORD  # absolute fallback


# ---------------------------------------------------------------------------
# Zone safety helpers (F2.4 — used by play_server.py encounter system)
# ---------------------------------------------------------------------------
def zone_safety(
    zone: str,
    patrol_spend: float,
    guard_strength: int,
    slum_index: float,
    population: int,
) -> float:
    """
    0.0–1.0 safety score for *zone* given current city state.

    Formula:  (patrol × 0.4 + guard × 0.2) / max(1, slum_index × pop × 0.001)

    Higher patrol/guard → safer.  Higher slum density → more dangerous.
    Clamped to [0, 1].
    """
    numerator   = patrol_spend * 0.4 + guard_strength * 0.2
    denominator = max(1.0, slum_index * population * 0.001)

    # Barrio Esclavo and Haciendas are inherently less patrolled
    zone_modifier = {
        ZONE_PUERTO:         1.0,
        ZONE_PLAZA_MAYOR:    1.2,
        ZONE_BARRIO_ESCLAVO: 0.6,
        ZONE_HACIENDAS:      0.5,
        ZONE_MURALLAS:       1.1,
        ZONE_INTERIOR:       0.9,
    }.get(zone, 1.0)

    raw = (numerator / denominator) * zone_modifier
    return min(1.0, max(0.0, raw))


# ---------------------------------------------------------------------------
# Snapshot  (for play_server / front-end)
# ---------------------------------------------------------------------------
def snapshot() -> Dict[str, Any]:
    """
    Return a JSON-serialisable dict describing the full map state.

    Returned keys
    -------------
    cols, rows          : map dimensions
    tiles               : flat list[int] of tile codes (row-major)
    zones               : flat list[str] of zone labels (row-major)
    tile_colours        : {tile_code_str: hex_colour}
    zone_colours        : {zone_name: hex_colour}
    tile_names          : {tile_code_str: name}
    landmarks           : dict of named (col, row) coordinates
    """
    return {
        "cols":         MAP_COLS,
        "rows":         MAP_ROWS,
        "tiles":        [t for row in grid     for t in row],
        "zones":        [z for row in zone_map for z in row],
        "tile_colours": {str(k): v for k, v in TILE_COLOUR.items()},
        "zone_colours": ZONE_COLOUR,
        "tile_names":   {str(k): v for k, v in TILE_NAMES.items()},
        "landmarks": {
            "palace":   list(PALACE_COORD),
            "dock":     list(DOCK_START_COORD),
            "plaza":    list(PLAZA_COORD),
            "market":   list(MARKET_COORD),
        },
    }
