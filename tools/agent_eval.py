"""Evaluation harness for the agents (docs/agents/AGENT_ARCHITECTURE_REVIEW.md, step 2).

Runs the same cast on several seeds, against the rule-driven city on the same seeds,
and writes one score sheet (Markdown + JSON) to scriptoutputs/.

  python tools/agent_eval.py                                   # scripted opponent, free: checks the harness and the plumbing
  python tools/agent_eval.py --provider xai --seeds 1700,7,42 --turns 30 --budget 0.75 --label "messages on"
  python tools/agent_eval.py --provider xai --compare scriptoutputs/eval_20261202_130000.json
  python tools/agent_eval.py --score-run logs/runs/<stamp>_s<seed>_<start>     # how the cast behaved in a recorded run; runs nothing

Score per agent: cash and worth against the rules on the same seed, orders given and the share
that passed the gates, verbs used, forecasts right, plans made. Per run: model calls, cost, typed
answers, repairs, messages by kind, offers accepted, gremio events, petitions. City: failed houses,
workers, contentment, treasury, the largest unexplained money movement in any turn (should be ~0).
Every sheet carries a code version (a hash of the agent code and config), so two sheets can be compared.
"""
from __future__ import annotations

import argparse, contextlib, hashlib, io, json, os, re, sys, time
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "cerebro"), os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

import agent_trial                                    # noqa: E402
from c1600.brain import cerebro_cartagena as brain_mod                 # noqa: E402
from c1600.brain import behaviour, house_memory                        # noqa: E402

VERSIONED = ["c1600/brain/cerebro_cartagena.py", "c1600/brain/house_memory.py", "c1600/orders/agent_actions.py", "c1600/systems/gremios.py",
             "c1600/systems/petitions.py", "c1600/systems/messages.py", "c1600/sim/config.py", "c1600/systems/market.py", "c1600/systems/governor.py"]


def code_version() -> str:
    """Ten hex digits over the versioned files, the same on every checkout of one commit: line endings are read as
    LF (since 2026-12-15; before, one commit gave a different stamp on a CRLF checkout, so older sheets' stamps
    are not comparable with these)."""
    h = hashlib.sha1()
    for f in VERSIONED:
        try:
            with open(os.path.join(ROOT, f), "rb") as fh:
                h.update(fh.read().replace(b"\r\n", b"\n"))
        except OSError:
            pass
    return h.hexdigest()[:10]


SCORING = "A28"          # balance = the lowest place on Caudal, Mando and Honra; Sombra beside it (DECISIONS.md)


def git_state() -> dict:
    """The commit the code was run from and whether the working tree differed from it; empty outside a checkout."""
    import subprocess
    try:
        run = lambda *a: subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True, timeout=30,
                                        encoding="utf-8", errors="replace").stdout
        # What differs from the commit in the code that plays (c1600, tools): tracked files changed, and files git
        # does not know yet. "state" is one hash over all of it, line endings read as LF: two checkouts play the
        # same code when their commit and state are equal (code_version alone covers nine files).
        lines = [l for l in run("status", "--porcelain", "--untracked-files=all", "--", "c1600", "tools").splitlines() if l.strip()]
        changed = sorted(l[3:].strip().strip('"') for l in lines if not l.startswith("??"))
        new = sorted(l[3:].strip().strip('"') for l in lines if l.startswith("??"))
        h = hashlib.sha1()
        for f in changed + new:
            h.update(f.encode("utf-8"))
            try:
                with open(os.path.join(ROOT, f), "rb") as fh:
                    h.update(fh.read().replace(b"\r\n", b"\n"))
            except OSError:
                h.update(b"(gone)")
        return {"commit": run("rev-parse", "HEAD").strip()[:12], "changed_files": changed, "new_files": new,
                "state": h.hexdigest()[:10] if changed or new else "clean"}
    except Exception:
        return {}


