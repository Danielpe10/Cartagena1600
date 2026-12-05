# -*- coding: utf-8 -*-
# play_server.py  –  Cartagena | Interactive Game Server
#
# Launch:
#   python play_server.py                          # default scenario
#   python play_server.py --scenario frontier      # frontier scenario
#   python play_server.py --start 1586 --spectate  # the city after Drake's fire (scenario cartagena_1600)
#   python play_server.py --seed 1700 --port 5000
#
# Or via main.py:
#   python runs/main.py --play --scenario frontier

import os, sys, json, threading, webbrowser, argparse, atexit, datetime
from typing import Optional

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from flask import Flask, jsonify, request, render_template_string, send_from_directory
from flask_cors import CORS
import config as cfg
from engine import SimEngine
from trade_policy import PlayerDirectives, TradePolicy
import city_map as _city_map

app  = Flask(__name__)
CORS(app)
_sim: Optional[SimEngine] = None
_recorder = None          # run_record.RunRecorder of this run (set in __main__)

# ── Production-chain groups (for tariff & import panels) ─────────────────────
CHAIN_GROUPS = [
    ("Textiles",  ["raw_cotton",    "cloth",        "clothing"     ]),
    ("Rones",     ["sugar_cane",    "molasses",     "rum"          ]),
    ("Tabaco",    ["tobacco_leaf",  "cured_tobacco","cigars"       ]),
    ("Cacao",     ["cacao_beans",   "cacao_paste",  "chocolate"    ]),
    ("Cereales",  ["grain",         "flour",        "bread"        ]),
    ("Carne",     ["livestock",     "cured_meat",   "sausages"     ]),
    ("Pesca",     ["fresh_fish",    "salted_fish",  "smoked_fish"  ]),
    ("Tinturas",  ["raw_indigo",    "indigo_cake",  "indigo_dye"   ]),
    ("Medicina",  ["quinine_bark",  "dried_quina",  "quina_extract"]),
    ("Metales",   ["gold_dust",     "gold_bar",     "gold_coin",
                   "iron_ore",      "iron_ingots",  "tools"        ]),
    ("Construcción", ["timber_log", "cut_timber",   "clay",         "fired_brick",
                      "teja",       "piedra",       "cal"          ]),
    ("Lujo",      ["fine_linen",    "wine_cask",    "paper_bundle" ]),
]

# Spanish display names for goods
GOOD_NAMES = {
    "raw_cotton":"Algodón crudo","cloth":"Tela","clothing":"Ropa",
    "sugar_cane":"Caña de azúcar","molasses":"Melaza","rum":"Ron",
    "tobacco_leaf":"Hoja de tabaco","cured_tobacco":"Tabaco curado","cigars":"Cigarros",
    "cacao_beans":"Granos de cacao","cacao_paste":"Pasta de cacao","chocolate":"Chocolate",
    "grain":"Grano","flour":"Harina","bread":"Pan",
    "livestock":"Ganado","cured_meat":"Carne curada","sausages":"Embutidos",
    "fresh_fish":"Pescado fresco","salted_fish":"Pescado salado","smoked_fish":"Pescado ahumado",
    "raw_indigo":"Índigo crudo","indigo_cake":"Índigo cake","indigo_dye":"Tinte índigo",
    "quinine_bark":"Corteza de quina","dried_quina":"Quina seca","quina_extract":"Extracto de quina",
    "gold_dust":"Polvo de oro","gold_bar":"Barra de oro","gold_coin":"Moneda de oro",
    "iron_ore":"Mineral de hierro","iron_ingots":"Lingotes de hierro","tools":"Herramientas",
    "fine_linen":"Lino fino","wine_cask":"Tonel de vino","paper_bundle":"Resma de papel",
    "timber_log":"Troncos","cut_timber":"Madera serrada",
    "clay":"Arcilla","fired_brick":"Ladrillo cocido",
    "piedra":"Piedra coralina","cal":"Cal","teja":"Teja",
}

# ── Build tariff & import panel HTML fragments ────────────────────────────────
def _tariff_rows_html() -> str:
    rows = []
    for chain_label, goods in CHAIN_GROUPS:
        rows.append(f'<div class="chain-label">{chain_label}</div>')
        rows.append('<div class="tariff-grid">')
        for g in goods:
            if g not in cfg.FOB_PRICES:
                continue
            name = GOOD_NAMES.get(g, g)
            rows.append(f'''
  <div class="tariff-item">
    <label for="tar_{g}">{name}</label>
    <input type="range" id="tar_{g}" min="0" max="150" value="0" step="5"
           oninput="document.getElementById('tarv_{g}').textContent=this.value+'%'">
    <span id="tarv_{g}" class="tariff-val">0%</span>
  </div>''')
        rows.append('</div>')
    return '\n'.join(rows)


# F1.1 — Build alcabala-per-product sliders (mirrors tariff grid, max 25 %).
# Default values match config.PRODUCT_ALCABALA so the slider initialises at
# the static default; player overrides take precedence once applied.
_ALCABALA_DEFAULTS = cfg.PRODUCT_ALCABALA   # static defaults for init values

def _alcabala_rows_html() -> str:
    """
    Build the per-product alcabala slider grid for the Gobernador panel.
    Only goods that appear in config.PRODUCT_ALCABALA OR in FOB_PRICES are
    shown — we skip construction materials (timber, clay) which are not
    commercially traded and whose alcabala is not historically relevant.
    """
    # Goods to show — union of PRODUCT_ALCABALA keys + main trade goods
    _shown_goods = {
        "grain", "bread", "flour",
        "raw_cotton", "cloth", "clothing",
        "sugar_cane", "molasses", "rum",
        "tobacco_leaf", "cured_tobacco", "cigars",
        "cacao_beans", "cacao_paste", "chocolate",
        "livestock", "cured_meat", "sausages",
        "fresh_fish", "salted_fish", "smoked_fish",
        "gold_dust", "gold_bar", "gold_coin",
    }
    rows = []
    for chain_label, goods in CHAIN_GROUPS:
        chain_goods = [g for g in goods if g in _shown_goods]
        if not chain_goods:
            continue
        rows.append(f'<div class="chain-label">{chain_label}</div>')
        rows.append('<div class="tariff-grid">')
        for g in chain_goods:
            name    = GOOD_NAMES.get(g, g)
            default = round(_ALCABALA_DEFAULTS.get(g, 0.04) * 100, 1)
            rows.append(f'''
  <div class="tariff-item">
    <label for="alc_{g}">{name}</label>
    <input type="range" id="alc_{g}" min="0" max="25" value="{default}" step="0.5"
           oninput="document.getElementById('alcv_{g}').textContent=parseFloat(this.value).toFixed(1)+'%'">
    <span id="alcv_{g}" class="tariff-val">{default}%</span>
  </div>''')
        rows.append('</div>')
    return '\n'.join(rows)


# ── HTML Game Template ────────────────────────────────────────────────────────
_TARIFF_ROWS  = _tariff_rows_html()
_ALCABALA_ROWS = _alcabala_rows_html()
_FOB_JSON     = json.dumps({k: v for k, v in cfg.FOB_PRICES.items()})
_CHAINS_JSON  = json.dumps([[lbl, goods] for lbl, goods in CHAIN_GROUPS])
_NAMES_JSON   = json.dumps(GOOD_NAMES)
_MARKUP       = cfg.IMPORT_MARKUP_FACTOR
# F1.1 — JSON of product-alcabala defaults so JS can init sliders on load
_ALCABALA_DEFAULTS_JSON = json.dumps({k: round(v*100, 1) for k, v in cfg.PRODUCT_ALCABALA.items()})

# The Construir panel's catalogue: what the engine charges for each building's work
# (player.building_prices), so the page and the charge cannot differ.
from player import building_prices as _building_prices
_BUILD_CATALOGUE_JS = json.dumps(_building_prices(), ensure_ascii=True)

GAME_HTML = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cartagena</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700&family=IM+Fell+English:ital@0;1&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
:root {{
  --parch:#f4ead5; --ink:#3d2b1f; --ink-light:#7a5c44; --gold:#c9922a;
  --gold-lt:#e8b84b; --wood:#8b4513; --wood-dk:#5c2a0a;
  --border:#9e7a4a; --green:#27ae60; --red:#c0392b; --blue:#2980b9;
  --sidebar:#3d2b1f; --sidebar-txt:#f4ead5;
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'IM Fell English',Georgia,serif;background:var(--parch);color:var(--ink);display:flex;flex-direction:column;height:100vh;overflow:hidden;font-size:16px}}

/* ── Top status bar ─────────────────────────── */
#topbar{{
  display:flex;align-items:center;gap:1rem;padding:0.5rem 1rem;
  background:var(--wood-dk);color:var(--parch);font-size:0.95rem;
  border-bottom:2px solid var(--gold);flex-shrink:0;flex-wrap:wrap;
}}
#topbar .lbl{{font-family:'Cinzel',serif;font-size:0.92rem;color:var(--gold-lt);letter-spacing:.08em;display:block}}
#topbar .val{{font-size:1.25rem;font-weight:700}}
.stat-box{{display:flex;flex-direction:column;min-width:75px}}
#nextTurnBtn{{
  margin-left:auto;padding:0.5rem 1.4rem;
  background:var(--gold);color:var(--wood-dk);
  font-family:'Cinzel',serif;font-size:1.0rem;font-weight:700;
  border:2px solid var(--gold-lt);border-radius:3px;cursor:pointer;
  letter-spacing:.06em;transition:background .15s;
}}
#nextTurnBtn:hover{{background:var(--gold-lt)}}
#nextTurnBtn:disabled{{background:#888;cursor:not-allowed}}
#turnMsg{{font-size:0.78rem;color:var(--gold-lt);font-style:italic;margin-left:.5rem}}

/* ── Main two-column layout ──────────────────── */
#main{{display:flex;flex:1;overflow:hidden}}

/* ── Left sidebar (hidden — controls moved to Gobernador tab) ─── */
#sidebar{{display:none}}
.slider-row{{display:flex;align-items:center;gap:.4rem;margin:.3rem 0}}
.slider-row label{{font-size:0.85rem;width:95px;flex-shrink:0;color:var(--ink-light)}}
.slider-row input[type=range]{{flex:1;accent-color:var(--gold)}}
.slider-row .sv{{font-size:0.85rem;width:55px;text-align:right;color:var(--ink)}}

.import-item{{display:grid;grid-template-columns:1fr auto 52px 54px;align-items:center;gap:.25rem;margin:.1rem 0}}
.imp-name{{font-size:0.75rem;color:var(--ink-light)}}
.imp-fob{{font-size:0.7rem;color:#888}}

/* ── Right game area ────────────────────────── */
#gameArea{{flex:1;display:flex;flex-direction:column;overflow:hidden}}

/* Event log — hidden (events surfaced in player panel / turn log instead) */
#eventLog{{ display:none }}

/* Charts area */
#chartsArea{{flex:1;display:flex;flex-direction:column;overflow:hidden;padding:.4rem .7rem;min-height:0}}
.chart-tabs{{display:flex;gap:.4rem;margin-bottom:.4rem;flex-shrink:0}}
.ctab{{
  font-family:'Cinzel',serif;font-size:0.92rem;letter-spacing:.06em;
  padding:.35rem 1rem;border:1px solid var(--border);background:transparent;
  color:var(--ink-light);cursor:pointer;border-radius:2px;
}}
.ctab.active{{background:var(--wood-dk);color:var(--parch);border-color:var(--wood-dk)}}
.chart-panels{{flex:1;overflow:hidden;min-height:0}}
.chart-panel{{display:none;height:100%;flex-direction:column;overflow-y:auto}}
.chart-panel.active{{display:flex}}
.chart-title-row{{display:grid;grid-template-columns:1fr 1fr;gap:.4rem;flex-shrink:0;margin-bottom:.1rem}}
.chart-title{{font-family:'Cinzel',serif;font-size:0.88rem;color:var(--ink-light);
  letter-spacing:.05em;text-align:center;padding:.16rem 0;border-bottom:1px solid var(--border)}}
.charts-row{{display:grid;grid-template-columns:1fr 1fr;gap:.4rem;flex-shrink:0;height:190px}}
.cw{{position:relative;min-height:0}}
.cw canvas{{position:absolute;top:0;left:0;width:100%!important;height:100%!important}}

/* Section titles within tabs */
.tab-section-title{{font-family:'Cinzel',serif;font-size:0.95rem;color:var(--gold);
  letter-spacing:.07em;padding:.4rem 0 .16rem;border-bottom:1px solid var(--border);
  margin-top:.5rem;flex-shrink:0}}

/* Demand & production tables (Ciudad tab) */
#demandWrap,#prodWrap,#prodDemandWrap{{flex-shrink:0;overflow-x:auto;margin-bottom:.2rem}}
#demandTable,#prodTable,#prodDemandTable{{width:100%;border-collapse:collapse;font-size:0.86rem}}
#demandTable th,#prodTable th,#prodDemandTable th{{font-family:'Cinzel',serif;font-size:0.88rem;color:var(--ink-light);
  letter-spacing:.05em;border-bottom:1px solid var(--border);padding:.2rem .5rem;text-align:left}}
#demandTable td,#prodTable td,#prodDemandTable td{{padding:.17rem .45rem;border-bottom:1px dotted #d4b896}}
.st-poor{{color:#c9922a}}.st-middle{{color:#2980b9}}.st-high{{color:#8e44ad}}
.cell-deficit{{color:var(--red);font-weight:700}}.cell-ok{{color:var(--green)}}

/* Market ledger table (Economía tab) */
#marketWrap{{flex-shrink:0;overflow-x:auto;margin-bottom:.2rem}}
#marketTable{{width:100%;border-collapse:collapse;font-size:0.86rem}}
#marketTable th{{font-family:'Cinzel',serif;font-size:0.88rem;color:var(--ink-light);
  letter-spacing:.06em;border-bottom:1px solid var(--border);padding:.2rem .5rem;text-align:left}}
#marketTable td{{padding:.14rem .45rem;border-bottom:1px dotted #d4b896}}
.chain-row{{background:#f0e6ce;font-family:'Cinzel',serif;font-size:0.88rem;
  letter-spacing:.06em;color:var(--gold)}}

/* Spending sliders inline in Gobernador tab */
.spend-inline{{flex-shrink:0;padding:.5rem .4rem;border-top:1px solid var(--border);margin-top:.4rem}}
.spend-inline-grid{{display:grid;grid-template-columns:1fr 1fr;gap:.2rem .8rem;margin-top:.4rem}}
.spend-inline .slider-row{{display:flex;align-items:center;gap:.3rem}}
.spend-inline .slider-row label{{font-size:0.85rem;width:80px;flex-shrink:0;color:var(--ink-light)}}
.spend-inline .slider-row input[type=range]{{flex:1;accent-color:var(--gold)}}
.spend-inline .slider-row .sv{{font-size:0.85rem;width:56px;text-align:right;color:var(--ink)}}

/* Política Fiscal in Gobernador tab */
.gov-fiscal{{flex-shrink:0;padding:.5rem .4rem;border-top:1px solid var(--border);margin-top:.4rem}}
.gov-fiscal h4{{font-family:'Cinzel',serif;font-size:1.0rem;color:var(--gold);letter-spacing:.08em;
  margin-bottom:.5rem;text-transform:uppercase}}
.acc-toggle{{
  cursor:pointer;font-family:'Cinzel',serif;font-size:0.95rem;color:var(--ink-light);
  letter-spacing:.06em;padding:.35rem 0;border-bottom:1px solid var(--border);margin:.5rem 0 0;
  display:flex;justify-content:space-between;align-items:center;
}}
.acc-body{{max-height:0;overflow:hidden;transition:max-height .25s ease}}
.acc-body.open{{max-height:3000px}}
.chain-label{{font-size:0.92rem;color:var(--gold);letter-spacing:.07em;margin:.45rem 0 .15rem;
  text-transform:uppercase;border-bottom:1px solid var(--border);padding-bottom:.1rem}}
.tariff-grid,.import-grid{{display:flex;flex-direction:column;gap:.2rem}}
.tariff-item{{display:grid;grid-template-columns:1fr auto auto;align-items:center;gap:.35rem}}
.tariff-item label{{font-size:0.82rem;color:var(--ink-light)}}
.tariff-item input[type=range]{{width:80px;accent-color:var(--gold)}}
.tariff-val{{font-size:0.82rem;width:35px;text-align:right;color:var(--ink)}}
#applyBtn{{
  margin-top:.6rem;padding:.5rem 1.3rem;
  background:var(--red);color:#fff;font-family:'Cinzel',serif;
  font-size:0.86rem;letter-spacing:.06em;border:none;cursor:pointer;border-radius:2px;
}}
#applyBtn:hover{{background:#a93226}}
#applyStatus{{font-size:0.78rem;color:var(--ink-light);margin-top:.3rem;font-style:italic}}

/* F9: Pending imports list */
.transit-table{{width:100%;border-collapse:collapse;font-size:0.86rem}}
.transit-table th{{color:var(--ink-light);text-align:left;padding:4px 6px;border-bottom:1px solid var(--border);font-weight:600}}
.transit-table td{{padding:4px 6px;border-bottom:1px solid #e8dfc8}}
.transit-table .spread-pill{{display:inline-block;padding:0 6px;border-radius:3px;font-size:0.8rem;background:#d4edda;color:#155724;font-weight:600}}

/* Ciudad tab: buildings table */
.bldg-table{{width:100%;border-collapse:collapse;font-size:0.86rem;margin-bottom:.4rem;table-layout:auto}}
.bldg-table th{{background:var(--wood);color:var(--parch);text-align:left;padding:6px 9px;font-family:Cinzel,serif;font-size:0.9rem;font-weight:600;white-space:nowrap}}
.bldg-table th[style*="text-align:right"]{{text-align:right}}
.bldg-table td{{padding:5px 8px;border-bottom:1px solid var(--border);vertical-align:middle;white-space:nowrap}}
.bldg-table tr:hover td{{background:rgba(180,140,60,.08)}}
.bldg-type-farm{{color:#27ae60;font-weight:600}}
.bldg-type-mill{{color:#2980b9;font-weight:600}}
.bldg-type-workshop{{color:#8e44ad;font-weight:600}}
.bldg-type-bodega{{color:#d35400;font-weight:600}}
.bldg-type-other{{color:var(--ink-light);font-weight:600}}
.occ-bar{{display:inline-block;height:7px;border-radius:3px;background:var(--gold);vertical-align:middle;margin-right:4px}}
.clear-btn{{font-size:0.68rem;font-family:inherit;background:rgba(180,140,60,.15);border:1px solid var(--border);color:var(--ink-light);padding:1px 6px;border-radius:3px;cursor:pointer;margin-left:6px;vertical-align:middle}}
.clear-btn:hover{{background:rgba(180,140,60,.3);color:var(--ink)}}
.chart-title{{display:flex;align-items:center;gap:0}}
/* ── Facciones tab ────────────────────────────────────────────── */
.fac-panel{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:.45rem;margin-bottom:.55rem}}
.strata-2col{{display:grid;grid-template-columns:1fr 1fr;gap:.45rem;margin-bottom:.55rem}}
.fac-card{{background:rgba(158,122,74,.06);border:1px solid var(--border);border-radius:3px;padding:.65rem;font-size:.72rem}}
.fac-title{{font-family:Cinzel,serif;font-size:0.72rem;letter-spacing:.1em;text-transform:uppercase;color:var(--gold);margin-bottom:.45rem;border-bottom:1px solid var(--border);padding-bottom:.22rem}}
.fac-bar-wrap{{background:rgba(158,122,74,.2);height:7px;border-radius:2px;overflow:hidden;margin:.18rem 0 .35rem;flex:1}}
.fac-row{{display:flex;justify-content:space-between;margin:.18rem 0;font-size:.71rem}}
.fac-diag{{font-size:.66rem;color:var(--ink);font-style:italic;line-height:1.38;margin-top:.38rem;padding:.28rem .45rem;border-left:3px solid var(--border);background:rgba(158,122,74,.05)}}
.gb-row{{margin-bottom:.28rem}}
.enc-btn{{background:#2a1a05;border:1px solid #8a6a2a;color:#e0c87a;font-family:monospace;font-size:.73rem;padding:.4rem .7rem;border-radius:3px;cursor:pointer;text-align:left;transition:background .15s}}
.enc-btn:hover{{background:#3a2a10;color:#ffd600}}
.gb-label{{display:flex;justify-content:space-between;font-size:.64rem;margin-bottom:.07rem}}
.gb-track{{background:rgba(158,122,74,.18);height:4px;border-radius:1px;overflow:hidden}}
.voz-text{{font-size:.65rem;font-style:italic;margin-top:.38rem;line-height:1.32;padding:.28rem .45rem;border-left:3px solid var(--border)}}
#panelFacciones{{display:none!important}}  /* merged into panelPolitica */

/* ── Faction threat message popup — removed ─────────── */
#threatOverlay{{display:none!important}}
#threatOverlay_UNUSED{{
  position:fixed;bottom:1.5rem;right:1.5rem;
  max-width:320px;min-width:260px;
  background:var(--parch);
  border:2px solid var(--gold);
  border-radius:4px;
  box-shadow:0 4px 24px rgba(61,43,31,.55);
  padding:.85rem 1rem;
  z-index:9999;
  display:none;
  font-family:'IM Fell English',Georgia,serif;
  animation:scrollIn .4s ease-out;
}}
@keyframes scrollIn{{
  from{{opacity:0;transform:translateY(30px) scale(.97)}}
  to  {{opacity:1;transform:translateY(0)   scale(1)}}
}}
#threatOverlay.visible{{display:block}}
#threatHead{{
  display:flex;align-items:center;gap:.65rem;
  border-bottom:1px solid var(--border);
  padding-bottom:.55rem;margin-bottom:.55rem;
}}
#threatPortrait{{flex-shrink:0}}
#threatSender{{
  font-family:'Cinzel',serif;font-size:.78rem;
  font-weight:700;color:var(--gold);letter-spacing:.06em;
}}
#threatSubject{{
  font-size:.65rem;color:var(--ink-light);
  font-style:italic;margin-top:.12rem;
}}
#threatBody{{
  font-size:.75rem;line-height:1.55;color:var(--ink);
  font-style:italic;white-space:pre-wrap;
}}
#threatSeal{{
  text-align:right;margin-top:.55rem;font-size:.62rem;
  color:var(--ink-light);border-top:1px solid var(--border);
  padding-top:.35rem;
}}
#threatClose{{
  display:block;width:100%;margin-top:.5rem;
  background:var(--gold);color:var(--wood-dk);
  font-family:'Cinzel',serif;font-size:.7rem;font-weight:700;
  border:1px solid var(--gold-lt);border-radius:3px;
  padding:.28rem .5rem;cursor:pointer;letter-spacing:.05em;
}}
#threatClose:hover{{background:var(--gold-lt)}}
#threatBadge{{
  position:fixed;bottom:1.5rem;right:1.5rem;
  background:var(--red);color:#fff;
  font-family:'Cinzel',serif;font-size:.65rem;font-weight:700;
  border-radius:50%;width:22px;height:22px;
  display:flex;align-items:center;justify-content:center;
  z-index:10000;pointer-events:none;
  animation:pulse .7s infinite alternate;
}}
@keyframes pulse{{from{{transform:scale(1)}}to{{transform:scale(1.25)}}}}

/* ── Phase B.3: Jugador (Player) panel ──────────────────────── */
#panelJugador{{overflow-y:auto;padding:.5rem .4rem}}
.player-header{{
  display:grid;grid-template-columns:repeat(4,1fr);gap:.4rem;
  margin-bottom:.55rem;
}}
.player-stat-card{{
  background:rgba(158,122,74,.08);border:1px solid var(--border);
  border-radius:3px;padding:.5rem .7rem;
}}
.player-stat-card .ps-label{{
  font-family:'Cinzel',serif;font-size:.65rem;letter-spacing:.1em;
  text-transform:uppercase;color:var(--gold);margin-bottom:.22rem
}}
.player-stat-card .ps-val{{
  font-size:1.1rem;font-weight:700;color:var(--ink);line-height:1.2
}}
.player-stat-card .ps-sub{{font-size:.65rem;color:var(--ink-light);margin-top:.12rem}}
.ps-val.positive{{color:var(--green)}}.ps-val.negative{{color:var(--red)}}

