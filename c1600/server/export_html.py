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
import random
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
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cartagena — Crónica Económica</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700&family=IM+Fell+English:ital@0;1&family=IM+Fell+DW+Pica&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
<style>
:root {{
  --parchment:   #f4ead5;
  --parchment2:  #ede0c4;
  --ink:         #2c1810;
  --ink-light:   #5c3d2e;
  --wood:        #3d2b1f;
  --wood-light:  #6b4c3b;
  --gold:        #c9922a;
  --gold-light:  #e8b84b;
  --red-seal:    #8b1a1a;
  --shadow:      rgba(44,24,16,0.35);
  --border:      #9e7a4a;
  --green:       #27ae60;
  --red:         #c0392b;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  background: var(--wood);
  background-image:
    repeating-linear-gradient(90deg,transparent,transparent 60px,rgba(0,0,0,0.04) 60px,rgba(0,0,0,0.04) 62px),
    repeating-linear-gradient(180deg,transparent,transparent 40px,rgba(255,255,255,0.02) 40px,rgba(255,255,255,0.02) 41px);
  font-family: 'IM Fell English', Georgia, serif;
  color: var(--ink);
  min-height: 100vh;
  padding: 2rem 1rem 4rem;
}}
.page {{ max-width: 1200px; margin: 0 auto; position: relative; }}
.card {{
  background: var(--parchment);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='400'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='400' height='400' filter='url(%23n)' opacity='0.06'/%3E%3C/svg%3E");
  border: 2px solid var(--border);
  border-radius: 2px;
  box-shadow: inset 0 0 40px rgba(200,170,110,0.3), 0 8px 32px var(--shadow), 0 2px 4px rgba(0,0,0,0.2);
  padding: 2rem 2.5rem;
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
}}
.card::before {{
  content: ''; position: absolute; inset: 6px;
  border: 1px solid rgba(158,122,74,0.4); pointer-events: none; border-radius: 1px;
}}
.header {{ text-align: center; padding: 3rem 2rem 2rem; border-bottom: 3px double var(--border); margin-bottom: 2rem; }}
.header h1 {{ font-family: 'Cinzel', serif; font-size: 2.6rem; font-weight: 700; color: var(--wood); letter-spacing: 0.12em; text-shadow: 1px 1px 0 rgba(200,170,110,0.5); line-height: 1.2; }}
.header h1 span {{ color: var(--gold); }}
.header .subtitle {{ font-family: 'IM Fell English', serif; font-style: italic; font-size: 1.1rem; color: var(--ink-light); margin-top: 0.5rem; letter-spacing: 0.05em; }}
.header .meta {{ font-family: 'Cinzel', serif; font-size: 0.75rem; color: var(--wood-light); letter-spacing: 0.2em; margin-top: 1rem; text-transform: uppercase; }}
.stats-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.5rem; }}
.stats-row-6 {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 0.7rem; margin-bottom: 1.5rem; }}
.stat-box {{ background: var(--parchment2); border: 1px solid var(--border); padding: 0.9rem; text-align: center; position: relative; }}
.stat-box::after {{ content: ''; position: absolute; bottom: -1px; left: 20%; right: 20%; height: 2px; background: var(--gold); }}
.stat-val {{ font-family: 'Cinzel', serif; font-size: 1.6rem; font-weight: 700; color: var(--wood); }}
.stat-val.sm {{ font-size: 1.1rem; }}
.stat-lbl {{ font-size: 0.70rem; color: var(--ink-light); letter-spacing: 0.1em; font-style: italic; margin-top: 0.2rem; }}
.section-title {{ font-family: 'Cinzel', serif; font-size: 1.1rem; font-weight: 600; color: var(--wood); letter-spacing: 0.15em; text-transform: uppercase; border-bottom: 2px solid var(--border); padding-bottom: 0.5rem; margin-bottom: 1.5rem; }}
.charts-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem; }}
.charts-grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1.5rem; margin-bottom: 2rem; }}
.chart-wrap {{ position: relative; height: 240px; }}
.chart-wrap.tall {{ height: 300px; }}
.chart-title {{ font-family: 'Cinzel', serif; font-size: 0.78rem; letter-spacing: 0.15em; color: var(--wood-light); text-transform: uppercase; margin-bottom: 0.6rem; text-align: center; }}
.ranking-list {{ display: flex; flex-direction: column; gap: 0.55rem; margin-bottom: 0.5rem; }}
.rank-row {{ display: flex; align-items: center; gap: 0.8rem; font-size: 0.88rem; }}
.rank-num {{ font-family: 'Cinzel', serif; font-weight: 600; color: var(--gold); min-width: 1.4rem; text-align: right; }}
.rank-name {{ min-width: 160px; color: var(--ink); font-style: italic; }}
.rank-bar-wrap {{ flex: 1; background: rgba(158,122,74,0.2); height: 18px; border-radius: 1px; overflow: hidden; border: 1px solid rgba(158,122,74,0.3); }}
.rank-bar {{ height: 100%; transition: width 0.8s ease; }}
.rank-gold {{ font-family: 'Cinzel', serif; font-size: 0.82rem; color: var(--ink-light); min-width: 80px; text-align: right; }}
.rank-row.bankrupt .rank-name {{ color: var(--red-seal); text-decoration: line-through; }}
/* Data table */
.data-table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; margin-bottom: 0.5rem; }}
.data-table th {{ font-family: 'Cinzel', serif; font-size: 0.72rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--wood); border-bottom: 2px solid var(--border); padding: 0.4rem 0.6rem; text-align: left; background: rgba(158,122,74,0.1); }}
.data-table td {{ padding: 0.38rem 0.6rem; border-bottom: 1px solid rgba(158,122,74,0.2); vertical-align: middle; }}
.data-table tr:hover td {{ background: rgba(158,122,74,0.08); }}
.data-table .num {{ font-family: 'Cinzel', serif; font-size: 0.82rem; text-align: right; }}
.data-table .up   {{ color: var(--green); }}
.data-table .down {{ color: var(--red); }}
.data-table .neutral {{ color: var(--ink-light); }}
.badge {{ display: inline-block; padding: 0.15rem 0.5rem; border-radius: 2px; font-size: 0.7rem; font-family: 'Cinzel', serif; letter-spacing: 0.05em; }}
.badge-active  {{ background: rgba(39,174,96,0.15);  color: #1a6b3c; border: 1px solid rgba(39,174,96,0.3); }}
.badge-bankrupt{{ background: rgba(139,26,26,0.15); color: var(--red-seal); border: 1px solid rgba(139,26,26,0.3); }}
.badge-nobuilding{{ background: rgba(160,120,40,0.15); color: #7a5a14; border: 1px solid rgba(160,120,40,0.3); }}
/* Event list */
.event-list {{ display: flex; flex-direction: column; gap: 0.6rem; max-height: 340px; overflow-y: auto; padding-right: 0.5rem; }}
.event-list::-webkit-scrollbar {{ width: 6px; }}
.event-list::-webkit-scrollbar-track {{ background: var(--parchment2); }}
.event-list::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 3px; }}
.event-item {{ display: flex; gap: 1rem; padding: 0.5rem 0.8rem; border-left: 3px solid var(--border); background: rgba(244,234,213,0.5); font-size: 0.85rem; }}
.event-item.crown {{ border-color: var(--gold); }}
.event-item.ship  {{ border-color: #2980b9; }}
.event-item.bkpt  {{ border-color: var(--red-seal); }}
.event-turn {{ font-family: 'Cinzel', serif; font-size: 0.72rem; color: var(--gold); min-width: 52px; padding-top: 1px; }}
.event-name {{ font-weight: 600; color: var(--wood); font-size: 0.78rem; min-width: 120px; }}
.event-desc {{ color: var(--ink-light); font-style: italic; }}
/* Turn viewer */
.slider-controls {{ display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem; }}
.slider-controls input[type=range] {{
  flex: 1; -webkit-appearance: none; height: 4px; background: var(--border);
  border-radius: 2px; outline: none; cursor: pointer;
}}
.slider-controls input[type=range]::-webkit-slider-thumb {{
  -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%;
  background: var(--gold); border: 2px solid var(--wood); cursor: pointer;
  box-shadow: 0 2px 4px var(--shadow);
}}
.turn-label {{ font-family: 'Cinzel', serif; font-size: 1rem; color: var(--wood); min-width: 90px; text-align: center; }}
.turn-grid {{ display: grid; grid-template-columns: 220px 1fr 1fr; gap: 1rem; }}
.turn-prices {{ display: flex; flex-direction: column; gap: 0.35rem; }}
.price-row {{ display: flex; justify-content: space-between; align-items: center; padding: 0.3rem 0.6rem; background: var(--parchment2); border: 1px solid rgba(158,122,74,0.25); font-size: 0.85rem; }}
.price-name {{ font-style: italic; color: var(--ink-light); }}
.price-val  {{ font-family: 'Cinzel', serif; font-weight: 600; color: var(--wood); }}
.price-val.up   {{ color: var(--green); }}
.price-val.down {{ color: var(--red); }}
.turn-agents {{ display: flex; flex-direction: column; gap: 0.35rem; max-height: 340px; overflow-y: auto; }}
.agent-card {{ display: grid; grid-template-columns: 6px 150px 1fr auto; gap: 0.5rem; align-items: center; padding: 0.35rem 0.6rem; background: var(--parchment2); border: 1px solid rgba(158,122,74,0.25); font-size: 0.79rem; }}
.agent-strip {{ width: 6px; min-height: 22px; border-radius: 1px; }}
.agent-name-cell {{ font-style: italic; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.agent-inv {{ color: var(--ink-light); font-size: 0.72rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.agent-gold-cell {{ font-family: 'Cinzel', serif; font-size: 0.85rem; font-weight: 600; color: var(--wood); text-align: right; }}
.agent-card.bankrupt {{ opacity: 0.5; background: #f5d5d5; }}
.turn-trades {{ display: flex; flex-direction: column; gap: 0.3rem; max-height: 340px; overflow-y: auto; }}
.trade-row {{ display: grid; grid-template-columns: 100px 60px 80px 1fr; gap: 0.4rem; padding: 0.28rem 0.5rem; background: var(--parchment2); border: 1px solid rgba(158,122,74,0.2); font-size: 0.77rem; }}
.trade-res  {{ font-style: italic; color: var(--wood); font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.trade-qty  {{ font-family: 'Cinzel', serif; text-align: right; color: var(--ink); }}
.trade-price{{ font-family: 'Cinzel', serif; text-align: right; color: var(--ink-light); font-size: 0.72rem; }}
.trade-parties {{ color: var(--ink-light); font-size: 0.70rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.turn-events {{ margin-bottom: 0.7rem; display: flex; flex-direction: column; gap: 0.3rem; }}
.turn-event-badge {{ display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.28rem 0.8rem; font-size: 0.80rem; font-style: italic; border-radius: 2px; }}
.turn-event-badge.crown {{ background: rgba(201,146,42,0.15); border-left: 3px solid var(--gold); color: var(--wood); }}
.turn-event-badge.ship  {{ background: rgba(41,128,185,0.12); border-left: 3px solid #2980b9; color: #1a5276; }}
.turn-event-badge.bkpt  {{ background: rgba(139,26,26,0.1);   border-left: 3px solid var(--red-seal); color: var(--red-seal); }}
.turn-event-badge.event {{ background: rgba(44,24,16,0.07);   border-left: 3px solid var(--ink-light); color: var(--ink-light); }}
.meta-bar {{ display: flex; gap: 1.5rem; padding: 0.4rem 0; font-size: 0.76rem; color: var(--ink-light); font-family: 'Cinzel', serif; letter-spacing: 0.05em; margin-bottom: 0.6rem; border-bottom: 1px solid rgba(158,122,74,0.3); flex-wrap: wrap; }}
.crown-bar {{ display: flex; gap: 2rem; align-items: center; padding: 0.8rem 1.2rem; background: var(--wood); border: 1px solid var(--gold); color: var(--gold-light); font-family: 'Cinzel', serif; font-size: 0.8rem; letter-spacing: 0.1em; margin-bottom: 1.5rem; flex-wrap: wrap; }}
.crown-bar span {{ opacity: 0.7; font-size: 0.7rem; }}
.tab-btn {{
  font-family: 'Cinzel', serif; font-size: 0.88rem; letter-spacing: 0.12em;
  padding: 0.65rem 2rem; border: none; background: transparent;
  color: var(--wood-light); cursor: pointer; border-bottom: 3px solid transparent;
  margin-bottom: -3px; transition: all 0.2s; text-transform: uppercase;
}}
.tab-btn:hover {{ color: var(--wood); background: rgba(158,122,74,0.08); }}
.tab-btn.active {{
  color: var(--wood); border-bottom-color: var(--gold);
  background: rgba(201,146,42,0.07);
}}
.heatmap-grid {{ overflow-x: auto; margin-bottom: 1rem; }}
.heatmap-table {{ border-collapse: collapse; font-size: 0.68rem; min-width: 100%; }}
.heatmap-table th {{ font-family:'Cinzel',serif; font-size:0.65rem; letter-spacing:0.08em;
  padding:0.3rem 0.2rem; text-align:center; color:var(--ink-light); }}
.heatmap-table td {{ width: 14px; height: 14px; border: 1px solid rgba(158,122,74,0.15);
  padding: 0; text-align: center; }}
.heatmap-row-lbl {{ font-family:'Cinzel',serif; font-size:0.68rem; padding:0.2rem 0.5rem;
  text-align:right; white-space:nowrap; color:var(--ink); min-width:80px; }}
.gov-slider-row {{ display:grid; grid-template-columns:120px 1fr 60px;
  gap:0.5rem; align-items:center; margin-bottom:0.6rem; }}
.gov-slider-lbl {{ font-family:'Cinzel',serif; font-size:0.72rem; color:var(--ink-light);
  letter-spacing:0.08em; text-align:right; }}
.gov-slider-val {{ font-family:'Cinzel',serif; font-size:0.80rem; font-weight:600;
  color:var(--wood); text-align:left; }}
.gov-slider {{ -webkit-appearance:none; width:100%; height:4px; background:var(--border);
  border-radius:2px; outline:none; }}
.gov-slider::-webkit-slider-thumb {{ -webkit-appearance:none; width:14px; height:14px;
  border-radius:50%; background:var(--gold); border:2px solid var(--wood); }}
.seal {{ position: absolute; width: 72px; height: 72px; border-radius: 50%; background: radial-gradient(circle at 35% 35%, #c0392b, #6b0f0f); box-shadow: 0 4px 12px rgba(0,0,0,0.4), inset 0 1px 3px rgba(255,255,255,0.2); display: flex; align-items: center; justify-content: center; font-family: 'Cinzel', serif; font-size: 0.55rem; color: rgba(255,220,180,0.9); letter-spacing: 0.12em; text-align: center; line-height: 1.4; text-transform: uppercase; }}
.seal-tr {{ top: 1.5rem; right: 1.5rem; }}
.two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }}
.three-col {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1.5rem; }}
.inv-tag {{ display: inline-block; background: rgba(158,122,74,0.15); border: 1px solid rgba(158,122,74,0.3); padding: 0.05rem 0.4rem; border-radius: 2px; font-size: 0.70rem; margin: 1px; white-space: nowrap; }}
@media (max-width: 900px) {{
  .charts-grid, .charts-grid-3, .two-col, .three-col, .stats-row, .stats-row-6, .turn-grid {{ grid-template-columns: 1fr; }}
  .header h1 {{ font-size: 1.8rem; }}
}}
</style>
</head>
<body>
<div class="page">

<!-- ═══════════════════ STATS SUMMARY ═══════════════════════════ -->
<div class="card">

  <div class="stats-row-6">
    <div class="stat-box">
      <div class="stat-val">{n_turns}</div>
      <div class="stat-lbl">Turnos</div>
    </div>
    <div class="stat-box">
      <div class="stat-val">{sum(1 for a in log[-1]['agents'] if not a['bankrupt'])}</div>
      <div class="stat-lbl">Casas solventes</div>
    </div>
    <div class="stat-box">
      <div class="stat-val">{round(total_tax,0):.0f}</div>
      <div class="stat-lbl">PoE Corona</div>
    </div>
    <div class="stat-box">
      <div class="stat-val">{total_transactions}</div>
      <div class="stat-lbl">Transacciones</div>
    </div>
    <div class="stat-box">
      <div class="stat-val">{total_cloth_vol}</div>
      <div class="stat-lbl">Paño (unidades)</div>
    </div>
    <div class="stat-box">
      <div class="stat-val">{len(all_events)}</div>
      <div class="stat-lbl">Eventos</div>
    </div>
  </div>

  <div class="crown-bar">
    <div>♔ GOBERNADOR</div>
    <div>Alcabala: <span>{round(final_gov['tax_rate']*100,1)}%</span></div>
    <div>Gini: <span>{final_gov.get('gini','—')}</span></div>
    <div>Igualdad: <span>{final_gov.get('equality','—')}</span></div>
    <div>Tesorería: <span>{final_gov.get('treasury',0):.0f} PoE</span></div>
    <div>Guardias: <span>{final_gov.get('guards_effectiveness',0):.0%}</span></div>
    <div>Patrullas: <span>{final_gov.get('patrols_effectiveness',0):.0%}</span></div>
    <div>Sanidad: <span>{final_gov.get('sanitation_effectiveness',0):.0%}</span></div>
    <div>Vivienda: <span>{final_gov.get('housing_spend',0):.0f} PoE/t (fondo: {final_gov.get('housing_build_fund',0):.0f} PoE)</span></div>
    <div>Edific. const.: <span>{len(final_gov.get('built_structures',[]))} estructura(s)</span></div>
    <div>Almojarifazgo (ult.): <span>{final_gov.get('customs_revenue',0):.1f} PoE</span></div>
    <div style="margin-top:0.4rem;font-size:0.78rem;color:var(--ink-light)">
      {("Aranceles activos: " + ", ".join(f"{g}={r:.0%}" for g,r in sorted(final_gov.get('directives',{}).get('import_tariffs',{}).items()) if r>0)) if final_gov.get('directives',{}).get('import_tariffs') else "Sin aranceles activos"}
    </div>
  </div>
</div>

<!-- ═══════════════════ TAB NAVIGATION ══════════════════════════ -->
<div style="display:flex;gap:0;margin-bottom:2rem;border-bottom:3px solid var(--border);">
  <button class="tab-btn active" id="tab-economia-btn" onclick="showTab('economia')">⚓ Economía &amp; Mercado</button>
  <button class="tab-btn" id="tab-gobernador-btn" onclick="showTab('gobernador')">♚ Gobernador &amp; Corona</button>
  <button class="tab-btn" id="tab-ciudad-btn" onclick="showTab('ciudad')">🏛 Ciudad &amp; Crecimiento</button>
  <button class="tab-btn" id="tab-facciones-btn" onclick="showTab('facciones')">⚜ Facciones</button>
  <button class="tab-btn" id="tab-mapa-btn" onclick="showTab('mapa')">🗺 Mapa</button>
</div>

<!-- ═══════════════════ TAB 1: ECONOMÍA ═════════════════════════ -->
<div id="page-economia">

<!-- ═══════════════════ CHARTS — PRICES & GOLD ══════════════════ -->
<div class="card">
  <div class="section-title">Historia de Precios &amp; Riqueza</div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Precios de Mercancías (PoE)</div>
      <div class="chart-wrap"><canvas id="priceChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Oro por Casa Comercial (PoE)</div>
      <div class="chart-wrap"><canvas id="goldChart"></canvas></div>
    </div>
  </div>
</div>

<!-- ═══════════════════ CHARTS — VOLUMES ════════════════════════ -->
<div class="card">
  <div class="section-title">Volúmenes de Comercio (unidades/turno)</div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Todos los Bienes — Volumen Transado</div>
      <div class="chart-wrap tall"><canvas id="allVolChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Materias Primas — Flujo de Insumos</div>
      <div class="chart-wrap tall"><canvas id="upstreamChart"></canvas></div>
    </div>
  </div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Igualdad &amp; Gini (Corona)</div>
      <div class="chart-wrap"><canvas id="giniChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Clasificación Final por Oro</div>
      <div class="ranking-list" id="rankingList" style="padding-top:0.5rem"></div>
    </div>
  </div>
</div>

<!-- ═══════════════════ CHARTS — WORKFORCE ══════════════════════ -->
<div class="card">
  <div class="section-title">Mano de Obra (Workforce)</div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Trabajadores por Casa Comercial</div>
      <div class="chart-wrap tall"><canvas id="workerChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Utilización del Mercado Laboral (%)</div>
      <div class="chart-wrap tall"><canvas id="labourUtilChart"></canvas></div>
    </div>
  </div>
</div>

<!-- ═══════════════════ CAPITAL & LAND ══════════════════════════ -->
<div class="card">
  <div class="section-title">Capital (K) y Tierra — Factores de Producción</div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Capital Invertido por Casa (PoE)</div>
      <div class="chart-wrap tall"><canvas id="capitalChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Campos Agrícolas por Hacienda</div>
      <div class="chart-wrap tall"><canvas id="landChart"></canvas></div>
    </div>
  </div>
</div>

<!-- ═══════════════════ FINAL SNAPSHOT ══════════════════════════ -->
<div class="card">
  <div class="section-title">Instantánea Final — Turno {log[-1]['turn']}</div>

  <div class="two-col" style="margin-bottom:2rem">
    <!-- Agent table -->
    <div>
      <div style="font-family:Cinzel;font-size:0.82rem;letter-spacing:0.1em;color:var(--wood-light);margin-bottom:0.7rem;text-transform:uppercase">Casas Comerciales</div>
      <table class="data-table" id="agentTable">
        <thead>
          <tr>
            <th>#</th>
            <th>Casa</th>
            <th class="num">Oro</th>
            <th class="num">Trab./Cap</th>
            <th class="num">Capital(K)</th>
            <th class="num">Tierra</th>
            <th class="num">Rev/t</th>
            <th class="num">Máx</th>
            <th>Estado</th>
          </tr>
        </thead>
        <tbody id="agentTableBody"></tbody>
      </table>
    </div>

    <!-- Market prices table -->
    <div>
      <div style="font-family:Cinzel;font-size:0.82rem;letter-spacing:0.1em;color:var(--wood-light);margin-bottom:0.7rem;text-transform:uppercase">Precios Finales del Mercado</div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Mercancía</th>
            <th class="num">Base</th>
            <th class="num">Final</th>
            <th class="num">Δ%</th>
            <th class="num">Vol. Total</th>
          </tr>
        </thead>
        <tbody id="marketTableBody"></tbody>
      </table>
    </div>
  </div>
</div>

<!-- ═══════════════════ PRICE HEATMAP ═══════════════════════════ -->
<div class="card">
  <div class="section-title">Mapa de Calor — Precios vs. Base</div>
  <p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1rem;font-style:italic">
    Cada celda muestra el precio relativo al valor base. Verde = precio bajo (bueno para compradores). Rojo = precio alto. Blanco = precio base.
  </p>
  <div class="heatmap-grid">
    <div id="priceHeatmap"></div>
  </div>
</div>

<!-- ═══════════════════ MONEY FLOWS ══════════════════════════════ -->
<div class="card">
  <div class="section-title">Flujos de Dinero por Turno (Δ Oro)</div>
  <p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1rem;font-style:italic">
    Variación de oro por casa comercial cada turno. Positivo = ganancia neta. Negativo = pérdida neta (impuestos, gastos, eventos).
  </p>
  <div class="chart-wrap tall"><canvas id="moneyFlowChart"></canvas></div>
</div>

</div><!-- /page-economia -->

<!-- ═══════════════════ TAB 2: GOBERNADOR ═══════════════════════ -->
<div id="page-gobernador" style="display:none">

<!-- ═══════════════════ GOVERNOR TREASURY & SPENDING ════════════ -->
<div class="card">
  <div class="section-title">Tesorería &amp; Gasto del Gobernador</div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Tesorería (PoE acumulado)</div>
      <div class="chart-wrap tall"><canvas id="treasuryChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Gasto por Categoría (PoE/turno)</div>
      <div class="chart-wrap tall"><canvas id="spendingChart"></canvas></div>
    </div>
  </div>
  <div class="charts-grid">
    <div>
      <div class="chart-title">Alcabala (% tasa impositiva)</div>
      <div class="chart-wrap"><canvas id="taxRateChart"></canvas></div>
    </div>
    <div>
      <div class="chart-title">Igualdad &amp; Gini (Corona)</div>
      <div class="chart-wrap"><canvas id="giniChartGov"></canvas></div>
    </div>
  </div>
</div>

<!-- ═══════════════════ GOVERNOR CONTROL PANEL ══════════════════ -->
<div class="card">
  <div class="section-title">Panel de Control del Gobernador</div>
  <p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1.5rem;font-style:italic">
    En <b>Modo Vivo</b> (Flask activo), mover los sliders y presionar el botón envía directivas
    al Gobernador para el siguiente turno. Los límites de gasto restringen al Gobernador IA.
  </p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:2rem">
    <div>
      <div style="font-family:Cinzel,serif;font-size:0.72rem;letter-spacing:0.1em;color:var(--wood-light);margin-bottom:0.8rem">LÍMITES DE GASTO (PoE/turno)</div>
      <div class="gov-slider-row">
        <span class="gov-slider-lbl">Guardias</span>
        <input type="range" class="gov-slider" id="capSliderGuards" min="0" max="30" step="0.5" value="{_cap_guards:.1f}" oninput="document.getElementById('capValGuards').textContent=parseFloat(this.value).toFixed(1)+' PoE'">
        <span class="gov-slider-val" id="capValGuards">{_cap_guards:.1f} PoE</span>
      </div>
      <div class="gov-slider-row">
        <span class="gov-slider-lbl">Patrullas</span>
        <input type="range" class="gov-slider" id="capSliderPatrols" min="0" max="40" step="0.5" value="{_cap_patrols:.1f}" oninput="document.getElementById('capValPatrols').textContent=parseFloat(this.value).toFixed(1)+' PoE'">
        <span class="gov-slider-val" id="capValPatrols">{_cap_patrols:.1f} PoE</span>
      </div>
      <div class="gov-slider-row">
        <span class="gov-slider-lbl">Sanidad</span>
        <input type="range" class="gov-slider" id="capSliderSanit" min="0" max="20" step="0.5" value="{_cap_sanit:.1f}" oninput="document.getElementById('capValSanit').textContent=parseFloat(this.value).toFixed(1)+' PoE'">
        <span class="gov-slider-val" id="capValSanit">{_cap_sanit:.1f} PoE</span>
      </div>
      <div class="gov-slider-row">
        <span class="gov-slider-lbl">Vivienda</span>
        <input type="range" class="gov-slider" id="capSliderHousing" min="0" max="35" step="0.5" value="{_cap_housing:.1f}" oninput="document.getElementById('capValHousing').textContent=parseFloat(this.value).toFixed(1)+' PoE'">
        <span class="gov-slider-val" id="capValHousing">{_cap_housing:.1f} PoE</span>
      </div>
    </div>
    <div>
      <div style="font-family:Cinzel,serif;font-size:0.72rem;letter-spacing:0.1em;color:var(--wood-light);margin-bottom:0.8rem">POLÍTICA FISCAL &amp; ARANCELES</div>
      <div class="gov-slider-row">
        <span class="gov-slider-lbl">Alcabala</span>
        <input type="range" class="gov-slider" id="taxSlider" min="1" max="15" step="0.5" value="{_tax_pct:.1f}" oninput="document.getElementById('taxVal').textContent=parseFloat(this.value).toFixed(1)+'%'">
        <span class="gov-slider-val" id="taxVal">{_tax_pct:.1f}%</span>
      </div>
      <div style="margin-top:1rem;font-size:0.78rem">
        <div style="font-family:Cinzel,serif;font-size:0.68rem;letter-spacing:0.1em;color:var(--wood-light);margin-bottom:0.5rem">ARANCELES DE IMPORTACIÓN (%)</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.4rem;max-height:260px;overflow-y:auto;padding-right:.3rem">
          {_tariff_all_html}
        </div>
      </div>
      <button id="applyDirectivesBtn"
              style="margin-top:0.8rem;width:100%;padding:0.5rem;background:var(--seal);color:var(--parchment);border:none;font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.1em;cursor:pointer;border-radius:2px">
        ⚜ APLICAR DIRECTIVAS
      </button>
      <div id="directivesStatus" style="font-size:0.7rem;color:var(--ink-light);margin-top:0.4rem;text-align:center;font-style:italic"></div>
    </div>
  </div>
</div>

<!-- ═══════════════════ CHRONICLE & TURN VIEWER ═════════════════ -->
<div class="two-col" style="align-items:start">
  <div class="card">
    <div class="section-title">Crónica de Eventos</div>
    <div class="event-list" id="eventList"></div>
  </div>

  <div class="card">
    <div class="section-title">Visor de Turno</div>
    <div class="slider-controls">
      <span style="font-family:Cinzel;font-size:0.8rem;color:var(--ink-light)">Turno</span>
      <input type="range" id="turnSlider" min="0" max="{n_turns-1}" value="{n_turns-1}" step="1">
      <span class="turn-label" id="turnLabel">Turno {n_turns}</span>
    </div>
    <div id="turnEventBanner" class="turn-events"></div>
    <div id="turnMetaBar" class="meta-bar">
      <span id="metaTrades"></span>
      <span id="metaVol"></span>
      <span id="metaTax"></span>
      <span id="metaWorkers"></span>
      <span id="metaGov" style="color:var(--gold);font-size:0.72rem"></span>
    </div>
    <div class="turn-grid">
      <div>
        <div style="font-family:Cinzel;font-size:0.70rem;letter-spacing:0.1em;color:var(--ink-light);margin-bottom:0.4rem;text-transform:uppercase">Precios</div>
        <div class="turn-prices" id="turnPrices"></div>
      </div>
      <div>
        <div style="font-family:Cinzel;font-size:0.70rem;letter-spacing:0.1em;color:var(--ink-light);margin-bottom:0.4rem;text-transform:uppercase">Casas (por oro)</div>
        <div class="turn-agents" id="turnAgents"></div>
      </div>
      <div>
        <div style="font-family:Cinzel;font-size:0.70rem;letter-spacing:0.1em;color:var(--ink-light);margin-bottom:0.4rem;text-transform:uppercase">Ventas este turno</div>
        <div class="turn-trades" id="turnTrades"></div>
      </div>
    </div>
  </div>
</div>


</div><!-- /page-gobernador -->

<!-- ═══════════════════ TAB 3: CIUDAD & CRECIMIENTO ═════════════ -->
<div id="page-ciudad" style="display:none">

<!-- ── City SVG Map ─────────────────────────────────────────────── -->
<div class="card">
  <div class="section-title">Plano de la Ciudad</div>
  {_city_svg_html}
</div>

<!-- ── City Tier & Growth Conditions ────────────────────────────── -->
<div class="card">
  <div class="section-title">Estado de la Ciudad — Turno {n_turns}</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:2rem;margin-bottom:1.5rem">
    <div>
      <div style="text-align:center;margin-bottom:1rem">
        <div style="font-family:Cinzel,serif;font-size:2.5rem;color:var(--gold);letter-spacing:0.15em">
          {log[-1]["town"]["tier_name"].upper()}
        </div>
        <div style="font-size:0.8rem;color:var(--ink-light);margin-top:0.25rem">
          Tier {log[-1]["town"]["city_tier"]} · {log[-1]["town"]["population"]:,} habitantes
        </div>
      </div>
      {_tier_progress_html}
    </div>
    <div>
      <div style="font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.12em;color:var(--wood-light);margin-bottom:0.8rem">CONDICIONES DE CRECIMIENTO</div>
      <table style="width:100%;border-collapse:collapse;font-size:0.8rem">
        <tr style="background:var(--parchment2)">
          <td style="padding:0.3rem 0.5rem;color:{_gc_happy_color}">{"✓" if _gc_happy else "✗"}</td>
          <td style="padding:0.3rem 0.5rem">Contento ≥ 65%</td>
          <td style="padding:0.3rem 0.5rem;color:var(--ink-light);text-align:right">{_fttown.get("happiness",0)*100:.1f}%</td>
        </tr>
        <tr>
          <td style="padding:0.3rem 0.5rem;color:{_gc_housed_color}">{"✓" if _gc_housed else "✗"}</td>
          <td style="padding:0.3rem 0.5rem">Capacidad &gt; Población</td>
          <td style="padding:0.3rem 0.5rem;color:var(--ink-light);text-align:right">{_fttown.get("housing_capacity",0):,} / {_fttown.get("population",0):,}</td>
        </tr>
      </table>
    </div>
  </div>
  <div class="chart-title">Población &amp; Capacidad de Vivienda (histórico)</div>
  <div class="chart-wrap tall"><canvas id="popCapacityChart"></canvas></div>
</div>

<!-- ── Happiness by Stratum ──────────────────────────────────────── -->
<div class="card">
  <div class="section-title">Contento por Calidad</div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:1.2rem;margin-bottom:1.5rem">
    <div style="text-align:center">
      <div style="font-size:0.72rem;font-family:Cinzel,serif;color:var(--ink-light);letter-spacing:0.1em">POBRES</div>
      <div style="font-size:1.8rem;color:{_poor_hap_color}">{log[-1]["town"]["strata_happiness"]["poor"]*100:.0f}%</div>
      <div style="font-size:0.7rem;color:var(--ink-light)">jornaleros, labradores</div>
    </div>
    <div style="text-align:center">
      <div style="font-size:0.72rem;font-family:Cinzel,serif;color:var(--ink-light);letter-spacing:0.1em">MEDIANOS</div>
      <div style="font-size:1.8rem;color:{_mid_hap_color}">{log[-1]["town"]["strata_happiness"]["middle"]*100:.0f}%</div>
      <div style="font-size:0.7rem;color:var(--ink-light)">artesanos, soldados</div>
    </div>
    <div style="text-align:center">
      <div style="font-size:0.72rem;font-family:Cinzel,serif;color:var(--ink-light);letter-spacing:0.1em">HIDALGOS</div>
      <div style="font-size:1.8rem;color:{_high_hap_color}">{log[-1]["town"]["strata_happiness"]["high"]*100:.0f}%</div>
      <div style="font-size:0.7rem;color:var(--ink-light)">mercaderes, oficiales</div>
    </div>
  </div>
  <div class="chart-title">Evolución del Contento por Calidad</div>
  <div class="chart-wrap tall"><canvas id="happinessStratumChart"></canvas></div>
</div>

<!-- ── Housing Build Queue ─────────────────────────────────────────── -->
<div class="card">
  <div class="section-title">Cola de Construcción — Viviendas</div>
  <p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1rem;font-style:italic">
    El Gobernador acumula fondos hasta alcanzar el coste de la siguiente estructura. Al superar el umbral, construye automáticamente.
  </p>
  <div style="margin-bottom:1rem">
    <div style="font-size:0.75rem;color:var(--ink-light);margin-bottom:0.4rem">
      Fondo acumulado: <b>{_hbf_final:.0f} PoE</b> · Coste siguiente (Casas Comunes): <b>{_hbc_next:.0f} PoE</b>
    </div>
    <div style="background:var(--parchment2);border:1px solid var(--border);border-radius:4px;height:22px;overflow:hidden">
      <div style="height:100%;background:#c9922a;width:{_hbf_pct}%;transition:width 0.5s"></div>
    </div>
    <div style="display:flex;justify-content:space-between;font-size:0.7rem;color:var(--ink-light);margin-top:0.2rem">
      <span>0 PoE</span>
      <span style="color:var(--gold)">{_hbf_pct}% listo</span>
      <span>{_hbc_next:.0f} PoE</span>
    </div>
  </div>
  <div class="chart-title">Evolución del Fondo de Vivienda (PoE)</div>
  <div class="chart-wrap"><canvas id="buildFundChart"></canvas></div>
  <div style="margin-top:1.2rem">
    <div style="font-family:Cinzel,serif;font-size:0.72rem;letter-spacing:0.1em;color:var(--wood-light);margin-bottom:0.6rem">ESTRUCTURAS CONSTRUIDAS</div>
    {_built_structures_html}
  </div>
</div>

{_convent_html}
</div><!-- /page-ciudad -->

<!-- ═══════════════════ TAB 4: FACCIONES ════════════════════════ -->
<div id="page-facciones" style="display:none">

<div class="card">
  <div class="seal seal-tr">REAL<br>CORONA<br>✦</div>
  <div class="section-title">Estado Político de las Facciones — Turno {log[-1]['turn']}</div>
  <p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1.5rem;font-style:italic">
    Apoyo inferido del desempeño económico de cada facción en relación al total de la economía.
  </p>

  <div class="three-col" style="margin-bottom:2rem">

    <!-- HACENDADOS -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.4rem 1.4rem 1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.18em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.9rem;border-bottom:1px solid var(--border);padding-bottom:0.4rem">🌾 Hacendados</div>
      <div style="margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
          <span style="font-size:0.72rem;color:var(--ink-light);font-style:italic">Apoyo político</span>
          <span style="font-family:Cinzel,serif;font-size:0.80rem;font-weight:700;color:{_hack_c}">{_hack_apoyo} / 100</span>
        </div>
        <div style="background:rgba(158,122,74,0.2);height:10px;border-radius:1px;overflow:hidden;border:1px solid rgba(158,122,74,0.3)">
          <div style="width:{_hack_apoyo}%;height:100%;background:{_hack_c}"></div>
        </div>
        <div style="font-size:0.68rem;color:{_hack_c};margin-top:0.25rem;font-style:italic">{_hack_st}</div>
      </div>
      <div style="display:flex;flex-direction:column;gap:0.4rem;margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Riqueza total</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_hack_c}">{_hack_gf} PoE</span>
        </div>
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Participación</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_hack_c}">{_hack_pf} %</span>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Contento (gente mediana)</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_acolor(_middle_happy_pct)}">{_middle_happy_pct}%</span>
        </div>
      </div>
      <div style="background:rgba(139,26,26,0.07);border-left:3px solid {_hack_c};padding:0.5rem 0.7rem;font-size:0.72rem;color:var(--ink);font-style:italic;line-height:1.45">{_hack_diag}</div>
    </div>

    <!-- INDUSTRIALES -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.4rem 1.4rem 1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.18em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.9rem;border-bottom:1px solid var(--border);padding-bottom:0.4rem">⚙ Industriales</div>
      <div style="margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
          <span style="font-size:0.72rem;color:var(--ink-light);font-style:italic">Apoyo político</span>
          <span style="font-family:Cinzel,serif;font-size:0.80rem;font-weight:700;color:{_ind_c}">{_ind_apoyo} / 100</span>
        </div>
        <div style="background:rgba(158,122,74,0.2);height:10px;border-radius:1px;overflow:hidden;border:1px solid rgba(158,122,74,0.3)">
          <div style="width:{_ind_apoyo}%;height:100%;background:{_ind_c}"></div>
        </div>
        <div style="font-size:0.68rem;color:{_ind_c};margin-top:0.25rem;font-style:italic">{_ind_st}</div>
      </div>
      <div style="display:flex;flex-direction:column;gap:0.4rem;margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Riqueza total</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_ind_c}">{_ind_gf} PoE</span>
        </div>
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Participación</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_ind_c}">{_ind_pf} %</span>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Contento (gente principal)</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_acolor(_high_happy_pct)}">{_high_happy_pct}%</span>
        </div>
      </div>
      <div style="background:rgba(201,146,42,0.08);border-left:3px solid {_ind_c};padding:0.5rem 0.7rem;font-size:0.72rem;color:var(--ink);font-style:italic;line-height:1.45">{_ind_diag}</div>
    </div>

    <!-- COMERCIANTES -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.4rem 1.4rem 1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.18em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.9rem;border-bottom:1px solid var(--border);padding-bottom:0.4rem">⚓ Comerciantes</div>
      <div style="margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
          <span style="font-size:0.72rem;color:var(--ink-light);font-style:italic">Apoyo político</span>
          <span style="font-family:Cinzel,serif;font-size:0.80rem;font-weight:700;color:{_com_c}">{_com_apoyo} / 100</span>
        </div>
        <div style="background:rgba(158,122,74,0.2);height:10px;border-radius:1px;overflow:hidden;border:1px solid rgba(158,122,74,0.3)">
          <div style="width:{_com_apoyo}%;height:100%;background:{_com_c}"></div>
        </div>
        <div style="font-size:0.68rem;color:{_com_c};margin-top:0.25rem;font-style:italic">{_com_st}</div>
      </div>
      <div style="display:flex;flex-direction:column;gap:0.4rem;margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Riqueza total</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_com_c}">{_com_gf} PoE</span>
        </div>
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Participación</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_com_c}">{_com_pf} %</span>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Contento (élite)</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_acolor(_high_happy_pct)}">{_high_happy_pct}%</span>
        </div>
      </div>
      <div style="background:rgba(39,174,96,0.07);border-left:3px solid {_com_c};padding:0.5rem 0.7rem;font-size:0.72rem;color:var(--ink);font-style:italic;line-height:1.45">{_com_diag}</div>
    </div>

  </div>

  <div style="border-top:2px double var(--border);margin-bottom:1.5rem"></div>
  <div style="font-family:Cinzel,serif;font-size:0.72rem;letter-spacing:0.15em;text-transform:uppercase;color:var(--wood-light);margin-bottom:1rem">Mano de Obra</div>

  <div class="two-col">

    <!-- TRABAJADORES LIBRES -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.4rem 1.4rem 1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.18em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.9rem;border-bottom:1px solid var(--border);padding-bottom:0.4rem">✊ Población General Trabajadora</div>
      <div style="display:flex;flex-direction:column;gap:0.4rem;margin-bottom:1rem">
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Contento (gente pobre)</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:{_acolor(_poor_happy_pct)}">{_poor_happy_pct}%</span>
        </div>
        <div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(158,122,74,0.2);padding-bottom:0.3rem">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Por cuenta propia</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:var(--ink)">{_pool_f} personas ({_ur_pct_label})</span>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="font-size:0.73rem;color:var(--ink-light);font-style:italic">Empleados</span>
          <span style="font-family:Cinzel,serif;font-size:0.78rem;color:var(--ink)">{_emp_f} personas</span>
        </div>
      </div>
      <!-- Voz Popular -->
      <div style="margin-top:0.9rem;border-top:1px dashed var(--border);padding-top:0.7rem">
        <div style="font-family:Cinzel,serif;font-size:0.65rem;letter-spacing:0.12em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.55rem">📣 Voz Popular — Bienes más escasos</div>
        {_poor_demand_bars}
        <div style="font-size:0.68rem;color:var(--ink-light);font-style:italic;margin-top:0.4rem;line-height:1.4">{_poor_voz}</div>
      </div>
    </div>

    <!-- ESCLAVOS: the old gauge was computed from unemployment, not from any mechanism; retired (F3).
         Enslaved people enter the simulation with S5, docs/core/SOCIETY_FAITH_INQUISITION.md. -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.4rem 1.4rem 1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.75rem;letter-spacing:0.18em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.9rem;border-bottom:1px solid var(--border);padding-bottom:0.4rem">Esclavizados</div>
      <p style="font-size:0.75rem;color:var(--ink-light);font-style:italic;line-height:1.5">
        Cartagena fue el principal puerto de la trata en Tierra Firme. Esta simulación aún no modela
        a las personas esclavizadas, su huida ni los palenques; no se muestra aquí ninguna cifra inventada.
      </p>
    </div>

  </div>
</div>

<!-- ══ Canasta de Consumo por Calidad ══════════════════════════════ -->
<div class="card" style="margin-top:1.5rem">
  <div class="section-title">Canasta de Consumo — Contento por Calidad · Turno {log[-1]['turn']}</div>
  <p style="font-size:0.75rem;color:var(--ink-light);font-style:italic;margin-bottom:1.2rem">
    Porcentaje de demanda cubierta por bien en cada calidad.
    Tendencia del contento de la ciudad: <span style="color:{_h_trend_col};font-weight:700">{_h_trend}</span>
  </p>

  <div class="three-col">

    <!-- ESTRATO POBRE -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.70rem;letter-spacing:0.14em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.7rem;padding-bottom:0.3rem;border-bottom:1px solid var(--border)">
        👷 Gente pobre &nbsp;<span style="font-weight:700;color:{_acolor(_poor_happy_pct)}">{_poor_happy_pct}% contento</span>
      </div>
      <div style="font-size:0.65rem;color:var(--ink-light);font-style:italic;margin-bottom:0.6rem">Peones, pescadores, artesanos sin tierra</div>
      {_poor_demand_bars if _poor_demand_bars else '<div style="font-size:0.70rem;color:var(--ink-light);font-style:italic">Sin datos de demanda este turno.</div>'}
      <div style="margin-top:0.7rem;background:rgba(139,26,26,0.07);border-left:3px solid {_acolor(_poor_happy_pct)};padding:0.45rem 0.6rem;font-size:0.68rem;color:var(--ink);font-style:italic;line-height:1.4">{_poor_voz}</div>
    </div>

    <!-- ESTRATO MEDIO -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.70rem;letter-spacing:0.14em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.7rem;padding-bottom:0.3rem;border-bottom:1px solid var(--border)">
        🏭 Gente mediana &nbsp;<span style="font-weight:700;color:{_acolor(_middle_happy_pct)}">{_middle_happy_pct}% contento</span>
      </div>
      <div style="font-size:0.65rem;color:var(--ink-light);font-style:italic;margin-bottom:0.6rem">Maestros, artilleros, capataces, pequeños comerciantes</div>
      {_middle_demand_bars if _middle_demand_bars else '<div style="font-size:0.70rem;color:var(--ink-light);font-style:italic">Sin datos de demanda este turno.</div>'}
      <div style="margin-top:0.7rem;background:rgba(201,146,42,0.08);border-left:3px solid {_acolor(_middle_happy_pct)};padding:0.45rem 0.6rem;font-size:0.68rem;color:var(--ink);font-style:italic;line-height:1.4">{_middle_voz}</div>
    </div>

    <!-- ESTRATO ALTO -->
    <div style="border:1px solid var(--border);background:var(--parchment2);padding:1.2rem">
      <div style="font-family:Cinzel,serif;font-size:0.70rem;letter-spacing:0.14em;text-transform:uppercase;color:var(--wood-light);margin-bottom:0.7rem;padding-bottom:0.3rem;border-bottom:1px solid var(--border)">
        💰 Gente principal &nbsp;<span style="font-weight:700;color:{_acolor(_high_happy_pct)}">{_high_happy_pct}% contento</span>
      </div>
      <div style="font-size:0.65rem;color:var(--ink-light);font-style:italic;margin-bottom:0.6rem">Encomenderos, agentes, oficiales de la Corona</div>
      {_high_demand_bars if _high_demand_bars else '<div style="font-size:0.70rem;color:var(--ink-light);font-style:italic">Sin datos de demanda este turno.</div>'}
      <div style="margin-top:0.7rem;background:rgba(39,174,96,0.06);border-left:3px solid {_acolor(_high_happy_pct)};padding:0.45rem 0.6rem;font-size:0.68rem;color:var(--ink);font-style:italic;line-height:1.4">{_high_voz}</div>
    </div>

  </div>
</div>

</div><!-- /page-facciones -->

<!-- ══════════════════════════════════════════════════════════════════ -->
<!-- TAB 4: MAPA                                                        -->
<!-- ══════════════════════════════════════════════════════════════════ -->
<div id="page-mapa" style="display:none">

<div class="card">
  <div class="seal seal-tr">REAL<br>CORONA<br>✦</div>
  <div class="section-title">Carta Náutica del Mar Caribe — Anno Domini</div>
  <p style="font-size:0.78rem;color:var(--ink-light);margin-bottom:1.5rem;font-style:italic">
    El Mar del Norte y la Carrera de Indias. Puertos del Imperio Español. Rutas de la flota y el comercio colonial.
  </p>

  <!-- Caribbean map — full-width PNG (contextily CartoDB Positron, base64 embedded) -->
  <img src="data:image/png;base64,{_map_b64}"
       style="width:100%;height:580px;object-fit:cover;display:block;
              border:2px solid var(--border);margin-bottom:1.5rem;
              filter:sepia(0.55) contrast(1.08) brightness(0.93) saturate(0.85);"
       alt="Carta Náutica del Mar Caribe">

  <!-- Map legend -->
  <div style="display:flex;gap:2.5rem;flex-wrap:wrap;padding:0.8rem 1rem;background:var(--parchment2);border:1px solid var(--border);font-size:0.72rem;color:var(--ink-light)">
    <div style="font-family:Cinzel,serif;font-size:0.68rem;letter-spacing:0.15em;text-transform:uppercase;color:var(--wood-light);align-self:center">Leyenda</div>
    <div style="display:flex;align-items:center;gap:0.5rem">
      <svg width="14" height="14"><circle cx="7" cy="7" r="6" fill="#8b1a1a" stroke="#f4d7a0" stroke-width="1.5"/></svg>
      <span>Ciudad simulada — Cartagena de Indias</span>
    </div>
    <div style="display:flex;align-items:center;gap:0.5rem">
      <svg width="12" height="12"><circle cx="6" cy="6" r="5" fill="#5c3d2e" stroke="#c8a96e" stroke-width="1.5"/></svg>
      <span>Puertos de comercio (La Habana, Portobelo, Maracaibo, Port Royal, Veracruz, Sto. Domingo)</span>
    </div>
  </div>

</div><!-- /card -->

</div><!-- /page-mapa -->

<script>
// ── Data ──────────────────────────────────────────────────────────
const LOG         = {log_json};
const AGENTS      = {agents_meta_json};
const TURNS       = {turns_json};
const AGENT_STATS = {agent_stats_json};
const MARKET_TBL  = {market_table_json};

// ── Tab navigation ─────────────────────────────────────────────────
// Registry of all Chart.js instances for resize-on-show
const _allCharts = [];

function showTab(tab) {{
  document.getElementById('page-economia').style.display   = tab === 'economia'   ? '' : 'none';
  document.getElementById('page-gobernador').style.display = tab === 'gobernador' ? '' : 'none';
  document.getElementById('page-ciudad').style.display     = tab === 'ciudad'     ? '' : 'none';
  document.getElementById('page-facciones').style.display  = tab === 'facciones'  ? '' : 'none';
  document.getElementById('page-mapa').style.display       = tab === 'mapa'       ? '' : 'none';
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + tab + '-btn').classList.add('active');
  // Chart.js cannot size itself when inside display:none — force resize after reveal
  setTimeout(() => _allCharts.forEach(c => {{ if (c) c.resize(); }}), 50);
}}

// Wrapper: create Chart AND register it for resize-on-show
function _mkChart(el, cfg_) {{
  const c = new Chart(el, cfg_);
  _allCharts.push(c);
  return c;
}}

// ── Governor time series data ───────────────────────────────────────
const GOV_TREASURY  = {gov_treasury_json};
const GOV_SPENDING  = {gov_spending_json};
const GOV_TAX       = {gov_tax_json};
const MONEY_FLOW    = {money_flow_json};
const HEATMAP_DATA  = {heatmap_json};

// ── Ciudad & Crecimiento time series ────────────────────────────────
const POP_SERIES       = {pop_json};
const CAPACITY_SERIES  = {capacity_json};
const HAPPINESS_DATA   = {happiness_json};
const BUILD_FUND_SERIES= {build_fund_json};

Chart.defaults.font.family = "'IM Fell English', Georgia, serif";
Chart.defaults.color       = "#5c3d2e";

const baseOpts = {{
  responsive: true,
  maintainAspectRatio: false,
  plugins: {{
    legend: {{ labels: {{ boxWidth: 12, font: {{ size: 10 }}, color: "#5c3d2e" }} }},
    tooltip: {{
      backgroundColor: "rgba(61,43,31,0.92)", titleColor: "#e8b84b",
      bodyColor: "#f4ead5", borderColor: "#9e7a4a", borderWidth: 1,
    }}
  }},
  scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }}
  }}
}};

// ── Price chart ──────────────────────────────────────────────────
_mkChart(document.getElementById("priceChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: {price_datasets} }},
  options: {{...baseOpts}}
}});

// ── Gold chart ───────────────────────────────────────────────────
_mkChart(document.getElementById("goldChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: {gold_datasets} }},
  options: {{...baseOpts}}
}});

// ── All-volume chart ─────────────────────────────────────────────
_mkChart(document.getElementById("allVolChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: {all_vol_datasets} }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }}
  }}}}
}});

// ── Upstream (raw materials) chart ───────────────────────────────
_mkChart(document.getElementById("upstreamChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: {upstream_datasets} }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }}
  }}, plugins: {{ ...baseOpts.plugins, tooltip: {{ ...baseOpts.plugins.tooltip }} }}}}
}});