# --------------------------------------------------------------------------- scripted opponent
def scripted(prompt: str, model: str, schema: Any = None) -> str:
    """A fixed, free policy that answers in the typed format, reading only its own briefing.
    It exercises every part of the flow (orders, guild offer, answers to offers) at no cost."""
    found = re.search(r"Answer now, for: (.*)", prompt)
    if not found:                                     # a reflection
        return "CREED: Llevo la casa por los libros, sin prisa y sin miedo."
    name = found.group(1).strip()
    orders: List[dict] = []
    msgs: List[dict] = []
    if name != "El Gobernador":
        for ref in re.findall(r'\{"kind":"ACCEPT","ref":(\d+)\}', prompt):
            msgs.append({"kind": "ACCEPT", "ref": int(ref)})
        if not msgs and "Makers of the same goods as you" in prompt and "Your #" not in prompt:
            rival = re.search(r"Makers of the same goods as you: ([^(;]+) \(also makes (\w+)\)", prompt)
            price = re.search(r'"good":"%s","pct":-10\}\s+your price now ([0-9.]+)' % (rival.group(2) if rival else "x"), prompt)
            if rival and price:
                msgs.append({"kind": "OFFER", "to": rival.group(1).strip(),
                             "terms": {"verb": "GREMIO", "good": rival.group(2), "floor": round(float(price.group(1)))},
                             "words": "Ni vos ni yo ganamos bajando."})
        unsold = re.search(r"Unsold in store now: [0-9]+ = ([0-9.]+) turns of sales", prompt)
        good = re.search(r'\{"verb":"PRICE","good":"(\w+)"', prompt)
        if unsold and float(unsold.group(1)) >= 2 and good:
            orders.append({"verb": "PRICE", "good": good.group(1), "pct": -10})
        elif re.search(r"In [345] of the last 5 turns everything you made was sold", prompt):
            where = "workshop" if '"where":"workshop"' in prompt else None
            orders.append({"verb": "HIRE", "n": 4, "where": where})
    return json.dumps({"plan": "KEEP", "avoid": "-", "orders": orders, "messages": msgs[:2], "expect": None,
                       "mood": "calculador", "say": "Escribano, que se cumpla lo mandado."}, ensure_ascii=False)


brain_mod.PROVIDER_CALLS["script"] = scripted


# --------------------------------------------------------------------------- scoring
LEDGERS = ("mando", "honra", "sombra")      # with Caudal (worth), the four ledgers a house is judged by (GAME_CONCEPT.md section 5)
BALANCE = ("caudal", "mando", "honra")      # the ledgers balance is the weakest of; Sombra is reported beside it (Daniel, 2026-12-14)


def _rank_pct(values, mine):
    """Where `mine` stands among `values` (every house of the city, itself included): 0 last, 100 first, a tie
    at the middle of the places it shares. None for a city of one."""
    if len(values) < 2:
        return None
    below, same = sum(1 for v in values if v < mine), sum(1 for v in values if v == mine)
    return round(100.0 * (below + (same - 1) / 2.0) / (len(values) - 1), 1)


def standing(table: dict, name: str) -> dict:
    """The house's place in the city on each ledger, 0 (last) to 100 (first), and its balance: the lowest of
    Caudal, Mando and Honra, since a house holds its ledgers in balance only as far as its weakest (GAME_CONCEPT.md
    section 5). Sombra is placed and reported beside it, not in it (Daniel, 2026-12-14): it is the hidden ledger,
    and while nobody in the city scores on it every house ties at its middle, which would cap balance at 50 and
    make a single smuggling or spying deed worth more than leading the other three.
    Places, not points, so that ledgers counted in pesos and in deeds can be set side by side."""
    if name not in table:
        return {}
    out = {"caudal": _rank_pct([r["worth"] for r in table.values()], table[name]["worth"])}
    for k in LEDGERS:
        if all(k in r for r in table.values()):
            out[k] = _rank_pct([r[k] for r in table.values()], table[name][k])
    if all(out.get(k) is not None for k in BALANCE):
        out["balance"] = min(out[k] for k in BALANCE)
    return out


