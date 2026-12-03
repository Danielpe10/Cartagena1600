# -*- coding: utf-8 -*-
"""tools/seat_play.py -- play one house in the spectator view, with cards (docs/GAME_CONCEPT.md, step H5, first cut).

    python tools/seat_play.py                                   # Casa Aguirre; opens http://localhost:5000/play
    python tools/seat_play.py --house "Compañía de Algodón"
    python tools/seat_play.py --neighbours "Obraje de Getsemaní,Compañía de Algodón"    # a local model plays those houses

/play is static/spectate.html as it is, with static/seat.js added: the city on screen, and a desk
of cards over it. The turn advances when the person seals the desk. No file of the spectator view
is changed: this host adds its routes to the same Flask app and takes over the step route.
"""
import argparse, contextlib, io, json, os, sys, threading, time, webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "cerebro"))

from flask import jsonify, request, Response

S = {"sim": None, "brain": None, "mod": None, "aa": None, "name": "", "hood": None, "hood_seen": 0,
     "pending": None, "decided": False, "last": None, "hood_secs": 0.0, "said": []}

TITLES = {"PRICE": "Cambiar el precio", "DUMP": "Liquidar existencias", "HIRE": "Tomar brazos", "FIRE": "Despedir brazos",
          "STOCK": "Insumo en almacén", "GREMIO": "Proponer un gremio", "JOIN": "Entrar al gremio", "LEAVE": "Salir del gremio",
          "GIFT": "Hacer un regalo", "SMUGGLE": "Contrabando", "DENOUNCE": "Denunciar una casa", "STAND": "Presentarse al Cabildo",
          "VOTE": "Votar", "PETITION": "Pedir al Gobernador", "REPAY": "Pagar una deuda", "DEMAND": "Reclamar una deuda",
          "FORGIVE": "Perdonar una deuda", "TASA": "Moción: tasa", "BREAK": "Moción: romper un gremio",
          "NOMINATE": "Moción: licencia", "AYE": "Votar sí", "NAY": "Votar no"}
NUMBER_KEYS = ("pct", "n", "floor", "amount", "level", "rate")


def cards(help_lines):
    """The orders open to the house, each as a card: the engine's own example is the order."""
    out = []
    for line in help_lines or []:
        t = line.strip()
        if not t.startswith("{"):
            continue
        try:
            order, end = json.JSONDecoder().raw_decode(t)
        except ValueError:
            continue
        verb = order.get("verb")
        if not verb or verb == "HOLD":
            continue
        inner = order.get("petition") if isinstance(order.get("petition"), dict) else order
        key = next((k for k in NUMBER_KEYS if isinstance(inner.get(k), (int, float)) and not isinstance(inner.get(k), bool)), None)
        out.append({"verb": verb, "title": TITLES.get(verb, verb), "order": order, "note": t[end:].strip(),
                    "number": key, "needs_house": "house" in order or any(isinstance(v, str) and v.startswith("<") for v in order.values())})
    return out


def log(kind, **row):
    """One line per event of the sitting, in logs/ (what the person did, what the gates said, what the neighbours said)."""
    if not S.get("log"):
        return
    row = dict(at=time.strftime("%H:%M:%S"), kind=kind, turn=getattr(S["sim"], "turn", None), **row)
    with open(S["log"], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, default=str) + chr(10))


def step():
    """One turn of the city, then the brief for the person's seat."""
    import spectate
    sim, aa, mod = S["sim"], S["aa"], S["mod"]
    aa.expire(sim, sim.turn)
    with contextlib.redirect_stdout(io.StringIO()):
        tl = sim.run_turn()
    plaza = spectate.brain()
    plaza.submit(tl)
    S["said"] = []
    if S["hood"] is not None:
        t0 = time.time()
        S["hood"].submit(tl)
        for t in S["hood"].thoughts_since(S["hood_seen"]):
            S["hood_seen"] = t["id"]
            if t.get("source") == "offline":
                continue
            S["said"].append({"name": t["name"], "voice": t["voice"], "action": t["action"]})
            with plaza._lock:                            # the neighbours speak in the plaza too
                t2 = dict(t, id=plaza._next_id)
                plaza._next_id += 1
                plaza.thoughts.append(t2)
        S["hood_secs"] = time.time() - t0
    import seat_desk
    sp, city, text, schema = seat_desk.brief(S["brain"], mod, tl, S["name"])
    S["pending"] = None if sp is None else {"sp": sp, "city": city, "schema": schema, "tl": tl}
    S["decided"] = False
    me = next((a for a in tl.get("agents") or [] if a.get("name") == S["name"]), {})
    log("turn", score=(sp or {}).get("_score"), gold=me.get("gold"), neighbours_secs=round(S["hood_secs"], 1), said=S["said"],
        letters_waiting=[{"id": m["id"], "from": m["from"], "terms": m["terms_text"], "words": m["words"]} for m in sim.messages.offers_to(S["name"])],
        to_me=[e for e in (tl.get("messages") or {}).get("events") or [] if e.get("to") == S["name"]],
        chronicle=tl.get("chronicle") or [])
    return tl