/* Order tables */
.order-table{{width:100%;border-collapse:collapse;font-size:.84rem;margin-bottom:.2rem}}
.order-table th{{
  font-family:'Cinzel',serif;font-size:.82rem;color:var(--ink-light);
  letter-spacing:.05em;border-bottom:1px solid var(--border);
  padding:.2rem .5rem;text-align:left;
}}
.order-table td{{padding:.17rem .5rem;border-bottom:1px dotted #d4b896;vertical-align:middle}}
.order-table tr:hover td{{background:rgba(180,140,60,.06)}}
.order-badge{{display:inline-block;padding:1px 6px;border-radius:3px;font-size:.72rem;font-weight:700}}
.badge-buy{{background:#d4edda;color:#155724}}
.badge-sell{{background:#fff3cd;color:#856404}}
.badge-mine{{background:rgba(201,146,42,.18);color:var(--wood-dk);border:1px solid var(--border)}}
.badge-npc{{background:rgba(0,0,0,.07);color:var(--ink-light)}}
.player-no-orders{{font-size:.78rem;color:var(--ink-light);font-style:italic;padding:.3rem .5rem}}

/* Building income table */
.building-income-table{{width:100%;border-collapse:collapse;font-size:.84rem;margin-bottom:.2rem}}
.building-income-table th{{
  font-family:'Cinzel',serif;font-size:.82rem;color:var(--ink-light);
  letter-spacing:.05em;border-bottom:1px solid var(--border);
  padding:.2rem .5rem;text-align:left;
}}
.building-income-table td{{padding:.17rem .5rem;border-bottom:1px dotted #d4b896}}
.income-pos{{color:var(--green);font-weight:700}}
.income-neg{{color:var(--red);font-weight:700}}

/* P&L mini chart */
#pnlChartWrap{{flex-shrink:0;height:130px;position:relative;margin-bottom:.5rem}}
#pnlChartWrap canvas{{position:absolute;top:0;left:0;width:100%!important;height:100%!important}}

/* Action buttons */
.player-action-row{{display:flex;gap:.5rem;flex-wrap:wrap;margin:.4rem 0}}
.player-btn{{
  font-family:'Cinzel',serif;font-size:.72rem;letter-spacing:.06em;
  padding:.3rem .8rem;border-radius:3px;cursor:pointer;
  border:1px solid var(--border);background:transparent;color:var(--ink-light);
}}
.player-btn:hover{{background:rgba(180,140,60,.12);color:var(--ink)}}
.player-btn.primary{{background:var(--gold);color:var(--wood-dk);border-color:var(--gold-lt);font-weight:700}}
.player-btn.primary:hover{{background:var(--gold-lt)}}
.player-btn.danger{{background:var(--red);color:#fff;border-color:#a93226}}
.player-btn.danger:hover{{background:#a93226}}

/* No-player placeholder */
.player-inactive{{
  display:flex;flex-direction:column;align-items:center;justify-content:center;
  padding:2rem 1rem;text-align:center;color:var(--ink-light);font-style:italic;
}}
.player-inactive .big-icon{{font-size:3rem;margin-bottom:.5rem;opacity:.4}}

/* ── Jugador sub-tabs ──────────────────────────────────────── */
.jugador-tabs{{
  display:flex;gap:.3rem;padding:.3rem .4rem .0rem;flex-shrink:0;
  border-bottom:2px solid var(--border);background:rgba(158,122,74,.06);
}}
.jtab{{
  font-family:'Cinzel',serif;font-size:0.8rem;letter-spacing:.05em;
  padding:.28rem .85rem;border:1px solid var(--border);background:transparent;
  color:var(--ink-light);cursor:pointer;border-radius:2px 2px 0 0;border-bottom:none;
}}
.jtab.active{{background:var(--parch);color:var(--ink);border-color:var(--border);font-weight:700}}
.jtab:hover:not(.active){{background:rgba(158,122,74,.14)}}
.jugador-panel{{padding:.4rem .5rem;flex:1;overflow-y:auto}}

/* ── Player forms ──────────────────────────────────────────── */
.player-form{{
  background:rgba(158,122,74,.06);border:1px solid var(--border);
  border-radius:3px;padding:.55rem .7rem;margin:.2rem 0 .5rem;flex-shrink:0;
}}
.form-row{{display:flex;align-items:center;gap:.4rem;margin:.22rem 0;flex-wrap:wrap}}
.form-row label{{font-size:.82rem;color:var(--ink-light);width:130px;flex-shrink:0}}
.form-inp{{
  width:110px;padding:.22rem .4rem;border:1px solid var(--border);
  background:var(--parch);color:var(--ink);font-family:inherit;font-size:.85rem;
  border-radius:2px;
}}
.form-sel{{
  padding:.22rem .3rem;border:1px solid var(--border);background:var(--parch);
  color:var(--ink);font-family:inherit;font-size:.85rem;border-radius:2px;min-width:130px;
}}
.form-btn{{
  padding:.28rem .85rem;font-family:'Cinzel',serif;font-size:.78rem;
  letter-spacing:.05em;border:none;cursor:pointer;border-radius:2px;font-weight:700;
}}
.form-btn.green{{background:var(--green);color:#fff}}
.form-btn.green:hover{{background:#219a52}}
.form-btn.red{{background:var(--red);color:#fff}}
.form-btn.red:hover{{background:#a93226}}
.form-msg{{font-size:.78rem;color:var(--ink-light);margin-top:.2rem;font-style:italic;min-height:1.1em}}
.form-msg.ok{{color:var(--green);font-style:normal;font-weight:700}}
.form-msg.err{{color:var(--red);font-style:normal;font-weight:700}}

/* ── Fleet ship cards ──────────────────────────────────────── */
.ship-card{{
  border:1px solid var(--border);border-radius:4px;padding:.5rem .7rem;
  background:rgba(41,128,185,.07);min-width:160px;max-width:220px;font-size:.82rem;
}}
.ship-card .ship-name{{font-family:'Cinzel',serif;font-size:.88rem;color:var(--gold);margin-bottom:.25rem}}
.ship-card .ship-status-docked{{color:var(--green);font-weight:700}}
.ship-card .ship-status-at_sea{{color:var(--blue);font-weight:700;font-style:italic}}

/* ── Owned building control cards ─────────────────────────── */
.bldg-ctrl-card{{
  border:1px solid var(--border);border-radius:4px;padding:.5rem .7rem;
  background:rgba(143,68,173,.06);margin:.25rem 0;font-size:.82rem;
}}
.bldg-ctrl-card .bc-title{{font-family:'Cinzel',serif;font-size:.85rem;color:var(--gold);margin-bottom:.3rem}}
.bldg-ctrl-row{{display:flex;align-items:center;gap:.4rem;margin:.18rem 0;flex-wrap:wrap}}
.bldg-ctrl-row label{{font-size:.8rem;color:var(--ink-light);width:90px;flex-shrink:0}}
.bldg-ctrl-btn{{
  padding:.2rem .6rem;font-family:'Cinzel',serif;font-size:.72rem;
  background:var(--wood);color:var(--parch);border:none;cursor:pointer;border-radius:2px;
}}
.bldg-ctrl-btn:hover{{background:var(--wood-dk)}}

/* ── Empresa detail cards ──────────────────────────────────── */
.empresa-card{{
  border:1px solid var(--border);border-radius:5px;padding:.55rem .75rem;
  background:rgba(180,140,60,.05);font-size:.83rem;
}}
.empresa-card-header{{
  display:flex;align-items:baseline;gap:.5rem;margin-bottom:.35rem;flex-wrap:wrap;
}}
.empresa-title{{font-family:'Cinzel',serif;font-size:.92rem;color:var(--gold);font-weight:700}}
.empresa-badge{{
  font-size:.68rem;padding:.1rem .4rem;border-radius:3px;border:1px solid var(--border);
  color:var(--ink-light);background:rgba(255,255,255,.4);text-transform:uppercase;letter-spacing:.03em;
}}
.empresa-grid{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:.3rem .8rem;margin:.15rem 0}}
.empresa-kv{{display:flex;flex-direction:column}}
.empresa-kv .ek{{font-size:.7rem;color:var(--ink-light);text-transform:uppercase;letter-spacing:.04em}}
.empresa-kv .ev{{font-size:.85rem;font-weight:600}}
.empresa-inv{{margin-top:.3rem;font-size:.78rem;color:var(--ink)}}
.empresa-inv span{{display:inline-block;background:rgba(180,140,60,.12);border:1px solid var(--border);
  border-radius:3px;padding:.05rem .35rem;margin:.1rem .2rem .1rem 0}}
.empresa-controls{{margin-top:.4rem;display:flex;flex-direction:column;gap:.25rem}}
.empresa-controls label{{font-size:.78rem;color:var(--ink-light)}}
.empresa-ctrl-row{{display:flex;align-items:center;gap:.35rem;flex-wrap:wrap}}
.ec-ctrl-label{{font-size:.78rem;color:var(--ink-light);width:110px;flex-shrink:0}}
.ec-pos{{color:var(--green);font-weight:700}}
.ec-neg{{color:var(--red);font-weight:700}}
.ec-kv{{display:flex;flex-direction:column;min-width:0}}
.ec-kv .ek{{font-size:.68rem;color:var(--ink-light);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}}
.ec-kv .ev{{font-size:.83rem;font-weight:600;line-height:1.2}}
/* ── Diario P&L log ──────────────────────────────────────── */
#diarioTable .d-pos{{color:var(--green);font-weight:700;text-align:right}}
#diarioTable .d-neg{{color:var(--red);font-weight:700;text-align:right}}
#diarioTable .d-neu{{color:var(--ink-light);text-align:right}}
</style>
</head>
<body>

<!-- ── Top status bar ──────────────────────────────────────── -->
<div id="topbar">
  <div class="stat-box"><span class="lbl">Turno</span><span class="val" id="sTurn">—</span></div>
  <div class="stat-box"><span class="lbl">Ciudad</span><span class="val" id="sTier">—</span></div>
  <div class="stat-box"><span class="lbl">Población</span><span class="val" id="sPop">—</span></div>
  <div class="stat-box"><span class="lbl">Satisfacción</span><span class="val" id="sHap">—</span></div>
  <div class="stat-box"><span class="lbl">Tesoro</span><span class="val" id="sTreasury">—</span></div>
  <div class="stat-box"><span class="lbl">Alcabala</span><span class="val" id="sTax">—</span></div>
  <span id="turnMsg"></span>
  <button id="nextTurnBtn" onclick="nextTurn()">▶ Siguiente Turno</button>
  <button onclick="saveRunLog()" style="padding:.4rem .9rem;background:#4a3728;color:var(--gold-lt);
    font-family:'Cinzel',serif;font-size:0.75rem;border:1px solid var(--gold);border-radius:3px;
    cursor:pointer;letter-spacing:.04em;" title="Guardar log ahora">💾 Guardar Log</button>
</div>

<!-- ── Main layout ─────────────────────────────────────────── -->
<div id="main">

  <!-- Left sidebar (hidden) -->
  <div id="sidebar"></div>

  <!-- Right game area -->
  <div id="gameArea">

    <!-- Event log -->
    <div id="eventLog">
      <em style="color:var(--ink-light);font-size:0.72rem">Eventos del último turno aparecerán aquí…</em>
    </div>

    <!-- Charts -->
    <div id="chartsArea">
      <div class="chart-tabs">
        <button class="ctab active" id="tabJugador" onclick="showChartTab('panelJugador',this)">💰 Jugador</button>
        <button class="ctab" onclick="showChartTab('panelViva',this)">🏰 Ciudad Viva</button>
        <button class="ctab" onclick="showChartTab('panelCiudad',this)">Ciudad</button>
        <button class="ctab" onclick="showChartTab('panelEco',this)">Economía</button>
        <button class="ctab" onclick="showChartTab('panelMapa',this)">Mapa</button>
        <button class="ctab" onclick="showChartTab('panelPolitica',this)">⚜ Política</button>
      </div>
      <div class="chart-panels">

        <!-- ── Ciudad Viva (pixel art) ──────────────────────── -->
        <div class="chart-panel" id="panelViva" style="flex-direction:column;padding:0;overflow:hidden;position:relative">
          <canvas id="cityCanvas" style="width:100%;display:block;image-rendering:pixelated;background:#1a1228"></canvas>
          <div id="cityLegend" style="display:flex;gap:.5rem;flex-wrap:wrap;padding:.3rem .5rem;background:#0d0a14;border-top:1px solid #3d2b1f;flex-shrink:0"></div>
          <!-- F2.4 WASD hint -->
          <div style="position:absolute;bottom:2.1rem;right:.5rem;font-size:.6rem;color:#6a5a3a;font-family:monospace;pointer-events:none">WASD / ↑↓←→ mover gobernador</div>
          <!-- F2.4 Encounter toast -->
          <div id="encToast" style="position:absolute;top:.5rem;right:.5rem;background:rgba(30,15,5,.92);color:#ffd600;font-family:monospace;font-size:.75rem;padding:.35rem .7rem;border:1px solid #8a6a2a;border-radius:4px;opacity:0;transition:opacity .5s;pointer-events:none;max-width:220px"></div>
          <!-- F2.4 Encounter modal -->
          <div id="encModal" style="display:none;position:absolute;inset:0;background:rgba(10,5,0,.82);align-items:center;justify-content:center;z-index:20">
            <div style="background:#1a0e05;border:2px solid #8a6a2a;border-radius:6px;padding:1.2rem 1.5rem;max-width:340px;width:90%;color:#e0c87a;font-family:monospace">
              <div style="font-size:2rem;text-align:center;margin-bottom:.4rem" id="encIcon">⚔</div>
              <div style="font-size:.9rem;font-weight:bold;color:#ffd600;margin-bottom:.5rem;text-align:center" id="encName">Encuentro</div>
              <div style="font-size:.75rem;color:#c8a878;margin-bottom:1rem;line-height:1.4" id="encDesc"></div>
              <div id="encBtns" style="display:flex;flex-direction:column;gap:.4rem"></div>
            </div>
          </div>
        </div>

        <!-- ── Ciudad ─────────────────────────────────────────── -->
        <div class="chart-panel" id="panelCiudad">
          <div class="chart-title-row">
            <div class="chart-title">Población y Vivienda</div>
            <div class="chart-title">Satisfacción por Estrato</div>
          </div>
          <div class="charts-row">
            <div class="cw"><canvas id="popChart"></canvas></div>
            <div class="cw"><canvas id="hapChart"></canvas></div>
          </div>
          <div class="tab-section-title">Demanda Local</div>
          <div id="demandWrap">
            <table id="demandTable">
              <thead><tr>
                <th>Bien</th><th>Estrato</th><th>Necesita</th><th>Disponible</th>
                <th>Cobertura</th><th>Precio local</th><th>Estado</th>
              </tr></thead>
              <tbody id="demandBody">
                <tr><td colspan="7" style="text-align:center;color:var(--ink-light)">Esperando primer turno…</td></tr>
              </tbody>
            </table>
          </div>
          <!-- ── Demanda de Producción ── -->
          <div class="tab-section-title" style="margin-top:.8rem">⚙ Demanda de Producción</div>
          <div id="prodDemandWrap">
            <table id="prodDemandTable">
              <thead><tr>
                <th>Demandante</th>
                <th>Bien (insumo)</th>
                <th>Inventario</th>
                <th>Necesita</th>
                <th>Comprado</th>
                <th>Cobertura</th>
                <th>Precio local</th>
                <th>Estado</th>
              </tr></thead>
              <tbody id="prodDemandBody">
                <tr><td colspan="8" style="text-align:center;color:var(--ink-light)">Esperando primer turno…</td></tr>
              </tbody>
            </table>
          </div>

          <div class="tab-section-title" style="margin-top:.8rem">Edificios de Producción</div>
          <div id="bldgWrap" style="overflow-x:auto;flex-shrink:0">
            <table id="bldgTable" class="bldg-table">
              <thead><tr>
                <th style="min-width:140px">Agente</th>
                <th style="min-width:95px;text-align:right">Oro (PoE)</th>
                <th style="min-width:130px">Tipo</th>
                <th style="min-width:80px">Cadena</th>
                <th style="min-width:110px">Bien producido</th>
                <th style="min-width:80px;text-align:right">Trabajadores</th>
                <th style="min-width:80px;text-align:right">Producidos</th>
                <th style="min-width:80px;text-align:right">Inventario</th>
                <th style="min-width:70px;text-align:right">Vendido</th>
                <th style="min-width:90px;text-align:right">Precio (PoE)</th>
                <th style="min-width:90px;text-align:right">Ingreso (PoE)</th>
                <th style="min-width:80px;text-align:right">Salarios</th>
                <th style="min-width:90px;text-align:right">Costos Total</th>
                <th style="min-width:90px;text-align:right;font-weight:700">Ganancia</th>
              </tr></thead>
              <tbody id="bldgBody"><tr><td colspan="14" style="text-align:center;color:var(--ink-light)">Esperando primer turno…</td></tr></tbody>
            </table>
          </div>

          <!-- ── Flotas y Comercio (Merchant panel) ── -->
          <div class="tab-section-title" style="margin-top:.8rem">⛵ Flotas y Comercio</div>
          <div id="merchantWrap" style="overflow-x:auto;flex-shrink:0">
            <table class="bldg-table" id="merchantTable">
              <thead><tr>
                <th style="min-width:140px">Mercader</th>
                <th style="min-width:90px">Oro (PoE)</th>
                <th style="min-width:60px;text-align:right">Tripul.</th>
                <th style="min-width:70px;text-align:right">Flotas activas</th>
                <th style="min-width:200px">Carga en tránsito</th>
                <th style="min-width:90px;text-align:right">Valor carga</th>
                <th style="min-width:90px;text-align:right">Ingreso turno</th>
                <th style="min-width:80px;text-align:right">Gastos</th>
                <th style="min-width:90px;text-align:right;font-weight:700">Ganancia</th>
              </tr></thead>
              <tbody id="merchantBody">
                <tr><td colspan="9" style="text-align:center;color:var(--ink-light)">Esperando primer turno…</td></tr>
              </tbody>
            </table>
          </div>

          <!-- ── Bodegas y Almacenes panel ── -->
          <div class="tab-section-title" style="margin-top:.8rem">🏛 Bodegas y Almacenes</div>
          <div id="bodegaWrap" style="overflow-x:auto;flex-shrink:0">
            <table class="bldg-table" id="bodegaTable">
              <thead><tr>
                <th style="min-width:140px">Bodega</th>
                <th style="min-width:90px">Oro (PoE)</th>
                <th style="min-width:110px">Trabajadores</th>
                <th style="min-width:80px;text-align:right">Ventas turno</th>
                <th style="min-width:80px;text-align:right">Costos</th>
                <th style="min-width:90px;text-align:right;font-weight:700">Ganancia</th>
                <th style="min-width:220px">Inventario</th>
                <th style="min-width:220px">Importaciones en tránsito</th>
                <th style="min-width:80px">Préstamos</th>
              </tr></thead>
              <tbody id="bodegaBody">
                <tr><td colspan="9" style="text-align:center;color:var(--ink-light)">Esperando primer turno…</td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- ── Economía ──────────────────────────────────────── -->
        <div class="chart-panel" id="panelEco">
          <div class="chart-title-row">
            <div class="chart-title">Precios de Mercado
              <button class="clear-btn" onclick="clearChartData('price')" title="Limpiar gráfica">↺ Limpiar</button>
            </div>
            <div class="chart-title">Volumen de Mercado (uds/turno)
              <button class="clear-btn" onclick="clearChartData('vol')" title="Limpiar gráfica">↺ Limpiar</button>
            </div>
          </div>
          <div class="charts-row">
            <div class="cw"><canvas id="priceChart"></canvas></div>
            <div class="cw"><canvas id="volChart"></canvas></div>
          </div>
          <div class="chart-title-row" style="margin-top:.3rem">
            <div class="chart-title">Oro de los Agentes (PoE)
              <button class="clear-btn" onclick="clearChartData('gold')" title="Limpiar gráfica">↺ Limpiar</button>
            </div>
          </div>
          <div class="charts-row" style="height:160px">
            <div class="cw" style="max-width:100%"><canvas id="goldChart"></canvas></div>
          </div>
          <div class="tab-section-title">Bolsas Estamentales (PoE)</div>
          <table style="width:100%;border-collapse:collapse;font-size:0.85rem;margin-bottom:.4rem">
            <thead><tr style="background:var(--wood);color:var(--parch)">
              <th style="padding:4px 8px;text-align:left">Estamento</th>
              <th style="padding:4px 8px;text-align:right" title="Salarios + dotación de la Corona este turno">+ Ingreso</th>
              <th style="padding:4px 8px;text-align:right" title="Gasto en bienes de consumo este turno">− Gastado</th>
              <th style="padding:4px 8px;text-align:right" title="Saldo disponible para el próximo turno">Saldo</th>
            </tr></thead>
            <tbody id="strataBody"></tbody>
          </table>
          <div class="tab-section-title">Libro de Mercado</div>
          <div id="marketWrap">
            <table id="marketTable">
              <thead><tr>
                <th style="min-width:120px">Producto</th>
                <th style="min-width:60px">Precio</th>
                <th style="min-width:55px">±Base</th>
                <th style="min-width:75px;text-align:right">Producidos</th>
                <th style="min-width:70px;text-align:right">Cons. Pob.</th>
                <th style="min-width:70px;text-align:right">Cons. Fáb.</th>
                <th style="min-width:72px;text-align:right;font-weight:700">Cons. Total</th>
                <th style="min-width:75px;text-align:right">Importado</th>
                <th style="min-width:65px;text-align:right">Arancel</th>
                <th style="min-width:75px;text-align:right">Exportado</th>
                <th style="min-width:65px;text-align:right">Volumen</th>
                <th style="min-width:90px;text-align:right">Mercado PoE</th>
              </tr></thead>
              <tbody id="marketBody">
                <tr><td colspan="12" style="text-align:center;color:var(--ink-light)">Esperando primer turno…</td></tr>
              </tbody>
            </table>
          </div>

          <!-- ── Cargamentos en Tránsito ─────────────────────────────── -->
          <div class="tab-section-title" style="margin-top:.8rem">⚓ Cargamentos en Tránsito</div>
          <div style="display:flex;gap:1rem;flex-wrap:wrap;align-items:flex-start">
            <!-- Importaciones -->
            <div style="flex:1;min-width:280px">
              <div style="font-size:.78rem;font-weight:600;color:var(--ink-light);margin-bottom:.3rem;letter-spacing:.04em">
                IMPORTACIONES
              </div>
              <div id="transitImportWrap">
                <em style="font-size:.78rem;color:var(--ink-light)">Sin importaciones en tránsito.</em>
              </div>
            </div>
            <!-- Exportaciones -->
            <div style="flex:1;min-width:280px">
              <div style="font-size:.78rem;font-weight:600;color:var(--ink-light);margin-bottom:.3rem;letter-spacing:.04em">
                EXPORTACIONES (Flotas de Mercaderes)
              </div>
              <div id="transitExportWrap">
                <em style="font-size:.78rem;color:var(--ink-light)">Sin exportaciones en tránsito.</em>
              </div>
            </div>
          </div>
        </div>

        <!-- ── Gobernador ─────────────────────────────────────── -->
        <div id="panelGov" style="display:none!important"><!-- merged into panelPolitica -->
          <div class="chart-title-row">
            <div class="chart-title">Tesorería del Gobernador</div>
            <div class="chart-title">Eficiencia de Servicios</div>
          </div>
          <div class="charts-row">
            <div class="cw"><canvas id="govChart"></canvas></div>
            <div class="cw"><canvas id="spendChart"></canvas></div>
          </div>
          <div class="chart-title-row" style="margin-top:.5rem">
            <div class="chart-title">Gastos por Servicio (PoE/turno)</div>
            <div class="chart-title">Ingresos: Alcabala y Aranceles (PoE/turno)</div>
          </div>
          <div class="charts-row">
            <div class="cw"><canvas id="expChart"></canvas></div>
            <div class="cw"><canvas id="incChart"></canvas></div>
          </div>

          <!-- Límites de Gasto -->
          <div class="tab-section-title">Límites de Gasto</div>
          <div class="spend-inline">
            <div class="spend-inline-grid">
              <div class="slider-row">
                <label>Guardias</label>
                <input type="range" id="capGuards" min="0" max="60" value="30" step="1"
                       oninput="document.getElementById('svGuards').textContent=this.value+' PoE'">
                <span class="sv" id="svGuards">30 PoE</span>
              </div>
              <div class="slider-row">
                <label>Patrullas</label>
                <input type="range" id="capPatrols" min="0" max="60" value="40" step="1"
                       oninput="document.getElementById('svPatrols').textContent=this.value+' PoE'">
                <span class="sv" id="svPatrols">40 PoE</span>
              </div>
              <div class="slider-row">
                <label>Sanidad</label>
                <input type="range" id="capSanit" min="0" max="40" value="20" step="1"
                       oninput="document.getElementById('svSanit').textContent=this.value+' PoE'">
                <span class="sv" id="svSanit">20 PoE</span>
              </div>
              <div class="slider-row">
                <label>Vivienda</label>
                <input type="range" id="capHousing" min="0" max="60" value="35" step="1"
                       oninput="document.getElementById('svHousing').textContent=this.value+' PoE'">
                <span class="sv" id="svHousing">35 PoE</span>
              </div>
              <div class="slider-row" title="Escolta Real — reduce pirate attack severity (F3.2)">
                <label>⚓ Escolta Real</label>
                <input type="range" id="capEscolta" min="0" max="60" value="15" step="5"
                       oninput="document.getElementById('svEscolta').textContent=this.value+' PoE'">
                <span class="sv" id="svEscolta">15 PoE</span>
              </div>
            </div>
          </div>

          <!-- Política Fiscal -->
          <div class="gov-fiscal">
            <h4>Política Fiscal</h4>
            <div class="slider-row">
              <label>Alcabala %</label>
              <input type="range" id="taxRate" min="1" max="20" value="4" step="0.5"
                     oninput="document.getElementById('svTax').textContent=parseFloat(this.value).toFixed(1)+'%'">
              <span class="sv" id="svTax">4.0%</span>
            </div>

            <!-- Tariffs accordion -->
            <div class="acc-toggle" onclick="toggleAcc('tariffBody',this)">
              Aranceles de importación <span>▸</span>
            </div>
            <div class="acc-body" id="tariffBody">
              {_TARIFF_ROWS}
            </div>

            <!-- F1.1 — Alcabala por bien accordion -->
            <div class="acc-toggle" onclick="toggleAcc('alcabalaBody',this)">
              Alcabala por bien (0–25 %) <span>▸</span>
            </div>
            <div class="acc-body" id="alcabalaBody">
              <div style="font-size:0.75rem;color:var(--ink-light);margin:.25rem 0 .4rem">
                Tarifa de alcabala por tipo de mercancía. Primeros nécessités = 0%,
                bienes de lujo = 6–8%. Prevalece sobre la tasa global de arriba.
              </div>
              {_ALCABALA_ROWS}
            </div>

            <button id="applyBtn" onclick="applyDirectives()">⚑ APLICAR DIRECTIVAS</button>
            <div id="applyStatus"></div>
          </div>
        </div>
        
        <!-- ── Mapa: Carta Náutica del Caribe (F3.1) ──────────── -->
        <div class="chart-panel" id="panelMapa" style="padding:0;overflow:hidden;position:relative;background:#d4c9a8">
          <!-- Background: nautical chart image -->
          <img id="caribbeanMap" src="/caribbean_map"
               style="position:absolute;inset:0;width:100%;height:100%;object-fit:fill;opacity:0.85;pointer-events:none">
          <!-- Fleet overlay canvas -->
          <canvas id="fleetCanvas" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none"></canvas>
          <!-- Fleet legend -->
          <div id="fleetLegend" style="position:absolute;bottom:.4rem;left:.5rem;font-size:.62rem;font-family:monospace;color:#3a1a00;background:rgba(253,248,239,.80);border:1px solid rgba(140,100,40,.4);padding:.25rem .5rem;border-radius:3px;pointer-events:none"></div>
        </div>

        <!-- ── Facciones ──────────────────────────────────── -->
        <!-- ── Política: Gobernador + Facciones combined ─────── -->
        <div class="chart-panel" id="panelPolitica" style="overflow-y:auto">

          <!-- Governor charts row -->
          <div class="chart-title-row" style="margin-top:.3rem">
            <div class="chart-title">Tesorería del Gobernador</div>
            <div class="chart-title">Eficiencia de Servicios</div>
          </div>
          <div class="charts-row">
            <div class="cw"><canvas id="govChart2"></canvas></div>
            <div class="cw"><canvas id="spendChart2"></canvas></div>
          </div>
          <div class="chart-title-row" style="margin-top:.35rem">
            <div class="chart-title">Gastos por Servicio (PoE/turno)</div>
            <div class="chart-title">Ingresos: Alcabala y Aranceles (PoE/turno)</div>
          </div>
          <div class="charts-row">
            <div class="cw"><canvas id="expChart2"></canvas></div>
            <div class="cw"><canvas id="incChart2"></canvas></div>
          </div>

          <!-- Spending sliders -->
          <div class="tab-section-title" style="margin-top:.4rem">Límites de Gasto</div>
          <div class="spend-inline">
            <div class="spend-inline-grid">
              <div class="slider-row">
                <label>Guardias</label>
                <input type="range" id="capGuards" min="0" max="60" value="30" step="1"
                       oninput="document.getElementById('svGuards').textContent=this.value+' PoE'">
                <span class="sv" id="svGuards">30 PoE</span>
              </div>
              <div class="slider-row">
                <label>Patrullas</label>
                <input type="range" id="capPatrols" min="0" max="60" value="40" step="1"
                       oninput="document.getElementById('svPatrols').textContent=this.value+' PoE'">
                <span class="sv" id="svPatrols">40 PoE</span>
              </div>
              <div class="slider-row">
                <label>Sanidad</label>
                <input type="range" id="capSanit" min="0" max="40" value="20" step="1"
                       oninput="document.getElementById('svSanit').textContent=this.value+' PoE'">
                <span class="sv" id="svSanit">20 PoE</span>
              </div>
              <div class="slider-row">
                <label>Vivienda</label>
                <input type="range" id="capHousing" min="0" max="60" value="35" step="1"
                       oninput="document.getElementById('svHousing').textContent=this.value+' PoE'">
                <span class="sv" id="svHousing">35 PoE</span>
              </div>
              <div class="slider-row">
                <label>⚓ Escolta Real</label>
                <input type="range" id="capEscolta" min="0" max="60" value="15" step="5"
                       oninput="document.getElementById('svEscolta').textContent=this.value+' PoE'">
                <span class="sv" id="svEscolta">15 PoE</span>
              </div>
            </div>
          </div>

          <!-- Fiscal policy -->
          <div class="gov-fiscal">
            <h4>Política Fiscal</h4>
            <div class="slider-row">
              <label>Alcabala %</label>
              <input type="range" id="taxRate" min="1" max="20" value="4" step="0.5"
                     oninput="document.getElementById('svTax').textContent=parseFloat(this.value).toFixed(1)+'%'">
              <span class="sv" id="svTax">4.0%</span>
            </div>
            <div class="acc-toggle" onclick="toggleAcc('tariffBody',this)">
              Aranceles de importación <span>▸</span>
            </div>
            <div class="acc-body" id="tariffBody">
              {_TARIFF_ROWS}
            </div>
            <div class="acc-toggle" onclick="toggleAcc('alcabalaBody',this)">
              Alcabala por bien (0–25 %) <span>▸</span>
            </div>
            <div class="acc-body" id="alcabalaBody">
              <div style="font-size:0.75rem;color:var(--ink-light);margin:.25rem 0 .4rem">
                Tarifa de alcabala por tipo de mercancía. Primeros necessités = 0%,
                bienes de lujo = 6–8%. Prevalece sobre la tasa global de arriba.
              </div>
              {_ALCABALA_ROWS}
            </div>
            <button id="applyBtn" onclick="applyDirectives()">⚑ APLICAR DIRECTIVAS</button>
            <div id="applyStatus"></div>
          </div>

          <!-- Faction section -->
          <div class="tab-section-title" style="margin-top:.6rem">Estado Político de las Facciones</div>
          <div class="fac-panel" id="faccionCards">
            <div style="font-size:.75rem;color:var(--ink-light);font-style:italic">Avanzar un turno para cargar datos…</div>
          </div>
          <div class="tab-section-title" style="margin:.3rem 0 .35rem">Mano de Obra</div>
          <div class="strata-2col" id="laborCards"></div>
          <div class="tab-section-title" style="margin:.1rem 0 .35rem">📣 Voz Popular — Canasta por Estrato</div>
          <div class="fac-panel" id="canastCards"></div>

        </div><!-- /panelPolitica -->

        <!-- ── Jugador (Player) panel ─────────────────────────── -->
        <div class="chart-panel active" id="panelJugador">

          <!-- Inactive placeholder -->
          <div id="playerInactive" class="player-inactive">
            <div class="big-icon">⚖️</div>
            <div style="font-size:.9rem;font-weight:700;font-family:Cinzel,serif;color:var(--gold);margin-bottom:.3rem">Sin Jugador Activo</div>
            <div>Inicia el servidor con <code>--player "Tu Nombre"</code> para entrar en el mercado.</div>
          </div>

          <!-- Active player content (hidden until player exists) -->
          <div id="playerActive" style="display:none;flex-direction:column;height:100%">

            <!-- ── Stat cards row ── -->
            <div class="player-header" id="playerStatCards" style="flex-shrink:0">
              <div class="player-stat-card">
                <div class="ps-label">Jugador</div>
                <div class="ps-val" id="ps-name" style="font-size:.95rem">—</div>
                <div class="ps-sub" id="ps-archetype">—</div>
              </div>
              <div class="player-stat-card">
                <div class="ps-label">Oro (PoE)</div>
                <div class="ps-val" id="ps-gold">—</div>
                <div class="ps-sub" id="ps-gold-delta">Δ este turno: —</div>
              </div>
              <div class="player-stat-card">
                <div class="ps-label">Patrimonio Neto</div>
                <div class="ps-val" id="ps-networth">—</div>
                <div class="ps-sub" id="ps-reputation">Reputación: —</div>
              </div>
              <div class="player-stat-card">
                <div class="ps-label">Inventario</div>
                <div class="ps-sub" id="ps-inventory" style="font-size:.78rem;line-height:1.5">—</div>
              </div>
            </div>

            <!-- ── Sub-tab bar ── -->
            <div class="jugador-tabs" style="flex-shrink:0">
              <button class="jtab active" id="jtabCasa"      onclick="showJTab('jMiCasa',this)">📋 Mi Casa</button>
              <button class="jtab"        id="jtabEmpresas"  onclick="showJTab('jEmpresas',this);_renderEmpresasPanel()">🏭 Empresas</button>
              <button class="jtab"        id="jtabDiario"    onclick="showJTab('jDiario',this);_renderDiarioPanel()">📜 Diario</button>
              <button class="jtab"        id="jtabMercado"   onclick="showJTab('jMercado',this)">⚖️ Mercado</button>
              <button class="jtab"        id="jtabAlmacen"   onclick="showJTab('jAlmacen',this);_renderAlmacenPanel()">🏦 Almacén</button>
              <button class="jtab"        id="jtabConstruir" onclick="showJTab('jConstruir',this)">🏗 Construir</button>
              <button class="jtab"        id="jtabFlota"     onclick="showJTab('jFlota',this)">⛵ Flota</button>
            </div>

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: MI CASA  (P&L + standing orders)
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jMiCasa" style="display:flex;flex-direction:column;overflow-y:auto;flex:1">

              <div class="tab-section-title">📈 Resultado por Turno (últimos 20)</div>
              <div id="pnlChartWrap" style="height:110px;position:relative;flex-shrink:0;margin:.3rem 0 .5rem">
                <canvas id="pnlChart"></canvas>
              </div>

              <div class="tab-section-title" style="margin-top:.3rem">📋 Mis Órdenes Permanentes</div>
              <div id="playerOrdersWrap" style="overflow-x:auto;flex-shrink:0">
                <table class="order-table" id="playerOrdersTable">
                  <thead><tr>
                    <th>Bien</th><th>Tipo</th><th>Cantidad</th><th>Precio límite</th><th></th>
                  </tr></thead>
                  <tbody id="playerOrdersBody">
                    <tr><td colspan="5" class="player-no-orders">Sin órdenes activas.</td></tr>
                  </tbody>
                </table>
              </div>

              <div class="tab-section-title" id="playerBldgTitle" style="margin-top:.5rem;display:none">🏗 Mis Edificios (resumen)</div>
              <div id="playerBldgWrap" style="overflow-x:auto;flex-shrink:0;display:none">
                <table class="building-income-table" id="playerBldgTable">
                  <thead><tr>
                    <th>Edificio</th><th>Cadena</th><th>Trabajadores</th>
                    <th>Inventario</th><th>Oro agente</th><th>Resultado turno</th>
                  </tr></thead>
                  <tbody id="playerBldgBody"></tbody>
                </table>
              </div>
            </div><!-- /jMiCasa -->

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: MIS EMPRESAS  (detailed building view)
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jEmpresas" style="display:none;flex-direction:column;overflow-y:auto;flex:1;gap:.5rem;padding:.3rem 0">
              <div class="tab-section-title">🏭 Mis Empresas — Vista Detallada</div>
              <div id="empresasEmpty" style="color:var(--ink-light);font-style:italic;font-size:.85rem;padding:.3rem .2rem;display:none">
                Sin edificios. Ve a Construir para adquirir tu primera empresa.
              </div>
              <div id="empresasCards" style="display:flex;flex-direction:column;gap:.6rem"></div>
            </div><!-- /jEmpresas -->

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: DIARIO P&L
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jDiario" style="display:none;flex-direction:column;overflow-y:auto;flex:1">
              <div class="tab-section-title">📜 Diario Económico — P&amp;L por Turno</div>
              <div style="overflow-x:auto;flex-shrink:0">
                <table class="order-table" id="diarioTable">
                  <thead><tr>
                    <th>Turno</th>
                    <th style="text-align:right">Oro (PoE)</th>
                    <th style="text-align:right">Δ Turno</th>
                    <th>Inventario</th>
                    <th style="text-align:right">Reputación</th>
                  </tr></thead>
                  <tbody id="diarioBody">
                    <tr><td colspan="5" class="player-no-orders">Avanzar un turno para registrar…</td></tr>
                  </tbody>
                </table>
              </div>
            </div><!-- /jDiario -->

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: MERCADO  (snapshot + buy/sell forms)
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jMercado" style="display:none;flex-direction:column;overflow-y:auto;flex:1">

              <!-- Economy-style market table -->
              <div class="tab-section-title">📊 Mercado — Resumen Ciudad (último turno)</div>
              <div style="overflow-x:auto;flex-shrink:0">
                <table class="order-table" id="orderBookTable" style="font-size:.78rem">
                  <thead><tr>
                    <th style="min-width:110px">Bien</th>
                    <th style="text-align:right;min-width:72px">Precio</th>
                    <th style="text-align:right;min-width:58px">±Base</th>
                    <th style="text-align:right;min-width:72px">Prod. Formal</th>
                    <th style="text-align:right;min-width:72px">Prod. Sub.</th>
                    <th style="text-align:right;font-weight:700;min-width:72px">Prod. Total</th>
                    <th style="text-align:right;min-width:72px">Cons. Pob.</th>
                    <th style="text-align:right;min-width:72px">Cons. Fáb.</th>
                    <th style="text-align:right;font-weight:700;min-width:72px">Cons. Total</th>
                    <th style="text-align:right;min-width:68px">Importado</th>
                    <th style="text-align:right;min-width:68px">Exportado</th>
                    <th style="text-align:right;min-width:55px">Volumen</th>
                    <th style="text-align:right;min-width:75px">Valor (PoE)</th>
                  </tr></thead>
                  <tbody id="orderBookBody">
                    <tr><td colspan="13" class="player-no-orders">Avanzar un turno para cargar…</td></tr>
                  </tbody>
                </table>
              </div>

            </div><!-- /jMercado -->

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: CONSTRUIR  (buy building + manage owned)
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jConstruir" style="display:none;flex-direction:column;overflow-y:auto;flex:1">

              <!-- Buy building form -->
              <div class="tab-section-title">🏛 Adquirir Edificio</div>
              <div class="player-form" id="buildForm">
                <div class="form-row">
                  <label>Cadena</label>
                  <select id="buildChain" class="form-sel" onchange="updateBuildStages()">
                    <option value="grain">Cereales</option>
                    <option value="textiles">Textiles</option>
                    <option value="fish">Pesca</option>
                    <option value="meat">Carne</option>
                    <option value="spirits">Rones</option>
                  </select>
                </div>
                <div class="form-row">
                  <label>Etapa</label>
                  <select id="buildStage" class="form-sel" onchange="updateBuildPrice()">
                    <option value="farm">Primaria (Granja)</option>
                    <option value="processor">Procesadora (Molino)</option>
                    <option value="finisher">Finalizadora (Taller)</option>
                  </select>
                </div>
                <div class="form-row">
                  <label>Capital operativo</label>
                  <input type="number" id="buildBudget" min="0" step="50" value="150" class="form-inp">
                  <span style="font-size:.78rem;color:var(--ink-light);margin-left:.3rem">(fondo para el agente)</span>
                </div>
                <div id="buildPriceInfo" class="form-msg" style="color:var(--gold);margin-bottom:.3rem"></div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitBuyBuilding()">Comprar escritura</button>
                </div>
                <div id="buildMsg" class="form-msg"></div>
              </div>

              <!-- Building catalogue reference -->
              <div class="tab-section-title" style="margin-top:.5rem">📚 Catálogo de Precios</div>
              <div style="overflow-x:auto;flex-shrink:0">
                <table class="order-table" id="catalogueTable">
                  <thead><tr><th>Cadena</th><th>Etapa</th><th>Edificio</th><th>Obra (PoE)</th></tr></thead>
                  <tbody id="catalogueBody"></tbody>
                </table>
              </div>

            </div><!-- /jConstruir -->

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: ALMACÉN  (player personal inventory)
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jAlmacen" style="display:none;flex-direction:column;overflow-y:auto;flex:1;gap:.4rem;padding:.3rem 0">
              <div class="tab-section-title">🏦 Mi Almacén Personal</div>
              <div style="font-size:.78rem;color:var(--ink-light);font-style:italic;padding:.1rem .2rem">
                Inventario propio del jugador — separado del inventario de cada empresa.
              </div>
              <div id="almacenEmpty" style="color:var(--ink-light);font-style:italic;font-size:.85rem;padding:.5rem .2rem;display:none">
                Almacén vacío — sin bienes en inventario personal.
              </div>
              <div id="almacenTable" style="overflow-x:auto;flex-shrink:0"></div>
              <div class="tab-section-title" style="margin-top:.6rem">📋 Órdenes de Venta Activas</div>
              <div id="almacenSellFloors" style="font-size:.82rem"></div>

              <!-- ── Compras en Mercado Abierto ─────────────────────── -->
              <div class="tab-section-title" style="margin-top:.8rem">📥 Orden de Compra Permanente</div>
              <div style="font-size:.75rem;color:var(--ink-light);margin-bottom:.3rem">
                El mercado intentará cubrir esta demanda cada turno al mejor precio disponible.
              </div>
              <div class="player-form" id="buyOrderForm">
                <div class="form-row">
                  <label>Bien</label>
                  <select id="buyGood" class="form-sel"></select>
                </div>
                <div class="form-row">
                  <label>Cantidad / turno</label>
                  <input type="number" id="buyQty" min="1" step="1" value="50" class="form-inp">
                </div>
                <div class="form-row">
                  <label>Precio máx. (PoE)</label>
                  <input type="number" id="buyMax" min="0.01" step="0.5" value="5" class="form-inp">
                </div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitBuyOrder()">Publicar compra</button>
                  <button class="form-btn red"   onclick="cancelBuyOrderForm()">Cancelar orden</button>
                </div>
                <div id="buyOrderMsg" class="form-msg"></div>
              </div>

              <!-- ── Piso de Venta ────────────────────────────────────── -->
              <div class="tab-section-title" style="margin-top:.8rem">📤 Piso de Venta Permanente</div>
              <div style="font-size:.75rem;color:var(--ink-light);margin-bottom:.3rem">
                Vende de tu inventario personal cada turno si el precio supera el mínimo.
              </div>
              <div class="player-form" id="sellFloorForm">
                <div class="form-row">
                  <label>Bien</label>
                  <select id="sellGood" class="form-sel"></select>
                </div>
                <div class="form-row">
                  <label>Cantidad máx. / turno</label>
                  <input type="number" id="sellQty" min="1" step="1" value="50" class="form-inp">
                </div>
                <div class="form-row">
                  <label>Precio mínimo (PoE)</label>
                  <input type="number" id="sellMin" min="0.01" step="0.5" value="5" class="form-inp">
                </div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitSellFloor()">Publicar venta</button>
                  <button class="form-btn red"   onclick="cancelSellFloorForm()">Cancelar piso</button>
                </div>
                <div id="sellFloorMsg" class="form-msg"></div>
              </div>

              <!-- ── Contratos con Proveedores ─────────────────────── -->
              <div class="tab-section-title" style="margin-top:.8rem">🤝 Contratos con Proveedores</div>
              <div style="font-size:.75rem;color:var(--ink-light);margin-bottom:.3rem">
                El proveedor reserva la cantidad acordada para ti cada turno antes del mercado abierto.
              </div>
              <div class="player-form" id="contractForm">
                <div class="form-row">
                  <label>Bien</label>
                  <select id="contractGood" class="form-sel" onchange="loadContractAgents()"></select>
                </div>
                <div class="form-row">
                  <label>Proveedor</label>
                  <select id="contractAgent" class="form-sel">
                    <option value="">— selecciona bien primero —</option>
                  </select>
                </div>
                <div class="form-row">
                  <label>Cantidad / turno</label>
                  <input type="number" id="contractQty" min="1" step="1" value="10" class="form-inp">
                </div>
                <div class="form-row">
                  <label>Precio máx. (PoE)</label>
                  <input type="number" id="contractPrice" min="0.01" step="0.5" value="5" class="form-inp">
                </div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitContract()">Firmar contrato</button>
                </div>
                <div id="contractMsg" class="form-msg"></div>
              </div>
              <div id="contractList" style="font-size:.82rem;margin-top:.3rem"></div>

              <!-- ── Rutas Logísticas ───────────────────────────────── -->
              <div class="tab-section-title" style="margin-top:.8rem">🔀 Rutas Logísticas</div>
              <div style="font-size:.75rem;color:var(--ink-light);margin-bottom:.3rem">
                Transfiere bienes automáticamente entre el almacén y tus empresas cada turno.
              </div>
              <div class="player-form" id="routeForm">
                <div class="form-row">
                  <label>Bien</label>
                  <select id="routeGood" class="form-sel"></select>
                </div>
                <div class="form-row">
                  <label>Origen</label>
                  <select id="routeFrom" class="form-sel">
                    <option value="almacen">🏦 Almacén personal</option>
                  </select>
                </div>
                <div class="form-row">
                  <label>Destino</label>
                  <select id="routeTo" class="form-sel">
                    <option value="almacen">🏦 Almacén personal</option>
                  </select>
                </div>
                <div class="form-row">
                  <label>Cantidad / turno</label>
                  <input type="number" id="routeQty" min="1" step="1" value="10" class="form-inp">
                </div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitRoute()">Crear ruta</button>
                </div>
                <div id="routeMsg" class="form-msg"></div>
              </div>
              <div id="routeList" style="font-size:.82rem;margin-top:.3rem"></div>

            </div><!-- /jAlmacen -->

            <!-- ══════════════════════════════════════════════════════
                 SUB-PANEL: FLOTA  (buy ship + dispatch cargo)
            ═════════════════════════════════════════════════════════ -->
            <div class="jugador-panel" id="jFlota" style="display:none;flex-direction:column;overflow-y:auto;flex:1">

              <div class="tab-section-title">⚓ Mi Flota</div>
              <div id="fleetCards" style="display:flex;flex-wrap:wrap;gap:.5rem;flex-shrink:0;margin-bottom:.5rem">
                <div style="color:var(--ink-light);font-size:.85rem;font-style:italic">Sin barcos. Compra una brigantina abajo.</div>
              </div>

              <!-- Buy ship form -->
              <div class="tab-section-title">🛒 Comprar Brigantina</div>
              <div class="player-form">
                <div class="form-row">
                  <label>Nombre del barco</label>
                  <input type="text" id="shipName" placeholder="San Juan de Cartagena" class="form-inp">
                </div>
                <div id="shipPriceInfo" class="form-msg" style="color:var(--gold);margin-bottom:.3rem">
                  Precio: <span id="shipDeedPrice">—</span> PoE · Capacidad: <span id="shipCap">—</span> u. · Tránsito: <span id="shipTransit">—</span> turnos
                </div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitBuyShip()">Comprar barco</button>
                </div>
                <div id="shipBuyMsg" class="form-msg"></div>
              </div>

              <!-- Dispatch form -->
              <div class="tab-section-title" style="margin-top:.5rem">📦 Despachar Carga</div>
              <div class="player-form" id="dispatchForm">
                <div class="form-row">
                  <label>Barco</label>
                  <select id="dispatchShipSel" class="form-sel"></select>
                </div>
                <div class="form-row">
                  <label>Bien a exportar</label>
                  <select id="dispatchGood" class="form-sel" onchange="_updateDispatchInfo()"></select>
                </div>
                <div class="form-row">
                  <label>Cantidad (u.)</label>
                  <input type="number" id="dispatchQty" min="1" step="10" value="100" class="form-inp" oninput="_updateDispatchInfo()">
                </div>
                <div class="form-row">
                  <label>Puerto destino</label>
                  <select id="dispatchPort" class="form-sel" onchange="_updateDispatchInfo()">
                    <option value="portobelo">Portobelo — 3t · ×1.20</option>
                    <option value="havana">La Habana — 4t · ×1.25</option>
                    <option value="veracruz">Veracruz — 6t · ×1.35</option>
                    <option value="lima">Lima (Callao) — 10t · ×1.50</option>
                    <option value="sevilla">Sevilla — 14t · ×1.65</option>
                  </select>
                </div>
                <div id="dispatchInfo" class="form-msg" style="color:var(--gold);margin-bottom:.3rem"></div>
                <div class="form-row">
                  <button class="form-btn green" onclick="submitDispatch()">⛵ Zarpar</button>
                </div>
                <div id="dispatchMsg" class="form-msg"></div>
              </div>

            </div><!-- /jFlota -->

          </div><!-- /playerActive -->
        </div><!-- /panelJugador -->

      </div>
    </div>

  </div><!-- /gameArea -->
</div><!-- /main -->

<script>
// ── Constants injected from Python ────────────────────────────────────
const FOB_PRICES          = {_FOB_JSON};
const CHAIN_GROUPS        = {_CHAINS_JSON};
const GOOD_NAMES          = {_NAMES_JSON};
const MARKUP              = {_MARKUP};
const ALCABALA_DEFAULTS   = {_ALCABALA_DEFAULTS_JSON};  // F1.1 per-good defaults (%)

const TIER_NAMES   = ["Aldea","Villa","Ciudad","Ciudad Mayor","Metrópoli"];

// ── Chart instances ────────────────────────────────────────────────────
let charts = {{}};
// Separate lookup arrays for lazily-built per-good charts
let _priceGoodOrder = [];
let _volGoodOrder   = [];   // same goods, for volume chart
let _goldAgentOrder = [];   // agent names for gold chart

// ── Clear chart data (keep structure, reset labels + data) ──────────
function clearChartData(key) {{
  const c = charts[key];
  if (!c) return;
  c.data.labels = [];
  c.data.datasets.forEach(ds => {{ ds.data = []; }});
  // For lazily-built charts, also reset the order array so they reinit
  if (key === 'price') _priceGoodOrder = [];
  if (key === 'vol')   _volGoodOrder   = [];
  if (key === 'gold')  {{ _goldAgentOrder = []; c.data.datasets = []; }}
  c.update('none');
}}

const BASE_OPTS = {{
  responsive: true,
  maintainAspectRatio: false,
  animation: {{ duration: 200 }},
  plugins: {{ legend: {{ labels: {{ boxWidth: 10, font: {{ size: 9 }}, color:"#5c3d2e" }} }},
    tooltip: {{ backgroundColor:"rgba(61,43,31,.92)", titleColor:"#e8b84b",
                bodyColor:"#f4ead5", borderColor:"#9e7a4a", borderWidth:1 }} }},
  scales: {{
    x: {{ ticks: {{ font:{{size:8}}, color:"#9e7a4a", maxTicksLimit:12 }},
          grid: {{ color:"rgba(158,122,74,.15)" }} }},
    y: {{ ticks: {{ font:{{size:9}}, color:"#9e7a4a" }},
          grid: {{ color:"rgba(158,122,74,.15)" }} }}
  }}
}};

function mkChart(id, datasets, extraOpts={{}}) {{
  const el = document.getElementById(id);
  if (!el) return null;
  return new Chart(el, {{
    type:'line',
    data: {{ labels:[], datasets: datasets.map(d => ({{
      borderWidth:2, pointRadius:0, tension:0.3, fill:false, ...d
    }})) }},
    options: {{ ...BASE_OPTS, ...extraOpts,
      scales: {{ ...BASE_OPTS.scales, ...(extraOpts.scales||{{}}) }} }}
  }});
}}

function initCharts() {{
  // Reset lazy-init order arrays so pushTurn re-initialises datasets after
  // any call to initCharts() (e.g. after a caught error in loadHistory).
  _priceGoodOrder = [];
  _volGoodOrder   = [];
  _goldAgentOrder = [];

  charts.pop = mkChart('popChart', [
    {{ label:'Población',        borderColor:'#c0392b', data:[] }},
    {{ label:'Capacidad vivienda',borderColor:'#27ae60', data:[], borderDash:[5,3] }},
  ], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y,
    title:{{ display:true, text:'Personas', color:'#9e7a4a', font:{{size:9}} }} }} }} }});

  charts.hap = mkChart('hapChart', [
    {{ label:'General',    borderColor:'#8e44ad', borderWidth:2.5, data:[] }},
    {{ label:'Pobres 60%', borderColor:'#e67e22', data:[] }},
    {{ label:'Medios 30%', borderColor:'#2980b9', data:[] }},
    {{ label:'Élite 10%',  borderColor:'#c0392b', borderDash:[4,2], data:[] }},
  ], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y, min:0, max:1,
    ticks:{{ ...BASE_OPTS.scales.y.ticks, callback:v=>(v*100).toFixed(0)+'%' }} }} }} }});

  // Price chart: all goods — datasets built lazily on first turn
  charts.price = mkChart('priceChart', [], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y,
    title:{{ display:true, text:'PoE', color:'#9e7a4a', font:{{size:10}} }} }} }} }});

  // Volume chart: all goods — datasets built lazily on first turn (same pattern as price)
  charts.vol = mkChart('volChart', [], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y,
    title:{{ display:true, text:'Uds', color:'#9e7a4a', font:{{size:10}} }} }} }} }});

  // Agent gold — all agents, built lazily on first data
  charts.gold = mkChart('goldChart', [], {{
    scales:{{ y:{{ ...BASE_OPTS.scales.y,
      title:{{ display:true, text:'PoE', color:'#9e7a4a', font:{{size:9}} }} }} }},
    plugins:{{
      legend:{{
        display: true,
        labels:{{ color:'#5a3e1b', font:{{size:8}}, boxWidth:10, padding:4 }}
      }}
    }}
  }});

  // Charts now live in panelPolitica (canvas IDs have '2' suffix)
  charts.gov = mkChart('govChart2', [
    {{ label:'Tesorería', borderColor:'#c9922a', fill:true,
       backgroundColor:'rgba(201,146,42,.12)', data:[] }},
  ], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y,
    title:{{ display:true, text:'PoE', color:'#9e7a4a', font:{{size:9}} }} }} }} }});

  charts.spend = mkChart('spendChart2', [
    {{ label:'Guardias',  borderColor:'#c0392b', data:[] }},
    {{ label:'Patrullas', borderColor:'#2980b9', data:[] }},
    {{ label:'Sanidad',   borderColor:'#27ae60', data:[] }},
  ], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y, min:0, max:100,
    ticks:{{ ...BASE_OPTS.scales.y.ticks, callback:v=>v.toFixed(0)+'%' }},
    title:{{ display:true, text:'Eficiencia (%)', color:'#9e7a4a', font:{{size:9}} }} }} }} }});

  charts.exp = mkChart('expChart2', [
    {{ label:'Guardias',  borderColor:'#c0392b', borderWidth:1.8, data:[] }},
    {{ label:'Patrullas', borderColor:'#2980b9', borderWidth:1.8, data:[] }},
    {{ label:'Sanidad',   borderColor:'#27ae60', borderWidth:1.8, data:[] }},
    {{ label:'Vivienda',  borderColor:'#8e44ad', borderWidth:1.8, data:[] }},
  ], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y,
    title:{{ display:true, text:'PoE', color:'#9e7a4a', font:{{size:9}} }} }} }} }});

  charts.inc = mkChart('incChart2', [
    {{ label:'Alcabala',  borderColor:'#c9922a', fill:true, backgroundColor:'rgba(201,146,42,.10)', data:[] }},
    {{ label:'Aranceles', borderColor:'#e74c3c', fill:true, backgroundColor:'rgba(231,76,60,.08)',  data:[] }},
  ], {{ scales:{{ y:{{ ...BASE_OPTS.scales.y,
    title:{{ display:true, text:'PoE', color:'#9e7a4a', font:{{size:9}} }} }} }} }});
}}

