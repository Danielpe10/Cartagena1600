# -*- coding: utf-8 -*-
"""c1600/map/maps.py - the Caribbean chart: a period sea chart of the Mar del Norte, drawn as a PNG for /caribbean_map.

The game page's Mapa panel lays this picture under a canvas on which game.js draws the fleets (/api/fleets). Both use
one projection, plain longitude and latitude stretched to the frame (`fraction`), over the frame config sets
(CARIB_*). The picture fills that frame exactly, edge to edge, so a ship at a port's latitude and longitude sits on
the port's dot.

The land and lakes come from studio/charts/caribbean_coast.json (Natural Earth, public domain; rebuilt by
tools/maps/build_caribbean_coast.py), so drawing never needs the network. The ports are the fleet system's
(`c1600.systems.fleet.PORT_COORDS`), named as they were in the chart's year: Nombre de Dios before Portobelo was
founded (1597), Spanish Jamaica's Santiago de la Vega before the English took the island (1655).
"""
import io
import json
import math
import os
from functools import lru_cache

from c1600 import ROOT
from c1600.sim import config
from c1600.systems.fleet import PORT_COORDS

EXTENT = (config.CARIB_LON_MIN, config.CARIB_LAT_MIN, config.CARIB_LON_MAX, config.CARIB_LAT_MAX)
COAST_FILE = os.path.join(ROOT, "studio", "charts", "caribbean_coast.json")
WIDTH = 1400                                   # pixels; the height keeps the frame's proportion
HEIGHT = round(WIDTH * (EXTENT[3] - EXTENT[1]) / (EXTENT[2] - EXTENT[0]))

PAPER, SEA, LAND, INK, SHALLOWS = "#e9dcb6", "#dfd7b6", "#d7bd86", "#4a2f1f", "#a9bfb4"
RED, GOLD = "#8b1a1a", "#b8862b"


def chart_year(sim) -> int:
    """The year a run's chart is dated: 1586 for the start after Drake's fire, else the scenario's era, else 1600."""
    if config.START_1586_THIRDS:
        return 1586
    return int(getattr(sim, "era", None) or 1600)


def fraction(lat: float, lon: float) -> tuple:
    """Where a point falls on the chart, as fractions of its width and height from the top left."""
    x0, y0, x1, y1 = EXTENT
    return (lon - x0) / (x1 - x0), (y1 - lat) / (y1 - y0)


def port_fractions() -> dict:
    """Every fleet port's place on the chart, {port id: [x, y]} in fractions, for the page's fleet overlay."""
    return {pid: [round(v, 4) for v in fraction(lat, lon)] for pid, (lat, lon) in PORT_COORDS.items()}


# The ports' names by year: (from year, name). The fleet system keeps one id and one place for each.
_PORT_NAMES = {
    "cartagena":   [(0, "Cartagena de Indias")],
    "havana":      [(0, "La Habana")],
    "portobelo":   [(0, "Nombre de Dios"), (1597, "Portobelo")],
    "maracaibo":   [(0, "Maracaibo")],
    "port_royal":  [(0, "Santiago de la Vega"), (1655, "Port Royal"), (1692, "Kingston")],
    "veracruz":    [(0, "San Juan de Ulúa"), (1600, "Veracruz")],
    "sto_domingo": [(0, "Santo Domingo")],
}
# Where each label sits from its dot (points), so none lies on a coast or on another.
_LABEL_AT = {"cartagena": (12, -12, "left", "top"), "havana": (0, 9, "center", "bottom"),
             "portobelo": (0, -12, "center", "top"), "maracaibo": (8, 6, "left", "bottom"),
             "port_royal": (0, -11, "center", "top"), "veracruz": (7, 5, "left", "bottom"),
             "sto_domingo": (0, -11, "center", "top")}

# The lands and seas as a chart of the 1580s-1600s names them: (text, lon, lat, size, spacing, angle).
_REGIONS = [
    ("MAR DEL NORTE", -73.0, 14.6, 17, 5, 0),
    ("SENO MEXICANO", -91.0, 24.6, 12, 3, 0),
    ("TIERRA FIRME", -68.5, 8.0, 13, 4, 0),
    ("NUEVA ESPAÑA", -94.6, 17.1, 9.5, 2, 0),
    ("YUCATÁN", -89.4, 20.0, 8.5, 2, 0),
    ("HONDURAS", -87.4, 14.6, 9, 2, 0),
    ("CUBA", -79.6, 22.95, 9.5, 3, -12),
    ("LA ESPAÑOLA", -71.3, 20.45, 7.5, 1, 0),
    ("JAMAICA", -77.3, 18.75, 6.5, 1, 0),
    ("PUERTO RICO", -66.4, 18.75, 6.5, 1, 0),
    ("LA FLORIDA", -84.6, 26.3, 8, 2, 0),
    ("LOS LUCAYOS", -74.6, 25.4, 7.5, 1, -30),
    ("Las Antillas", -61.6, 15.2, 7.5, 0, -75),
]


def _spaced(text: str, n: int) -> str:
    return (" " * n).join(text) if n else text


def _year_name(pid: str, year: int) -> str:
    return [name for since, name in _PORT_NAMES.get(pid, [(0, pid)]) if year >= since][-1]


def _coast() -> dict:
    with open(COAST_FILE, encoding="utf-8") as f:
        return json.load(f)


