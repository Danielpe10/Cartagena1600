# -*- coding: utf-8 -*-
"""tools/agent_cases.py -- one decision, asked many times, in a moment that does not move.

A whole run mixes the model's noise with everything that follows from it, so two runs of one seed differ by more
than most changes we test (docs/agents/AGENTS_AND_WORLD.md, section 5).  A case stops the city at one moment where a
sound house's move is known, builds that house's briefing with today's code, asks the model for its decision
several times, previews each answer through the gates and counts the answers that break the case's rules.
Nothing is committed to the city.  docs/agents/AGENT_LITERATURE_REVIEW.md, section 2.1.

    python tools/agent_cases.py --list
    python tools/agent_cases.py                                # every case, the scripted stand-in, free
    python tools/agent_cases.py --provider local --asks 20     # a model served on this machine, free
    python tools/agent_cases.py --case aguirre-hire-refused --show-briefing

The cases are in tests/agent_cases/cases.json.  A case's moment comes from one of two places:
  "run":    a recorded run's folder under logs/runs (its world_final.sav, or world_latest.sav when the run was
            cut off, and its memory.json).  Those folders are not in git, so such a case is skipped on a machine
            that does not hold the run.
  "recipe": a seed, a start and a number of turns played with the house holding.  Rebuilt each time, anywhere.
Rules a case may carry (tests/agent_cases/README.md): no_refused, forbid, require.
The table is printed and written to scriptoutputs/agent_cases_<stamp>.md.
"""
from __future__ import annotations

import argparse, contextlib, io, json, os, sys, time, unicodedata
from typing import Any, Dict, List, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

CASES_FILE = os.path.join(ROOT, "tests", "agent_cases", "cases.json")
RUNS_DIR = os.environ.get("C1600_RUNS_DIR") or os.path.join(ROOT, "logs", "runs")
RULES = ("no_refused", "forbid", "require")
ORDER_KEYS = ("verb", "where", "good", "house", "pct")
SHOWN_KEYS = ("verb", "place", "where", "good", "house", "pct")


class Skip(Exception):
    """The case cannot be built here (its run folder is not on this machine)."""


# --------------------------------------------------------------------------- the cases file
def load_cases(path: str = CASES_FILE) -> List[dict]:
    with open(path, encoding="utf-8") as f:
        cases = json.load(f)["cases"]
    for c in cases:
        problem = check_case(c)
        if problem:
            raise ValueError("case {!r}: {}".format(c.get("id"), problem))
    return cases


def check_case(c: dict) -> str:
    """Why this case cannot be used, or '' when it can."""
    for key in ("id", "about", "house", "rules"):
        if not c.get(key):
            return "no {!r}".format(key)
    if bool(c.get("run")) == bool(c.get("recipe")):
        return "give one of 'run' and 'recipe'"
    if c.get("recipe") and not all(k in c["recipe"] for k in ("seed", "turns")):
        return "a recipe needs 'seed' and 'turns'"
    for r in c["rules"]:
        if r.get("rule") not in RULES:
            return "unknown rule {!r} (known: {})".format(r.get("rule"), ", ".join(RULES))
        if r["rule"] != "no_refused" and not r.get("verb"):
            return "a {!r} rule needs a 'verb'".format(r["rule"])
        extra = sorted(set(r) - set(ORDER_KEYS) - {"rule"})
        if extra:
            return "a rule cannot test {}".format(", ".join(extra))
        if r.get("pct") not in (None, "cut", "rise"):
            return "'pct' is 'cut' or 'rise'"
    return ""


# --------------------------------------------------------------------------- judging one answer
def _fold(x: Any) -> str:
    """Lower case, no accents: 'Sastrería' and 'sastreria' are one word."""
    return "".join(c for c in unicodedata.normalize("NFD", str(x or "").strip().casefold()) if not unicodedata.combining(c))


def _same(a: Any, b: Any) -> bool:
    return _fold(a) == _fold(b)


def order_matches(order: dict, rule: dict) -> bool:
    """Does this order fit the rule's pattern?  Only the keys the rule names are compared."""
    if not _same(order.get("verb"), rule.get("verb")):
        return False
    for key in ("good", "house"):
        if rule.get(key) and not _same(order.get(key), rule[key]):
            return False
    # A building is named by its kind ("workshop") or by its own name ("sastrería"); a rule may use either.
    if rule.get("where") and not (_same(order.get("where"), rule["where"]) or _same(order.get("place"), rule["where"])):
        return False
    if rule.get("pct"):
        try:
            pct = float(order.get("pct") or 0)
        except (TypeError, ValueError):
            return False
        if (rule["pct"] == "cut" and not pct < 0) or (rule["pct"] == "rise" and not pct > 0):
            return False
    return True