def _decision(body):
    import seat_desk
    p = S["pending"]
    orders = [o for o in (body.get("orders") or []) if isinstance(o, dict)]
    msgs = []
    letters = [str(x) for x in (body.get("letters") or []) if str(x).strip()]
    if letters:
        d, err = seat_desk.plain_words("; ".join(letters), S["name"], S["sim"], p["sp"])
        if d is None:
            return None, None, err
        orders, msgs = orders + d["orders"], d["messages"]
    return orders, msgs, ""


def add_routes(app):
    import spectate, seat_desk, relations, people

    @app.route("/play")
    def play_page():
        with open(os.path.join(ROOT, "static", "spectate.html"), encoding="utf-8") as fh:
            html = fh.read()
        html = html.replace("</body>", '<script src="/static/seat.js?v={}"></script>\n</body>'.format(int(time.time())))
        return Response(html, mimetype="text/html", headers={"Cache-Control": "no-store"})

    def seat_step():
        since = request.args.get("since", 0, type=int)
        with spectate._step_lock:
            tl = step()
            return jsonify(spectate._build_state(tl, since))
    app.view_functions["spectate.spectate_step"] = seat_step        # the turn belongs to the desk now

    @app.route("/api/seat/state")
    def seat_state():
        sim, mod, name, p = S["sim"], S["mod"], S["name"], S["pending"]
        if p is None:
            return jsonify({"fallen": True, "house": name, "turn": sim.turn})
        tl, sp = p["tl"], p["sp"]
        hh = (tl.get("people") or {}).get("households") or {}
        rank = seat_desk._worth_rank(tl, mod)
        me = next((a for a in tl.get("agents") or [] if a.get("name") == name), {})
        mine = set(seat_desk._makes(me, mod))
        letters = []
        for m in sim.messages.offers_to(name):
            hd = (hh.get(m["from"]) or {}).get("head") or {}
            letters.append({"id": m["id"], "from": m["from"], "terms": m["terms_text"], "words": m["words"],
                            "head": "{}, {} años".format(hd.get("name", ""), hd.get("age", "")) if hd else ""})
        news = []
        for e in (tl.get("messages") or {}).get("events") or []:
            if e.get("to") != name:
                continue
            if e.get("kind") == "SAY":
                news.append('{} escribe: "{}"'.format(e["from"], e.get("words", "")))
            elif e.get("kind") == "OUTCOME":
                news.append("{} responde a tu oferta ({}): {}".format(e["from"], e.get("terms_text", ""), e.get("outcome", "")))
        houses = []
        for a in sorted((a for a in tl.get("agents") or [] if not a.get("bankrupt")), key=lambda a: rank[a["name"]][0]):
            n = a["name"]
            h = hh.get(n) or {}
            hd = h.get("head") or {}
            makes = seat_desk._makes(a, mod)
            houses.append({"name": n, "rank": rank[n][0], "me": n == name,
                           "head": hd.get("name", ""), "age": hd.get("age", ""), "temper": hd.get("temper", ""),
                           "to_marry": [{"name": c["name"], "sex": c["sex"], "age": c["age"]} for c in h.get("children") or []
                                        if not c["married"] and c["age"] >= (18 if c["sex"] == "m" else 15)],
                           "makes": makes, "rival": n != name and bool(mine & set(makes))})
        return jsonify({
            "house": name, "turn": p["city"]["turn"], "score": sp.get("_score", ""), "gold": round(float(me.get("gold", 0.0)), 0),
            "good": sp.get("_good_en", ""), "decided": S["decided"], "last": S["last"],
            "household": people.household_lines(tl.get("people") or {}, name)[1:],
            "letters": letters, "news": news,
            "dealings": relations.lines_for(tl.get("relations") or {}, name, limit=6)[1:],
            "cards": cards(sp.get("_orders_help")), "options": sp.get("_options") or [],
            "houses": houses, "chronicle": tl.get("chronicle") or [], "said": S["said"],
            "max_orders": S["aa"].MAX_ORDERS, "max_letters": S["aa"].MAX_MESSAGES, "hood_secs": round(S["hood_secs"], 0)})

    @app.route("/api/seat/preview", methods=["POST"])
    def seat_preview():
        p = S["pending"]
        if p is None:
            return jsonify({"error": "la casa ha caído"}), 409
        orders, msgs, err = _decision(request.get_json(silent=True) or {})
        if orders is None:
            return jsonify({"error": err}), 422
        if not orders and not msgs:
            return jsonify({"results": []})
        with spectate._step_lock:
            seen = S["brain"].on_preview(S["name"], orders, p["city"]["turn"], msgs)
        res = [{"ok": bool(r["applied"]), "text": r["text"], "message": r["message"]} for r in seen]
        log("preview", orders=orders, letters=msgs, results=res)
        return jsonify({"results": res})

    @app.route("/api/seat/decide", methods=["POST"])
    def seat_decide():
        p = S["pending"]
        if p is None:
            return jsonify({"error": "la casa ha caído"}), 409
        if S["decided"]:
            return jsonify({"error": "esta vuelta ya está sellada"}), 409
        body = request.get_json(silent=True) or {}
        orders, msgs, err = _decision(body)
        if orders is None:
            return jsonify({"error": err}), 422
        got = {"plan": str(body.get("plan") or "KEEP"), "avoid": "", "orders": orders, "action": "", "messages": msgs,
               "expect": "", "mood": "calculador", "voice": str(body.get("say") or "")}
        with spectate._step_lock:
            t = seat_desk.take(S["brain"], p["sp"], p["city"], S["name"], got, p["schema"])
        S["decided"] = True
        S["last"] = {"turn": t["turn"], "action": t["action"], "ok": bool(t["action_applied"]), "result": t["action_result"]}
        log("decide", orders=orders, letters=msgs, raw_letters=body.get("letters"), result=S["last"])
        return jsonify(S["last"])


