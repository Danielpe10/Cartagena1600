"""The grok rows of the bake-off dashboard's 15 December tables (s15_*), from the second laptop's runs.

The dashboard's other tables were built on the first laptop; grok-4.20 and grok-4.20 with reasoning were
played on the second (scriptoutputs/bakeoff_20261215_xai_*). This reads their score sheets and calls.jsonl
and writes one row per table in the dashboard's fields: matrix (seed by seed), economy (money and time),
behaviour, places, deeds, turns and the run log.

Run from the repository root:
    python tools/build_grok_s15_1216.py [dir]
dir (default scriptoutputs/bakeoff_page_1216) must hold the dashboard's sitting_1215.json and
sitting_1215_runs.json; the rows are written to dir/grok_s15_rows.json. Then tools/merge_s15_1216.py.
"""
import json, os, statistics, sys
from datetime import datetime

WT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WT, "scriptoutputs", "bakeoff_page_1216")
SO = os.path.join(WT, "scriptoutputs")
HOUSES = ["Casa Aguirre", "Compañía de Algodón"]
PRICE_IN, PRICE_CACHED, PRICE_OUT = 1.25, 0.20, 2.50   # cerebro_cartagena defaults, xAI list prices

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def calls(folder, contestant, seed):
    p = os.path.join(SO, folder, f"{contestant}_record", f"seed{seed}", "model", "calls.jsonl")
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

# --- the runs of each contestant: (sheet run, calls) ---
g = load(os.path.join(SO, "bakeoff_20261215_xai_s2001-2010", "grok-4.20.json"))
r1 = load(os.path.join(SO, "bakeoff_20261215_xai_s2001-2005", "grok-4.20-reasoning.json"))
r2 = load(os.path.join(SO, "bakeoff_20261215_xai_reasoning_rerun_s2002-2005", "grok-4.20-reasoning.json"))
for s in (g, r1, r2):
    assert s["code_version"] == "7a0fcd89a7" and s["git"]["commit"] == "df5bbab66f51" and s["git"]["state"] == "clean"
RUNS = {
    "grok-4.20": [(r, calls("bakeoff_20261215_xai_s2001-2010", "grok-4.20", r["seed"])) for r in g["runs"]],
    "grok-4.20-reasoning":
        [(r, calls("bakeoff_20261215_xai_s2001-2005", "grok-4.20-reasoning", 2001)) for r in r1["runs"] if r["seed"] == 2001]
        + [(r, calls("bakeoff_20261215_xai_reasoning_rerun_s2002-2005", "grok-4.20-reasoning", r["seed"])) for r in r2["runs"]],
}
assert [r["seed"] for r, _ in RUNS["grok-4.20-reasoning"]] == [2001, 2002, 2003, 2004, 2005]
NAME = {"grok-4.20": "grok-4.20", "grok-4.20-reasoning": "grok-4.20 + reasoning"}

# minutes a run with the laptop awake: the reasoning rerun slept three times (Windows log, ids 42 / 1)
SLEEPS = [("2026-12-15 23:09:21", "2026-12-16 08:23:39"), ("2026-12-16 09:15:37", "2026-12-16 10:10:18"),
          ("2026-12-16 10:47:47", "2026-12-16 10:50:29")]
T = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S")

def active_minutes(cs):
    a = T(cs[0]["started"])
    b = max(T(c["started"]).timestamp() + c["latency_s"] for c in cs)
    span = b - a.timestamp()
    for s, e in SLEEPS:
        lo, hi = max(T(s).timestamp(), a.timestamp()), min(T(e).timestamp(), b)
        if hi > lo:
            span -= hi - lo
    return span / 60

KIND = {"PRICE": "price", "DUMP": "price", "HIRE": "hands", "FIRE": "hands", "STOCK": "stock", "HOLD": "hold",
        "STAND": "council", "VOTE": "council", "AYE": "council", "NAY": "council", "TASA": "council",
        "BREAK": "council", "NOMINATE": "council", "RESOLVE": "council",
        "SAY": "talk", "OFFER": "talk", "ACCEPT": "talk", "REJECT": "talk",
        "SPY": "covert", "SMUGGLE": "covert", "DENOUNCE": "covert", "PROBANZA": "covert"}