def judge(orders: List[dict], seen: List[dict], rules: List[dict]) -> List[str]:
    """The rules this answer breaks, each as one line.  `seen` is the gates' preview of `orders`, in order."""
    broke = []
    for r in rules:
        kind = r["rule"]
        if kind == "no_refused":
            for o, s in zip(orders, seen):
                if not s.get("applied"):
                    broke.append("no_refused: {} ({})".format(_brief_order(o), str(s.get("message", ""))[:90]))
        elif kind == "forbid":
            for o in orders:
                if order_matches(o, r):
                    broke.append("forbid: {}".format(_brief_order(o)))
        elif kind == "require":
            if not any(order_matches(o, r) for o in orders):
                broke.append("require: no {}".format(_brief_order(r)))
    return broke


def as_the_gates_read(order: dict, good_aliases: Optional[Dict[str, str]] = None) -> dict:
    """The order with its verb, good and building as the gates resolve them ("caña" and "sugar cane" are
    sugar_cane; "el taller" is the workshop), so a rule cannot be escaped by spelling (QA 2026-12-15, F3).  A
    building gets its kind in 'where' and its own name, when it was named by one, in 'place'.  An order the gates
    cannot read is left as written."""
    from c1600.orders import agent_actions
    try:
        act, _why = agent_actions.order_from_json(order, good_aliases or {})
    except Exception:
        act = None
    if not act:
        return order
    out = dict(order, verb=act["verb"])
    if act.get("good"):
        out["good"] = act["good"]
    if act.get("where"):
        out["where"], out["place"] = act["where"], act.get("place")
    return out


def _brief_order(o: dict) -> str:
    keys = [k for k in SHOWN_KEYS if not (k == "where" and o.get("place"))]     # a building by its own name when it has one
    return " ".join(str(o[k]) for k in keys if o.get(k) not in (None, ""))


# --------------------------------------------------------------------------- building the moment
def build(case: dict, provider: str, runs_dir: str = RUNS_DIR, budget: float = 1.0) -> Tuple[Any, Any, Any, str, dict, str]:
    """The city and a brain at the case's moment.  Returns (sim, brain, brain module, house name, turn log, note)."""
    from c1600.sim import config
    from c1600.sim.engine import SimEngine
    from c1600.server import seat_desk
    note = ""
    if case.get("run"):
        folder = os.path.join(runs_dir, case["run"])
        memory = os.path.join(folder, "memory.json")
        if not os.path.isdir(folder):
            raise Skip("the run {} is not on this machine".format(case["run"]))
        # A run that ended cleanly has world_final.sav; one that was cut off has only its last ten-turn save.
        world = next((w for w in (os.path.join(folder, n) for n in ("world_final.sav", "world_latest.sav"))
                      if os.path.isfile(w)), None)
        if world is None or not os.path.isfile(memory):
            raise Skip("the run {} holds no saved world with its memory".format(case["run"]))
        if world.endswith("world_latest.sav"):
            note = "the run did not end cleanly: its last ten-turn save is used"
        try:
            sim = SimEngine.load(world)
        except ValueError:
            sim = SimEngine.load(world, force=True)      # an older code version or other config values: say so
            note = (note + "; " if note else "") + "world saved by other code or config, loaded with force"
        from c1600.orders import agent_actions
        from c1600.brain import cerebro_cartagena as brain_mod
        with open(memory, encoding="utf-8") as f:
            state = json.load(f)
        name = _house(sim, case["house"])
        brain = brain_mod.Cerebro(provider=provider, background=False, cast=list(state.get("cast") or [name]),
                                  governor_every=0, seed=sim.seed, budget_usd=budget)
        agent_actions.wire(brain, sim, brain_mod.GOOD_ES)
        loaded = brain.load_memory_state(state, {"turn": sim.turn, "seed": sim.seed})
        if name not in loaded:
            raise Skip("the run's memory holds nothing for {} ({})".format(name, brain.memory_refused or "not in the cast"))
        return sim, brain, brain_mod, name, sim.log[-1], note
    rec = case["recipe"]
    thirds = getattr(config, "START_1586_THIRDS", False)
    config.START_1586_THIRDS = str(rec.get("start", "1600")) == "1586"
    try:
        sim, brain, brain_mod, agent_actions, name = seat_desk.setup(
            case["house"], int(rec["seed"]), rec.get("scenario", "cartagena_1600"))
        # setup's brain is an offline one. The case's brain is built for the provider asked, so it carries that
        # provider's model and prices (QA 2026-12-15, F1: a provider swapped in afterwards kept the offline brain's).
        brain = brain_mod.Cerebro(provider=provider, background=False, cast=[name], governor_every=0,
                                  seed=int(rec["seed"]), budget_usd=budget)
        agent_actions.wire(brain, sim, brain_mod.GOOD_ES)
        tl: dict = {}
        turns = int(rec["turns"])
        for i in range(turns):                           # the house holds: its memory fills with the turns it lived
            with contextlib.redirect_stdout(io.StringIO()):
                tl = sim.run_turn()
            agent_actions.expire(sim, sim.turn)
            if i == turns - 1:
                break                                    # the case's own turn is the one asked: it is not answered here (F2)
            sp, city, _text, schema = seat_desk.brief(brain, brain_mod, tl, name)
            if sp is None:
                raise Skip("{} failed before the case's turn".format(name))
            seat_desk.take(brain, sp, city, name, seat_desk.read_answer("", brain_mod)[0], schema)
    finally:
        config.START_1586_THIRDS = thirds
    return sim, brain, brain_mod, name, tl, note