def score_run(seed, base, trial, orders, status, memory, cast) -> dict:
    agents = {}
    for h in cast:
        mine = [o for o in orders if o["name"] == h]
        parts = [x.strip() for o in mine for x in (o.get("action") or "").split(";") if x.strip()]
        verbs: Dict[str, int] = {}
        for x in parts:
            v = x.split()[0] if x.split()[0].isupper() and x.split()[0].isalpha() else "(malformed)"
            verbs[v] = verbs.get(v, 0) + 1
        m = memory.get(h) or {}
        given = [o for o in m.get("orders") or []]
        fc = [e for e in m.get("expectations") or [] if e.get("right") is not None]
        rows_ = [x for x in (m.get("rows") or []) if "hands" in x and "made" in x]
        best = max([x["made"] / x["hands"] for x in rows_ if x["hands"] > 0 and x["made"] > 0], default=0.0)
        idle = sum(1 for x in rows_ if x["hands"] >= 8 and best > 0 and x["made"] < 0.5 * best * x["hands"])
        glut = 0
        for i, x in enumerate(rows_):
            recent = rows_[max(0, i - 4):i + 1]
            avg = sum(y["sold"] for y in recent) / len(recent)
            glut += 1 if (x.get("stock", 0) >= 5 and avg > 0 and x.get("stock", 0) >= 2 * avg) else 0
        prices = [x["price"] for x in rows_ if x.get("price")]
        moves, streak, run, last = [], 0, 0, None
        for o in mine:                                    # the longest run of decisions that repeat one move (PRICE+, PRICE-, HIRE, FIRE)
            ms = set()
            for x in (o.get("action") or "").split(";"):
                w = x.split()
                if w and w[0] == "PRICE" and len(w) >= 3:
                    ms.add("PRICE" + ("-" if w[2].startswith("-") else "+"))
                elif w and w[0] in ("HIRE", "FIRE"):
                    ms.add(w[0])
            moves.append(ms)
        for mv in ("PRICE+", "PRICE-", "HIRE", "FIRE"):
            run = 0
            for ms in moves:
                run = run + 1 if mv in ms else 0
                if run > streak:
                    streak, last = run, mv
        row = {"same_move_streak": streak, "same_move": last,
               "orders_per_decision": round(len(parts) / len(mine), 2) if mine else None,
               "stock_end": rows_[-1].get("stock") if rows_ else None,
               "idle_turns": idle if rows_ else None, "glut_turns": glut if rows_ else None,
               "price_end": prices[-1] if prices else None, "price_min": min(prices) if prices else None,
               "decisions": len(mine), "orders": len(given), "orders_passed": sum(1 for o in given if o.get("applied")),
               "verbs": verbs, "plans_made": m.get("plans_made"),
               "forecasts": [sum(1 for e in fc if e["right"]), len(fc)]}
        if h in base and h in trial:
            b, t = base[h], trial[h]
            row.update({"cash": t["gold"], "cash_rules": b["gold"], "worth": t["worth"], "worth_rules": b["worth"],
                        "worth_vs_rules_pct": round(100.0 * (t["worth"] - b["worth"]) / max(1.0, abs(b["worth"])), 1),
                        "workers": t["workers"], "bankrupt": t["bankrupt"]})
            if all(k in t and k in b for k in LEDGERS):           # sheets from before 2026-12-14 have Caudal alone
                for k in LEDGERS:                                 # points, not %: the rules' play often has none
                    row.update({k: t[k], k + "_rules": b[k], k + "_vs_rules": round(t[k] - b[k], 1)})
                row.update({"deeds": t.get("deeds") or {}, "deeds_rules": b.get("deeds") or {},
                            "standing": standing(trial, h), "standing_rules": standing(base, h)})
                if row["standing"].get("balance") is not None and row["standing_rules"].get("balance") is not None:
                    row.update({"balance": row["standing"]["balance"], "balance_rules": row["standing_rules"]["balance"],
                                "balance_vs_rules": round(row["standing"]["balance"] - row["standing_rules"]["balance"], 1)})
        agents[h] = row
    st = status or {}
    return {"seed": seed, "agents": agents, "world": st.get("world", {}),
            "behaviour": behaviour.score_cast({h: memory.get(h) or {} for h in cast}),
            "memory_page_chars": round(st["memory_chars"] / st["memory_pages"]) if st.get("memory_pages") else None,
            "model": {k: st.get(k) for k in ("model_used", "calls", "errors", "cost_usd", "tokens_in", "tokens_out",
                                             "tokens_reasoning", "tokens_cached", "answers_json", "answers_text_fallback", "repairs_asked",
                                             "repairs_taken", "speech_repairs", "messages_sent", "messages_refused",
                                             "cast_turns_missed", "schema_refused", "budget_stopped_turn",
                                             "truncated", "refused")},
            "report": st.get("report") or {}}


