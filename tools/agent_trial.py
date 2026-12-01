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
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "cerebro"))


def worth(agent, base_prices):
    return agent.gold + sum(q * base_prices.get(g, 0.0) for g, q in agent.inventory.items())


def run(seed, scenario, turns, house=None, provider="offline", budget=1.0, quiet=False):
    import importlib
    import agent_actions, resources
    importlib.reload(agent_actions)                      # fresh override table per run
    from engine import SimEngine
    import cerebro_cartagena as brain_mod

    with contextlib.redirect_stdout(io.StringIO()):
        sim = SimEngine(seed=seed, verbose=False, scenario=scenario)
    names = [a.name for a in sim.agents]
    if house and house not in names:
        raise SystemExit("No house called {!r} in scenario {}. Houses: {}".format(house, scenario, ", ".join(names)))
    brain = None
    agent_actions.PERSISTENT_HOUSES = {house} if house else set()
    if house:
        brain = brain_mod.Cerebro(provider=provider, background=False, cast=[house],
                                  governor_every=0, budget_usd=budget, seed=seed)
        brain.on_action = lambda n, a, t: agent_actions.apply(sim, n, a, sim.turn, brain_mod.GOOD_ES)
    orders, seen = [], 0
    for _ in range(turns):
        tl = sim.run_turn()
        if brain is None:
            continue
        agent_actions.expire(sim, sim.turn)
        brain.submit(tl)
        for t in brain.thoughts_since(seen):
            seen = t["id"]
            orders.append({k: t[k] for k in ("turn", "action", "action_applied", "action_result", "mood", "voice", "plan", "source")})
            if not quiet:
                print("[T{:03d}] {:<10} {} -> {} {}".format(t["turn"], t["source"], t["action"],
                      "OK" if t["action_applied"] else "NO", t["action_result"]))
                print("        «{}»".format(t["voice"][:140]))
    prices = dict(resources.BASE_PRICES); prices.update(sim.market.last_price)   # stock at today's prices
    ranked = sorted(sim.agents, key=lambda a: -worth(a, prices))
    table = {a.name: {"rank": i + 1, "gold": round(a.gold, 1), "worth": round(worth(a, prices), 1),
                      "workers": getattr(a, "workers", 0), "bankrupt": bool(a.bankrupt)}
             for i, a in enumerate(ranked)}
    memory = brain.mem[house].to_dict() if (brain and house in brain.mem) else None
    return table, orders, (brain.status() if brain else None), memory


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--house", default="Casa Aguirre", help="the one model-driven house")
    ap.add_argument("--turns", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--provider", default="offline", help="offline | xai | gemini | anthropic")
    ap.add_argument("--budget", type=float, default=1.0, help="USD cap for this run")
    args = ap.parse_args()

    print("A. rules only ...")
    base, _, _, _ = run(args.seed, args.scenario, args.turns)
    print("B. {} driven by {} (budget {} USD) ...".format(args.house, args.provider, args.budget))
    trial, orders, status, memory = run(args.seed, args.scenario, args.turns, args.house, args.provider, args.budget)

    a, b = base[args.house], trial[args.house]
    applied = sum(1 for o in orders if o["action_applied"])
    live = sum(1 for o in orders if o["source"] not in ("offline",))
    print("\n{} after {} turns (seed {}, {})".format(args.house, args.turns, args.seed, args.scenario))
    print("                    rules      agent")
    for k in ("gold", "worth", "workers", "rank"):
        print("  {:<10} {:>12} {:>10}".format(k, a[k], b[k]))
    print("  orders: {} given, {} applied, {} from the live model".format(len(orders), applied, live))
    if status:
        print("  model: {}  calls {}  errors {}  tokens in/out {}/{}  est. cost {} USD of {}{}".format(
            status.get("model_used", status.get("model")), status["calls"], status["errors"],
            status["tokens_in"], status["tokens_out"], status["cost_usd"], status["budget_usd"],
            "  (STOPPED AT BUDGET)" if status["budget_stopped"] else ""))
        if status["last_error"]:
            print("  last error: {}".format(status["last_error"]))
    if memory:
        print("  plans: {} made, kept {} turns in all; reflections: {}".format(
            status["plans_new"], status["plans_kept"], status["reflections"]))
        if memory.get("creed"):
            print("  creed: {}".format(memory["creed"]))
        for l in memory.get("lessons") or []:
            print("  lesson (turn {}): {}".format(l["turn"], l["text"]))
    out = os.path.join(ROOT, "logs", "agent_trial_{}.json".format(time.strftime("%Y%m%d_%H%M%S")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"args": vars(args), "house_rules": a, "house_agent": b, "orders": orders, "status": status, "memory": memory,
                   "table_rules": base, "table_agent": trial}, f, ensure_ascii=False, indent=1)
    print("  saved: {}".format(out))


if __name__ == "__main__":
    main()
