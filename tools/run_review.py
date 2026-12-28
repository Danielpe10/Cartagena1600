# -*- coding: utf-8 -*-
"""tools/run_review.py -- an economy reading of one run's turn log (docs/archive/ECONOMY_REVIEW_2026-12-28.md).

    python tools/run_review.py logs/runs/<folder>/turns.jsonl          # a recorded run (play_server.py writes it)
    python tools/run_review.py --control 42 100                        # a rule-only run of that seed and length, read the same way
    python tools/run_review.py <turns.jsonl> --window 51 100           # the goods and needs tables over those turns

Reads only. A recorded run is read from its file; --control plays the 1586 start of `cartagena_1600` with no model in
golden.clean_room (nothing written to logs/) and reads the logs in memory. Prints: the city at marked turns (people,
contentment, money and who holds it, hands at work), ratios by 25-turn window, the money that crossed the city's
edge and the payments to households by label, each good's makers, buyers and price against its bounds, the needs
met by class, and every house's gold, cash flow and hands.
"""
from __future__ import annotations

import argparse
import collections as C
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def gini(xs):
    xs = sorted(max(0.0, x) for x in xs); n = len(xs); s = sum(xs)
    if not n or s <= 0: return 0.0
    return sum((2 * (i + 1) - n - 1) * x for i, x in enumerate(xs)) / (n * s)

