# -*- coding: utf-8 -*-
# c1600/server/play_server.py  –  Cartagena | Interactive Game Server
#
# Launch:
#   python c1600/server/play_server.py                          # default scenario
#   python c1600/server/play_server.py --scenario frontier      # frontier scenario
#   python play_server.py --start 1586 --spectate  # the city after Drake's fire (scenario cartagena_1600)
#   python play_server.py --seed 1700 --port 5000
#
# Or via main.py:
#   python runs/main.py --play --scenario frontier

import os, sys, json, threading, webbrowser, argparse, atexit, datetime
from typing import Optional

from c1600 import ROOT as _ROOT
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from flask import Flask, jsonify, request, render_template_string, send_from_directory
from flask_cors import CORS
from c1600.sim import config as cfg
from c1600.sim.engine import SimEngine
from c1600.systems.trade_policy import PlayerDirectives, TradePolicy
from c1600.orders import player_gates
from c1600.map import city_map as _city_map

app  = Flask(__name__, static_folder=os.path.join(_ROOT, 'static'))   # static/ is at the repository root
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
    "water":"Agua",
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
from c1600.houses.player import building_prices as _building_prices
_BUILD_CATALOGUE_JS = json.dumps(_building_prices(), ensure_ascii=True)

# The game page lives in static/game.html (moved out of this file 2026-12-21, docs/project/PARTITION_PLAN.md,
# phase 5). It is read once, at import, and each @@NAME@@ in it gets the value of _NAME above, as the f-string
# that held it did. Its styles and script are static/game.css and static/game.js, served as they are; the
# filled values are declared in the page's first <script>, which runs before game.js.
_GAME_PAGE_VALUES = {
    "TARIFF_ROWS": _TARIFF_ROWS,
    "ALCABALA_ROWS": _ALCABALA_ROWS,
    "FOB_JSON": _FOB_JSON,
    "CHAINS_JSON": _CHAINS_JSON,
    "NAMES_JSON": _NAMES_JSON,
    "MARKUP": _MARKUP,
    "ALCABALA_DEFAULTS_JSON": _ALCABALA_DEFAULTS_JSON,
    "BUILD_CATALOGUE_JS": _BUILD_CATALOGUE_JS,
}


def _game_page() -> str:
    with open(os.path.join(_ROOT, "static", "game.html"), encoding="utf-8") as f:
        page = f.read()
    for name, value in _GAME_PAGE_VALUES.items():
        page = page.replace("@@%s@@" % name, format(value, ""))
    return page


GAME_HTML = _game_page()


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
from c1600.server import spectate as _spectate
_spectate.init(app, lambda: _sim)


@app.route('/')
def index():
    return GAME_HTML


@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve pixel-art assets (tileset.png, characters.png) from static/."""
    return send_from_directory(
        os.path.join(_ROOT, 'static'),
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
        _spectate.flush_view()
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
    # Ruling A4: tax, tariffs and spending are the Governor's verbs; the player's routes pass the gates.
    ok, gate, msg, _ = player_gates.directives(_sim, _sim.player)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 403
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

def _json_body() -> dict:
    """The request's JSON object, or {} for anything else (a list, a number, bad JSON)."""
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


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
    from c1600.sim.resources import RESOURCES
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
    body = _json_body()
    good = body.get("good","")
    ok, gate, msg, val = player_gates.buy_order(_sim, player, good, body.get("quantity"), body.get("max_price"))
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
    quantity, max_price = val
    player.post_buy_order(_sim.market, good, quantity, max_price)
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


@app.route('/api/player/buy_order', methods=['DELETE'])
def player_cancel_buy_order():
    player, err = _require_player()
    if err: return err
    body = _json_body()
    good = body.get("good","")
    ok, gate, msg, _v = player_gates.cancel(_sim, player, "buy_order", good)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), (400 if gate == "shape" else 404)
    player.cancel_buy_order(_sim.market, good)
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


@app.route('/api/player/sell_floor', methods=['POST'])
def player_set_sell_floor():
    player, err = _require_player()
    if err: return err
    body = _json_body()
    good = body.get("good","")
    ok, gate, msg, val = player_gates.sell_floor(_sim, player, good, body.get("quantity"), body.get("min_price"))
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
    quantity, min_price = val
    player.set_sell_floor(good, quantity, min_price)
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


@app.route('/api/player/sell_floor', methods=['DELETE'])
def player_cancel_sell_floor():
    player, err = _require_player()
    if err: return err
    body = _json_body()
    good = body.get("good","")
    ok, gate, msg, _v = player_gates.cancel(_sim, player, "sell_floor", good)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), (400 if gate == "shape" else 404)
    player.cancel_sell_floor(good)
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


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
    body   = _json_body()
    target = body.get("workers")
    if target is None:
        return jsonify({"error": "Falta campo: workers"}), 400
    ok, gate, msg, target = player_gates.workers(_sim, player, idx, target)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), (404 if gate == "standing" else 422)
    agent = player.buildings[idx].agent
    for bldg in getattr(agent, "buildings", []):
        bldg.player_worker_target = target
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


