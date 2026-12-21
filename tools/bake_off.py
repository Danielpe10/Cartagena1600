# -*- coding: utf-8 -*-
"""tools/bake_off.py -- the same cast, seeds and turns played by several models, scored on one sheet.

Each contestant (tools/bake_off_contestants.json) is run through tools/agent_eval.py in its own process,
with its own model, thinking setting and prices, against the rule-driven city on the same seeds. The
score sheets land in one folder, and one comparison is written beside them (docs/agents/TOKEN_ECONOMY.md, bake-off).

    python tools/bake_off.py list                         # contestants, and what a run of them should cost
    python tools/bake_off.py check                        # keys, local server and model ids; free, spends nothing
    python tools/bake_off.py run --smoke                  # 4 turns, one seed, one run each: does every setting answer?
    python tools/bake_off.py run                          # the core set: seeds 1700,7,42 x 2 repeats x 30 turns
    python tools/bake_off.py run --only haiku,grok-4.20 --dir scriptoutputs/bakeoff_<time>   # add to, or resume, a folder
    python tools/bake_off.py report scriptoutputs/bakeoff_<time>

Keys come from the .env file in the project root, never from the command line, and are never printed.
A contestant whose sheet is already in the folder is not run again, so a stopped run resumes where it was.
Contestants of different providers run side by side (one lane per provider); --serial runs one at a time.
"""
import argparse, json, os, subprocess, sys, threading, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CONTESTANTS = os.path.join(ROOT, "tools", "bake_off_contestants.json")
CAST = "Casa Aguirre,Compania de Algodon,El Gobernador"
KEY = {"xai": "XAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY", "gemini": "GOOGLE_API_KEY"}


def load(path=None):
    """The contestants file (BAKE_OFF_CONTESTANTS names another, for the tests)."""
    with open(path or os.environ.get("BAKE_OFF_CONTESTANTS") or CONTESTANTS, encoding="utf-8") as f:
        return json.load(f)


def pick(book, only=None):
    """The core set, or the contestants named (core or optional) in the order given."""
    by = {c["name"]: c for c in book["contestants"]}
    if not only:
        return [c for c in book["contestants"] if c.get("set") == "core"]
    names = [n.strip() for n in only.split(",") if n.strip()]
    unknown = [n for n in names if n not in by]
    if unknown:
        raise SystemExit("unknown contestant(s): {}. Known: {}".format(", ".join(unknown), ", ".join(by)))
    return [by[n] for n in names]


def estimate(c, est, runs):
    """USD for `runs` runs of contestant c, from the per-call figures in the contestants file."""
    p_in, p_cached, p_out = c["prices"]
    share = (est.get("cached_share") or {}).get(c["provider"], 0.0)
    t_in = est["tokens_in_per_call"]
    t_out = est["tokens_out_per_call"] + (est["reasoning_tokens_per_call"] if c.get("reasoning") else 0)
    per_call = (t_in * (1 - share) * p_in + t_in * share * p_cached + t_out * p_out) / 1e6
    return per_call * est["calls_per_run"] * runs


# --------------------------------------------------------------------------- list
def cmd_list(args):
    book = load()
    runs = len(args.seeds.split(",")) * args.repeats
    print("{:<22} {:<5} {:<10} {:<30} {:<9} {:>10}".format("contestant", "set", "provider", "model", "thinks", "~USD/{}runs".format(runs)))
    total = 0.0
    for c in book["contestants"]:
        usd = estimate(c, book["estimate"], runs) * args.turns / 30.0
        if c.get("set") == "core":
            total += usd
        print("{:<22} {:<5} {:<10} {:<30} {:<9} {:>10.2f}".format(c["name"], c.get("set", ""), c["provider"], c["model"],
                                                                 "yes" if c.get("reasoning") else "no", usd))
    print("\ncore set, {} runs each ({} turns): about {:.2f} USD. The estimate assumes {} calls a run, {} tokens in and {} out "
          "a call, {} more out when the model thinks; the smoke run measures the real figures.".format(
              runs, args.turns, total, book["estimate"]["calls_per_run"], book["estimate"]["tokens_in_per_call"],
              book["estimate"]["tokens_out_per_call"], book["estimate"]["reasoning_tokens_per_call"]))


