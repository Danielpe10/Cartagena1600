# -*- coding: utf-8 -*-
"""tools/seat_desk.py -- a person at the desk of one house (docs/world/GAME_CONCEPT.md, step H1).

The person reads the briefing a model-driven house reads and answers with the same
decision object, through the same preview and the same gates. No model is called.

    python tools/seat_desk.py                                  # Casa Aguirre, seed 1700, 20 turns
    python tools/seat_desk.py --house "Compañía de Algodón" --turns 96
    python tools/seat_desk.py --answers my_answers.txt         # one answer per line, for a scripted run
    python tools/seat_desk.py --neighbours "Obraje de Getsemaní,Compañía de Algodón" --local http://127.0.0.1:8090
                                                               # those houses are played by a model on this machine

At the prompt, each turn:
    (empty line)     change nothing
    {...}            the decision object: {"orders":[...], "messages":[...], "plan":"...", "say":"..."}
    [...]            orders only
    ?                show the briefing again
    who              the houses of the city: head, age, temper, children, trade, your record with each
    house <name>     one house in full
    q                leave the desk
  Plain words, joined with ";" into one decision (up to 3 orders and 2 letters):
    say <house>: <words>          a letter of words only
    gremio <house> <floor>        offers that maker a guild of your good at that floor
    buy <house> <good> <n> <each> offers to buy from its store
    loan <house> <pesos> <rate%> <turns>      borrow: the same with "borrow"
    marry <house> <dowry> [mine]  offers a marriage; "mine" = your son, their daughter
    spy <house>   gift <house> <pesos>   accept <id>   reject <id>
    price <good> <+N|-N>   hire <n>   fire <n>   stand   withdraw

This host uses the brain's own steps (brief, then take) by calling them one after the
other. Step H2 makes that split part of the brain.
"""
import argparse, contextlib, io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

BRIEFING_START = "CITY STATE"          # the briefing proper; what comes before it is the same every turn


def _plain(x):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn").lower().strip()


def setup(house, seed, scenario, sim=None):
    """A city, and a brain with no model whose only seat is the person's house."""
    import importlib
    from c1600.orders import agent_actions
    if sim is None:
        importlib.reload(agent_actions)                  # fresh override table. Never after a load: the load has just restored it
    from c1600.sim.engine import SimEngine
    from c1600.brain import cerebro_cartagena as brain_mod
    if sim is None:                                      # else: a saved city, loaded by the host
        with contextlib.redirect_stdout(io.StringIO()):
            sim = SimEngine(seed=seed, verbose=False, scenario=scenario)
    names = [a.name for a in sim.agents]
    by_plain = {_plain(n): n for n in names}
    name = by_plain.get(_plain(house))
    if name is None:
        raise SystemExit("No house called {!r} in scenario {}. Houses: {}".format(house, scenario, ", ".join(names)))
    if not getattr(next(a for a in sim.agents if a.name == name), "buildings", None):
        raise SystemExit("{} is a merchant house: it has no workshop or land, and the desk cannot hold one yet. Houses that can be held: {}".format(
            name, ", ".join(a.name for a in sim.agents if getattr(a, "buildings", None))))
    agent_actions.PERSISTENT_HOUSES = {name}             # the rules stand aside for this seat
    brain = brain_mod.Cerebro(provider="offline", background=False, cast=[name], governor_every=0, seed=seed)
    agent_actions.wire(brain, sim, brain_mod.GOOD_ES)
    return sim, brain, brain_mod, agent_actions, name


def local_call(url, model_name):
    """A provider for the brain: an OpenAI-compatible server on this machine (llama.cpp's llama-server). No key, no cost."""
    import urllib.request
    if not str(url).lower().startswith(("http://", "https://")):
        raise SystemExit("--local must be an http:// or https:// address, not {!r}".format(url))
    def fn(prompt, model, schema=None):
        body = {"model": model_name, "messages": [{"role": "user", "content": prompt}], "temperature": 0.3, "max_tokens": 800}
        if schema is not None:
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": "decision", "strict": True, "schema": schema}}
        req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        return d["choices"][0]["message"]["content"].strip()
    return fn


