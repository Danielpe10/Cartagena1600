# -*- coding: utf-8 -*-
"""tools/local_model_check.py -- can a model on this machine hold a seat?

Gives a local OpenAI-compatible server (llama.cpp's llama-server) the real briefing of one
house for a few turns, with the decision schema, and reports: seconds per decision, tokens,
whether the answer is a valid decision, and what the gates say of its orders. Nothing is
committed to the city: answers are previewed only, and the house holds.

    python tools/local_model_check.py --url http://127.0.0.1:8090 --turns 4
"""
import argparse, contextlib, io, json, os, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "cerebro"))


def call(url, prompt, schema, model, max_tokens):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.3, "max_tokens": max_tokens}
    if schema is not None:
        body["response_format"] = {"type": "json_schema", "json_schema": {"name": "decision", "strict": True, "schema": schema}}
    req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as resp:
        d = json.loads(resp.read().decode("utf-8"))
    return d, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8090")
    ap.add_argument("--model", default="llama-3.1-8b")
    ap.add_argument("--house", default="Casa Aguirre")
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--turns", type=int, default=4)
    ap.add_argument("--no-schema", action="store_true")
    ap.add_argument("--max-tokens", type=int, default=700)
    args = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    import seat_desk
    sim, brain, brain_mod, agent_actions, name = seat_desk.setup(args.house, args.seed, "cartagena_1600")
    rows = []
    for _ in range(args.turns):
        with contextlib.redirect_stdout(io.StringIO()):
            tl = sim.run_turn()
        agent_actions.expire(sim, sim.turn)
        sp, city, text, schema = seat_desk.brief(brain, brain_mod, tl, name)
        if sp is None:
            break
        try:
            d, secs = call(args.url, text, None if args.no_schema else schema, args.model, args.max_tokens)
        except Exception as e:
            print("turn {}: call failed: {}".format(city["turn"], str(e)[:300]))
            body = getattr(e, "read", None)
            if body:
                print("   " + e.read().decode("utf-8", "replace")[:500])
            continue
        raw = d["choices"][0]["message"]["content"]
        u, tm = d.get("usage") or {}, d.get("timings") or {}
        got = brain_mod.parse_json_decision(raw)
        seen = []
        if got and (got["orders"] or got["messages"]):
            try:
                seen = brain.on_preview(name, got["orders"], city["turn"], got["messages"])
            except Exception as e:
                seen = [{"applied": False, "text": "?", "message": "preview error: {}".format(e)}]
        rows.append((secs, u.get("prompt_tokens", 0), u.get("completion_tokens", 0), bool(got)))
        print("\nturn {}: {:.1f} s | in {} tokens ({} cached) at {:.0f}/s | out {} tokens at {:.0f}/s | valid decision: {}".format(
            city["turn"], secs, u.get("prompt_tokens", 0), tm.get("cache_n", "?"), tm.get("prompt_per_second", 0) or 0,
            u.get("completion_tokens", 0), tm.get("predicted_per_second", 0) or 0, "yes" if got else "NO"))
        if got:
            print("   plan: {}".format(got["plan"][:200]))
            print("   says: {}".format(got["voice"][:200]))
            for r in seen:
                print("   {} -> {} {}".format(r["text"], "passes" if r["applied"] else "REFUSED", r["message"][:140]))
            if not seen:
                print("   (no orders, no letters)")
        else:
            print("   raw: {}".format(raw[:400]))
        take = seat_desk.read_answer("", brain_mod)[0]                 # the house holds: the check changes nothing
        seat_desk.take(brain, sp, city, name, take, schema)
    if rows:
        n = len(rows)
        print("\n{} decisions: mean {:.1f} s, mean briefing {:.0f} tokens, valid {} of {}".format(
            n, sum(r[0] for r in rows) / n, sum(r[1] for r in rows) / n, sum(1 for r in rows if r[3]), n))


if __name__ == "__main__":
    main()