// ── Push one turn's data to all charts ─────────────────────────────────
function pushTurn(tl) {{
  const t = tl.turn;
  // Only push labels to actual Chart.js instances (skip plain objects)
  Object.values(charts).forEach(c => {{ if (c && c.data) c.data.labels.push(t); }});

  // Colour palette used by BOTH price and vol lazy-init blocks — must be
  // at function scope so both sibling if-blocks can reference it.
  const PALETTE = [
    '#8b1a1a','#c0392b','#e74c3c',
    '#c9922a','#f39c12','#f1c40f',
    '#6d4c41','#795548','#a1887f',
    '#4a148c','#7b1fa2','#ab47bc',
    '#1b5e20','#2e7d32','#66bb6a',
    '#bf360c','#e64a19','#ff7043',
    '#01579b','#0277bd','#29b6f6',
    '#004d40','#00695c','#26a69a',
    '#558b2f','#7cb342','#aed581',
    '#f57f17','#f9a825','#fdd835',
    '#37474f','#546e7a','#90a4ae',
  ];

  const town = tl.town || {{}};
  const gov  = tl.governor || {{}};
  // F1 fix: tl.market IS the prices dict (good→price), not {{prices:{{...}}}}
  const mkt  = tl.market || {{}};
  // Compute trade volumes from tl.trades
  const vols = {{}};
  (tl.trades || []).forEach(t => {{ if (t.resource) vols[t.resource] = (vols[t.resource]||0) + (t.qty||0); }});

  charts.pop.data.datasets[0].data.push(town.population || 0);
  charts.pop.data.datasets[1].data.push(town.housing_capacity || 0);
  charts.pop.update('none');

  const sh = town.strata_happiness || {{}};
  charts.hap.data.datasets[0].data.push(town.happiness || 0);
  charts.hap.data.datasets[1].data.push(sh.poor   || 0);
  charts.hap.data.datasets[2].data.push(sh.middle || 0);
  charts.hap.data.datasets[3].data.push(sh.high   || 0);
  charts.hap.update('none');

  // Price chart: lazy init with all goods from all chain groups
  if (charts.price.data.datasets.length === 0) {{
    _priceGoodOrder = [];
    let ci = 0;
    CHAIN_GROUPS.forEach(([, goods]) => {{
      goods.forEach(g => {{
        if (!(g in FOB_PRICES)) return;
        _priceGoodOrder.push(g);
        charts.price.data.datasets.push({{
          label: GOOD_NAMES[g] || g,
          borderColor: PALETTE[ci % PALETTE.length],
          borderWidth: 1.5, pointRadius: 0, tension: 0.3, fill: false,
          data: [],
        }});
        ci++;
      }});
    }});
    // backfill nulls for any labels already pushed before datasets were inited
    const existingLen = charts.price.data.labels.length - 1; // -1 for current turn
    for (let i = 0; i < existingLen; i++) {{
      charts.price.data.datasets.forEach(ds => ds.data.push(null));
    }}
  }}
  // Push current price for each good in order
  _priceGoodOrder.forEach((g, i) => {{
    charts.price.data.datasets[i].data.push(mkt[g] || null);
  }});
  charts.price.update('none');

  // ── Volume chart (all goods, lazy init like price chart) ──────────────
  if (_volGoodOrder.length === 0 && charts.vol) {{
    let vi = 0;
    CHAIN_GROUPS.forEach(([, goods]) => {{
      goods.forEach(g => {{
        if (!(g in FOB_PRICES)) return;
        _volGoodOrder.push(g);
        charts.vol.data.datasets.push({{
          label: GOOD_NAMES[g] || g,
          borderColor: PALETTE[vi % PALETTE.length],
          borderWidth: 1.5, pointRadius: 0, tension: 0.3, fill: false,
          data: [],
        }});
        vi++;
      }});
    }});
    const existingLenV = charts.vol.data.labels.length - 1;
    for (let i = 0; i < existingLenV; i++) {{
      charts.vol.data.datasets.forEach(ds => ds.data.push(null));
    }}
  }}
  if (_volGoodOrder.length > 0 && charts.vol) {{
    // Compute per-good traded volume from tl.trades
    const _tradeVol = {{}};
    (tl.trades || []).forEach(tr => {{
      _tradeVol[tr.resource] = (_tradeVol[tr.resource] || 0) + (tr.qty || 0);
    }});
    _volGoodOrder.forEach((g, i) => {{
      charts.vol.data.datasets[i].data.push(_tradeVol[g] || null);
    }});
    charts.vol.update('none');
  }}

  // ── Agent gold — all agents, lazy init ──────────────────────────────
  const agents = tl.agents || [];
  const AGENT_PALETTE = [
    '#c0392b','#c9922a','#27ae60','#2980b9','#8e44ad','#7f8c8d',
    '#d35400','#16a085','#2c3e50','#f39c12','#1abc9c','#e74c3c',
    '#3498db','#9b59b6','#2ecc71','#e67e22','#34495e','#1e8bc3',
    '#be90d4','#6bb5ff',
  ];
  if (agents.length && _goldAgentOrder.length === 0) {{
    // Sort by first-turn gold descending, include all non-bankrupt agents
    const sorted = [...agents].filter(a => !a.bankrupt)
                              .sort((a,b) => ((b.gold||0) - (a.gold||0)));
    sorted.forEach((ag, i) => {{
      _goldAgentOrder.push(ag.name);
      // Abbreviate label: last word of name
      const lbl = ag.name.split(' ').pop();
      charts.gold.data.datasets.push({{
        label: lbl,
        borderColor: AGENT_PALETTE[i % AGENT_PALETTE.length],
        borderWidth: 1.4, pointRadius: 0, tension: 0.25, data: [],
      }});
    }});
    const existingLenG = charts.gold.data.labels.length - 1;
    for (let i = 0; i < existingLenG; i++) {{
      charts.gold.data.datasets.forEach(ds => ds.data.push(null));
    }}
  }}
  if (agents.length && _goldAgentOrder.length > 0) {{
    const agMap = Object.fromEntries(agents.map(a => [a.name, a.gold || 0]));
    _goldAgentOrder.forEach((name, i) => {{
      charts.gold.data.datasets[i].data.push(agMap[name] ?? null);
    }});
    charts.gold.update('none');
  }}

  charts.gov.data.datasets[0].data.push(gov.treasury || 0);
  charts.gov.update('none');

  // Efficiency chart (%)
  charts.spend.data.datasets[0].data.push((gov.guards_effectiveness    || 0) * 100);
  charts.spend.data.datasets[1].data.push((gov.patrols_effectiveness   || 0) * 100);
  charts.spend.data.datasets[2].data.push((gov.sanitation_effectiveness|| 0) * 100);
  charts.spend.update('none');

  // Actual spending per service (PoE/turn)
  charts.exp.data.datasets[0].data.push(gov.guards_spend    || 0);
  charts.exp.data.datasets[1].data.push(gov.patrols_spend   || 0);
  charts.exp.data.datasets[2].data.push(gov.sanitation_spend|| 0);
  charts.exp.data.datasets[3].data.push(gov.housing_spend   || 0);
  charts.exp.update('none');

  // Income: alcabala this turn + total tariff/aranceles this turn
  const alcabalaThisTurn = (town.tax_this_turn || 0);
  const tariffData = tl.tariff_revenue || {{}};
  const arancelesThisTurn = Object.values(tariffData).reduce((s,v)=>s+(v||0), 0);
  charts.inc.data.datasets[0].data.push(alcabalaThisTurn);
  charts.inc.data.datasets[1].data.push(arancelesThisTurn);
  charts.inc.update('none');

  // store vols on tl so updateMarket can use it
  tl._vols = vols;
  
  updateBuildingsTable(tl);
  updateProductionDemandTable(tl);
}}

// ── Update top status bar ──────────────────────────────────────────────
// F8: sliders are NOT synced here – they only init once in loadHistory
function updateTopBar(tl) {{
  const town = tl.town || {{}};
  const gov  = tl.governor || {{}};
  document.getElementById('sTurn').textContent = tl.turn || '—';
  document.getElementById('sTier').textContent = TIER_NAMES[town.city_tier ?? 0];
  const pop = town.population || 0;
  const cap = town.housing_capacity || 0;
  document.getElementById('sPop').textContent  = pop.toLocaleString() + ' / ' + cap.toLocaleString();
  const hap = town.happiness || 0;
  document.getElementById('sHap').textContent  = (hap*100).toFixed(1) + '%';
  document.getElementById('sTreasury').textContent = (gov.treasury||0).toFixed(0) + ' PoE';
  document.getElementById('sTax').textContent = ((gov.tax_rate||0.04)*100).toFixed(1) + '%';
}}

function _setSlider(id, val) {{
  const el = document.getElementById(id);
  if (!el) return;
  el.value = val;
  el.dispatchEvent(new Event('input'));
}}

// ── Event log ─────────────────────────────────────────────────────────
const EV_ICONS = {{
  GROWTH:'📈', TIER_UP:'🏛', BANKRUPTCY:'💸', CROWN:'👑',
  PIRATE_RAID:'🏴‍☠️', IMPORT:'⚓', PENALTY:'⚠️',
  DROUGHT:'☀️', BLIGHT:'🌿', TRADE:'⚓',
}};

function showEvents(events) {{
  const log = document.getElementById('eventLog');
  const items = (events||[]).filter(e => e && typeof e === 'object' && e.name);
  if (!items.length) {{
    log.innerHTML = '<em style="color:var(--ink-light);font-size:.72rem">Sin eventos este turno.</em>';
    return;
  }}
  log.innerHTML = items.map(e => {{
    const icon = EV_ICONS[e.name] || '·';
    return `<div class="ev ev-${{e.name}}">`
         + `<span class="ev-icon">${{icon}}</span>`
         + `<span>${{e.description || e.name}}</span></div>`;
  }}).join('');
}}

// ── Market ledger (Economía tab) ─────────────────────────────────────
function updateMarket(tl) {{
  const prices   = tl.market         || {{}};
  const trades   = tl.trades         || [];
  const agents   = tl.agents         || [];
  const tariffRev= tl.tariff_revenue || {{}};  // per-good almojarifazgo from engine

  // ── Bolsas Estamentales (Option B strata gold pools) ─────────────
  const town       = tl.town || {{}};
  const sg         = town.strata_gold    || {{}};
  const si         = town.strata_income  || {{}};
  const ss         = town.strata_spent   || {{}};
  const strataRows = ['poor','middle','high'].map(s => {{
    const label    = {{poor:'Pobres',middle:'Clases Medias',high:'Élite'}}[s];
    const income   = (si[s] || 0).toFixed(1);
    const spent    = (ss[s] || 0).toFixed(1);
    const balance  = (sg[s] || 0).toFixed(1);
    const balColor = (sg[s] || 0) < 5 ? 'var(--red)' : 'inherit';
    return `<tr>
      <td style="padding:3px 8px">${{label}}</td>
      <td style="padding:3px 8px;text-align:right;color:var(--green)">+${{income}}</td>
      <td style="padding:3px 8px;text-align:right;color:var(--red)">−${{spent}}</td>
      <td style="padding:3px 8px;text-align:right;font-weight:700;color:${{balColor}}">${{balance}}</td>
    </tr>`;
  }}).join('');
  document.getElementById('strataBody').innerHTML = strataRows;

  // ── Build merchant name set for export detection ──────────────────
  // Stage 2.5 in market.py: Merchants buy surplus to ship out.
  //   TradeRecord: seller="MERCADO", buyer=<merchant.name>
  // This is different from Stage 1 imports:
  //   TradeRecord: seller="MERCADO", buyer=<regular agent name>
  // So: seller="MERCADO" + buyer in merchantNames → EXPORT
  //     seller="MERCADO" + buyer NOT merchant → IMPORT (industry)
  //     seller="UNKNOWN" + buyer="TOWN"       → IMPORT (population)
  const merchantNames = new Set(
    agents.filter(a => a.agent_type === 'merchant').map(a => a.name)
  );

  // Seller values reference guide:
  //   "MERCADO"    → import order filled (Stage 1) OR merchant export buy (Stage 2.5)
  //   "UNKNOWN"    → population bought from abstract import order (no real seller agent)
  //   "IMPORT"     → population bought from chartered import (bodega consignee = real agent)
  //   "TOWN"       → agent bought raw material from town endowment
  //   "ENDOWMENT"  → population bought from town endowment backstop
  //   <agent name> → normal local agent-to-agent sale
  // Buyer values:
  //   "TOWN"          → population consumer demand
  //   <agent name>    → agent buying (raw material, intermediate, or export cargo)

  const produced    = {{}};   // qty sold by local non-import sellers
  const importedQ   = {{}};   // qty brought in from outside (MERCADO/UNKNOWN/IMPORT → non-merchant)
  const exportedQ   = {{}};   // qty bought by merchants to ship out (MERCADO → merchant)
  const consumedP   = {{}};   // population consumption (buyer == "TOWN")
  const consumedI   = {{}};   // industry consumption (agent-to-agent, non-merchant buyer)
  const volume      = {{}};   // total qty traded each good

  trades.forEach(tr => {{
    const g   = tr.resource;
    const qty = tr.qty || 0;
    volume[g] = (volume[g] || 0) + qty;

    const isMerchantBuyer = merchantNames.has(tr.buyer);
    const isImportSeller  = (tr.seller === 'MERCADO' || tr.seller === 'UNKNOWN' || tr.seller === 'IMPORT');
    const isEndowment     = (tr.seller === 'TOWN' || tr.seller === 'ENDOWMENT');

    if (tr.seller === 'MERCADO' && isMerchantBuyer) {{
      exportedQ[g] = (exportedQ[g] || 0) + qty;
    }} else if (isImportSeller) {{
      importedQ[g] = (importedQ[g] || 0) + qty;
    }} else if (!isEndowment) {{
      produced[g] = (produced[g] || 0) + qty;
    }}

    if (tr.buyer === 'TOWN') {{
      consumedP[g] = (consumedP[g] || 0) + qty;
    }} else if (!isMerchantBuyer && tr.buyer !== 'TOWN') {{
      consumedI[g] = (consumedI[g] || 0) + qty;
    }}
  }});

  // ── Subsistence production (unemployed informal economy) ─────────────
  // Added to town.endowment each turn, consumed via endowment backstop.
  // Not visible in trade records → add to "Producido" column explicitly.
  const subsistence = town.subsistence_produced || {{}};

  const fmt = (v) => (v && v > 0) ? v.toFixed(1) : '—';

  let rows = '';
  CHAIN_GROUPS.forEach(([lbl, goods]) => {{
    rows += `<tr class="chain-row"><td colspan="12">${{lbl}}</td></tr>`;
    goods.forEach(g => {{
      if (!(g in FOB_PRICES)) return;
      const p    = prices[g] || 0;
      const base = FOB_PRICES[g] || 0;
      const pct  = base > 0 ? ((p - base) / base * 100) : 0;
      const col  = pct > 12 ? 'var(--red)' : pct < -12 ? 'var(--green)' : 'inherit';
      const pctStr = p > 0 ? (pct>=0?'+':'')+pct.toFixed(0)+'%' : '';
      const vol  = volume[g] || 0;
      const mktPoe = (vol > 0 && p > 0) ? (vol * p).toFixed(1) : '—';
      const consTotal = (consumedP[g] || 0) + (consumedI[g] || 0);
      // Produced = formal trade + subsistence (shown with tag in Economía)
      const prodFormal  = produced[g]    || 0;
      const prodSubsist = subsistence[g] || 0;
      const prodTotal   = prodFormal + prodSubsist;
      const prodStr     = prodTotal > 0
        ? prodTotal.toFixed(1) + (prodSubsist > 0
            ? `<span style="color:var(--ink-light);font-size:.72em"> (+${{prodSubsist.toFixed(1)}} inf.)</span>` : '')
        : '—';
      rows += `<tr>
        <td>${{GOOD_NAMES[g]||g}}</td>
        <td style="color:${{col}}">${{p > 0 ? p.toFixed(1) : '—'}}</td>
        <td style="color:${{col}}">${{pctStr}}</td>
        <td style="text-align:right">${{prodStr}}</td>
        <td style="text-align:right">${{fmt(consumedP[g])}}</td>
        <td style="text-align:right">${{fmt(consumedI[g])}}</td>
        <td style="text-align:right;font-weight:600">${{consTotal > 0 ? consTotal.toFixed(1) : '—'}}</td>
        <td style="text-align:right">${{fmt(importedQ[g])}}</td>
        <td style="text-align:right;color:var(--ink-light)">${{fmt(tariffRev[g])}}</td>
        <td style="text-align:right">${{fmt(exportedQ[g])}}</td>
        <td style="text-align:right">${{fmt(vol > 0 ? vol : null)}}</td>
        <td style="text-align:right;color:var(--ink-light)">${{mktPoe}}</td>
      </tr>`;
    }});
  }});
  document.getElementById('marketBody').innerHTML = rows;

  // ── Cache data for Mercado tab (reuses same computation) ─────────────
  const myBuys  = new Set((_playerData?.standing_buys  || []).map(o => o.good));
  const mySells = new Set((_playerData?.standing_sells || []).map(o => o.good));
  _lastMercadoData = {{
    prices, produced, consumedP, consumedI, importedQ, exportedQ,
    volume, subsistence, myBuys, mySells,
  }};
  // Refresh Mercado tab if it's visible
  if (document.getElementById('jMercado')?.style.display !== 'none') {{
    _renderOrderBook();
  }}
}}

// ── F6: Demand table (Ciudad tab) ────────────────────────────────────
const STRATUM_LABEL = {{poor:'Pobres', middle:'Medios', high:'Élite'}};
const STRATUM_CSS   = {{poor:'st-poor', middle:'st-middle', high:'st-high'}};

function updateDemandTable(tl) {{
  const town   = tl.town    || {{}};
  const prices = tl.market  || {{}};
  const demand = town.strata_demand || {{}};
  const filled = town.strata_filled || {{}};
  let rows = '';
  for (const stratum of ['poor','middle','high']) {{
    const dm = demand[stratum] || {{}};
    const fm = filled[stratum] || {{}};
    for (const good of Object.keys(dm)) {{
      const need  = dm[good] || 0;
      const have  = fm[good] || 0;
      const cov   = need > 0 ? Math.min(have / need, 1) : 1;
      const pct   = (cov * 100).toFixed(0);
      const price = prices[good];
      const priceStr = price > 0 ? price.toFixed(1)+' PoE' : '—';
      const isOk  = cov >= 0.99;
      const cls   = isOk ? 'cell-ok' : 'cell-deficit';
      const stat  = isOk ? '✓ OK' : '⚠ Déficit';
      rows += `<tr>
        <td>${{GOOD_NAMES[good]||good}}</td>
        <td class="${{STRATUM_CSS[stratum]}}">${{STRATUM_LABEL[stratum]}}</td>
        <td>${{need.toFixed(1)}}</td>
        <td>${{have.toFixed(1)}}</td>
        <td class="${{cls}}">${{pct}}%</td>
        <td>${{priceStr}}</td>
        <td class="${{cls}}">${{stat}}</td>
      </tr>`;
    }}
  }}
  document.getElementById('demandBody').innerHTML = rows || '<tr><td colspan="7" style="text-align:center">Sin datos</td></tr>';
}}

// ── F7: Production table (Ciudad tab) ────────────────────────────────
function updateProductionTable(tl) {{
  const agents = tl.agents || [];
  let rows = '';
  agents.forEach(ag => {{
    if (ag.bankrupt) return;
    const buildings = ag.buildings || [];
    let good = '—';
    if (buildings.length) {{
      const b = buildings[0];
      if (b.finished_good)      good = GOOD_NAMES[b.finished_good] || b.finished_good;
      else if (b.inter_good)    good = GOOD_NAMES[b.inter_good]    || b.inter_good;
      else if (b.raw_good)      good = GOOD_NAMES[b.raw_good]      || b.raw_good;
    }}
    const inv  = ag.inventory || {{}};
    const invStr  = Object.entries(inv).map(([g,q])=>`${{GOOD_NAMES[g]||g}}: ${{parseFloat(q).toFixed(1)}}`).join(', ') || '—';
    const sold = ag.sold_last_turn || {{}};
    const soldStr = Object.entries(sold).map(([g,q])=>`${{GOOD_NAMES[g]||g}}: ${{parseFloat(q).toFixed(1)}}`).join(', ') || '—';
    const rev  = (ag.revenue_this_turn || 0).toFixed(1);
    const arch = (ag.archetype || '').replace('Efficient Producer','Productor').replace('Grande Hacienda','Hacienda')
                  .replace('Cautious Merchant','Mercader').replace('Pequeño Agricultor','Agricultor');
    rows += `<tr>
      <td style="font-size:.62rem">${{ag.name}}</td>
      <td style="font-size:.62rem;color:var(--ink-light)">${{arch}}</td>
      <td>${{good}}</td>
      <td style="font-size:.6rem">${{invStr}}</td>
      <td style="font-size:.6rem">${{soldStr}}</td>
      <td>${{rev}} PoE</td>
    </tr>`;
  }});
  const prodBody = document.getElementById('prodBody');
  if (prodBody) {{
    prodBody.innerHTML = rows || '<tr><td colspan="6" style="text-align:center">Sin datos</td></tr>';
  }}
}}

// ── Cargamentos en Tránsito (Economía tab) ────────────────────────────
// Replaces the old sidebar accordion; shows imports + merchant exports side-by-side.
function updateTransitTables(tl) {{
  const abstractImports = tl.pending_imports     || [];
  const charterQueue    = tl.bodega_import_queue || [];
  const agents          = tl.agents              || [];

  // ── Imports ──────────────────────────────────────────────────────
  // Shows: (a) abstract pending imports, (b) assigned charter returns,
  //        (c) unassigned charter queue entries (waiting for merchant)
  const impWrap = document.getElementById('transitImportWrap');
  if (impWrap) {{
    const allImportRows = [];

    // Abstract / demand-driven imports
    abstractImports.forEach(imp => {{
      const spread = imp.spread != null ? imp.spread : 0;
      allImportRows.push({{
        importer: imp.importer_name || imp.importer_id || 'Mercado',
        good:     imp.good,
        qty:      imp.qty,
        arriveTurn: imp.arrive_turn,
        spread:   spread,
        label:    '⚡',                // demand-driven (abstract)
        labelTitle: 'Importación abstracta (demanda)',
        pending:  false,
      }});
    }});

    // Charter queue (assigned = in transit as return cargo, unassigned = waiting)
    charterQueue.forEach(qe => {{
      allImportRows.push({{
        importer:   qe.bodega_owner_name || '?',
        good:       qe.good,
        qty:        qe.qty,
        arriveTurn: null,
        spread:     null,
        label:      qe.assigned ? ('⚓ ' + (qe.merchant_name || '?')) : '🕐',
        labelTitle: qe.assigned
          ? ('Flete asignado a ' + (qe.merchant_name || '?'))
          : ('En cola — esperando mercader a ' + (qe.ports || []).join('/')),
        pending:    !qe.assigned,
      }});
    }});

    if (!allImportRows.length) {{
      impWrap.innerHTML = '<em style="font-size:.78rem;color:var(--ink-light)">Sin importaciones en tránsito.</em>';
    }} else {{
      let rows = '';
      allImportRows.forEach(imp => {{
        const name    = GOOD_NAMES[imp.good] || imp.good;
        const spreadTxt = imp.spread != null
          ? ((imp.spread >= 0 ? '+' : '') + parseFloat(imp.spread).toFixed(1) + '%')
          : '—';
        const sClass  = imp.spread != null ? ((imp.spread >= 0) ? 'cell-ok' : 'cell-deficit') : '';
        const eta     = imp.arriveTurn != null ? ('V.' + imp.arriveTurn) : '—';
        const rowStyle = imp.pending ? 'opacity:.6' : '';
        rows += `<tr style="${{rowStyle}}">
          <td style="font-size:.78rem;color:var(--ink-light)">${{imp.importer}}</td>
          <td>${{name}}</td>
          <td style="text-align:right;font-family:monospace">${{parseFloat(imp.qty).toFixed(0)}}</td>
          <td style="text-align:center;font-size:.78rem" title="${{imp.labelTitle}}">${{imp.label}}</td>
          <td style="text-align:center">${{eta}}</td>
          <td class="${{sClass}}" style="text-align:right">${{spreadTxt}}</td>
        </tr>`;
      }});
      impWrap.innerHTML = `<table class="transit-table" style="width:100%">
        <thead><tr>
          <th>Importador</th><th>Bien</th>
          <th style="text-align:right">Uds.</th>
          <th>Tipo</th><th>Llega</th>
          <th style="text-align:right">Margen</th>
        </tr></thead>
        <tbody>${{rows}}</tbody>
      </table>`;
    }}
  }}

  // ── Exports + Return legs (merchant cargo at sea) ─────────────────
  const expWrap = document.getElementById('transitExportWrap');
  if (expWrap) {{
    const cargoRows = [];
    agents.forEach(ag => {{
      if (ag.agent_type !== 'merchant') return;
      (ag.cargo || []).forEach(c => {{
        cargoRows.push({{
          merchant:      ag.name,
          resource:      c.resource,
          quantity:      c.quantity,
          destination:   c.destination,
          turns_left:    c.turns_left,
          buy_price:     c.buy_price,
          direction:     c.direction || 'export',
          consignee:     c.consignee_name || '',
        }});
      }});
    }});
    if (!cargoRows.length) {{
      expWrap.innerHTML = '<em style="font-size:.78rem;color:var(--ink-light)">Sin cargamentos en tránsito.</em>';
    }} else {{
      let rows = '';
      cargoRows.forEach(c => {{
        const name    = GOOD_NAMES[c.resource] || c.resource;
        const buyVal  = (c.quantity * c.buy_price).toFixed(0);
        const isReturn = c.direction === 'return_import';
        const destLabel = isReturn
          ? `↩ cartagena <span style="font-size:.72rem;color:var(--ink-light)">(para ${{c.consignee}})</span>`
          : c.destination;
        const rowBg = isReturn ? 'background:rgba(0,120,80,.06)' : '';
        const typeIcon = isReturn ? '↩' : '⟶';
        rows += `<tr style="${{rowBg}}">
          <td style="font-size:.78rem;color:var(--ink-light)">${{c.merchant}}</td>
          <td>${{name}}</td>
          <td style="text-align:right;font-family:monospace">${{c.quantity.toFixed(1)}}</td>
          <td style="font-size:.78rem">${{destLabel}}</td>
          <td style="text-align:center">${{typeIcon}} ${{c.turns_left}}t</td>
          <td style="text-align:right;font-family:monospace">${{buyVal}} PoE</td>
        </tr>`;
      }});
      expWrap.innerHTML = `<table class="transit-table" style="width:100%">
        <thead><tr>
          <th>Mercader</th><th>Bien</th>
          <th style="text-align:right">Uds.</th>
          <th>Destino</th><th>Llega en</th>
          <th style="text-align:right">Valor</th>
        </tr></thead>
        <tbody>${{rows}}</tbody>
      </table>`;
    }}
  }}

  // ── Legacy: keep pendingImportsWrap in Governor tab if it still exists ──
  const legacyWrap = document.getElementById('pendingImportsWrap');
  if (legacyWrap) legacyWrap.innerHTML = '';
}}