def main():
    ap = argparse.ArgumentParser(description="Play one house in the spectator view.")
    ap.add_argument("--house", default="Casa Aguirre")
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--port", type=int, default=5000)
    ap.add_argument("--map", default="cartagena_real", help="the map on screen: cartagena_real (the reworked city) or standard")
    ap.add_argument("--neighbours", default="", help="houses a local model plays, separated by commas")
    ap.add_argument("--local", default="http://127.0.0.1:8090", help="the local model server (OpenAI-compatible)")
    ap.add_argument("--local-model", default="llama-3.1-8b")
    ap.add_argument("--every", type=int, default=2)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass

    import seat_desk
    sim, brain, mod, aa, name = seat_desk.setup(args.house, args.seed, args.scenario)
    S.update(sim=sim, brain=brain, mod=mod, aa=aa, name=name)
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    S["log"] = os.path.join(ROOT, "logs", "seat_play_{}.jsonl".format(time.strftime("%Y%m%d_%H%M%S")))
    log("start", house=name, seed=args.seed, scenario=args.scenario, map=args.map, neighbours=args.neighbours, model=args.local_model)
    print("  This sitting is written to {}".format(S["log"]))
    if args.neighbours.strip():
        S["hood"], cast = seat_desk.neighbours_brain(sim, mod, aa, [h for h in args.neighbours.split(",") if h.strip()],
                                                     args.local, args.local_model, args.seed, args.every)
        print("  Played by the local model: {}".format(", ".join(cast)))

    with contextlib.redirect_stdout(io.StringIO()):
        import play_server, spectate
    play_server._sim = sim
    spectate.use_map(args.map)
    plaza = mod.Cerebro(provider="offline")              # the plaza talks; it gives no orders to anyone
    plaza.on_action = None
    spectate._brain = plaza
    add_routes(play_server.app)
    with spectate._step_lock:
        step()                                           # the first turn, so the desk opens with a briefing
    url = "http://localhost:{}/play".format(args.port)
    print("  You hold the seat of {}. Open {}".format(name, url))
    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    play_server.app.run(debug=False, port=args.port, threaded=True)


if __name__ == "__main__":
    main()