// ── Gini chart ───────────────────────────────────────────────────
_mkChart(document.getElementById("giniChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: {gini_datasets} }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ min: 0, max: 1, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }}
  }}}}
}});

// ── Worker chart ────────────────────────────────────────────────
const WORKER_DATASETS     = {worker_datasets};
const WORKER_CAP_DATASETS = {worker_cap_datasets};
const LABOUR_UTIL         = {labour_util_json};

_mkChart(document.getElementById("workerChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: [...WORKER_DATASETS, ...WORKER_CAP_DATASETS] }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a", stepSize: 2 }}, grid: {{ color: "rgba(158,122,74,0.15)" }}, title: {{ display: true, text: "Trabajadores", color: "#9e7a4a", font: {{ size: 10 }} }} }}
  }}, plugins: {{ ...baseOpts.plugins, tooltip: {{ ...baseOpts.plugins.tooltip,
    callbacks: {{ label: ctx => ctx.dataset.label + ": " + ctx.parsed.y + " trabajadores" }} }} }}
  }}
}});

_mkChart(document.getElementById("labourUtilChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: [{{
    label: "Utilización Laboral (%)",
    data: LABOUR_UTIL,
    borderColor: "#c9922a",
    backgroundColor: "rgba(201,146,42,0.15)",
    fill: true,
    borderWidth: 2, tension: 0.3, pointRadius: 1,
  }}] }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, max: 10, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a", callback: v => v + "%" }}, grid: {{ color: "rgba(158,122,74,0.15)" }}, title: {{ display: true, text: "% Empleado", color: "#9e7a4a", font: {{ size: 10 }} }} }}
  }}}}
}});