def run(lines, bounds, upto=None):
    T = []                                   # per-turn rows
    flows_out = C.defaultdict(lambda: C.defaultdict(float))   # window -> label -> sum
    flows_hh = C.defaultdict(lambda: C.defaultdict(float))
    good = C.defaultdict(lambda: C.defaultdict(lambda: C.defaultdict(float)))  # window -> good -> measure
    agents = {}
    trade_val = C.defaultdict(lambda: C.defaultdict(float))
    buyers_other = C.Counter(); sellers_other = C.Counter()
    events = C.Counter()
    run_at = {}; pinned = C.defaultdict(int); pin_side = {}
    prices = C.defaultdict(list)
    if True:
        for line in lines:
            t = json.loads(line) if isinstance(line, str) else line; n = t["turn"]
            if upto and n > upto: break
            w = "t%03d-%03d" % (((n - 1) // 25) * 25 + 1, ((n - 1) // 25) * 25 + 25)
            tw, gv, fl, mk = t["town"], t["governor"], t.get("flows") or {}, t["market"]
            names = {a["name"] for a in t["agents"]}
            live = [a for a in t["agents"] if not a.get("bankrupt")]
            casas = [a for a in live if a.get("agent_type") == "casa"]
            merch = [a for a in live if a.get("agent_type") == "merchant"]
            dem = C.defaultdict(float); fil = C.defaultdict(float)
            asked = {}; filled_v = {}
            for c, d in tw["strata_demand"].items():
                asked[c] = sum(q * mk.get(g, 0) for g, q in d.items())
                filled_v[c] = sum(q * mk.get(g, 0) for g, q in tw["strata_filled"][c].items())
                for g, q in d.items(): dem[g] += q
                for g, q in tw["strata_filled"][c].items(): fil[g] += q
            prod = C.defaultdict(float)
            for a in live:
                for b in a.get("buildings") or []:
                    for g, q in (b.get("production_this_turn") or {}).items(): prod[g] += q
            inv_val = sum(q * mk.get(g, 0) for a in live for g, q in (a.get("inventory") or {}).items())
            stored_val = sum(q * mk.get(g, 0) for a in live for g, q in (a.get("stored") or {}).items() if isinstance(q, (int, float)))
            for g in set(dem) | set(prod) | set(mk):
                G = good[w][g]
                G["demand"] += dem.get(g, 0); G["filled"] += fil.get(g, 0); G["prod"] += prod.get(g, 0)
                G["price_sum"] += mk.get(g, 0); G["n"] += 1
            for g, p in mk.items():
                prices[g].append(p)
                lo, hi = bounds.get(g, (None, None))
                side = None
                if lo is not None:
                    if p <= lo * 1.001: side = "floor"
                    elif p >= hi * 0.999: side = "ceiling"
                run_at[g] = (run_at.get(g, (0, None))[0] + 1, side) if side else (0, None)
                if side: pinned[g] += 1; pin_side[g] = side
            tv = 0.0; tax = 0.0
            for tr in t["trades"]:
                v = tr["qty"] * tr["price"]; tv += v; tax += tr.get("tax", 0) or 0
                trade_val[w][tr["resource"]] += v
                if tr["buyer"] not in names: buyers_other[tr["buyer"]] += v
                if tr["seller"] not in names: sellers_other[tr["seller"]] += v
            for e in t["events"]:
                events[e.get("kind") or e.get("name")] += 1
            for k, v in (fl.get("outside") or {}).items(): flows_out[w][k] += v
            for k, v in (fl.get("households") or {}).items(): flows_hh[w][k] += v
            for a in t["agents"]:
                A = agents.setdefault(a["name"], {"type": a.get("agent_type"), "arch": a.get("archetype"), "gold0": a["gold"], "cf": 0.0, "rev": 0.0, "cost": 0.0,
                                                  "neg": 0, "turns": 0, "kinds": set(), "chains": set(), "w": 0, "cap": 0, "gold_series": []})
                A["gold"] = a["gold"]; A["bankrupt"] = a.get("bankrupt", False)
                A["cf"] += a.get("true_cash_flow", 0) or 0; A["rev"] += a.get("revenue_this_turn", 0) or 0; A["cost"] += a.get("cost_this_turn", 0) or 0
                A["neg"] += 1 if (a.get("true_cash_flow", 0) or 0) < 0 else 0; A["turns"] += 1
                A["w"] += a.get("workers", 0) or 0; A["cap"] += a.get("worker_cap", 0) or 0
                for b in a.get("buildings") or []:
                    A["kinds"].add(b.get("building_type")); A["chains"].add(b.get("chain"))
                if n % 5 == 0 or n == 1: A["gold_series"].append((n, round(a["gold"])))
                A["loans"] = len(a.get("active_loans") or [])
                A["inv_val"] = round(sum(q * mk.get(g, 0) for g, q in (a.get("inventory") or {}).items()))
            sg = tw.get("strata_gold") or {}
            T.append({
                "turn": n, "pop": tw["population"], "happy": tw["happiness"], "sh": tw["strata_happiness"],
                "treasury": gv["treasury"], "tax_turn": tw.get("tax_this_turn"), "money": fl.get("money_stock"), "net_out": fl.get("net_outside"),
                "unexpl": fl.get("unexplained"), "sg": sg, "si": tw.get("strata_income"), "ss": tw.get("strata_spent"),
                "asked": asked, "filled_v": filled_v, "casa_gold": sum(a["gold"] for a in casas), "merch_gold": sum(a["gold"] for a in merch),
                "workers": sum(a.get("workers", 0) for a in casas), "cap": sum(a.get("worker_cap", 0) for a in casas),
                "labour_pool": tw.get("labour_pool"), "avail": tw.get("available_workers"), "bankrupt": sum(1 for a in t["agents"] if a.get("bankrupt")),
                "n_agents": len(t["agents"]), "gini_h": round(gini([a["gold"] for a in live]), 3), "trade_val": tv, "tax_trades": tax,
                "inv_val": inv_val, "stored_val": stored_val, "basic_met": tw.get("basic_met"), "food_met": tw.get("food_met"),
                "housing_cap": tw.get("housing_capacity"), "slum": tw.get("slum_index"), "budget": tw.get("consumer_budget"),
                "neg_cf": sum(1 for a in live if (a.get("true_cash_flow", 0) or 0) < 0), "profit": sum((a.get("true_cash_flow", 0) or 0) for a in live),
                "rebuilt": (t.get("city") or {}).get("rebuilt_share"), "wall": (t.get("muralla") or {}).get("built"),
                "censo_out": (t.get("censos") or {}).get("lent_out"), "loans": len((t.get("politics") or {}).get("loans") or []),
                "tiendas_spent": (t.get("tiendas") or {}).get("spent"), "hfund": gv.get("housing_build_fund"), "tax_rate": gv.get("tax_rate"),
                "needs_met": tw.get("needs_met"),
            })
    for A in agents.values():
        A["kinds"] = sorted(x for x in A["kinds"] if x); A["chains"] = sorted(x for x in A["chains"] if x)
    px = {g: {"first": v[0], "last": v[-1], "min": min(v), "max": max(v), "mean": round(sum(v) / len(v), 2),
              "lo": bounds.get(g, (None, None))[0], "hi": bounds.get(g, (None, None))[1], "pinned_turns": pinned.get(g, 0), "side": pin_side.get(g)} for g, v in prices.items()}
    return {"T": T, "flows_out": flows_out, "flows_hh": flows_hh, "good": good, "agents": agents, "trade_val": trade_val,
            "buyers_other": buyers_other.most_common(15), "sellers_other": sellers_other.most_common(15), "events": events.most_common(60), "px": px}

def macro(r, marks):
    T = {x["turn"]: x for x in r["T"]}
    last = max(T)
    print("turn |   pop | happy  poor/mid/high   | treasury | money   | houses' gold (share) | hh gold p/m/h          | work/cap (pool, idle) | bankrupt | gini | spent/asked | basic/food met | rebuilt wall | negCF")
    for m in [x for x in marks if x <= last] + ([last] if last not in marks else []):
        x = T[m]; sg = x["sg"] or {}
        a = sum(x["asked"].values()); s = sum((x["ss"] or {}).values())
        hg = x["casa_gold"] + x["merch_gold"]
        print("%4d | %5d | %.2f  %.2f/%.2f/%.2f | %8.0f | %7.0f | %7.0f (%.2f) | %6.0f/%6.0f/%6.0f | %4d/%4d (%d, %d) | %d/%d | %.2f | %.2f | %s/%s | %s %s | %d" % (
            m, x["pop"], x["happy"], x["sh"]["poor"], x["sh"]["middle"], x["sh"]["high"], x["treasury"], x["money"] or 0, hg, hg / x["money"] if x["money"] else 0,
            sg.get("poor", 0), sg.get("middle", 0), sg.get("high", 0), x["workers"], x["cap"], x["labour_pool"] or 0, x["avail"] or 0, x["bankrupt"], x["n_agents"],
            x["gini_h"], s / a if a else 0, x["basic_met"], x["food_met"], x["rebuilt"], x["wall"], x["neg_cf"]))
def windows(r):
    T = r["T"]
    print("\nwindow    | spent/asked | filled value/asked | hh income p/m/h a turn | hh spent p/m/h a turn | net outside a turn | trade value a turn | tax a turn | houses' profit a turn | unexpl max")
    for i in range(0, len(T), 25):
        W = T[i:i + 25]
        if len(W) < 10: continue
        n = len(W); a = sum(sum(x["asked"].values()) for x in W); s = sum(sum(x["ss"].values()) for x in W); f = sum(sum(x["filled_v"].values()) for x in W)
        inc = [sum(x["si"][c] for x in W) / n for c in ("poor", "middle", "high")]; sp = [sum(x["ss"][c] for x in W) / n for c in ("poor", "middle", "high")]
        print("t%03d-%03d | %.3f | %.3f | %5.0f/%5.0f/%5.0f | %5.0f/%5.0f/%5.0f | %7.0f | %7.0f | %5.0f | %6.0f | %.3f" % (
            W[0]["turn"], W[-1]["turn"], s / a, f / a, inc[0], inc[1], inc[2], sp[0], sp[1], sp[2], sum(x["net_out"] or 0 for x in W) / n,
            sum(x["trade_val"] for x in W) / n, sum(x["tax_turn"] or 0 for x in W) / n, sum(x["profit"] for x in W) / n, max(abs(x["unexpl"] or 0) for x in W)))
def flows(r, upto=100):
    out = {}; hh = {}; n = 0
    for w, d in r["flows_out"].items():
        if int(w[1:4]) > upto: continue
        n += 25
        for k, v in d.items(): out[k] = out.get(k, 0) + v
    for w, d in r["flows_hh"].items():
        if int(w[1:4]) > upto: continue
        for k, v in d.items(): hh[k] = hh.get(k, 0) + v
    n = min(n, len(r["T"]))
    print("\nOutside flows, total turns 1-%d (+ = money into the city), a turn in brackets" % n)
    for k, v in sorted(out.items(), key=lambda kv: -kv[1]): print("  %-62s %9.0f  (%7.1f)" % (k, v, v / n))
    print("  %-62s %9.0f  (%7.1f)" % ("NET", sum(out.values()), sum(out.values()) / n))
    print("Payments to households, turns 1-%d" % n)
    tot = sum(hh.values())
    for k, v in sorted(hh.items(), key=lambda kv: -kv[1]): print("  %-62s %9.0f  (%7.1f)  %4.1f%%" % (k, v, v / n, 100 * v / tot))
    by = {}
    for k, v in hh.items(): by[k.split(":")[0]] = by.get(k.split(":")[0], 0) + v
    print("  by class a turn:", {k: round(v / n) for k, v in by.items()}, "total", round(tot / n))
def goods(r, lo_t, hi_t):
    G = C.defaultdict(lambda: C.defaultdict(float)); TV = C.defaultdict(float)
    for w, d in r["good"].items():
        if lo_t <= int(w[1:4]) <= hi_t:
            for g, m in d.items():
                for k, v in m.items(): G[g][k] += v
            for g, v in r["trade_val"].get(w, {}).items(): TV[g] += v
    T = [x for x in r["T"] if lo_t <= x["turn"] <= hi_t]; n = max(1, len(T))
    print("\nGoods, turns %d-%d: made a turn | trade value a turn | mean price (base; floor-ceiling) | whole run: min-max, turns at a bound" % (lo_t, hi_t))
    for tv, g in sorted(((TV.get(g, 0) / n, g) for g in G), reverse=True):
        m, px = G[g], r["px"].get(g, {})
        if m["prod"] <= 0 and tv <= 0: continue
        print("  %-15s %7.1f | %7.0f | %6.2f (%s; %s-%s) | %s-%s, %s %s" % (g, m["prod"] / n, tv, m["price_sum"] / max(1, m["n"]), r["base"].get(g),
              round(px.get("lo") or 0, 2), round(px.get("hi") or 0, 2), px.get("min"), px.get("max"), px.get("pinned_turns"), px.get("side") or ""))
    acc = C.defaultdict(lambda: C.defaultdict(list))
    for x in T:
        for c, d in (x.get("needs_met") or {}).items():
            for k, v in d.items(): acc[c][k].append(v)
    print("\nNeeds met, mean over turns %d-%d:" % (lo_t, hi_t))
    for c in ("poor", "middle", "high"):
        print("  %-6s" % c, ", ".join("%s %.2f" % (k, sum(v) / len(v)) for k, v in acc[c].items()))
    print("  contentment: town %.3f, poor %.3f, middle %.3f, high %.3f" % tuple(
        [sum(x["happy"] for x in T) / n] + [sum(x["sh"][c] for x in T) / n for c in ("poor", "middle", "high")]))
    print("\nBuyers that are not houses (value, whole run):", r["buyers_other"][:8])
    print("Sellers that are not houses:", r["sellers_other"][:8])


def houses(r):
    A = r["agents"]; rows = []
    for name, a in A.items():
        rows.append((a["gold"] - a["gold0"], name, "/".join(a["kinds"]) or a["type"], "/".join(a["chains"]), a))
    print("\n%-26s %-16s %-12s | gold start -> end (change) | cash flow a turn | turns losing | hands/room" % ("house", "kind", "chain"))
    for d, name, kind, ch, a in sorted(rows, key=lambda x: -x[0]):
        print("%-26s %-16s %-12s | %6.0f -> %7.0f (%+7.0f) | %+7.1f | %3d%% | %4.0f/%4.0f%s" % (name[:26], kind[:16], ch[:12], a["gold0"], a["gold"], d,
              a["cf"] / a["turns"], 100 * a["neg"] / a["turns"], a["w"] / a["turns"], a["cap"] / a["turns"], "  BANKRUPT" if a.get("bankrupt") else ""))
    by = C.defaultdict(lambda: [0, 0.0, 0.0])
    for d, name, kind, ch, a in rows:
        b = by[kind]; b[0] += 1; b[1] += a["gold0"]; b[2] += a["gold"]
    print("by kind: houses, gold start -> end")
    for k, b in sorted(by.items(), key=lambda kv: -kv[1][2]): print("  %-22s %2d  %7.0f -> %7.0f" % (k, b[0], b[1], b[2]))


def control(seed: int, turns: int) -> list:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import golden
    from c1600.sim import config
    config.START_1586_THIRDS = True
    from c1600.sim.engine import SimEngine
    with golden.clean_room():
        e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
        return [json.loads(json.dumps(e.run_turn(), default=str)) for _ in range(turns)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", help="a run's turns.jsonl")
    ap.add_argument("--control", nargs=2, type=int, metavar=("SEED", "TURNS"))
    ap.add_argument("--window", nargs=2, type=int, default=[51, 100], metavar=("FROM", "TO"))
    a = ap.parse_args()
    if not a.path and not a.control:
        ap.error("give a turns.jsonl or --control SEED TURNS")
    from c1600.sim import config
    from c1600.systems import market as M
    cls = [v for v in vars(M).values() if isinstance(v, type) and hasattr(v, "_PRICE_CEIL_MULT")][0]
    bounds = {g: (b * config.PRICE_FLOOR_MULT, b * cls._PRICE_CEIL_MULT.get(g, config.PRICE_CEIL_MULT)) for g, b in M.BASE_PRICES.items()}
    if a.control:
        r = run(control(*a.control), bounds)
    else:
        with open(a.path, encoding="utf-8") as f:
            r = run(f, bounds)
    r["base"] = dict(M.BASE_PRICES)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    macro(r, [1, 10, 25, 50, 75, 100, 150, 200, 300, 400, 500])
    windows(r); flows(r, upto=10 ** 6); goods(r, *a.window); houses(r)


if __name__ == "__main__":
    main()