# --------------------------------------------------------------------------- check
def _get(url, headers, timeout=15):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def check_one(c):
    """(ok, what was found) for one contestant. Reads lists of models only: nothing is billed."""
    from c1600.brain import cerebro_cartagena as brain_mod      # noqa: F401  (loads the .env file)
    prov, model = c["provider"], c["model"]
    if prov in ("script", "offline"):
        return True, "built in, free"
    if prov == "local":
        url = (c.get("env") or {}).get("CEREBRO_LOCAL_URL") or os.environ.get("CEREBRO_LOCAL_URL", "http://127.0.0.1:8090/v1")
        try:
            ids = [m.get("id", "") for m in _get(url.rstrip("/") + "/models", {}, 5).get("data", [])]
        except Exception as e:
            return False, "no local server at {} ({})".format(url, str(e)[:80])
        if model in ids:
            return True, "served at {}".format(url)
        return False, "the server at {} holds {}, not {}".format(url, ", ".join(ids) or "nothing", model)
    key = os.environ.get(KEY.get(prov, ""), "")
    if not key:
        return False, "{} is not set (put it in the .env file in the project root)".format(KEY.get(prov, "?"))
    try:
        if prov == "xai":
            ids = [m.get("id", "") for m in _get("https://api.x.ai/v1/models", {"Authorization": "Bearer " + key}).get("data", [])]
            if model in ids:
                return True, "on the account"
            near = [i for i in ids if model.split("-")[0] in i and "imag" not in i]
            return False, "not on the account; it has: {}".format(", ".join(near) or ", ".join(ids))
        if prov == "anthropic":
            m = _get("https://api.anthropic.com/v1/models/" + model, {"x-api-key": key, "anthropic-version": "2023-06-01"})
            return True, "on the account ({})".format(m.get("display_name") or m.get("id"))
    except urllib.error.HTTPError as e:
        return False, "HTTP {} asking for {}".format(e.code, model)
    except Exception as e:
        return False, "could not reach {}: {}".format(prov, str(e)[:100])
    return False, "provider {} is not checked here".format(prov)


def cmd_check(args):
    book, bad = load(), 0
    for c in pick(book, args.only):
        ok, what = check_one(c)
        bad += 0 if ok else 1
        print("{:<4} {:<22} {:<10} {:<30} {}".format("ok" if ok else "NO", c["name"], c["provider"], c["model"], what))
    print("\n{}".format("all ready" if not bad else "{} not ready; fix them or leave them out with --only".format(bad)))
    return 1 if bad else 0


# --------------------------------------------------------------------------- run
def dotenv_settings(path=None):
    """Names of the CEREBRO_* settings in the .env file (values are not read). The brain loads .env in each
    contestant's process without overriding what is set, so such a setting would reach every contestant that
    does not set it itself (QA, 2026-12-14): the bake-off refuses to run while there are any."""
    path = path or os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        names = [line.split("=", 1)[0].strip() for line in f if "=" in line and not line.strip().startswith("#")]
    return [n for n in names if n.upper().startswith("CEREBRO_")]          # Windows names ignore case


def env_for(c):
    """The environment of one contestant's process: the caller's, without another contestant's settings, plus its own."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CEREBRO_")}
    p_in, p_cached, p_out = c["prices"]
    env.update({"CEREBRO_PRICE_IN": str(p_in), "CEREBRO_PRICE_CACHED": str(p_cached), "CEREBRO_PRICE_OUT": str(p_out),
                "PYTHONIOENCODING": "utf-8"})
    if os.environ.get("CEREBRO_LOCAL_URL"):
        env["CEREBRO_LOCAL_URL"] = os.environ["CEREBRO_LOCAL_URL"]
    env.update({k: str(v) for k, v in (c.get("env") or {}).items()})
    return env


def budget_for(c, args, book):
    """USD ceiling for one run of c: --budget if given, else 2.5 times its estimate for the turns asked (at least 0.25),
    so a dear model is not cut off half way and finished by the offline writer."""
    if args.budget is not None:
        return args.budget
    return round(max(0.25, 2.5 * estimate(c, book["estimate"], 1) * args.turns / 30.0), 2)


def in_repo(path):
    """The path as seen from the repository root when it lies inside it: sheets are committed, and the
    repository is public, so they must not carry this machine's folders."""
    try:
        rel = os.path.relpath(os.path.abspath(path), ROOT)
    except ValueError:                                   # another drive or a network share
        return path
    return path if rel.startswith("..") or os.path.isabs(rel) else rel.replace(os.sep, "/")


RECORDS = os.path.join(os.path.dirname(ROOT), "Cartagena1600-records")     # the sibling repository of records (ruling C16)


