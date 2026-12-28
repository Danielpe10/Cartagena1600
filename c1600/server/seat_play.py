# -*- coding: utf-8 -*-
"""c1600/server/seat_play.py -- play one house in the spectator view, with cards (docs/world/GAME_CONCEPT.md, step H5, first cut).

    python tools/seat_play.py                                   # Casa Aguirre; opens http://localhost:5000/play
    python tools/seat_play.py --house "Compañía de Algodón"
    python tools/seat_play.py --neighbours "Obraje de Getsemaní,Compañía de Algodón"    # a local model plays those houses
    python tools/seat_play.py --view 3d                         # the desk over the 3D view (/play3d)
    python tools/seat_play.py --start 1600                      # the 1600 city instead of the city after Drake's fire

/play is static/spectate.html as it is, with static/seat.js added: the city on screen, and a desk
of cards over it. /play3d is the same desk over the 3D view (static/vista3d.html; docs/view/VISTA_PLAN.md F):
the eye keeps to the house's own head. A new game starts in 1586, after Drake's fire (Act I); a continued
game keeps the start it was saved with (a save from before the start was kept counts as 1600). The turn advances when the person seals the desk. No file of the spectator view
is changed: this host adds its routes to the same Flask app and takes over the step route.
"""
import argparse, contextlib, io, json, os, sys, threading, time, webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import jsonify, request, Response

S = {"sim": None, "brain": None, "mod": None, "aa": None, "name": "", "hood": None, "hood_seen": 0,
     "pending": None, "decided": False, "last": None, "hood_secs": 0.0, "said": [],
     "ledgers": None, "fallen": "", "end_turn": 96, "save": "", "resumed": "", "log": "",
     "series": {},           # the short series for the small charts, a point a turn, saved with the desk (T5)
     "orders": []}           # the seat's book of orders: one entry a turn, kept for the whole game and saved with the desk (SEAT_STORY_PLAN, T3)

def log(kind, **row):
    """One line per event of the sitting, in logs/ (what the person did, what the gates said, what the neighbours said)."""
    if not S.get("log"):
        return
    row = dict(at=time.strftime("%H:%M:%S"), kind=kind, turn=getattr(S["sim"], "turn", None), **row)
    with open(S["log"], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, default=str) + chr(10))


def fall(tl):
    """Why the person's house is lost, or ''. A steward keeping it for a son under age is not a fall."""
    name = S["name"]
    me = next((a for a in tl.get("agents") or [] if a.get("name") == name), None)
    if me is None or me.get("bankrupt"):
        return "La casa quebró: la caja no alcanzó para sus deudas."
    h = ((tl.get("people") or {}).get("households") or {}).get(name) or {}
    if h.get("held_by"):
        return "Murió la cabeza sin hijo que heredara: la casa pasó a la familia de {}.".format(h["held_by"])
    return ""


def favours(tl):
    sim = S["sim"]
    return {a["name"]: sim.politics.favour(a["name"], sim.turn) for a in tl.get("agents") or []}


def keep():
    """Write the game to disk: the city (the engine's own save) and, beside it, what the desk keeps."""
    path = S.get("save")
    if not path:
        return
    try:
        S["sim"].save(path)
        side = {"house": S["name"], "seed": S.get("seed"), "town": S["town"].to_dict() if S.get("town") else None,
                "turn": S["sim"].turn, "end_turn": S["end_turn"], "start": S.get("start", "1600"), "ledgers": S["ledgers"].to_dict(),
                "last": S["last"], "orders": S["orders"], "series": S["series"], "fallen": S["fallen"], "saved": time.strftime("%Y-%m-%d %H:%M:%S")}
        with open(path + ".desk.json", "w", encoding="utf-8") as fh:
            json.dump(side, fh, ensure_ascii=False)
    except Exception as e:                                   # a save that fails must not stop the game
        log("save_failed", error=str(e)[:300])


