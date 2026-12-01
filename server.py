from flask import Flask, jsonify, request
from flask_cors import CORS
import json

from trade_policy import PlayerDirectives

# Placeholder replaced by the actual SimEngine instance via set_sim_engine()
sim_engine = None

app = Flask(__name__)
CORS(app)


def set_sim_engine(engine):
    global sim_engine
    sim_engine = engine


# ---------------------------------------------------------------------------
# GET /data  — full simulation log (existing)
# ---------------------------------------------------------------------------

@app.route('/data')
def data():
    if sim_engine:
        live_data = sim_engine.get_log()
        return jsonify(live_data)
    else:
        # Fallback: serve last saved log when engine not running
        import glob, os
        logs = sorted(glob.glob('logs/run_*.txt'))
        if logs:
            with open(logs[-1], 'r') as f:
                log_data = [json.loads(line) for line in f]
            return jsonify(log_data)
        return jsonify([])


# ---------------------------------------------------------------------------
# POST /directives  — player sets trade/fiscal policy
# ---------------------------------------------------------------------------

@app.route('/directives', methods=['POST'])
def set_directives():
    """
    Accept a JSON body with player policy overrides and apply them to the
    running simulation from the next turn onward.

    Expected JSON shape (all fields optional):
    {
        "import_tariffs":    {"clothing": 0.30, "rum": 0.15},
        "export_tariffs":    {},
        "tax_rate_override": 0.05,
        "spending_caps":     {"guards": 15.0}
    }

    Returns the validated, applied directives so the UI can confirm.
    """
    if sim_engine is None:
        return jsonify({"error": "Simulation engine not initialised"}), 503

    body = request.get_json(silent=True)
    if body is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    try:
        directives = PlayerDirectives.from_dict(body)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422

    sim_engine.set_directives(directives)
    return jsonify({
        "status":     "applied",
        "directives": directives.to_dict(),
        "summary":    directives.trade_policy.summary(),
    })


# ---------------------------------------------------------------------------
# GET /directives  — read current player directives
# ---------------------------------------------------------------------------

@app.route('/directives', methods=['GET'])
def get_directives():
    """Return the currently active player directives."""
    if sim_engine is None:
        return jsonify({"error": "Simulation engine not initialised"}), 503
    return jsonify({
        "directives": sim_engine.directives.to_dict(),
        "summary":    sim_engine.directives.trade_policy.summary(),
    })


# ---------------------------------------------------------------------------
# GET /state  — latest turn snapshot
# ---------------------------------------------------------------------------

@app.route('/state')
def get_state():
    """Return the most recent turn log entry plus turn count."""
    if sim_engine is None:
        return jsonify({"error": "Simulation engine not initialised"}), 503
    log = sim_engine.get_log()
    latest = log[-1] if log else {}
    return jsonify({
        "turn":  len(log),
        "state": latest,
    })


# ---------------------------------------------------------------------------
# POST /turn  — advance one simulation turn
# ---------------------------------------------------------------------------

@app.route('/turn', methods=['POST'])
def advance_turn():
    """
    Run one simulation turn and return the resulting log entry.
    Player should POST /directives first if they want to change policy.
    """
    if sim_engine is None:
        return jsonify({"error": "Simulation engine not initialised"}), 503
    turn_log = sim_engine.run_turn()
    return jsonify({"ok": True, "turn_log": turn_log})


# ---------------------------------------------------------------------------
# POST /import  — governor purchases goods from foreign market
# ---------------------------------------------------------------------------

@app.route('/import', methods=['POST'])
def governor_import():
    """
    Purchase goods directly from foreign markets at FOB × markup × (1+tariff).
    Body: { "good": "rum", "quantity": 150 }
    """
    if sim_engine is None:
        return jsonify({"error": "Simulation engine not initialised"}), 503
    body = request.get_json(silent=True) or {}
    good     = body.get("good", "")
    quantity = int(body.get("quantity", 100))
    result   = sim_engine.governor_import(good, quantity)
    return jsonify(result)


# ---------------------------------------------------------------------------
# GET /full_log  — complete simulation log (all turns)
# ---------------------------------------------------------------------------

@app.route('/full_log')
def full_log():
    """Return the full turn log array (may be large)."""
    if sim_engine is None:
        return jsonify([])
    return jsonify(sim_engine.get_log())


def run_server(host="127.0.0.1", port=5000):
    app.run(host=host, port=port, debug=False)