def _rose(ax, lon, lat, reach, z):
    """A wind rose's rhumb lines, the portolan way: eight winds in ink, eight half-winds in green, sixteen quarters
    in red, running to the edge of the chart (land is drawn over them)."""
    for i in range(32):
        a = math.radians(i * 11.25)
        col, lw, al = (INK, 0.7, 0.32) if i % 4 == 0 else ("#2f6b3a", 0.55, 0.28) if i % 2 == 0 else (RED, 0.5, 0.24)
        ax.plot([lon, lon + reach * math.sin(a)], [lat, lat + reach * math.cos(a)], color=col, lw=lw, alpha=al,
                zorder=z, solid_capstyle="butt")


def _draw(year: int):
    import matplotlib                       # here, not at the top: the fleet overlay's place sums need no matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
    x0, y0, x1, y1 = EXTENT
    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor=PAPER)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_axis_off()
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color=SEA, zorder=0))
    coast = _coast()

    # Rhumb lines from two roses, the chart's own grid; the tropic and a latitude scale down the side.
    _rose(ax, -74.5, 15.8, 60, 1)
    _rose(ax, -90.0, 22.0, 60, 1)
    ax.plot([x0, x1], [23.44, 23.44], color=INK, lw=0.6, ls=(0, (6, 4)), alpha=0.45, zorder=1)
    ax.text(-61.2, 23.6, "Trópico de Cáncer", fontsize=7.5, style="italic", color=INK, alpha=0.6,
            family="serif", ha="right", va="bottom", zorder=6)

    # Land over the lines: first a wash of shallows round every coast, then the land and its ink line.
    for ring in coast["land"]:
        ax.add_patch(Polygon(ring, closed=True, fill=False, ec=SHALLOWS, lw=7, alpha=0.55, joinstyle="round", zorder=2))
    for ring in coast["land"]:
        ax.add_patch(Polygon(ring, closed=True, fc=LAND, ec=INK, lw=0.7, joinstyle="round", zorder=3))
    for ring in coast["lakes"]:
        ax.add_patch(Polygon(ring, closed=True, fc=SEA, ec=INK, lw=0.5, zorder=4))

    for text, lon, lat, size, sp, rot in _REGIONS:
        ax.text(lon, lat, _spaced(text, sp), fontsize=size, family="serif", style="italic", color=INK,
                alpha=0.55 if size >= 12 else 0.7, ha="center", va="center", rotation=rot, zorder=6)

    # The latitude scale, as on the period charts: a degree a tick, every fifth named.
    for lat in range(math.ceil(y0), math.floor(y1) + 1):
        long = lat % 5 == 0
        ax.plot([x0, x0 + (0.55 if long else 0.3)], [lat, lat], color=INK, lw=0.8, alpha=0.7, zorder=8)
        if long:
            ax.text(x0 + 0.7, lat, "%d°" % lat, fontsize=7.5, family="serif", color=INK, alpha=0.8,
                    va="center", ha="left", zorder=8)

    # The ports, named for the year.
    for pid, (lat, lon) in PORT_COORDS.items():
        main = pid == "cartagena"
        ax.plot(lon, lat, "o", ms=11 if main else 6.5, color=RED if main else INK, mec=GOLD, mew=2 if main else 1.2,
                zorder=9)
        dx, dy, ha, va = _LABEL_AT.get(pid, (0, 9, "center", "bottom"))
        ax.annotate(_year_name(pid, year), (lon, lat), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                    fontsize=10.5 if main else 8.5, fontweight="bold" if main else "normal", family="serif",
                    color=RED if main else "#2c1810", zorder=10,
                    bbox=dict(boxstyle="round,pad=0.25", fc=PAPER, ec=GOLD if main else "none", lw=0.6, alpha=0.8))

    # The cartouche, out in the open Atlantic, top right.
    cx, cy, w, h = -63.1, 25.15, 8.6, 2.75
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.15", fc=PAPER, ec=INK, lw=1.4,
                                zorder=11))
    ax.add_patch(FancyBboxPatch((cx - w / 2 + 0.22, cy - h / 2 + 0.22), w - 0.44, h - 0.44, boxstyle="round,pad=0.1",
                                fill=False, ec=GOLD, lw=0.8, zorder=11))
    ax.text(cx, cy + 0.62, "CARTA DEL MAR DEL NORTE", fontsize=10.5, family="serif", color=INK, ha="center",
            va="center", zorder=12)
    ax.text(cx, cy - 0.05, "y costas de las Indias Occidentales", fontsize=8, family="serif", style="italic",
            color=INK, ha="center", va="center", zorder=12)
    ax.text(cx, cy - 0.72, "Año de %d" % year, fontsize=8.5, family="serif", color=RED, ha="center", va="center",
            zorder=12)

    # The frame: a double rule just inside the edge.
    for inset, lw, col in ((0.12, 2.2, INK), (0.32, 0.8, GOLD)):
        ax.add_patch(Rectangle((x0 + inset, y0 + inset * 0.55), x1 - x0 - 2 * inset, y1 - y0 - 1.1 * inset,
                               fill=False, ec=col, lw=lw, zorder=13))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=PAPER)       # no tight box: the picture is the frame, exactly
    plt.close(fig)
    return buf.getvalue()


@lru_cache(maxsize=8)
def render_caribbean_map_png(year: int = 1600) -> bytes:
    """The chart as PNG bytes, WIDTH x HEIGHT, dated `year` (the run's start year); drawn once a year and kept."""
    return _draw(int(year))