def open_turn(tl):
    """The brief for the person's seat on this turn's city (after a turn, or after loading a game)."""
    from c1600.server import seat_desk, seat_sheets
    S["ledgers"].absorb(tl)
    mine = next((a for a in tl.get("agents") or [] if a.get("name") == S["name"]), None)
    if S["orders"] and S["orders"][-1]["turn"] < int(tl.get("turn") or 0):          # the turn the last orders were given for has run
        seat_sheets.close(S["orders"][-1], mine)
    if mine:                                                                        # a point more in the house's series
        from c1600.server import spectate
        market = tl.get("market") or {}
        S["series"] = seat_sheets.tick(S["series"], int(tl.get("turn") or 0), mine, (spectate._house_room(mine, int(tl.get("turn") or 0)) or {}).get("buildings"),
                                       {k: S["mod"]._price_of(market, k) for k in market}, tl.get("trades"))
    S["fallen"] = S["fallen"] or fall(tl)
    sp, city, text, schema = (None, None, "", None) if S["fallen"] else seat_desk.brief(S["brain"], S["mod"], tl, S["name"])
    if sp is None and not S["fallen"]:
        S["fallen"] = "La casa quebró: la caja no alcanzó para sus deudas."
    S["pending"] = {"sp": sp or {}, "city": city, "schema": schema, "tl": tl}
    S["decided"] = False
    return sp


def over():
    return bool(S["fallen"]) or S["sim"].turn >= S["end_turn"]


def works_open():
    """The seat's open works by the building's name, for a refusal that should say when the work ends: {"works":
    {"sastrería": {"kind": "repair", "left": 1}}} (read from the house's buildings; nothing is written)."""
    from c1600.systems import obras
    ag = next((x for x in S["sim"].agents if x.name == S["name"]), None)
    out = {}
    for b in getattr(ag, "buildings", None) or []:
        w = obras.open_work(b)
        if isinstance(w, dict):
            out[obras.place_of(b)] = {"kind": w.get("kind"), "left": w.get("turns_left")}
    return {"works": out}


def step():
    """One turn of the city, then the brief for the person's seat."""
    from c1600.server import spectate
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
    if S.get("town") is not None:                    # the rule-played houses act of their own accord
        S["town"].act(tl, S.get("sent"))
        S["sent"] = None
    sp = open_turn(tl)
    keep()
    me = next((a for a in tl.get("agents") or [] if a.get("name") == S["name"]), {})
    log("turn", fallen=S["fallen"], ledgers=[(r["name"], r["value"], r["rank"]) for r in S["ledgers"].standing(tl, mod, S["name"], favours(tl))], score=(sp or {}).get("_score"), gold=me.get("gold"), neighbours_secs=round(S["hood_secs"], 1), said=S["said"],
        letters_waiting=[{"id": m["id"], "from": m["from"], "terms": m["terms_text"], "words": m["words"]} for m in sim.messages.offers_to(S["name"])],
        town=(S["town"].did if S.get("town") else []),
        to_me=[e for e in (tl.get("messages") or {}).get("events") or [] if e.get("to") == S["name"]],
        chronicle=tl.get("chronicle") or [])
    return tl


def _decision(body):
    from c1600.server import seat_desk
    p = S["pending"]
    orders = [o for o in (body.get("orders") or [])[:10] if isinstance(o, dict)]
    msgs = []
    letters = [str(x)[:400] for x in (body.get("letters") or [])[:10] if str(x).strip()]
    if letters:
        d, err = seat_desk.plain_words("; ".join(letters), S["name"], S["sim"], p["sp"])
        if d is None:                                        # the reader's own error is for a developer (in the sitting log)
            log("letters_unread", letters=letters, error=err)
            return None, None, "El escribano no entiende esa carta: quítala y vuelve a escribirla."
        orders, msgs = orders + d["orders"], d["messages"]
    return orders, msgs, ""