// ── Capital & Land charts ────────────────────────────────────────
const CAPITAL_DATASETS = {capital_datasets};
const LAND_DATASETS    = {land_datasets};

_mkChart(document.getElementById("capitalChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: CAPITAL_DATASETS }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }},
         title: {{ display: true, text: "Capital (PoE)", color: "#9e7a4a", font: {{ size: 10 }} }} }}
  }}, plugins: {{ ...baseOpts.plugins, tooltip: {{ ...baseOpts.plugins.tooltip,
    callbacks: {{ label: ctx => {{
      const k = ctx.parsed.y;
      const eff = (1 + k / 200).toFixed(2);
      return ctx.dataset.label + ": " + k.toFixed(0) + " PoE (×" + eff + ")";
    }} }} }} }}
  }}
}});

_mkChart(document.getElementById("landChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: LAND_DATASETS }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a", stepSize: 1 }}, grid: {{ color: "rgba(158,122,74,0.15)" }},
         title: {{ display: true, text: "Campos", color: "#9e7a4a", font: {{ size: 10 }} }} }}
  }}, plugins: {{ ...baseOpts.plugins, tooltip: {{ ...baseOpts.plugins.tooltip,
    callbacks: {{ label: ctx => ctx.dataset.label + ": " + ctx.parsed.y + " campos" }} }} }}
  }}
}});

