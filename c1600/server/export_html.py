# -*- coding: utf-8 -*-
"""
c1600/server/export_html.py  --  Cartagena | HTML Report Generator
=============================================================
Called by SimEngine.export_html(path).
Generates a single self-contained HTML file with:
  - Price history chart (Chart.js) — all 6 tracked goods
  - Gold ranking chart (all agents)
  - Volume chart for ALL resources (raw_cotton, indigo, dye, cloth, luxury, foreign)
  - Raw-materials flow chart (upstream supply: cotton, indigo, dye, thread)
  - Gini & equality chart
  - Final Snapshot: agent table + market prices table
  - Event chronicle
  - Interactive turn viewer with per-resource trade breakdown
  - colonial aesthetic (parchment, Cinzel, dark wood)
"""

from __future__ import annotations
import json
import io
import base64
import html as _html
import math
import os
import random
import re
from typing import List
from c1600.sim import config
from c1600.map.maps import _build_caribbean_map_b64



def _js(obj, **kw) -> str:
    """JSON for a <script> block. A model's words are in the log; a "<" left as it is
    could close the block and be read as markup by whoever opens the report."""
    return json.dumps(obj, **kw).replace("<", "\\u003c")


def _build_city_svg(town, governor, agents: list) -> str:
    """Return a procedurally generated SVG map of the city."""
    # Dimensions
    width, height = 800, 500
    tier = town.city_tier
    random.seed(f"cartagena-{tier}")

    # Colors and styles
    styles = {
        "water": "#b8c9c0",
        "land":  "var(--parchment2)",
        "bld":   "var(--wood-light)",
        "bld_stroke": "var(--ink-light)",
        "text":  "var(--ink)",
        "ship":  "#5c3d2e",
        "ship_mast": "#2c1810",
        "plaza": "#d4b88a",
    }

    svg_parts = [
        f'<svg width="100%" viewBox="0 0 {width} {height}" style="background-color: {styles["land"]}; border: 1px solid var(--border);">',
        "<defs><style>"
        ".bld:hover { stroke: var(--gold); stroke-width: 2; cursor: pointer; }"
        ".label { font-family: Cinzel, serif; font-size: 10px; fill: var(--ink); text-anchor: middle; }"
        "</style></defs>"
    ]

    # --- ZONES ---
    port_y = height - 80
    plaza_x, plaza_y, plaza_w, plaza_h = 350, 200, 100, 80

    # Water for the port
    svg_parts.append(f'<rect x="0" y="{port_y}" width="{width}" height="80" fill="{styles["water"]}" />')
    svg_parts.append(f'<text x="10" y="{height - 10}" font-family="Cinzel, serif" font-size="14" fill="{styles["text"]}" style="opacity:0.5">Puerto de Cartagena</text>')

    # Plaza
    svg_parts.append(f'<rect x="{plaza_x}" y="{plaza_y}" width="{plaza_w}" height="{plaza_h}" fill="{styles["plaza"]}" stroke="{styles["bld_stroke"]}" />')
    svg_parts.append(f'<text x="{plaza_x + plaza_w/2}" y="{plaza_y + plaza_h/2 + 4}" class="label">Plaza Mayor</text>')

    # --- BUILDINGS ---
    # Generate a set of occupied grid cells
    occupied_cells = set()
    def get_pos(zone, b_w, b_h):
        max_tries = 50
        for _ in range(max_tries):
            if zone == "port":
                x = random.randint(20, width - 200)
                y = random.randint(port_y - 40, port_y - 25)
            elif zone == "city":
                 x = random.randint(20, width - b_w - 20)
                 y = random.randint(20, port_y - b_h - 10)
            cell = (x // 20, y // 20)
            if cell not in occupied_cells:
                occupied_cells.add(cell)
                return x, y
        return None, None # Could not find a free spot

    # Draw Governor's buildings (church, etc.)
    # Simple representation for now
    gov_buildings = ["Cathedral", "Governor's Mansion"]
    for i, name in enumerate(gov_buildings):
        b_w, b_h = 50 + i*10, 40 + i*10
        x,y = plaza_x + 110 + i*70, plaza_y + 10
        if x and y:
            svg_parts.append(f'<rect x="{x}" y="{y}" width="{b_w}" height="{b_h}" fill="{styles["bld"]}" stroke="{styles["bld_stroke"]}" class="bld"><title>{name}</title></rect>')


    # Draw houses based on population
    num_houses = town.population // (150 - tier * 10)
    for i in range(num_houses):
        b_w, b_h = random.randint(12, 18), random.randint(12, 18)
        x, y = get_pos("city", b_w, b_h)
        if x and y:
            svg_parts.append(f'<rect x="{x}" y="{y}" width="{b_w}" height="{b_h}" fill="{styles["bld"]}" stroke="{styles["bld_stroke"]}" class="bld"><title>Residencia</title></rect>')

    # Draw agent buildings
    # archetype lives on agent.profile.archetype (Casa) or agent.archetype (Merchant)
    for agent in agents:
        for building in getattr(agent, 'buildings', []):
            b_w, b_h = 25, 25
            x, y = get_pos("city", b_w, b_h)
            if x and y:
                _profile   = getattr(agent, 'profile', None)
                _archetype = (
                    getattr(_profile, 'archetype', None)
                    or getattr(agent, 'archetype', '')
                )
                color = _color(_archetype)
                svg_parts.append(f'<rect x="{x}" y="{y}" width="{b_w}" height="{b_h}" fill="{color}" stroke="{styles["bld_stroke"]}" class="bld"><title>{agent.name} - {building.building_type}</title></rect>')

    # --- PORT ---
    num_ships = 2 + tier
    for i in range(num_ships):
        s_w, s_h = 40, 15
        x, y = get_pos("port", s_w, s_h)
        if x and y:
            # Ship hull
            svg_parts.append(f'<path d="M {x} {y} l {s_w} 0 l -5 {s_h} l -30 0 z" fill="{styles["ship"]}" stroke="{styles["ship_mast"]}" />')
            # Masts
            svg_parts.append(f'<rect x="{x + s_w/2 - 1}" y="{y-20}" width="2" height="20" fill="{styles["ship_mast"]}" />')
            svg_parts.append(f'<rect x="{x + s_w/4 - 1}" y="{y-15}" width="2" height="15" fill="{styles["ship_mast"]}" />')

    svg_parts.append("</svg>")
    return "".join(svg_parts)


# Agent type colour palette  (CSS hex)
# Keys match AgentProfile.archetype values from both make_preset() and from_params()
AGENT_COLORS = {
    # Preset archetypes (engine roster)
    "Aggressive Speculator": "#c0392b",
    "Efficient Producer":    "#2980b9",
    "Royal Monopolist":      "#8e44ad",
    "Smuggler":              "#16a085",
    "Cautious Merchant":     "#d35400",
    "Grande Hacienda":       "#27ae60",
    "Pequeño Agricultor":    "#f39c12",
    "Indigo Specialist":     "#1abc9c",
    # Quadrant-derived archetypes (from_params — bodegas, merchants)
    "Opportunistic Trader":  "#7f8c8d",
}

def _color(archetype: str) -> str:
    return AGENT_COLORS.get(archetype, "#888")


def _convent_card(log: list):
    """The convent's card for the city tab (censos.report): its fund and what is lent out over the run, the totals,
    the censos still open and the remates not sold. A building in an open remate belongs to no house, so this is the
    only place the report shows it. Returns (the card's HTML, the chart's script); a short note and no script with
    censos off. The script is kept here, not in build_html, so that function does not grow (the crew's acknowledged item K10)."""
    from c1600.systems import censos as _censos
    r = _censos.report(log)
    title = '<div class="section-title">Censos del Convento</div>'
    if r is None:
        return ('<div class="card">' + title + '<div style="font-size:0.8rem;color:var(--ink-light);font-style:italic">'
                'Sin censos en esta partida.</div></div>'), ""
    esc, t = _html.escape, r["totals"]
    row = 'padding:0.25rem 0;border-bottom:1px solid var(--border);font-size:0.78rem'
    note = '<div style="font-size:0.8rem;color:var(--ink-light);font-style:italic">{}</div>'
    head = ('<div style="font-family:Cinzel,serif;font-size:0.72rem;letter-spacing:0.1em;color:var(--wood-light);'
            'margin:1rem 0 0.6rem">{}</div>')
    censos_html = "".join(
        f'<div style="{row}">{esc(c["house"])} — {esc(c["place"])}: <b>{float(c["principal"]):.0f}</b> PoE'
        + (f' · <span style="color:#c0392b">{float(c["arrears"]):.0f} sin pagar</span>' if _censos.in_arrears(c) else "")
        + '</div>' for c in r["censos"]) or note.format("Ningún censo abierto.")
    remates_html = "".join(
        f'<div style="{row}">{_censos.REMATE}{m["id"]}: {esc(m["place"])} que fue de {esc(m["from"])} · postura '
        f'{float(m["floor"]):.0f} · '
        + (f'se pregona hasta el turno {m["closes"]} ({m["bids"]} puja{"" if m["bids"] == 1 else "s"})'
           if m["status"] == "open" else f'sin postor; se pregona otra vez en el turno {m["next_cry"]}')
        + '</div>' for m in r["remates"]) or note.format("Ningún remate abierto.")
    card = (
        '<div class="card">' + title
        + '<p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1rem;font-style:italic">'
        f'{esc(r["lender"])} presta contra un edificio; lo que no se paga, lo toma y lo vende en remate.</p>'
        f'<div style="font-size:0.8rem;margin-bottom:0.8rem">Fondo: <b>{r["fund"]:.0f} PoE</b> · Prestado: '
        f'<b>{r["lent_out"]:.0f} PoE</b> en {r["open"]} censo{"" if r["open"] == 1 else "s"} '
        f'({r["in_arrears"]} con atrasos) · Turno {r["turn"]}</div>'
        f'<div style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1rem">En la partida: prestado {t["lent"]:.0f}, '
        f'redimido {t["redeemed"]:.0f}, réditos {t["interest"]:.0f} (clero {t["clergy"]:.0f}, obras de la iglesia '
        f'{t["works"]:.0f}); tomados {t["seized"]:.0f}, vendidos en remate por {t["sold"]:.0f} ({t["to_owners"]:.0f} '
        f'a los antiguos dueños); el fondo perdió {t["loss"]:.0f}.</div>'
        '<div class="chart-title">Fondo y prestado (PoE)</div>'
        '<div class="chart-wrap"><canvas id="conventChart"></canvas></div>'
        + head.format("CENSOS ABIERTOS") + censos_html
        + head.format("REMATES SIN VENDER") + remates_html + '</div>')
    script = (
        '// the fund of the convent and what it has lent out (censos)\n'
        'const CONVENT_SERIES = ' + _js(r["series"]) + ';\n'
        'if (document.getElementById("conventChart")) _mkChart(document.getElementById("conventChart"), {\n'
        '  type: "line",\n'
        '  data: { labels: CONVENT_SERIES.map(p => p.turn), datasets: [\n'
        '    { label: "Fondo del convento", data: CONVENT_SERIES.map(p => p.fund), borderColor: "#7d5a8c",\n'
        '      backgroundColor: "rgba(125,90,140,0.12)", borderWidth: 2, pointRadius: 0, fill: true, tension: 0.2 },\n'
        '    { label: "Prestado en censos", data: CONVENT_SERIES.map(p => p.lent_out), borderColor: "#c9922a",\n'
        '      borderWidth: 2, pointRadius: 0, fill: false, tension: 0.2 } ] },\n'
        '  options: { ...baseOpts, scales: { x: { ...baseOpts.scales.x }, y: { ...baseOpts.scales.y, min: 0 } } }\n'
        '});\n')
    return card, script


_STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "static")