def _mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(sum(xs) / len(xs), 1) if xs else None


def _sd(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    if len(xs) < 2:
        return None
    m = sum(xs) / len(xs)
    return round((sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5, 1)


def _count(dicts):
    out: Dict[str, int] = {}
    for d in dicts:
        for k, v in (d or {}).items():
            out[k] = out.get(k, 0) + v
    return out


def summary(runs: List[dict], cast: List[str]) -> dict:
    out = {"agents": {}, "world": {}, "model": {}}
    for h in cast:
        rows = [r["agents"].get(h, {}) for r in runs]
        orders = sum(r.get("orders", 0) for r in rows)
        fc = [r.get("forecasts", [0, 0]) for r in rows]
        verbs: Dict[str, int] = {}
        for r in rows:
            for k, v in (r.get("verbs") or {}).items():
                verbs[k] = verbs.get(k, 0) + v
        vals = [r["worth_vs_rules_pct"] for r in rows if "worth_vs_rules_pct" in r]
        m_ = sum(vals) / len(vals) if vals else 0.0
        out["agents"][h] = {"worth_vs_rules_pct_sd": round((sum((v - m_) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5, 1) if len(vals) > 1 else None,
                            "worth_vs_rules_pct_max": max(vals, default=None),
                            "worth_vs_rules_pct_mean": _mean([r.get("worth_vs_rules_pct") for r in rows]),
                            "worth_vs_rules_pct_min": min([r["worth_vs_rules_pct"] for r in rows if "worth_vs_rules_pct" in r], default=None),
                            "cash_mean": _mean([r.get("cash") for r in rows]), "cash_rules_mean": _mean([r.get("cash_rules") for r in rows]),
                            "orders_passed_pct": round(100.0 * sum(r.get("orders_passed", 0) for r in rows) / orders, 1) if orders else None,
                            "forecasts_right_pct": round(100.0 * sum(a for a, b in fc) / sum(b for a, b in fc), 1) if sum(b for a, b in fc) else None,
                            "same_move_streak_mean": _mean([r.get("same_move_streak") for r in rows]),
                            "same_move_streak_max": max([r.get("same_move_streak") or 0 for r in rows], default=0),
                            "orders_per_decision_mean": round(sum(r.get("orders_per_decision") or 0 for r in rows) / max(1, len(rows)), 2),
                            "stock_end_mean": _mean([r.get("stock_end") for r in rows]),
                            "idle_turns_mean": _mean([r.get("idle_turns") for r in rows]),
                            "glut_turns_mean": _mean([r.get("glut_turns") for r in rows]),
                            "price_end_mean": _mean([r.get("price_end") for r in rows]),
                            "verbs": verbs}
        if any("balance" in r or "honra" in r for r in rows):      # the other three ledgers, where recorded
            for k in [x + "_vs_rules" for x in LEDGERS] + list(LEDGERS) + [x + "_rules" for x in LEDGERS] + \
                     ["balance", "balance_rules", "balance_vs_rules"]:
                out["agents"][h][k + "_mean"] = _mean([r.get(k) for r in rows])
                out["agents"][h][k + "_sd"] = _sd([r.get(k) for r in rows])
            for led in ("caudal",) + LEDGERS:
                out["agents"][h]["place_" + led + "_mean"] = _mean([(r.get("standing") or {}).get(led) for r in rows])
                out["agents"][h]["place_" + led + "_rules_mean"] = _mean([(r.get("standing_rules") or {}).get(led) for r in rows])
            out["agents"][h]["deeds"] = _count(r.get("deeds") for r in rows)
            out["agents"][h]["deeds_rules"] = _count(r.get("deeds_rules") for r in rows)
    W = [r["world"] for r in runs]
    msgs: Dict[str, int] = {}
    for w in W:
        for k, v in (w.get("messages") or {}).items():
            msgs[k] = msgs.get(k, 0) + v
    out["world"] = {"bankrupt_mean": _mean([w.get("bankrupt") for w in W]), "workers_mean": _mean([w.get("workers") for w in W]),
                    "contentment_mean": _mean([100 * (w.get("contentment") or 0) for w in W]),
                    "treasury_mean": _mean([w.get("treasury") for w in W]),
                    "unexplained_max": max([w.get("unexplained_max", 0) for w in W], default=0),
                    "guild_turns_mean": _mean([w.get("guild_turns", 0) for w in W]),
                    "breaches_mean": _mean([w.get("breaches", 0) for w in W]),
                    "runs_with_a_gremio": sum(1 for w in W if any(e["kind"] == "formed" for e in w.get("gremio_events", []))),
                    "messages": msgs}
    M = [r["model"] for r in runs]
    out["model"] = {"calls": sum(m.get("calls") or 0 for m in M), "cost_usd": round(sum(m.get("cost_usd") or 0 for m in M), 3),
                    "answers_json": sum(m.get("answers_json") or 0 for m in M),
                    "answers_text_fallback": sum(m.get("answers_text_fallback") or 0 for m in M),
                    "repairs": sum(m.get("repairs_asked") or 0 for m in M), "errors": sum(m.get("errors") or 0 for m in M),
                    "budget_stops": [m.get("budget_stopped_turn") for m in M],
                    "tokens_in": sum(m.get("tokens_in") or 0 for m in M), "tokens_cached": sum(m.get("tokens_cached") or 0 for m in M),
                    "tokens_out": sum(m.get("tokens_out") or 0 for m in M),
                    "tokens_reasoning": sum(m.get("tokens_reasoning") or 0 for m in M),
                    "truncated": sum(m.get("truncated") or 0 for m in M), "refused": sum(m.get("refused") or 0 for m in M),
                    "schema_refused": next((m.get("schema_refused") for m in M if m.get("schema_refused")), "")}
    R = [r.get("report") or {} for r in runs if r.get("report")]
    if R:
        lat95 = [x["latency_s"]["p95"] for x in R if (x.get("latency_s") or {}).get("p95") is not None]
        dec = sum(x.get("decisions") or 0 for x in R)
        cost = sum(x.get("cost_usd") or 0 for x in R)
        per100 = [x["cost_per_100_turns_usd"] for x in R if x.get("cost_per_100_turns_usd") is not None]
        out["model"].update({"decisions": dec, "cost_per_decision_usd": round(cost / dec, 6) if dec else None,
                             "cost_per_100_turns_usd_mean": round(sum(per100) / len(per100), 4) if per100 else None,
                             "latency_p95_s_max": max(lat95) if lat95 else None})
    return out


def markdown(sheet: dict, before: dict = None) -> str:
    a = sheet["args"]
    L = ["# Agent evaluation — {}".format(a.get("label") or "(no label)"), "",
         "Code version `{}` · provider `{}` {} · seeds {} × {} · {} turns · temperature {} · cast: {} · {}".format(
             sheet["code_version"], a["provider"], a.get("model") or "", a["seeds"], a.get("repeats", 1), a["turns"],
             "default" if a.get("temperature") is None else a["temperature"], ", ".join(sheet["cast"]), sheet["when"]), ""]
    if before:
        L.append("Compared with `{}` (code `{}`, {}).".format(before["args"].get("label") or "-", before["code_version"], before["when"]))
        L.append("")
    S = sheet["summary"]
    L += ["## Agents (mean over seeds)", "",
          "| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |",
          "|---|---|---|---|---|---|---|---|"]
    for h, r in S["agents"].items():
        prev = (before or {}).get("summary", {}).get("agents", {}).get(h, {})
        d = lambda k: "" if not prev or prev.get(k) is None or r.get(k) is None else " ({:+.1f})".format(r[k] - prev[k])
        pc = lambda v: "-" if v is None else "{}%".format(v)
        nn = lambda v: "-" if v is None else v
        L.append("| {} | {}{} | {} | {} / {} | {} ({}) | {} | {} | {} |".format(
            h, pc(r["worth_vs_rules_pct_mean"]), d("worth_vs_rules_pct_mean"), nn(r.get("worth_vs_rules_pct_sd")),
            pc(r["worth_vs_rules_pct_min"]), pc(r.get("worth_vs_rules_pct_max")), nn(r["cash_mean"]),
            nn(r["cash_rules_mean"]), pc(r["orders_passed_pct"]), pc(r["forecasts_right_pct"]),
            ", ".join("{} {}".format(k, v) for k, v in sorted(r["verbs"].items(), key=lambda kv: -kv[1]))))
    led = {h: r for h, r in S["agents"].items() if r.get("honra_vs_rules_mean") is not None}
    if led:
        L += ["", "## The four ledgers", "",
              "Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same "
              "house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; "
              "balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).", "",
              "| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |",
              "|---|---|---|---|---|---|---|"]
        sg = lambda v: "-" if v is None else "{:+g}".format(v)
        for h, r in led.items():
            places = " / ".join("{} ({})".format(r.get("place_" + k + "_mean", "-"), r.get("place_" + k + "_rules_mean", "-"))
                                for k in ("caudal",) + LEDGERS)
            L.append("| {} | {} | {} | {} | {} | {} ({}) | {} |".format(
                h, sg(r.get("mando_vs_rules_mean")), sg(r.get("honra_vs_rules_mean")), sg(r.get("sombra_vs_rules_mean")), places,
                r.get("balance_mean", "-"), r.get("balance_rules_mean", "-"),
                ", ".join("{} {}".format(k, v) for k, v in sorted(r["deeds"].items(), key=lambda kv: -kv[1])) or "none"))
    w, m = S["world"], S["model"]
    L += ["", "## City and politics", "",
          "Failed houses {} · workers {} · contentment {} · treasury {} · largest unexplained money in a turn {}".format(
              w["bankrupt_mean"], w["workers_mean"], w["contentment_mean"], w["treasury_mean"], w["unexplained_max"]),
          "", "Behaviour (mean per run): " + "; ".join(
              "{} — {} orders a decision, same move repeated {} decisions running (most {}), hands half idle {} turns, unsold stock over two turns of sales {} turns, unsold at the end {}, final price {}".format(
                  h, r.get("orders_per_decision_mean"), r.get("same_move_streak_mean"), r.get("same_move_streak_max"),
                  r.get("idle_turns_mean"), r.get("glut_turns_mean"), r.get("stock_end_mean"), r.get("price_end_mean"))
              for h, r in S["agents"].items() if r.get("idle_turns_mean") is not None) + ".",
          "", "Guild in force {} turns per run, {} breaches per run. Runs in which a gremio formed: {} of {}. Messages: {}.".format(
              w.get("guild_turns_mean"), w.get("breaches_mean"), w["runs_with_a_gremio"], len(sheet["runs"]),
              ", ".join("{} {}".format(k, v) for k, v in sorted(w["messages"].items())) or "none"),
          "", "## Model", "",
          "Calls {} · cost {} USD · typed answers {} · text fallbacks {} · repairs {} · errors {}".format(
              m["calls"], m["cost_usd"], m["answers_json"], m["answers_text_fallback"], m["repairs"], m["errors"]),
          "", "Tokens in {:,} (of which cached {:,}) · out {:,} (of which reasoning, where reported, {:,}) · per call {:,} in".format(
              m.get("tokens_in", 0), m.get("tokens_cached", 0), m.get("tokens_out", 0), m.get("tokens_reasoning", 0),
              round(m.get("tokens_in", 0) / max(1, m["calls"]))),
          "", "Answers cut off at the token limit {} · refused {}{}".format(
              m.get("truncated", 0), m.get("refused", 0),
              " · schema refused: {}".format(m["schema_refused"][:160]) if m.get("schema_refused") else ""),
          "", "Decisions {} · cost per decision {} USD · cost per 100 turns (mean per run) {} USD · slowest p95 latency {} s".format(
              m.get("decisions", "-"), m.get("cost_per_decision_usd", "-"), m.get("cost_per_100_turns_usd_mean", "-"),
              m.get("latency_p95_s_max", "-")),
          "", "Budget reached (turn, per seed): {}".format(", ".join("-" if t is None else "T{}".format(t) for t in m.get("budget_stops", [])) or "-"),
          "", "## Per seed", "", "| Seed | Agent | Worth (rules) | Orders passed | Gremio events |", "|---|---|---|---|---|"]
    for r in sheet["runs"]:
        ge = ", ".join("T{} {} {}".format(e["turn"], e["kind"], e["good"]) for e in r["world"].get("gremio_events", [])[:4]) or "-"
        for h, x in r["agents"].items():
            L.append("| {} | {} | {} ({}) | {}/{} | {} |".format(r["seed"], h, x.get("worth", "-"), x.get("worth_rules", "-"),
                                                                x.get("orders_passed"), x.get("orders"), ge))
    for r in sheet["runs"]:                               # docs/agents/AGENT_MEMORY_DESIGN.md, section 6
        if r.get("behaviour"):
            L += ["", behaviour.markdown(r["behaviour"], "How the cast behaved, seed {}".format(r["seed"])).rstrip(),
                  "", "Memory page, mean length: {} characters (bound {})".format(
                      r.get("memory_page_chars", "-"), house_memory.MEMORY_PAGE_CHAR_BUDGET)]
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--provider", default="script", help="script (free, fixed policy) | local (a model served on this machine) | xai | anthropic | gemini | offline")
    ap.add_argument("--model", default=None)
    ap.add_argument("--house", default="Casa Aguirre,Compania de Algodon,El Gobernador")
    ap.add_argument("--seeds", default="1700,7,42")
    ap.add_argument("--turns", type=int, default=30)
    ap.add_argument("--scenario", default="cartagena_1600")
    ap.add_argument("--budget", type=float, default=0.75, help="USD per run (per seed)")
    ap.add_argument("--every", type=int, default=3)
    ap.add_argument("--label", default="")
    ap.add_argument("--repeats", type=int, default=1, help="runs per seed: the spread between repeats is the noise")
    ap.add_argument("--temperature", type=float, default=None, help="sampling temperature for the model (provider default if unset)")
    ap.add_argument("--no-options", action="store_true", help="hide the projected options table (to measure its effect)")
    ap.add_argument("--max-orders", type=int, default=None, help="orders one decision may carry (1-3; default 3), to measure its effect")
    ap.add_argument("--compare", default=None, help="an earlier eval_*.json to compare with")
    ap.add_argument("--out", default=None, metavar="STEM",
                    help="write the sheet to <stem>.json and <stem>.md instead of scriptoutputs/eval_<time>, and leave latest_eval.md alone (tools/bake_off.py uses it)")
    ap.add_argument("--score-run", default=None, metavar="FOLDER",
                    help="score how the cast behaved in a recorded run (logs/runs/<stamp>...: its memory.json) and stop; nothing is run")
    args = ap.parse_args()
    if args.score_run:
        with open(os.path.join(args.score_run, "memory.json"), encoding="utf-8") as f:
            houses = json.load(f).get("houses") or {}
        print(behaviour.markdown(behaviour.score_cast(houses), "How the cast behaved: " + os.path.basename(os.path.normpath(args.score_run))))
        return
    if args.model:
        os.environ["CEREBRO_MODEL"] = args.model
    if args.max_orders:
        os.environ["CEREBRO_MAX_ORDERS"] = str(args.max_orders)
    if args.no_options:
        os.environ["CEREBRO_OPTIONS"] = "0"
    if args.temperature is not None:
        os.environ["CEREBRO_TEMPERATURE"] = str(args.temperature)
    if args.provider in ("script", "offline", "local"):
        os.environ["CEREBRO_PRICE_IN"] = os.environ["CEREBRO_PRICE_OUT"] = "0"
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    cast_in = [h.strip() for h in args.house.split(",") if h.strip()]
    runs, cast = [], None
    t0 = time.time()
    # C16_RECORD_DIR: a folder for the plays' records (run_log.py), one subfolder a play: seed<seed>[_r<n>]/rules
    # and .../model. Relative to the repository root when not absolute. Unset, nothing more is written.
    record_dir = os.environ.get("C16_RECORD_DIR", "").strip()
    if record_dir and not os.path.isabs(record_dir):
        record_dir = os.path.join(ROOT, record_dir)
    played = {}
    for seed in [s for s in seeds for _ in range(max(1, args.repeats))]:
        played[seed] = played.get(seed, 0) + 1
        rec = os.path.join(record_dir, "seed{}{}".format(seed, "" if args.repeats <= 1 else "_r{}".format(played[seed]))) if record_dir else None
        print("seed {}: rules ...".format(seed), flush=True)
        with contextlib.redirect_stdout(io.StringIO()):
            base, _, base_status, _ = agent_trial.run(seed, args.scenario, args.turns, watch=cast_in,
                                                      record=rec and os.path.join(rec, "rules"))
        print("seed {}: cast on {} ...".format(seed, args.provider), flush=True)
        with contextlib.redirect_stdout(io.StringIO()):
            trial, orders, status, memory = agent_trial.run(seed, args.scenario, args.turns, cast_in, args.provider,
                                                            args.budget, quiet=True, every=args.every,
                                                            record=rec and os.path.join(rec, "model"))
        cast = list(memory.keys()) or cast_in
        cast = [h for h in agent_trial_names(cast_in, trial) if h]
        # The houses' own plans, lessons and expectations: the only record of why they played as they did.
        # ...and both plays turn by turn, the model's and the rules', for the houses of the cast.
        runs.append(dict(score_run(seed, base, trial, orders, status, memory, cast), memory=memory,
                         timeline={"model": status.get("timeline") or [], "rules": base_status.get("timeline") or []}))
        r = runs[-1]
        print("   " + "; ".join("{} {}%".format(h, x.get("worth_vs_rules_pct", "-")) for h, x in r["agents"].items())
              + "; cost {} USD".format(r["model"].get("cost_usd")), flush=True)
    kept = dict(vars(args))
    for k in ("out", "compare"):                          # sheets are committed: no machine's folders in them
        if kept.get(k) and os.path.isabs(kept[k]):
            try:
                rel = os.path.relpath(kept[k], ROOT)
            except ValueError:                            # another drive or a share: outside the repository anyway
                continue
            kept[k] = kept[k] if rel.startswith("..") else rel.replace(os.sep, "/")
    sheet = {"code_version": code_version(), "git": git_state(), "scoring": SCORING,
             "when": time.strftime("%Y-%m-%d %H:%M"), "args": kept,
             "cast": cast, "seconds": round(time.time() - t0), "runs": runs, "summary": summary(runs, cast)}
    before = json.load(open(args.compare, encoding="utf-8")) if args.compare else None
    out_dir = os.path.join(ROOT, "scriptoutputs")
    os.makedirs(out_dir, exist_ok=True)
    stem = args.out or os.path.join(out_dir, "eval_{}".format(time.strftime("%Y%m%d_%H%M%S")))
    os.makedirs(os.path.dirname(os.path.abspath(stem)), exist_ok=True)
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(sheet, f, ensure_ascii=False, indent=1)
    md = markdown(sheet, before)
    for path in (stem + ".md",) + (() if args.out else (os.path.join(out_dir, "latest_eval.md"),)):
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
    print("\n" + md)
    print("score sheet saved: {}.md (and .json{})".format(stem, "" if args.out else "; scriptoutputs/latest_eval.md is the newest"))


def agent_trial_names(cast_in: List[str], table: dict) -> List[str]:
    import unicodedata
    plain = lambda x: "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn").lower().strip()
    names = {plain(n): n for n in table}
    out = []
    for h in cast_in:
        if plain(h) in ("el gobernador", "gobernador", "governor"):
            out.append("El Gobernador")
        else:
            out.append(names.get(plain(h), h))
    return out


if __name__ == "__main__":
    main()
