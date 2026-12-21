"""Build the Caribbean chart's coastline, studio/charts/caribbean_coast.json, from Natural Earth.

The chart (`c1600/map/maps.py`, served at /caribbean_map) draws land and lakes from that file and never goes to the
network. This tool makes it: it reads Natural Earth's 1:10m land and 1:50m lakes (public domain, naturalearthdata.com;
the GeoJSON copies at github.com/nvkelso/natural-earth-vector), keeps what falls inside the chart's frame (config
CARIB_*, plus a margin so no coast is cut at the edge), and thins each outline to about a pixel of the chart.

    python tools/maps/build_caribbean_coast.py                  # fetches the two files into logs/natural_earth/
    python tools/maps/build_caribbean_coast.py --src DIR        # or reads ne_10m_land.geojson, ne_50m_lakes.geojson there

Standard library only.
"""
import argparse
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from c1600.sim import config  # noqa: E402

SOURCE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
FILES = {"land": "ne_10m_land.geojson", "lakes": "ne_50m_lakes.geojson"}
OUT = os.path.join(ROOT, "studio", "charts", "caribbean_coast.json")
MARGIN = 1.0          # degrees past the frame, so land runs off the chart instead of ending at its edge
TOLERANCE = 0.02      # degrees: the chart is about 0.03 degrees a pixel
MIN_AREA = 0.004      # square degrees: smaller islets are under a pixel or two


def _clip(ring, xmin, ymin, xmax, ymax):
    """Sutherland-Hodgman: the ring cut to the rectangle (a closed ring in, an open one out)."""
    def cut(pts, inside, cross):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if inside(p):
                if not inside(q):
                    out.append(cross(q, p))
                out.append(p)
            elif inside(q):
                out.append(cross(q, p))
        return out

    def at_x(x):
        return lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))

    def at_y(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

    pts = [tuple(p[:2]) for p in ring[:-1]] if ring and ring[0] == ring[-1] else [tuple(p[:2]) for p in ring]
    for inside, cross in ((lambda p: p[0] >= xmin, at_x(xmin)), (lambda p: p[0] <= xmax, at_x(xmax)),
                          (lambda p: p[1] >= ymin, at_y(ymin)), (lambda p: p[1] <= ymax, at_y(ymax))):
        if not pts:
            break
        pts = cut(pts, inside, cross)
    return pts


def _simplify(pts, tol):
    """Douglas-Peucker on an open ring, iterative."""
    if len(pts) < 4:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        norm = (dx * dx + dy * dy) ** 0.5
        far, idx = -1.0, None
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / norm if norm else ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
            if d > far:
                far, idx = d, i
        if idx is not None and far > tol:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def _area(pts):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2


def _outer_rings(geojson):
    for feat in geojson["features"]:
        g = feat["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
        for poly in polys:
            yield poly[0]


def rings(geojson, box, tol=TOLERANCE, min_area=MIN_AREA):
    out = []
    for ring in _outer_rings(geojson):
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        if max(xs) < box[0] or min(xs) > box[2] or max(ys) < box[1] or min(ys) > box[3]:
            continue
        pts = _simplify(_clip(ring, *box), tol)
        if len(pts) >= 3 and _area(pts) >= min_area:
            out.append([[round(x, 3), round(y, 3)] for x, y in pts])
    return out


def _load(src, name):
    path = os.path.join(src, FILES[name])
    if not os.path.exists(path):
        os.makedirs(src, exist_ok=True)
        print("fetching", SOURCE + FILES[name])
        urllib.request.urlretrieve(SOURCE + FILES[name], path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", default=os.path.join(ROOT, "logs", "natural_earth"))
    args = ap.parse_args(argv)
    box = (config.CARIB_LON_MIN - MARGIN, config.CARIB_LAT_MIN - MARGIN,
           config.CARIB_LON_MAX + MARGIN, config.CARIB_LAT_MAX + MARGIN)
    data = {"about": "The Caribbean chart's land and lakes, [lon, lat] rings, built by tools/maps/build_caribbean_coast.py",
            "source": "Natural Earth 1:10m land and 1:50m lakes (public domain, naturalearthdata.com)",
            "box": list(box), "tolerance": TOLERANCE,
            "land": rings(_load(args.src, "land"), box), "lakes": rings(_load(args.src, "lakes"), box)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, separators=(",", ":"))
        f.write("\n")
    pts = sum(len(r) for r in data["land"] + data["lakes"])
    print("wrote %s: %d land rings, %d lakes, %d points, %d bytes"
          % (os.path.relpath(OUT, ROOT), len(data["land"]), len(data["lakes"]), pts, os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
