"""The Caribbean chart (c1600/map/maps.py) and the game page's fleet overlay drawn over it."""
import io
import json
import math
import os
import re

import pytest

from c1600 import ROOT
from c1600.map import maps
from c1600.sim import config
from c1600.systems.fleet import PORT_COORDS


def _coast():
    with open(maps.COAST_FILE, encoding="utf-8") as f:
        return json.load(f)


def _near_coast(lat, lon, rings):
    return min(math.hypot(x - lon, y - lat) for ring in rings for x, y in ring)


def test_the_chart_frame_is_configs_and_the_projection_runs_corner_to_corner():
    assert maps.EXTENT == (config.CARIB_LON_MIN, config.CARIB_LAT_MIN, config.CARIB_LON_MAX, config.CARIB_LAT_MAX)
    assert maps.fraction(config.CARIB_LAT_MAX, config.CARIB_LON_MIN) == (0, 0)
    assert maps.fraction(config.CARIB_LAT_MIN, config.CARIB_LON_MAX) == (1, 1)
    assert set(maps.port_fractions()) == set(PORT_COORDS)
    assert all(0 < x < 1 and 0 < y < 1 for x, y in maps.port_fractions().values())


def test_every_port_is_on_the_coast_and_the_coast_runs_past_the_frame():
    coast = _coast()
    for pid, (lat, lon) in PORT_COORDS.items():          # a coastline that is real and in the right place
        assert _near_coast(lat, lon, coast["land"]) < 0.25, pid
    xs = [x for ring in coast["land"] for x, _ in ring]
    ys = [y for ring in coast["land"] for _, y in ring]
    x0, y0, x1, y1 = maps.EXTENT                          # land runs off the chart, never ends at its edge
    assert min(xs) < x0 and max(xs) > x1 and min(ys) < y0 and max(ys) > y1


def test_each_port_is_named_for_the_charts_year():
    assert maps._year_name("portobelo", 1586) == "Nombre de Dios"
    assert maps._year_name("portobelo", 1600) == "Portobelo"
    assert maps._year_name("port_royal", 1600) == "Santiago de la Vega"
    assert maps._year_name("port_royal", 1780) == "Kingston"
    assert all(maps._PORT_NAMES[p] for p in PORT_COORDS)


def test_the_page_places_ships_with_the_charts_frame_not_numbers_of_its_own():
    with open(os.path.join(ROOT, "static", "game.js"), encoding="utf-8") as f:
        js = f.read()
    assert "_chartXY(f.lat, f.lon)" in js and "_chartXY(z.lat, z.lon)" in js
    assert not re.search(r"\+ ?98\) ?/ ?40|27 - \w+\.lat\) ?/ ?21", js)
    ships = js[js.index("// ── 6. Ships, drawn in ink"):js.index("// ── 8. Compass rose")]
    assert "_inkShip(ctx" in ships and "fillRect" not in ships     # ink galleons, not the old pixel sprites
    assert "rotate(" not in ships                                    # upright, facing their way, as a chart draws them


def test_the_chart_is_the_frame_exactly_and_the_routes_serve_it():
    pytest.importorskip("matplotlib")
    flask = pytest.importorskip("flask")  # noqa: F841
    from PIL import Image
    png = maps.render_caribbean_map_png(1586)
    img = Image.open(io.BytesIO(png))
    assert img.size == (maps.WIDTH, maps.HEIGHT)
    x, y = maps.fraction(*PORT_COORDS["cartagena"])         # Cartagena's dot is red, where the overlay puts it
    r, g, b = img.convert("RGB").getpixel((round(x * maps.WIDTH), round(y * maps.HEIGHT)))
    assert r > 110 and g < 60 and b < 60

    from c1600.server import play_server as ps
    client = ps.app.test_client()
    resp = client.get("/caribbean_map")
    assert resp.status_code == 200 and resp.mimetype == "image/png" and resp.data[:8] == b"\x89PNG\r\n\x1a\n"
    data = client.get("/api/fleets").get_json()
    assert data["ports"] == maps.port_fractions() and data["extent"] == list(maps.EXTENT)
    assert isinstance(data["fleets"], list)


def test_the_chart_is_dated_by_the_runs_start(monkeypatch):
    class Sim:
        era = None
    monkeypatch.setattr(config, "START_1586_THIRDS", False)
    assert maps.chart_year(None) == 1600 and maps.chart_year(Sim()) == 1600
    Sim.era = 1650
    assert maps.chart_year(Sim()) == 1650
    monkeypatch.setattr(config, "START_1586_THIRDS", True)            # after Drake's fire, whatever the roster
    assert maps.chart_year(Sim()) == 1586