KINDS = ["price", "hands", "stock", "hold", "council", "talk", "covert", "other"]
r1_ = lambda x, n=1: None if x is None else round(x, n)
mean = lambda xs: statistics.mean(xs) if xs else None

sit = {r["key"]: r for r in load(os.path.join(OUT, "sitting_1215.json"))}
hr_rows = load(os.path.join(OUT, "sitting_1215_runs.json"))
def seed_means(key):
    d = {}
    for r in hr_rows:
        if r["key"] == key:
            d.setdefault(r["seed"], []).append(r["worth_vs_rules_pct"])
    return {s: sum(v) / len(v) for s, v in d.items()}
ref = seed_means("haiku-thinking")

out = {k: [] for k in ["s15_matrix", "s15_economy", "s15_behaviour", "s15_places", "s15_turns", "s15_runlog"]}
out["s15_deeds"] = {}
for key, runs in RUNS.items():
    hrs = [(r, r["agents"][h]) for r, _ in runs for h in HOUSES]
    n_runs = len(runs)
    # --- matrix ---
    sm = seed_means(key)
    vals = [sm[s] for s in sorted(sm)]
    row = {"key": key, "contestant": NAME[key], "seeds": len(sm), "mean": r1_(mean(vals)), "best": r1_(max(vals)),
           "worst": r1_(min(vals)), "beat_rules": sum(v > 0 for v in vals),
           "beat_reference": sum(sm[s] > ref[s] for s in sm if s in ref), "shared_seeds": sum(s in ref for s in sm)}
    for s in range(2001, 2011):
        row[f"s{s}"] = r1_(sm.get(s))
        row[f"d{s}"] = r1_(sm[s] - ref[s]) if s in sm and s in ref else None
    out["s15_matrix"].append(row)
    # --- economy ---
    allc = [c for _, cs in runs for c in cs]
    cost = sum(c["cost_usd"] for c in allc)
    tin = sum(c["tokens_in"] for c in allc); tout = sum(c["tokens_out"] for c in allc)
    tcached = sum(c["tokens_cached"] for c in allc); treason = sum(c.get("tokens_reasoning") or 0 for c in allc)
    in_cost = sum(((c["tokens_in"] - c["tokens_cached"]) * PRICE_IN + c["tokens_cached"] * PRICE_CACHED) / 1e6 for c in allc)
    lat = sorted(c["latency_s"] for c in allc if c["ok"])
    q = lambda p: lat[min(len(lat) - 1, int(round(p * (len(lat) - 1))))]
    decisions = sum(r["report"]["decisions"] for r, _ in runs)
    mins = [active_minutes(cs) for _, cs in runs]
    per_kind = lambda k: sum(1 for c in allc if c["kind"] == k) / n_runs
    worth = sit[key]["worth_mean"]
    mpr = mean(mins)
    out["s15_economy"].append({
        "key": key, "contestant": NAME[key], "runs": n_runs, "cost_usd": round(cost, 3),
        "cost_per_run_usd": round(cost / n_runs, 3),
        "cost_100_turns_usd": round(mean([r["report"]["cost_per_100_turns_usd"] for r, _ in runs]), 2),
        "cost_per_decision_usd": round(cost / decisions, 4), "minutes_per_run": r1_(mpr),
        "hours_100_turns": r1_(mpr * 100 / 30 / 60), "call_minutes_per_run": r1_(sum(lat) / 60 / n_runs),
        "calls_per_run": r1_(len(allc) / n_runs), "decisions_per_run": r1_(decisions / n_runs),
        "repairs_per_run": r1_(per_kind("repair")), "reflects_per_run": r1_(per_kind("reflect")),
        "repair_share_pct": r1_(100 * per_kind("repair") * n_runs / len(allc)),
        "tokens_in_call": round(tin / len(allc)), "tokens_out_call": round(tout / len(allc)),
        "tokens_out_run": round(tout / n_runs), "tokens_in_run": round(tin / n_runs),
        "cached_pct": r1_(100 * tcached / tin), "p50_s": r1_(q(0.5)), "p95_s": r1_(q(0.95)), "max_s": r1_(lat[-1]),
        "thinking_share_pct": r1_(100 * treason / tout),
        "prompt_chars_call": round(mean([c["prompt_chars"] for c in allc])),
        "memory_share_pct": None, "read_tok_s": None, "write_tok_s": None, "slowest_write_tok_s": None,
        "budget_stops": sum(1 for r, _ in runs if r["model"].get("budget_stopped_turn")),
        "ceiling_usd": (g if key == "grok-4.20" else r2)["args"]["budget"],
        "worth_mean": worth, "worth_per_hour": r1_(worth / (mpr / 60)),
        "usd_per_point": round(cost / n_runs / worth, 4) if worth > 0 else None,
        "input_cost_share_pct": r1_(100 * in_cost / cost),
        "errors": sum(1 for c in allc if not c["ok"]),
    })
    # --- behaviour ---
    verbs = {}
    for _, a in hrs:
        for v, n in a["verbs"].items():
            verbs[v] = verbs.get(v, 0) + n
    orders = sum(a["orders"] for _, a in hrs); dec = sum(a["decisions"] for _, a in hrs)
    fr = [a["forecasts"] for _, a in hrs]
    b = {"key": key, "contestant": NAME[key], "house_runs": len(hrs),
         "hands_end": r1_(mean([a["workers"] for _, a in hrs])),
         "idle_turns": r1_(mean([a["idle_turns"] for _, a in hrs])),
         "glut_turns": r1_(mean([a["glut_turns"] for _, a in hrs])),
         "price_end": r1_(mean([a["price_end"] for _, a in hrs if a["price_end"] is not None])),
         "stock_end": r1_(mean([a["stock_end"] for _, a in hrs if a["stock_end"] is not None])),
         "cash_vs_rules": round(mean([a["cash"] - a["cash_rules"] for _, a in hrs])),
         "plans_made": r1_(mean([a["plans_made"] for _, a in hrs])),
         "forecasts": sum(f[1] for f in fr),
         "forecasts_right_pct": r1_(100 * sum(f[0] for f in fr) / sum(f[1] for f in fr)),
         "decisions": r1_(dec / len(hrs)), "orders_per_decision": round(orders / dec, 2),
         "orders_passed_pct": r1_(100 * sum(a["orders_passed"] for _, a in hrs) / orders),
         "same_move_mean": r1_(mean([a["same_move_streak"] for _, a in hrs])),
         "same_move_max": max(a["same_move_streak"] for _, a in hrs),
         "bankrupt": sum(bool(a["bankrupt"]) for _, a in hrs), "orders_total": orders,
         "messages_per_run": r1_(mean([r["model"]["messages_sent"] or 0 for r, _ in runs])),
         "memory_page_chars": round(mean([r["memory_page_chars"] for r, _ in runs]))}
    counts = {k: 0 for k in KINDS}
    for v, n in verbs.items():
        counts[KIND.get(v, "other")] += n
    unparsed = orders - sum(counts.values())
    assert unparsed >= 0, (key, counts, orders)
    counts["other"] += unparsed          # orders the verb count does not name (malformed and the like)
    for k in KINDS:
        b[f"n_{k}"] = counts[k]
        b[f"pct_{k}"] = r1_(100 * counts[k] / orders)
    b["n_gift"] = verbs.get("GIFT", 0)
    b["n_unnamed"] = unparsed
    b["orders_passed_total"] = sum(a["orders_passed"] for _, a in hrs)
    out["s15_behaviour"].append(b)
    # --- places ---
    p = {"key": key, "contestant": NAME[key], "house_runs": len(hrs)}
    for led in ["caudal", "mando", "honra", "sombra", "balance"]:
        p[led] = r1_(mean([a["standing"][led] for _, a in hrs]))
        p[led + "_rules"] = r1_(mean([a["standing_rules"][led] for _, a in hrs]))
    out["s15_places"].append(p)
    # --- deeds: a house-run, model and the rules' play of the same seeds ---
    for _, a in hrs:
        for dname in list(a.get("deeds") or {}) + list(a.get("deeds_rules") or {}):   # first seen, so runs repeat
            out["s15_deeds"].setdefault(dname, {})
    for dname in out["s15_deeds"]:
        out["s15_deeds"][dname][key] = round(sum((a.get("deeds") or {}).get(dname, 0) for _, a in hrs) / len(hrs), 2)
        out["s15_deeds"][dname][key + "|rules"] = round(sum((a.get("deeds_rules") or {}).get(dname, 0) for _, a in hrs) / len(hrs), 2)
    # --- turns ---
    for t in range(1, 31):
        w, hm, hr_ = [], [], []
        for r, _ in runs:
            M = {(x["turn"], x["house"]): x for x in r["timeline"]["model"]}
            R = {(x["turn"], x["house"]): x for x in r["timeline"]["rules"]}
            for h in HOUSES:
                m, rr = M[(t, h)], R[(t, h)]
                w.append(100 * (m["worth"] / rr["worth"] - 1)); hm.append(m["hands"]); hr_.append(rr["hands"])
        out["s15_turns"].append({"id": f"{key}|{t}", "key": key, "contestant": NAME[key], "turn": t,
                                 "house_runs": len(w), "worth_vs_rules_pct": r1_(mean(w)),
                                 "hands": r1_(mean(hm)), "hands_rules": r1_(mean(hr_))})