@app.route('/api/player/building/<int:idx>/workers/reset', methods=['POST'])
def player_reset_workers(idx):
    player, err = _require_player()
    if err: return err
    ok, gate, msg, _v = player_gates.cancel(_sim, player, "workers", idx)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 404
    pb    = player.buildings[idx]
    agent = pb.agent
    for bldg in getattr(agent, "buildings", []):
        bldg.player_worker_target = None
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


@app.route('/api/player/building/<int:idx>/price', methods=['PATCH'])
def player_set_price(idx):
    player, err = _require_player()
    if err: return err
    body      = _json_body()
    good      = body.get("good", "")
    price_val = body.get("price")
    if not good or price_val is None:
        return jsonify({"error": "Faltan campos: good, price"}), 400
    if idx < 0 or idx >= len(player.buildings):
        return jsonify({"error": f"Edificio {idx} no encontrado"}), 404
    ok, gate, msg, price_val = player_gates.price(_sim, player, idx, good, price_val)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
    agent = player.buildings[idx].agent
    for bldg in getattr(agent, "buildings", []):
        bldg.player_price_targets[good] = price_val
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


@app.route('/api/player/building', methods=['POST'])
def player_buy_building():
    player, err = _require_player()
    if err: return err
    body      = _json_body()
    btype     = body.get("building_type", "")
    ok, gate, msg, budget = player_gates.building(_sim, player, btype, body.get("budget", 200))
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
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
    body = _json_body()
    ok, gate, msg, name = player_gates.ship(_sim, player, body.get("name", ""))
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
    try:
        ship = player.buy_ship(name)
        return jsonify({"ok": True, "message": msg, "ship": ship, "player": player.to_dict()})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route('/api/player/dispatch', methods=['POST'])