def add_routes(app):
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024         # a desk's decision is a few hundred bytes
    from c1600.server import seat_desk, seat_cards, seat_sheets, spectate; from c1600.systems import relations; from c1600.systems import people
    from c1600.sim import config

    def with_desk(page, script="seat.js"):
        with open(os.path.join(ROOT, "static", page), encoding="utf-8") as fh:
            html = fh.read()
        tags = "".join('<script src="/static/{}?v={}"></script>\n'.format(f, int(time.time())) for f in script.split(","))
        html = html.replace("</body>", tags + "</body>")
        return Response(html, mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/play")
    def play_page():
        return with_desk("spectate.html")

    @app.route("/play3d")
    def play3d_page():
        return with_desk("vista3d.html", "seat/places.js,seat/dock.js")     # the seat's screen (docs/view/SEAT_UI_PLAN.md): the city stays in view

    def seat_step():
        since = request.args.get("since", 0, type=int)
        with spectate._step_lock:
            still = over() or not S["decided"]                   # no turn after the end, none before the desk is sealed
            tl = S["pending"]["tl"] if still else step()
            return jsonify(spectate._build_state(tl, since))
    app.view_functions["spectate.spectate_step"] = seat_step        # the turn belongs to the desk now

    @app.before_request
    def this_machine_only():
        """The desk is for the person at this machine: no other site's page, no other host name, and no
        route of the old game UI that moves the city or the Governor behind the desk's back."""
        from urllib.parse import urlparse
        if (request.host or "").rsplit(":", 1)[0] not in ("localhost", "127.0.0.1"):
            return jsonify({"error": "solo desde esta máquina"}), 403
        origin = request.headers.get("Origin")
        if origin and urlparse(origin).netloc != request.host:
            return jsonify({"error": "solo desde la propia página del juego"}), 403
        if request.method != "GET" and (request.path in ("/turn", "/end_run", "/directives") or request.path.startswith("/api/player/")):
            return jsonify({"error": "en esta partida la vuelta pasa por el despacho"}), 409

    @app.route("/api/seat/state")
    def seat_state():
        with spectate._step_lock:
            return _seat_state()

    def _seat_state():
        sim, mod, name, p = S["sim"], S["mod"], S["name"], S["pending"]
        tl, sp = p["tl"], p["sp"]
        led = S["ledgers"]

        def rounded():                                       # what the chronicle's line rounds away: the alcabala before and now, in per cent
            log_ = getattr(sim, "log", None) or []
            was = (log_[-2].get("governor") or {}).get("tax_rate") if len(log_) > 1 and log_[-1] is tl else None
            now_ = (tl.get("governor") or {}).get("tax_rate")
            return {"tax": (float(was) * 100, float(now_) * 100)} if was is not None and now_ is not None else None
        standing = led.standing(tl, mod, name, favours(tl))
        if not over():                                   # Sombra is secret until the closing page: the house sees its own figure only
            for r in standing:
                if r["key"] == "sombra":
                    r.update(rank=None, leader="", leader_value=0, top=[], hidden=True)
        if over():
            laurels = [r["name"] for r in standing if r["rank"] == 1 and r["value"] > 0 and not S["fallen"]]
            return jsonify({"over": True, "fallen": S["fallen"], "house": name, "turn": sim.turn, "end_turn": S["end_turn"],
                            "ledgers": standing, "laurels": laurels, "deeds": [dict(d, words=seat_cards.deed_es(d["words"])) for d in led.deeds_of(name)],
                            "chronicle": seat_cards.chronicle(tl.get("chronicle"), name, rounded()), "save": S.get("save") or ""})
        hh = (tl.get("people") or {}).get("households") or {}
        rank = seat_desk._worth_rank(tl, mod)
        me = next((a for a in tl.get("agents") or [] if a.get("name") == name), {})
        mine = set(seat_desk._makes(me, mod))
        town = S.get("town")
        def char(h):                                         # the head's traits and want; "trato" is not the screen's word for a trade (SEAT_WORDS, rule 5)
            c = town.character(h, tl) if town else None
            return dict(c, want_text=str(c.get("want_text") or "").replace("de su trato", "de su oficio")) if c else c
        letters = []
        for m in sim.messages.offers_to(name):
            hd = (hh.get(m["from"]) or {}).get("head") or {}
            letters.append({"id": m["id"], "from": m["from"], "terms": seat_cards.sentence(seat_cards.terms_es(m["terms_text"], "theirs", name, m["from"])), "words": seat_cards.goods_es(str(m["words"] or "")), "character": char(m["from"]),
                            "head": "{}, {} años".format(hd.get("name", ""), hd.get("age", "")) if hd else ""})
        news, told = [], set()
        for n in (town.news if town else []):
            c = char(n["from"]) or {}
            news.append({"from": n["from"], "words": seat_cards.goods_es(str(n["words"] or "")), "who": ", ".join(c.get("traits") or []), "gift": n.get("gift")})
            told.add((n["from"], n["words"]))
        for e in (tl.get("messages") or {}).get("events") or []:
            if e.get("to") != name:
                continue
            if e.get("kind") == "SAY" and (e["from"], e.get("words", "")) not in told:
                news.append({"from": e["from"], "words": seat_cards.goods_es(str(e.get("words", ""))), "who": ", ".join((char(e["from"]) or {}).get("traits") or [])})
            elif e.get("kind") == "OUTCOME":
                news.append({"from": e["from"], "words": "", "who": "", "outcome": seat_cards.outcome_es(e.get("outcome"), e.get("terms_text", ""), name, e["from"])})
        ppl, pol = getattr(sim, "people", None), getattr(sim, "politics", None)

        def lean(other):                                     # how the record leans that house toward the seat's (the rule houses' own measure)
            try:
                pen = config.CABILDO_FAMA_PENALTY.get(ppl.fama(name), 0.0) if ppl is not None and ppl.fama(other) == "limpio" else 0.0
                return seat_sheets.lean((tl.get("relations") or {}).get("|".join(sorted((other, name)))), name,
                                        pol.regard(name, other, sim.turn) if pol is not None else 0.0, pen,
                                        S["aa"]._score(sim, other, name, sim.turn))
            except Exception:                                # a sheet's detail never stops the seat
                return None
        houses = []
        for a in sorted((a for a in tl.get("agents") or [] if not a.get("bankrupt")), key=lambda a: rank[a["name"]][0]):
            n = a["name"]
            h = hh.get(n) or {}
            hd = h.get("head") or {}
            makes = seat_desk._makes(a, mod)
            houses.append({"name": n, "rank": rank[n][0], "me": n == name, "character": None if n == name else char(n),
                           "head": hd.get("name", ""), "age": hd.get("age", ""), "temper": seat_sheets.temper(hd.get("temper")),
                           "to_marry": [{"name": c["name"], "sex": c["sex"], "age": c["age"]} for c in h.get("children") or []
                                        if not c["married"] and c["age"] >= (18 if c["sex"] == "m" else 15)],
                           "makes": makes, "rival": n != name and bool(mine & set(makes)),
                           "fama": h.get("fama") or "", "nacion": h.get("nacion") or "",       # as the city sees the house: public
                           "lean": None if n == name else lean(n)})
        casa = spectate._house_room(me, int(p["city"]["turn"])) if me else {}       # the house in parts, as its room reads it
        st = []
        if casa:                                             # each works' standing, for the seat alone (SEAT_STORY_PLAN, T1)
            aa, ag = S["aa"], next((x for x in sim.agents if x.name == name), None)
            rows = iter(aa.buildings_table(ag, ag.buildings)) if ag else iter(())
            table = []
            for b in (ag.buildings if ag else []):
                row = next(rows, None) if str(getattr(b, "building_type", "")) in aa._OUTPUT_ATTR else None
                if row is not None:
                    row["wage"] = b.workers * config.WORKER_UPKEEP * b.skill_wage_mult()
                    used = aa.hands_used(sim, name, b)           # what the gate on taking hands looks at: made against could, these last turns
                    row["used"] = {"made": round(used[0], 1), "could": round(used[1], 1), "turns": used[2],
                                   "enough": used[0] >= used[1] * config.AGENT_HIRE_MIN_USE} if used else None
                    row["real"] = seat_sheets.real_output(b, row.get("makes"), row.get("on_hand"))   # with the tools the house holds, which the books' row leaves out
                table.append(row)
            market = tl.get("market") or {}
            st = seat_sheets.standing(me, tl.get("trades"), {k: mod._price_of(market, k) for k in market}, table,
                                      [(r.get("uses"), r.get("makes")) for r in casa.get("buildings") or []],
                                      next((a for a in (sim.log[-2].get("agents") or []) if a.get("name") == name), None) if len(getattr(sim, "log", None) or []) > 1 and sim.log[-1] is tl else None,
                                      (tl.get("politics") or {}).get("events"))
            for r, w in zip(casa.get("buildings") or [], st):
                r["standing"] = w
        g = tl.get("gremios") or {}
        gremios = [{"good": k, "name": seat_cards.good(k), "floor": v.get("floor"), "members": v.get("members") or [], "since": v.get("since"),
                    "mine": name in (v.get("members") or [])} for k, v in sorted((g.get("gremios") or {}).items())]
        now = int(p["city"]["turn"])
        plaza = seat_sheets.plaza({k: mod._price_of(tl.get("market") or {}, k) for k in tl.get("market") or {}}, tl.get("trades"), tl.get("town"),
                                  getattr(sim.market, "price_history", None), mod._BASE, g, (tl.get("cabildo") or {}).get("tasas"), st,
                                  [h["name"] for h in houses], (tl.get("governor") or {}).get("tax_rate"), tl.get("fleets"), name)
        try:                                                 # a house with leave to sell over the tasa is not held to it
            free = sim.fiel.overcharging(sim.turn) if getattr(sim, "fiel", None) is not None else set()
        except Exception:
            free = set()
        fresh = len(getattr(sim, "log", None) or []) > 0 and sim.log[-1] is tl     # the turn's own events, not a loaded game's
        happened = (seat_sheets.happened((tl.get("people") or {}).get("events"), (tl.get("politics") or {}).get("events"), name) if fresh else []) + \
            seat_sheets.over_tasa(st, (tl.get("cabildo") or {}).get("tasas"), free, name)
        return jsonify({
            "happened": happened,                            # what the turn did to the house that no order explains (SEAT_STORY_PLAN, the third pass)
            "series": S["series"], "debts": seat_sheets.debts(me, tl.get("agents"), tl.get("censos"), now, {l["id"]: l.get("principal_left", l.get("principal")) for l in (pol.open_loans() if pol is not None else [])}),
            "plaza": plaza, "report": next((e for e in reversed(S["orders"]) if e["turn"] < now), None), "orders_log": S["orders"],
            "casa": casa, "gremios": gremios, "good_names": seat_cards.GOOD_ES, "tabs": [{"key": t, "name": n, "subs": [{"key": k, "name": sn} for k, sn in ss]} for t, n, ss in seat_cards.TABS],
            "ledgers": standing, "end_turn": S["end_turn"], "resumed": S.get("resumed") or "",
            "favour": round(float(favours(tl).get(name) or 0.0), 1),
            "house": name, "turn": p["city"]["turn"], "score": sp.get("_score", ""), "gold": round(float(me.get("gold", 0.0)), 0),
            "good": sp.get("_good_en", ""), "decided": S["decided"], "last": S["last"],
            "household": people.household_lines(tl.get("people") or {}, name)[1:],      # the three briefing texts: the desk of /play prints them; the dock reads the three below
            "family": seat_sheets.family(tl.get("people"), name), "record": seat_sheets.record(tl.get("relations"), name),
            "projection": seat_sheets.projection(sp.get("_options")),
            "inquiries": seat_sheets.inquiries(tl.get("intel"), name), "spy_cost": float(config.SPY_COST),
            "letters": letters, "news": news,
            "dealings": relations.lines_for(tl.get("relations") or {}, name, limit=6)[1:],
            "cards": seat_cards.cards(sp.get("_orders_help"), [h["name"] for h in houses if not h["me"]], casa.get("buildings"), name), "options": sp.get("_options") or [],
            "houses": houses, "chronicle": seat_cards.chronicle(tl.get("chronicle"), name, rounded()), "said": S["said"],
            "articles": seat_cards.ARTICLES,                 # each good's and each building's article, for the page's own lines
            "motions": [{"by": m.get("by") or "", "mine": m.get("by") == name, "text": seat_cards.motion_es(m.get("text"))}        # only those not yet voted
                        for m in (tl.get("cabildo") or {}).get("motions") or [] if isinstance(m, dict) and m.get("status", "open") == "open"],
            "max_orders": S["aa"].MAX_ORDERS, "max_letters": S["aa"].MAX_MESSAGES, "hood_secs": round(S["hood_secs"], 0)})

    @app.route("/api/seat/preview", methods=["POST"])
    def seat_preview():
        p = S["pending"]
        if over():
            return jsonify({"error": "la partida ha terminado"}), 409
        orders, msgs, err = _decision(request.get_json(silent=True) or {})
        if orders is None:
            return jsonify({"error": err}), 422
        if not orders and not msgs:
            return jsonify({"results": []})
        with spectate._step_lock:
            seen = S["brain"].on_preview(S["name"], orders, p["city"]["turn"], msgs)
        res = [{"ok": bool(r["applied"]), "text": r["text"], "message": seat_cards.person(r["message"], S["name"], works_open()), "effect": r.get("effect") or "",
                "gate": r.get("gate") or "", "lack": r.get("lack")} for r in seen]             # what the gate found, whole (T3)
        for i, why in seat_sheets.batch_no(orders).items():                                    # what one order of the batch does to another: the gates read each alone
            if i < len(res) and res[i]["ok"]:
                res[i].update(ok=False, message=why, gate="batch")
        for r, m in zip(res[-len(msgs):] if msgs else [], msgs):                                              # a letter, in a person's words, said once
            r["words"] = seat_cards.letter_words(m)
            r["message"] = seat_cards.letter_result(r["message"])
        log("preview", orders=orders, letters=msgs, results=res)
        return jsonify({"results": res})

    @app.route("/api/seat/words", methods=["POST"])
    def seat_words():
        """The letters the person has written this turn, each in a person's words (seat_cards.letter_words): the one
        place a letter is worded, so the chip reads as the book of orders will.  Nothing is sent or kept."""
        p = S["pending"]
        letters = [str(x)[:400] for x in ((request.get_json(silent=True) or {}).get("letters") or [])[:10] if str(x).strip()]
        out = []
        with spectate._step_lock:
            for line in letters:
                d, _ = (None, "") if over() else seat_desk.plain_words(line, S["name"], S["sim"], p["sp"])
                ms = (d or {}).get("messages") or []
                out.append(seat_cards.letter_words(ms[0]) if ms else "")
        return jsonify({"words": out})

    @app.route("/api/seat/decide", methods=["POST"])
    def seat_decide():
        p = S["pending"]
        if over():
            return jsonify({"error": "la partida ha terminado"}), 409
        if S["decided"]:
            return jsonify({"error": "esta vuelta ya está sellada"}), 409
        body = request.get_json(silent=True) or {}
        orders, msgs, err = _decision(body)
        if orders is None:
            return jsonify({"error": err}), 422
        got = {"plan": str(body.get("plan") or "KEEP")[:300], "avoid": "", "orders": orders, "action": "", "messages": msgs,
               "expect": "", "mood": "calculador", "voice": str(body.get("say") or "")[:300]}
        with spectate._step_lock:
            if S["decided"]:                                 # two seals at once: the second finds it sealed
                return jsonify({"error": "esta vuelta ya está sellada"}), 409
            brain, caught = S["brain"], {}
            real = {k: getattr(brain, k, None) for k in ("on_orders", "on_messages")}

            def listen(k):                                   # the gates' own answer to each order, which the thought joins into one line
                def heard(*a, **kw):
                    caught[k] = real[k](*a, **kw)
                    return caught[k]
                return heard
            try:
                for k in real:
                    if real[k] is not None:
                        setattr(brain, k, listen(k))
                t = seat_desk.take(brain, p["sp"], p["city"], S["name"], got, p["schema"])
            finally:
                for k in real:
                    setattr(brain, k, real[k])
            S["decided"] = True
            me = next((a for a in p["tl"].get("agents") or [] if a.get("name") == S["name"]), {})
            rooms = (spectate._house_room(me, int(p["city"]["turn"])) or {}).get("buildings") if me else None
            S["orders"] = [e for e in S["orders"] if e["turn"] != t["turn"]]
            S["orders"].append(seat_sheets.given(orders, caught.get("on_orders") or [], caught.get("on_messages") or [],
                                                 p["sp"].get("_orders_help"), rooms, t["turn"], me.get("gold"), msgs, S["name"], works_open()))
        S["sent"] = {"orders": orders, "letters": msgs}
        S["last"] = {"turn": t["turn"], "action": t["action"], "ok": bool(t["action_applied"]), "result": t["action_result"],
                     "words": [seat_cards.said(o, p["sp"].get("_orders_help"), S["name"]) for o in orders]}     # the orders in the cards' words, for the desk
        log("decide", orders=orders, letters=msgs, result=S["last"])
        return jsonify(S["last"])


def main(argv=None, serve=True):
    """Start the seat. With serve=False (the tests) it returns the Flask app instead of running it."""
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
    ap.add_argument("--turns", type=int, default=None, help="the turn the game ends on (default: 96, Act I, or what a continued game saved; given, it replaces that)")
    ap.add_argument("--quiet-town", action="store_true", help="the rule-played houses take no initiative (as before)")
    ap.add_argument("--new", action="store_true", help="start a new game even if one is saved for this house")
    ap.add_argument("--view", choices=["2d", "3d"], default="2d", help="which page the browser opens: the isometric view (/play) or the 3D view (/play3d)")
    ap.add_argument("--start", choices=["1586", "1600"], default=None,
                    help="a new game's start: 1586, the city after Drake's fire (the default), or 1600; a continued game keeps its own")
    ap.add_argument("--dir", default="", help="a folder for the save and the sitting log (default: runs/saves and logs)")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass

    from c1600.server import seat_desk; from c1600.systems import laurels; from c1600.sim import worldstate; from c1600.sim import config as cfg
    slug = "".join(c if c.isalnum() else "_" for c in seat_desk._plain(args.house)).strip("_")
    save = os.path.join(args.dir or os.path.join(ROOT, "runs", "saves"), "seat_{}.world".format(slug))
    old, side = None, {}
    if os.path.exists(save) and not args.new:
        try:
            with open(save + ".desk.json", encoding="utf-8") as fh:
                side = json.load(fh)
            cfg.START_1586_THIRDS = str(side.get("start") or "1600") == "1586"   # the save checks the start it was made with: set it first
            with contextlib.redirect_stdout(io.StringIO()):
                old = worldstate.load(save)
        except Exception as e:
            print("  The saved game cannot be continued ({}).".format(str(e)[:200]))
            print("  It is kept as {}.old and a new game starts.".format(save))
            old, side = None, {}
            for ext in ("", ".desk.json"):
                if os.path.exists(save + ext):
                    os.replace(save + ext, save + ext + ".old")
    elif os.path.exists(save):
        for ext in ("", ".desk.json"):
            if os.path.exists(save + ext):
                os.replace(save + ext, save + ext + ".old")          # --new keeps the last game beside the new one
    if old is not None:                                  # a continued game keeps its own seed: the town's dice hang on it
        args.seed = int(side.get("seed") if side.get("seed") is not None else (getattr(old, "seed", None) or args.seed))
    start = str(side.get("start") or "1600") if old is not None else (args.start or "1586")   # and its own start
    if old is not None and args.start and args.start != start:
        print("  This saved game started in {}; it continues so (add --new for a new game in {}).".format(start, args.start))
    cfg.START_1586_THIRDS = start == "1586"              # set before the city is made, as play_server.py --start 1586
    sim, brain, mod, aa, name = seat_desk.setup(args.house, args.seed, args.scenario, sim=old)
    S.update(sim=sim, brain=brain, mod=mod, aa=aa, name=name, save=save, seed=args.seed, start=start,
             end_turn=int(args.turns or side.get("end_turn") or 96),
             ledgers=laurels.Ledgers.from_dict(side.get("ledgers")), fallen=side.get("fallen") or "", last=side.get("last"), orders=list(side.get("orders") or []), series=dict(side.get("series") or {}),
             resumed=side.get("saved") or "")
    logs = args.dir or os.path.join(ROOT, "logs")
    os.makedirs(logs, exist_ok=True)
    S["log"] = os.path.join(logs, "seat_play_{}.jsonl".format(time.strftime("%Y%m%d_%H%M%S")))
    log("start", house=name, seed=args.seed, start=start, scenario=args.scenario, map=args.map, neighbours=args.neighbours, model=args.local_model)
    print("  This sitting is written to {}".format(S["log"]))
    if args.neighbours.strip():
        S["hood"], cast = seat_desk.neighbours_brain(sim, mod, aa, [h for h in args.neighbours.split(",") if h.strip()],
                                                     args.local, args.local_model, args.seed, args.every)
        print("  Played by the local model: {}".format(", ".join(cast)))

    from c1600.server import seat_town
    S["town"] = None if args.quiet_town else seat_town.Town(sim, aa, name, args.seed, played=aa.PERSISTENT_HOUSES)
    if S["town"] is not None:
        S["town"].load(side.get("town"))
    if S["hood"] is not None:                            # a model-played house has a head with traits and a want, like the town's
        seat_desk.give_wants(S["hood"], cast, S["town"] or seat_town.Town(sim, aa, name, args.seed, played=aa.PERSISTENT_HOUSES))
    with contextlib.redirect_stdout(io.StringIO()):
        from c1600.server import play_server; from c1600.server import spectate
    play_server._sim = sim
    spectate.use_map(args.map)
    plaza = mod.Cerebro(provider="offline")              # the plaza talks; it gives no orders to anyone
    plaza.on_action = None
    spectate._brain = plaza
    add_routes(play_server.app)
    with spectate._step_lock:
        if old is not None and sim.log:
            n = sim.shipment_ids.next              # the brief's projection moves this counter; it is put back below
            open_turn(sim.log[-1])                       # a saved game opens where it was left
            sim.shipment_ids.next = n
            print("  Continuing the game saved on {}, at turn {} of {}.".format(S["resumed"], sim.turn, S["end_turn"]))
        else:
            step()                                       # the first turn, so the desk opens with a briefing
    print("  The game is saved after every turn in {}".format(save))
    print("  To start over instead of continuing, add --new")
    if not serve:
        return play_server.app
    url = "http://localhost:{}/{}".format(args.port, "play3d" if args.view == "3d" else "play")
    print("  You hold the seat of {}. Open {}".format(name, url))
    print("  (the desk over the {} view: http://localhost:{}/{})".format("isometric" if args.view == "3d" else "3D", args.port, "play" if args.view == "3d" else "play3d"))
    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    play_server.app.run(debug=False, port=args.port, threaded=True)


if __name__ == "__main__":
    main()