def _house(sim: Any, wanted: str) -> str:
    from c1600.server import seat_desk
    by_plain = {seat_desk._plain(a.name): a.name for a in sim.agents}
    name = by_plain.get(seat_desk._plain(wanted))
    if name is None:
        raise Skip("no house called {!r} in that world".format(wanted))
    return name


# --------------------------------------------------------------------------- asking
def _books_for(sim: Any) -> Any:
    """The case's books, rebuilt from the turns the engine kept (the recipe's hold, or a loaded run's log): the
    loop's read tools answer from them.  Orders given before the case are in them only when the engine's log is."""
    from c1600.brain import books as books_mod
    return books_mod.from_turns(getattr(sim, "log", None) or [], ":memory:", sim.seed, getattr(sim, "scenario", None))


def _ask_loop(brain: Any, sp: dict, city: dict, tl: dict, schema: dict, books: Any, provider: str, out: dict) -> Optional[dict]:
    """One decision through the agent loop as a cast house takes it in a play (Cerebro.loop_decision, step L3): the
    short page, at most --looks looks through the Desk, the one fix inside the conversation; nothing is carried out.
    Each model call is charged to the brain (kind "loop"). Returns the decision, or None (its verdict is written here)."""
    brain.books = books
    brain.__dict__.pop("_warned", None)       # each ask starts afresh: a warning told in one ask is not kept for the next
    if provider == "script":
        brain.loop_script = lambda _name, _turn: _script_for(provider, schema)
    got, page = brain.loop_decision(sp, city, tl, schema, LOOKS[0])
    out["page_chars"] = len(page)
    out["looks"].append(got["looks"])
    out["fixes"] = out.get("fixes", 0) + (1 if got["fix"] else 0)
    if got["fix"]:                            # what the one fix was about, for reading a failure afterwards
        first = got.get("first_decision") or {}
        out.setdefault("fix_notes", []).append({"first": [_brief_order(o) for o in (first.get("orders") or [])
                                                          if isinstance(o, dict)],
                                                "fix": str(got["fix"])[:600]})
    out["ended"][got["ended"]] = out["ended"].get(got["ended"], 0) + 1
    out["tokens_in"] += got["in"]
    out["tokens_cached"] += got["cached"]
    out["tokens_out"] += got["out"]
    out["seconds"] = round(out["seconds"] + sum(s.get("latency_s", 0.0) for s in got["steps"]), 1)
    for c in got["calls"]:
        out["tools"][c["name"]] = out["tools"].get(c["name"], 0) + 1
    if got["decision"] is None:
        out["answers"].append({"verdict": "error" if got["ended"] == "error" else "invalid",
                               "why": [got["error"] or "no decision ({})".format(got["ended"])]})
    return got["decision"]


LOOKS = [4]                       # --looks: the most rounds of tool calls a decision may take