def _fill_report(values: dict) -> str:
    """static/report.html with each @@name@@ replaced by format(values[name], ""), in one pass, so that a value that
    holds text from the run (a house's name, an event) is never read as a marker. The report's styles and script,
    static/report.css and report.js, go in at @@report_css@@ and @@report_js@@: the report stays one file."""
    def read(name):
        with open(os.path.join(_STATIC, name), encoding="utf-8") as f:
            return f.read()
    values = dict(values, report_css=read("report.css"), report_js=read("report.js"))
    return re.sub(r"@@(\w+)@@", lambda m: format(values[m.group(1)], ""), read("report.html"))


def build_html(log: list, agents: list, market, town, governor) -> str:
    """Return complete self-contained HTML string for this run.

    Two-tab layout:
      Tab 1 — ECONOMÍA : prices, volumes, labour, capital/land, agent table,
                         market prices, price heatmap, money flows
      Tab 2 — GOBERNADOR: treasury & spending charts, Gini, merchant analysis,
                           event chronicle, turn-by-turn viewer, control panel
    """

    # ── City SVG Map ──────────────────────────────────────────────────
    _city_svg_html = _build_city_svg(town, governor, agents)

    # ── Serialize data for JS ──────────────────────────────────────────
    turns      = [t["turn"] for t in log]
    n_turns    = len(turns)

    # Price series — all four chains: textiles + spirits + tobacco + cacao
    price_resources  = [
        "raw_cotton", "cloth", "clothing",
        "sugar_cane", "molasses", "rum",
        "tobacco_leaf", "cured_tobacco", "cigars",
        "cacao_beans", "cacao_paste", "chocolate",
    ]
    price_labels_map = {
        "raw_cotton":    "Algodón Crudo",
        "cloth":         "Paño",
        "clothing":      "Ropa",
        "sugar_cane":    "Caña de Azúcar",
        "molasses":      "Melaza",
        "rum":           "Ron",
        "tobacco_leaf":  "Hoja de Tabaco",
        "cured_tobacco": "Tabaco Curado",
        "cigars":        "Cigarros",
        "cacao_beans":   "Cacao en Grano",
        "cacao_paste":   "Pasta de Cacao",
        "chocolate":     "Chocolate",
    }
    res_colors_map = {
        "raw_cotton": "#c8a96e",
        "cloth":         "#7b5e3a",
        "clothing":      "#8e44ad",
        "sugar_cane":    "#e8c56a",
        "molasses":      "#8b4513",
        "rum":           "#c0392b",
        "tobacco_leaf":  "#556b2f",   # dark olive green
        "cured_tobacco": "#8b6914",   # dark golden
        "cigars":        "#2e8b57",   # sea green
        "cacao_beans":   "#6b3a2a",   # deep brown
        "cacao_paste":   "#5c3317",   # dark chocolate
        "chocolate":     "#3b1f0f",   # near-black brown
    }
    price_series = {
        r: [round(t["market"].get(r, 0), 2) for t in log]
        for r in price_resources
    }

    agent_names      = [a["name"] for a in log[0]["agents"]]
    agent_archetypes = {a["name"]: a["archetype"] for a in log[0]["agents"]}

    gold_series = {
        ag["name"]: [round(t["agents"][i]["gold"], 1) for t in log]
        for i, ag in enumerate(log[0]["agents"])
    }

    # Final ranking
    final_agents = sorted(log[-1]["agents"], key=lambda a: a["gold"], reverse=True)

    # Crown stats
    final_gov = log[-1]["governor"]
    total_tax  = log[-1]["town"]["tax_collected"]

    # Events flat list
    all_events = []
    for t in log:
        for ev in t["events"]:
            all_events.append({"turn": t["turn"], **ev})

    # ── Volume series — ALL resources (all four chains) ────────────────
    vol_resources  = [
        "raw_cotton", "cloth", "clothing",
        "sugar_cane", "molasses", "rum",
        "tobacco_leaf", "cured_tobacco", "cigars",
        "cacao_beans", "cacao_paste", "chocolate",
    ]
    vol_labels = [
        "Algodón Crudo", "Paño", "Ropa",
        "Caña Azúcar", "Melaza", "Ron",
        "Hoja Tabaco", "Tabaco Curado", "Cigarros",
        "Cacao Grano", "Pasta Cacao", "Chocolate",
    ]
    vol_colors = [
        "#c8a96e", "#7b5e3a", "#8e44ad",
        "#e8c56a", "#8b4513", "#c0392b",
        "#556b2f", "#8b6914", "#2e8b57",
        "#6b3a2a", "#5c3317", "#3b1f0f",
    ]

    volume_series = {
        r: [round(sum(tr["qty"] for tr in tl["trades"] if tr["resource"] == r), 1)
            for tl in log]
        for r in vol_resources
    }

    # Raw-materials upstream chart (all four chains)
    upstream_res    = ["raw_cotton", "sugar_cane", "tobacco_leaf", "cacao_beans"]
    upstream_labels = ["Algodón Crudo", "Caña de Azúcar", "Hoja de Tabaco", "Cacao en Grano"]
    upstream_colors = ["#c8a96e", "#e8c56a", "#556b2f", "#6b3a2a"]

    # ── Workers time series (per agent, weavers / residents) ───────────
    # Series of [workers, worker_cap, capital, land] per turn for each agent
    worker_series = {}
    worker_cap_series = {}
    capital_series = {}
    land_series = {}
    for i, ag in enumerate(log[0]["agents"]):
        name = ag["name"]
        worker_series[name]     = [t["agents"][i]["workers"]                                   for t in log]
        worker_cap_series[name] = [t["agents"][i].get("worker_cap", t["agents"][i]["workers"]) for t in log]
        capital_series[name]    = [t["agents"][i].get("capital", 0.0)                          for t in log]
        land_series[name]       = [t["agents"][i].get("land", 0)                               for t in log]

    # Labour utilisation per turn
    labour_util_series = []
    for tl in log:
        tw   = tl.get("town", {})
        pool = tw.get("labour_pool", 2800)
        avail = tw.get("available_workers", pool)
        labour_util_series.append(round((pool - avail) / max(1, pool) * 100, 2))

    # ── Agent final stats (gold, workers, worker_cap, avg_rev, peak) ────
    agent_stats = []
    for ag in final_agents:
        agent_obj = next((a for a in agents if a.name == ag["name"]), None)
        avg_rev = 0.0
        peak    = 0.0
        if agent_obj:
            if getattr(agent_obj, "revenue_history", None):
                avg_rev = sum(agent_obj.revenue_history) / len(agent_obj.revenue_history)
            if getattr(agent_obj, "gold_history", None):
                peak = max(agent_obj.gold_history)
        # Build inventory summary (non-zero items only)
        inv = {k: round(v, 1) for k, v in ag.get("inventory", {}).items() if v > 0.05}
        # Merchant cargo summary (total deliveries + revenue)
        total_deliveries = 0
        total_trade_rev  = 0.0
        if agent_obj:
            rev_log = getattr(agent_obj, "_revenue_log", [])
            total_deliveries = len(rev_log)
            total_trade_rev  = round(sum(e.get("revenue", 0) for e in rev_log), 1)
        agent_stats.append({
            "name":            ag["name"],
            "gold":            round(ag["gold"], 1),
            "workers":         ag.get("workers", 0),
            "worker_cap":      ag.get("worker_cap", ag.get("workers", 0)),
            "capital":         round(ag.get("capital", 0.0), 1),
            "land":            ag.get("land", 0),
            "cargo_count":     ag.get("cargo_count", 0),
            "cargo_value":     round(ag.get("cargo_value", 0.0), 1),
            "deliveries":      total_deliveries,
            "trade_revenue":   total_trade_rev,
            "bankrupt":        ag.get("bankrupt", False),
            "no_building":     (not ag.get("bankrupt") and ag.get("agent_type") != "merchant"
                                and isinstance(ag.get("buildings"), list) and not ag["buildings"]),
            "archetype":       ag["archetype"],
            "avg_rev":         round(avg_rev, 1),
            "peak":            round(peak, 1),
            "inventory":       inv,
        })

    # ── Market final prices with delta from base ────────────────────────
    from c1600.sim.resources import BASE_PRICES
    market_table = []
    for r, p in market.price_snapshot().items():
        base  = BASE_PRICES.get(r, p)
        delta = round(((p - base) / base) * 100, 1) if base else 0.0
        vol_total = round(sum(volume_series.get(r, [0])), 1)
        market_table.append({
            "resource": r,
            "base":     round(base, 2),
            "final":    round(p, 2),
            "delta":    delta,
            "vol_total": vol_total,
        })

    # ── Serialize for JS ───────────────────────────────────────────────
    log_json          = _js(log, separators=(",", ":"), default=str)
    agents_meta_json  = _js({
        a["name"]: {
            "archetype":  a["archetype"],
            "agent_type": a.get("agent_type", "resident"),
            "color":      _color(a["archetype"])
        }
        for a in log[0]["agents"]
    })
    agent_stats_json  = _js(agent_stats)
    market_table_json = _js(market_table)

    # Worker chart — weavers only: resident type WITH a worker_cap > 0
    # Excludes merchants (resident but worker_cap=0) and farmers (agent_type="farmer")
    worker_agent_names = [
        ag["name"] for ag in log[0]["agents"]
        if (ag.get("agent_type") == "resident"
            and max(worker_cap_series[ag["name"]]) > 0)
    ]
    worker_datasets = _js([
        {
            "label":           name,
            "data":            worker_series[name],
            "borderColor":     _color(agent_archetypes[name]),
            "backgroundColor": "transparent",
            "borderWidth": 2, "tension": 0.3, "pointRadius": 1,
            "borderDash":      [],
        }
        for name in worker_agent_names
    ])
    worker_cap_datasets = _js([
        {
            "label":           name + " (cap)",
            "data":            worker_cap_series[name],
            "borderColor":     _color(agent_archetypes[name]),
            "backgroundColor": "transparent",
            "borderWidth": 1, "tension": 0.0, "pointRadius": 0,
            "borderDash":      [5, 3],
        }
        for name in worker_agent_names
    ])
    labour_util_json = _js(labour_util_series)

    # Capital datasets — weavers only
    capital_datasets = _js([
        {
            "label":           name,
            "data":            capital_series[name],
            "borderColor":     _color(agent_archetypes[name]),
            "backgroundColor": "transparent",
            "borderWidth": 2, "tension": 0.4, "pointRadius": 1,
        }
        for name in worker_agent_names
        if max(capital_series[name]) > 0   # only show if agent actually invested
    ])

    # Land datasets — farmers only
    farmer_agent_names = [
        ag["name"] for ag in log[0]["agents"]
        if ag.get("agent_type") == "farmer"
    ]
    land_datasets = _js([
        {
            "label":           name,
            "data":            land_series[name],
            "borderColor":     _color(agent_archetypes.get(name, "")),
            "backgroundColor": "transparent",
            "borderWidth": 2, "tension": 0.2, "pointRadius": 1,
            "stepped":         "before",
        }
        for name in farmer_agent_names
    ])


    price_datasets = _js([
        {
            "label":           price_labels_map.get(r, r),
            "data":            price_series[r],
            "borderColor":     res_colors_map.get(r, "#888"),
            "backgroundColor": res_colors_map.get(r, "#888") + "22",
            "borderWidth": 2, "tension": 0.3, "pointRadius": 2,
        }
        for r in price_resources
    ])

    gold_datasets = _js([
        {
            "label":           name,
            "data":            gold_series[name],
            "borderColor":     _color(agent_archetypes[name]),
            "backgroundColor": "transparent",
            "borderWidth": 2, "tension": 0.3, "pointRadius": 1,
        }
        for name in agent_names
    ])

    all_vol_datasets = _js([
        {
            "label":           vol_labels[i],
            "data":            volume_series[r],
            "borderColor":     vol_colors[i],
            "backgroundColor": vol_colors[i] + "18",
            "fill":            False,
            "borderWidth": 2, "tension": 0.3, "pointRadius": 1,
        }
        for i, r in enumerate(vol_resources)
    ])

    upstream_datasets = _js([
        {
            "label":           upstream_labels[i],
            "data":            volume_series[r],
            "borderColor":     upstream_colors[i],
            "backgroundColor": upstream_colors[i] + "30",
            "fill":            True,
            "borderWidth": 2, "tension": 0.3, "pointRadius": 1,
        }
        for i, r in enumerate(upstream_res)
    ])

    gini_series   = [round(tl["governor"]["gini"], 4)     for tl in log]
    equal_series  = [round(tl["governor"]["equality"], 4) for tl in log]
    gini_datasets = _js([
        {"label": "Gini",     "data": gini_series,  "borderColor": "#c0392b",
         "backgroundColor": "transparent", "tension": 0.3, "borderWidth": 2, "pointRadius": 1},
        {"label": "Igualdad", "data": equal_series, "borderColor": "#27ae60",
         "backgroundColor": "transparent", "tension": 0.3, "borderWidth": 2, "pointRadius": 1},
    ])

    bar_labels = _js([a["name"] for a in final_agents])
    bar_data   = _js([round(a["gold"], 1) for a in final_agents])
    bar_colors = _js([_color(a["archetype"]) for a in final_agents])

    turns_json = _js(turns)

    # Total volumes summary string for header
    total_cloth_vol = int(sum(volume_series.get("clothing", [0])))
    total_transactions = sum(len(t["trades"]) for t in log)

    # ── Governor time series (treasury, spending, tax rate) ────────────
    gov_treasury_series  = [round(tl["governor"].get("treasury",   0), 1) for tl in log]
    gov_guards_series    = [round(tl["governor"].get("guards_spend",   0), 1) for tl in log]
    gov_patrols_series   = [round(tl["governor"].get("patrols_spend",  0), 1) for tl in log]
    gov_sanit_series     = [round(tl["governor"].get("sanitation_spend",0), 1) for tl in log]
    gov_housing_series   = [round(tl["governor"].get("housing_spend",   0), 1) for tl in log]
    gov_customs_series   = [round(tl["governor"].get("customs_revenue", 0), 2) for tl in log]
    gov_tax_series       = [round(tl["governor"].get("tax_rate", 0.04) * 100, 2) for tl in log]

    # ── Ciudad: population, housing, happiness series ─────────────────
    pop_series        = [tl["town"]["population"]              for tl in log]
    capacity_series   = [tl["town"]["housing_capacity"]        for tl in log]
    tier_series       = [tl["town"]["city_tier"]               for tl in log]
    happiness_series  = [round(tl["town"]["happiness"], 3)     for tl in log]
    poor_hap_series   = [round(tl["town"]["strata_happiness"].get("poor",   0.70), 3) for tl in log]
    middle_hap_series = [round(tl["town"]["strata_happiness"].get("middle", 0.70), 3) for tl in log]
    high_hap_series   = [round(tl["town"]["strata_happiness"].get("high",   0.70), 3) for tl in log]
    build_fund_series = [round(tl["governor"].get("housing_build_fund", 0), 1)        for tl in log]

    # Growth conditions for the final turn (for checklist display)
    _ftgov  = log[-1]["governor"]
    _fttown = log[-1]["town"]
    _gc_solvent  = _ftgov.get("treasury", 0) > (0.20 * 200.0)   # > reserve floor
    _gc_happy    = _fttown.get("happiness", 0) > 0.65
    _gc_housed   = _fttown.get("housing_capacity", 0) > _fttown.get("population", 0)
    _gc_balanced = True   # Phase C+: wire real trade balance

    # Growth condition colours
    _gc_solvent_color  = "var(--green)" if _gc_solvent  else "var(--red)"
    _gc_happy_color    = "var(--green)" if _gc_happy    else "var(--red)"
    _gc_housed_color   = "var(--green)" if _gc_housed   else "var(--red)"
    _gc_balanced_color = "var(--green)" if _gc_balanced else "var(--red)"

    # Happiness colours per stratum
    _poor_hap_color = "var(--green)" if _fttown.get("strata_happiness", {}).get("poor",   0.70) >= 0.65 else "var(--red)"
    _mid_hap_color  = "var(--green)" if _fttown.get("strata_happiness", {}).get("middle", 0.70) >= 0.65 else "var(--red)"
    _high_hap_color = "var(--green)" if _fttown.get("strata_happiness", {}).get("high",   0.70) >= 0.65 else "var(--red)"

    # Housing cost of next building tier (for build queue progress)
    _hbf_final  = _ftgov.get("housing_build_fund", 0)
    _hbc_next   = 200.0   # Casas Comunes default cost
    _hbf_pct    = int(min(100, round(_hbf_final / _hbc_next * 100)))

    # Tier progress bar (HTML fragment)
    _t_curr = log[-1]["town"]["city_tier"]
    _p_curr = log[-1]["town"]["population"]
    _tier_thresholds = [1500, 4000, 8000, 15000, 25000]
    _tier_next_names = ["Villa", "Ciudad", "Ciudad Mayor", "Metrópoli", "—"]
    _t_next_name = _tier_next_names[min(_t_curr, 4)]
    _t_next_pop  = _tier_thresholds[min(_t_curr, 4)]
    _t_pct       = int(min(100, round(_p_curr / _t_next_pop * 100)))
    _tier_progress_html = (
        f'<div style="font-size:0.75rem;color:var(--ink-light);margin-bottom:0.4rem">'
        f'Próximo nivel: <b>{_t_next_name}</b> a {_t_next_pop:,} hab.</div>'
        f'<div style="background:var(--parchment2);border:1px solid var(--border);border-radius:4px;height:18px;overflow:hidden">'
        f'<div style="height:100%;background:var(--gold);width:{_t_pct}%"></div>'
        f'</div>'
        f'<div style="display:flex;justify-content:space-between;font-size:0.7rem;color:var(--ink-light);margin-top:0.2rem">'
        f'<span>0</span><span style="color:var(--gold)">{_t_pct}% al siguiente</span><span>{_t_next_pop:,}</span>'
        f'</div>'
    ) if _t_curr < 4 else '<div style="font-size:0.8rem;color:var(--gold);font-style:italic">Ciudad en su máximo esplendor.</div>'

    # Built structures HTML
    _built_structs = _ftgov.get("built_structures", [])
    _built_structures_html = (
        "<div style='font-size:0.8rem;color:var(--ink-light);font-style:italic'>Ninguna en este ciclo.</div>"
        if not _built_structs else
        "".join(
            f'<div style="padding:0.25rem 0;border-bottom:1px solid var(--border);font-size:0.78rem">'
            f'<span style="color:var(--gold)">⌂</span> {s.get("tier","?").replace("_"," ").title()} '
            f'— +{s.get("capacity",0)} plazas · Turno {s.get("turn","?")}</div>'
            for s in _built_structs
        )
    )

    _convent_html, _convent_script = _convent_card(log)          # the convent's book (censos.py)

    # Player controls initial values (from last applied directives)
    _last_dir    = _ftgov.get("directives", {})
    _cap_guards  = _ftgov.get("guards_spend",   10.0)
    _cap_patrols = _ftgov.get("patrols_spend",  10.0)
    _cap_sanit   = _ftgov.get("sanitation_spend", 5.0)
    _cap_housing = _ftgov.get("housing_spend",    5.0)
    _tax_pct     = round(_ftgov.get("tax_rate", 0.04) * 100, 1)
    _import_tariffs = _last_dir.get("import_tariffs", {})

    # ── Generate tariff inputs for ALL FOB goods, grouped by chain ────────
    _CHAIN_GROUPS_EXPORT = [
        ("Textiles",  ["raw_cotton",    "cloth",         "clothing"      ]),
        ("Rones",     ["sugar_cane",    "molasses",      "rum"           ]),
        ("Tabaco",    ["tobacco_leaf",  "cured_tobacco", "cigars"        ]),
        ("Cacao",     ["cacao_beans",   "cacao_paste",   "chocolate"     ]),
        ("Cereales",  ["grain",         "flour",         "bread"         ]),
        ("Carne",     ["livestock",     "cured_meat",    "sausages"      ]),
        ("Pesca",     ["fresh_fish",    "salted_fish",   "smoked_fish"   ]),
        ("Tinturas",  ["raw_indigo",    "indigo_cake",   "indigo_dye"    ]),
        ("Medicina",  ["quinine_bark",  "dried_quina",   "quina_extract" ]),
        ("Metales",   ["gold_dust",     "gold_bar",      "gold_coin",
                       "iron_ore",      "iron_ingots",   "tools"         ]),
        ("Lujo",      ["fine_linen",    "wine_cask",     "paper_bundle"  ]),
        ("Construcción", ["timber_log", "cut_timber", "clay", "fired_brick",
                          "teja", "piedra", "cal"]),
    ]
    _GOOD_NAMES_EXPORT = {
        "raw_cotton":"Algodón crudo","cloth":"Tela","clothing":"Ropa",
        "sugar_cane":"Caña de azúcar","molasses":"Melaza","rum":"Ron",
        "tobacco_leaf":"Hoja tabaco","cured_tobacco":"Tabaco curado","cigars":"Cigarros",
        "cacao_beans":"Granos cacao","cacao_paste":"Pasta cacao","chocolate":"Chocolate",
        "grain":"Grano","flour":"Harina","bread":"Pan",
        "livestock":"Ganado","cured_meat":"Carne curada","sausages":"Embutidos",
        "fresh_fish":"Pescado fresco","salted_fish":"Pescado salado","smoked_fish":"Pesc. ahumado",
        "raw_indigo":"Índigo crudo","indigo_cake":"Índigo cake","indigo_dye":"Tinte índigo",
        "quinine_bark":"Corteza quina","dried_quina":"Quina seca","quina_extract":"Extracto quina",
        "gold_dust":"Polvo de oro","gold_bar":"Barra de oro","gold_coin":"Moneda de oro",
        "iron_ore":"Mineral hierro","iron_ingots":"Lingotes hierro","tools":"Herramientas",
        "fine_linen":"Lino fino","wine_cask":"Tonel de vino","paper_bundle":"Resma papel",
        "timber_log":"Troncos","cut_timber":"Madera serrada","clay":"Arcilla","fired_brick":"Ladrillo cocido",
        "piedra":"Piedra coralina","cal":"Cal","teja":"Teja","water":"Agua",
    }
    _tariff_inputs_html_parts = []
    for _chain_lbl, _chain_goods in _CHAIN_GROUPS_EXPORT:
        _tariff_inputs_html_parts.append(
            f'<div style="grid-column:1/-1;font-family:Cinzel,serif;font-size:0.62rem;'
            f'letter-spacing:.07em;color:var(--wood-light);margin-top:.5rem;'
            f'border-bottom:1px dotted var(--border);padding-bottom:.15rem">'
            f'{_chain_lbl}</div>'
        )
        for _g in _chain_goods:
            if _g not in config.FOB_PRICES:
                continue
            _val = round(_import_tariffs.get(_g, 0.0) * 100)
            _lbl = _GOOD_NAMES_EXPORT.get(_g, _g)
            _tariff_inputs_html_parts.append(
                f'<div><label style="display:block;font-size:0.68rem;color:var(--ink-light);'
                f'margin-bottom:.15rem">{_lbl}</label>'
                f'<input type="number" id="tariff_{_g}" min="0" max="150" step="5" value="{_val}" '
                f'style="width:100%;padding:.25rem;border:1px solid var(--border);'
                f'background:var(--parchment);font-family:inherit;font-size:0.75rem"></div>'
            )
    _tariff_all_html = '\n'.join(_tariff_inputs_html_parts)

    pop_json       = _js(pop_series)
    capacity_json  = _js(capacity_series)
    happiness_json = _js({
        "overall": happiness_series,
        "poor":    poor_hap_series,
        "middle":  middle_hap_series,
        "high":    high_hap_series,
    })
    build_fund_json = _js(build_fund_series)

    gov_treasury_json = _js(gov_treasury_series)
    gov_spending_json = _js([
        {"label": "Guardias",  "data": gov_guards_series,   "backgroundColor": "#c0392b88",
         "borderColor": "#c0392b", "borderWidth": 1},
        {"label": "Patrullas", "data": gov_patrols_series,  "backgroundColor": "#2980b988",
         "borderColor": "#2980b9", "borderWidth": 1},
        {"label": "Sanidad",   "data": gov_sanit_series,    "backgroundColor": "#27ae6088",
         "borderColor": "#27ae60", "borderWidth": 1},
        {"label": "Vivienda",  "data": gov_housing_series,  "backgroundColor": "#c9922a88",
         "borderColor": "#c9922a", "borderWidth": 1},
    ])
    gov_tax_json = _js(gov_tax_series)

    # ── Money flows: gold delta per agent per turn ─────────────────────
    money_flow_datasets = []
    for name in agent_names:
        series = gold_series[name]
        delta  = [0.0] + [round(series[i] - series[i-1], 1) for i in range(1, len(series))]
        color  = _color(agent_archetypes[name])
        money_flow_datasets.append({
            "label":           name,
            "data":            delta,
            "borderColor":     color,
            "backgroundColor": color + "30",
            "fill":            False,
            "borderWidth":     1,
            "tension":         0.3,
            "pointRadius":     0,
        })
    money_flow_json = _js(money_flow_datasets)

    # ── Price heatmap: normalize each resource price vs base ───────────
    from c1600.sim.resources import BASE_PRICES as _bp_heat
    heatmap_resources = [
        "raw_cotton", "cloth", "clothing",
        "sugar_cane", "molasses", "rum",
        "tobacco_leaf", "cured_tobacco", "cigars",
        "cacao_beans", "cacao_paste", "chocolate",
    ]
    heatmap_labels_es = {
        "raw_cotton":    "Algodón",
        "cloth":         "Paño",
        "clothing":      "Ropa",
        "sugar_cane":    "Caña Azúcar",
        "molasses":      "Melaza",
        "rum":           "Ron",
        "tobacco_leaf":  "Hoja Tabaco",
        "cured_tobacco": "Tabaco Curado",
        "cigars":        "Cigarros",
        "cacao_beans":   "Cacao Grano",
        "cacao_paste":   "Pasta Cacao",
        "chocolate":     "Chocolate",
    }
    # Normalize: 0 = at/below base, 1 = 100%+ above base
    # We pass the raw ratio (price/base) for JS to compute color
    heatmap_ratios = {}
    for r in heatmap_resources:
        base_p  = _bp_heat.get(r, 1.0)
        series  = [tl["market"].get(r, base_p) for tl in log]
        heatmap_ratios[r] = [round(p / base_p, 3) for p in series]
    heatmap_json = _js({
        "resources": heatmap_resources,
        "labels":    [heatmap_labels_es.get(r, r) for r in heatmap_resources],
        "turns":     turns,
        "ratios":    heatmap_ratios,
    })


    # ── Faction computation (Hacendados / Industriales / Comerciantes) ──
    # NOTE: merchant.py sets agent_type as a class var, shadowed by base.__init__
    # instance var "resident". Reliable classifier: land>0 → farmer,
    # worker_cap>0 → industrial (mill/weaver), else → merchant.
    def _classify(ag):
        if ag.get("land", 0) > 0:           return "hacendados"
        if ag.get("worker_cap", 0) > 0:     return "industriales"
        return "comerciantes"
    _fgold = {"hacendados": 0.0, "industriales": 0.0, "comerciantes": 0.0}
    _fagents = {"hacendados": [], "industriales": [], "comerciantes": []}
    for _ag in log[-1]["agents"]:
        _f = _classify(_ag)
        _fgold[_f] += _ag["gold"]
        _fagents[_f].append(_ag)
    _total_gold = max(1.0, sum(_fgold.values()))
    _fpct = {f: round(_fgold[f] / _total_gold * 100, 1) for f in _fgold}

    # Hacendados: blend wealth-share (40%) + land productivity bonus (60%).
    # Land bonus: 2 pts per farm field, capped at 60.  Mirrors play_server.py logic.
    _hack_total_land = sum(ag.get("land", 0) for ag in _fagents["hacendados"])
    _hack_wealth_ap  = round(_fpct["hacendados"] * 17)
    _hack_land_bonus = min(60, _hack_total_land * 2)
    _hack_apoyo = min(90, max(5, round(_hack_wealth_ap * 0.4 + _hack_land_bonus * 0.6)))

    # Industriales: penalise cloth deflation + internal wealth concentration
    _cloth_e   = next((m for m in market_table if m["resource"] == "cloth"), None)
    _cloth_d   = _cloth_e["delta"]   if _cloth_e   else 0.0
    _cloth_fp  = _cloth_e["final"]   if _cloth_e   else 14.0
    _cloth_b   = _cloth_e["base"]    if _cloth_e   else 14.0
    _cloth_e2  = next((m for m in market_table if m["resource"] == "clothing"), None)
    _clothing_d = _cloth_e2["delta"] if _cloth_e2 else 0.0
    _ind_s     = sorted(_fagents["industriales"], key=lambda x: x["gold"], reverse=True)
    _top2g     = sum(a["gold"] for a in _ind_s[:2]) if len(_ind_s) >= 2 else _fgold["industriales"]
    _frac      = _top2g / max(1.0, _fgold["industriales"])
    _ind_base  = _fpct["industriales"] * 1.5
    _ind_cp    = max(0, -_cloth_d  * 0.35)
    _ind_fp    = max(0, (_frac - 0.7) * 60)
    _ind_apoyo = min(85, max(15, round(_ind_base - _ind_cp - _ind_fp)))

    # Comerciantes: high participation, profitable
    _com_apoyo = min(90, max(40, round(_fpct["comerciantes"] * 1.5 - 2)))

    # Who is on a payroll and who lives on their own account (ruling E10: no gauge is made of it)
    _ft   = log[-1].get("town", {})
    _pool = _ft.get("labour_pool", 0)
    _avail = _ft.get("available_workers", _pool)
    _emp  = _pool - _avail
    _ur   = _avail / max(1, _pool)

    def _acolor(s):
        return "var(--red-seal)" if s < 25 else ("var(--gold)" if s < 50 else "var(--green)")

    _hack_c = _acolor(_hack_apoyo)
    _ind_c  = _acolor(_ind_apoyo)
    _com_c  = _acolor(_com_apoyo)

    def _astatus(s):
        if s < 25: return "⚠ Crisis — umbral crítico < 25"
        elif s < 50: return "~ Inestable"
        elif s < 70: return "◆ Moderado"
        return "✓ Estable — dominantes"

    _hack_st = _astatus(_hack_apoyo)
    _ind_st  = _astatus(_ind_apoyo)
    _com_st  = _astatus(_com_apoyo)

    _hack_gf = f"{_fgold['hacendados']:,.0f}"
    _ind_gf  = f"{_fgold['industriales']:,.0f}"
    _com_gf  = f"{_fgold['comerciantes']:,.0f}"
    _hack_pf = str(_fpct["hacendados"])
    _ind_pf  = str(_fpct["industriales"])
    _com_pf  = str(_fpct["comerciantes"])
    _pool_f  = f"{_avail:,}"
    _emp_f   = f"{_emp:,}"

    _hack_diag = (
        f"Marginados estructuralmente. Algodón a {_cloth_fp:.2f} PoE ({_cloth_d:+.1f}%). "
        "Sin diversificación ni subsidio, la facción desaparecerá económicamente. "
        "Riesgo de Traición permanente si el Gobernador no actúa."
        if _hack_apoyo < 25 else
        "Condiciones mejorando pero dependientes del algodón. "
        "Requieren diversificación de cultivos para consolidar posición."
    )
    _ind_diag = (
        f"Fractura interna severa. Paño {_cloth_d:+.1f}%, ropa {_clothing_d:+.1f}% "
        "por sobreproducción del agente dominante. "
        "Los talleres pequeños quedan aplastados bajo la deflación."
    )
    _com_diag = (
        "Prosperan comprando barato localmente y vendiendo a precio de destino. "
        "La deflación local es su ventaja exportadora. "
        "Resistirán toda política que corrija los precios del mercado."
    )

    # ── Strata happiness & demand voices ──────────────────────────────
    _ft_data  = log[-1].get("town", {})
    _s_demand = _ft_data.get("strata_demand", {})
    _s_filled = _ft_data.get("strata_filled", {})
    _s_happy  = _ft_data.get("strata_happiness", {})

    _poor_happy_pct   = round(_s_happy.get("poor",   0.5) * 100)
    _middle_happy_pct = round(_s_happy.get("middle", 0.7) * 100)
    _high_happy_pct   = round(_s_happy.get("high",   0.8) * 100)

    # Map good keys → Spanish display names
    _goods_es = {
        "grain":       "Grano",          "fresh_fish":  "Pescado fresco",
        "salted_fish": "Pescado salado", "bread":       "Pan",
        "clothing":    "Ropa",           "flour":       "Harina",
        "cured_meat":  "Carne curada",   "sausages":    "Embutidos",
        "smoked_fish": "Pescado ahumado","rum":         "Ron",
        "chocolate":   "Chocolate",      "cigars":      "Cigarros",
        "fine_linen":  "Lino fino",      "wine_cask":   "Vino",
    }

    def _worst_goods_list(stratum, n=3):
        """Return up to n worst-supplied goods for stratum: [(name_es, fill_pct)]."""
        d = _s_demand.get(stratum, {})
        f = _s_filled.get(stratum, {})
        rates = []
        for g, demanded in d.items():
            if demanded > 0:
                pct = round(f.get(g, 0.0) / demanded * 100)
                rates.append((_goods_es.get(g, g), pct))
        rates.sort(key=lambda x: x[1])
        return rates[:n]

    def _goods_row_html(name_es, fill_pct):
        bar_col = "var(--red-seal)" if fill_pct < 40 else ("var(--gold)" if fill_pct < 75 else "var(--green)")
        return (
            f'<div style="margin-bottom:0.55rem">'
            f'<div style="display:flex;justify-content:space-between;margin-bottom:0.18rem">'
            f'<span style="font-size:0.69rem;color:var(--ink)">{name_es}</span>'
            f'<span style="font-size:0.69rem;font-family:Cinzel,serif;color:{bar_col}">{fill_pct}%</span>'
            f'</div>'
            f'<div style="background:rgba(158,122,74,0.18);height:5px;border-radius:1px;overflow:hidden">'
            f'<div style="width:{min(fill_pct,100)}%;height:100%;background:{bar_col}"></div>'
            f'</div></div>'
        )

    _poor_worst   = _worst_goods_list("poor")
    _middle_worst = _worst_goods_list("middle")
    _high_worst   = _worst_goods_list("high")

    # Build HTML snippets for each stratum's demand bars
    _poor_demand_bars   = "".join(_goods_row_html(n, p) for n, p in _poor_worst)
    _middle_demand_bars = "".join(_goods_row_html(n, p) for n, p in _middle_worst)
    _high_demand_bars   = "".join(_goods_row_html(n, p) for n, p in _high_worst)

    # Happiness trend over last 5 turns
    _h_series = [l.get("town", {}).get("happiness", 0.5) for l in log[-5:]]
    _h_trend  = "↗ Mejorando" if len(_h_series)>=2 and _h_series[-1]>_h_series[0]+0.01 \
           else ("↘ Empeorando" if len(_h_series)>=2 and _h_series[-1]<_h_series[0]-0.01 \
           else "→ Estable")
    _h_trend_col = "var(--green)" if "Mejorando" in _h_trend else ("var(--red-seal)" if "Empeorando" in _h_trend else "var(--gold)")

    # Dynamic voice/petition for poor (trabajadores) — most actionable for player
    def _voz_petition(worst_list, stratum_name, happy_pct):
        if not worst_list:
            return f"La {stratum_name} no registra carencias graves este turno."
        bienes_str = " y ".join(f"{n} ({p}% cubierto)" for n, p in worst_list[:2])
        if happy_pct < 40:
            urgency = "⚠ CRISIS: Exigen de inmediato"
        elif happy_pct < 60:
            urgency = "Petición urgente:"
        else:
            urgency = "Solicitan mayor disponibilidad de"
        return f"{urgency} {bienes_str}."

    _poor_voz   = _voz_petition(_poor_worst,   "población pobre",      _poor_happy_pct)
    _middle_voz = _voz_petition(_middle_worst, "clase media",          _middle_happy_pct)
    _high_voz   = _voz_petition(_high_worst,   "élite mercantil",      _high_happy_pct)

    # Share of the labour pool on no payroll, for the worker section
    _ur_pct_label = f"{_ur:.0%}"

    # ── Map tab — contextily PNG → base64 img ─────────────────────────
    _map_b64 = _build_caribbean_map_b64()

    # ── Map tab — pre-computed display variables ───────────────────────
    _top_agent    = final_agents[0] if final_agents else {"name": "N/A", "gold": 0.0}
    _turns_run    = len(log)
    _cotton_e     = next((m for m in market_table if m["resource"] == "raw_cotton"), None)
    _cotton_fp    = round(_cotton_e["final"], 2) if _cotton_e else 2.0
    _cotton_d     = round(_cotton_e["delta"],  1) if _cotton_e else 0.0
    _rum_e        = next((m for m in market_table if m["resource"] == "rum"),       None)
    _rum_fp       = round(_rum_e["final"], 2) if _rum_e else 22.0
    _rum_d        = round(_rum_e["delta"],  1) if _rum_e else 0.0
    _treasury     = round(final_gov.get("treasury", 0))
    _gini_val     = final_gov.get("gini", 0)
    _tax_rate_pct = round(final_gov.get("tax_rate", 0.12) * 100)
    _num_agents   = len(final_agents)
    _top_name     = _top_agent["name"]
    _top_gold_s   = f"{_top_agent['gold']:,.0f}"
    _economy_s    = f"{_total_gold:,.0f}"
    _treasury_s   = f"{_treasury:,}"
    _gini_s       = f"{_gini_val:.4f}"
    _gini_c       = "#8b1a1a" if _gini_val > 0.7 else ("#c9922a" if _gini_val > 0.5 else "#27ae60")
    _cloth_d_s    = f"{_cloth_d:+.1f}%"
    _cloth_fp_s   = f"{_cloth_fp:.2f}"
    _cotton_d_s   = f"{_cotton_d:+.1f}%"
    _cotton_fp_s  = f"{_cotton_fp:.2f}"
    _rum_d_s      = f"{_rum_d:+.1f}%"
    _rum_fp_s     = f"{_rum_fp:.2f}"

    # ── HTML ───────────────────────────────────────────────────────────
    # The page lives in static/report.html (moved out of this function 2026-12-21, docs/project/PARTITION_PLAN.md,
    # phase 5). Each @@name@@ in it gets the value below, formatted as the f-string that held it did.
    values = {
        "n_turns": n_turns,
        "houses_standing": sum(1 for a in log[-1]['agents'] if not a['bankrupt']),
        "total_tax_shown": format(round(total_tax,0), '.0f'),
        "total_transactions": total_transactions,
        "total_cloth_vol": total_cloth_vol,
        "n_events": len(all_events),
        "tax_rate_pct": round(final_gov['tax_rate']*100,1),
        "gov_gini": final_gov.get('gini','—'),
        "gov_equality": final_gov.get('equality','—'),
        "gov_treasury": format(final_gov.get('treasury',0), '.0f'),
        "gov_guards_eff": format(final_gov.get('guards_effectiveness',0), '.0%'),
        "gov_patrols_eff": format(final_gov.get('patrols_effectiveness',0), '.0%'),
        "gov_sanitation_eff": format(final_gov.get('sanitation_effectiveness',0), '.0%'),
        "gov_housing_spend": format(final_gov.get('housing_spend',0), '.0f'),
        "gov_housing_fund": format(final_gov.get('housing_build_fund',0), '.0f'),
        "gov_n_built": len(final_gov.get('built_structures',[])),
        "gov_customs": format(final_gov.get('customs_revenue',0), '.1f'),
        "tariffs_line": ("Aranceles activos: " + ", ".join(f"{g}={r:.0%}" for g,r in sorted(final_gov.get('directives',{}).get('import_tariffs',{}).items()) if r>0)) if final_gov.get('directives',{}).get('import_tariffs') else "Sin aranceles activos",
        "last_turn": log[-1]['turn'],
        "cap_guards": format(_cap_guards, '.1f'),
        "cap_patrols": format(_cap_patrols, '.1f'),
        "cap_sanit": format(_cap_sanit, '.1f'),
        "cap_housing": format(_cap_housing, '.1f'),
        "tax_pct": format(_tax_pct, '.1f'),
        "_tariff_all_html": _tariff_all_html,
        "last_index": n_turns-1,
        "_city_svg_html": _city_svg_html,
        "tier_name_upper": log[-1]["town"]["tier_name"].upper(),
        "city_tier": log[-1]["town"]["city_tier"],
        "population": format(log[-1]["town"]["population"], ','),
        "_tier_progress_html": _tier_progress_html,
        "_gc_happy_color": _gc_happy_color,
        "goal_happy_mark": "✓" if _gc_happy else "✗",
        "goal_happiness_pct": format(_fttown.get("happiness",0)*100, '.1f'),
        "_gc_housed_color": _gc_housed_color,
        "goal_housed_mark": "✓" if _gc_housed else "✗",
        "goal_housing_capacity": format(_fttown.get("housing_capacity",0), ','),
        "goal_population": format(_fttown.get("population",0), ','),
        "_poor_hap_color": _poor_hap_color,
        "poor_happy_shown": format(log[-1]["town"]["strata_happiness"]["poor"]*100, '.0f'),
        "_mid_hap_color": _mid_hap_color,
        "middle_happy_shown": format(log[-1]["town"]["strata_happiness"]["middle"]*100, '.0f'),
        "_high_hap_color": _high_hap_color,
        "high_happy_shown": format(log[-1]["town"]["strata_happiness"]["high"]*100, '.0f'),
        "hbf_final": format(_hbf_final, '.0f'),
        "hbc_next": format(_hbc_next, '.0f'),
        "_hbf_pct": _hbf_pct,
        "_built_structures_html": _built_structures_html,
        "_convent_html": _convent_html,
        "_hack_c": _hack_c,
        "_hack_apoyo": _hack_apoyo,
        "_hack_st": _hack_st,
        "_hack_gf": _hack_gf,
        "_hack_pf": _hack_pf,
        "middle_color": _acolor(_middle_happy_pct),
        "_middle_happy_pct": _middle_happy_pct,
        "_hack_diag": _hack_diag,
        "_ind_c": _ind_c,
        "_ind_apoyo": _ind_apoyo,
        "_ind_st": _ind_st,
        "_ind_gf": _ind_gf,
        "_ind_pf": _ind_pf,
        "high_color": _acolor(_high_happy_pct),
        "_high_happy_pct": _high_happy_pct,
        "_ind_diag": _ind_diag,
        "_com_c": _com_c,
        "_com_apoyo": _com_apoyo,
        "_com_st": _com_st,
        "_com_gf": _com_gf,
        "_com_pf": _com_pf,
        "_com_diag": _com_diag,
        "poor_color": _acolor(_poor_happy_pct),
        "_poor_happy_pct": _poor_happy_pct,
        "_pool_f": _pool_f,
        "_ur_pct_label": _ur_pct_label,
        "_emp_f": _emp_f,
        "_poor_demand_bars": _poor_demand_bars,
        "_poor_voz": _poor_voz,
        "_h_trend_col": _h_trend_col,
        "_h_trend": _h_trend,
        "poor_bars": _poor_demand_bars if _poor_demand_bars else '<div style="font-size:0.70rem;color:var(--ink-light);font-style:italic">Sin datos de demanda este turno.</div>',
        "middle_bars": _middle_demand_bars if _middle_demand_bars else '<div style="font-size:0.70rem;color:var(--ink-light);font-style:italic">Sin datos de demanda este turno.</div>',
        "_middle_voz": _middle_voz,
        "high_bars": _high_demand_bars if _high_demand_bars else '<div style="font-size:0.70rem;color:var(--ink-light);font-style:italic">Sin datos de demanda este turno.</div>',
        "_high_voz": _high_voz,
        "_map_b64": _map_b64,
        "log_json": log_json,
        "agents_meta_json": agents_meta_json,
        "turns_json": turns_json,
        "agent_stats_json": agent_stats_json,
        "market_table_json": market_table_json,
        "gov_treasury_json": gov_treasury_json,
        "gov_spending_json": gov_spending_json,
        "gov_tax_json": gov_tax_json,
        "money_flow_json": money_flow_json,
        "heatmap_json": heatmap_json,
        "pop_json": pop_json,
        "capacity_json": capacity_json,
        "happiness_json": happiness_json,
        "build_fund_json": build_fund_json,
        "price_datasets": price_datasets,
        "gold_datasets": gold_datasets,
        "all_vol_datasets": all_vol_datasets,
        "upstream_datasets": upstream_datasets,
        "gini_datasets": gini_datasets,
        "worker_datasets": worker_datasets,
        "worker_cap_datasets": worker_cap_datasets,
        "labour_util_json": labour_util_json,
        "capital_datasets": capital_datasets,
        "land_datasets": land_datasets,
        "_convent_script": _convent_script,
    }
    html = _fill_report(values)

    return html