// ── Ranking bars ─────────────────────────────────────────────────
(function() {{
  const maxG = Math.max(...AGENT_STATS.map(a => Math.abs(a.gold)));
  const el   = document.getElementById("rankingList");
  AGENT_STATS.forEach((ag, i) => {{
    const meta  = AGENTS[ag.name] || {{}};
    const color = meta.color || "#888";
    const pct   = Math.max(2, Math.abs(ag.gold) / maxG * 100).toFixed(1);
    el.innerHTML += `
      <div class="rank-row ${{ag.bankrupt ? 'bankrupt' : ''}}">
        <span class="rank-num">${{i+1}}</span>
        <span class="rank-name">${{ag.name}}</span>
        <div class="rank-bar-wrap">
          <div class="rank-bar" style="width:${{pct}}%;background:${{color}}88;border-right:2px solid ${{color}}"></div>
        </div>
        <span class="rank-gold">${{ag.gold.toFixed(1)}} PoE${{ag.bankrupt ? ' ☠' : ''}}</span>
      </div>`;
  }});
}})();

// ── Agent final table ────────────────────────────────────────────
(function() {{
  const tbody = document.getElementById("agentTableBody");
  AGENT_STATS.forEach((ag, i) => {{
    const meta    = AGENTS[ag.name] || {{}};
    const color   = meta.color || "#888";
    const invStr  = Object.entries(ag.inventory || {{}})
      .map(([k,v]) => `<span class="inv-tag">${{k.replace('_',' ')}}:${{v}}</span>`)
      .join("") || "—";
    const badge = ag.bankrupt
      ? `<span class="badge badge-bankrupt">BANCARROTA</span>`
      : ag.no_building
      ? `<span class="badge badge-nobuilding">Sin edificio</span>`
      : `<span class="badge badge-active">Activo</span>`;
    const wkCap  = ag.worker_cap || ag.workers;
    const wkPct  = wkCap > 0 ? Math.round(ag.workers / wkCap * 100) : 0;
    const wkBar  = `<div style="display:inline-block;width:${{Math.max(2,wkPct)}}%;height:5px;background:${{color}};border-radius:2px;vertical-align:middle"></div>`;
    const capK   = ag.capital || 0;
    const capEff = capK > 0 ? (1 + capK / 200).toFixed(2) : "—";
    const capStr = capK > 0 ? `${{capK.toFixed(0)}} <span style="opacity:0.65;font-size:0.72em">×${{capEff}}</span>` : "—";
    const landStr = ag.land > 0 ? `${{ag.land}} <span style="opacity:0.65;font-size:0.72em">campos</span>` : "—";
    // Merchant trade summary replaces K/land columns
    const isMerch = (ag.deliveries || 0) > 0 || (ag.cargo_count || 0) > 0;
    const kOrCargo = isMerch
      ? `${{ag.deliveries||0}} envíos`
      : capStr;
    const landOrRev = isMerch
      ? `${{(ag.trade_revenue||0).toFixed(0)}} PoE`
      : landStr;
    tbody.innerHTML += `
      <tr>
        <td class="num" style="color:var(--gold);font-family:Cinzel">${{i+1}}</td>
        <td><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${{color}};margin-right:5px;vertical-align:middle"></span>${{ag.name}}</td>
        <td class="num" style="font-family:Cinzel;font-weight:600">${{ag.gold.toFixed(1)}}</td>
        <td class="num" title="${{ag.workers}} / cap ${{wkCap}}">${{ag.workers}}/${{wkCap}} ${{wkBar}}</td>
        <td class="num" title="${{isMerch?'Envíos completados':'Capital (K)'}}">${{kOrCargo}}</td>
        <td class="num" title="${{isMerch?'Ingresos totales de comercio':'Tierra'}}">${{landOrRev}}</td>
        <td class="num">${{ag.avg_rev.toFixed(1)}}</td>
        <td class="num">${{ag.peak.toFixed(0)}}</td>
        <td>${{badge}}</td>
      </tr>
      <tr>
        <td></td>
        <td colspan="8" style="font-size:0.72rem;color:var(--ink-light);padding-top:0;padding-bottom:0.4rem">${{invStr}}</td>
      </tr>`;
  }});
}})();