def _script_for(provider: str, schema: dict) -> Optional[list]:
    """The free stand-in for the loop: one look at its own books and the rules of HIRE, then hold (twice: the second
    answers the fix, when the check or the agenda asks for one)."""
    if provider != "script":
        return None
    hold = ("decide", {"plan": "hold", "avoid": "", "orders": [], "messages": [],
                       "mood": (schema["properties"]["mood"].get("enum") or [""])[0], "say": "Nada."})
    return [[("books", {"figures": ["cash", "hands", "sold"], "turns": 3}), ("rules", {"verb": "HIRE"})], [hold], [hold]]


def run_case(case: dict, provider: str, asks: int, runs_dir: str = RUNS_DIR, budget: float = 1.0,
             show: bool = False, loop: bool = False) -> dict:
    """Ask the case's house for its decision `asks` times.  Returns the counts and every answer's verdict.
    With `loop` the house decides through the agent loop (tools, then decide) instead of the single pass."""
    from c1600.server import seat_desk
    out = {"id": case["id"], "house": case["house"], "asks": 0, "passed": 0, "broke": 0, "invalid": 0,
           "errors": 0, "skipped": "", "note": "", "answers": [], "cost_usd": 0.0}
    try:
        sim, brain, brain_mod, name, tl, out["note"] = build(case, provider, runs_dir, budget)
    except Skip as why:
        out["skipped"] = str(why)
        return out
    except (SystemExit, ValueError, OSError, KeyError) as why:      # an unknown house, a damaged save, a memory that is not JSON
        out["skipped"] = "cannot be built: {}".format(" ".join(str(why).split())[:200])
        return out
    sp, city, text, schema = seat_desk.brief(brain, brain_mod, tl, name)
    if sp is None:
        out["skipped"] = "{} has failed at the case's turn".format(name)
        return out
    out["turn"], out["briefing_chars"] = city["turn"], len(text)
    if show:
        print(text)
    books = _books_for(sim) if loop else None
    if loop:
        out.update(looks=[], ended={}, tokens_in=0, tokens_cached=0, tokens_out=0, seconds=0.0, tools={})
    for _ in range(asks):
        if brain.stats.get("cost_usd", 0.0) >= budget:
            out["note"] = (out["note"] + "; " if out["note"] else "") + "stopped at the budget of {} USD".format(budget)
            break
        errors = brain.stats.get("errors", 0)
        if loop:
            got = _ask_loop(brain, sp, city, tl, schema, books, provider, out)
            out["asks"] += 1
            if got is None:
                out["errors" if out["answers"] and out["answers"][-1].get("verdict") == "error" else "invalid"] += 1
                continue
            parsed = {name: got}
        else:
            _raw, parsed, _source = brain._ask(text, [name], schema, kind="case")
            out["asks"] += 1
        if brain.stats.get("errors", 0) > errors:
            out["errors"] += 1
            out["answers"].append({"verdict": "error", "why": [str(brain.stats.get("last_error", ""))[:200]]})
            continue
        got = parsed.get(name)
        if not got or not isinstance(got.get("orders"), list):
            out["invalid"] += 1
            out["answers"].append({"verdict": "invalid", "why": ["not a typed decision"]})
            continue
        orders = got["orders"]
        seen = brain.on_preview(name, orders, city["turn"], []) if orders else []
        orders = [as_the_gates_read(o, brain_mod.GOOD_ES) for o in orders]
        broke = judge(orders, seen, case["rules"])
        out["broke" if broke else "passed"] += 1
        out["answers"].append({"verdict": "broke" if broke else "passed", "why": broke,
                               "orders": [_brief_order(o) for o in orders]})
    out["cost_usd"] = round(float(brain.stats.get("cost_usd", 0.0) or 0.0), 5)
    return out


def table(results: List[dict], provider: str, model: str, asks: int) -> str:
    lines = ["# Agent cases", "",
             "Provider `{}`{}, {} ask(s) a case. A case passes an ask when the answer breaks none of its rules.".format(
                 provider, " model `{}`".format(model) if model else "", asks), "",
             "| Case | House | Turn | Asked | Passed | Broke a rule | Not a decision | Call failed | Note |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        if r["skipped"]:
            lines.append("| {} | {} | | | | | | | SKIPPED: {} |".format(r["id"], r["house"], r["skipped"]))
            continue
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["id"], r["house"], r.get("turn", ""), r["asks"], r["passed"], r["broke"], r["invalid"], r["errors"], r["note"]))
    for r in results:
        seen: Dict[str, int] = {}
        for a in r["answers"]:
            for why in a["why"]:
                seen[why] = seen.get(why, 0) + 1
        if seen:
            lines += ["", "**{}**".format(r["id"])] + ["- {} × {}".format(n, why) for why, n in sorted(seen.items(), key=lambda x: -x[1])]
    return "\n".join(lines) + "\n"