def neighbours_brain(sim, brain_mod, agent_actions, houses, url, model_name, seed, every):
    """A second brain on the same city for the houses a local model plays. The person's brain is untouched."""
    names = [a.name for a in sim.agents]
    cast = []
    for h in houses:
        n = next((x for x in names if _plain(x) == _plain(h)), None) or next((x for x in names if _plain(h) in _plain(x)), None)
        if n is None:
            raise SystemExit("No house like {!r}.".format(h))
        cast.append(n)
    brain_mod.PROVIDER_CALLS["local"] = local_call(url, model_name)
    b = brain_mod.Cerebro(provider="local", background=False, cast=cast, governor_every=0, seed=seed + 1, budget_usd=10 ** 6)
    b.decide_every = every
    agent_actions.wire(b, sim, brain_mod.GOOD_ES)
    agent_actions.PERSISTENT_HOUSES = set(agent_actions.PERSISTENT_HOUSES) | set(cast)
    return b, cast


def give_wants(brain, cast, town):
    """Each house this brain plays gets its head's two traits and want on its 'Who:' line (Daniel, 2026-12-04).
    The brain's GOAL line, shared by every model-played house, still speaks of wealth; the want sits beside it."""
    plain = brain._brief_cast
    def _brief_cast(tl, city, speakers):
        plain(tl, city, speakers)
        for sp in speakers:
            if sp.get("name") in cast and not sp.get("_governor") and "Above all he wants" not in sp.get("persona", ""):   # the brain says it itself since 2026-12-08
                c = town.character(sp["name"], tl)
                sp["persona"] = "{} The head of this house is {} and {} ({}; {}). Above all he wants {} ('{}'). Weigh that want beside your worth: a want may be worth some pesos.".format(
                    sp.get("persona", ""), c["traits"][0], c["traits"][1], c["trait_notes"][0], c["trait_notes"][1], c["want"], c["want_text"]).strip()
    brain._brief_cast = _brief_cast


def brief(brain, brain_mod, tl, name):
    """The first half of a decision: the facts, what may be ordered, the options. Returns (speaker, city, text, schema)."""
    city = brain_mod.build_city_context(tl)
    speakers = [sp for sp in brain._select_speakers(tl, city) if sp["name"] == name]
    if not speakers:
        return None, city, "", None                      # the house has failed
    brain._brief_cast(tl, city, speakers)
    sp = speakers[0]
    h = brain.order_help(name)
    sp["_orders_help"], schema = h["open"]["help"], h["schema"]
    sp["_messages_help"] = (h.get("messages") or {}).get("help") or []
    sp["_options"] = brain._seen_before(name, h.get("options") or [])
    sp["_why"] = ["a person holds this seat"]
    me = next((a for a in tl.get("agents") or [] if a.get("name") == name), {})
    for stage in ("workshop", "mill", "farm"):
        g = next((brain_mod._output_of(b) for b in me.get("buildings") or []
                  if str(b.get("building_type", "")) == stage and brain_mod._output_of(b)), None)
        if g:
            sp["_good_en"] = g
            break
    text = brain_mod.build_unified_prompt(city, [sp], brain.memory, brain.lang, "json")
    return sp, city, text, schema


def read_answer(line, brain_mod):
    """A line typed at the desk as a decision. Returns (decision or None, error)."""
    line = line.strip()
    if not line:
        line = '{"orders": []}'
    if line.startswith("["):
        line = '{"orders": ' + line + "}"
    got = brain_mod.parse_json_decision(line)
    if got is None:
        return None, "not a decision object: write {\"orders\":[...]} or [...]"
    got["plan"] = got["plan"] or "KEEP"
    return got, ""


def take(brain, sp, city, name, got, schema):
    """The second half: commit through the gates, record in the house's memory. Returns the thought."""
    return brain._take(sp, {name: got}, "person", city, None, schema)


def _main_good(sp):
    return sp.get("_main_good")