// ── Market prices table ───────────────────────────────────────────
(function() {{
  const tbody = document.getElementById("marketTableBody");
  MARKET_TBL.forEach(row => {{
    const d   = row.delta;
    const cls = d > 0 ? "up" : d < 0 ? "down" : "neutral";
    const arr = d > 0 ? " ▲" : d < 0 ? " ▼" : "";
    tbody.innerHTML += `
      <tr>
        <td><em>${{row.resource.replace(/_/g,' ')}}</em></td>
        <td class="num neutral">${{row.base.toFixed(2)}}</td>
        <td class="num" style="font-family:Cinzel;font-weight:600">${{row.final.toFixed(2)}}</td>
        <td class="num ${{cls}}">${{d.toFixed(1)}}%${{arr}}</td>
        <td class="num">${{row.vol_total.toFixed(0)}}</td>
      </tr>`;
  }});
}})();

// ── Event chronicle ───────────────────────────────────────────────
(function() {{
  const el = document.getElementById("eventList");
  const evs = [];
  LOG.forEach(t => t.events.forEach(ev => evs.push({{turn: t.turn, ...ev}})));
  if (!evs.length) {{
    el.innerHTML = '<em style="color:var(--ink-light);font-style:italic;padding:0.5rem">No se registraron eventos.</em>';
    return;
  }}
  evs.forEach(ev => {{
    const n = ev.name || "";
    let cls = "event";
    if (n.includes("CROWN")||n.includes("PENALTY")||n.includes("Alcabala")) cls="crown";
    else if (n.includes("SHIP")) cls="ship";
    else if (n.includes("BANKRUPT")) cls="bkpt";
    el.innerHTML += `
      <div class="event-item ${{cls}}">
        <span class="event-turn">T ${{ev.turn}}</span>
        <span class="event-name">${{ev.name}}</span>
        <span class="event-desc">${{ev.description}}</span>
      </div>`;
  }});
}})();

