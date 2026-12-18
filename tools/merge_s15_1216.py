"""Add the grok rows (tools/build_grok_s15_1216.py) to the dashboard's s15_* tables, and set sitting_1215's p95 for
grok-4.20 with reasoning to the highest of its five valid runs (92.6 s; 95.2 counted a run lost to the outage).

Run from the repository root:
    python tools/merge_s15_1216.py [dir]
dir (default scriptoutputs/bakeoff_page_1216) holds grok_s15_rows.json, the dashboard's sitting_1215.json and,
in dir/s15_base/, the dashboard's s15_*.json tables as they are live. Writes dir/s15_new/, one file a table,
in the dashboard's form (indent 1, CRLF), ready to upload in their place. Checks on the way that grok-4.20's
seed-by-seed row equals the one already there and that the reasoning seeds' rules deeds equal the 'rules' column.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "scriptoutputs", "bakeoff_page_1216")
B = os.path.join(D, "s15_base"); NEW = os.path.join(D, "s15_new"); os.makedirs(NEW, exist_ok=True)
G = json.load(open(os.path.join(D, "grok_s15_rows.json"), encoding="utf-8"))
load = lambda n: json.load(open(os.path.join(B, n + ".json"), encoding="utf-8"))
def save(n, obj, folder=NEW):
    with open(os.path.join(folder, n + ".json"), "wb") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=1).replace("\n", "\r\n").encode("utf-8"))
R = "grok-4.20-reasoning"
pick = lambda t, k: next(r for r in G[t] if r["key"] == k)

# matrix: grok-4.20 is already there and identical; add the reasoning row
m = load("s15_matrix")
assert next(r for r in m if r["key"] == "grok-4.20") == pick("s15_matrix", "grok-4.20")
m.append(pick("s15_matrix", R)); save("s15_matrix", m)

# economy: keep every figure the grok-4.20 row already shows, fill the rest in the other rows' field order
e = load("s15_economy"); fields = list(e[0].keys())
old = e.pop(); assert old["key"] == "grok-4.20"
g = pick("s15_economy", "grok-4.20"); g.update(old)
r = pick("s15_economy", R)
r["p95_s"] = 92.6                                   # as for grok-4.20: the highest of the runs' own p95
r["worth_per_hour"] = round(r["worth_mean"] / (r["minutes_per_run"] / 60), 1)
for row in (g, r):
    e.append({k: row.get(k) for k in fields} | {"errors": row["errors"]})
save("s15_economy", e)

# behaviour, places: add both
for t in ("s15_behaviour", "s15_places"):
    x = load(t); fields = list(x[0].keys())
    for k in ("grok-4.20", R):
        x.append({f: pick(t, k)[f] for f in fields})
    save(t, x)

# deeds: a column each; the reasoning seeds are the reference's, so its rules' figures must equal the 'rules' column
d = load("s15_deeds"); have = {row["deed"] for row in d}
LABEL = {"denounced": "denunciations made", "petition_granted": "petitions granted"}
for row in d:
    gd = G["s15_deeds"].get(row["deed"], {})
    if gd:
        assert abs(gd[R + "|rules"] - row["rules"]) < 0.051, (row["deed"], gd, row["rules"])
    row["grok-4.20"] = gd.get("grok-4.20", 0.0)
    row[R] = gd.get(R, 0.0)
    row["rules_2001_2010"] = gd.get("grok-4.20|rules", 0.0)
for name, gd in G["s15_deeds"].items():
    if name not in have:
        new = {"deed": name, "label": LABEL[name], "rules": gd[R + "|rules"]}
        for k in ["haiku", "haiku-thinking", "haiku-thinking-high", "local-qwen4-35b", "local-qwen4-35b-thinking", "local-qwen35-9b"]:
            new[k] = None                           # not in the first build: unknown, not zero
        new.update({"grok-4.20": gd["grok-4.20"], R: gd[R], "rules_2001_2010": gd["grok-4.20|rules"]})
        d.append(new)
save("s15_deeds", d)

# runlog and turns: append
x = load("s15_runlog"); x += G["s15_runlog"]; save("s15_runlog", x)
x = load("s15_turns"); x += G["s15_turns"]; save("s15_turns", x)

# sitting_1215: reasoning p95 was the first folder's highest, which counted the lost seed 2002
s = json.load(open(os.path.join(D, "sitting_1215.json"), encoding="utf-8"))
row = next(r for r in s if r["key"] == R); assert row["p95_s"] in (95.2, 92.6)
row["p95_s"] = 92.6
save("sitting_1215", s)
for n in sorted(os.listdir(NEW)):
    print(n, os.path.getsize(os.path.join(NEW, n)))