def records_note(folder, records=None):
    """What to do with a finished folder.  It is a record: it is kept in the sibling repository of records, at the
    path it has here, and not in the game's (docs/project/PARTITION_PLAN.md, phase 4b).  A run that is not pushed there is on
    one laptop only.  Names the folders as seen from the game's root, never this machine's."""
    name = os.path.basename(records or RECORDS)
    rel = in_repo(folder)
    if not os.path.isdir(records or RECORDS):
        return ("records folder not found (../{0}): this run is on this machine only. Clone {0} next to the game, "
                "then copy {1} into its scriptoutputs/ and push.".format(name, rel))
    return ("to keep this run, file it in the records and push:\n"
            "  cp -r {1} ../{0}/scriptoutputs/ && cd ../{0} && git add scriptoutputs && "
            "git commit -m \"bake-off {2}\" && git push".format(name, rel, os.path.basename(rel.rstrip("/\\"))))


def command_for(c, args, stem, budget):
    return [sys.executable, os.path.join(ROOT, "tools", "agent_eval.py"), "--provider", c["provider"], "--model", c["model"],
            "--house", args.house, "--seeds", args.seeds, "--repeats", str(args.repeats), "--turns", str(args.turns),
            "--budget", str(budget), "--label", "bake-off {}".format(c["name"]), "--out", in_repo(stem)]


def unanswered(c, stem):
    """Why the sheet at stem is not a model's play, or None: no call answered, or more calls failed than were
    answered (QA, 2026-12-14). The scripted and offline players call no model."""
    if c.get("provider") in ("script", "offline"):
        return None
    with open(stem + ".json", encoding="utf-8") as f:
        m = (json.load(f).get("summary") or {}).get("model") or {}
    calls, errors = m.get("calls") or 0, m.get("errors") or 0
    if not calls:
        return "no model call was answered ({} errors), so its play is the offline writer's".format(errors)
    if errors > calls:
        return "{} calls failed and {} were answered, so most of its play is the offline writer's".format(errors, calls)
    return None


def no_folders(text):
    """The text with every path cut to its last part ("-m C:/x/y/model.gguf" -> "-m model.gguf"): the operator
    pastes launch flags here, and plans are committed."""
    import re
    last = lambda m: re.split(r"[\\/]", m.group(0))[-1]
    # a quoted path first (it may hold spaces), then a bare one
    text = re.sub(r"(?<=[\"'])(?:[A-Za-z]:)?(?:[\\/][^\\/\"']+)+(?=[\"'])", last, text or "")
    return re.sub(r"(?:[A-Za-z]:)?(?:[\\/][^\\/\s\"']+)+", last, text)


def server_props(c):
    """What a local server says of itself (llama.cpp's /props), for the plan: the context, the slots, the model's
    file name and its sampling defaults. The file's folder is dropped: plans are committed. C16_LOCAL_SERVER_NOTE
    carries what the server does not tell (its launch flags), as the operator types them."""
    url = (c.get("env") or {}).get("CEREBRO_LOCAL_URL") or os.environ.get("CEREBRO_LOCAL_URL", "http://127.0.0.1:8090/v1")
    out = {"note": no_folders(os.environ.get("C16_LOCAL_SERVER_NOTE", ""))}
    try:
        p = _get(url.rstrip("/").rsplit("/v1", 1)[0] + "/props", {}, 5)
        d = p.get("default_generation_settings") or {}
        out.update({"model_file": os.path.basename(str(p.get("model_path") or "").replace("\\", "/")),
                    "total_slots": p.get("total_slots"), "n_ctx": d.get("n_ctx"), "build": p.get("build_info"),
                    "params": {k: v for k, v in (d.get("params") or {}).items()
                               if isinstance(v, (int, float, bool)) or k in ("reasoning_format", "chat_format")}})
    except Exception as e:
        out["props_error"] = "{}: {}".format(type(e).__name__, str(e)[:120])
    return out


SLOW_WRITE = 15.0        # tokens a second: under this for three calls running, a local run is flagged


def slow_stretches(record_dir):
    """Stretches of three or more calls in a row a local model wrote under SLOW_WRITE tokens a second, from the
    plays' call records: [{"play", "from", "to", "calls", "tokens_per_second"}]. The machine's own record
    (machine.jsonl, beside them) says what it was doing then."""
    from c1600.brain import run_log
    found = []
    for root, _dirs, files in os.walk(record_dir):
        if "calls.jsonl" not in files:
            continue
        run, rows = [], run_log.read(root, "calls") + [None]
        for r in rows:
            speed = ((r or {}).get("timings") or {}).get("predicted_per_second")
            if r is not None and speed is not None and speed < SLOW_WRITE:
                run.append(r)
                continue
            if len(run) >= 3:
                found.append({"play": in_repo(root), "from": run[0]["started"], "to": run[-1]["started"], "calls": len(run),
                              "tokens_per_second": round(sum(x["timings"]["predicted_per_second"] for x in run) / len(run), 1)})
            run = []
    return found