def people_panel(sim, tl, name):
    """Letters waiting for an answer, what others wrote this turn, and the record with each house dealt with."""
    from c1600.systems import relations
    L = ["", "LETTERS AND PEOPLE"]
    book = getattr(sim, "messages", None)
    waiting = book.offers_to(name) if book is not None else []
    for m in waiting:
        L.append("  #{} from {}: {}{}   -> accept {} / reject {}".format(
            m["id"], m["from"], m["terms_text"], (' -- "' + m["words"] + '"') if m["words"] else "", m["id"], m["id"]))
    for e in (tl.get("messages") or {}).get("events") or []:
        if e.get("to") != name:
            continue
        if e.get("kind") == "SAY":
            L.append('  {} writes: "{}"'.format(e["from"], e.get("words", "")))
        elif e.get("kind") == "OUTCOME":
            L.append("  {} answers your offer ({}): {}".format(e["from"], e.get("terms_text", ""), e.get("outcome", "")))
    if len(L) == 2:
        L.append("  No letters. Nobody writes to a house that has not written, traded or joined a guild: type who.")
    mine = relations.lines_for(tl.get("relations") or {}, name, limit=6)
    L += mine if mine else ["  Who you deal with: nobody yet."]
    return L


def _worth_rank(tl, brain_mod):
    mk = tl.get("market") or {}
    alive = [a for a in tl.get("agents") or [] if not a.get("bankrupt")]
    order = sorted(alive, key=lambda a: -brain_mod._worth(a, mk))
    return {a["name"]: (i + 1, brain_mod._worth(a, mk)) for i, a in enumerate(order)}


def _makes(agent, brain_mod):
    out = []
    for b in agent.get("buildings") or []:
        g = brain_mod._output_of(b)
        if g and g not in out:
            out.append(g)
    return out


def who(tl, name, brain_mod):
    """Every living house: its head and family, its trade, its rank, and your record with it."""
    hh = (tl.get("people") or {}).get("households") or {}
    rel = tl.get("relations") or {}
    rank = _worth_rank(tl, brain_mod)
    mine = set(_makes(next((a for a in tl.get("agents") or [] if a["name"] == name), {}), brain_mod))
    L = ["", "{:<28} {:>4}  {:<30} {:<24} {}".format("house", "rank", "head (age, temper)", "of age to marry", "makes / your record")]
    for a in sorted((a for a in tl.get("agents") or [] if not a.get("bankrupt")), key=lambda a: rank[a["name"]][0]):
        n = a["name"]
        h = hh.get(n) or {}
        hd = h.get("head") or {}
        head = "{} ({}, {})".format(hd.get("name", "?"), hd.get("age", "?"), hd.get("temper", "?")) if hd else "(a steward)"
        kids = ", ".join("{} {}{}".format(c["name"], "m" if c["sex"] == "m" else "f", c["age"]) for c in h.get("children") or []
                         if not c["married"] and c["age"] >= (18 if c["sex"] == "m" else 15))
        makes = _makes(a, brain_mod)
        notes = [", ".join(makes)]
        if n != name and mine & set(makes):
            notes.append("RIVAL")
        pair = next((p for p in rel.values() if {p["a"], p["b"]} == {name, n}), None)
        if pair:
            notes.append("kin" if pair.get("kin") else "dealt with since turn {}".format(pair["since"]))
        L.append("{:<28} {:>4}  {:<30} {:<24} {}".format(("* " if n == name else "") + n[:26], rank[n][0], head[:30], kids[:24] or "-", "; ".join(x for x in notes if x)))
    return L


def house(tl, sim, me, query, brain_mod):
    from c1600.systems import people; from c1600.systems import relations
    names = [a["name"] for a in tl.get("agents") or []]
    n = next((x for x in names if _plain(x) == _plain(query)), None) or next((x for x in names if _plain(query) in _plain(x)), None)
    if n is None:
        return ["  No house like {!r}.".format(query)]
    a = next(x for x in tl["agents"] if x["name"] == n)
    rank = _worth_rank(tl, brain_mod)
    L = ["", "{} -- rank {} of {}, makes {}".format(n, rank.get(n, ("-",))[0], len(rank), ", ".join(_makes(a, brain_mod)) or "nothing")]
    L += [l.replace("Your household", "Its household").replace("You are", "Head:") for l in people.household_lines(tl.get("people") or {}, n)]
    pair = next((p for p in (tl.get("relations") or {}).values() if {p["a"], p["b"]} == {me, n}), None)
    if pair:
        L.append("  Between you:")
        L += ["    turn {}: {}".format(e.get("turn"), e.get("text", e.get("what", ""))) for e in pair["events"]]
    else:
        L.append("  Between you: nothing on record.")
    return L