// ── Turn viewer ───────────────────────────────────────────────────
const slider    = document.getElementById("turnSlider");
const turnLabel = document.getElementById("turnLabel");

const RES_LABEL = {{
  raw_cotton:"Algodón", cloth:"Paño", clothing:"Ropa",
  sugar_cane:"Caña Azúcar", molasses:"Melaza", rum:"Ron"
}};

function renderTurn(idx) {{
  const tl    = LOG[idx];
  const prevMp = idx > 0 ? LOG[idx-1].market : tl.market;
  turnLabel.textContent = `Turno ${{tl.turn}}`;

  // Event banner
  const banner = document.getElementById("turnEventBanner");
  banner.innerHTML = "";
  tl.events.forEach(ev => {{
    const n = ev.name || "";
    let cls = "event";
    if (n.includes("CROWN")||n.includes("PENALTY")||n.includes("Alcabala")) cls="crown";
    else if (n.includes("SHIP")) cls="ship";
    else if (n.includes("BANKRUPT")) cls="bkpt";
    banner.innerHTML += `<div class="turn-event-badge ${{cls}}"><b>${{ev.name}}</b> — ${{ev.description}}</div>`;
  }});

  // Prices
  const mp = tl.market;
  const pKeys = [
    ["raw_cotton","Algodón crudo"],["cloth","Paño"],["clothing","Ropa"],
    ["sugar_cane","Caña Azúcar"],["molasses","Melaza"],["rum","Ron"],
    ["tobacco_leaf","Hoja Tabaco"],["cured_tobacco","Tabaco Curado"],["cigars","Cigarros"],
    ["cacao_beans","Cacao Grano"],["cacao_paste","Pasta Cacao"],["chocolate","Chocolate"]
  ];
  document.getElementById("turnPrices").innerHTML = pKeys.map(([k,lbl]) => {{
    const v = mp[k]||0, p = prevMp[k]||v;
    const cls = v>p?"up":v<p?"down":"";
    const arr = v>p?" ▲":v<p?" ▼":"";
    return `<div class="price-row"><span class="price-name">${{lbl}}</span><span class="price-val ${{cls}}">${{v.toFixed(2)}}${{arr}}</span></div>`;
  }}).join("");

  // Agents
  const sorted = tl.agents.slice().sort((a,b)=>b.gold-a.gold);
  document.getElementById("turnAgents").innerHTML = sorted.map(ag => {{
    const meta  = AGENTS[ag.name]||{{}};
    const color = meta.color||"#888";
    const inv   = Object.entries(ag.inventory||{{}}).filter(([,v])=>v>0)
      .map(([k,v])=>`${{k.replace('_',' ')}}:${{Math.round(v)}}`).join("  ")||"—";
    const wkCap = ag.worker_cap != null ? ag.worker_cap : ag.workers;
    const wkStr = wkCap !== ag.workers ? `${{ag.workers}}/<span style="opacity:0.6">${{wkCap}}</span>` : `${{ag.workers}}`;
    // Capital (K) efficiency tag for weavers
    const capK   = ag.capital || 0;
    const capTag = capK > 0 ? `<span style="font-size:0.68rem;color:#c8a96e;margin-left:0.3rem">K×${{(1+capK/200).toFixed(2)}}</span>` : "";
    // Land tag for farmers
    const landTag = (ag.land && ag.land > 0) ? `<span style="font-size:0.68rem;color:#27ae60;margin-left:0.3rem">🌾${{ag.land}}f</span>` : "";
    // Merchant cargo tag
    const cargoCnt = ag.cargo_count || 0;
    const cargoVal = ag.cargo_value || 0;
    const cargoTag = cargoCnt > 0 ? `<span style="font-size:0.68rem;color:#3d7a8a;margin-left:0.3rem">⛵${{cargoCnt}}(${{cargoVal.toFixed(0)}}PoE)</span>` : "";
    return `
      <div class="agent-card ${{ag.bankrupt?'bankrupt':''}}">
        <div class="agent-strip" style="background:${{color}}"></div>
        <span class="agent-name-cell">${{ag.name}}${{capTag}}${{landTag}}${{cargoTag}}</span>
        <span class="agent-inv">${{inv}}</span>
        <span class="agent-workers-cell" title="trabajadores / capacidad" style="font-size:0.72rem;color:${{color}};min-width:3rem;text-align:right;margin-right:0.4rem">👷${{wkStr}}</span>
        <span class="agent-gold-cell">${{ag.gold.toFixed(0)}}</span>
      </div>`;
  }}).join("");

  // Trades
  const trades = tl.trades || [];
  const tradeOrder = [
    "raw_cotton","cloth","clothing",
    "sugar_cane","molasses","rum",
    "tobacco_leaf","cured_tobacco","cigars",
    "cacao_beans","cacao_paste","chocolate"
  ];
  let tradeHTML = "";
  let totalUnits = 0;
  // Group by resource
  const byRes = {{}};
  trades.forEach(tr => {{
    if (!byRes[tr.resource]) byRes[tr.resource] = [];
    byRes[tr.resource].push(tr);
    totalUnits += tr.qty;
  }});
  tradeOrder.forEach(res => {{
    if (!byRes[res]) return;
    byRes[res].forEach(tr => {{
      const lbl = RES_LABEL[res] || res.replace(/_/g,' ');
      tradeHTML += `
        <div class="trade-row">
          <span class="trade-res">${{lbl}}</span>
          <span class="trade-qty">${{tr.qty.toFixed(1)}}u</span>
          <span class="trade-price">${{tr.price.toFixed(2)}} PoE</span>
          <span class="trade-parties">${{tr.seller}} → ${{tr.buyer}}</span>
        </div>`;
    }});
  }});
  document.getElementById("turnTrades").innerHTML = tradeHTML || '<em style="color:var(--ink-light);padding:0.5rem;font-size:0.78rem">Sin ventas este turno.</em>';

  // Meta bar
  const taxThis = tl.town ? (tl.town.tax_this_turn||0).toFixed(1) : "—";
  const pool    = tl.town ? (tl.town.labour_pool || 2800) : 2800;
  const avail   = tl.town ? tl.town.available_workers : pool;
  const employed = pool - avail;
  const utilPct  = (employed / Math.max(1, pool) * 100).toFixed(1);
  document.getElementById("metaTrades").textContent = `⚖ ${{trades.length}} trades`;
  document.getElementById("metaVol").textContent = `📦 ${{totalUnits.toFixed(1)}} unidades`;
  document.getElementById("metaTax").textContent = `♔ ${{taxThis}} PoE alcabala`;
  document.getElementById("metaWorkers").textContent = `👷 ${{employed}} empleados (${{utilPct}}%)`;

  // Governor treasury & spending summary
  const gov = tl.governor || {{}};
  const treasury    = gov.treasury || 0;
  const guardsEff   = gov.guards_effectiveness   || 0;
  const patrEff     = gov.patrols_effectiveness  || 0;
  const sanEff      = gov.sanitation_effectiveness || 0;
  const guardsSp    = gov.guards_spend    || 0;
  const patrSp      = gov.patrols_spend   || 0;
  const sanSp       = gov.sanitation_spend|| 0;
  const housingSp   = gov.housing_spend      || 0;
  const housingFund = gov.housing_build_fund  || 0;
  const customsRev  = gov.customs_revenue     || 0;
  const totalSpend  = guardsSp + patrSp + sanSp + housingSp;
  let govStr = `♚ Tesoro:${{treasury.toFixed(0)}}PoE  Gasto:${{totalSpend.toFixed(1)}}PoE`;
  if (guardsSp > 0)  govStr += `  guardias:${{guardsSp.toFixed(1)}}(${{(guardsEff*100).toFixed(0)}}%)`;
  if (patrSp > 0)    govStr += `  patrullas:${{patrSp.toFixed(1)}}(${{(patrEff*100).toFixed(0)}}%)`;
  if (sanSp > 0)     govStr += `  sanidad:${{sanSp.toFixed(1)}}(${{(sanEff*100).toFixed(0)}}%)`;
  if (housingSp > 0) govStr += `  vivienda:${{housingSp.toFixed(1)}}(fondo:${{housingFund.toFixed(0)}})`;
  if (customsRev > 0) govStr += `  ⚓arancel:+${{customsRev.toFixed(1)}}PoE`;
  // Show active tariffs from directives
  const directives = gov.directives || {{}};
  const tariffs = directives.import_tariffs || {{}};
  const tariffList = Object.entries(tariffs).filter(([,v])=>v>0).map(([g,v])=>`${{g}}=${{(v*100).toFixed(0)}}%`);
  if (tariffList.length) govStr += `  [aranceles: ${{tariffList.join(', ')}}]`;
  document.getElementById("metaGov").textContent = govStr;
}}

