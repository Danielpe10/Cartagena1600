"""Fills the grok-4.20-reasoning row of the bake-off page's 15 December sitting, and puts both grok rows on the
page's current gap level.

Usage: python tools/build_grok_reasoning_1216.py [page dir]   (default scriptoutputs/bakeoff_page_1216; it holds the
page's sitting_1215.json and sitting_1215_runs.json, CRLF; writes page dir/new/)

grok-4.20-reasoning = seed 2001 from bakeoff_20261215_xai_s2001-2005 (finished before the network outage of
15 December) + seeds 2002-2005 from bakeoff_20261215_xai_reasoning_rerun_s2002-2005 (plan rule 7: a failure of the
machine is rerun once). The first folder's seeds 2002-2005 are left out: played without the model.
Minutes are each seed's span from its first call to the end of its last, less the laptop's sleep (Windows event 42
to its wake), which the rerun's own clock counts. p95 is the highest of the five runs' own p95: the first folder's
summary also counts its four lost seeds.
"""
import datetime as D, json, os, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
page = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "scriptoutputs", "bakeoff_page_1216")
sys.path.insert(0, os.path.join(root, "tools"))
import bake_off_stats as st

OUT = os.path.join(root, "scriptoutputs")
FIRST = os.path.join(OUT, "bakeoff_20261215_xai_s2001-2005")
RERUN = os.path.join(OUT, "bakeoff_20261215_xai_reasoning_rerun_s2002-2005")
SLEEP = [("2026-12-15 23:09:21", "2026-12-16 08:23:39"), ("2026-12-16 09:15:37", "2026-12-16 10:10:18"),
         ("2026-12-16 10:47:47", "2026-12-16 10:50:29")]
SHORT = {"Casa Aguirre": "Aguirre", "Compañía de Algodón": "Algodón"}
r1 = lambda x: None if x is None else round(x, 1)
T = lambda s: D.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def load(p):
    return json.loads(open(p, "rb").read().decode("utf-8"))


def save(obj, p):
    open(p, "wb").write(json.dumps(obj, ensure_ascii=False, indent=1).replace("\n", "\r\n").encode("utf-8"))


def active_minutes(folder, seed):
    rows = [json.loads(l) for l in open(os.path.join(folder, "grok-4.20-reasoning_record", "seed%d" % seed, "model",
                                                     "calls.jsonl"), encoding="utf-8")]
    a, b = T(rows[0]["started"]), T(rows[-1]["started"]) + D.timedelta(seconds=rows[-1]["latency_s"])
    slept = sum(max(0.0, (min(b, T(e)) - max(a, T(s))).total_seconds()) for s, e in SLEEP)
    return ((b - a).total_seconds() - slept) / 60.0


rows = load(os.path.join(page, "sitting_1215.json"))
runs = load(os.path.join(page, "sitting_1215_runs.json"))
refrow = next(r for r in rows if r.get("is_reference"))
level = refrow["diff_level"] / 100.0
ref = {}
for r in runs:
    if r["key"] == refrow["key"]:
        ref.setdefault(str(r["seed"]), []).append(r["worth_vs_rules_pct"])
ref = {s: sum(v) / len(v) for s, v in ref.items()}

a = load(os.path.join(FIRST, "grok-4.20-reasoning.json"))
b = load(os.path.join(RERUN, "grok-4.20-reasoning.json"))
assert a["code_version"] == b["code_version"] and a["git"]["commit"] == b["git"]["commit"]
merged = dict(b)
merged["runs"] = [r for r in a["runs"] if r["seed"] == 2001] + b["runs"]
assert [r["seed"] for r in merged["runs"]] == [2001, 2002, 2003, 2004, 2005]
assert merged["runs"][0]["model"]["errors"] == 0 and merged["runs"][0]["model"]["cast_turns_missed"] == 0

# the agents' summary means, over the five merged runs
A = {h: {"worth_vs_rules_pct_mean": sum(r["agents"][h]["worth_vs_rules_pct"] for r in merged["runs"]) / 5}
     for h in SHORT}


def gap_fields(worth):
    pv = st.paired(worth, ref, level)
    w = st.verdict(pv)
    return {"pairs": pv["n"], "diff": r1(pv["mean"]), "diff_low": r1(pv["low"]), "diff_high": r1(pv["high"]),
            "diff_level": round(100 * level, 2),
            "diff_verdict": {"below": "behind, and it stands", "above": "ahead, and it stands"}.get(w, w),
            "seeds_needed": st.runs_needed(pv["sd"], pv["mean"], level) if pv["sd"] else None}