def code_of(plan):
    """The code a plan was played on, as one line: the stamp of the nine versioned files, the commit, and the
    state of the files that play (agent_eval.git_state): all three must match for two sittings to share a folder."""
    g = plan.get("git") or {}
    return "{} (commit {}, {})".format(plan.get("code_version"), g.get("commit") or "?", g.get("state") or "?")


def run_one(c, args, folder, say, budget):
    stem = os.path.join(folder, c["name"])
    if os.path.exists(stem + ".json"):
        why = unanswered(c, stem)
        if why:
            say("{}: FAILED: the sheet already here is not a model's play: {}. Delete {}.json to run it again".format(c["name"], why, c["name"]))
            return False
        say("{}: sheet already here, not run again".format(c["name"]))
        return True
    t0 = time.time()
    say("{}: started ({} {})".format(c["name"], c["provider"], c["model"]))
    # Every play's record (calls, prompts and answers, orders, messages, the world each turn) goes beside the sheet;
    # a local model's run also gets the machine's own record, to explain a slow stretch.
    record = stem + "_record"
    if os.path.exists(record):                   # no sheet, yet a record: an attempt that failed. Its record is set
        aside = "{}_failed_{}".format(record, time.strftime("%Y%m%d_%H%M%S"))     # aside, not written over or into
        os.rename(record, aside)
        say("{}: an earlier attempt's record is kept as {}".format(c["name"], os.path.basename(aside)))
    env = dict(env_for(c), C16_RECORD_DIR=in_repo(record))
    sampler = None
    if c["provider"] == "local":
        os.makedirs(record, exist_ok=True)
        sampler = subprocess.Popen([sys.executable, os.path.join(ROOT, "tools", "machine_sampler.py"),
                                    os.path.join(record, "machine.jsonl"), "--parent", str(os.getpid())], cwd=ROOT,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        with open(stem + ".log", "w", encoding="utf-8") as log:
            code = subprocess.call(command_for(c, args, stem, budget), cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    finally:
        if sampler is not None:
            sampler.terminate()
    mins = (time.time() - t0) / 60
    if c["provider"] == "local":
        try:
            slow = slow_stretches(record)
            with open(os.path.join(record, "slow_stretches.json"), "w", encoding="utf-8") as f:
                json.dump(slow, f, ensure_ascii=False, indent=1)
            for s in slow:
                say("{}: SLOW: {} calls in a row at {} tokens a second, {} to {} ({}); see machine.jsonl".format(
                    c["name"], s["calls"], s["tokens_per_second"], s["from"], s["to"], s["play"]))
        except Exception as e:
            say("{}: the slow-stretch check failed ({}: {})".format(c["name"], type(e).__name__, str(e)[:120]))
    if code == 0 and os.path.exists(stem + ".json"):
        why = unanswered(c, stem)
        if why:
            say("{}: FAILED: {}; see {}.log. Delete {}.json before running it again".format(c["name"], why, stem, c["name"]))
            return False
        say("{}: done in {:.1f} min".format(c["name"], mins))
        return True
    say("{}: FAILED (exit {}) after {:.1f} min; see {}.log".format(c["name"], code, mins, stem))
    return False


def cmd_run(args):
    if args.smoke:
        args.turns, args.seeds, args.repeats = 4, "1700", 1
    book = load()
    chosen = pick(book, args.only)
    folder = args.dir or os.path.join(ROOT, "scriptoutputs", "bakeoff_{}{}".format("smoke_" if args.smoke else "",
                                                                                  time.strftime("%Y%m%d_%H%M%S")))
    os.makedirs(folder, exist_ok=True)
    env_set = dotenv_settings()
    if env_set:
        raise SystemExit("the .env file sets {}: it would reach every contestant that does not set it itself. "
                         "Take it out of .env for the bake-off (contestants carry their settings in {}).".format(
                             ", ".join(env_set), os.path.basename(CONTESTANTS)))
    ref = getattr(args, "reference", None)
    if ref and ref not in {c["name"] for c in book["contestants"]}:
        raise SystemExit("--reference {}: no such contestant in {}".format(ref, os.path.basename(CONTESTANTS)))
    plan = {"when": time.strftime("%Y-%m-%d %H:%M"), "seeds": args.seeds, "repeats": args.repeats, "turns": args.turns,
            "cast": args.house, "budget_usd_per_run": {c["name"]: budget_for(c, args, book) for c in chosen},
            "contestants": chosen, "reference": ref}
    import agent_eval
    # The code this sitting runs on, and where: a folder is filled from one code only (below). C16_MACHINE is a
    # label the operator gives the machine ("laptop-a"); the machine's own name is not read, plans are committed.
    plan.update({"code_version": agent_eval.code_version(), "git": agent_eval.git_state(), "scoring": agent_eval.SCORING,
                 "machines": {c["name"]: os.environ.get("C16_MACHINE", "unnamed") for c in chosen},
                 "local_server": {c["name"]: server_props(c) for c in chosen if c["provider"] == "local"}})
    plan_path = os.path.join(folder, "plan.json")
    if os.path.exists(plan_path):
        # A folder may be filled in several sittings (or on two machines): what it holds must have been played alike.
        with open(plan_path, encoding="utf-8") as f:
            old = json.load(f)
        was, now = code_of(old), code_of(plan)
        if old.get("code_version") and was != now:
            raise SystemExit("{} was played on code {}; this checkout is {}: the sheets would not compare. "
                             "Check out the same commit with the same changes, or use another --dir.".format(folder, was, now))
        here = {c["name"] for c in chosen if not os.path.exists(os.path.join(folder, c["name"] + ".json"))}
        for k in ("machines", "local_server"):           # what was noted for the sheets already here is kept
            plan[k] = dict({n: v for n, v in plan[k].items() if n in here}, **{n: v for n, v in (old.get(k) or {}).items() if n not in here})
        differ = [k for k in ("seeds", "repeats", "turns", "cast") if str(old.get(k)) != str(plan[k])]
        if differ:
            raise SystemExit("{} was played with {}; this run asks for {}: the sheets would not compare. Use another --dir.".format(
                folder, ", ".join("{} {}".format(k, old.get(k)) for k in differ),
                ", ".join("{} {}".format(k, plan[k]) for k in differ)))
        names = {c["name"] for c in chosen}
        kept = old.get("budget_usd_per_run") or {}
        for n in names:                                  # a sheet already here was played under its old ceiling
            if n in kept and os.path.exists(os.path.join(folder, n + ".json")):
                plan["budget_usd_per_run"][n] = kept[n]
        if old.get("reference") and ref and ref != old["reference"]:
            raise SystemExit("{} names {} as the reference, before its runs; naming {} now would pick it after them. "
                             "Use another --dir.".format(folder, old["reference"], ref))
        plan["reference"] = old.get("reference") or ref
        plan["when"] = old.get("when") or plan["when"]
        plan["contestants"] = [c for c in old.get("contestants") or [] if c["name"] not in names] + chosen
        plan["budget_usd_per_run"] = dict(old.get("budget_usd_per_run") or {}, **plan["budget_usd_per_run"])
    if not args.no_check:
        missing = [(c["name"], what) for c in chosen for ok, what in [check_one(c)] if not ok]
        if missing:
            for n, what in missing:
                print("NOT READY {}: {}".format(n, what))
            raise SystemExit("nothing run; fix the above, or leave them out with --only, or pass --no-check")
    with open(plan_path, "w", encoding="utf-8") as f:           # after the check: a refused run leaves no trace
        json.dump(plan, f, ensure_ascii=False, indent=1)
    runs = len(args.seeds.split(",")) * args.repeats
    est = sum(estimate(c, book["estimate"], runs) * args.turns / 30.0 for c in chosen)
    cap = sum(budget_for(c, args, book) * runs for c in chosen)
    print("{} contestant(s), {} runs each of {} turns; about {:.2f} USD in all, at most {:.2f} (the ceilings). Folder: {}".format(
        len(chosen), runs, args.turns, est, cap, folder), flush=True)
    print("code: {}".format(code_of(plan)), flush=True)
    if (plan.get("git") or {}).get("state") not in (None, "clean"):
        print("NOT COMMITTED: {} file(s) that play differ from the commit; another machine cannot check out this code.".format(
            len(plan["git"].get("changed_files") or []) + len(plan["git"].get("new_files") or [])), flush=True)
    lock = threading.Lock()

    def say(msg):
        with lock:
            print("[{}] {}".format(time.strftime("%H:%M:%S"), msg), flush=True)

    lanes = {}
    for c in chosen:
        lanes.setdefault("all" if args.serial else c["provider"], []).append(c)
    results = {}

    def lane(cs):
        for c in cs:
            try:
                results[c["name"]] = run_one(c, args, folder, say, plan["budget_usd_per_run"].get(c["name"], budget_for(c, args, book)))
            except Exception as e:                       # the lane goes on to its next contestant
                say("{}: FAILED ({}: {})".format(c["name"], type(e).__name__, str(e)[:200]))
                results[c["name"]] = False

    threads = [threading.Thread(target=lane, args=(cs,)) for cs in lanes.values()]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    path = write_report(folder)
    failed = [n for n, ok in results.items() if not ok]
    print("\ncomparison: {}{}".format(path, "\nfailed: {}".format(", ".join(failed)) if failed else ""))
    print(records_note(folder))
    return 1 if failed else 0


# --------------------------------------------------------------------------- report
def _f(x, fmt="{:.1f}", dash="-"):
    return dash if x is None else fmt.format(x)


def _ci(iv, unit=""):
    """'+43.5 [+10.2, +76.8]' for an interval (bake_off_stats.interval), the mean alone for one run."""
    if not iv:
        return "-"
    if iv["low"] is None:
        return "{:+.1f}{} (one run)".format(iv["mean"], unit)
    return "{:+.1f}{} [{:+.1f}, {:+.1f}]".format(iv["mean"], unit, iv["low"], iv["high"])


LEDGER_FIELDS = [("Caudal: worth vs rules %", "worth_vs_rules_pct"), ("Mando vs rules, points", "mando_vs_rules"),
                 ("Honra vs rules, points", "honra_vs_rules"), ("Sombra vs rules, points", "sombra_vs_rules"),
                 ("Balance vs rules, places", "balance_vs_rules")]


def statistics(rows, sheets, reference=None):
    """The report's two statistical sections: each contestant's four ledgers against the rules with their 95%
    intervals, and each contestant against a reference seed by seed (bake_off_stats.py says how). The reference
    is the one named in the plan before the runs; failing that, the leader on worth, which is picked from the same
    runs and so is flattered by them: the report says which."""
    import bake_off_stats as st
    played = [r for r in rows if r["name"] in sheets]
    if not played:
        return []
    L = ["", "## The four ledgers, against the rules", "",
         "A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the "
         "mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean "
         "over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. "
         "Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered "
         "for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra "
         "(0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides "
         "the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.", "",
         "| Contestant | Seeds | " + " | ".join(h for h, _ in LEDGER_FIELDS) + " |", "|---|---|" + "---|" * len(LEDGER_FIELDS)]
    old = []
    for r in played:
        cells = []
        for _, f in LEDGER_FIELDS:
            vals = st.run_values(sheets[r["name"]], f)
            cells.append(_ci(st.interval(vals.values())) if vals else "-")
        if cells[1] == "-":
            old.append(r["name"])
        L.append("| {} | {} | {} |".format(r["name"], len(st.run_values(sheets[r["name"]])), " | ".join(cells)))
    if old:
        L += ["", "Mando, Honra, Sombra and balance were not recorded for {} (sheets written before the bake-off recorded them): "
                  "only a new run gives them.".format(", ".join(old))]
    rep = [r["name"] for r in played if st.repeats(sheets[r["name"]]) > 1]
    if rep:
        L += ["", "Seeds were played more than once for {}: the repeats of a seed are averaged into one figure, so the "
                  "intervals count seeds, not runs.".format(", ".join(rep))]
    worth = {r["name"]: st.run_values(sheets[r["name"]]) for r in played}
    named = reference in worth
    leader = reference if named else max(played, key=lambda r: r["worth_mean"] if r["worth_mean"] is not None else -1e9)["name"]
    others = [r for r in played if r["name"] != leader]
    level = 1.0 - 0.05 / max(1, len(others))          # Bonferroni: the chance of any false "stands" stays near 5%
    how = ("named in the plan before the runs" if named else
           "the leader on worth, picked from these same runs: that flatters it, so read a narrow \"stands\" with care, "
           "and name the reference in the plan (`--reference`) for the next sitting")
    L += ["", "## Is the difference real?", "",
          "Each contestant against {} ({}), seed by seed on the same seeds: the mean difference in points of worth vs "
          "rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is "
          "real. Pairing cancels each seed's own luck. With {} comparison{} each interval is {:g}% (Bonferroni), so "
          "that a false \"stands\" anywhere in the table stays near one time in twenty.".format(
              leader, how, len(others), "" if len(others) == 1 else "s", round(100 * level, 2)), "",
          "| Contestant | Pairs | Difference from {} | Verdict | Seeds needed |".format(leader), "|---|---|---|---|---|"]
    for r in others:
        iv = st.paired(worth[r["name"]], worth[leader], level)
        if not iv:
            L.append("| {} | 0 | - | no seeds in common | - |".format(r["name"]))
            continue
        v = st.verdict(iv)
        word = {"below": "behind, and it stands", "above": "ahead, and it stands", "within noise": "within noise"}.get(v, v)
        need = st.runs_needed(iv["sd"], iv["mean"], level) if iv["sd"] else None
        L.append("| {} | {} | {} | {} | {} |".format(r["name"], iv["n"], _ci(iv), word, need or "-"))
    L += ["", "With few seeds an interval is wide, and \"within noise\" then means \"not shown\", not \"the same\". "
              "Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise."]
    return L


def why_refused(text):
    """The provider's own message out of an 'HTTP 400 from <url>: {json}' line, else the line."""
    import re
    found = re.search(r'"message"\s*:\s*"([^"]*)', text or "")
    return found.group(1) if found else (text or "")


def row_of(name, sheet, contestant):
    s, cast = sheet["summary"], sheet.get("cast") or []
    m, A = s["model"], s["agents"]
    houses = [h for h in cast if h in A and A[h].get("worth_vs_rules_pct_mean") is not None]
    worth = [A[h]["worth_vs_rules_pct_mean"] for h in houses]
    sds = [A[h]["worth_vs_rules_pct_sd"] for h in houses if A[h].get("worth_vs_rules_pct_sd") is not None]
    passed = [A[h]["orders_passed_pct"] for h in cast if A.get(h, {}).get("orders_passed_pct") is not None]
    fc = [A[h]["forecasts_right_pct"] for h in cast if A.get(h, {}).get("forecasts_right_pct") is not None]
    used = sorted({(r.get("model") or {}).get("model_used") or "?" for r in sheet["runs"]})
    calls = m.get("calls") or 0
    return {"name": name, "model": contestant.get("model", "?"), "used": ", ".join(used),
            "thinks": bool(contestant.get("reasoning")), "runs": len(sheet["runs"]),
            "worth": {h: A[h]["worth_vs_rules_pct_mean"] for h in houses},
            "worth_sd": {h: A[h].get("worth_vs_rules_pct_sd") for h in houses},
            "worth_mean": sum(worth) / len(worth) if worth else None, "worth_sd_mean": sum(sds) / len(sds) if sds else None,
            "passed": sum(passed) / len(passed) if passed else None, "forecasts": sum(fc) / len(fc) if fc else None,
            "streak": max([A[h].get("same_move_streak_max") or 0 for h in cast if h in A], default=0),
            "calls": calls, "typed_pct": 100.0 * (m.get("answers_json") or 0) / calls if calls else None,
            "fallbacks": m.get("answers_text_fallback", 0), "repairs": m.get("repairs", 0), "errors": m.get("errors", 0),
            "truncated": m.get("truncated", 0), "refused": m.get("refused", 0), "schema_refused": m.get("schema_refused") or "",
            "cost": m.get("cost_usd"), "per_decision": m.get("cost_per_decision_usd"),
            "per_100": m.get("cost_per_100_turns_usd_mean"), "p95": m.get("latency_p95_s_max"),
            "in_call": (m.get("tokens_in") or 0) / calls if calls else None,
            "out_call": (m.get("tokens_out") or 0) / calls if calls else None,
            "cached_pct": 100.0 * (m.get("tokens_cached") or 0) / m["tokens_in"] if m.get("tokens_in") else None,
            "budget_stops": sum(1 for t in m.get("budget_stops") or [] if t is not None),
            "minutes": (sheet.get("seconds") or 0) / 60,
            # the nine-file stamp, and from 2026-12-15 the commit and the state of the files that play with it
            "code": code_of(sheet) if sheet.get("git") else sheet.get("code_version")}


def write_report(folder):
    plan = {}
    if os.path.exists(os.path.join(folder, "plan.json")):
        with open(os.path.join(folder, "plan.json"), encoding="utf-8") as f:
            plan = json.load(f)
    by = {c["name"]: c for c in load()["contestants"]}
    by.update({c["name"]: c for c in plan.get("contestants") or []})
    rows, sheets = [], {}
    for fn in sorted(os.listdir(folder)):
        if fn.endswith(".json") and fn != "plan.json":
            with open(os.path.join(folder, fn), encoding="utf-8") as f:
                sheet = json.load(f)
            if "summary" in sheet:
                name = fn[:-5]
                rows.append(row_of(name, sheet, by.get(name, {})))
                sheets[name] = sheet
    order = [c["name"] for c in plan.get("contestants") or []]
    rows.sort(key=lambda r: order.index(r["name"]) if r["name"] in order else len(order))
    houses = []
    for r in rows:
        houses += [h for h in r["worth"] if h not in houses]
    codes = sorted({r["code"] for r in rows if r["code"]})
    L = ["# Bake-off: {}".format(os.path.basename(os.path.normpath(folder))), "",
         "Seeds {} × {} repeats · {} turns · cast {} · written {}".format(
             plan.get("seeds", "?"), plan.get("repeats", "?"), plan.get("turns", "?"), plan.get("cast", "?"),
             time.strftime("%Y-%m-%d %H:%M")),
         "", "Code version{} {}{}".format("s" if len(codes) > 1 else "", ", ".join(codes) or "?",
                                         " — **the sheets come from different code; they do not compare**" if len(codes) > 1 else ""),
         "", "Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). "
             "Spread (sd) is between runs: a difference smaller than the spread is not a difference.", "",
         "## Play", "",
         "| Contestant | Thinks | Runs | " + " | ".join("{} worth vs rules % (sd)".format(h) for h in houses)
         + " | Mean | Orders passed % | Forecasts right % | Longest same move |",
         "|---|---|---|" + "---|" * len(houses) + "---|---|---|---|"]
    for r in rows:
        L.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["name"], "yes" if r["thinks"] else "no", r["runs"],
            " | ".join("{} ({})".format(_f(r["worth"].get(h)), _f(r["worth_sd"].get(h))) for h in houses),
            _f(r["worth_mean"]), _f(r["passed"]), _f(r["forecasts"]), r["streak"]))
    L += ["", "## Answers", "",
          "| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["name"], r["used"], r["calls"], _f(r["typed_pct"]), r["fallbacks"], r["repairs"], r["errors"],
            r["truncated"], r["refused"], (why_refused(r["schema_refused"])[:110].replace("|", "/") + "…") if r["schema_refused"] else "-"))
    L += ["", "## Cost and speed", "",
          "| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    caps = plan.get("budget_usd_per_run") if isinstance(plan.get("budget_usd_per_run"), dict) else {}
    for r in rows:
        L.append("| {} | {} | {} | {} | {} | {} | {} / {} | {} | {} | {} |".format(
            r["name"], _f(r["cost"], "{:.3f}"), _f(caps.get(r["name"]), "{:.2f}"), _f(r["per_decision"], "{:.5f}"), _f(r["per_100"], "{:.3f}"), _f(r["p95"]),
            _f(r["in_call"], "{:,.0f}"), _f(r["out_call"], "{:,.0f}"), _f(r["cached_pct"]), r["budget_stops"], _f(r["minutes"])))
    L += statistics(rows, sheets, plan.get("reference"))
    silent = [r["name"] for r in rows if not r["calls"] and r["errors"]]
    if silent:
        L += ["", "**No model call was answered for {}**: their play above is the offline writer's, not a model's.".format(", ".join(silent))]
    mostly = [r["name"] for r in rows if r["calls"] and r["errors"] > r["calls"]]
    if mostly:
        L += ["", "**More calls failed than were answered for {}**: most of their play above is the offline writer's.".format(", ".join(mostly))]
    have = {r["name"] for r in rows}
    missing = [c["name"] for c in plan.get("contestants") or [] if c["name"] not in have]
    if missing:
        L += ["", "**No sheet yet for {}**: not run, or failed (see their .log).".format(", ".join(missing))]
    L += ["", "Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such "
              "answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.",
          "", "A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. "
              "Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.", ""]
    path = os.path.join(folder, "comparison.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return path


def cmd_report(args):
    print(write_report(args.folder))


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--only", default=None, help="contestants by name, comma-separated (default: the core set)")
        p.add_argument("--seeds", default="1700,7,42")
        p.add_argument("--repeats", type=int, default=2, help="runs per seed: their spread is the noise")
        p.add_argument("--turns", type=int, default=30)
    p = sub.add_parser("list"); common(p); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("check"); common(p); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("run"); common(p); p.set_defaults(fn=cmd_run)
    p.add_argument("--budget", type=float, default=None,
                   help="USD ceiling per run (per seed and repeat) for every contestant (default: 2.5x each one's estimate)")
    p.add_argument("--house", default=CAST)
    p.add_argument("--dir", default=None, help="folder to write to, or to resume (default: scriptoutputs/bakeoff_<time>)")
    p.add_argument("--smoke", action="store_true", help="4 turns, seed 1700, one run: checks every setting answers and measures its tokens (core set about 1.6 USD)")
    p.add_argument("--serial", action="store_true", help="one contestant at a time (default: one lane per provider)")
    p.add_argument("--no-check", action="store_true", help="skip the free readiness check")
    p.add_argument("--reference", default=None,
                   help="the contestant the others are compared with, named before the runs (default: the leader, picked afterwards)")
    p = sub.add_parser("report"); p.add_argument("folder"); p.set_defaults(fn=cmd_report)
    args = ap.parse_args()
    sys.exit(args.fn(args) or 0)


if __name__ == "__main__":
    main()