def loop_table(results: List[dict]) -> str:
    """How the loop went: looks a decision, how decisions ended, the fixes asked, the tools reached for, the page's
    size, the cached share of input."""
    lines = ["", "## The loop", "",
             "| Case | Looks a decision | Ended | Fixes | Tools | Page, tokens | Input tokens | Cached | Output | Seconds |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        if r["skipped"] or "looks" not in r:
            continue
        looks = r["looks"]
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {:.0%} | {} | {} |".format(
            r["id"], "{:.1f} ({})".format(sum(looks) / len(looks), ",".join(map(str, looks))) if looks else "",
            ", ".join("{} {}".format(k, v) for k, v in sorted(r["ended"].items())), r.get("fixes", 0),
            ", ".join("{} {}".format(k, v) for k, v in sorted(r["tools"].items(), key=lambda x: -x[1])),
            r.get("page_chars", 0) // 4, r["tokens_in"], (r["tokens_cached"] / r["tokens_in"]) if r["tokens_in"] else 0.0, r["tokens_out"], r["seconds"]))
    return "\n".join(lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Ask one decision many times in a frozen moment, and count.")
    ap.add_argument("--provider", default="script", help="script (free stand-in) | local | xai | anthropic | gemini")
    ap.add_argument("--model", default=None)
    ap.add_argument("--asks", type=int, default=1, help="answers asked of each case")
    ap.add_argument("--case", default=None, help="one case id, or several separated by commas")
    ap.add_argument("--cases-file", default=CASES_FILE)
    ap.add_argument("--runs-dir", default=RUNS_DIR, help="where recorded runs are kept")
    ap.add_argument("--budget", type=float, default=1.0, help="USD ceiling for each case")
    ap.add_argument("--loop", action="store_true", help="decide through the agent loop: tools, then decide (L2)")
    ap.add_argument("--looks", type=int, default=4, help="with --loop: the most rounds of tool calls a decision takes")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--show-briefing", action="store_true", help="print the briefing each case builds")
    args = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    cases = load_cases(args.cases_file)
    if args.case:
        wanted = [x.strip() for x in args.case.split(",")]
        unknown = [w for w in wanted if w not in [c["id"] for c in cases]]
        if unknown:
            raise SystemExit("No case called {}. Cases: {}".format(", ".join(unknown), ", ".join(c["id"] for c in cases)))
        cases = [c for c in cases if c["id"] in wanted]
    if args.list:
        for c in cases:
            print("{:28} {:24} {}".format(c["id"], c["house"], c["about"]))
        return 0
    from c1600.brain import cerebro_cartagena as brain_mod
    LOOKS[0] = max(0, args.looks)
    if args.provider == "script" and not args.loop:
        import agent_eval                                # registers the scripted stand-in
    elif args.provider not in brain_mod.PROVIDER_CALLS and not (args.loop and args.provider == "script"):
        raise SystemExit("No provider {!r}. Known: script, {}".format(args.provider, ", ".join(sorted(brain_mod.PROVIDER_CALLS))))
    if args.model:
        os.environ["CEREBRO_MODEL"] = args.model
    results = [run_case(c, args.provider, args.asks, args.runs_dir, args.budget, args.show_briefing, args.loop)
               for c in cases]
    text = table(results, args.provider, args.model or "", args.asks) + (loop_table(results) if args.loop else "")
    print(text)
    out_dir = os.path.join(ROOT, "scriptoutputs")
    os.makedirs(out_dir, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    with open(os.path.join(out_dir, "agent_cases_{}.md".format(stamp)), "w", encoding="utf-8") as f:
        f.write(text)
    with open(os.path.join(out_dir, "agent_cases_{}.json".format(stamp)), "w", encoding="utf-8") as f:
        json.dump({"provider": args.provider, "model": args.model, "asks": args.asks, "loop": args.loop,
                   "looks": LOOKS[0], "results": results}, f,
                  ensure_ascii=False, indent=1)
    print("Written: scriptoutputs/agent_cases_{}.md".format(stamp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