def plain_words(line, name, sim, sp):
    """A line of plain words as a decision object. Returns (decision dict or None, error)."""
    names = [a.name for a in sim.agents] + ["El Gobernador"]
    def find(q):
        q = _plain(q)
        return next((x for x in names if _plain(x) == q), None) or next((x for x in names if q and q in _plain(x)), None)
    orders, msgs = [], []
    for part in [x.strip() for x in line.split(";") if x.strip()]:
        w = part.split()
        k = w[0].lower()
        try:
            if k == "say":
                to, words = part[3:].split(":", 1)
                msgs.append({"kind": "SAY", "to": find(to), "words": words.strip()})
            elif k in ("accept", "reject"):
                msgs.append({"kind": k.upper(), "ref": int(w[1].lstrip("#"))})
            elif k == "spy":
                msgs.append({"kind": "SPY", "to": find(" ".join(w[1:]))})
            elif k == "gremio":
                msgs.append({"kind": "OFFER", "to": find(" ".join(w[1:-1])),
                             "terms": {"verb": "GREMIO", "good": sp.get("_good_en") or "clothing", "floor": float(w[-1])}})
            elif k == "buy":
                msgs.append({"kind": "OFFER", "to": find(" ".join(w[1:-3])),
                             "terms": {"verb": "BUY", "good": w[-3], "qty": float(w[-2]), "price": float(w[-1])}})
            elif k in ("loan", "borrow"):
                msgs.append({"kind": "OFFER", "to": find(" ".join(w[1:-3])),
                             "terms": {"verb": k.upper(), "amount": float(w[-3]), "rate": float(w[-2].rstrip("%")), "turns": int(w[-1])}})
            elif k == "marry":
                mine = w[-1].lower() == "mine"
                body = w[1:-1] if mine else w[1:]
                to = find(" ".join(body[:-1]))
                msgs.append({"kind": "OFFER", "to": to, "terms": {"verb": "MARRY", "son_of": name if mine else to, "dowry": float(body[-1])}})
            elif k == "gift":
                orders.append({"verb": "GIFT", "house": find(" ".join(w[1:-1])), "amount": float(w[-1])})
            elif k == "price":
                orders.append({"verb": "PRICE", "good": w[1], "pct": float(w[2].rstrip("%"))})
            elif k in ("hire", "fire"):
                orders.append({"verb": k.upper(), "n": int(w[1])})
            elif k == "stand":
                orders.append({"verb": "STAND"})
            elif k == "withdraw":
                orders.append({"verb": "WITHDRAW"})
            else:
                return None, "do not know {!r}".format(k)
        except (ValueError, IndexError):
            return None, "cannot read {!r}".format(part)
    return {"orders": orders, "messages": msgs}, ""


