# -*- coding: utf-8 -*-
"""
maps.py - Map generation functions
"""
import io
import base64
import matplotlib
try:
    matplotlib.use("Agg")
except Exception:
    pass
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

_MAP_CITIES = {
    "cartagena":   dict(lat=10.390, lon=-75.520, label="Cartagena de Indias", main=True),
    "havana":      dict(lat=23.136, lon=-82.359, label="La Habana",    main=False),
    "portobelo":   dict(lat= 9.553, lon=-79.658, label="Portobelo",    main=False),
    "maracaibo":   dict(lat=10.671, lon=-71.613, label="Maracaibo",    main=False),
    "port_royal":  dict(lat=17.958, lon=-76.861, label="Port Royal",   main=False),
    "veracruz":    dict(lat=19.173, lon=-96.134, label="Veracruz",     main=False),
    "sto_domingo": dict(lat=18.473, lon=-69.931, label="Sto. Domingo", main=False),
}
_MAP_LAT_MIN, _MAP_LAT_MAX =  6.0, 27.0
_MAP_LON_MIN, _MAP_LON_MAX = -98.0, -58.0

def _build_caribbean_map_b64() -> str:
    """
    Return a base64-encoded PNG of the Caribbean map.
    """
    try:
        import contextily as ctx
        from pyproj import Transformer

        tr = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
        xmin, ymin = tr.transform(_MAP_LON_MIN, _MAP_LAT_MIN)
        xmax, ymax = tr.transform(_MAP_LON_MAX, _MAP_LAT_MAX)

        cities = {}
        for k, v in _MAP_CITIES.items():
            cx, cy = tr.transform(v["lon"], v["lat"])
            cities[k] = {**v, "x": cx, "y": cy}

        fig, ax = plt.subplots(figsize=(10, 5.75))
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_axis_off()
        fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

        ctx.add_basemap(ax, source=ctx.providers.CartoDB.PositronNoLabels,
                        crs="EPSG:3857", zoom=6, alpha=1.0)

        ax.add_patch(plt.Rectangle((xmin, ymin), xmax - xmin, ymax - ymin,
                     color="#c9a870", alpha=0.32, zorder=2,
                     transform=ax.transData))
        ax.set_facecolor("#b8c9c0")

        margin = (xmax - xmin) * 0.005
        for lw, col, alpha in [(6, "#5c3d2e", 0.55), (2, "#c9922a", 0.80)]:
            rect = plt.Rectangle(
                (xmin + margin, ymin + margin),
                (xmax - xmin) - 2 * margin,
                (ymax - ymin) - 2 * margin,
                fill=False, edgecolor=col, linewidth=lw, alpha=alpha,
                zorder=7, transform=ax.transData,
            )
            ax.add_patch(rect)

        cx_ocean = tr.transform(-79.5, 14.5)[0]
        cy_ocean = tr.transform(-79.5, 14.5)[1]
        ax.text(cx_ocean, cy_ocean, "MAR  CARIBE",
                ha="center", va="center", fontsize=15,
                color="#2c3e50", alpha=0.18, style="italic",
                fontfamily="serif", zorder=3)

        ax.text(xmin + (xmax - xmin) * 0.02,
                ymin + (ymax - ymin) * 0.04,
                "Anno Domini MDC",
                ha="left", va="bottom", fontsize=5.5,
                fontfamily="serif", color="#5c3d2e", alpha=0.65,
                style="italic", zorder=8)

        dy_main  = (ymax - ymin) * 0.030
        dy_other = (ymax - ymin) * 0.022
        for cid, c in cities.items():
            if c["main"]:
                ax.plot(c["x"], c["y"], "o", color="#8b1a1a", ms=13,
                        mec="#c9922a", mew=2.5, zorder=9)
                ax.plot(c["x"], c["y"], "o", color="#c9922a", ms=5,
                        zorder=10)
                ax.text(c["x"], c["y"] + dy_main, c["label"],
                        ha="center", va="bottom", fontsize=8,
                        fontweight="bold", color="#8b1a1a",
                        fontfamily="serif", zorder=11,
                        bbox=dict(fc="#fdf8ef", alpha=0.75, lw=0.5,
                                  edgecolor="#c9922a", pad=2.0))
            else:
                ax.plot(c["x"], c["y"], "o", color="#4a2c1a", ms=7,
                        mec="#c8a96e", mew=1.5, zorder=9)
                ax.text(c["x"], c["y"] + dy_other, c["label"],
                        ha="center", va="bottom", fontsize=6.5,
                        color="#2c1810", fontfamily="serif", zorder=10,
                        bbox=dict(fc="#fdf8ef", alpha=0.60, lw=0, pad=1.2))

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=140, bbox_inches="tight",
                    facecolor="#d4c9a8", edgecolor="none")
        plt.close(fig)
        buf.seek(0)
        return base64.b64encode(buf.read()).decode("ascii")

    except Exception:
        # Fallback to plain matplotlib
        fig, ax = plt.subplots(figsize=(10, 5.75), facecolor="#c5d2d8")
        ax.set_facecolor("#c5d2d8")
        ax.set_xlim(_MAP_LON_MIN, _MAP_LON_MAX)
        ax.set_ylim(_MAP_LAT_MIN, _MAP_LAT_MAX)
        ax.set_axis_off()
        fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

        land = "#d4b88a"; outline = "#8b6534"
        for pts in [
            [(-100,20),(-97,19.2),(-96.1,19.2),(-94,18.5),(-90,15.5),(-88,15.9),
             (-85,14.3),(-83,9.5),(-79.5,9.0),(-76.5,8.3),(-75.5,10.4),
             (-74,10.5),(-72,11.7),(-67,10.8),(-61.5,10.7),(-60,9.5),
             (-60,5),(-100,5),(-100,20)],
            [(-81,31),(-81,25.5),(-80,24.5),(-81,24.5),(-84,30),(-86,31)],
            [(-85,22),(-82,22.5),(-75,20.5),(-75,20),(-82,20),(-85,21.5)],
            [(-74,20),(-71.5,19.5),(-71,18.5),(-74,18.5)],
            [(-91,21),(-88,21.3),(-87.5,20),(-87,18),(-90,18),(-91,19.5)],
        ]:
            xs, ys = zip(*pts)
            ax.fill(xs, ys, color=land, zorder=2, linewidth=0)
            ax.plot(xs, ys, color=outline, lw=0.6, zorder=3)

        for cx, cy, rx, ry in [(-77.3,18.1,1.4,0.45),(-66.5,18.2,0.9,0.35)]:
            ax.add_patch(mpatches.Ellipse((cx,cy),rx*2,ry*2,color=land,zorder=2))

        for cid, c in _MAP_CITIES.items():
            fc = "#8b1a1a" if c["main"] else "#5c3d2e"
            ec = "#f4d7a0" if c["main"] else "#c8a96e"
            ms = 10 if c["main"] else 6
            ax.plot(c["lon"],c["lat"],"o",color=fc,ms=ms,mec=ec,mew=2.0 if c["main"] else 1.5,zorder=6)
            ax.text(c["lon"],c["lat"]+0.55,c["label"],ha="center",va="bottom",
                    fontsize=7.5 if c["main"] else 6.0,
                    fontweight="bold" if c["main"] else "normal",
                    color=fc,fontfamily="serif",zorder=7)

        ax.text(-79,14,"MAR  CARIBE",ha="center",va="center",fontsize=13,
                color="#2c1810",alpha=0.18,style="italic",fontfamily="serif")
        ax.text(-98.5+0.5,26.0,"Anno Domini MDC",ha="left",va="bottom",fontsize=5.5,
                color="#5c3d2e",alpha=0.65,style="italic",fontfamily="serif")

        buf = io.BytesIO()
        fig.savefig(buf,format="png",dpi=130,bbox_inches="tight",
                    facecolor="#c5d2d8",edgecolor="none")
        plt.close(fig)
        buf.seek(0)
        return base64.b64encode(buf.read()).decode("ascii")


def render_caribbean_map_png() -> bytes:
    """Return raw PNG bytes for the Caribbean map (used by Flask /caribbean_map route)."""
    return base64.b64decode(_build_caribbean_map_b64())