slider.addEventListener("input", e => {{
  renderTurn(parseInt(e.target.value));
  updateGovPanel(parseInt(e.target.value));
}});
renderTurn(parseInt(slider.value));
updateGovPanel(parseInt(slider.value));

// ── Governor Treasury chart ──────────────────────────────────────
_mkChart(document.getElementById("treasuryChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: [{{
    label: "Tesorería (PoE)",
    data: GOV_TREASURY,
    borderColor: "#c9922a",
    backgroundColor: "rgba(201,146,42,0.15)",
    fill: true,
    borderWidth: 2, tension: 0.3, pointRadius: 1,
  }}] }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }},
         title: {{ display: true, text: "PoE", color: "#9e7a4a", font: {{ size: 10 }} }} }}
  }}}}
}});

// ── Governor Spending stacked bar chart ──────────────────────────
_mkChart(document.getElementById("spendingChart"), {{
  type: "bar",
  data: {{ labels: TURNS, datasets: GOV_SPENDING }},
  options: {{...baseOpts,
    scales: {{
      x: {{ stacked: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
      y: {{ stacked: true, beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }},
           title: {{ display: true, text: "PoE/turno", color: "#9e7a4a", font: {{ size: 10 }} }} }}
    }},
    plugins: {{ ...baseOpts.plugins, tooltip: {{ ...baseOpts.plugins.tooltip, mode: "index" }} }}
  }}
}});

// ── Tax rate chart ───────────────────────────────────────────────
_mkChart(document.getElementById("taxRateChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: [{{
    label: "Alcabala (%)",
    data: GOV_TAX,
    borderColor: "#8e44ad",
    backgroundColor: "rgba(142,68,173,0.10)",
    fill: true,
    borderWidth: 2, tension: 0.1, pointRadius: 0,
    stepped: "before",
  }}] }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ beginAtZero: true, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a", callback: v => v.toFixed(1)+"%" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }}
  }}}}
}});

// ── Gini chart (governor tab copy) ───────────────────────────────
_mkChart(document.getElementById("giniChartGov"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: {gini_datasets} }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ min: 0, max: 1, ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }}
  }}}}
}});

// ── Money flow chart ─────────────────────────────────────────────
_mkChart(document.getElementById("moneyFlowChart"), {{
  type: "line",
  data: {{ labels: TURNS, datasets: MONEY_FLOW }},
  options: {{...baseOpts, scales: {{
    x: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }} }},
    y: {{ ticks: {{ font: {{ size: 9 }}, color: "#9e7a4a" }}, grid: {{ color: "rgba(158,122,74,0.15)" }},
         title: {{ display: true, text: "Δ Oro (PoE/turno)", color: "#9e7a4a", font: {{ size: 10 }} }} }}
  }}, plugins: {{ ...baseOpts.plugins,
    tooltip: {{ ...baseOpts.plugins.tooltip,
      callbacks: {{ label: ctx => ctx.dataset.label + ": " + (ctx.parsed.y >= 0 ? "+" : "") + ctx.parsed.y.toFixed(1) + " PoE" }} }} }}
  }}
}});