def main():
    ap = argparse.ArgumentParser(description="Sit at the desk of one house and play it by hand.")
    ap.add_argument("--house", default="Casa Aguirre")
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--turns", type=int, default=20)
    ap.add_argument("--answers", default=None, help="a file with one answer per line (a scripted run)")
    ap.add_argument("--short", action="store_true", help="do not print the briefing (scripted checks)")
    ap.add_argument("--neighbours", default="", help="houses a local model plays, separated by commas")
    ap.add_argument("--local", default="http://127.0.0.1:8090", help="the local model server (OpenAI-compatible)")
    ap.add_argument("--local-model", default="llama-3.1-8b")
    ap.add_argument("--every", type=int, default=2, help="a neighbour decides at least every this many turns")
    args = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass

    sim, brain, brain_mod, agent_actions, name = setup(args.house, args.seed, args.scenario)
    hood, seen_id = None, 0
    if args.neighbours.strip():
        hood, cast = neighbours_brain(sim, brain_mod, agent_actions, [h for h in args.neighbours.split(",") if h.strip()],
                                      args.local, args.local_model, args.seed, args.every)
        print("Played by the local model: {}.".format(", ".join(cast)))
    scripted = None
    if args.answers:
        with open(args.answers, encoding="utf-8") as fh:
            scripted = [l.rstrip("\n") for l in fh]

    def ask(prompt):
        if scripted is not None:
            line = scripted.pop(0) if scripted else ""
            print(prompt + line)
            return line
        try:
            return input(prompt)
        except EOFError:
            return "q"

    print("You hold the seat of {} (seed {}, scenario {}, {} turns).".format(name, args.seed, args.scenario, args.turns))
    first, record, sp = True, [], None
    for _ in range(args.turns):
        with contextlib.redirect_stdout(io.StringIO()):
            tl = sim.run_turn()
        agent_actions.expire(sim, sim.turn)
        for line in tl.get("chronicle") or []:
            print("   ~ crónica: {}".format(line))
        if hood is not None:                             # the neighbours decide first, so their letters are on the desk
            import time as _t
            t0 = _t.time()
            hood.submit(tl)
            for t in hood.thoughts_since(seen_id):
                seen_id = t["id"]
                if t.get("source") == "offline":
                    continue
                print("   ~ {}: {} [{}]".format(t["name"], t["voice"][:150], t["action"][:150]))
            print("   (the neighbours took {:.0f} s; model errors so far: {})".format(_t.time() - t0, hood.stats["errors"]))
        sp, city, text, schema = brief(brain, brain_mod, tl, name)
        if sp is None:
            print("\nThe house has failed. The desk is empty.")
            break
        shown = text if first else text[max(0, text.find(BRIEFING_START) - 81):]
        first = False
        if not args.short:
            print(shown)
        print("\n".join(people_panel(sim, tl, name)))
        print("\n[turn {}] {} -- {}".format(city["turn"], name, sp.get("_score", "")))
        while True:
            line = ask("desk> ")
            if line.strip() == "?":
                print(text)
                continue
            if line.strip().lower() == "q":
                print("You leave the desk at turn {}.".format(city["turn"]))
                return
            if line.strip().lower() == "who":
                print("\n".join(who(tl, name, brain_mod)))
                continue
            if line.strip().lower().startswith("house "):
                print("\n".join(house(tl, sim, name, line.strip()[6:], brain_mod)))
                continue
            if line.strip() and line.strip()[0] not in "{[":
                d, err = plain_words(line, name, sim, sp)
                line = json.dumps(d, ensure_ascii=False) if d is not None else line
            got, err = read_answer(line, brain_mod)
            if got is None:
                print("   " + err)
                if scripted is not None:
                    got, _ = read_answer("", brain_mod)
                else:
                    continue
            if got["orders"] or got["messages"]:
                seen = brain.on_preview(name, got["orders"], city["turn"], got["messages"])
                bad = [r for r in seen if not r["applied"]]
                for r in seen:
                    print("   steward: {} -> {} {}".format(r["text"], "would go through" if r["applied"] else "WOULD BE REFUSED", r["message"]))
                if bad and scripted is None and ask("   send it as it is? (y/n) ").strip().lower() != "y":
                    continue
            t = take(brain, sp, city, name, got, schema)
            print("   done: {} -> {} | {}".format(t["action"], "OK" if t["action_applied"] else "NOT ALL", t["action_result"]))
            record.append({"turn": t["turn"], "action": t["action"], "applied": t["action_applied"], "result": t["action_result"]})
            break
    print("\nEnd of the run at turn {}. {}".format(sim.turn, (sp or {}).get("_score", "")))
    out = os.path.join(ROOT, "logs")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "seat_desk_{}_{}.json".format(_plain(name).replace(" ", "_"), args.seed))
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"house": name, "seed": args.seed, "scenario": args.scenario, "turns": sim.turn, "decisions": record}, fh,
                  ensure_ascii=False, indent=1)
    print("Record: {}".format(path))


if __name__ == "__main__":
    main()