row = next(r for r in rows if r["key"] == "grok-4.20-reasoning")
worth = st.run_values(merged)
iv = st.interval(worth.values())
row.update({"status": "played", "where": "", "seeds": 5, "seed_list": "2001 to 2005",
            "worth_mean": r1(iv["mean"]), "worth_low": r1(iv["low"]), "worth_high": r1(iv["high"]),
            "worth_verdict": st.verdict(iv)})
for led, field in (("balance", "balance_vs_rules"), ("mando", "mando_vs_rules"), ("honra", "honra_vs_rules"),
                   ("sombra", "sombra_vs_rules")):
    li = st.interval(st.run_values(merged, field).values())
    row.update({led + "_mean": r1(li["mean"]), led + "_low": r1(li["low"]), led + "_high": r1(li["high"]),
                led + "_verdict": st.verdict(li)})
row["worth_aguirre"] = r1(A["Casa Aguirre"]["worth_vs_rules_pct_mean"])
row["worth_algodon"] = r1(A["Compañía de Algodón"]["worth_vs_rules_pct_mean"])
row.update(gap_fields(worth))
M = [r["model"] for r in merged["runs"]]
s = lambda k: sum(m.get(k) or 0 for m in M)
calls = s("calls")
minutes = [active_minutes(FIRST, 2001)] + [active_minutes(RERUN, x) for x in (2002, 2003, 2004, 2005)]
row.update({"runs": 5, "calls": calls, "typed_pct": r1(100.0 * s("answers_json") / calls),
            "repairs": s("repairs_taken"), "cut_off": 0, "errors": s("errors"), "text_fallbacks": 0,
            "cost_usd": round(s("cost_usd"), 3), "cost_per_run_usd": round(s("cost_usd") / 5, 3),
            "minutes": r1(sum(minutes)), "minutes_per_run": r1(sum(minutes) / 5),
            "p95_s": r1(max(run["report"]["latency_s"]["p95"] for run in merged["runs"])),
            "tokens_out_call": round(s("tokens_out") / calls), "tokens_in_call": round(s("tokens_in") / calls),
            "schema_refused": "no", "code_version": b["code_version"], "commit": b["git"]["commit"][:12],
            "note": "Seed 2001 from the first folder; seeds 2002 to 2005 rerun after the network outage of 15 "
                    "December (plan rule 7). Three calls lost to the laptop's sleep, all timeouts: El Gobernador "
                    "on seed 2004 turn 15 and seed 2005 turn 7, and a repair of the Compañía de Algodón's answer on "
                    "seed 2005 turn 19 (its decision stood). Minutes leave the sleep out."})

# grok-4.20 onto the same level, from its own sheet
g = load(os.path.join(OUT, "bakeoff_20261215_xai_s2001-2010", "grok-4.20.json"))
next(r for r in rows if r["key"] == "grok-4.20").update(gap_fields(st.run_values(g)))

runs = [r for r in runs if r["key"] != "grok-4.20-reasoning"]
for run in merged["runs"]:
    for house, ag in run["agents"].items():
        if house in SHORT:
            runs.append({"id": "grok-4.20-reasoning|{}|{}".format(run["seed"], SHORT[house]), "key": "grok-4.20-reasoning",
                         "contestant": row["contestant"], "seed": run["seed"], "house": SHORT[house],
                         "worth_vs_rules_pct": r1(ag["worth_vs_rules_pct"]), "balance_vs_rules": r1(ag.get("balance_vs_rules")),
                         "worth": r1(ag["worth"]), "worth_rules": r1(ag["worth_rules"])})

out = os.path.join(page, "new")
os.makedirs(out, exist_ok=True)
save(rows, os.path.join(out, "sitting_1215.json"))
save(runs, os.path.join(out, "sitting_1215_runs.json"))
print("minutes by seed", [round(m, 1) for m in minutes])
for k in ("grok-4.20", "grok-4.20-reasoning"):
    r = next(x for x in rows if x["key"] == k)
    print(k, {f: r.get(f) for f in ("seeds", "worth_mean", "worth_low", "worth_high", "worth_verdict", "worth_aguirre",
                                    "worth_algodon", "diff", "diff_low", "diff_high", "diff_level", "diff_verdict",
                                    "seeds_needed", "balance_mean", "mando_mean", "honra_mean", "sombra_mean", "calls",
                                    "repairs", "errors", "cost_usd", "cost_per_run_usd", "minutes_per_run", "p95_s",
                                    "tokens_out_call")})