// ── Ciudad tab: Production demand table ───────────────────────────────
// Shows raw-material needs of mills and workshops vs. what was actually
// purchased this turn.  Mirrors the consumer Demanda Local structure.
function updateProductionDemandTable(tl) {{
  const agents = tl.agents  || [];
  const prices = tl.market  || {{}};
  const trades = tl.trades  || [];

  // ── Aggregate actual industrial purchases per agent+good from trade log ──
  // buyer-keyed: agentName → {{good: qty_bought}}
  // Includes synthetic paper_bundle entries (seller="STOCK") from engine bodega loop
  const boughtByAgent = {{}};
  trades.forEach(tr => {{
    const buyer = tr.buyer || '';
    const g     = tr.resource;
    const qty   = parseFloat(tr.qty || 0);
    const isMerchant = buyer.toLowerCase().includes('contrabandista')
      || buyer.toLowerCase().includes('importador')
      || buyer.toLowerCase().includes('merchant');
    if (buyer === 'TOWN' || isMerchant) return;
    if (!boughtByAgent[buyer]) boughtByAgent[buyer] = {{}};
    boughtByAgent[buyer][g] = (boughtByAgent[buyer][g] || 0) + qty;
  }});

  // ── Build rows: one per mill/workshop input, plus paper per bodega ─────
  // Show ALL agents regardless of current demand level (0 = well-stocked).
  let rows = '';
  agents.forEach(ag => {{
    if (ag.bankrupt || ag.agent_type === 'merchant') return;
    const inv = ag.inventory || {{}};

    (ag.buildings || []).forEach(b => {{
      let inputGood = null;
      let needed    = 0;
      let isBodyPaper = false;

      if (b.building_type === 'mill' && b.raw_good) {{
        inputGood = b.raw_good;
        needed    = parseFloat(b.desired_raw || 0);
      }} else if (b.building_type === 'workshop' && b.inter_good) {{
        inputGood = b.inter_good;
        needed    = parseFloat(b.desired_inter || 0);
      }} else if (b.building_type === 'bodega') {{
        inputGood   = 'paper_bundle';
        needed      = parseFloat(b.paper_needed || 0);
        isBodyPaper = true;
      }}
      if (!inputGood) return;  // farm or unknown — no input

      const invQty   = parseFloat(inv[inputGood] != null ? inv[inputGood] : 0);
      const bought   = (boughtByAgent[ag.name] || {{}})[inputGood] || 0;
      // For bodega paper: consumption is via synthetic trade (seller=STOCK)
      const actualBought = isBodyPaper ? bought : bought;

      const cov      = needed > 0 ? Math.min(actualBought / needed, 1) : 1;
      const pct      = needed > 0 ? (cov * 100).toFixed(0) : '—';
      const price    = prices[inputGood];
      const priceStr = (price != null && price > 0) ? price.toFixed(1) + ' PoE' : '—';
      const isOk     = needed <= 0 || cov >= 0.90;
      const cls      = isOk ? 'cell-ok' : 'cell-deficit';
      const stat     = needed <= 0 ? '<span style="color:var(--ink-light)">OK</span>'
                                   : (isOk ? '✓ OK' : '⚠ Déficit');
      const neededStr = needed > 0 ? needed.toFixed(1) : '<span style="color:var(--ink-light)">—</span>';
      const boughtStr = needed > 0 ? actualBought.toFixed(1) : '<span style="color:var(--ink-light)">—</span>';
      const pctStr    = needed > 0 ? `<span class="${{cls}}">${{pct}}%</span>` : '<span style="color:var(--ink-light)">—</span>';

      rows += `<tr>
        <td style="font-size:.80rem">${{ag.name}}</td>
        <td>${{GOOD_NAMES[inputGood] || inputGood}}${{isBodyPaper ? ' <span style="font-size:.70rem;color:var(--ink-light)">(esc.)</span>' : ''}}</td>
        <td style="text-align:right;font-family:monospace">${{invQty > 0 ? invQty.toFixed(1) : '<span style="color:var(--ink-light)">—</span>'}}</td>
        <td style="text-align:right;font-family:monospace">${{neededStr}}</td>
        <td style="text-align:right;font-family:monospace">${{boughtStr}}</td>
        <td style="text-align:right">${{pctStr}}</td>
        <td style="text-align:right">${{priceStr}}</td>
        <td>${{stat}}</td>
      </tr>`;
    }});
  }});

  document.getElementById('prodDemandBody').innerHTML =
    rows || '<tr><td colspan="8" style="text-align:center;color:var(--ink-light)">Sin agentes productores activos</td></tr>';
}}

// ── Ciudad tab: Production buildings table ────────────────────────────
const TIER_LABELS = ['Aldea','Villa','Ciudad','Ciudad Mayor','Metrópoli'];
const BLDG_TYPE_LABELS = {{
  farm:'Hacienda / Granja', mill:'Molino / Taller (proc.)',
  workshop:'Taller (acabado)', bodega:'Bodega / Almacén',
}};

function updateBuildingsTable(tl) {{
  const town   = tl.town    || {{}};
  const agents = tl.agents  || [];
  const mkt    = tl.market  || {{}};

  const CHAIN_NAMES = {{
    textiles:'Textiles', grain:'Cereales', fish:'Pesca', meat:'Carnes',
    spirits:'Licores', tobacco:'Tabaco', cacao:'Cacao',
    indigo:'Índigo', quina:'Quina', gold:'Oro', iron:'Hierro',
  }};
  const TYPE_CSS = {{
    farm:'bldg-type-farm', mill:'bldg-type-mill',
    workshop:'bldg-type-workshop', bodega:'bldg-type-bodega',
  }};

  // ── Profit cell helper ──────────────────────────────────────────────
  function profitCell(rev, cost) {{
    const r = parseFloat(rev) || 0;
    const c = parseFloat(cost) || 0;
    if (r === 0 && c === 0) return '<td style="text-align:right;color:var(--ink-light)">—</td>';
    const profit = r - c;
    const color  = profit > 0 ? '#2a7a2a' : profit < -0.5 ? '#8b1a1a' : 'var(--ink-light)';
    const sign   = profit >= 0 ? '+' : '';
    return `<td style="text-align:right;font-weight:600;color:${{color}}">${{sign}}${{profit.toFixed(1)}}</td>`;
  }}

  let rows = '';

  // ── Production building rows — excludes Bodega Casas and Merchants ─
  agents.forEach(ag => {{
    if (ag.bankrupt) return;
    if (ag.agent_type === 'merchant') return;   // → Flotas panel
    // Skip Bodega-only Casas (they have no production buildings)
    const hasProdBuildings = (ag.buildings || []).some(
      b => b.building_type !== 'bodega'
    );
    if (!hasProdBuildings) return;

    (ag.buildings || []).forEach(b => {{
      if (b.building_type === 'bodega') return;  // bodegas have their own panel
      const good = b.finished_good || b.inter_good || b.raw_good || '—';
      const goodLabel = GOOD_NAMES[good] || good;
      const sold = ag.sold_last_turn || {{}};
      const soldQty = sold[good] !== undefined ? parseFloat(sold[good]).toFixed(1) : '—';
      const price = mkt[good];
      const priceStr = price ? price.toFixed(1) + ' PoE' : '—';
      const inv = ag.inventory || {{}};
      const invQty = inv[good] !== undefined ? parseFloat(inv[good]).toFixed(1) : '—';
      const rev  = (ag.revenue_this_turn || 0).toFixed(1);
      const css  = TYPE_CSS[b.building_type] || 'bldg-type-other';
      const typeLabel = BLDG_TYPE_LABELS[b.building_type] || b.building_type;
      const chain = CHAIN_NAMES[b.chain] || (b.chain || '—');
      const workers = b.workers ?? '—';
      const WORKER_UPKEEP = 1.5;
      const OVERHEAD = {{farm:0, mill:2.0, workshop:3.0, bodega:1.5}};
      const salarios = typeof workers === 'number'
        ? (workers * WORKER_UPKEEP + (OVERHEAD[b.building_type] || 0)).toFixed(1)
        : '—';
      const costoTotal = (ag.cost_this_turn || 0) > 0
        ? (ag.cost_this_turn || 0).toFixed(1)
        : '—';

      const goldVal  = typeof ag.gold === 'number' ? ag.gold : parseFloat(ag.gold || 0);
      const goldColor = goldVal < 0 ? '#8b1a1a' : goldVal < 100 ? '#c07020' : goldVal > 500 ? '#2a7a2a' : 'inherit';
      const goldStr   = goldVal.toFixed(0) + ' PoE';

      rows += `<tr>
        <td style="min-width:140px">${{ag.name}}</td>
        <td style="min-width:95px;text-align:right;font-weight:600;color:${{goldColor}}">${{goldStr}}</td>
        <td style="min-width:130px"><span class="${{css}}">${{typeLabel}}</span></td>
        <td style="min-width:80px;color:var(--ink-light)">${{chain}}</td>
        <td style="min-width:110px">${{goodLabel}}</td>
        <td style="min-width:80px;text-align:right">${{workers}}</td>
        <td style="min-width:80px;text-align:right">${{soldQty}}</td>
        <td style="min-width:80px;text-align:right">${{invQty}}</td>
        <td style="min-width:70px;text-align:right">${{soldQty}}</td>
        <td style="min-width:90px;text-align:right">${{priceStr}}</td>
        <td style="min-width:90px;text-align:right">${{rev}}</td>
        <td style="min-width:80px;text-align:right;color:var(--ink-light)">${{salarios}}</td>
        <td style="min-width:90px;text-align:right;color:var(--ink-light)">${{costoTotal}}</td>
        ${{profitCell(rev, costoTotal)}}
      </tr>`;
    }});
  }});

  document.getElementById('bldgBody').innerHTML =
    rows || '<tr><td colspan="14" style="text-align:center;color:var(--ink-light)">Sin edificios activos</td></tr>';

  // ── Flotas y Comercio panel (Merchant agents) ──────────────────────
  let merchantRows = '';
  agents.forEach(ag => {{
    if (ag.bankrupt) return;
    if (ag.agent_type !== 'merchant') return;

    const rev        = ag.revenue_this_turn || 0;
    const cost       = ag.cost_this_turn || 0;
    const crew       = ag.crew_size || 0;
    const cargoItems = ag.cargo || [];
    const lastDels   = ag.last_deliveries || [];
    const loans      = ag.active_loans || [];
    const loansStr   = loans.length
      ? loans.map(l => l.balance.toFixed(0) + ' PoE').join(', ')
      : '—';

    const cargoStr = cargoItems.length
      ? cargoItems.map(c =>
          `<span style="font-size:.65rem;display:inline-block;margin:.1rem .2rem;
           background:rgba(107,58,42,.12);padding:1px 4px;border-radius:3px">
           ${{parseFloat(c.quantity).toFixed(0)}}×${{GOOD_NAMES[c.resource]||c.resource}}
           →${{c.destination}} (${{c.turns_left}}t)</span>`).join('')
      : '<span style="color:var(--ink-light)">Sin carga</span>';

    merchantRows += `<tr style="background:rgba(107,58,42,.05);border-top:2px solid var(--border)">
      <td style="font-weight:600">${{ag.name}}</td>
      <td>${{ag.gold.toFixed(0)}} PoE</td>
      <td style="text-align:right">${{crew}}</td>
      <td style="text-align:right">${{cargoItems.length}}</td>
      <td style="font-size:.65rem">${{cargoStr}}</td>
      <td style="text-align:right">${{(ag.cargo_value||0).toFixed(1)}} PoE</td>
      <td style="text-align:right">${{rev.toFixed(1)}} PoE</td>
      <td style="text-align:right;color:var(--ink-light)">${{cost.toFixed(1)}} PoE</td>
      ${{profitCell(rev.toFixed(1), cost.toFixed(1))}}
    </tr>`;

    // Delivery sub-rows
    if (lastDels.length) {{
      lastDels.forEach(d => {{
        const route = d.route ? d.route.replace('cartagena-','').replace(/-/g,' → ') : '—';
        const sellPx = parseFloat(d.sell_price||0);
        const qty    = parseFloat(d.qty||0);
        const dRev   = parseFloat(d.revenue||0);
        const dProfit = parseFloat(d.profit||0);
        merchantRows += `<tr style="background:rgba(107,58,42,.02);font-size:.64rem">
          <td style="padding-left:1.4rem;color:var(--ink-light)">↳ Entrega</td>
          <td style="color:var(--ink-light)">${{route}}</td>
          <td colspan="2">${{GOOD_NAMES[d.resource]||d.resource}}</td>
          <td>${{qty.toFixed(1)}} uds × ${{sellPx.toFixed(2)}} PoE</td>
          <td style="text-align:right">${{dRev.toFixed(1)}} PoE</td>
          <td style="text-align:right">—</td>
          <td style="text-align:right;color:var(--ink-light)">—</td>
          ${{profitCell(dRev, (dRev - dProfit).toFixed(1))}}
        </tr>`;
      }});
    }}
  }});
  document.getElementById('merchantBody').innerHTML =
    merchantRows || '<tr><td colspan="9" style="text-align:center;color:var(--ink-light)">Sin flotas activas</td></tr>';

  // ── Bodegas y Almacenes panel ───────────────────────────────────────
  const pendingImports = tl.pending_imports || [];
  let bodegaRows = '';
  agents.forEach(ag => {{
    if (ag.bankrupt) return;
    // Bodega Casas: have bodegas in buildings list or no prod buildings
    const bodegas = (ag.buildings || []).filter(b => b.building_type === 'bodega');
    if (!bodegas.length) return;

    const rev  = ag.revenue_this_turn || 0;
    const cost = ag.cost_this_turn || 0;
    const inv  = ag.inventory || {{}};
    const loans = ag.active_loans || [];

    // Build inventory pills
    const invKeys = Object.keys(inv).filter(k => inv[k] > 0.05);
    const invStr = invKeys.length
      ? invKeys.map(k =>
          `<span style="font-size:.64rem;display:inline-block;margin:.1rem .15rem;
           background:rgba(42,74,42,.12);padding:1px 4px;border-radius:3px">
           ${{(GOOD_NAMES[k]||k).substring(0,12)}}: ${{inv[k].toFixed(1)}}</span>`
        ).join('')
      : '<span style="color:var(--ink-light)">Vacío</span>';

    // Pending imports for this agent
    const myImports = pendingImports.filter(p => p.importer_id === ag.id || p.importer === ag.name);
    const impStr = myImports.length
      ? myImports.map(p =>
          `<span style="font-size:.64rem;display:inline-block;margin:.1rem .15rem;
           background:rgba(42,42,107,.12);padding:1px 4px;border-radius:3px">
           ${{(GOOD_NAMES[p.good]||p.good).substring(0,12)}}: ${{(p.qty||0).toFixed(1)}}
           (T${{p.arrive_turn||'?'}})</span>`
        ).join('')
      : '<span style="color:var(--ink-light)">—</span>';

    const loansStr = loans.length
      ? loans.map(l => `${{l.balance.toFixed(0)}} PoE @ ${{(l.lender_id||'?')}}`)
             .join('; ')
      : '—';

    // Labour summary from first bodega building snapshot
    const firstBod = bodegas[0] || {{}};
    const nDock     = firstBod.dock_workers != null ? firstBod.dock_workers : 0;
    const nClerk    = firstBod.clerk_count  != null ? firstBod.clerk_count  : 0;
    const labourCost = firstBod.labour_cost != null ? firstBod.labour_cost  : 0;
    const workersStr = nDock > 0 || nClerk > 0
      ? `<span title="Estibadores (pobres)">${{nDock}} est.</span> + <span title="Escribanos (medios)">${{nClerk}} esc.</span>`
        + (labourCost > 0 ? `<br><span style="font-size:.68rem;color:var(--ink-light)">${{labourCost.toFixed(1)}} PoE/t</span>` : '')
      : '<span style="color:var(--ink-light)">—</span>';

    bodegaRows += `<tr>
      <td style="font-weight:600">${{ag.name}}</td>
      <td>${{ag.gold.toFixed(0)}} PoE</td>
      <td style="font-size:.82rem">${{workersStr}}</td>
      <td style="text-align:right">${{rev.toFixed(1)}} PoE</td>
      <td style="text-align:right;color:var(--ink-light)">${{cost.toFixed(1)}} PoE</td>
      ${{profitCell(rev.toFixed(1), cost.toFixed(1))}}
      <td>${{invStr}}</td>
      <td>${{impStr}}</td>
      <td style="font-size:.64rem;color:var(--ink-light)">${{loansStr}}</td>
    </tr>`;
  }});
  document.getElementById('bodegaBody').innerHTML =
    bodegaRows || '<tr><td colspan="9" style="text-align:center;color:var(--ink-light)">Sin bodegas activas</td></tr>';
}}

// ── F2.1 Map globals ─────────────────────────────────────────────────
let _mapData      = null;   // city_map snapshot from /api/map
let _govPos       = {{col: 33, row: 20}};  // governor tile position
let _encActive    = false;  // encounter modal open?
let _lastTurnLog  = null;   // keep for re-draw on governor move

function _blendDark(hex, t) {{
  // Darken a CSS hex colour by factor t (0=unchanged, 1=black)
  let r = parseInt(hex.slice(1,3),16), g = parseInt(hex.slice(3,5),16), b = parseInt(hex.slice(5,7),16);
  r = Math.round(r*(1-t)); g = Math.round(g*(1-t)); b = Math.round(b*(1-t));
  return '#'+[r,g,b].map(v=>v.toString(16).padStart(2,'0')).join('');
}}

async function _loadMap() {{
  try {{
    const r = await fetch('/api/map');
    _mapData = await r.json();
  }} catch(e) {{ console.warn('Map load failed:', e.message); }}
}}

// ── F2.1b Pixel tileset ────────────────────────────────────────────────
let _tilesetImg   = null;
let _tilesetReady = false;

async function _loadTileset() {{
  return new Promise((resolve) => {{
    const img = new Image();
    img.onload  = () => {{ _tilesetImg = img; _tilesetReady = true; resolve(); }};
    img.onerror = () => {{ console.warn('Tileset load failed — using colour fallback'); resolve(); }};
    img.src = '/static/tileset.png';
  }});
}}

// Source tile size (pixels in spritesheet)
const TS = 16;

// Base tile sprites — [col, row] in tileset.png (each cell = 16×16)
// Row 0: water, street, field, plaza, dock
// Row 1: wall, bld_colonial, bld_hacienda, bld_warehouse, bld_hut
// Row 2: market, bld_civic, water_dark, dock_edge, wall_corner
const TILE_SPRITES = {{
  0: [0,0],  // WATER
  1: [1,0],  // STREET
  2: [1,1],  // BUILDING — default (colonial)
  3: [0,1],  // WALL
  4: [4,0],  // DOCK
  5: [2,0],  // FIELD
  6: [3,0],  // PLAZA
  7: [0,2],  // MARKET
}};

// Zone overrides for BUILDING tile (code 2) only
const ZONE_BUILDING_SPRITE = {{
  HACIENDAS:      [2,1],  // hacienda/barn
  BARRIO_ESCLAVO: [4,1],  // hut
  PUERTO:         [3,1],  // warehouse
  PLAZA_MAYOR:    [1,2],  // civic/church
  MURALLAS:       [4,2],  // bastion/tower
  // INTERIOR: uses TILE_SPRITES[2] default (colonial)
}};

function _spriteFor(tileCode, zone) {{
  if (tileCode === 2 && ZONE_BUILDING_SPRITE[zone]) {{
    return ZONE_BUILDING_SPRITE[zone];
  }}
  return TILE_SPRITES[tileCode] || [0,0];
}}

// ── WASD governor movement ───────────────────────────────────────────
document.addEventListener('keydown', function(ev) {{
  if (_encActive || !_mapData || !_lastTurnLog) return;
  // Only handle WASD/arrows when Ciudad Viva tab is active
  const vivaPanel = document.getElementById('panelViva');
  if (!vivaPanel || vivaPanel.style.display === 'none') return;
  const d = {{ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0],
              w:[0,-1],s:[0,1],a:[-1,0],d:[1,0],
              W:[0,-1],S:[0,1],A:[-1,0],D:[1,0]}};
  const mv = d[ev.key];
  if (!mv) return;
  ev.preventDefault();
  const nc = _govPos.col + mv[0], nr = _govPos.row + mv[1];
  if (nc < 0 || nc >= _mapData.cols || nr < 0 || nr >= _mapData.rows) return;
  const tile = _mapData.tiles[nr * _mapData.cols + nc];
  if (![1,4,5,6,7].includes(tile)) return;  // impassable
  _govPos = {{col: nc, row: nr}};
  drawTileMap(_lastTurnLog);
  _checkEncounter(nc, nr);
}});

// ── Encounter data ───────────────────────────────────────────────────
const _ENCOUNTERS = {{
  BARRIO_ESCLAVO: [
    {{name:'Esclavo Fugitivo', icon:'⛓',
      desc:'Un grupo de esclavos fugitivos bloquea el callejón, mirando con recelo al Gobernador.',
      opts:[
        {{text:'Negociar paso (−30 PoE, +Trabajadores)', treasury:-30, fac:'trabajadores', fd:4}},
        {{text:'Llamar a la guardia (combate)', treasury:0, combat:true, fac:'esclavistas', fd:-5}},
      ]}},
    {{name:'Trabajador Desocupado', icon:'🔨',
      desc:'Un trabajador hambriento suplica trabajo al Gobernador.',
      opts:[
        {{text:'Dar sustento (−20 PoE, +Satisfacción)', treasury:-20, fac:'trabajadores', fd:3}},
        {{text:'Prometer empleo (nada cuesta...)', treasury:0, fd:1}},
      ]}},
  ],
  HACIENDAS: [
    {{name:'Hacendado Indignado', icon:'🌾',
      desc:'Don Rodrigo de Alvarado exige más guardias para sus campos.',
      opts:[
        {{text:'Prometer patrullas (−40 PoE)', treasury:-40, fac:'hacendados', fd:5}},
        {{text:'Declinar (−Apoyo hacendado)', treasury:0, fac:'hacendados', fd:-4}},
      ]}},
  ],
  PUERTO: [
    {{name:'Mercader Genovés', icon:'⚓',
      desc:'Un mercader genovés ofrece información sobre un barco de contrabando a cambio de inmunidad.',
      opts:[
        {{text:'Aceptar trato (+80 PoE)', treasury:80, fac:'comerciantes', fd:3}},
        {{text:'Arrestar (−Comerciantes)', treasury:0, fac:'comerciantes', fd:-6}},
      ]}},
  ],
  PLAZA_MAYOR: [
    {{name:'Petición al Cabildo', icon:'🏛',
      desc:'El Cabildo presenta una petición de reducción de alcabala en nombre de los gremios.',
      opts:[
        {{text:'Considerar la petición (+Comerciantes)', treasury:0, fac:'comerciantes', fd:5}},
        {{text:'Rechazar formalmente (sin efecto)', treasury:0}},
      ]}},
  ],
}};

function _checkEncounter(col, row) {{
  if (!_mapData) return;
  const zone = _mapData.zones[row * _mapData.cols + col];
  const list = _ENCOUNTERS[zone];
  if (!list || Math.random() > 0.20) return;
  _showEncounter(list[Math.floor(Math.random() * list.length)]);
}}

function _showEncounter(enc) {{
  _encActive = true;
  const modal = document.getElementById('encModal');
  if (!modal) {{ _encActive = false; return; }}
  document.getElementById('encIcon').textContent  = enc.icon || '⚔';
  document.getElementById('encName').textContent  = enc.name;
  document.getElementById('encDesc').textContent  = enc.desc;
  const btns = document.getElementById('encBtns');
  btns.innerHTML = '';
  (enc.opts||[]).forEach(opt => {{
    const b = document.createElement('button');
    b.className = 'enc-btn';
    b.textContent = opt.text;
    b.onclick = () => _resolveEncounter(opt);
    btns.appendChild(b);
  }});
  modal.style.display = 'flex';
}}

function _resolveEncounter(opt) {{
  const modal = document.getElementById('encModal');
  if (modal) modal.style.display = 'none';
  _encActive = false;
  // Show outcome toast
  let msg = opt.treasury ? (opt.treasury > 0 ? `+${{opt.treasury}} PoE` : `${{opt.treasury}} PoE`) : '';
  if (opt.fac && opt.fd) msg += ` · ${{opt.fac}} ${{opt.fd>0?'+':''}}${{opt.fd}}`;
  if (opt.combat) msg += ' · ¡Combate!';
  _showEncounterToast(msg);
  // Note: treasury / faction changes are narrative only in this build;
  // a future /encounter POST endpoint can apply real effects.
}}

function _showEncounterToast(msg) {{
  if (!msg) return;
  const t = document.getElementById('encToast');
  if (!t) return;
  t.textContent = msg;
  t.style.opacity = '1';
  setTimeout(() => {{ t.style.opacity = '0'; }}, 2800);
}}

// ── Pixel Art City ────────────────────────────────────────────────────
const CHAIN_COLORS = {{
  textiles:'#4a8fdd', grain:'#7cb342', spirits:'#9b59b6', fish:'#1abc9c',
  meat:'#e74c3c', tobacco:'#e67e22', cacao:'#795548', indigo:'#3f51b5',
  quina:'#009688', gold:'#f9a825', iron:'#607d8b', timber:'#795548',
  brick:'#bf360c', linen:'#80cbc4', wine:'#ad1457', paper:'#aed581',
}};
const BTYPE_SHAPE = {{farm:'hacienda', mill:'molino', workshop:'taller', bodega:'bodega'}};

// ── F2.1 Tile Map Renderer ────────────────────────────────────────────
function drawTileMap(tl) {{
  _lastTurnLog = tl;
  const canvas = document.getElementById('cityCanvas');
  if (!canvas) return;
  if (!_mapData) {{ drawPixelCity(tl); return; }}  // fallback until map loads

  const panel = document.getElementById('panelViva');
  const W = panel ? (panel.clientWidth  || 640) : 640;
  const H = panel ? Math.max(180, (panel.clientHeight || 420) - 28) : 320;
  canvas.width  = W;
  canvas.height = H;
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;

  const COLS = _mapData.cols, ROWS = _mapData.rows;
  const tw = W / COLS, th = H / ROWS;

  const town      = tl.town   || {{}};
  const slumIdx   = town.slum_index  || 0;
  const diseased  = (town.disease_outbreak_turns || 0) > 0;
  const turn      = tl.turn   || 0;
  const night     = (turn % 6) < 2;

  // ── Draw tiles (pixel art if tileset loaded, colour fallback otherwise) ──
  ctx.imageSmoothingEnabled = false;   // keep pixel-art crisp
  for (let r = 0; r < ROWS; r++) {{
    for (let c = 0; c < COLS; c++) {{
      const idx  = r * COLS + c;
      const tile = _mapData.tiles[idx];
      const zone = _mapData.zones[idx];
      const dx   = Math.floor(c * tw);
      const dy   = Math.floor(r * th);
      const dw   = Math.ceil(tw) + 1;
      const dh   = Math.ceil(th) + 1;

      if (_tilesetReady && _tilesetImg) {{
        // Pixel art path — drawImage from spritesheet
        const [sc, sr] = _spriteFor(tile, zone);
        ctx.drawImage(
          _tilesetImg,
          sc * TS, sr * TS, TS, TS,   // source rect in tileset.png
          dx, dy, dw, dh              // dest rect (responsive)
        );
      }} else {{
        // Colour fallback — flat fill until tileset loads
        ctx.fillStyle = _mapData.tile_colours[String(tile)] || '#555';
        ctx.fillRect(dx, dy, dw, dh);
      }}
    }}
  }}

  // ── Atmosphere overlays — drawn AFTER tile loop (works with both paths) ──

  // Night: dark blue-indigo veil over the whole map
  if (night) {{
    ctx.fillStyle = 'rgba(5, 10, 30, 0.38)';
    ctx.fillRect(0, 0, W, H);
  }}

  // Slum degradation: darken Barrio Esclavo (cols 55-77, rows 2-22)
  if (slumIdx > 0.05) {{
    const bx = 55 * tw, by = 2 * th;
    const bw = 23 * tw, bh = 21 * th;
    const slumAlpha = Math.min(0.55, slumIdx * 1.3);
    ctx.fillStyle = `rgba(20, 5, 5, ${{slumAlpha}})`;
    ctx.fillRect(bx, by, bw, bh);
    // Disease tint: additional reddish cast over Barrio Esclavo
    if (diseased) {{
      ctx.fillStyle = 'rgba(180, 10, 10, 0.18)';
      ctx.fillRect(bx, by, bw, bh);
    }}
  }}

  // ── Agent sprites ────────────────────────────────────────────────
  const agents    = tl.agents   || [];
  const agentPos  = tl.agent_positions || {{}};
  agents.forEach((ag, i) => {{
    const p   = agentPos[ag.name];
    if (!p) return;
    const ax  = (p[0] + 0.5) * tw, ay = (p[1] + 0.5) * th;
    const rad = Math.max(2, tw * 0.55);
    // Glow ring
    ctx.fillStyle = ag.bankrupt ? 'rgba(255,23,68,0.3)' : 'rgba(105,240,174,0.25)';
    ctx.beginPath(); ctx.arc(ax, ay, rad * 1.8, 0, Math.PI*2); ctx.fill();
    // Agent dot
    ctx.fillStyle = ag.bankrupt ? '#ff1744' : '#69f0ae';
    ctx.beginPath(); ctx.arc(ax, ay, rad, 0, Math.PI*2); ctx.fill();
    // Ships badge for merchants
    if (ag.ships_owned > 1) {{
      ctx.fillStyle = '#ffd600';
      ctx.font = `${{Math.max(6, tw*1.1)}}px monospace`;
      ctx.fillText('⚓', ax - tw*0.4, ay - rad - 1);
    }}
  }});

  // ── Governor sprite ──────────────────────────────────────────────
  const gx = (_govPos.col + 0.5) * tw, gy = (_govPos.row + 0.5) * th;
  const gr = Math.max(3, tw * 0.7);
  // Shadow
  ctx.fillStyle = 'rgba(0,0,0,0.4)';
  ctx.beginPath(); ctx.ellipse(gx + tw*0.1, gy + gr*0.5, gr*0.9, gr*0.4, 0, 0, Math.PI*2); ctx.fill();
  // Body
  ctx.fillStyle = '#ffd600';
  ctx.beginPath(); ctx.arc(gx, gy, gr, 0, Math.PI*2); ctx.fill();
  // Crown
  ctx.fillStyle = '#ff6f00';
  const cw = gr * 1.2, ch = gr * 0.7;
  ctx.fillRect(gx - cw/2, gy - gr - ch, cw, ch);
  ctx.fillStyle = '#ffd600';
  for (let i = 0; i < 3; i++) {{
    ctx.fillRect(gx - cw/2 + i*cw/2.5, gy - gr - ch - gr*0.35, gr*0.3, gr*0.4);
  }}

  // ── Zone labels ──────────────────────────────────────────────────
  const labels = [
    {{text:'Puerto',          c:11, r:38}},
    {{text:'Plaza Mayor',     c:35, r:24}},
    {{text:'Barrio Esclavo',  c:56, r:10}},
    {{text:'Haciendas',       c:18, r: 7}},
    {{text:'Murallas',        c: 2, r:24}},
  ];
  const fs = Math.max(7, Math.round(tw * 2.0));
  ctx.font = `bold ${{fs}}px monospace`;
  labels.forEach(({{text, c, r}}) => {{
    const lx = c * tw, ly = r * th;
    ctx.fillStyle = 'rgba(0,0,0,0.6)';
    ctx.fillText(text, lx+1, ly+1);
    ctx.fillStyle = '#ffe082';
    ctx.fillText(text, lx, ly);
  }});

  // ── Governor zone badge ──────────────────────────────────────────
  if (_mapData) {{
    const gz  = _mapData.zones[_govPos.row * COLS + _govPos.col] || 'INTERIOR';
    const gzLabel = gz.replace('_',' ');
    const gfs = Math.max(7, Math.round(tw * 1.6));
    ctx.font = `${{gfs}}px monospace`;
    ctx.fillStyle = 'rgba(0,0,0,0.7)';
    ctx.fillRect(gx + gr + 2, gy - th, gzLabel.length * gfs * 0.62 + 4, th * 1.4);
    ctx.fillStyle = '#ffcc02';
    ctx.fillText(gzLabel, gx + gr + 4, gy + th * 0.2);
  }}

  // ── Slum indicator overlay (top-right corner) ─────────────────────
  if (slumIdx > 0.05) {{
    const si = Math.round(slumIdx * 100);
    const sc = slumIdx > 0.5 ? '#ff1744' : slumIdx > 0.3 ? '#ff6d00' : '#ffd600';
    const siW = Math.round(tw * 14);
    ctx.fillStyle = 'rgba(0,0,0,0.65)';
    ctx.fillRect(W - siW - 4, 4, siW, th * 2.5);
    ctx.fillStyle = sc;
    ctx.font = `bold ${{Math.max(7, Math.round(tw*1.5))}}px monospace`;
    ctx.fillText(`Tugurios ${{si}}%`, W - siW, th * 2.0);
    if (diseased) {{
      ctx.fillStyle = '#ff1744';
      ctx.fillText(`⚕ Epidemia`, W - siW, th * 3.8);
    }}
  }}

  // ── HUD bar ───────────────────────────────────────────────────────
  const hudH = Math.round(th * 3.2);
  ctx.fillStyle = 'rgba(10,5,20,0.78)';
  ctx.fillRect(0, 0, Math.round(W * 0.58), hudH);
  ctx.fillStyle = '#ffd600';
  ctx.font = `bold ${{Math.max(8, Math.round(tw * 1.6))}}px monospace`;
  ctx.fillText('CARTAGENA DE INDIAS  · Anno Domini', tw, th * 1.6);
  ctx.fillStyle = '#ffe082';
  ctx.font = `${{Math.max(7, Math.round(tw * 1.3))}}px monospace`;
  const emp = Math.round(((town.labour_pool||0) - (town.available_workers||0)) / Math.max(1, town.labour_pool||1) * 100);
  ctx.fillText(
    `T${{turn}}  Pob:${{(town.population||0).toLocaleString()}}  Satisf:${{Math.round((town.happiness||0)*100)}}%  Empleo:${{emp}}%`,
    tw, th * 2.9
  );

  // ── Legend ────────────────────────────────────────────────────────
  const legEl = document.getElementById('cityLegend');
  if (legEl) {{
    const zoneInfo = [
      {{label:'Puerto',          color:'#2a6a9e'}},
      {{label:'Plaza Mayor',     color:'#8a7a5a'}},
      {{label:'Barrio Esclavo',  color:'#5a3a2a'}},
      {{label:'Haciendas',       color:'#4a7a3a'}},
      {{label:'Murallas',        color:'#6a5a3a'}},
    ];
    legEl.innerHTML = zoneInfo.map(z =>
      `<span style="display:inline-flex;align-items:center;gap:3px;font-size:.65rem;color:#ccc;font-family:monospace">
        <span style="width:9px;height:9px;background:${{z.color}};display:inline-block"></span>
        ${{z.label}}
       </span>`
    ).join('');
  }}
}}

