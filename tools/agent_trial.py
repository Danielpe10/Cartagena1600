# -*- coding: utf-8 -*-
"""tools/agent_trial.py -- one model-driven house against the rule-driven city.

Runs the same city twice from the same seed:
  A. every house on its built-in rules
  B. the same, except ONE house takes its orders from the model
and compares how that house ended up.  Because the simulation is deterministic
per seed, any difference between A and B comes from the agent's orders.

    python tools/agent_trial.py                                   # offline writer, free
    python tools/agent_trial.py --provider xai --turns 30         # live model (needs XAI_API_KEY in .env)
    python tools/agent_trial.py --house "Panadería La Hogaza" --provider xai --budget 0.50

The key is read from the .env file in the project root (never from the command
line).  The run stops calling the model when --budget (USD) is reached and
finishes on the free offline writer.  Result: logs/agent_trial_<time>.json
"""
import argparse, contextlib, io, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def worth(agent, base_prices):
    from c1600.sim import config
    # cash in full, stock at a discount: unsold goods are not riches (config.AGENT_WORTH_STOCK_FACTOR)
    return agent.gold + config.AGENT_WORTH_STOCK_FACTOR * sum(q * base_prices.get(g, 0.0) for g, q in agent.inventory.items())


def run(seed, scenario, turns, houses=None, provider="offline", budget=1.0, quiet=False, every=3, watch=None, record=None):
    """houses: list of model-driven houses (the cast), or None for rules only. watch: the houses whose state is kept
    turn by turn in status["timeline"] (default: the cast); give the cast here for a rules-only play, so that the
    two plays of a seed can be set side by side over the game, not only at its end. record: a folder for the
    play's record (c1600/brain/run_log.py): every call, order, message and turn of the world; it changes no play."""
    import importlib
    from c1600.orders import agent_actions; from c1600.sim import resources
    importlib.reload(agent_actions)                      # fresh override table per run
    from c1600.sim.engine import SimEngine
    from c1600.brain import cerebro_cartagena as brain_mod

    houses = [houses] if isinstance(houses, str) else list(houses or [])
    with contextlib.redirect_stdout(io.StringIO()):
        sim = SimEngine(seed=seed, verbose=False, scenario=scenario)
    names = [a.name for a in sim.agents]
    # Names may be typed without accents or capitals ("compania de algodon").
    import unicodedata
    def plain(x):
        return "".join(ch for ch in unicodedata.normalize("NFD", x) if unicodedata.category(ch) != "Mn").lower().strip()
    by_plain = {plain(n): n for n in names}
    houses = [by_plain.get(plain(h), h) for h in houses]
    houses = [agent_actions.GOVERNOR if plain(h) in ("el gobernador", "gobernador", "governor") else h for h in houses]
    watch = [by_plain.get(plain(h), h) for h in (houses if watch is None else watch)]
    watch = [h for h in watch if h in names]
    timeline = []
    for h in houses:
        if h not in names and h != agent_actions.GOVERNOR:
            raise SystemExit("No house called {!r} in scenario {}. Houses: {}".format(h, scenario, ", ".join(names)))
    brain = None
    agent_actions.PERSISTENT_HOUSES = set(houses)
    if houses:
        brain = brain_mod.Cerebro(provider=provider, background=False, cast=houses,
                                  governor_every=0, budget_usd=budget, seed=seed)
        brain.decide_every = every
        agent_actions.wire(brain, sim, brain_mod.GOOD_ES)
    rec, minds = None, {}
    if record:
        from c1600.brain import run_log
        rec = run_log.RunLog(record)
        if brain is not None:
            brain.recorder = rec
    books, books_refused = None, ""   # the play's books (c1600/brain/books.py), kept in the record's own folder
    if getattr(rec, "folder", None):
        try:
            from c1600.brain import books as books_mod
            books = books_mod.Books(os.path.join(rec.folder, "books.sqlite"), seed, scenario).attach(sim)
        except Exception as e:    # a reused folder holding another world's store is not written into
            books, books_refused = None, "{}: {}".format(type(e).__name__, str(e)[:200])
    if brain is not None:
        from c1600.brain import loop_brain
        if loop_brain.wanted(brain.provider):      # CEREBRO_LOOP=tools: the loop reads the books (in memory if unrecorded)
            if books is None and not books_refused:
                from c1600.brain import books as books_mod
                books = books_mod.Books(":memory:", seed, scenario).attach(sim)
            brain.books = books
    orders, seen = [], 0
    world = {"gremio_events": [], "messages": {}, "petitions": {}, "unexplained_max": 0.0}
    def note(tl):
        world["unexplained_max"] = max(world["unexplained_max"], abs(float((tl.get("flows") or {}).get("unexplained", 0.0))))
        if (tl.get("gremios") or {}).get("gremios"):
            world["guild_turns"] = world.get("guild_turns", 0) + 1
        for e in (tl.get("gremios") or {}).get("events") or []:
            if e.get("kind") == "breach":
                world["breaches"] = world.get("breaches", 0) + 1
            if e.get("kind") in ("formed", "joined", "breach", "expelled", "dissolved", "floor", "left"):
                world["gremio_events"].append({"turn": e["turn"], "kind": e["kind"], "good": e["good"], "by": e.get("by")})
        for e in (tl.get("messages") or {}).get("events") or []:
            k = e.get("kind") if e.get("kind") != "OUTCOME" else "offer_" + str(e.get("outcome"))
            if e.get("kind") == "OFFER":
                k = "offer_" + str((e.get("terms") or {}).get("verb", "?")).lower()
            world["messages"][k] = world["messages"].get(k, 0) + 1
        for e in (tl.get("petitions") or {}).get("events") or []:
            world["petitions"][e["kind"]] = world["petitions"].get(e["kind"], 0) + 1
    world["chronicle"] = []
    for _ in range(turns):
        tl = sim.run_turn()
        note(tl)
        for line in tl.get("chronicle") or []:
            world["chronicle"].append("T{:02d}  {}".format(tl["turn"], line))
            if brain is not None and not quiet:
                print("   ~ crónica: {}".format(line))
        if watch:                  # the watched houses at the end of this turn: worth as scored, hands, stock, ledgers
            px = dict(resources.BASE_PRICES); px.update(sim.market.last_price)
            led = tl.get("laurels") or {}
            for a in sim.agents:
                if a.name in watch:
                    p = led.get(a.name) or {}
                    timeline.append({"turn": int(tl["turn"]), "house": a.name, "worth": round(worth(a, px), 1),
                                     "cash": round(a.gold, 1), "hands": int(getattr(a, "workers", 0) or 0),
                                     "stock": round(sum(a.inventory.values()), 1), "bankrupt": bool(a.bankrupt),
                                     "mando": float(p.get("mando") or 0.0), "honra": float(p.get("honra") or 0.0),
                                     "sombra": float(p.get("sombra") or 0.0)})
        if rec is not None:
            try:
                rec.write("turns", run_log.world_row(sim, tl, worth))
            except Exception:
                rec.failed += 1
        if books is not None:
            books.write_turn(tl, sim.market.last_price)
        if brain is None:
            continue
        agent_actions.expire(sim, sim.turn)
        brain.submit(tl)
        if rec is not None:        # a house's plan, creed and lessons, each time they change
            try:
                for h, m in brain.mem.items():
                    now = {"plan": (getattr(m, "plan", None) or {}).get("text"), "creed": getattr(m, "creed", ""),
                           "lessons": [l.get("text") for l in getattr(m, "lessons", None) or []]}
                    if now != minds.get(h):
                        minds[h] = now
                        rec.write("memory", dict({"turn": int(tl["turn"]), "house": h}, **now))
            except Exception:
                rec.failed += 1
        for t in brain.thoughts_since(seen):
            seen = t["id"]
            orders.append({k: t.get(k) for k in ("turn", "name", "action", "action_applied", "action_result",
                                                 "mood", "voice", "plan", "source", "why", "expect")})
            if not quiet:
                print("[T{:03d}] {:<22} {} -> {} {}".format(t["turn"], t["name"][:22], t["action"],
                      "OK" if t["action_applied"] else "NO", t["action_result"]))
                if t.get("why"):
                    print("        asked because: {}".format("; ".join(t["why"])))
                if t.get("expect"):
                    print("        expects rival to: {}".format(t["expect"][:110]))
                print("        «{}»".format(t["voice"][:140]))
    prices = dict(resources.BASE_PRICES); prices.update(sim.market.last_price)   # stock at today's prices
    ranked = sorted(sim.agents, key=lambda a: -worth(a, prices))
    table = {a.name: {"rank": i + 1, "gold": round(a.gold, 1), "worth": round(worth(a, prices), 1),
                      "workers": getattr(a, "workers", 0), "bankrupt": bool(a.bankrupt)}
             for i, a in enumerate(ranked)}
    # The other three ledgers (laurels.py): the points the engine counts from each house's deeds (with the Governor's
    # favour on Mando), and the deeds. A house ruined by the end is remembered for nothing (the brief says so, and the
    # engine's turn log leaves it out), so its three ledgers are 0; its deeds are kept, to show what it lost.
    laurels = getattr(sim, "laurels", None)
    pts = {}
    if laurels is not None and turns:
        names_ = [a.name for a in sim.agents]
        pts = laurels.points(names_, {n: sim.politics.favour(n, sim.turn) for n in names_})
    for a in sim.agents:
        row, p = table[a.name], ({} if a.bankrupt else pts.get(a.name) or {})
        row.update({k: float(p.get(k) or 0.0) for k in ("mando", "honra", "sombra")})
        row["deeds"] = dict((laurels.deeds.get(a.name) or {}) if laurels is not None else {})
    memory = {h: brain.mem[h].to_dict() for h in houses if brain and h in brain.mem}
    town, gov = tl.get("town") or {}, tl.get("governor") or {}
    world.update({"bankrupt": sum(1 for a in sim.agents if a.bankrupt), "workers": sum(getattr(a, "workers", 0) for a in sim.agents),
                  "contentment": round(float(town.get("happiness", 0.0)), 3), "treasury": round(float(gov.get("treasury", 0.0)), 1),
                  "tax_rate": gov.get("tax_rate"), "gremios_at_end": {g: v["members"] for g, v in ((tl.get("gremios") or {}).get("gremios") or {}).items()}})
    status = brain.status() if brain else {}
    if brain:
        status["report"] = brain.run_report(turns=turns)
    status["world"] = world
    status["timeline"] = timeline
    if books_refused:
        status["books_refused"] = books_refused
    if books is not None:
        status["books_failed"] = books.failed
        books.close()
    if rec is not None:
        try:
            rec.finish({"seed": seed, "turns": turns, "cast": houses, "provider": provider if houses else "rules",
                        "budget_stopped_turn": status.get("budget_stopped_turn")})
        except Exception:
            pass
    return table, orders, status, memory


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--house", default="Casa Aguirre",
                    help='the model-driven house, or several separated by commas: "Casa Aguirre,Compañía de Algodón"')
    ap.add_argument("--turns", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--provider", default="offline", help="offline | local | xai | gemini | anthropic")
    ap.add_argument("--budget", type=float, default=1.0, help="USD cap for this run")
    ap.add_argument("--every", type=int, default=3,
                    help="ask each house at least every N turns (and sooner when something changes); 1 = every turn")
    ap.add_argument("--model", default=None, help="model id to use (default: the provider's pick). See --list-models")
    ap.add_argument("--list-models", action="store_true", help="print the model ids your xAI key can use, then stop")
    args = ap.parse_args()
    if args.list_models:
        from c1600.brain import cerebro_cartagena as brain_mod
        d = brain_mod._http_json("https://api.x.ai/v1/models", {"Authorization": "Bearer " + os.environ.get("XAI_API_KEY", "")})
        for mid in sorted(m.get("id", "") for m in d.get("data", [])):
            print(mid)
        return
    if args.model:
        os.environ["CEREBRO_MODEL"] = args.model
    houses = [h.strip() for h in args.house.split(",") if h.strip()]
    import unicodedata
    def _plain(x):
        return "".join(ch for ch in unicodedata.normalize("NFD", x) if unicodedata.category(ch) != "Mn").lower().strip()

    print("A. rules only ...")
    base, _, _, _ = run(args.seed, args.scenario, args.turns)
    houses = [next((n for n in base if _plain(n) == _plain(h)), h) for h in houses]
    print("B. {} driven by {} (budget {} USD, asked every {} turns or on change) ...".format(
        " and ".join(houses), args.provider, args.budget, args.every))
    t0 = time.time()
    trial, orders, status, memory = run(args.seed, args.scenario, args.turns, houses, args.provider,
                                        args.budget, every=args.every)
    took = time.time() - t0

    print("\nAfter {} turns (seed {}, {}), {:.0f} s".format(args.turns, args.seed, args.scenario, took))
    houses = ["El Gobernador" if _plain(h) in ("el gobernador", "gobernador", "governor") else h for h in houses]
    for h in houses:
        if h == "El Gobernador":
            mine = [o for o in orders if o["name"] == h]
            print("\n{}\n  orders: {} given, {} applied, {} from the live model".format(
                h, len(mine), sum(1 for o in mine if o["action_applied"]), sum(1 for o in mine if o["source"] != "offline")))
            m = memory.get(h) or {}
            if m.get("rows"):
                a, b = m["rows"][0], m["rows"][-1]
                print("  alcabala {:.1%} -> {:.1%}; treasury {:,.0f} -> {:,.0f}; contentment {:.2f} -> {:.2f}; failed houses {}".format(
                    a["tax"], b["tax"], a["treasury"], b["treasury"], a["happy"], b["happy"], b["bankrupt"]))
            if m.get("creed"):
                print("  creed: {}".format(m["creed"]))
            for l in m.get("lessons") or []:
                print("  lesson (turn {}): {}".format(l["turn"], l["text"]))
            continue
        a, b = base[h], trial[h]
        mine = [o for o in orders if o["name"] == h]
        print("\n{}".format(h))
        print("                    rules      agent")
        for k in ("gold", "worth", "workers", "rank"):
            print("  {:<10} {:>12} {:>10}".format(k, a[k], b[k]))
        print("  orders: {} given, {} applied, {} from the live model".format(
            len(mine), sum(1 for o in mine if o["action_applied"]), sum(1 for o in mine if o["source"] != "offline")))
        m = memory.get(h)
        if m and m.get("rows"):
            last = m["rows"][-1]; recent = m["rows"][-5:]
            avg = sum(r["sold"] for r in recent) / max(1, len(recent))
            print("  unsold {} in store: {:.0f} = {:.1f} turns of sales; final price {:.1f} (cheapest rival {})".format(
                last.get("good"), last.get("stock", 0), last.get("stock", 0) / avg if avg else 0,
                last["price"], last.get("rival")))
            print("  plans made: {}".format(m.get("plans_made")))
            fc = [e for e in m.get("expectations") or [] if e.get("right") is not None]
            if fc:
                print("  forecasts of its cheapest rival: right {} of {}".format(sum(1 for e in fc if e["right"]), len(fc)))
            if m.get("creed"):
                print("  creed: {}".format(m["creed"]))
            for l in m.get("lessons") or []:
                print("  lesson (turn {}): {}".format(l["turn"], l["text"]))
    if status:
        print("\nmodel: {}  calls {}  errors {}  tokens in/out {}/{}  est. cost {} USD of {}{}".format(
            status.get("model_used", status.get("model")), status["calls"], status["errors"],
            status["tokens_in"], status["tokens_out"], status["cost_usd"], status["budget_usd"],
            "  (STOPPED AT BUDGET)" if status["budget_stopped"] else ""))
        print("turns the model was asked / rested / missed: {} / {} / {}".format(
            len(orders), status.get("cast_turns_rested", 0), status.get("cast_turns_missed", 0)))
        if status.get("tokens_reasoning"):
            print("hidden reasoning tokens (counted in the cost above): {}".format(status["tokens_reasoning"]))
        print("answers: {} typed JSON, {} fell back to the text block; repairs asked/taken {}/{}; speech repairs {}{}".format(
            status.get("answers_json", 0), status.get("answers_text_fallback", 0), status.get("repairs_asked", 0),
            status.get("repairs_taken", 0), status.get("speech_repairs", 0),
            "" if not status.get("schema_refused") else "; provider refused the schema: " + str(status["schema_refused"])[:160]))
        if status["last_error"]:
            print("last error: {}".format(status["last_error"]))
        if status.get("report"):
            from c1600.brain import cerebro_cartagena as brain_mod
            text = brain_mod.format_run_report(status["report"])
            print("\n" + text)
            rep = os.path.join(ROOT, "scriptoutputs", "run_report_{}.md".format(time.strftime("%Y%m%d_%H%M%S")))
            os.makedirs(os.path.dirname(rep), exist_ok=True)
            with open(rep, "w", encoding="utf-8") as f:
                f.write("# Run report — {} turns, seed {}, cast {}\n\n{}".format(args.turns, args.seed, ", ".join(houses), text))
            print("run report: {}".format(rep))
    out = os.path.join(ROOT, "logs", "agent_trial_{}.json".format(time.strftime("%Y%m%d_%H%M%S")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"args": vars(args), "houses": houses, "rules": {h: base[h] for h in houses if h in base},
                   "agent": {h: trial[h] for h in houses if h in trial}, "orders": orders, "status": status,
                   "memory": memory, "table_rules": base, "table_agent": trial}, f, ensure_ascii=False, indent=1)
    print("saved: {}".format(out))


class _Tee:
    """Everything printed also goes to a file, so a run never has to be pasted by hand."""
    def __init__(self, *streams):
        self.streams = streams
    def write(self, text):
        for st in self.streams:
            try:
                st.write(text)
            except UnicodeEncodeError:
                st.write(text.encode("ascii", "replace").decode("ascii"))
        return len(text)
    def flush(self):
        for st in self.streams:
            st.flush()


if __name__ == "__main__":
    _dir = os.path.join(ROOT, "scriptoutputs")
    os.makedirs(_dir, exist_ok=True)
    _path = os.path.join(_dir, "agent_trial_{}.txt".format(time.strftime("%Y%m%d_%H%M%S")))
    _console = sys.stdout
    with open(_path, "w", encoding="utf-8") as _f:
        _f.write("> python tools/agent_trial.py {}\n".format(" ".join(sys.argv[1:])))
        sys.stdout = sys.stderr = _Tee(_console, _f)
        try:
            main()
        except Exception:
            import traceback
            traceback.print_exc()
        finally:
            sys.stdout, sys.stderr = _console, sys.__stderr__
    import shutil
    shutil.copyfile(_path, os.path.join(_dir, "latest.txt"))
    print("console output saved: {}".format(_path))