# fill deeds the second contestant never did with 0 (both looked at every deed)
for dname, d in out["s15_deeds"].items():
    for key in RUNS:
        d.setdefault(key, 0.0); d.setdefault(key + "|rules", 0.0)

# --- runlog: one row a folder ---
def runlog(key, folder, sheet, runs, note):
    cs = [c for _, c in runs]
    return {"id": f"{key}|{folder}", "key": key, "contestant": NAME[key], "folder": f"scriptoutputs/{folder} (second laptop)",
            "seeds": ", ".join(str(r["seed"]) for r, _ in runs), "runs": len(runs), "finished": sheet["when"],
            "minutes": r1_(sum(active_minutes(c) for c in cs)), "calls": sum(len(c) for c in cs),
            "cost_usd": round(sum(x["cost_usd"] for c in cs for x in c), 3), "commit": sheet["git"]["commit"],
            "tree": sheet["git"]["state"], "code_version": sheet["code_version"], "machine": "second laptop",
            "model": sheet["args"]["model"], "server": "", "note": note}
out["s15_runlog"] = [
    runlog("grok-4.20-reasoning", "bakeoff_20261215_xai_s2001-2005", r1, RUNS["grok-4.20-reasoning"][:1],
           "seed 2001 only; seeds 2002 to 2005 of this folder were lost to the network outage and played again (plan rule 7)"),
    runlog("grok-4.20-reasoning", "bakeoff_20261215_xai_reasoning_rerun_s2002-2005", r2, RUNS["grok-4.20-reasoning"][1:],
           "minutes leave out three sleeps of the laptop; 3 calls timed out across them, none a scored house's decision"),
]
with open(os.path.join(OUT, "grok_s15_rows.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
for t in ["s15_matrix", "s15_economy", "s15_behaviour", "s15_places", "s15_runlog"]:
    for r in out[t]:
        print(t, json.dumps(r, ensure_ascii=False))
for d, v in out["s15_deeds"].items():
    print("deed", d, v)
print("turn 30:", [r for r in out["s15_turns"] if r["turn"] == 30])