function drawPixelCity(tl) {{
  const canvas = document.getElementById('cityCanvas');
  if (!canvas) return;
  const panel  = document.getElementById('panelViva');
  const W      = panel.clientWidth  || 800;
  const H      = Math.max(220, panel.clientHeight - 28) || 220;
  canvas.width  = W;
  canvas.height = H;
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;

  const agents = tl.agents || [];
  const town   = tl.town   || {{}};
  const turn   = tl.turn   || 0;
  const S      = 3; // px per "pixel"

  // ── Sky ───────────────────────────────────────────────────────────
  const night = (turn % 6 < 2);
  const skyH  = H * 0.68;
  const sky = ctx.createLinearGradient(0, 0, 0, skyH);
  if (night) {{
    sky.addColorStop(0, '#06040f'); sky.addColorStop(0.6,'#0f0830'); sky.addColorStop(1,'#1a1060');
  }} else {{
    sky.addColorStop(0, '#0b1f3a'); sky.addColorStop(0.5,'#1a4a7c'); sky.addColorStop(1,'#3a7fc1');
  }}
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  // ── Stars (night) ────────────────────────────────────────────────
  if (night) {{
    for (let i = 0; i < 55; i++) {{
      const sx = (i * 137.5 * S + 7) % W;
      const sy = (i * 53.1) % (H * 0.48);
      const bright = (i % 4 === 0);
      ctx.fillStyle = bright ? '#fffde7' : 'rgba(255,255,255,0.55)';
      ctx.fillRect(Math.floor(sx), Math.floor(sy), bright ? S : 1, bright ? S : 1);
    }}
    // Milky way band
    ctx.fillStyle='rgba(180,160,255,0.04)';
    for (let i=0;i<W;i+=S*2) {{
      const my = H*0.12 + Math.sin(i*0.012)*H*0.07;
      ctx.fillRect(i, my, S, S*3);
    }}
  }}

  // ── Clouds (day only) ────────────────────────────────────────────
  if (!night) {{
    ctx.fillStyle = 'rgba(255,255,255,0.10)';
    const cloudSeeds = [0.15,0.38,0.62,0.85];
    cloudSeeds.forEach((cx2,ci) => {{
      const cloudX = (cx2 * W + turn*S*0.4) % W;
      const cloudY = H * (0.08 + ci*0.04);
      const cw2 = S*(18+ci*6);
      // Main cloud puffs
      ctx.beginPath(); ctx.arc(cloudX,          cloudY, S*4, 0, Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.arc(cloudX + cw2*0.28,cloudY-S, S*5, 0, Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.arc(cloudX + cw2*0.55,cloudY, S*3.5, 0, Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.arc(cloudX + cw2*0.75,cloudY+S, S*3, 0, Math.PI*2); ctx.fill();
    }});
  }}

  // ── Sun / Moon ───────────────────────────────────────────────────
  const sunX = W * 0.80, sunY = H * 0.16;
  if (night) {{
    // Moon
    ctx.fillStyle = '#d8d8f2';
    ctx.beginPath(); ctx.arc(sunX, sunY, S*5, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = '#0f0830';
    ctx.beginPath(); ctx.arc(sunX - S*2, sunY - S*1.5, S*4, 0, Math.PI*2); ctx.fill();
    // Moon glow
    const mg = ctx.createRadialGradient(sunX,sunY,0,sunX,sunY,S*18);
    mg.addColorStop(0,'rgba(180,180,255,0.14)'); mg.addColorStop(1,'rgba(180,180,255,0)');
    ctx.fillStyle=mg;
    ctx.beginPath(); ctx.arc(sunX,sunY,S*18,0,Math.PI*2); ctx.fill();
  }} else {{
    // Sun glow
    const sg = ctx.createRadialGradient(sunX,sunY,0,sunX,sunY,S*22);
    sg.addColorStop(0,'rgba(255,230,100,0.30)'); sg.addColorStop(1,'rgba(255,180,0,0)');
    ctx.fillStyle=sg;
    ctx.beginPath(); ctx.arc(sunX,sunY,S*22,0,Math.PI*2); ctx.fill();
    // Sun disk
    ctx.fillStyle='#ffd600';
    ctx.beginPath(); ctx.arc(sunX,sunY,S*5,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='#fff176';
    ctx.beginPath(); ctx.arc(sunX,sunY,S*3.2,0,Math.PI*2); ctx.fill();
    // Sun rays
    ctx.strokeStyle='rgba(255,214,0,0.35)'; ctx.lineWidth=S;
    for (let ri=0;ri<8;ri++) {{
      const ra=ri*Math.PI/4;
      ctx.beginPath();
      ctx.moveTo(sunX+Math.cos(ra)*S*7, sunY+Math.sin(ra)*S*7);
      ctx.lineTo(sunX+Math.cos(ra)*S*12, sunY+Math.sin(ra)*S*12);
      ctx.stroke();
    }}
  }}

  // ── Sea / harbour ────────────────────────────────────────────────
  const groundY = H - S * 14;
  const seaGrad = ctx.createLinearGradient(0, groundY-S*8, 0, groundY);
  seaGrad.addColorStop(0, night ? '#0a2a4a' : '#1565c0');
  seaGrad.addColorStop(1, night ? '#071828' : '#0d47a1');
  ctx.fillStyle = seaGrad;
  ctx.fillRect(0, groundY - S*8, W, S*8);
  // Wave highlights
  const waveOff = (turn*2) % (S*8);
  ctx.fillStyle = night ? 'rgba(100,160,220,0.15)' : 'rgba(100,180,255,0.22)';
  for (let wx = -S*8; wx < W+S*8; wx += S*8) {{
    ctx.fillRect(wx + waveOff,       groundY - S*7, S*5, S);
    ctx.fillRect(wx + waveOff + S*4, groundY - S*5, S*3, S);
    ctx.fillRect(wx + waveOff + S*2, groundY - S*3, S*4, S);
  }}
  // Ship in harbour silhouette
  ctx.fillStyle = night ? '#1a0a00' : '#2a1400';
  const shipHX = W * 0.12;
  ctx.fillRect(shipHX,       groundY-S*5,  S*14, S*2);  // hull
  ctx.fillRect(shipHX+S*5,   groundY-S*10, S*2,  S*5);  // mast
  ctx.fillRect(shipHX+S*3,   groundY-S*9,  S*6,  S*3);  // sail

  // ── City wall / fortification ─────────────────────────────────────
  // Wall base
  ctx.fillStyle = night ? '#8a6a3a' : '#c8a96e';
  ctx.fillRect(0, groundY - S*3, W, S*3);
  // Wall top mortar line
  ctx.fillStyle = night ? '#6a4a1a' : '#a07840';
  ctx.fillRect(0, groundY - S*3, W, S);
  // Merlons (crenellations)
  for (let mx = S*2; mx < W; mx += S*12) {{
    ctx.fillStyle = night ? '#8a6a3a' : '#c8a96e';
    ctx.fillRect(mx, groundY - S*7, S*5, S*4);
    // Merlon top shading
    ctx.fillStyle = night ? '#6a4a1a' : '#a07840';
    ctx.fillRect(mx, groundY - S*7, S*5, S);
    // Arrow slit
    ctx.fillStyle = 'rgba(0,0,0,0.4)';
    ctx.fillRect(mx+S*2, groundY - S*6, S, S*2);
  }}
  // Wall shadow on ground
  ctx.fillStyle='rgba(0,0,0,0.25)';
  ctx.fillRect(0, groundY-S*1, W, S);

  // ── Ground / plaza ────────────────────────────────────────────────
  // Main plaza stone
  ctx.fillStyle = night ? '#1e140a' : '#3d2b1f';
  ctx.fillRect(0, groundY, W, H - groundY);
  // Cobblestone rows
  const stoneColA = night ? '#2a1e12' : '#4a3828';
  const stoneColB = night ? '#231910' : '#3e3020';
  for (let row = 0; row < 3; row++) {{
    const ry = groundY + row * S*3;
    for (let gx = (row%2)*S*3; gx < W; gx += S*6) {{
      ctx.fillStyle = stoneColA;
      ctx.fillRect(gx, ry, S*5, S*2);
      ctx.fillStyle = stoneColB;
      ctx.fillRect(gx, ry + S*2, S*5, S);
    }}
  }}
  // Dirt street / calle
  const streetY = groundY + S*9;
  ctx.fillStyle = night ? '#2a1810' : '#5c3d20';
  ctx.fillRect(0, streetY, W, S*5);
  // Street ruts
  ctx.fillStyle='rgba(0,0,0,0.18)';
  ctx.fillRect(0, streetY+S, W, S);
  ctx.fillRect(0, streetY+S*3, W, S);

  // ── Collect all buildings sorted L→R by chain ─────────────────────
  const chainOrder = ['grain','fish','meat','spirits','tobacco','cacao','textiles','indigo','quina','gold','iron','timber','brick','linen','wine','paper'];
  const bldgs = [];
  agents.forEach(ag => {{
    (ag.buildings||[]).forEach(b => {{
      const chain = (b.chain||'').toLowerCase();
      const chainKey = chainOrder.find(c => chain.includes(c)) || 'iron';
      bldgs.push({{...b, agentName: ag.name, agentGold: ag.gold, agentBankrupt: ag.bankrupt, chainKey, agentTrueCash: ag.true_cash_flow||0 }});
    }});
  }});
  bldgs.sort((a,b)=>chainOrder.indexOf(a.chainKey)-chainOrder.indexOf(b.chainKey));

  // Spread buildings across width with margin
  const bW = S*14, gap = S*3;
  const totalBW = bldgs.length * (bW + gap);
  let startX = Math.max(S*4, (W - totalBW) / 2);

  const legend = {{}};
  bldgs.forEach((b, i) => {{
    const x = startX + i*(bW + gap);
    const col = CHAIN_COLORS[b.chainKey] || '#888888';
    const workers = b.workers || 0;
    const maxW    = b.capacity || 22;
    const busyH   = Math.max(S*4, Math.round((workers / Math.max(1,maxW)) * S*28));
    const baseH   = S*8;
    const totalH  = busyH + baseH;
    const bY      = groundY - totalH;
    const bankrupt= b.agentBankrupt || false;
    const losing  = b.agentTrueCash < -1;

    // Shadow
    ctx.fillStyle = 'rgba(0,0,0,0.25)';
    ctx.fillRect(x+S*2, bY+S, bW, totalH);

    // Building body
    ctx.fillStyle = bankrupt ? '#444' : col;
    ctx.fillRect(x, bY, bW, totalH);

    // Shading (left face darker)
    ctx.fillStyle = 'rgba(0,0,0,0.3)';
    ctx.fillRect(x, bY, S*2, totalH);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.fillRect(x+S*2, bY, bW-S*4, S*2);

    // Roof detail by building type
    const bt = b.building_type || 'workshop';
    if (bt === 'farm') {{
      // A-frame roof
      ctx.fillStyle = bankrupt ? '#333' : '#5d4037';
      ctx.fillRect(x-S, bY-S*4, bW+S*2, S*4);
      ctx.fillStyle = bankrupt ? '#222' : '#4e342e';
      ctx.fillRect(x+S, bY-S*7, bW-S*2, S*3);
      ctx.fillRect(x+S*3, bY-S*9, bW-S*6, S*2);
    }} else if (bt === 'mill') {{
      // Round tower top
      ctx.fillStyle = bankrupt ? '#333' : '#546e7a';
      ctx.fillRect(x+S*2, bY-S*6, bW-S*4, S*6);
      // Wheel
      ctx.strokeStyle = bankrupt ? '#444' : '#90a4ae';
      ctx.lineWidth   = S;
      ctx.beginPath(); ctx.arc(x+bW, bY+S*10, S*8, 0, Math.PI*2); ctx.stroke();
    }} else if (bt === 'workshop') {{
      // Chimney
      ctx.fillStyle = bankrupt ? '#333' : '#37474f';
      ctx.fillRect(x+bW-S*5, bY-S*8, S*4, S*8);
      // Smoke when active
      if (workers > 0 && !bankrupt) {{
        ctx.fillStyle = 'rgba(200,200,200,0.5)';
        for (let si=0; si<3; si++) {{
          const sw = S*(2+si), sx2 = x+bW-S*3+(turn+si*3)%S*2;
          ctx.fillRect(sx2, bY-S*(9+si*3), sw, S*2);
        }}
      }}
    }} else {{
      // Bodega: wide flat roof
      ctx.fillStyle = bankrupt ? '#333' : '#4e342e';
      ctx.fillRect(x-S*2, bY-S*2, bW+S*4, S*3);
    }}

    // Windows with colonial arched style
    const winCol    = workers > 0 ? (night ? '#ffe57f' : '#fff9c4') : '#1a237e';
    const winShade  = workers > 0 ? 'rgba(255,230,100,0.25)' : 'rgba(0,0,0,0.3)';
    function drawWindow(wx2, wy2) {{
      // Frame (dark surround)
      ctx.fillStyle = 'rgba(0,0,0,0.35)';
      ctx.fillRect(wx2-1, wy2-1, S*3+2, S*5+2);
      // Window pane
      ctx.fillStyle = winCol;
      ctx.fillRect(wx2, wy2, S*3, S*4);
      // Arch top pixel
      ctx.fillRect(wx2+S, wy2-S, S, S);
      // Interior shading
      ctx.fillStyle = winShade;
      ctx.fillRect(wx2+S*2, wy2, S, S*4);
      // Candlelight glow at night
      if (night && workers > 0) {{
        const wg = ctx.createRadialGradient(wx2+S,wy2+S*2,0,wx2+S,wy2+S*2,S*5);
        wg.addColorStop(0,'rgba(255,200,80,0.22)'); wg.addColorStop(1,'rgba(255,200,80,0)');
        ctx.fillStyle=wg;
        ctx.fillRect(wx2-S*4, wy2-S*4, S*12, S*12);
      }}
    }}
    for (let wi = 0; wi < 2; wi++) {{
      drawWindow(x+S*2+wi*S*5, bY+S*3);
    }}
    if (busyH > S*10) {{
      for (let wi = 0; wi < 2; wi++) {{
        drawWindow(x+S*2+wi*S*5, bY+S*10);
      }}
    }}

    // Balcony rail (colonial detail) on taller buildings
    if (busyH > S*12 && bt !== 'farm') {{
      ctx.fillStyle = bankrupt ? '#333' : '#5d4037';
      ctx.fillRect(x-S, bY+S*8, bW+S*2, S);       // balcony floor
      // Balusters
      ctx.fillStyle = bankrupt ? '#2a2a2a' : '#795548';
      for (let bi2=0; bi2<4; bi2++) {{
        ctx.fillRect(x + bi2*S*3, bY+S*5, S, S*3);
      }}
    }}

    // Door (arched colonial doorway)
    ctx.fillStyle = '#1a0a00';
    ctx.fillRect(x+S*4,   groundY-S*7, S*5, S*7);
    ctx.fillRect(x+S*5,   groundY-S*8, S*3, S);    // door arch top
    ctx.fillStyle = '#2a1000';
    ctx.fillRect(x+S*4+1, groundY-S*7, S*2, S*5);  // door panel split

    // Worker occupancy bar
    ctx.fillStyle = 'rgba(0,0,0,0.5)';
    ctx.fillRect(x, groundY-S*3, bW, S*2);
    ctx.fillStyle = workers>0 ? '#69f0ae' : '#444';
    const barW = Math.round(bW * workers / Math.max(1,maxW));
    ctx.fillRect(x, groundY-S*3, barW, S*2);

    // Status indicator
    if (bankrupt) {{
      ctx.fillStyle = '#ff1744';
      ctx.font = `${{S*6}}px monospace`;
      ctx.fillText('✕', x+S*4, bY+S*6);
    }} else if (losing) {{
      ctx.fillStyle = '#ff6d00';
      ctx.font = `${{S*5}}px monospace`;
      ctx.fillText('↓', x+S*5, bY+S*6);
    }} else if (workers > 0) {{
      // Smoke/activity dot
      ctx.fillStyle = '#69f0ae';
      ctx.fillRect(x+bW-S*3, bY+S*2, S*2, S*2);
    }}

    // Building name (tiny)
    ctx.fillStyle = '#ffe082';
    ctx.font = `bold ${{S*3}}px monospace`;
    const shortName = (b.agentName||'').split(' ').slice(-1)[0].substring(0,8);
    ctx.fillText(shortName, x+S, groundY+S*3);

    legend[b.chainKey] = col;
  }});

  // ── Walking people sprites (pixel-art characters) ─────────────────
  const employed   = (town.labour_pool||0) - (town.available_workers||0);
  const unemployed = town.available_workers || 0;
  const baseStreetY = groundY + S*9;  // top of street zone

  // Draws a tiny pixel-art person at (px, py=feet level)
  function drawPerson(px2, py2, bodyCol, hatCol, mood) {{
    const legPhase = Math.floor(turn * 0.5 + px2 * 0.05) % 2;  // walking animation
    // Legs
    ctx.fillStyle = '#2a1800';
    if (mood === 'walk') {{
      ctx.fillRect(px2,       py2-S*3, S, S*3);  // left leg
      ctx.fillRect(px2+S,     py2-S*(3-legPhase), S, S*(3-legPhase));  // right leg (step)
    }} else {{
      ctx.fillRect(px2,       py2-S*3, S, S*3);
      ctx.fillRect(px2+S,     py2-S*3, S, S*3);
    }}
    // Body / coat
    ctx.fillStyle = bodyCol;
    ctx.fillRect(px2-S, py2-S*7, S*3+S, S*4);
    // Arms
    ctx.fillStyle = bodyCol;
    if (mood === 'walk') {{
      ctx.fillRect(px2-S*2,   py2-S*6+legPhase*S, S, S*2);  // left arm swings
      ctx.fillRect(px2+S*2+S, py2-S*7+legPhase*S, S, S*2);  // right arm
    }} else {{
      ctx.fillRect(px2-S*2,   py2-S*7, S, S*2);
      ctx.fillRect(px2+S*2+S, py2-S*7, S, S*2);
    }}
    // Head
    ctx.fillStyle = '#d4a46a';  // skin tone
    ctx.fillRect(px2, py2-S*9, S*2, S*2);
    // Hat / mood indicator
    ctx.fillStyle = hatCol;
    ctx.fillRect(px2-S, py2-S*10, S*4, S);  // brim
    ctx.fillRect(px2,   py2-S*11, S*2, S);  // crown
    // Angry '!' or happy dot
    if (mood === 'angry') {{
      ctx.fillStyle = '#ff1744';
      ctx.fillRect(px2+S*3, py2-S*10, S, S*2);
      ctx.fillRect(px2+S*3, py2-S*7,  S, S);
    }} else if (mood === 'walk' && employed > 0) {{
      ctx.fillStyle = '#69f0ae';
      ctx.fillRect(px2+S*3, py2-S*10, S, S);
    }}
  }}

  // Empleados — walk toward the buildings
  const nWorkers = Math.min(14, Math.round(employed / Math.max(1,(town.labour_pool||1)) * 14));
  const COATS = ['#1565c0','#2e7d32','#6a1b9a','#e65100','#37474f','#880e4f'];
  for (let pi = 0; pi < nWorkers; pi++) {{
    const spx = ((pi * 89 + turn * 7) % (W - S*12)) + S*6;
    const spy = baseStreetY + S*2 + (pi%2)*S*2;  // two depth rows
    drawPerson(spx, spy, COATS[pi%COATS.length], '#5d4037', 'walk');
  }}

  // Desempleados — idle / loitering
  const nIdle = Math.min(8, Math.round(unemployed / Math.max(1,(town.labour_pool||1)) * 12));
  for (let pi = 0; pi < nIdle; pi++) {{
    const spx = ((pi * 113 + turn * 2) % (W - S*12)) + S*6;
    const spy = baseStreetY + S*3 + (pi%2)*S*2;
    drawPerson(spx, spy, '#5d4037', '#263238', 'angry');
  }}

  // ── HUD overlay ──────────────────────────────────────────────────
  ctx.fillStyle = 'rgba(10,5,20,0.72)';
  ctx.fillRect(0, 0, S*54, S*14);
  ctx.fillStyle = '#ffd600';
  ctx.font = `bold ${{S*4}}px monospace`;
  ctx.fillText('CARTAGENA DE INDIAS  · Anno Domini', S*2, S*6);
  ctx.fillStyle = '#ffe082';
  ctx.font = `${{S*3}}px monospace`;
  ctx.fillText(`T${{turn}}  ·  Pob: ${{(town.population||0).toLocaleString()}}  ·  Satisf: ${{Math.round((town.happiness||0)*100)}}%  ·  Empleo: ${{Math.round(employed/Math.max(1,town.labour_pool||1)*100)}}%`, S*2, S*12);

  // ── Legend bar ───────────────────────────────────────────────────
  const legEl = document.getElementById('cityLegend');
  legEl.innerHTML = Object.entries(legend).map(([k,c]) =>
    `<span style="display:inline-flex;align-items:center;gap:4px;font-size:.65rem;color:#ccc;font-family:monospace">
      <span style="display:inline-block;width:10px;height:10px;background:${{c}};image-rendering:pixelated"></span>
      ${{k}}
    </span>`
  ).join('');
}}

// ── Facciones tab ────────────────────────────────────────────────────
function updateFacciones(tl) {{
  const town   = tl.town   || {{}};
  const agents = tl.agents || [];
  const sh = town.strata_happiness || {{}};
  const sd = town.strata_demand    || {{}};
  const sf = town.strata_filled    || {{}};

  // Classify agents → faction gold pools + land fields
  // NOTE: ag.land is correctly exposed by Casa.snapshot() (sum of Farm.land fields).
  //       ag.worker_cap comes from max(b._capacity_top for b in buildings).
  const fg    = {{hacendados:0, industriales:0, comerciantes:0}};
  let   hackTotalLand = 0;    // total farm fields owned by hacendados
  let   hackTotalGold = 0;    // gold held by hacendado agents
  agents.forEach(ag => {{
    const f = (ag.land||0)>0 ? 'hacendados' : ((ag.worker_cap||0)>0 ? 'industriales' : 'comerciantes');
    fg[f] += ag.gold || 0;
    if (f === 'hacendados') {{
      hackTotalLand += (ag.land || 0);
      hackTotalGold += (ag.gold || 0);
    }}
  }});
  const tot = Math.max(1, fg.hacendados + fg.industriales + fg.comerciantes);
  const fp  = {{hacendados: fg.hacendados/tot*100, industriales: fg.industriales/tot*100, comerciantes: fg.comerciantes/tot*100}};

  // Apoyo político
  // Hacendados: blend wealth-share (40%) + land productivity signal (60%).
  // Land bonus: 2 pts per farm field, capped at 60. Rewards land investment even
  // when cash is low due to reinvestment, and creates clear policy lever (export
  // demand for their goods → they can buy more fields → apoyo rises).
  const hackWealthAp = Math.round(fp.hacendados * 17);
  const hackLandBonus = Math.min(60, hackTotalLand * 2);
  const hackAp = Math.min(90, Math.max(5, Math.round(hackWealthAp * 0.4 + hackLandBonus * 0.6)));
  const indAp  = Math.min(85, Math.max(15, Math.round(fp.industriales * 1.5)));
  const comAp  = Math.min(90, Math.max(40, Math.round(fp.comerciantes * 1.5 - 2)));

  // Labour calma
  const pool  = town.labour_pool       || 0;
  const avail = town.available_workers || pool;
  const emp   = pool - avail;
  const ur    = pool > 0 ? avail / pool : 0;
  const trabT   = Math.min(95, Math.max(20, Math.round(ur * 80 + 10)));
  const trabCalma = 100 - trabT;
  const escCalma  = 100 - Math.min(90, trabT + 17);

  // Helpers
  function aC(s) {{ return s<25?'#c0392b':(s<50?'#c9922a':'#27ae60'); }}
  function aSt(s) {{ return s<25?'⚠ Crisis':(s<50?'~ Inestable':(s<70?'◆ Moderado':'✓ Estable')); }}
  function cz(c)  {{ return c>=80?'Estable':(c>=60?'Moderado':(c>=40?'Inquietud':(c>=25?'Resistencia':(c>=10?'Crisis':'Revuelta')))); }}
  function gf(g)  {{ return (Math.round(g)).toLocaleString() + ' PoE'; }}

  const GOOD_ES = {{grain:'Grano',fresh_fish:'Pescado fresco',salted_fish:'Pescado salado',bread:'Pan',clothing:'Ropa',flour:'Harina',cured_meat:'Carne curada',sausages:'Embutidos',smoked_fish:'Pescado ahumado',rum:'Ron',chocolate:'Chocolate',cigars:'Cigarros',fine_linen:'Lino fino',wine_cask:'Vino'}};

  function goodBars(stratum, n=4) {{
    const dm = sd[stratum]||{{}};
    const fm = sf[stratum]||{{}};
    const rates = [];
    for (const g of Object.keys(dm)) {{
      const d = dm[g]||0;
      if (d>0) rates.push([GOOD_ES[g]||g, Math.round((fm[g]||0)/d*100)]);
    }}
    rates.sort((a,b)=>a[1]-b[1]);
    return rates.slice(0,n).map(([nm,pct])=>{{
      const c = pct<40?'#c0392b':(pct<75?'#c9922a':'#27ae60');
      return `<div class="gb-row"><div class="gb-label"><span>${{nm}}</span><span style="color:${{c}}">${{pct}}%</span></div><div class="gb-track"><div style="width:${{Math.min(pct,100)}}%;height:100%;background:${{c}}"></div></div></div>`;
    }}).join('') || '<div style="font-size:.68rem;color:#7a5c44;font-style:italic">Sin datos este turno.</div>';
  }}

  function vozText(stratum, happy) {{
    const dm = sd[stratum]||{{}};
    const fm = sf[stratum]||{{}};
    const worst = Object.keys(dm).filter(g=>dm[g]>0)
      .map(g=>[GOOD_ES[g]||g, Math.round((fm[g]||0)/dm[g]*100)])
      .sort((a,b)=>a[1]-b[1]).slice(0,2);
    if (!worst.length) return 'Sin carencias graves registradas.';
    const bs = worst.map(([n,p])=>`${{n}} (${{p}}%)`).join(' y ');
    return happy<40 ? `⚠ CRISIS — Exigen de inmediato: ${{bs}}.`
         : happy<60 ? `Petición urgente: ${{bs}}.`
         : `Solicitan mayor disponibilidad de ${{bs}}.`;
  }}

  // ── Build faction cards ───────────────────────────────────────────
  function facCard(icon, title, apoyo, gold, pct, diag, bg, portrait) {{
    const c = aC(apoyo);
    return `<div class="fac-card" style="background:${{bg}}">
      <div style="display:flex;align-items:center;margin-bottom:.35rem">
        ${{portrait||''}}
        <div class="fac-title" style="margin-bottom:0">${{icon}} ${{title}}</div>
      </div>
      <div style="font-size:.67rem;color:#7a5c44;font-style:italic">Apoyo político</div>
      <div style="display:flex;align-items:center;gap:.3rem">
        <div class="fac-bar-wrap"><div style="width:${{apoyo}}%;height:100%;background:${{c}}"></div></div>
        <span style="font-family:Cinzel,serif;font-size:.76rem;font-weight:700;color:${{c}}">${{apoyo}}/100</span>
      </div>
      <div style="font-size:.63rem;color:${{c}};font-style:italic;margin-bottom:.35rem">${{aSt(apoyo)}}</div>
      <div class="fac-row"><span>Riqueza</span><span style="color:${{c}};font-family:Cinzel,serif">${{gf(gold)}}</span></div>
      <div class="fac-row" style="border-bottom:1px solid rgba(158,122,74,.2);padding-bottom:.18rem">
        <span>Participación</span><span style="color:${{c}};font-family:Cinzel,serif">${{pct.toFixed(1)}}%</span>
      </div>
      <div class="fac-diag" style="border-left-color:${{c}}">${{diag}}</div>
    </div>`;
  }}

  // ── Pixel art portrait SVGs ──────────────────────────────────────
  function portrait(mood, hatColor, hatStyle) {{
    // mood: 'happy' | 'neutral' | 'angry' | 'crisis'
    const face  = mood==='happy'?'#f9c74f':(mood==='crisis'?'#c0392b':'#e8b84b');
    const mouth = mood==='happy' ? '<rect x="5" y="11" width="6" height="1" fill="#5c3d2e"/><rect x="4" y="10" width="1" height="1" fill="#5c3d2e"/><rect x="11" y="10" width="1" height="1" fill="#5c3d2e"/>'
                : mood==='angry' ? '<rect x="4" y="11" width="8" height="1" fill="#5c3d2e"/><rect x="4" y="10" width="2" height="1" fill="#5c3d2e"/><rect x="10" y="10" width="2" height="1" fill="#5c3d2e"/>'
                : mood==='crisis'? '<rect x="5" y="12" width="6" height="1" fill="#5c3d2e"/><rect x="4" y="11" width="1" height="2" fill="#5c3d2e"/><rect x="11" y="11" width="1" height="2" fill="#5c3d2e"/>'
                :                  '<rect x="5" y="11" width="6" height="1" fill="#5c3d2e"/>';
    const brows = mood==='angry'||mood==='crisis'
      ? '<rect x="4" y="5" width="3" height="1" fill="#5c3d2e" transform="rotate(10 5 5)"/><rect x="9" y="5" width="3" height="1" fill="#5c3d2e" transform="rotate(-10 11 5)"/>'
      : '<rect x="4" y="5" width="3" height="1" fill="#5c3d2e"/><rect x="9" y="5" width="3" height="1" fill="#5c3d2e"/>';
    const sweat = mood==='crisis' ? '<rect x="13" y="4" width="1" height="2" fill="#4fc3f7"/>' : '';
    const hat   = hatStyle==='wide'
      ? `<rect x="1" y="1" width="14" height="2" fill="${{hatColor}}"/><rect x="3" y="0" width="10" height="1" fill="${{hatColor}}"/><rect x="2" y="3" width="12" height="1" fill="#5c3d2e"/>`
      : `<rect x="4" y="1" width="8" height="3" fill="${{hatColor}}"/><rect x="2" y="4" width="12" height="1" fill="${{hatColor}}"/><rect x="3" y="0" width="10" height="1" fill="${{hatColor}}"/>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" style="width:32px;height:32px;image-rendering:pixelated;margin-right:6px;flex-shrink:0">
      ${{hat}}
      <rect x="4" y="4" width="8" height="10" fill="${{face}}"/>
      <rect x="3" y="5" width="1" height="8" fill="${{face}}"/>
      <rect x="12" y="5" width="1" height="8" fill="${{face}}"/>
      ${{brows}}
      <rect x="5" y="7" width="2" height="2" fill="#5c3d2e"/>
      <rect x="9" y="7" width="2" height="2" fill="#5c3d2e"/>
      <rect x="6" y="7" width="1" height="1" fill="#fff9c4"/>
      <rect x="10" y="7" width="1" height="1" fill="#fff9c4"/>
      ${{mouth}}
      ${{sweat}}
      <rect x="5" y="14" width="6" height="2" fill="#c8a96e"/>
    </svg>`;
  }}

  function moodFor(apoyo) {{
    return apoyo>=70?'happy':(apoyo>=50?'neutral':(apoyo>=25?'angry':'crisis'));
  }}

  const hackPortrait = portrait(moodFor(hackAp), '#5d4037', 'wide');
  const indPortrait  = portrait(moodFor(indAp),  '#1a237e', 'tall');
  const comPortrait  = portrait(moodFor(comAp),  '#1b5e20', 'wide');

  const hackDiag = hackAp<25
    ? 'Marginados estructuralmente. Sin diversificación ni subsidio, riesgo de traición permanente.'
    : 'Dependientes del algodón. Requieren diversificación de cultivos para consolidar posición.';
  const indDiag  = 'Talleres con capacidad limitada por escasez de capital e insumos. Talleres pequeños sufren deflación.';
  const comDiag  = 'Prosperan con importaciones baratas. Resistirán toda política que corrija precios locales.';

  document.getElementById('faccionCards').innerHTML =
    facCard('🌾','Hacendados',   hackAp, fg.hacendados,   fp.hacendados,   hackDiag, 'rgba(139,26,26,.03)',  hackPortrait) +
    facCard('⚙','Industriales', indAp,  fg.industriales,  fp.industriales,  indDiag, 'rgba(201,146,42,.03)', indPortrait)  +
    facCard('⚓','Comerciantes', comAp,  fg.comerciantes,  fp.comerciantes,  comDiag, 'rgba(39,174,96,.03)',  comPortrait);

  // ── Build labour cards ────────────────────────────────────────────
  function laborCard(icon, title, calma, rows, diag, bg) {{
    const c = aC(calma);
    return `<div class="fac-card" style="background:${{bg}}">
      <div class="fac-title">${{icon}} ${{title}}</div>
      <div style="display:flex;align-items:center;gap:.3rem">
        <div class="fac-bar-wrap"><div style="width:${{calma}}%;height:100%;background:linear-gradient(90deg,#c0392b 0%,#c9922a 40%,#27ae60 75%)"></div></div>
        <span style="font-family:Cinzel,serif;font-size:.76rem;font-weight:700;color:${{c}}">${{calma}}/100 — ${{cz(calma)}}</span>
      </div>
      <div style="display:flex;justify-content:space-between;font-size:.6rem;color:#7a5c44;margin:.05rem 0 .35rem">
        <span>Revuelta</span><span>Resistencia</span><span>Inquietud</span><span>Moderado</span><span>Estable</span>
      </div>
      ${{rows}}
      <div class="fac-diag" style="border-left-color:${{c}}">${{diag}}</div>
    </div>`;
  }}

  const poorHap  = Math.round((sh.poor||0.5)*100);
  const trabRows = `<div class="fac-row"><span>Felicidad (pobres)</span><span style="color:${{aC(poorHap)}};font-family:Cinzel,serif">${{poorHap}}%</span></div>
    <div class="fac-row"><span>Desempleados</span><span style="color:#c0392b;font-family:Cinzel,serif">${{avail.toLocaleString()}} (${{(ur*100).toFixed(0)}}%)</span></div>
    <div class="fac-row"><span>Empleados</span><span style="font-family:Cinzel,serif">${{emp.toLocaleString()}}</span></div>`;
  const trabDiag = `Desempleo estructural ${{(ur*100).toFixed(0)}}%. ${{avail.toLocaleString()}} personas sin acceso al mercado formal. Sin obras públicas ni nuevos cultivos la tensión escalará.`;

  const escRows  = `<div class="fac-row"><span>Calma relativa</span><span style="color:${{aC(escCalma)}};font-family:Cinzel,serif">${{escCalma}}/100</span></div>
    <div class="fac-row"><span>Empleados directos</span><span style="color:#c0392b;font-family:Cinzel,serif">${{emp.toLocaleString()}}</span></div>`;
  const escDiag  = `${{emp.toLocaleString()}} personas bajo condición de servidumbre. Si tensión supera 65 por 3 turnos — formación de Palenque inminente.`;

  document.getElementById('laborCards').innerHTML =
    laborCard('✊','Población Trabajadora', trabCalma, trabRows, trabDiag, '') +
    laborCard('⛓','Esclavos — Fuerza Cautiva', escCalma, escRows, escDiag, 'rgba(139,26,26,.04)');

  // ── Build canasta cards ───────────────────────────────────────────
  function canastaCard(icon, title, stratum, happy, lbl) {{
    const c = aC(happy);
    return `<div class="fac-card">
      <div class="fac-title">${{icon}} ${{title}} <span style="color:${{c}};font-family:Cinzel,serif">${{happy}}%</span></div>
      <div style="font-size:.62rem;color:#7a5c44;font-style:italic;margin-bottom:.38rem">${{lbl}}</div>
      ${{goodBars(stratum)}}
      <div class="voz-text" style="color:${{c}};border-left-color:${{c}}">${{vozText(stratum, happy)}}</div>
    </div>`;
  }}

  document.getElementById('canastCards').innerHTML =
    canastaCard('👷','Estrato Pobre',  'poor',   poorHap,                             'Peones, pescadores, artesanos sin tierra') +
    canastaCard('🏭','Estrato Medio',  'middle', Math.round((sh.middle||0.7)*100),    'Maestros, capataces, pequeños comerciantes') +
    canastaCard('💰','Estrato Alto',   'high',   Math.round((sh.high||0.8)*100),      'Encomenderos, agentes, oficiales de la Corona');

  // ── Faction threat messages ────────────────────────────────────────
  checkFactionThreats(tl.turn || 0, hackAp, indAp, comAp, trabCalma, escCalma);
}}

// ── Chart tab switching ───────────────────────────────────────────────
function showChartTab(panelId, btn) {{
  document.querySelectorAll('.chart-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.ctab').forEach(b => b.classList.remove('active'));
  document.getElementById(panelId).classList.add('active');
  btn.classList.add('active');
  // Resize all charts in newly visible tab
  setTimeout(() => {{
    Object.values(charts).forEach(c => {{ if (c && c.resize) c.resize(); }});
  }}, 50);
}}

// ── Accordion ─────────────────────────────────────────────────────────
function toggleAcc(bodyId, toggleEl) {{
  const body = document.getElementById(bodyId);
  const arrow = toggleEl.querySelector('span');
  if (body.classList.contains('open')) {{
    body.classList.remove('open');
    if (arrow) arrow.textContent = '▸';
  }} else {{
    body.classList.add('open');
    if (arrow) arrow.textContent = '▾';
  }}
}}

// ── Apply directives ──────────────────────────────────────────────────
async function applyDirectives() {{
  const caps = {{
    guards:     parseFloat(document.getElementById('capGuards').value),
    patrols:    parseFloat(document.getElementById('capPatrols').value),
    sanitation: parseFloat(document.getElementById('capSanit').value),
    housing:    parseFloat(document.getElementById('capHousing').value),
    escolta:    parseFloat(document.getElementById('capEscolta').value),
  }};
  const tax = parseFloat(document.getElementById('taxRate').value) / 100;
  const tariffs = {{}};
  Object.keys(FOB_PRICES).forEach(g => {{
    const el = document.getElementById('tar_' + g);
    if (el && parseFloat(el.value) > 0) tariffs[g] = parseFloat(el.value) / 100;
  }});
  // F1.1 — collect per-product alcabala overrides
  const alcabalaRates = {{}};
  Object.keys(ALCABALA_DEFAULTS).forEach(g => {{
    const el = document.getElementById('alc_' + g);
    if (el) alcabalaRates[g] = parseFloat(el.value) / 100;
  }});
  const payload = {{
    spending_caps:    caps,
    tax_rate_override: tax,
    import_tariffs:   tariffs,
    alcabala_rates:   alcabalaRates,
  }};
  try {{
    const res = await fetch('/directives', {{
      method:'POST', headers:{{'Content-Type':'application/json'}},
      body: JSON.stringify(payload),
    }});
    const d = await res.json();
    const st = document.getElementById('applyStatus');
    st.style.color = d.ok||d.status==='applied' ? '#27ae60' : '#c0392b';
    st.textContent  = d.ok||d.status==='applied'
      ? '✓ Directivas aplicadas para el próximo turno'
      : ('Error: ' + (d.error||'?'));
  }} catch(e) {{
    document.getElementById('applyStatus').textContent = 'Error de conexión';
  }}
}}

// ── Governor import ───────────────────────────────────────────────────
async function doImport(good, qty) {{
  try {{
    const res = await fetch('/import', {{
      method:'POST', headers:{{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, quantity: parseInt(qty)||100}}),
    }});
    const d = await res.json();
    const st = document.getElementById('applyStatus');
    if (d.ok) {{
      st.style.color = '#27ae60';
      const name = GOOD_NAMES[good] || good;
      st.textContent = `✓ ${{d.quantity}} u. de ${{name}} compradas por ${{d.cost.toFixed(1)}} PoE. `
                     + `Tesoro restante: ${{d.treasury_remaining.toFixed(0)}} PoE`;
      document.getElementById('sTreasury').textContent = d.treasury_remaining.toFixed(0) + ' PoE';
    }} else {{
      st.style.color = '#c0392b';
      st.textContent = '✗ ' + (d.error || 'Error desconocido');
    }}
  }} catch(e) {{
    document.getElementById('applyStatus').textContent = 'Error de conexión';
  }}
}}

// ── Manual log save ────────────────────────────────────────────────────
async function saveRunLog() {{
  try {{
    const res = await fetch('/end_run', {{method:'POST'}});
    const d   = await res.json();
    const msg = document.getElementById('turnMsg');
    msg.textContent = d.ok ? '✓ Log guardado' : ('Error: ' + (d.error||'?'));
    setTimeout(() => {{ msg.textContent = ''; }}, 3000);
  }} catch(e) {{
    document.getElementById('turnMsg').textContent = 'Error guardando log';
  }}
}}

// ── Next turn ─────────────────────────────────────────────────────────
async function nextTurn() {{
  const btn = document.getElementById('nextTurnBtn');
  const msg = document.getElementById('turnMsg');
  btn.disabled = true;
  msg.textContent = 'Procesando…';
  try {{
    const res = await fetch('/turn', {{method:'POST'}});
    if (res.status === 409) {{ msg.textContent = (await res.json()).error || 'La partida terminó'; return; }}
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const d = await res.json();
    const tl = d.turn_log;
    try {{ pushTurn(tl); }}          catch(e) {{ throw new Error('pushTurn: '      + e.message); }}
    try {{ updateTopBar(tl); }}      catch(e) {{ throw new Error('updateTopBar: '  + e.message); }}
    try {{ showEvents(tl.events||[]); }} catch(e) {{ throw new Error('showEvents: ' + e.message); }}
    try {{ updateMarket(tl); }}      catch(e) {{ throw new Error('updateMarket: '  + e.message); }}
    try {{ updateDemandTable(tl); }} catch(e) {{ throw new Error('updateDemand: '  + e.message); }}
    try {{ updateProductionDemandTable(tl); }} catch(e) {{ throw new Error('updateProdDemand: ' + e.message); }}
    try {{ updateProductionTable(tl); }} catch(e) {{ throw new Error('updateProd: ' + e.message); }}
    try {{ updateTransitTables(tl); }} catch(e) {{ throw new Error('updateImports: ' + e.message); }}
    try {{ updateFacciones(tl); }}    catch(e) {{ throw new Error('updateFacciones: ' + e.message); }}
    try {{ drawTileMap(tl); }}         catch(e) {{ console.warn('drawTileMap: ' + e.message); }}
    // Phase B.3 — update player panel (async, non-blocking)
    updatePlayerPanel().catch(e => console.warn('playerPanel:', e.message));
    // F3.1 — update Caribbean fleet overlay from turn_log.fleets (no extra fetch needed)
    try {{
      if (tl.fleets !== undefined) {{
        if (_fleetData === null) _fleetData = {{}};
        _fleetData.fleets = tl.fleets;
        // Re-fetch port fracs on first call only
        if (!_fleetData.ports) {{ _refreshFleets(); }} else {{ _drawFleetCanvas(); }}
      }}
    }} catch(e) {{ console.warn('fleetOverlay: ' + e.message); }}
    msg.textContent = '';
  }} catch(e) {{
    msg.textContent = 'Error: ' + e.message;
  }} finally {{
    btn.disabled = false;
  }}
}}

// ── Load full history on start
let _slidersInited = false;

async function loadHistory() {{
  try {{
    const res = await fetch('/log');
    if (!res.ok) {{ initCharts(); return; }}
    const history = await res.json();
    initCharts();
    if (!history.length) {{ updatePlayerPanel().catch(e => console.warn('playerPanel:', e.message)); return; }}
    history.forEach(tl => pushTurn(tl));
    const last = history[history.length - 1];
    updateTopBar(last);
    showEvents(last.events || []);
    updateMarket(last);
    updateDemandTable(last);
    updateProductionDemandTable(last);
    updateProductionTable(last);
    updateTransitTables(last);
    updateFacciones(last);
    drawTileMap(last);
    // Phase B.3 — player panel on initial load
    updatePlayerPanel().catch(e => console.warn('playerPanel:', e.message));
    if (!_slidersInited) {{
      const gov = last.governor || {{}};
      _setSlider('capGuards',  gov.guards_spend       || 30);
      _setSlider('capPatrols', gov.patrols_spend      || 40);
      _setSlider('capSanit',   gov.sanitation_spend   || 20);
      _setSlider('capHousing', gov.housing_spend      || 35);
      _setSlider('capEscolta', gov.escolta_real_spend || 15);
      _setSlider('taxRate',    (gov.tax_rate||0.04)*100);
      _slidersInited = true;
    }}
  }} catch(e) {{
    console.error('loadHistory error:', e);
    initCharts();
  }}
}}

document.addEventListener('DOMContentLoaded', function() {{
  loadHistory();
  _loadMap();       // F2.1 — fetch tile map data for the 2D renderer
  _loadTileset();   // F2.1b — load pixel art tileset for drawImage rendering
}});

// ── F3.1 Caribbean Fleet Overlay ─────────────────────────────────────────────
// Draws fleet sprites and port markers onto #fleetCanvas using lat/lon → canvas
// fractions returned by /api/fleets.

let _fleetData = null;   // last fetched {{fleets:[], ports:{{}}}}

async function _refreshFleets() {{
  try {{
    const r = await fetch('/api/fleets');
    if (!r.ok) return;
    _fleetData = await r.json();
    _drawFleetCanvas();
  }} catch(e) {{ /* silent — endpoint may not be ready */ }}
}}

function _drawFleetCanvas() {{
  const cnv = document.getElementById('fleetCanvas');
  if (!cnv) return;
  const panel = document.getElementById('panelMapa');
  if (!panel) return;

  const W = panel.clientWidth  || 640;
  const H = panel.clientHeight || 360;
  cnv.width  = W;
  cnv.height = H;
  const ctx = cnv.getContext('2d');
  ctx.imageSmoothingEnabled = false;

  // Canvas is transparent — the /caribbean_map image behind it provides
  // the ocean, land, and geography. We only draw live fleet overlays here.
  ctx.clearRect(0, 0, W, H);

  // ── 4. Pirate danger zone fog ─────────────────────────────────────────────
  const DANGER_ZONES = [
    {{lon:-82.2, lat: 9.2, r:0.072, name:'Bocas del Toro'}},
    {{lon:-80.0, lat:25.0, r:0.085, name:'Corriente del Golfo'}},
    {{lon:-84.5, lat:20.0, r:0.060, name:'Canal de Yucatán'}},
  ];
  DANGER_ZONES.forEach(z => {{
    const zx = (z.lon + 98)/40 * W;
    const zy = (27 - z.lat)/21 * H;
    const zr = z.r * Math.min(W, H);
    const dg = ctx.createRadialGradient(zx, zy, 0, zx, zy, zr);
    dg.addColorStop(0, 'rgba(200,30,30,0.25)');
    dg.addColorStop(1, 'rgba(200,30,30,0.00)');
    ctx.fillStyle = dg;
    ctx.beginPath(); ctx.arc(zx, zy, zr, 0, Math.PI*2); ctx.fill();
    // tiny skull label — white halo for readability on parchment
    ctx.font = 'bold 8px monospace';
    ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 2.5;
    ctx.strokeText('☠ ' + z.name, zx - 18, zy - zr*0.55);
    ctx.fillStyle = 'rgba(180,30,30,0.85)';
    ctx.fillText('☠ ' + z.name, zx - 18, zy - zr*0.55);
  }});

  // ── 5. Active fleet route lines ────────────────────────────────────────────
  if (!_fleetData) {{ _refreshFleets(); return; }}
  const {{fleets, ports}} = _fleetData;

  if (fleets && ports) {{
    fleets.forEach(f => {{
      const op = ports[f.origin], dp = ports[f.destination];
      if (!op || !dp) return;
      ctx.beginPath();
      ctx.moveTo(op[0]*W, op[1]*H);
      ctx.lineTo(dp[0]*W, dp[1]*H);
      ctx.strokeStyle = 'rgba(0,80,180,0.55)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([6, 4]);
      ctx.stroke();
      ctx.setLineDash([]);
    }});
  }}

  // ── 6. Port markers ───────────────────────────────────────────────────────
  // The /caribbean_map background already draws city names and dots.
  // We draw only a small anchor ring so ships have a visible target to dock at,
  // without duplicating the labels that the background map already provides.
  if (ports) {{
    Object.entries(ports).forEach(([name, [xf, yf]]) => {{
      const px = xf * W, py = yf * H;
      const isMain = (name === 'cartagena');
      const r = isMain ? 7 : 5;
      // Outer halo ring (semi-transparent, so it doesn't fight the background dot)
      ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI*2);
      ctx.strokeStyle = isMain ? 'rgba(180,30,30,0.70)' : 'rgba(80,50,10,0.55)';
      ctx.lineWidth   = isMain ? 1.8 : 1.2;
      ctx.stroke();
      // Inner anchor dot
      ctx.beginPath(); ctx.arc(px, py, isMain ? 3 : 2, 0, Math.PI*2);
      ctx.fillStyle = isMain ? 'rgba(180,30,30,0.85)' : 'rgba(80,50,10,0.70)';
      ctx.fill();
    }});
  }}

  // ── 7. Fleet sprites (pixel-art galleons) ─────────────────────────────────
  const STATE_COL = {{sailing:'#00e5ff', attacked:'#ff4444', in_port:'#aaaaaa'}};
  const S = Math.max(1, Math.round(W/320));  // pixel unit — smaller ships, truer to map scale

  if (fleets) {{
    fleets.forEach(f => {{
      const xf = (f.lon + 98) / 40;
      const yf = (27 - f.lat) / 21;
      const px = xf * W, py = yf * H;
      const col = STATE_COL[f.state] || '#00e5ff';

      // Attacked glow
      if (f.state === 'attacked') {{
        const ag = ctx.createRadialGradient(px,py,0,px,py,S*10);
        ag.addColorStop(0,'rgba(255,60,60,0.55)');
        ag.addColorStop(1,'rgba(255,60,60,0.00)');
        ctx.fillStyle=ag;
        ctx.beginPath(); ctx.arc(px,py,S*10,0,Math.PI*2); ctx.fill();
      }}

      // Rotate toward destination
      ctx.save();
      if (ports && f.destination) {{
        const dp2 = ports[f.destination];
        if (dp2) {{
          const dx = dp2[0]*W - px, dy = dp2[1]*H - py;
          ctx.translate(px,py); ctx.rotate(Math.atan2(dy,dx)); ctx.translate(-px,-py);
        }}
      }}

      // Hull (dark wood)
      ctx.fillStyle = f.state==='in_port' ? '#666' : '#3e2410';
      ctx.fillRect(px-S*4, py,      S*8, S*2);   // main hull
      ctx.fillRect(px-S*3, py+S*2,  S*6, S  );   // keel curve
      ctx.fillStyle='#5a3520';
      ctx.fillRect(px+S*3, py-S,    S*2, S*2);   // stern rise

      // Mast
      ctx.fillStyle = '#8b6914';
      ctx.fillRect(px-S,   py-S*7,  S*2, S*7);   // main mast
      ctx.fillRect(px+S*2, py-S*4,  S,   S*4);   // fore mast

      // Sails
      const sailCol = f.state==='attacked' ? '#c0392b' : (f.state==='in_port' ? '#888' : '#e8d5a3');
      ctx.fillStyle = sailCol;
      ctx.fillRect(px-S*2, py-S*6,  S*4, S*4);   // main sail
      ctx.fillRect(px+S*2, py-S*3,  S*2, S*2);   // fore sail

      // Sail shading
      ctx.fillStyle='rgba(0,0,0,0.18)';
      ctx.fillRect(px+S,   py-S*6,  S,   S*4);

      // Hull highlight
      ctx.fillStyle='rgba(255,255,255,0.12)';
      ctx.fillRect(px-S*4, py,      S*8, S);

      ctx.restore();

      // Label (ship name + cargo) — white halo + dark text for parchment
      ctx.font = '7px monospace';
      ctx.strokeStyle = 'rgba(255,255,255,0.9)';
      ctx.lineWidth = 2.5;
      const lbl = f.merchant.split(' ')[0] + ' · ' + f.cargo_good;
      ctx.strokeText(lbl, px+S*5, py-S);
      ctx.fillStyle = '#1a0800';
      ctx.fillText(lbl, px+S*5, py-S);

      // Pirate skull
      if (f.pirate_zone) {{
        ctx.font = 'bold 10px monospace';
        ctx.fillStyle = '#ff4444';
        ctx.fillText('☠', px-S*2, py-S*8);
      }}
    }});
  }}

  // ── 8. Compass rose (bottom-right) ────────────────────────────────────────
  const crX = W - 44, crY = H - 44, crR = 26;
  ctx.save();
  ctx.translate(crX, crY);
  // Ring — slightly darker to stand out on parchment
  ctx.beginPath(); ctx.arc(0,0,crR+4,0,Math.PI*2);
  ctx.strokeStyle='rgba(100,60,10,0.45)'; ctx.lineWidth=1; ctx.stroke();
  ctx.beginPath(); ctx.arc(0,0,crR+2,0,Math.PI*2);
  ctx.strokeStyle='rgba(100,60,10,0.20)'; ctx.lineWidth=1; ctx.stroke();

  // 8 cardinal / intercardinal rays
  for (let i=0;i<8;i++) {{
    ctx.save();
    ctx.rotate(i * Math.PI/4);
    const isCardinal = (i%2===0);
    ctx.beginPath();
    ctx.moveTo(0, -(isCardinal ? crR : crR*0.65));
    ctx.lineTo(isCardinal ? -4 : -2, -(isCardinal ? crR*0.38 : crR*0.28));
    ctx.lineTo(0, -(isCardinal ? crR*0.20 : crR*0.15));
    ctx.lineTo(isCardinal ?  4 :  2, -(isCardinal ? crR*0.38 : crR*0.28));
    ctx.closePath();
    // North point is red, rest gold
    ctx.fillStyle = (i===0) ? '#e74c3c' : 'rgba(255,214,0,0.75)';
    ctx.fill();
    ctx.restore();
  }}
  // Centre circle
  ctx.beginPath(); ctx.arc(0,0,4,0,Math.PI*2);
  ctx.fillStyle='#1a0a00'; ctx.fill();
  ctx.beginPath(); ctx.arc(0,0,2,0,Math.PI*2);
  ctx.fillStyle='#ffd600'; ctx.fill();
  // Cardinal labels
  const DIRS=[['N',0],['E',90],['S',180],['O',270]];
  ctx.font='bold 7px monospace'; ctx.textAlign='center';
  DIRS.forEach(([l,deg]) => {{
    ctx.save();
    ctx.rotate(deg*Math.PI/180);
    ctx.fillStyle = (l==='N') ? '#e74c3c' : 'rgba(255,214,0,0.9)';
    ctx.fillText(l, 0, -(crR+10));
    ctx.restore();
  }});
  ctx.restore();

  // ── 9. Fleet legend only (title already on the /caribbean_map background) ──
  // Draw the fleet status legend in the bottom-left corner only.
  ctx.font='7px monospace';
  ctx.textAlign='left';
  ctx.strokeStyle='rgba(255,255,255,0.85)'; ctx.lineWidth=2.5;
  ctx.strokeText('⛵ navegando  ☠ zona pirata  🔴 bajo ataque', 6, H-6);
  ctx.fillStyle='rgba(60,30,10,0.75)';
  ctx.fillText('⛵ navegando  ☠ zona pirata  🔴 bajo ataque', 6, H-6);

  const legEl = document.getElementById('fleetLegend');
  if (legEl && fleets) {{
    const sailing  = fleets.filter(f => f.state === 'sailing').length;
    const attacked = fleets.filter(f => f.state === 'attacked').length;
    legEl.textContent = `⛵ ${{fleets.length}} flotas (${{sailing}} navegando${{attacked?' · '+attacked+' bajo ataque':''}})`;
  }}
}}

// Refresh fleet overlay each time the Mapa tab becomes visible
document.addEventListener('DOMContentLoaded', function() {{
  const mapaTab = document.querySelector('[data-panel="panelMapa"]');
  if (mapaTab) {{
    mapaTab.addEventListener('click', () => {{
      setTimeout(_refreshFleets, 100);  // let panel resize first
    }});
  }}
  // Also refresh after each turn advance
  const _origAdvance = window.advanceTurn;
  if (typeof _origAdvance === 'function') {{
    window.advanceTurn = async function() {{
      await _origAdvance();
      _refreshFleets();
    }};
  }}
}});

// ── Faction threat message system ──────────────────────────────────────────
// Threat queue: {{sender, subject, body, portrait, seal, turn}}
const _threatQueue  = [];
let   _threatActive = false;
const _shownThreats = new Set(); // "faction:turn" dedup keys

function _shownKey(faction, turn) {{
  // Group turns into windows of 15 so same threat doesn't repeat too soon
  return `${{faction}}:${{Math.floor(turn/15)}}`;
}}

function _buildFactionThreats(turn, hackAp, indAp, comAp, trabCalma, escCalma) {{
  const threats = [];
  // Hacendados
  if (hackAp < 20 && !_shownThreats.has(_shownKey('hack_revolta', turn))) {{
    threats.push({{
      key:      _shownKey('hack_revolta', turn),
      severity: 1,
      sender:   'DON BERNARDO DE HEREDIA',
      title:    'Alcalde Mayor de los Hacendados',
      subject:  '⚠ Ultimátum — Abandono de las Haciendas',
      body:     'Señor Gobernador:\\n\\nNos encontramos al borde del colapso. Sin aranceles que frenen las importaciones extranjeras, nos es imposible costear la producción local. Mis compañeros se disponen a abandonar sus tierras.\\n\\nSi en el próximo mes no promulgáis protecciones arancelarias, convertiremos las haciendas en ceniza antes de dejarlas en manos de la Corona.',
      seal:     '— Firmado con el sello de la Liga de Hacendados, Cartagena',
      portrait: 'hack',
      color:    '#c0392b',
    }});
  }} else if (hackAp < 35 && !_shownThreats.has(_shownKey('hack_aviso', turn))) {{
    threats.push({{
      key:      _shownKey('hack_aviso', turn),
      severity: 2,
      sender:   'DON BERNARDO DE HEREDIA',
      title:    'Alcalde Mayor de los Hacendados',
      subject:  '⚠ Aviso — Competencia Desleal',
      body:     'Señor Gobernador:\\n\\nLos navíos extranjeros inundan el mercado con mercancías a precios que ningún productor local puede igualar. Nuestros peones y esclavos quedan ociosos.\\n\\nExigimos un arancel de al menos 30% sobre los géneros importados. De lo contrario, reduciremos la siembra la próxima temporada.',
      seal:     '— Con respeto pero sin paciencia, Los Hacendados',
      portrait: 'hack',
      color:    '#c9922a',
    }});
  }}
  // Industriales
  if (indAp < 20 && !_shownThreats.has(_shownKey('ind_crisis', turn))) {{
    threats.push({{
      key:      _shownKey('ind_crisis', turn),
      severity: 1,
      sender:   'MAESTRE RODRIGO CASTELLANOS',
      title:    'Gremio de Artesanos e Industriales',
      subject:  '⚠ Los talleres paran — Crisis inmediata',
      body:     'Excelencia:\\n\\nNuestros talleres se han vaciado. Sin insumos del campo, sin crédito del comercio y sin trabajadores que podamos pagar, la producción manufacturera de Cartagena está al borde del colapso total.\\n\\nPedimos subsidios de capital o exención de impuestos por 10 turnos. Sin esto, cerraremos y la ciudad importará todo lo que consume.',
      seal:     '— El Gremio de Oficios, sellado en la Casa del Cabildo',
      portrait: 'ind',
      color:    '#c0392b',
    }});
  }} else if (indAp < 35 && !_shownThreats.has(_shownKey('ind_aviso', turn))) {{
    threats.push({{
      key:      _shownKey('ind_aviso', turn),
      severity: 2,
      sender:   'MAESTRE RODRIGO CASTELLANOS',
      title:    'Gremio de Artesanos e Industriales',
      subject:  '~ Petición — Protección al taller local',
      body:     'Señor Gobernador:\\n\\nLa escasez de materias primas y el bajo precio de los productos terminados nos impide crecer. Los importadores inundan el mercado antes de que nuestros talleres tengan tiempo de producir.\\n\\nSolicitamos obras de mejora en los caminos y créditos rotativos del tesoro para sostener la manufactura local.',
      seal:     '— El Gremio de Oficios',
      portrait: 'ind',
      color:    '#c9922a',
    }});
  }}
  // Población Trabajadora
  if (trabCalma < 25 && !_shownThreats.has(_shownKey('trab_revuelta', turn))) {{
    threats.push({{
      key:      _shownKey('trab_revuelta', turn),
      severity: 0,
      sender:   'VOZ DEL PUEBLO — ANÓNIMO',
      title:    'Portavoz de los sin trabajo',
      subject:  '🔥 AVISO URGENTE — Revuelta Inminente',
      body:     'A quien Gobierne:\\n\\nHay hambre en los barrios. Los niños no comen. La gente habla de tomar las bodegas del puerto.\\n\\nSi no abres fuentes de trabajo o repartes grano del endowment antes de que pase la luna llena, no responderemos por lo que el pueblo haga.',
      seal:     '— Sin firma, por miedo a la cárcel',
      portrait: 'trab',
      color:    '#c0392b',
    }});
  }} else if (trabCalma < 40 && !_shownThreats.has(_shownKey('trab_tension', turn))) {{
    threats.push({{
      key:      _shownKey('trab_tension', turn),
      severity: 2,
      sender:   'VOZ DEL PUEBLO',
      title:    'Portavoz de los sin trabajo',
      subject:  '~ Tensión creciente en los barrios',
      body:     'Señor Gobernador:\\n\\nEl desempleo destruye a las familias. Llevamos semanas sin trabajo estable. Las haciendas no contratan y los talleres están cerrados.\\n\\nPedimos obras públicas que den jornal al pueblo y grano suficiente en el mercado.',
      seal:     '— Peones, pescadores y artesanos de Cartagena',
      portrait: 'trab',
      color:    '#c9922a',
    }});
  }}
  // Esclavos
  if (escCalma < 20 && !_shownThreats.has(_shownKey('esc_palenque', turn))) {{
    threats.push({{
      key:      _shownKey('esc_palenque', turn),
      severity: 0,
      sender:   '⛓ BENKOS — VOZ DE LOS CAUTIVOS',
      title:    'Palenque en formación',
      subject:  '🔥 CRISIS — Fuga masiva y palenque',
      body:     'Gobernador:\\n\\nNos han robado todo — nuestra libertad, nuestra tierra, nuestra familia. La palabra "amo" nos envenena. Hemos enviado mensajeros a los cimarrones del monte.\\n\\nSi no cesa el trabajo forzado sin compensación, formaremos palenque esta luna. Los que huyan no volverán.',
      seal:     '— Marcado con sangre, no con tinta',
      portrait: 'esc',
      color:    '#c0392b',
    }});
  }}
  // Sort by severity ascending (0 = most critical) so the worst comes first
  threats.sort((a, b) => a.severity - b.severity);
  return threats;
}}

// Threat popup system disabled — faction data lives in Política tab
function _enqueueThreat(t)  {{ /* no-op */ }}
function _showNextThreat()  {{ /* no-op */ }}
function dismissThreat()    {{ /* no-op */ }}
function checkFactionThreats(turn, hackAp, indAp, comAp, trabCalma, escCalma) {{ /* no-op */ }}

// ── Phase B.3: Player (Jugador) Panel ─────────────────────────────────────────
// State
let _playerData  = null;   // last /api/player/state response
let _pnlChart    = null;   // Chart.js instance for P&L sparkline
let _pnlHistory  = [];     // {{turn, delta}} for sparkline

/**
 * Main update entry point — call after every turn advance.
 * Fetches /api/player/state; if player exists updates all widgets.
 */
async function updatePlayerPanel() {{
  try {{
    const res = await fetch('/api/player/state');
    if (res.status === 404) {{
      // No player active
      _showPlayerInactive();
      return;
    }}
    if (!res.ok) return;
    const p = await res.json();
    _playerData = p;
    _showPlayerActive(p);
    _renderPlayerStats(p);
    _renderPlayerOrders_NEW(p);
    _renderPlayerBuildings(p);
    _updatePnlChart(p);
    _renderOrderBook();
    // Refresh detail tabs if currently visible
    if (document.getElementById('jEmpresas') && document.getElementById('jEmpresas').style.display !== 'none') {{
      _renderEmpresasPanel();
    }}
    if (document.getElementById('jDiario') && document.getElementById('jDiario').style.display !== 'none') {{
      _renderDiarioPanel();
    }}
  }} catch(e) {{
    console.warn('updatePlayerPanel:', e.message);
  }}
}}

function _showPlayerInactive() {{
  document.getElementById('playerInactive').style.display = 'flex';
  document.getElementById('playerActive').style.display   = 'none';
  document.getElementById('tabJugador').style.display     = 'none';
}}

function _showPlayerActive(p) {{
  document.getElementById('playerInactive').style.display = 'none';
  document.getElementById('playerActive').style.display   = 'flex';
  document.getElementById('tabJugador').style.display     = '';
}}

function _fmt(v, dec=2) {{
  return (v == null) ? '—' : Number(v).toFixed(dec);
}}
function _fmtDelta(v) {{
  if (v == null) return '—';
  const s = (v >= 0 ? '+' : '') + Number(v).toFixed(2);
  return s;
}}

function _renderPlayerStats(p) {{
  document.getElementById('ps-name').textContent      = p.name || '—';
  document.getElementById('ps-archetype').textContent = p.archetype || '—';

  const goldEl  = document.getElementById('ps-gold');
  goldEl.textContent = _fmt(p.gold) + ' PoE';
  goldEl.className   = 'ps-val ' + (p.gold >= 0 ? '' : 'negative');

  const nwEl = document.getElementById('ps-networth');
  nwEl.textContent = _fmt(p.net_worth) + ' PoE';
  nwEl.className   = 'ps-val ' + (p.net_worth >= 0 ? '' : 'negative');

  document.getElementById('ps-reputation').textContent = 'Reputación: ' + _fmt(p.reputation, 1);

  // P&L delta from last pnl entry
  const pnl  = (p.pnl_recent || []).slice(-1)[0];
  const delta = pnl ? pnl.gold_delta : null;
  const deltaEl = document.getElementById('ps-gold-delta');
  deltaEl.textContent = 'Δ este turno: ' + _fmtDelta(delta);
  deltaEl.style.color = (delta == null || delta === 0) ? ''
                      : (delta > 0 ? 'var(--green)' : 'var(--red)');

  // Inventory
  const inv = p.inventory || {{}};
  const lines = Object.entries(inv)
    .filter(([,v]) => v > 0.01)
    .map(([k,v]) => `${{GOOD_NAMES[k]||k}}: ${{v.toFixed(1)}}`);
  document.getElementById('ps-inventory').textContent =
    lines.length ? lines.join(' · ') : 'Vacío';
}}

function _renderPlayerOrders(p) {{
  const buys  = p.standing_buys  || [];
  const sells = p.standing_sells || [];
  const rows  = [];

  buys.forEach(o => {{
    const goodName = GOOD_NAMES[o.good] || o.good;
    rows.push(`<tr>
      <td>${{goodName}}</td>
      <td><span class="order-badge badge-buy">Compra</span></td>
      <td>${{_fmt(o.quantity,1)}}</td>
      <td>${{_fmt(o.max_price)}} PoE</td>
      <td>—</td>
    </tr>`);
  }});

  sells.forEach(o => {{
    const goodName = GOOD_NAMES[o.good] || o.good;
    rows.push(`<tr>
      <td>${{goodName}}</td>
      <td><span class="order-badge badge-sell">Venta mín.</span></td>
      <td>${{_fmt(o.quantity,1)}}</td>
      <td>${{_fmt(o.min_price)}} PoE</td>
      <td>—</td>
    </tr>`);
  }});

  const tbody = document.getElementById('playerOrdersBody');
  if (rows.length) {{
    tbody.innerHTML = rows.join('');
  }} else {{
    tbody.innerHTML = '<tr><td colspan="5" class="player-no-orders">Sin órdenes permanentes activas.</td></tr>';
  }}
}}

function _renderPlayerBuildings(p) {{
  const bldgs = p.buildings || [];
  const titleEl = document.getElementById('playerBldgTitle');
  const wrapEl  = document.getElementById('playerBldgWrap');
  if (!bldgs.length) {{
    titleEl.style.display = 'none';
    wrapEl.style.display  = 'none';
    return;
  }}
  titleEl.style.display = '';
  wrapEl.style.display  = '';

  const rows = bldgs.map(b => {{
    const net   = b.gold_this_turn || 0;
    const netCls = net > 0.01 ? 'income-pos' : (net < -0.01 ? 'income-neg' : '');
    const netStr = (net >= 0 ? '+' : '') + _fmt(net) + ' PoE';
    const inv = Object.entries(b.inventory || {{}})
      .filter(([,v])=>v>0.01)
      .map(([k,v])=>`${{GOOD_NAMES[k]||k}}: ${{v.toFixed(1)}}`).join(', ') || '—';
    return `<tr>
      <td><strong>${{b.label}}</strong></td>
      <td>${{b.chain}}</td>
      <td style="text-align:right">${{b.workers || 0}}</td>
      <td style="font-size:.75rem">${{inv}}</td>
      <td style="text-align:right">${{_fmt(b.agent_gold)}} PoE</td>
      <td class="${{netCls}}" style="text-align:right">${{netStr}}</td>
    </tr>`;
  }}).join('');
  document.getElementById('playerBldgBody').innerHTML = rows;
}}

function _updatePnlChart(p) {{
  const pnlRecent = p.pnl_recent || [];
  // Merge new entries (avoid duplicates by turn)
  pnlRecent.forEach(e => {{
    if (!_pnlHistory.find(h => h.turn === e.turn)) {{
      _pnlHistory.push({{ turn: e.turn, delta: e.gold_delta || 0, gold: e.gold || 0 }});
    }}
  }});
  // Keep last 20
  if (_pnlHistory.length > 20) _pnlHistory = _pnlHistory.slice(-20);

  const labels  = _pnlHistory.map(h => 'T' + h.turn);
  const deltas  = _pnlHistory.map(h => h.delta);
  const colors  = deltas.map(d => d >= 0 ? 'rgba(39,174,96,.75)' : 'rgba(192,57,43,.75)');

  if (!_pnlChart) {{
    const ctx = document.getElementById('pnlChart').getContext('2d');
    _pnlChart = new Chart(ctx, {{
      type: 'bar',
      data: {{
        labels,
        datasets: [{{
          label: 'Δ Oro',
          data: deltas,
          backgroundColor: colors,
          borderColor: colors,
          borderWidth: 1,
          borderRadius: 2,
        }}]
      }},
      options: {{
        animation: false,
        responsive: true,
        maintainAspectRatio: false,
        plugins: {{
          legend: {{ display: false }},
          tooltip: {{
            callbacks: {{
              label: ctx => (ctx.raw >= 0 ? '+' : '') + ctx.raw.toFixed(2) + ' PoE'
            }}
          }}
        }},
        scales: {{
          x: {{
            ticks: {{ font: {{ size: 9 }}, color: '#7a5c44', maxRotation: 0 }},
            grid:  {{ color: 'rgba(158,122,74,.1)' }}
          }},
          y: {{
            ticks: {{ font: {{ size: 9 }}, color: '#7a5c44' }},
            grid:  {{ color: 'rgba(158,122,74,.15)' }},
            border:{{ dash: [2,3] }}
          }}
        }}
      }}
    }});
  }} else {{
    _pnlChart.data.labels                        = labels;
    _pnlChart.data.datasets[0].data             = deltas;
    _pnlChart.data.datasets[0].backgroundColor  = colors;
    _pnlChart.data.datasets[0].borderColor      = colors;
    _pnlChart.update('none');
  }}
}}

// ── Mercado tab: economy-style summary table ──────────────────────────────
// Reuses data already computed by updateMarket(tl) — no extra fetch needed.
// _lastMercadoData is set every time updateMarket() runs.
let _lastMercadoData = null;

function _renderOrderBook() {{
  // Called both on tab-switch and after each turn via updateMarket
  if (!_lastMercadoData) return;
  const {{prices, produced, consumedP, consumedI, importedQ, exportedQ, volume,
          subsistence, myBuys, mySells}} = _lastMercadoData;

  const fmt  = (v) => (v && v > 0) ? v.toFixed(1) : '—';
  const allGoods = new Set([
    ...Object.keys(prices), ...Object.keys(produced),
    ...Object.keys(consumedP), ...Object.keys(importedQ),
  ]);
  // Filter to goods with any activity
  const goods = [...allGoods].filter(g => g in FOB_PRICES && (
    prices[g] || produced[g] || consumedP[g] || importedQ[g] || exportedQ[g]
  ));

  if (!goods.length) {{
    document.getElementById('orderBookBody').innerHTML =
      '<tr><td colspan="13" class="player-no-orders">Sin actividad este turno.</td></tr>';
    return;
  }}

  const rows = goods.map(g => {{
    const p    = prices[g]   || 0;
    const base = FOB_PRICES[g] || 0;
    const pct  = base > 0 ? ((p - base) / base * 100) : 0;
    const col  = pct > 12 ? 'var(--red)' : pct < -12 ? 'var(--green)' : 'inherit';
    const pctStr = p > 0 ? (pct >= 0 ? '+' : '') + pct.toFixed(0) + '%' : '';

    // Formal production (market trades) vs subsistence production
    const prodFormal  = produced[g]    || 0;
    const prodSubsist = subsistence[g] || 0;
    const prodTotal   = prodFormal + prodSubsist;
    const prodStr     = prodFormal > 0 ? prodFormal.toFixed(1) : '—';
    const subsistStr  = prodSubsist > 0
      ? `<span style="color:var(--ink-light)">${{prodSubsist.toFixed(1)}}</span>` : '—';
    const prodTotalStr = prodTotal > 0
      ? `<strong>${{prodTotal.toFixed(1)}}</strong>` : '—';

    const consTotal  = (consumedP[g] || 0) + (consumedI[g] || 0);
    const vol        = volume[g] || 0;
    const valorVal   = vol * p;
    const valorStr   = valorVal > 0 ? valorVal.toFixed(1) : '—';

    const myHasBuy   = myBuys.has(g);
    const myHasSell  = mySells.has(g);
    const myBadge    = myHasBuy
      ? '<span class="order-badge badge-buy" style="font-size:.62rem">★C</span>'
      : myHasSell ? '<span class="order-badge badge-sell" style="font-size:.62rem">★V</span>' : '';

    return `<tr>
      <td><strong>${{GOOD_NAMES[g]||g}}</strong> ${{myBadge}}</td>
      <td style="text-align:right;color:${{col}}">${{p > 0 ? p.toFixed(2)+' PoE' : '—'}}</td>
      <td style="text-align:right;color:${{col}};font-size:.72rem">${{pctStr}}</td>
      <td style="text-align:right">${{prodStr}}</td>
      <td style="text-align:right;color:var(--ink-light)">${{subsistStr}}</td>
      <td style="text-align:right">${{prodTotalStr}}</td>
      <td style="text-align:right">${{fmt(consumedP[g])}}</td>
      <td style="text-align:right;color:var(--ink-light)">${{fmt(consumedI[g])}}</td>
      <td style="text-align:right;font-weight:700">${{consTotal > 0 ? consTotal.toFixed(1) : '—'}}</td>
      <td style="text-align:right">${{fmt(importedQ[g])}}</td>
      <td style="text-align:right">${{fmt(exportedQ[g])}}</td>
      <td style="text-align:right;color:var(--ink-light)">${{vol > 0 ? vol.toFixed(1) : '—'}}</td>
      <td style="text-align:right;font-weight:600">${{valorStr}}</td>
    </tr>`;
  }}).join('');

  document.getElementById('orderBookBody').innerHTML =
    rows || '<tr><td colspan="13" class="player-no-orders">—</td></tr>';

  // Populate good selectors in buy/sell forms from all known goods
  _populateGoodSelects(goods);
}}

function _populateGoodSelects(goods) {{
  ['buyGood','sellGood','dispatchGood'].forEach(id => {{
    const sel = document.getElementById(id);
    if (!sel) return;
    const prev = sel.value;
    sel.innerHTML = goods.map(g =>
      `<option value="${{g}}">${{GOOD_NAMES[g]||g}}</option>`).join('');
    if (goods.includes(prev)) sel.value = prev;
  }});
}}

function prefillBuyForm(good, price) {{
  showJTab('jMercado', document.getElementById('jtabMercado'));
  const s = document.getElementById('buyGood');
  if (s) s.value = good;
  const p = document.getElementById('buyMax');
  if (p) p.value = (price * 1.05).toFixed(2);
}}
function prefillSellForm(good, price) {{
  showJTab('jMercado', document.getElementById('jtabMercado'));
  const s = document.getElementById('sellGood');
  if (s) s.value = good;
  const p = document.getElementById('sellMin');
  if (p) p.value = (price * 0.95).toFixed(2);
}}

// ── Sub-tab switcher ────────────────────────────────────────────────────────
function showJTab(panelId, btn) {{
  document.querySelectorAll('.jugador-panel').forEach(p => p.style.display = 'none');
  document.querySelectorAll('.jtab').forEach(b => b.classList.remove('active'));
  const panel = document.getElementById(panelId);
  if (panel) panel.style.display = 'flex';
  if (btn)   btn.classList.add('active');
  // Lazy-render the opened panel
  if (panelId === 'jConstruir') _renderConstruirPanel();
  if (panelId === 'jFlota')     _renderFlotaPanel();
  if (panelId === 'jAlmacen')   _renderAlmacenPanel();
}}

// ── Mercado — buy order form ────────────────────────────────────────────────
async function submitBuyOrder() {{
  const good  = document.getElementById('buyGood').value;
  const qty   = parseFloat(document.getElementById('buyQty').value);
  const maxP  = parseFloat(document.getElementById('buyMax').value);
  const msg   = document.getElementById('buyOrderMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  if (!good || isNaN(qty) || isNaN(maxP) || qty <= 0 || maxP <= 0) {{
    msg.textContent = 'Rellena todos los campos correctamente.';
    msg.className = 'form-msg err'; return;
  }}
  try {{
    const r = await fetch('/api/player/buy_order', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, quantity: qty, max_price: maxP}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Orden de compra publicada: ' + (GOOD_NAMES[good]||good) + ' \xd7 ' + qty + ' @ ' + maxP + ' PoE';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerStats(d.player);
      _renderPlayerOrders_NEW(d.player);
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function cancelBuyOrderForm() {{
  const good = document.getElementById('buyGood').value;
  const msg  = document.getElementById('buyOrderMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/buy_order', {{
      method: 'DELETE', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Orden cancelada para ' + (GOOD_NAMES[good]||good) + '.';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerOrders_NEW(d.player);
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function submitSellFloor() {{
  const good  = document.getElementById('sellGood').value;
  const qty   = parseFloat(document.getElementById('sellQty').value);
  const minP  = parseFloat(document.getElementById('sellMin').value);
  const msg   = document.getElementById('sellFloorMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  if (!good || isNaN(qty) || isNaN(minP) || qty <= 0 || minP <= 0) {{
    msg.textContent = 'Rellena todos los campos correctamente.';
    msg.className = 'form-msg err'; return;
  }}
  try {{
    const r = await fetch('/api/player/sell_floor', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, quantity: qty, min_price: minP}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Piso de venta publicado: ' + (GOOD_NAMES[good]||good) + ' \xd7 ' + qty + ' m\xedn. ' + minP + ' PoE';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerStats(d.player);
      _renderPlayerOrders_NEW(d.player);
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function cancelSellFloorForm() {{
  const good = document.getElementById('sellGood').value;
  const msg  = document.getElementById('sellFloorMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/sell_floor', {{
      method: 'DELETE', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Piso cancelado para ' + (GOOD_NAMES[good]||good) + '.';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerOrders_NEW(d.player);
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

/* ── Construir panel ─────────────────────────────────────────────────────── */
const BUILDING_CATALOGUE_JS = {_BUILD_CATALOGUE_JS};

function updateBuildPrice() {{
  const chain = document.getElementById('buildChain').value;
  const stage = document.getElementById('buildStage').value;
  const spec  = BUILDING_CATALOGUE_JS[stage + ':' + chain];
  const el    = document.getElementById('buildPriceInfo');
  if (spec) {{
    const budget = parseFloat(document.getElementById('buildBudget').value) || 0;
    el.textContent = 'Obra: ' + spec.work + ' PoE + capital: ' + budget + ' PoE = Total ' + (spec.work + budget) + ' PoE';
  }} else {{ el.textContent = 'Combinaci\xf3n no disponible.'; }}
}}
function updateBuildStages() {{ updateBuildPrice(); }}

function _renderConstruirPanel() {{
  const CHAINS = ['grain','textiles','fish','meat','spirits'];
  const STAGES = [['farm','Primaria'],['processor','Procesadora'],['finisher','Finalizadora']];
  const catRows = [];
  CHAINS.forEach(c => {{
    STAGES.forEach(([st, stLabel]) => {{
      const spec = BUILDING_CATALOGUE_JS[st + ':' + c];
      if (!spec) return;
      catRows.push('<tr><td>' + (GOOD_NAMES[c]||c) + '</td><td>' + stLabel + '</td><td>' + spec.label + '</td><td style="text-align:right">' + spec.work + ' PoE</td></tr>');
    }});
  }});
  const catBody = document.getElementById('catalogueBody');
  if (catBody) catBody.innerHTML = catRows.join('') || '<tr><td colspan="4">\u2014</td></tr>';

  const bldgs = _playerData && _playerData.buildings || [];
  const titleEl = document.getElementById('ownedBldgTitle');
  const ctrlEl  = document.getElementById('ownedBldgControls');
  if (!titleEl || !ctrlEl) return;
  if (!bldgs.length) {{ titleEl.style.display = 'none'; ctrlEl.style.display = 'none'; return; }}
  titleEl.style.display = '';
  ctrlEl.style.display  = '';
  ctrlEl.innerHTML = bldgs.map((b, idx) => {{
    const inv = Object.entries(b.inventory||{{}}).filter(([,v])=>v>0.01)
      .map(([k,v])=>(GOOD_NAMES[k]||k)+': '+v.toFixed(1)).join(' \xb7 ') || 'vac\xedo';
    const outputGoods = Object.keys(b.inventory||{{}}).filter(k=> (b.inventory[k]||0)>0.01);
    const priceRows = outputGoods.map(g =>
      '<div class="bldg-ctrl-row"><label>Precio ' + (GOOD_NAMES[g]||g) + '</label>' +
      '<input type="number" id="bldgPrice_'+idx+'_'+g+'" step="0.5" min="0.1" value="5" class="form-inp" style="width:80px">' +
      '<button class="bldg-ctrl-btn" onclick="submitSetPrice('+idx+',\\''+g+'\\')">Fijar</button></div>'
    ).join('');
    return '<div class="bldg-ctrl-card">' +
      '<div class="bc-title">'+b.label+' \u2014 '+b.chain+' \xb7 '+b.stage+'</div>' +
      '<div class="bldg-ctrl-row"><label>Trabajadores</label>' +
      '<input type="number" id="bldgWorkers_'+idx+'" min="0" step="1" value="'+(b.workers||0)+'" class="form-inp" style="width:70px">' +
      '<button class="bldg-ctrl-btn" onclick="submitSetWorkers('+idx+')">Fijar</button>' +
      '<span style="font-size:.75rem;color:var(--ink-light);margin-left:.3rem">Oro agente: '+(b.agent_gold||0).toFixed(1)+' PoE</span></div>' +
      priceRows +
      '<div style="font-size:.74rem;color:var(--ink-light);margin-top:.15rem">Inventario: '+inv+'</div>' +
      '<div id="bldgCtrlMsg_'+idx+'" class="form-msg"></div></div>';
  }}).join('');
  updateBuildPrice();
}}

/* ── Mis Empresas panel ─────────────────────────────────────────────── */
// Cache market prices for use in Empresas & Almacén panels
let _mktPrices = {{}};
async function _refreshMktPrices() {{
  try {{
    const r = await fetch('/api/market/snapshot');
    if (!r.ok) return;
    const d = await r.json();
    Object.keys(d).forEach(g => {{ if (d[g].last_price) _mktPrices[g] = d[g].last_price; }});
  }} catch(_) {{}}
}}

function _renderEmpresasPanel() {{
  _refreshMktPrices().then(() => _drawEmpresasCards());
}}

function _drawEmpresasCards() {{
  const bldgs = (_playerData && _playerData.buildings) || [];
  const emptyEl = document.getElementById('empresasEmpty');
  const cardsEl = document.getElementById('empresasCards');
  if (!emptyEl || !cardsEl) return;

  if (!bldgs.length) {{
    emptyEl.style.display = '';
    cardsEl.innerHTML = '';
    return;
  }}
  emptyEl.style.display = 'none';

  const STAGE_LABELS = {{farm:'Primaria', processor:'Procesadora', finisher:'Finalizadora'}};
  const WORKER_UPKEEP = 1.5;   // PoE per worker per turn (mirrors config)

  cardsEl.innerHTML = bldgs.map((b, idx) => {{
    const net    = b.gold_this_turn || 0;
    const netCls = net > 0.01 ? 'ec-pos' : (net < -0.01 ? 'ec-neg' : '');
    const netStr = (net >= 0 ? '+' : '') + _fmt(net) + ' PoE';
    const capStr = (b.workers||0) + ' / ' + (b.worker_cap||'?');

    // ── Computed values for card panels ──────────────────────────────
    const wagesEst      = (b.workers||0) * WORKER_UPKEEP;
    const revActual     = b.revenue_last_turn || 0;
    const costActual    = b.cost_last_turn    || 0;
    const impliedInputs = Math.max(0, revActual - costActual - net);

    // Output good → market price
    const outputGoodMap = {{
      'farm:grain':'grain',       'farm:textiles':'raw_cotton', 'farm:fish':'fresh_fish',
      'farm:meat':'livestock',    'farm:spirits':'sugar_cane',
      'processor:grain':'flour',  'processor:textiles':'cloth',
      'processor:fish':'salted_fish', 'processor:meat':'cured_meat',
      'finisher:grain':'bread',   'finisher:textiles':'clothing',
      'finisher:spirits':'rum',   'finisher:fish':'smoked_fish',
      'finisher:meat':'sausages',
    }};
    const outputGood  = outputGoodMap[b.stage+':'+b.chain] || '';
    const mktPrice    = outputGood && _mktPrices[outputGood] ? _mktPrices[outputGood] : null;

    // Production entries
    const prodEntries = Object.entries(b.production||{{}}).filter(([,v])=>v>0);

    // ── Tools status row ─────────────────────────────────────────────
    // Always show tools even if qty = 0; compute live efficiency bonus.
    const toolsQty = (b.inventory && b.inventory['tools']) ? b.inventory['tools'] : 0;
    const TOOLS_SAT = 3.0;   // config.TOOLS_SATURATION_QTY default
    const TOOLS_MAX = 1.00;  // config.TOOLS_BONUS_MAX = 1.0 → ×2 at saturation
    const toolsRatio = Math.min(toolsQty / TOOLS_SAT, 1.0);
    const toolsEff   = 1.0 + TOOLS_MAX * toolsRatio;
    const toolsCol   = toolsQty < 0.5 ? 'var(--ink-light)' : toolsQty < 1.5 ? 'var(--amber,#c97)' : 'var(--green)';
    const toolsHtml  = '<div class="ec-kv"><span class="ek">Herramientas</span>' +
      '<span class="ev" style="color:'+toolsCol+'">' +
        toolsQty.toFixed(1) + ' u.' +
        ' <span style="font-size:.71rem;color:var(--ink-light)">' +
          '(\xd7' + toolsEff.toFixed(2) +
          (toolsQty < 0.5 ? ' sin bonif.' : toolsRatio >= 1.0 ? ' \u2014 m\xe1x' : '') +
        ')</span>' +
      '</span></div>';

    // Inventory chips (end-of-turn stockpile — often 0 if all sold)
    // Show all goods except tools (tools handled above)
    const invEntries = Object.entries(b.inventory||{{}}).filter(([k,v])=>v>0.01 && k!=='tools');
    const invHtml = invEntries.length
      ? invEntries.map(([k,v]) => {{
          const mp = _mktPrices[k] ? ' @ '+_mktPrices[k].toFixed(1)+' PoE' : '';
          return '<span title="'+(GOOD_NAMES[k]||k)+mp+'"><strong>'+(GOOD_NAMES[k]||k)+'</strong> '+v.toFixed(1)+'</span>';
        }}).join('')
      : '<span style="color:var(--ink-light);font-style:italic">vac\u00edo (vendido al mercado)</span>';

    // ── Controls section ──────────────────────────────────────────────
    // Worker control — show if player has manually set workers
    const wkrInput = '<div class="empresa-ctrl-row">' +
      '<span class="ec-ctrl-label">Trabajadores</span>' +
      '<input type="number" id="eworkers_'+idx+'" min="0" step="1" value="'+(b.workers||0)+'" class="form-inp" style="width:62px">' +
      '<button class="bldg-ctrl-btn" onclick="submitEmpresaWorkers('+idx+')">Fijar</button>' +
      '<button class="bldg-ctrl-btn" style="background:#888;font-size:.7rem" title="Devolver control al agente NPC" ' +
        'onclick="submitResetWorkers('+idx+')">Auto</button>' +
      '</div>';

    // Price controls for each output good (show current market price as hint)
    const priceRows = (prodEntries.length ? prodEntries : invEntries).map(([g]) => {{
      const mp = _mktPrices[g] ? ' (mercado: '+_mktPrices[g].toFixed(2)+')' : '';
      const suggestedPrice = _mktPrices[g] ? _mktPrices[g].toFixed(2) : '5';
      return '<div class="empresa-ctrl-row">' +
        '<span class="ec-ctrl-label">Precio '+(GOOD_NAMES[g]||g)+'</span>' +
        '<input type="number" id="eprice_'+idx+'_'+g+'" step="0.25" min="0.1" value="'+suggestedPrice+'" class="form-inp" style="width:70px">' +
        '<button class="bldg-ctrl-btn" onclick="submitSetPrice('+idx+',\\''+g+'\\')">Fijar</button>' +
        '<span style="font-size:.7rem;color:var(--ink-light)">'+mp+'</span>' +
      '</div>';
    }}).join('');

    // ── Left column: status info ──────────────────────────────────────
    const leftCol =
      '<div class="ec-kv"><span class="ek">Trabajadores</span><span class="ev">'+capStr+'</span></div>' +
      (b.land != null
        ? '<div class="ec-kv"><span class="ek">Parcelas</span><span class="ev">'+b.land+
            ' <span style="color:var(--ink-light);font-size:.73rem">(\xf3pt. '+(b.optimal_workers||b.land)+'w)</span></span></div>'
        : '') +
      toolsHtml +
      (prodEntries.length
        ? '<div class="ec-kv"><span class="ek">Producido</span><span class="ev">'+
            prodEntries.map(([k,v])=>'<strong>'+(GOOD_NAMES[k]||k)+'</strong>\xa0'+v.toFixed(1)).join('<br>')+'</span></div>'
        : '') +
      '<div class="ec-kv"><span class="ek">Inventario</span><span class="ev">'+invHtml+'</span></div>' +
      '<div class="ec-kv"><span class="ek">Oro agente</span><span class="ev">'+_fmt(b.agent_gold||0)+' PoE</span></div>';

    // ── Right panel: P&L breakdown ────────────────────────────────────
    const rightCol =
      '<div style="font-size:.68rem;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-light);font-weight:700;margin-bottom:.3rem">Desglose real — último turno</div>' +
      '<div class="ec-kv"><span class="ek">Resultado neto</span><span class="ev '+netCls+'">'+netStr+'</span></div>' +
      (revActual > 0.01
        ? '<div class="ec-kv"><span class="ek">Ingresos ventas</span><span class="ev" style="color:var(--green)">+'+revActual.toFixed(1)+' PoE</span></div>'
        : '') +
      (impliedInputs > 0.05
        ? '<div class="ec-kv"><span class="ek">Compras insumos</span><span class="ev" style="color:var(--red)">\u2212'+impliedInputs.toFixed(1)+' PoE</span></div>'
        : '') +
      (costActual > 0.01
        ? '<div class="ec-kv"><span class="ek">Salarios + almac.</span><span class="ev" style="color:var(--red)">\u2212'+costActual.toFixed(1)+' PoE</span></div>'
        : '<div class="ec-kv"><span class="ek">Salarios est.</span><span class="ev" style="color:var(--red)">\u2212'+wagesEst.toFixed(1)+' PoE</span></div>') +
      (mktPrice != null
        ? '<div class="ec-kv" style="margin-top:.25rem"><span class="ek">Precio mcdo.</span>' +
            '<span class="ev">'+(GOOD_NAMES[outputGood]||outputGood)+'&nbsp;<strong>'+mktPrice.toFixed(2)+'</strong> PoE</span></div>'
        : '');

    return '<div class="empresa-card">' +
      '<div class="empresa-card-header">' +
        '<span class="empresa-title">'+b.label+'</span>' +
        '<span class="empresa-badge">'+(STAGE_LABELS[b.stage]||b.stage)+'</span>' +
        '<span class="empresa-badge">'+(GOOD_NAMES[b.chain]||b.chain)+'</span>' +
      '</div>' +
      '<div style="display:grid;grid-template-columns:1fr 2fr;gap:.5rem 1rem;margin:.3rem 0">' +
        '<div style="display:flex;flex-direction:column;gap:.25rem;border-right:1px solid var(--border);padding-right:.7rem">'+leftCol+'</div>' +
        '<div style="display:flex;flex-direction:column;gap:.25rem">'+rightCol+'</div>' +
      '</div>' +
      '<div class="empresa-controls">' + wkrInput + priceRows + '</div>' +
      '<div id="eCtrlMsg_'+idx+'" class="form-msg" style="margin-top:.2rem"></div>' +
    '</div>';
  }}).join('');
}}

async function submitEmpresaWorkers(idx) {{
  const workers = parseInt(document.getElementById('eworkers_' + idx).value);
  const msg = document.getElementById('eCtrlMsg_' + idx);
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/building/' + idx + '/workers', {{
      method: 'PATCH', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{workers}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      let okMsg = '\u2713 Trabajadores \u2192 ' + d.workers + ' (m\xe1x. ' + d.worker_cap + ') — fijado hasta cambio manual.';
      if (d.warn) {{
        msg.textContent = d.warn;
        msg.className = 'form-msg err';
      }} else {{
        msg.textContent = okMsg;
        msg.className = 'form-msg ok';
      }}
      if (_playerData && _playerData.buildings && _playerData.buildings[idx]) {{
        _playerData.buildings[idx].workers = d.workers;
        _playerData.buildings[idx].worker_cap = d.worker_cap;
      }}
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function submitResetWorkers(idx) {{
  // Clear player_worker_target so NPC automation resumes
  const msg = document.getElementById('eCtrlMsg_' + idx);
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/building/' + idx + '/workers/reset', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Control de trabajadores devuelto al agente NPC.';
      msg.className = 'form-msg ok';
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

/* ── Almacén panel ──────────────────────────────────────────────────── */
async function _renderAlmacenPanel() {{
  const tableEl = document.getElementById('almacenTable');
  const emptyEl = document.getElementById('almacenEmpty');
  const sfEl    = document.getElementById('almacenSellFloors');
  if (!tableEl) return;
  try {{
    const r = await fetch('/api/player/inventory');
    if (!r.ok) {{ tableEl.innerHTML = '<p style="color:var(--red)">Error al cargar inventario.</p>'; return; }}
    const d = await r.json();
    const items = d.items || [];
    emptyEl.style.display = items.length ? 'none' : '';

    if (items.length) {{
      const rows = items.map(it => {{
        const priceCls = it.market_price > it.base_price * 1.05 ? 'style="color:var(--green)"'
                       : it.market_price < it.base_price * 0.95 ? 'style="color:var(--red)"' : '';
        return '<tr>' +
          '<td><strong>'+it.name+'</strong></td>' +
          '<td style="text-align:right">'+it.qty.toFixed(1)+'</td>' +
          '<td '+priceCls+' style="text-align:right">'+(it.market_price||it.base_price).toFixed(2)+' PoE</td>' +
          '<td style="text-align:right;color:var(--gold)">'+it.est_value.toFixed(1)+' PoE</td>' +
          '<td>' +
            '<input type="number" id="almSellQty_'+it.good+'" value="'+it.qty.toFixed(1)+'" min="0.1" step="0.5" class="form-inp" style="width:60px">' +
            '<input type="number" id="almSellMin_'+it.good+'" value="'+(it.market_price||it.base_price).toFixed(2)+'" min="0.01" step="0.25" class="form-inp" style="width:65px">' +
            '<button class="bldg-ctrl-btn" onclick="submitAlmacenSellFloor(\\''+it.good+'\\')">Vender piso</button>' +
          '</td>' +
        '</tr>';
      }}).join('');
      tableEl.innerHTML = '<table class="order-table">' +
        '<thead><tr><th>Bien</th><th style="text-align:right">Cantidad</th>' +
        '<th style="text-align:right">Precio mcdo.</th><th style="text-align:right">Valor est.</th>' +
        '<th>Orden venta</th></tr></thead><tbody>' + rows + '</tbody>' +
        '<tfoot><tr><td colspan="3" style="text-align:right;font-weight:700;font-family:Cinzel,serif">Valor total</td>' +
        '<td style="text-align:right;color:var(--gold);font-weight:700">' + d.total_value.toFixed(1) + ' PoE</td><td></td></tr></tfoot>' +
        '</table>';
    }}

    // Standing sell floors
    const sf = d.standing_sells || [];
    sfEl.innerHTML = sf.length
      ? '<table class="order-table"><thead><tr><th>Bien</th><th>Cantidad</th><th>Precio mínimo</th><th></th></tr></thead><tbody>' +
          sf.map(o => '<tr><td>'+o.name+'</td><td>'+o.qty.toFixed(1)+'</td><td>'+o.min_price.toFixed(2)+' PoE</td>' +
            '<td><button class="bldg-ctrl-btn" style="background:var(--red)" onclick="cancelSellFloor(\\''+o.good+'\\')">Cancelar</button></td></tr>'
          ).join('') + '</tbody></table>'
      : '<span style="color:var(--ink-light);font-style:italic;font-size:.82rem">Sin órdenes activas.</span>';

    // Render contracts and routes from cached player data
    if (_playerData) {{
      _renderContractList(_playerData.contracts || []);
      _renderRouteList(_playerData.routes || []);
    }}

    // Populate good selects in contract/route forms from all known goods
    const allGoods = Object.keys(FOB_PRICES);
    ['contractGood','routeGood'].forEach(id => {{
      const sel = document.getElementById(id);
      if (!sel) return;
      const prev = sel.value;
      sel.innerHTML = allGoods.map(g =>
        `<option value="${{g}}">${{GOOD_NAMES[g]||g}}</option>`).join('');
      if (allGoods.includes(prev)) sel.value = prev;
    }});
    _populateGoodSelects(allGoods);
    _populateRouteSelectors();
  }} catch(ex) {{
    if (tableEl) tableEl.innerHTML = '<p style="color:var(--red)">'+ex.message+'</p>';
  }}
}}

async function submitAlmacenSellFloor(good) {{
  const qty      = parseFloat(document.getElementById('almSellQty_'+good).value)||0;
  const minPrice = parseFloat(document.getElementById('almSellMin_'+good).value)||0;
  if (qty <= 0 || minPrice <= 0) {{ alert('Cantidad y precio deben ser > 0'); return; }}
  try {{
    const r = await fetch('/api/player/sell_floor', {{
      method:'POST', headers:{{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, quantity:qty, min_price:minPrice}}),
    }});
    const d = await r.json();
    if (d.ok) {{ _renderAlmacenPanel(); }}
    else {{ alert(d.error||'Error'); }}
  }} catch(ex) {{ alert(ex.message); }}
}}

async function cancelSellFloor(good) {{
  try {{
    const r = await fetch('/api/player/sell_floor', {{
      method:'DELETE', headers:{{'Content-Type':'application/json'}},
      body: JSON.stringify({{good}}),
    }});
    const d = await r.json();
    if (d.ok) {{ _renderAlmacenPanel(); }}
    else {{ alert(d.error||'Error'); }}
  }} catch(ex) {{ alert(ex.message); }}
}}

/* ── Contracts: load agents for selected good ───────────────────────── */
async function loadContractAgents() {{
  const good = document.getElementById('contractGood').value;
  const sel  = document.getElementById('contractAgent');
  if (!good) return;
  try {{
    const r = await fetch('/api/player/agents_by_good/' + good);
    const d = await r.json();
    if (!d.ok || !d.agents.length) {{
      sel.innerHTML = '<option value="">— sin proveedores disponibles —</option>';
      return;
    }}
    sel.innerHTML = d.agents.map(ag =>
      `<option value="${{ag.id}}">${{ag.name}} (inv:${{ag.inventory.toFixed(0)}} @ ${{ag.ask_price.toFixed(2)}} PoE)</option>`
    ).join('');
    // Pre-fill price field with first agent's ask
    const priceEl = document.getElementById('contractPrice');
    if (priceEl && d.agents[0]) priceEl.value = (d.agents[0].ask_price * 1.05).toFixed(2);
  }} catch(ex) {{ sel.innerHTML = '<option value="">Error: ' + ex.message + '</option>'; }}
}}

async function submitContract() {{
  const good      = document.getElementById('contractGood').value;
  const agent_id  = parseInt(document.getElementById('contractAgent').value);
  const qty       = parseFloat(document.getElementById('contractQty').value)||0;
  const max_price = parseFloat(document.getElementById('contractPrice').value)||0;
  const msg       = document.getElementById('contractMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  if (!good || isNaN(agent_id) || qty <= 0 || max_price <= 0) {{
    msg.textContent = 'Rellena todos los campos.'; msg.className = 'form-msg err'; return;
  }}
  try {{
    const r = await fetch('/api/player/contract', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, agent_id, qty_per_turn: qty, max_price}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '✓ Contrato firmado con ' + (d.contract.agent_name||'proveedor') + '.';
      msg.className = 'form-msg ok';
      _renderContractList(d.player.contracts || []);
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(ex) {{ msg.textContent = ex.message; msg.className = 'form-msg err'; }}
}}

async function cancelContract(cid) {{
  try {{
    const r = await fetch('/api/player/contract/' + cid, {{
      method: 'DELETE', headers: {{'Content-Type':'application/json'}},
    }});
    const d = await r.json();
    if (d.ok) _renderContractList(d.player.contracts || []);
    else alert(d.error || 'Error');
  }} catch(ex) {{ alert(ex.message); }}
}}

function _renderContractList(contracts) {{
  const el = document.getElementById('contractList');
  if (!el) return;
  const active = contracts.filter(c => c.active !== false);
  if (!active.length) {{
    el.innerHTML = '<span style="color:var(--ink-light);font-style:italic;font-size:.82rem">Sin contratos activos.</span>';
    return;
  }}
  el.innerHTML = '<table class="order-table"><thead><tr>' +
    '<th>Bien</th><th>Proveedor</th><th>Cant./turno</th><th>Precio máx.</th><th>Último turno</th><th></th>' +
    '</tr></thead><tbody>' +
    active.map(c => `<tr>
      <td><strong>${{GOOD_NAMES[c.good]||c.good}}</strong></td>
      <td>${{c.agent_name}}</td>
      <td style="text-align:right">${{c.qty_per_turn.toFixed(1)}}</td>
      <td style="text-align:right">${{c.max_price.toFixed(2)}} PoE</td>
      <td style="text-align:right;color:var(--green)">${{c.fulfilled_last_turn > 0 ? '✓ '+c.fulfilled_last_turn.toFixed(1) : '—'}}</td>
      <td><button class="bldg-ctrl-btn" style="background:var(--red);font-size:.68rem"
        onclick="cancelContract(${{c.id}})">✕</button></td>
    </tr>`).join('') +
    '</tbody></table>';
}}

/* ── Logistics routes ───────────────────────────────────────────────── */
function _populateRouteSelectors() {{
  // Populate route source/dest selects with almacén + player buildings
  const buildings = (_playerData && _playerData.buildings) ? _playerData.buildings : [];
  ['routeFrom','routeTo'].forEach(id => {{
    const sel = document.getElementById(id);
    if (!sel) return;
    const prev = sel.value;
    sel.innerHTML = '<option value="almacen">🏦 Almacén personal</option>' +
      buildings.map((b,i) => `<option value="${{b.label}}">${{b.label}}</option>`).join('');
    if ([...sel.options].some(o => o.value === prev)) sel.value = prev;
  }});
}}

async function submitRoute() {{
  const good = document.getElementById('routeGood').value;
  const src  = document.getElementById('routeFrom').value;
  const dst  = document.getElementById('routeTo').value;
  const qty  = parseFloat(document.getElementById('routeQty').value)||0;
  const msg  = document.getElementById('routeMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  if (!good || !src || !dst || qty <= 0) {{
    msg.textContent = 'Rellena todos los campos.'; msg.className = 'form-msg err'; return;
  }}
  if (src === dst) {{
    msg.textContent = 'Origen y destino deben ser distintos.'; msg.className = 'form-msg err'; return;
  }}
  try {{
    const r = await fetch('/api/player/route', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, source: src, dest: dst, qty_per_turn: qty}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '✓ Ruta creada.'; msg.className = 'form-msg ok';
      _renderRouteList(d.player.routes || []);
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(ex) {{ msg.textContent = ex.message; msg.className = 'form-msg err'; }}
}}

async function cancelRoute(rid) {{
  try {{
    const r = await fetch('/api/player/route/' + rid, {{
      method: 'DELETE', headers: {{'Content-Type':'application/json'}},
    }});
    const d = await r.json();
    if (d.ok) _renderRouteList(d.player.routes || []);
    else alert(d.error || 'Error');
  }} catch(ex) {{ alert(ex.message); }}
}}

function _renderRouteList(routes) {{
  const el = document.getElementById('routeList');
  if (!el) return;
  const active = routes.filter(r => r.active !== false);
  if (!active.length) {{
    el.innerHTML = '<span style="color:var(--ink-light);font-style:italic;font-size:.82rem">Sin rutas activas.</span>';
    return;
  }}
  el.innerHTML = '<table class="order-table"><thead><tr>' +
    '<th>Bien</th><th>Origen</th><th>Destino</th><th>Cant./turno</th><th>Movido</th><th></th>' +
    '</tr></thead><tbody>' +
    active.map(r => `<tr>
      <td><strong>${{GOOD_NAMES[r.good]||r.good}}</strong></td>
      <td>${{r.source === 'almacen' ? '🏦 Almacén' : r.source}}</td>
      <td>${{r.dest   === 'almacen' ? '🏦 Almacén' : r.dest}}</td>
      <td style="text-align:right">${{r.qty_per_turn.toFixed(1)}}</td>
      <td style="text-align:right;color:var(--green)">${{r.moved_last_turn > 0 ? '✓ '+r.moved_last_turn.toFixed(1) : '—'}}</td>
      <td><button class="bldg-ctrl-btn" style="background:var(--red);font-size:.68rem"
        onclick="cancelRoute(${{r.id}})">✕</button></td>
    </tr>`).join('') +
    '</tbody></table>';
}}

/* ── Diario P&L panel ───────────────────────────────────────────────── */
let _diarioLoaded = false;

async function _renderDiarioPanel() {{
  const tbody = document.getElementById('diarioBody');
  if (!tbody) return;
  try {{
    const r = await fetch('/api/player/pnl?last=100');
    if (!r.ok) {{ tbody.innerHTML = '<tr><td colspan="5" class="player-no-orders">Error al cargar.</td></tr>'; return; }}
    const d = await r.json();
    const entries = (d.pnl || []).slice().reverse(); // newest first
    if (!entries.length) {{
      tbody.innerHTML = '<tr><td colspan="5" class="player-no-orders">Sin entradas a\xfan.</td></tr>';
      return;
    }}
    tbody.innerHTML = entries.map(e => {{
      const delta = e.gold_delta || 0;
      const deltaCls = delta > 0.01 ? 'd-pos' : (delta < -0.01 ? 'd-neg' : 'd-neu');
      const deltaStr = (delta >= 0 ? '+' : '') + _fmt(delta);
      const inv = Object.entries(e.inventory||{{}}).filter(([,v])=>v>0.01)
        .map(([k,v])=>(GOOD_NAMES[k]||k)+': '+v.toFixed(1)).join(', ') || '\u2014';
      return '<tr>' +
        '<td>T'+e.turn+'</td>' +
        '<td style="text-align:right">'+_fmt(e.gold||0)+'</td>' +
        '<td class="'+deltaCls+'">'+deltaStr+'</td>' +
        '<td style="font-size:.76rem">'+inv+'</td>' +
        '<td style="text-align:right">'+(e.reputation||0).toFixed(1)+'</td>' +
      '</tr>';
    }}).join('');
  }} catch(ex) {{
    tbody.innerHTML = '<tr><td colspan="5" class="player-no-orders">'+ex.message+'</td></tr>';
  }}
}}

async function submitBuyBuilding() {{
  const chain  = document.getElementById('buildChain').value;
  const stage  = document.getElementById('buildStage').value;
  const budget = parseFloat(document.getElementById('buildBudget').value) || 0;
  const msg    = document.getElementById('buildMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/building', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{building_type: stage+':'+chain, budget}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 ' + d.building.label + ' adquirida! Oro restante: ' + d.player.gold.toFixed(2) + ' PoE';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerStats(d.player);
      _renderPlayerBuildings(d.player);
      _renderConstruirPanel();
      _renderEmpresasPanel();
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function submitSetWorkers(idx) {{
  const workers = parseInt(document.getElementById('bldgWorkers_' + idx).value);
  const msg = document.getElementById('bldgCtrlMsg_' + idx);
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/building/' + idx + '/workers', {{
      method: 'PATCH', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{workers}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Trabajadores \u2192 ' + d.workers + ' (m\xe1x. ' + d.worker_cap + ')';
      msg.className = 'form-msg ok';
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function submitSetPrice(idx, good) {{
  const price = parseFloat(document.getElementById('bldgPrice_' + idx + '_' + good).value);
  const msg   = document.getElementById('bldgCtrlMsg_' + idx);
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/building/' + idx + '/price', {{
      method: 'PATCH', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{good, price}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Precio ' + (GOOD_NAMES[good]||good) + ' \u2192 ' + price + ' PoE';
      msg.className = 'form-msg ok';
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

/* ── Flota panel ─────────────────────────────────────────────────────────── */
let _fleetMeta = {{}};

async function _renderFlotaPanel() {{
  try {{
    const r = await fetch('/api/player/fleet');
    if (!r.ok) return;
    const d = await r.json();
    _fleetMeta = d;
    const el = document.getElementById('shipDeedPrice');
    if (el) el.textContent = d.ship_price || '?';
    const el2 = document.getElementById('shipCap');
    if (el2) el2.textContent = d.capacity || '?';
    const el3 = document.getElementById('shipTransit');
    if (el3) el3.textContent = d.transit_turns || '?';

    const ships = d.ships || [];
    const cardsEl = document.getElementById('fleetCards');
    if (cardsEl) {{
      if (!ships.length) {{
        cardsEl.innerHTML = '<div style="color:var(--ink-light);font-size:.85rem;font-style:italic">Sin barcos. Compra una brigantina abajo.</div>';
      }} else {{
        // Port labels matching config.EXPORT_PORTS keys
        const PORT_LABELS = {{
          portobelo:'Portobelo', havana:'La Habana', veracruz:'Veracruz',
          lima:'Lima', sevilla:'Sevilla',
        }};
        cardsEl.innerHTML = ships.map(s => {{
          const cls   = s.status === 'at_sea' ? 'ship-status-at_sea' : 'ship-status-docked';
          const lbl   = s.status === 'at_sea' ? '\u26f5 En alta mar' : '\u2693 En puerto';
          let cargo;
          if (s.status === 'at_sea' && s.cargo_good) {{
            const destLabel = PORT_LABELS[s.destination] || (s.destination || 'destino');
            const multStr   = s.price_mult ? ' (\xd7'+s.price_mult.toFixed(2)+')' : '';
            cargo = '\u2192 '+destLabel+multStr+'<br>' +
              'Carga: '+(GOOD_NAMES[s.cargo_good]||s.cargo_good)+' \xd7 '+s.cargo_qty+'<br>' +
              'Regresa turno '+s.return_turn;
          }} else {{
            cargo = 'Capacidad: '+s.capacity+' u.';
          }}
          const proc = s.last_proceeds > 0
            ? '<div style="color:var(--green);font-size:.75rem">\xdaltima venta: +'+s.last_proceeds.toFixed(1)+' PoE</div>' : '';
          return '<div class="ship-card"><div class="ship-name">\u26f5 '+s.name+'</div>' +
            '<div class="'+cls+'">'+lbl+'</div>' +
            '<div style="font-size:.75rem;margin-top:.2rem">'+cargo+'</div>'+proc+'</div>';
        }}).join('');
      }}
    }}
    const shipSel = document.getElementById('dispatchShipSel');
    if (shipSel) {{
      const docked = ships.filter(s => s.status === 'docked');
      shipSel.innerHTML = docked.length
        ? docked.map(s => '<option value="'+s.id+'">'+s.name+'</option>').join('')
        : '<option value="">— Sin barcos en puerto —</option>';
    }}
    _updateDispatchInfo();
  }} catch(e) {{ console.warn('_renderFlotaPanel:', e.message); }}
}}

// Port config mirrored from config.EXPORT_PORTS for client-side estimation
const EXPORT_PORTS_JS = {{
  portobelo: {{transit: 3,  mult: 1.20}},
  havana:    {{transit: 4,  mult: 1.25}},
  veracruz:  {{transit: 6,  mult: 1.35}},
  lima:      {{transit: 10, mult: 1.50}},
  sevilla:   {{transit: 14, mult: 1.65}},
}};

function _updateDispatchInfo() {{
  const good = (document.getElementById('dispatchGood') || {{}}).value;
  const qty  = parseFloat((document.getElementById('dispatchQty') || {{}}).value) || 0;
  const port = (document.getElementById('dispatchPort') || {{}}).value || 'portobelo';
  const el   = document.getElementById('dispatchInfo');
  if (!el || !good) return;
  const portInfo = EXPORT_PORTS_JS[port] || {{transit: 5, mult: 1.30}};
  // Use last market price from Mercado data or FOB fallback
  const fobPrice = (_lastMercadoData && _lastMercadoData.prices && _lastMercadoData.prices[good])
    || FOB_PRICES[good] || 0;
  if (fobPrice > 0 && qty > 0) {{
    const est = (qty * fobPrice * portInfo.mult).toFixed(1);
    el.textContent = 'Precio FOB \xd7'+portInfo.mult.toFixed(2)+' \u2248 '+est
      +' PoE estimados en '+portInfo.transit+' turnos';
  }} else {{
    el.textContent = 'Avanza un turno para ver precio estimado.';
  }}
}}

async function submitBuyShip() {{
  const name = (document.getElementById('shipName') || {{}}).value || '';
  const msg  = document.getElementById('shipBuyMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  try {{
    const r = await fetch('/api/player/ship', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{name: name.trim()}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      msg.textContent = '\u2713 Brigantina \xab' + d.ship.name + '\xbb comprada! Oro: ' + d.player.gold.toFixed(1) + ' PoE';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerStats(d.player);
      _renderFlotaPanel();
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

async function submitDispatch() {{
  const ship_id     = parseInt((document.getElementById('dispatchShipSel') || {{}}).value);
  const good        = (document.getElementById('dispatchGood') || {{}}).value;
  const qty         = parseFloat((document.getElementById('dispatchQty') || {{}}).value);
  const destination = (document.getElementById('dispatchPort') || {{}}).value || 'portobelo';
  const msg         = document.getElementById('dispatchMsg');
  msg.textContent = ''; msg.className = 'form-msg';
  if (!ship_id || !good || isNaN(qty) || qty <= 0) {{
    msg.textContent = 'Selecciona un barco, un bien, una cantidad y un puerto destino.';
    msg.className = 'form-msg err'; return;
  }}
  try {{
    const r = await fetch('/api/player/dispatch', {{
      method: 'POST', headers: {{'Content-Type':'application/json'}},
      body: JSON.stringify({{ship_id, good, qty, destination}}),
    }});
    const d = await r.json();
    if (d.ok) {{
      const portInfo  = EXPORT_PORTS_JS[destination] || {{}};
      const portLabel = (document.getElementById('dispatchPort').selectedOptions[0]?.text || destination).split(' — ')[0];
      msg.textContent = '\u2713 ' + d.ship.name + ' zarp\xf3 hacia ' + portLabel
        + ' con ' + qty + ' u. de ' + (GOOD_NAMES[good]||good)
        + '! Regresa turno ' + d.ship.return_turn + '.';
      msg.className = 'form-msg ok';
      _playerData = d.player;
      _renderPlayerStats(d.player);
      _renderFlotaPanel();
    }} else {{ msg.textContent = d.error || 'Error.'; msg.className = 'form-msg err'; }}
  }} catch(e) {{ msg.textContent = e.message; msg.className = 'form-msg err'; }}
}}

/* ── Standing orders table with cancel buttons ───────────────────────────── */
function _renderPlayerOrders_NEW(p) {{
  const buys  = p.standing_buys  || [];
  const sells = p.standing_sells || [];
  const rows  = [];
  buys.forEach(o => {{
    const gn = GOOD_NAMES[o.good] || o.good;
    rows.push('<tr><td><strong>'+gn+'</strong></td><td><span class="order-badge badge-buy">Compra</span></td>' +
      '<td style="text-align:right">'+(o.qty||o.quantity||0).toFixed(0)+' u./t</td>' +
      '<td style="text-align:right">\u2264 '+(o.max_price||0).toFixed(2)+' PoE</td>' +
      '<td><button class="bldg-ctrl-btn" style="background:var(--red)" onclick="cancelBuyOrderDirect(\\''+o.good+'\\')">&#x2715;</button></td></tr>');
  }});
  sells.forEach(o => {{
    const gn = GOOD_NAMES[o.good] || o.good;
    rows.push('<tr><td><strong>'+gn+'</strong></td><td><span class="order-badge badge-sell">Piso venta</span></td>' +
      '<td style="text-align:right">'+(o.qty||o.quantity||0).toFixed(0)+' u./t</td>' +
      '<td style="text-align:right">\u2265 '+(o.min_price||0).toFixed(2)+' PoE</td>' +
      '<td><button class="bldg-ctrl-btn" style="background:var(--red)" onclick="cancelSellFloorDirect(\\''+o.good+'\\')">&#x2715;</button></td></tr>');
  }});
  const tbody = document.getElementById('playerOrdersBody');
  if (tbody) tbody.innerHTML = rows.length ? rows.join('') :
    '<tr><td colspan="5" class="player-no-orders">Sin \xf3rdenes permanentes activas.</td></tr>';
}}

async function cancelBuyOrderDirect(good) {{
  const r = await fetch('/api/player/buy_order', {{
    method:'DELETE', headers:{{'Content-Type':'application/json'}},
    body: JSON.stringify({{good}}),
  }});
  const d = await r.json();
  if (d.ok) {{ _playerData = d.player; _renderPlayerOrders_NEW(d.player); }}
}}
async function cancelSellFloorDirect(good) {{
  const r = await fetch('/api/player/sell_floor', {{
    method:'DELETE', headers:{{'Content-Type':'application/json'}},
    body: JSON.stringify({{good}}),
  }});
  const d = await r.json();
  if (d.ok) {{ _playerData = d.player; _renderPlayerOrders_NEW(d.player); }}
}}

</script>
</body>
</html>
"""


# ── Agent map positions (F2.1) ────────────────────────────────────────────────
_agent_map_positions: dict = {}

def _build_agent_positions(agents: list) -> dict:
    """Assign a stable (col, row) map position to each agent by name."""
    merchant_i = casa_i = bodega_i = 0
    positions: dict = {}
    for ag in agents:
        ag_type = ag.get("agent_type", "casa").lower()
        if ag_type == "merchant":
            positions[ag["name"]] = _city_map.agent_start_coord("merchant", merchant_i)
            merchant_i += 1
        elif ag_type == "bodega":
            positions[ag["name"]] = _city_map.agent_start_coord("bodega", bodega_i)
            bodega_i += 1
        else:
            positions[ag["name"]] = _city_map.agent_start_coord("casa", casa_i)
            casa_i += 1
    return positions


# ── Flask routes ──────────────────────────────────────────────────────────────

# ── Spectator view + agent brain (spectate.py, cerebro/) ─────────────────────
import spectate as _spectate
_spectate.init(app, lambda: _sim)


@app.route('/')
def index():
    return GAME_HTML


@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve pixel-art assets (tileset.png, characters.png) from static/."""
    return send_from_directory(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'),
        filename,
    )


@app.route('/api/map')
def get_city_map():
    """Serve the city tile-map JSON."""
    return jsonify(_city_map.snapshot())


@app.route('/log')
def get_log():
    """Return current simulation log (all turns)."""
    if _sim is None:
        import glob
        logs = sorted(glob.glob('logs/run_*.txt'))
        if logs:
            import json as _json
            with open(logs[-1]) as f:
                return jsonify([_json.loads(l) for l in f])
        return jsonify([])
    return jsonify(_sim.get_log())


@app.route('/end_run', methods=['POST'])
def end_run():
    """Save the current simulation log to disk (txt + html) and return the file paths."""
    import glob as _glob
    import datetime as _dt
    if _sim is None:
        return jsonify({"error": "Simulación no iniciada"}), 503
    logs_dir  = os.path.join(_ROOT, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    ts        = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    with _spectate._step_lock:                   # never a world half way through a turn (QA re-check 2026-12-04, 1)
        n_turns   = len(_sim.log)
        seed      = getattr(_sim, "seed", 1700)
        base_name = f"run_{ts}_s{seed}_t{n_turns}"
        txt_path  = os.path.join(logs_dir, base_name + ".txt")
        html_path = os.path.join(logs_dir, base_name + ".html")
        try:
            _sim.export_txt(txt_path)
        except Exception as e:
            return jsonify({"ok": False, "error": f"export_txt: {e}"}), 500
        try:
            _sim.export_html(html_path)
        except Exception as e:
            html_path = None   # txt saved successfully; html failed non-fatally
        folder = _recorder.checkpoint("Guardar log") if _recorder else None   # the record as it stands; the game goes on
    return jsonify({"ok": True, "txt": txt_path, "html": html_path, "turns": n_turns, "folder": folder})


def scenario_for(start: str, scenario: Optional[str] = None) -> str:
    """The roster of houses a run plays: --scenario when given; else cartagena_1600 for the 1586 start (Daniel,
    2026-12-04: the default roster keeps the 1650/1780 houses, which sell to nobody local and went 12-26 bankrupt
    in 146 turns, against 2-6 on cartagena_1600; _crew_scratch TRACE_2026-12-04_bankruptcies_1586), default for 1600."""
    if scenario:
        return scenario
    return "cartagena_1600" if str(start) == "1586" else "default"


def finish_on_exit() -> None:
    """At exit (Ctrl+C, docker compose down): finish the run's record.  It waits for a turn under way, so the world it
    writes is a whole turn and not one half run, and for an ending already being written (--turns reached) to end; and
    it ignores further Ctrl+C and stop signals while it writes (QA 2026-12-04, D1-D3)."""
    import signal
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, signal.SIG_IGN)
        except (ValueError, OSError):            # not the main thread (tests), or not a signal this system has
            pass
    if _recorder is None:
        return
    with _spectate._step_lock:
        _recorder.finish("server stopped")


def port_in_use(port: int) -> bool:
    """Something already answers on 127.0.0.1:port (on Windows a second server can hold the same port, and the older
    one answers: 2026-12-04, a forgotten server showed the 1600 city to a 1586 run)."""
    import socket as _socket
    with _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", int(port))) == 0


@app.route('/turn', methods=['POST'])
def advance_turn():
    """Advance the simulation by one turn and return the turn log."""
    if _sim is None:
        return jsonify({"error": "Simulation not started"}), 503
    with _spectate._step_lock:                   # one turn at a time, and no view of a turn half run (QA 2026-12-04, 5)
        if _spectate.max_turns is not None and int(_sim.turn or 0) >= _spectate.max_turns:
            if _recorder:
                _recorder.finish("turns reached")
            return jsonify({"error": "La partida terminó en el turno {} (--turns)".format(_sim.turn), "ended": True}), 409
        turn_log = _sim.run_turn()
        if _recorder:
            _recorder.turn(turn_log, _spectate._ashes_state() or None)
    return jsonify({"ok": True, "turn_log": turn_log})


@app.route('/directives', methods=['GET'])
def get_directives():
    if _sim is None:
        return jsonify({"error": "Not started"}), 503
    return jsonify({
        "directives": _sim.directives.to_dict(),
        "summary":    _sim.directives.trade_policy.summary(),
    })


@app.route('/directives', methods=['POST'])
def set_directives():
    if _sim is None:
        return jsonify({"error": "Not started"}), 503
    body = request.get_json(silent=True)
    if body is None:
        return jsonify({"error": "Invalid JSON"}), 400
    try:
        directives = PlayerDirectives.from_dict(body)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422
    _sim.set_directives(directives)
    return jsonify({
        "status":     "applied",
        "directives": directives.to_dict(),
        "summary":    directives.trade_policy.summary(),
    })


@app.route('/api/fleets')
def get_fleets():
    """Return fleet positions for Caribbean map overlay."""
    if _sim is None:
        return jsonify([])
    snapshot = _sim.fleet_manager.snapshot()
    return jsonify(snapshot)


# ── Phase B.1/B.2: Player API endpoints ──────────────────────────────────────

def _require_player():
    """Helper: returns (player, None) or (None, error_response)."""
    if _sim is None:
        return None, (jsonify({"error": "Simulaci\u00f3n no iniciada"}), 503)
    if _sim.player is None:
        return None, (jsonify({"error": "No hay jugador activo"}), 404)
    return _sim.player, None


@app.route('/api/player/state', methods=['GET'])
def player_state():
    player, err = _require_player()
    if err: return err
    return jsonify(player.to_dict())


@app.route('/api/player/market', methods=['GET'])
def player_market():
    player, err = _require_player()
    if err: return err
    return jsonify(player.market_snapshot(_sim.market))


@app.route('/api/market/snapshot', methods=['GET'])
def market_snapshot():
    if _sim is None:
        return jsonify({"error": "Simulaci\u00f3n no iniciada"}), 503
    from resources import RESOURCES
    # Build agent_id → name lookup (includes player if active)
    _agent_names = {ag.id: ag.name for ag in _sim.agents}
    if _sim.player:
        _agent_names[_sim.player.id] = _sim.player.name
    _agent_names[-1] = "Mercado"   # foreign import source
    result = {}
    for good in RESOURCES:
        buys = [
            {"buyer": bo.buyer_name, "quantity": round(bo.quantity,2),
             "remaining": round(bo.remaining,2), "max_price": round(bo.max_price,2),
             "persistent": bo.is_persistent}
            for bo in _sim.market.buy_orders if bo.good == good and bo.remaining > 0.01
        ]
        sells = [
            {"seller": _agent_names.get(oe.agent_id, f"agente-{oe.agent_id}"),
             "quantity": round(oe.quantity,2),
             "ask_price": round(oe.ask_price,2)}
            for oe in _sim.market.sell_orders if oe.resource == good and oe.quantity > 0.01
        ]
        last_price = _sim.market.last_price.get(good)
        if buys or sells or last_price is not None:
            result[good] = {
                "buy_orders":  sorted(buys,  key=lambda x: -x["max_price"]),
                "sell_orders": sorted(sells, key=lambda x:  x["ask_price"]),
                "last_price":  round(last_price, 3) if last_price else None,
            }
    return jsonify(result)


@app.route('/api/player/buy_order', methods=['POST'])
def player_post_buy_order():
    player, err = _require_player()
    if err: return err
    body = request.get_json(silent=True) or {}
    good = body.get("good",""); quantity = float(body.get("quantity",0)); max_price = float(body.get("max_price",0))
    if not good or quantity <= 0 or max_price <= 0:
        return jsonify({"error": "Faltan campos: good, quantity (>0), max_price (>0)"}), 400
    from resources import RESOURCES
    if good not in RESOURCES:
        return jsonify({"error": f"Bien desconocido: {good}"}), 400
    player.post_buy_order(_sim.market, good, quantity, max_price)
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/buy_order', methods=['DELETE'])
def player_cancel_buy_order():
    player, err = _require_player()
    if err: return err
    body = request.get_json(silent=True) or {}
    good = body.get("good","")
    if not good: return jsonify({"error": "Falta campo: good"}), 400
    player.cancel_buy_order(_sim.market, good)
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/sell_floor', methods=['POST'])
def player_set_sell_floor():
    player, err = _require_player()
    if err: return err
    body = request.get_json(silent=True) or {}
    good = body.get("good",""); quantity = float(body.get("quantity",0)); min_price = float(body.get("min_price",0))
    if not good or quantity <= 0 or min_price <= 0:
        return jsonify({"error": "Faltan campos: good, quantity (>0), min_price (>0)"}), 400
    from resources import RESOURCES
    if good not in RESOURCES:
        return jsonify({"error": f"Bien desconocido: {good}"}), 400
    player.set_sell_floor(good, quantity, min_price)
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/sell_floor', methods=['DELETE'])
def player_cancel_sell_floor():
    player, err = _require_player()
    if err: return err
    body = request.get_json(silent=True) or {}
    good = body.get("good","")
    if not good: return jsonify({"error": "Falta campo: good"}), 400
    player.cancel_sell_floor(good)
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/pnl', methods=['GET'])
def player_pnl():
    player, err = _require_player()
    if err: return err
    log  = player.pnl_log
    last = request.args.get("last", type=int)
    if last and last > 0: log = log[-last:]
    return jsonify({"pnl": log, "total_entries": len(player.pnl_log)})


@app.route('/api/player/inventory', methods=['GET'])
def player_inventory():
    """Return player's personal inventory enriched with current market prices."""
    player, err = _require_player()
    if err: return err
    items = []
    for good, qty in player.inventory.items():
        if qty < 0.01:
            continue
        market_price = _sim.market.last_price.get(good, 0.0) if _sim else 0.0
        base_price   = cfg.FOB_PRICES.get(good, market_price)
        items.append({
            "good":         good,
            "name":         GOOD_NAMES.get(good, good),
            "qty":          round(qty, 2),
            "base_price":   round(base_price, 2),
            "market_price": round(market_price, 3),
            "est_value":    round(qty * market_price, 2),
        })
    total_value = round(sum(it["est_value"] for it in items), 2)
    standing_sells = [
        {
            "good":      o.good,
            "name":      GOOD_NAMES.get(o.good, o.good),
            "qty":       round(o.qty, 2),
            "min_price": round(o.min_price, 2),
        }
        for o in player.standing_sells
    ]
    return jsonify({
        "ok":            True,
        "items":         items,          # frontend reads d.items
        "inventory":     items,          # keep for backwards compat
        "total_value":   total_value,
        "standing_sells": standing_sells,
    })


# ── Player building controls ────────────────────────────────────────────

@app.route('/api/player/building/<int:idx>/workers', methods=['PATCH'])
def player_set_workers(idx):
    player, err = _require_player()
    if err: return err
    body   = request.get_json(silent=True) or {}
    target = body.get("workers")
    if target is None:
        return jsonify({"error": "Falta campo: workers"}), 400
    target = int(target)
    pb_list = player.buildings
    if idx < 0 or idx >= len(pb_list):
        return jsonify({"error": f"Edificio {idx} no encontrado"}), 404
    pb    = pb_list[idx]
    agent = pb.agent
    for bldg in getattr(agent, "buildings", []):
        bldg.player_worker_target = target
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/building/<int:idx>/workers/reset', methods=['POST'])
def player_reset_workers(idx):
    player, err = _require_player()
    if err: return err
    pb_list = player.buildings
    if idx < 0 or idx >= len(pb_list):
        return jsonify({"error": f"Edificio {idx} no encontrado"}), 404
    pb    = pb_list[idx]
    agent = pb.agent
    for bldg in getattr(agent, "buildings", []):
        bldg.player_worker_target = None
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/building/<int:idx>/price', methods=['PATCH'])
def player_set_price(idx):
    player, err = _require_player()
    if err: return err
    body      = request.get_json(silent=True) or {}
    good      = body.get("good", "")
    price_val = body.get("price")
    if not good or price_val is None:
        return jsonify({"error": "Faltan campos: good, price"}), 400
    price_val = float(price_val)
    pb_list = player.buildings
    if idx < 0 or idx >= len(pb_list):
        return jsonify({"error": f"Edificio {idx} no encontrado"}), 404
    pb    = pb_list[idx]
    agent = pb.agent
    for bldg in getattr(agent, "buildings", []):
        bldg.player_price_targets[good] = price_val
    return jsonify({"ok": True, "player": player.to_dict()})


@app.route('/api/player/building', methods=['POST'])
def player_buy_building():
    player, err = _require_player()
    if err: return err
    body      = request.get_json(silent=True) or {}
    btype     = body.get("building_type", "")
    budget    = float(body.get("budget", 200))
    if not btype:
        return jsonify({"error": "Falta campo: building_type"}), 400
    try:
        pb = player.add_player_building(_sim, btype, operating_budget=budget)
        return jsonify({"ok": True, "building": pb.to_dict(), "player": player.to_dict()})
    except (KeyError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400


# -- Player fleet endpoints ---------------------------------------------------

@app.route('/api/player/ship', methods=['POST'])
def player_buy_ship():
    player, err = _require_player()
    if err: return err
    body = request.get_json(silent=True) or {}
    name = body.get("name", "")
    try:
        ship = player.buy_ship(name)
        return jsonify({"ok": True, "ship": ship, "player": player.to_dict()})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route('/api/player/dispatch', methods=['POST'])
def player_dispatch():
    player, err = _require_player()
    if err: return err
    body        = request.get_json(silent=True) or {}
    ship_id     = body.get("ship_id")
    good        = body.get("good", "")
    qty         = body.get("qty", 0.0)
    destination = body.get("destination", "portobelo")
    if ship_id is None or not good or not qty:
        return jsonify({"error": "Faltan campos: ship_id, good, qty"}), 400
    try:
        ship = player.dispatch_ship(
            int(ship_id), good, float(qty),
            _sim.turn, destination=destination,
        )
        return jsonify({"ok": True, "ship": ship, "player": player.to_dict()})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route('/api/player/ports', methods=['GET'])
def player_ports():
    """Return available export ports for the fleet dispatch UI."""
    from config import EXPORT_PORTS
    return jsonify({
        k: {"label": v["label"], "transit_turns": v["transit_turns"],
            "price_mult": v["price_mult"]}
        for k, v in EXPORT_PORTS.items()
    })


# ── Contracts ─────────────────────────────────────────────────────────────────

@app.route('/api/player/agents_by_good/<good>', methods=['GET'])
def agents_by_good(good):
    """Return NPC agents that currently hold or produce `good`."""
    if _sim is None:
        return jsonify({"error": "Simulación no iniciada"}), 503
    from resources import RESOURCES, BASE_PRICES
    if good not in RESOURCES:
        return jsonify({"error": f"Bien desconocido: {good}"}), 400
    results = []
    for ag in _sim.agents:
        if getattr(ag, "bankrupt", False):
            continue
        qty  = getattr(ag, "inventory", {}).get(good, 0.0)
        ask  = getattr(ag, "ask_prices", {}).get(good,
               _sim.market.last_price.get(good, BASE_PRICES.get(good, 0.0)))
        prod = getattr(ag, "production_this_turn", {}).get(good, 0.0)
        if qty > 0.1 or prod > 0.1:
            results.append({
                "id":         ag.id,
                "name":       ag.name,
                "inventory":  round(qty, 1),
                "ask_price":  round(ask, 2),
                "produced":   round(prod, 1),
                "archetype":  getattr(getattr(ag, "profile", None), "archetype", ""),
            })
    results.sort(key=lambda x: -x["inventory"])
    return jsonify({"ok": True, "agents": results, "good": good})


@app.route('/api/player/contract', methods=['POST'])
def player_add_contract():
    player, err = _require_player()
    if err: return err
    body       = request.get_json(silent=True) or {}
    good       = body.get("good", "")
    agent_id   = body.get("agent_id")
    qty        = float(body.get("qty_per_turn", 0))
    max_price  = float(body.get("max_price", 0))
    if not good or agent_id is None or qty <= 0 or max_price <= 0:
        return jsonify({"error": "Faltan campos: good, agent_id, qty_per_turn, max_price"}), 400
    from resources import RESOURCES
    if good not in RESOURCES:
        return jsonify({"error": f"Bien desconocido: {good}"}), 400
    # Look up agent name
    agent_map  = {a.id: a for a in _sim.agents}
    agent      = agent_map.get(int(agent_id))
    if agent is None:
        return jsonify({"error": f"Agente {agent_id} no encontrado"}), 404
    contract = player.add_contract(good, int(agent_id), agent.name, qty, max_price)
    return jsonify({"ok": True, "contract": contract, "player": player.to_dict()})


@app.route('/api/player/contract/<int:cid>', methods=['DELETE'])
def player_cancel_contract(cid):
    player, err = _require_player()
    if err: return err
    ok = player.cancel_contract(cid)
    if not ok:
        return jsonify({"error": f"Contrato {cid} no encontrado"}), 404
    return jsonify({"ok": True, "player": player.to_dict()})


# ── Logistics routes ───────────────────────────────────────────────────────────

@app.route('/api/player/route', methods=['POST'])
def player_add_route():
    player, err = _require_player()
    if err: return err
    body  = request.get_json(silent=True) or {}
    good   = body.get("good", "")
    source = body.get("source", "almacen")
    dest   = body.get("dest",   "almacen")
    qty    = float(body.get("qty_per_turn", 0) or 0)

    if not good or qty <= 0:
        return jsonify({"error": "Faltan campos: good, qty_per_turn"}), 400
    if source == dest:
        return jsonify({"error": "Origen y destino deben ser distintos"}), 400

    # Resolve building names for display
    def _bldg_name(ref):
        if ref == "almacen":
            return "Almacén personal"
        for b in player.buildings:
            if getattr(b, "label", None) == ref or str(getattr(b, "id", None)) == str(ref):
                return b.label
        return ref

    route = player.add_route(
        direction     = f"{source}→{dest}",
        good          = good,
        qty_per_turn  = qty,
        building_id   = None,
        building_name = _bldg_name(dest) if source == "almacen" else _bldg_name(source),
    )
    # Store source/dest directly on the route dict for the JS renderer
    route["source"] = source
    route["dest"]   = dest
    return jsonify({"ok": True, "route": route, "player": player.to_dict()})


@app.route('/api/player/route/<int:rid>', methods=['DELETE'])
def player_cancel_route(rid):
    player, err = _require_player()
    if err: return err
    ok = player.cancel_route(rid)
    if not ok:
        return jsonify({"error": f"Ruta {rid} no encontrada"}), 404
    return jsonify({"ok": True, "player": player.to_dict()})


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    from player import ARCHETYPES
    p = argparse.ArgumentParser(description="Cartagena 1600 — play server")
    p.add_argument("--player",    default=None,          help='Player name, e.g. "Don Diego"')
    p.add_argument("--archetype", default="comerciante",
                   choices=list(ARCHETYPES.keys()),
                   help="Starting archetype: hacendado | comerciante | artesano | pescador | contrabandista")
    p.add_argument("--gold",   type=float, default=None, help="Override starting gold")
    p.add_argument("--port",   type=int,   default=5000, help="HTTP port (default 5000)")
    p.add_argument("--host",   default="127.0.0.1",
                   help="Address to listen on (default 127.0.0.1, this machine only). The Docker container uses "
                        "0.0.0.0; compose.yaml publishes it on the host's 127.0.0.1 only (docs/DOCKER.md)")
    p.add_argument("--turns",  type=int,   default=200,  help="Max turns before sim ends")
    p.add_argument("--seed",   type=int,   default=1700, help="Random seed")
    p.add_argument("--spectate", action="store_true",
                   help="Open the stream-ready spectator view (/spectate) instead of the game UI")
    p.add_argument("--no-browser", action="store_true", help="Do not open a browser window")
    p.add_argument("--map", default="standard",
                   help="Map shown in the spectator view: standard, or a plan map in studio/maps (cartagena_real)")
    p.add_argument("--start", default="1600", choices=["1600", "1586"],
                   help="1586: the city after Drake's fire (config.START_1586_THIRDS), shown on the real map's 1586 "
                        "layer unless --map says otherwise; 1600: the standing city (default)")
    p.add_argument("--scenario", default=None, choices=sorted(cfg.SCENARIO_CONFIGS),
                   help="Roster of houses (config.SCENARIO_CONFIGS). Default: cartagena_1600 with --start 1586, "
                        "else default")
    args = p.parse_args()
    args.scenario = scenario_for(args.start, args.scenario)

    # Another server already answering on this port would take the browser's requests: on Windows two servers can
    # hold one port, and the older one answers (2026-12-04: a forgotten server showed the 1600 city to a 1586 run).
    if port_in_use(args.port):
        print(f"\n  ERROR: something is already serving http://127.0.0.1:{args.port}.")
        print(f"  Stop it first (PowerShell: Get-NetTCPConnection -LocalPort {args.port} -State Listen | "
              f"Select OwningProcess; then Stop-Process -Id <id>), or use --port <another>.\n")
        sys.exit(1)

    if args.start == "1586":
        cfg.START_1586_THIRDS = True
        if args.map == "standard":
            args.map = "cartagena_real"
    _spectate.use_map(args.map)

    # Boot simulation
    from engine import SimEngine
    _sim = SimEngine(seed=args.seed, scenario=args.scenario)

    # Add player if --player given
    if args.player:
        kw = {"name": args.player, "archetype": args.archetype}
        if args.gold is not None:
            kw["starting_gold"] = args.gold
        _sim.add_player(**kw)
        arch_label = ARCHETYPES[args.archetype]["label"]
        print(f"  Jugador: {args.player!r}  [{arch_label}]  {ARCHETYPES[args.archetype]['starting_gold'] if args.gold is None else args.gold:.0f} PoE")
    else:
        print("  Sin jugador — arranca sin Casa del jugador. Usa --player \"Nombre\" para entrar.")

    print(f"  Semilla: {args.seed}  |  Puerto: {args.port}  |  Arranque: {args.start}  |  Escenario: {args.scenario}  |  Mapa: {args.map}")

    # The run's record: logs/runs/<stamp>_s<seed>_<start>/, written every turn and finished at the end (run_record.py)
    import run_record
    _brain = _spectate.brain()
    _recorder = run_record.RunRecorder(
        _sim, {"argv": sys.argv[1:], "start": args.start, "scenario": args.scenario, "map": args.map, "spectate": args.spectate,
               "player": args.player, "archetype": args.archetype if args.player else None, "max_turns": args.turns,
               "provider": _brain.status().get("provider"), "model": _brain.status().get("model")},
        thoughts=lambda: _brain.thoughts_since(0), brain_status=_brain.status)
    _spectate.on_turn = _recorder.turn
    _spectate.on_end = _recorder.finish
    _spectate.max_turns = args.turns
    atexit.register(finish_on_exit)
    # SIGTERM (docker compose down / docker stop, Ctrl+C on `docker compose up`) ends Python without running atexit, so
    # the record above would never be finished (seen 2026-12-04: exit 143, no "Partida guardada"). Exit normally instead;
    # a second SIGTERM while the record is written is ignored (QA 2026-12-04, D3).
    import signal

    def _on_sigterm(signum, frame):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        sys.exit(0)
    signal.signal(signal.SIGTERM, _on_sigterm)
    print(f"  Cerebro: {_brain.status().get('provider')}  |  Turnos: hasta {args.turns}  |  Parar: Ctrl+C (guarda todo)")
    # 127.0.0.1, not localhost: on Windows "localhost" tries IPv6 first and waits about 2 s on every request
    # before it falls back to the IPv4 address the server listens on (measured 2026-12-04).
    _open_url = f"http://127.0.0.1:{args.port}" + ("/spectate" if args.spectate else "")
    print(f"  Abriendo {_open_url} ...")
    print(f"  Vista espectador (OBS): http://127.0.0.1:{args.port}/spectate")
    import threading, webbrowser
    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(_open_url)).start()
    app.run(debug=False, host=args.host, port=args.port)