def player_dispatch():
    player, err = _require_player()
    if err: return err
    body        = _json_body()
    ship_id     = body.get("ship_id")
    good        = body.get("good", "")
    qty         = body.get("qty", 0.0)
    destination = body.get("destination")           # no default: the gate refuses a voyage with no port
    if ship_id is None:
        return jsonify({"error": "Falta campo: ship_id"}), 400
    ok, gate, msg, val = player_gates.dispatch(_sim, player, ship_id, good, qty, destination)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
    ship_id, qty, destination = val
    try:
        ship = player.dispatch_ship(
            ship_id, good, qty,
            _sim.turn, destination=destination,
        )
        return jsonify({"ok": True, "message": msg, "ship": ship, "player": player.to_dict()})
    except (TypeError, ValueError, OverflowError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.route('/api/player/ports', methods=['GET'])
def player_ports():
    """Return available export ports for the fleet dispatch UI."""
    from c1600.sim.config import EXPORT_PORTS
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
    from c1600.sim.resources import RESOURCES, BASE_PRICES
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
    body       = _json_body()
    good       = body.get("good", "")
    agent_id   = body.get("agent_id")
    if agent_id is None:
        return jsonify({"error": "Falta campo: agent_id"}), 400
    # Look up agent name (before the gate: what the gate records as passed is then applied)
    agent_map  = {a.id: a for a in _sim.agents}
    try:
        agent  = agent_map.get(int(agent_id))
    except (TypeError, ValueError, OverflowError):
        agent  = None
    if agent is None:
        return jsonify({"error": f"Agente {agent_id} no encontrado"}), 404
    ok, gate, msg, val = player_gates.contract(_sim, player, good, body.get("qty_per_turn"), body.get("max_price"))
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 422
    qty, max_price = val
    contract = player.add_contract(good, int(agent_id), agent.name, qty, max_price)
    return jsonify({"ok": True, "message": msg, "contract": contract, "player": player.to_dict()})


@app.route('/api/player/contract/<int:cid>', methods=['DELETE'])
def player_cancel_contract(cid):
    player, err = _require_player()
    if err: return err
    ok, gate, msg, _v = player_gates.cancel(_sim, player, "contract", cid)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 404
    player.cancel_contract(cid)
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


# ── Logistics routes ───────────────────────────────────────────────────────────

@app.route('/api/player/route', methods=['POST'])
def player_add_route():
    player, err = _require_player()
    if err: return err
    body  = _json_body()
    good   = body.get("good", "")
    source = body.get("source", "almacen")
    dest   = body.get("dest",   "almacen")
    ok, gate, msg, qty = player_gates.route(_sim, player, good, body.get("qty_per_turn"), source, dest)
    if not ok:
        places = gate == "shape" and (not (player_gates.place(source) and player_gates.place(dest)) or source == dest)
        return jsonify({"error": msg, "gate": gate}), (400 if places else 422)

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
    return jsonify({"ok": True, "message": msg, "route": route, "player": player.to_dict()})


@app.route('/api/player/route/<int:rid>', methods=['DELETE'])
def player_cancel_route(rid):
    player, err = _require_player()
    if err: return err
    ok, gate, msg, _v = player_gates.cancel(_sim, player, "route", rid)
    if not ok:
        return jsonify({"error": msg, "gate": gate}), 404
    player.cancel_route(rid)
    return jsonify({"ok": True, "message": msg, "player": player.to_dict()})


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    from c1600.houses.player import ARCHETYPES
    p = argparse.ArgumentParser(description="Cartagena 1600 — play server")
    p.add_argument("--player",    default=None,          help='Player name, e.g. "Don Diego"')
    p.add_argument("--archetype", default="comerciante",
                   choices=list(ARCHETYPES.keys()),
                   help="Starting archetype: hacendado | comerciante | artesano | pescador | contrabandista")
    p.add_argument("--gold",   type=float, default=None, help="Override starting gold")
    p.add_argument("--port",   type=int,   default=5000, help="HTTP port (default 5000)")
    p.add_argument("--host",   default="127.0.0.1",
                   help="Address to listen on (default 127.0.0.1, this machine only). The Docker container uses "
                        "0.0.0.0; compose.yaml publishes it on the host's 127.0.0.1 only (docs/project/DOCKER.md)")
    p.add_argument("--turns",  type=int,   default=200,  help="Max turns before sim ends")
    p.add_argument("--seed",   type=int,   default=1700, help="Random seed")
    p.add_argument("--speed",  type=float, default=None,
                   help="Seconds per turn for the spectator page this opens (its ?speed=; the page's own default is 12)")
    p.add_argument("--spectate", action="store_true",
                   help="Open the stream-ready spectator view (/spectate) instead of the game UI")
    p.add_argument("--no-browser", action="store_true", help="Do not open a browser window")
    p.add_argument("--memory", default=None, metavar="FILE",
                   help="Load the cast houses' memory from a memory.json of the same world at the same turn (refused otherwise)")
    p.add_argument("--map", default="standard",
                   help="Map shown in the spectator view: standard, or a plan map in studio/maps (cartagena_real)")
    p.add_argument("--start", default="1600", choices=["1600", "1586"],
                   help="1586: the city after Drake's fire (config.START_1586_THIRDS), shown on the real map's 1586 "
                        "layer unless --map says otherwise; 1600: the standing city (default)")
    p.add_argument("--scenario", default=None, choices=sorted(cfg.SCENARIO_CONFIGS),
                   help="Roster of houses (config.SCENARIO_CONFIGS). Default: cartagena_1600 with --start 1586, "
                        "else default")
    args = p.parse_args()
    if args.speed is not None and not (3 <= args.speed <= 600):
        p.error("--speed: de 3 a 600 segundos por turno")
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
    from c1600.sim.engine import SimEngine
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
    from c1600.server import run_record
    _brain = _spectate.brain()
    if args.memory:
        _loaded = _brain.load_memory(args.memory, world={"turn": _sim.turn, "seed": args.seed, "scenario": args.scenario})
        print(f"  Memoria: {len(_loaded)} casas recuperadas de {args.memory}" if _loaded
              else f"  Memoria: no se carga {args.memory} ({getattr(_brain, 'memory_refused', '') or 'nada que cargar'})")
    _recorder = run_record.RunRecorder(
        _sim, {"argv": sys.argv[1:], "start": args.start, "scenario": args.scenario, "map": args.map, "spectate": args.spectate,
               "player": args.player, "archetype": args.archetype if args.player else None, "max_turns": args.turns,
               "provider": _brain.status().get("provider"), "model": _brain.status().get("model")},
        thoughts=lambda: _brain.thoughts_since(0), brain_status=_brain.status,
        brain_report=getattr(_brain, "run_report", None), brain_memory=getattr(_brain, "memory_state", None))
    _spectate.on_turn = _recorder.turn
    _spectate.on_end = _recorder.finish
    # What the spectator view is told each turn, kept so the run can be watched again with no simulation:
    # python play_server.py --replay <the run's folder> (c1600/server/replay.py)
    from c1600.server import replay as _replay
    _spectate.view_record = _replay.ViewWriter(
        os.path.join(_recorder.folder, _replay.FILE),
        {"seed": args.seed, "start": args.start, "scenario": args.scenario, "map": args.map})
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
    if args.spectate and args.speed:
        _open_url += f"?speed={args.speed:g}"
    print(f"  Abriendo {_open_url} ...")
    print(f"  Vista espectador (OBS): http://127.0.0.1:{args.port}/spectate")
    import threading, webbrowser
    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(_open_url)).start()
    app.run(debug=False, host=args.host, port=args.port)