// ── Price heatmap ─────────────────────────────────────────────────
(function() {{
  const hm      = HEATMAP_DATA;
  const turns   = hm.turns;
  const nT      = turns.length;
  const nR      = hm.resources.length;
  // Show at most 50 turn columns (every Nth)
  const stride  = nT <= 50 ? 1 : Math.ceil(nT / 50);
  const cols    = turns.filter((_, i) => i % stride === 0);

  // Color: ratio < 1 → green shade, ratio = 1 → neutral, ratio > 1 → red shade
  function heatColor(ratio) {{
    if (ratio <= 1.0) {{
      // green: ratio 0.3 = #27ae60 full, 1.0 = neutral beige
      const t = Math.max(0, (1.0 - ratio) / 0.7);
      const r = Math.round(244 - t * (244-39));
      const g = Math.round(234 - t * (234-174));
      const b = Math.round(213 - t * (213-96));
      return `rgb(${{r}},${{g}},${{b}})`;
    }} else {{
      // red: ratio 1.0 = neutral, 2.0+ = #c0392b full red
      const t = Math.min(1, (ratio - 1.0) / 1.0);
      const r = Math.round(244 + t * (192-244));
      const g = Math.round(234 - t * (234-57));
      const b = Math.round(213 - t * (213-43));
      return `rgb(${{r}},${{g}},${{b}})`;
    }}
  }}

  let html = '<table class="heatmap-table"><thead><tr><th style="text-align:right">Turno→</th>';
  cols.forEach(t => {{ html += `<th>${{t}}</th>`; }});
  html += '</tr></thead><tbody>';

  hm.resources.forEach((res, ri) => {{
    html += `<tr><td class="heatmap-row-lbl">${{hm.labels[ri]}}</td>`;
    turns.forEach((t, ti) => {{
      if (ti % stride !== 0) return;
      const ratio = hm.ratios[res][ti] || 1;
      const bg    = heatColor(ratio);
      const title = `T${{t}}: ×${{ratio.toFixed(2)}}`;
      html += `<td style="background:${{bg}}" title="${{title}}"></td>`;
    }});
    html += '</tr>';
  }});

  html += '</tbody></table>';
  document.getElementById("priceHeatmap").innerHTML = html;
}})();

// ── Ciudad: Population vs Capacity chart ─────────────────────────
_mkChart(document.getElementById("popCapacityChart"), {{
  type: "line",
  data: {{
    labels: TURNS,
    datasets: [
      {{
        label: "Población",
        data: POP_SERIES,
        borderColor: "#c0392b", backgroundColor: "rgba(192,57,43,0.12)",
        borderWidth: 2, pointRadius: 0, fill: false, tension: 0.3,
      }},
      {{
        label: "Capacidad vivienda",
        data: CAPACITY_SERIES,
        borderColor: "#27ae60", backgroundColor: "rgba(39,174,96,0.10)",
        borderWidth: 2, pointRadius: 0, fill: false, tension: 0.1,
        borderDash: [5, 3],
      }},
    ]
  }},
  options: {{
    ...baseOpts,
    scales: {{
      x: {{ ...baseOpts.scales.x }},
      y: {{
        ...baseOpts.scales.y,
        title: {{ display: true, text: "Personas", color: "#9e7a4a", font: {{ size: 10 }} }},
      }}
    }},
    plugins: {{
      ...baseOpts.plugins,
      annotation: {{
        annotations: {{
          villa: {{
            type: "line", yMin: 1500, yMax: 1500,
            borderColor: "#e8b84b", borderWidth: 1, borderDash: [4, 4],
            label: {{ content: "Villa 1,500", enabled: true, position: "end",
                      color: "#e8b84b", font: {{ size: 9 }} }},
          }}
        }}
      }}
    }}
  }}
}});

// ── Ciudad: Happiness by stratum chart ───────────────────────────
_mkChart(document.getElementById("happinessStratumChart"), {{
  type: "line",
  data: {{
    labels: TURNS,
    datasets: [
      {{
        label: "General",
        data: HAPPINESS_DATA.overall,
        borderColor: "#8e44ad", backgroundColor: "transparent",
        borderWidth: 2.5, pointRadius: 0, tension: 0.3,
      }},
      {{
        label: "Pobres (60%)",
        data: HAPPINESS_DATA.poor,
        borderColor: "#e67e22", backgroundColor: "transparent",
        borderWidth: 1.5, pointRadius: 0, tension: 0.3,
      }},
      {{
        label: "Clases medias (30%)",
        data: HAPPINESS_DATA.middle,
        borderColor: "#2980b9", backgroundColor: "transparent",
        borderWidth: 1.5, pointRadius: 0, tension: 0.3,
      }},
      {{
        label: "Élite (10%)",
        data: HAPPINESS_DATA.high,
        borderColor: "#c0392b", backgroundColor: "transparent",
        borderWidth: 1.5, pointRadius: 0, tension: 0.3,
        borderDash: [4, 2],
      }},
    ]
  }},
  options: {{
    ...baseOpts,
    scales: {{
      x: {{ ...baseOpts.scales.x }},
      y: {{
        ...baseOpts.scales.y,
        min: 0, max: 1,
        title: {{ display: true, text: "Índice de contento", color: "#9e7a4a", font: {{ size: 10 }} }},
        ticks: {{ ...baseOpts.scales.y.ticks,
                  callback: v => (v * 100).toFixed(0) + "%" }},
      }}
    }},
    plugins: {{
      ...baseOpts.plugins,
      annotation: {{
        annotations: {{
          threshold: {{
            type: "line", yMin: 0.65, yMax: 0.65,
            borderColor: "#27ae60", borderWidth: 1, borderDash: [4, 4],
            label: {{ content: "Umbral crecimiento 65%", enabled: true, position: "end",
                      color: "#27ae60", font: {{ size: 9 }} }},
          }}
        }}
      }}
    }}
  }}
}});

// ── Ciudad: Housing build fund chart ─────────────────────────────
_mkChart(document.getElementById("buildFundChart"), {{
  type: "line",
  data: {{
    labels: TURNS,
    datasets: [{{
      label: "Fondo de construcción (PoE)",
      data: BUILD_FUND_SERIES,
      borderColor: "#9e7a4a", backgroundColor: "rgba(158,122,74,0.15)",
      borderWidth: 2, pointRadius: 0, fill: true, tension: 0.2,
    }}]
  }},
  options: {{
    ...baseOpts,
    scales: {{
      x: {{ ...baseOpts.scales.x }},
      y: {{
        ...baseOpts.scales.y,
        min: 0,
        title: {{ display: true, text: "PoE acumulados", color: "#9e7a4a", font: {{ size: 10 }} }},
      }}
    }}
  }}
}});

{_convent_script}
// ── Governor control panel updater ───────────────────────────────
function updateGovPanel(idx) {{
  const gov = LOG[idx].governor || {{}};
  const gs = gov.guards_spend     || 0;
  const ps = gov.patrols_spend    || 0;
  const ss = gov.sanitation_spend || 0;
  const hs = gov.housing_spend    || 0;
  const hf = gov.housing_build_fund || 0;
  const tr = gov.treasury         || 0;
  const tx = (gov.tax_rate        || 0.04) * 100;

  document.getElementById("govSliderGuards").value  = gs;
  document.getElementById("govSliderPatrols").value = ps;
  document.getElementById("govSliderSanit").value   = ss;
  document.getElementById("govSliderHousing").value = hs;

  document.getElementById("govValGuards").textContent   = gs.toFixed(1) + " PoE";
  document.getElementById("govValPatrols").textContent  = ps.toFixed(1) + " PoE";
  document.getElementById("govValSanit").textContent    = ss.toFixed(1) + " PoE";
  document.getElementById("govValHousing").textContent  = hs.toFixed(1) + " PoE (fondo: " + hf.toFixed(0) + ")";

  document.getElementById("govTreasuryDisplay").textContent = tr.toFixed(0) + " PoE";
  document.getElementById("govTaxDisplay").textContent       = tx.toFixed(1) + "%";
}}

// ── Player Directives Controls ──────────────────────────────────
(function() {{
  const btn = document.getElementById('applyDirectivesBtn');
  if (!btn) return;

  const statusEl = document.getElementById('directivesStatus');

  btn.addEventListener('click', () => {{
    const payload = {{
      spending_caps: {{
        guards:     parseFloat(document.getElementById('capSliderGuards').value),
        patrols:    parseFloat(document.getElementById('capSliderPatrols').value),
        sanitation: parseFloat(document.getElementById('capSliderSanit').value),
        housing:    parseFloat(document.getElementById('capSliderHousing').value),
      }},
      tax_rate_override: parseFloat(document.getElementById('taxSlider').value) / 100,
      import_tariffs: (function() {{
        // Collect all tariff_<good> inputs dynamically
        const t = {{}};
        document.querySelectorAll('input[id^="tariff_"]').forEach(el => {{
          const good = el.id.replace('tariff_', '');
          const pct  = parseFloat(el.value) || 0;
          if (pct > 0) t[good] = pct / 100;
        }});
        return t;
      }})(),
    }};

    statusEl.textContent = 'Enviando directivas...';
    fetch('/directives', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify(payload)
    }})
    .then(res => res.json())
    .then(data => {{
      if (data.status === 'applied') {{
        statusEl.textContent = `Directivas aplicadas para el próximo turno. ${{data.summary}}`;
      }} else {{
        statusEl.textContent = `Error: ${{data.error}}`;
      }}
    }})
    .catch(err => {{
      statusEl.textContent = 'Error de conexión. ¿Está el servidor Flask activo?';
      console.error("Directives POST error:", err);
    }});
  }});
}})();
</script>
<script>
// ── Live Mode ──────────────────────────────────────────────────────
const liveModeBtn = document.getElementById("liveModeBtn");
const liveModeStatus = document.getElementById("live-mode-status");
let liveMode = false;
let liveUpdateInterval;

liveModeBtn.addEventListener("click", () => {{
  liveMode = !liveMode;
  if (liveMode) {{
    liveModeBtn.textContent = "🟢 Live Mode";
    liveModeStatus.textContent = "Connecting...";
    liveUpdateInterval = setInterval(liveUpdate, 2000);
  }} else {{
    liveModeBtn.textContent = "🔴 Live Mode";
    liveModeStatus.textContent = "";
    clearInterval(liveUpdateInterval);
  }}
}});

function liveUpdate() {{
  fetch("http://127.0.0.1:5000/data")
    .then(response => response.json())
    .then(data => {{
      liveModeStatus.textContent = "Connected";
      const nTurnsSpan = document.getElementById("n_turns_span");
      if (nTurnsSpan) {{
        nTurnsSpan.textContent = data.length;
      }}
      // Update charts and other elements here
      // For now, just log the data to the console
      console.log(data);
    }})
    .catch(error => {{
      liveModeStatus.textContent = "Connection failed. Is the server running?";
      console.error("Error fetching live data:", error);
    }});
}}
</script>
</body>
</html>"""

    return html
