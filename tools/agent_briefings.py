# -*- coding: utf-8 -*-
"""tools/agent_briefings.py -- what a change to the briefing takes from the houses: write the briefings, compare two sets.

A briefing is everything an LLM house knows when it decides. A change that shortens it must show what it took away.
This writes the briefings of a fixed set of worlds, every call the brain makes, to one file; run it on the code
before and after the change, then compare the two files:

    python tools/agent_briefings.py write scriptoutputs/briefings_before.jsonl     # on main
    python tools/agent_briefings.py write scriptoutputs/briefings_after.jsonl      # on the branch
    python tools/agent_briefings.py compare scriptoutputs/briefings_before.jsonl scriptoutputs/briefings_after.jsonl

The worlds (all free: the scripted stand-in answers, tools/agent_eval.scripted):
  bound      the worst case of tests/agents/test_briefing_bound.py (every list past its cap; FOUND lines shown)
  run1586    the 1586 start, seed 1700, roster cartagena_1600, three cast houses and the Governor, 30 turns
  run1600    the 1600 start, seed 42, the same cast, 30 turns
  letters    the 1586 start, seed 1700, 12 turns, the two cast houses also offering each other a loan every turn, so
             offers are posted inside a round and some stay open (QA 2026-12-21, F4)
  cases      the frozen cases of tests/agent_cases that can be built on this machine (a recipe; a recorded run if present)
The scripted stand-in reads only the order forms, so the same world runs the same way before and after a change to
the text: the compare checks that (every turn's log of every world is hashed) and pairs the briefings one for one.
Each world runs in golden.clean_room: no decisions file, no journal, no orders left by the world before.

The compare prints the briefings' size (the worst and the mean, in the budget's tokens: 4 characters each), and what
went, in three ways:
  facts gone   a fact (figure, offer number, house name, good, order verb) in a briefing before and nowhere in it after;
  links gone   two facts that stood on one line before (an offer's number and its amount, a debt's number and its due
               turn) and stand together on no line after, or a fact with the first words of its line: a figure that
               survives elsewhere in the briefing is still caught when it leaves the line that said what it was;
  kinds of line removed and added (a line with its figures and names masked).
A change that only removes repeats loses neither; one that shortens a list loses the names it drops. The compare
exits 1 when anything was lost or the briefings do not pair, so a loss is never silent: read the lists.
"""
from __future__ import annotations

import argparse, collections, contextlib, hashlib, io, json, os, re, sys
from typing import Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests", "agents"))

CAST = ["Casa Aguirre", "Compañía de Algodón", "El Gobernador"]


class _Recorder(dict):
    """The brain's table of providers: whatever the test or the run installs as 'spy' is wrapped to keep each
    briefing it is shown."""
    def __init__(self, base, out, world):
        super().__init__(base)
        self.out, self.world = out, world

    def __setitem__(self, key, fn):
        if key == "spy":
            inner, out, world = fn, self.out, self.world
            def fn(prompt, model, schema=None):
                if "Answer now, for:" in prompt:
                    who = re.search(r"Answer now, for: (.*)", prompt).group(1).strip()
                    out.append({"world": world[0], "who": who, "prompt": prompt})
                return inner(prompt, model, schema)
        super().__setitem__(key, fn)


def _letters(prompt: str, model: str, schema=None) -> str:
    """The scripted stand-in, and each cast house also offers the other cast house a loan; it accepts only every
    third offer it is shown, so some stay open and the letters and the forms both carry them."""
    import agent_eval
    raw = agent_eval.scripted(prompt, model, schema)
    found = re.search(r"Answer now, for: (.*)", prompt)
    houses = [h for h in CAST if h != "El Gobernador"]
    if not found or found.group(1).strip() not in houses:
        return raw
    d = json.loads(raw)
    d["messages"] = [m for m in d["messages"] if m.get("kind") != "ACCEPT" or m["ref"] % 3 == 0][:1]
    other = [h for h in houses if h != found.group(1).strip()][0]
    d["messages"].append({"kind": "OFFER", "to": other, "terms": {"verb": "LOAN", "amount": 40, "rate": 4, "turns": 5},
                          "words": "Para la zafra, a pagar en cinco vueltas."})
    return json.dumps(d, ensure_ascii=False)


def _run(out: list, world: str, start: str, seed: int, turns: int, provider=None) -> None:
    """A plain run with the cast on the scripted stand-in (or the given one)."""
    import agent_eval, golden
    from c1600.sim import config
    from c1600.sim.engine import SimEngine
    from c1600.brain import cerebro_cartagena as c
    from c1600.orders import agent_actions
    keep = config.START_1586_THIRDS
    config.START_1586_THIRDS = start == "1586"
    c.PROVIDER_CALLS["spy"] = provider or agent_eval.scripted
    try:
        with golden.clean_room(CAST):
            e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
            brain = c.Cerebro(provider="spy", background=False, cast=list(CAST), governor_every=0)
            agent_actions.wire(brain, e, c.GOOD_ES)
            for _ in range(turns):
                with contextlib.redirect_stdout(io.StringIO()):
                    brain.submit(e.run_turn())
    finally:
        config.START_1586_THIRDS = keep
        c.PROVIDER_CALLS.pop("spy", None)


def write(path: str) -> None:
    import pytest, golden
    from c1600.brain import cerebro_cartagena as c
    from c1600.sim.engine import SimEngine
    out: list = []
    world = ["bound"]
    hashes: Dict[str, List[str]] = collections.defaultdict(list)
    base, journal, run_turn = c.PROVIDER_CALLS, c.JOURNAL_FILE, SimEngine.run_turn

    def hashed(self, *a, **k):                   # every turn of every world, the bound's and the cases' too
        tl = run_turn(self, *a, **k)
        hashes[world[0]].append(hashlib.sha256(json.dumps(tl, sort_keys=True, default=str).encode()).hexdigest()[:16])
        return tl

    c.PROVIDER_CALLS = _Recorder(base, out, world)
    c.JOURNAL_FILE = os.devnull                  # a probe leaves logs/ alone (QA 2026-12-21, F5)
    env_kept = os.environ.get("C1600_DECISIONS_FILE")
    os.environ["C1600_DECISIONS_FILE"] = os.devnull      # seat_desk reloads agent_actions, which reads this (QA r2 F3)
    SimEngine.run_turn = hashed
    try:
        import test_briefing_bound as tb
        with golden.clean_room(), pytest.MonkeyPatch.context() as mp, contextlib.redirect_stdout(io.StringIO()):
            try:
                tb.test_the_briefing_with_every_list_full_stays_inside_its_budget(mp, True)
            except AssertionError as exc:        # over budget, or a line the test expects is gone: the briefings still count
                print("bound: the test's own check failed:", str(exc)[:200], file=sys.stderr)
        for name, start, seed, turns, provider in (("run1586", "1586", 1700, 30, None), ("run1600", "1600", 42, 30, None),
                                                   ("letters", "1586", 1700, 12, _letters)):
            world[0] = name
            _run(out, name, start, seed, turns, provider)
        world[0] = "cases"
        with golden.clean_room():
            _cases(out)
    finally:
        c.PROVIDER_CALLS, c.JOURNAL_FILE, SimEngine.run_turn = base, journal, run_turn
        if env_kept is None:
            os.environ.pop("C1600_DECISIONS_FILE", None)
        else:
            os.environ["C1600_DECISIONS_FILE"] = env_kept
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"hashes": hashes}) + "\n")
        for i, r in enumerate(out):
            f.write(json.dumps(dict(r, n=i), ensure_ascii=False) + "\n")
    by = collections.Counter(r["world"] for r in out)
    print("wrote {}: {} briefings ({})".format(path, len(out), ", ".join("{} {}".format(k, v) for k, v in by.items())))


def _cases(out: list) -> None:
    import agent_cases
    from c1600.server import seat_desk
    for case in agent_cases.load_cases():
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                sim, brain, brain_mod, name, tl, _note = agent_cases.build(case, "offline")
                sp, city, text, _schema = seat_desk.brief(brain, brain_mod, tl, name)
        except agent_cases.Skip as exc:
            print("case {} skipped: {}".format(case["id"], exc), file=sys.stderr)
            continue
        if sp is not None:
            out.append({"world": "cases", "who": name, "case": case["id"], "prompt": text})


# ── compare ───────────────────────────────────────────────────────────────────

def _names() -> List[str]:
    from c1600.sim.engine import SimEngine
    from c1600.sim import config
    names = {a.name for a in SimEngine(seed=1, verbose=False, scenario="cartagena_1600").agents} | {"El Gobernador"}
    goods = set(getattr(config, "BASE_PRICES", {}) or {})
    return sorted(names, key=len, reverse=True), sorted(goods, key=len, reverse=True)


def facts(text: str, names: List[str], goods: List[str]) -> collections.Counter:
    """The facts a briefing states, counted: figures, offer numbers, house names, goods and order verbs."""
    f = collections.Counter()
    rest = text
    for n in names:
        k = rest.count(n)
        if k:
            f["house:" + n] += k
            rest = rest.replace(n, " ")
    for g in goods:
        k = len(re.findall(r"\b{}\b".format(re.escape(g)), rest))
        if k:
            f["good:" + g] += k
    for v in re.findall(r'"(?:verb|kind)":"([A-Z_]+)"', rest):
        f["verb:" + v] += 1
    for r in re.findall(r"#\d+", rest):
        f["ref:" + r] += 1
    for x in re.findall(r"(?<![#\w])\d+(?:[.,]\d+)?%?", rest):
        f["figure:" + x] += 1
    return f


def links(text: str, names: List[str], goods: List[str]) -> Dict[tuple, str]:
    """What each line ties together: every two facts on one line, and each fact with the line's first two words;
    each with the first line (masked) that holds it."""
    out: Dict[tuple, str] = {}
    for line in text.split("\n"):
        fs = sorted(facts(line, names, goods))
        if not fs:
            continue
        masked = _mask(line, names)
        anchor = " ".join(re.findall(r"[A-Za-z]+", masked.replace("<house>", " "))[:2]) or "-"
        for k in [("@" + anchor, f) for f in fs] + [(fs[i], fs[j]) for i in range(len(fs)) for j in range(i + 1, len(fs))]:
            out.setdefault(k, masked)
    return out


def _mask(line: str, names: List[str]) -> str:
    for n in names:
        line = line.replace(n, "<house>")
    return re.sub(r"\d+(?:[.,]\d+)?", "N", line.strip())


def compare(a: str, b: str, show: int = 12, allow: tuple = ()) -> int:
    def load(p):
        with open(p, encoding="utf-8") as f:
            head = json.loads(f.readline())
            return head, [json.loads(l) for l in f]
    ha, A = load(a)
    hb, B = load(b)
    names, goods = _names()
    same_worlds = ha["hashes"] == hb["hashes"]
    print("worlds: {}".format("the same, turn for turn (the briefings pair one for one)" if same_worlds
                              else "NOT the same: the change moved the run, so the briefings may not pair"))
    print("briefings: {} before, {} after".format(len(A), len(B)))
    per = lambda R: collections.Counter(r["world"] for r in R)
    counted = per(A) == per(B)
    if not counted:
        print("  NOT the same count per world: {} / {}".format(dict(per(A)), dict(per(B))))
    for w in sorted({r["world"] for r in A}):
        ta = [len(r["prompt"]) // 4 for r in A if r["world"] == w]
        tb = [len(r["prompt"]) // 4 for r in B if r["world"] == w]
        if ta and tb:
            print("  {:8} worst {:>6} -> {:>6} ({:+d})   mean {:>6.0f} -> {:>6.0f} ({:+.1%})".format(
                w, max(ta), max(tb), max(tb) - max(ta), sum(ta) / len(ta), sum(tb) / len(tb),
                sum(tb) / sum(ta) - 1))
    lost_all, lost_some, pairs = collections.Counter(), collections.Counter(), 0
    lost_links: collections.Counter = collections.Counter()
    link_lines: collections.Counter = collections.Counter()
    link_examples: Dict[str, str] = {}
    examples: Dict[str, str] = {}
    parted = False
    removed, added = collections.Counter(), collections.Counter()
    for ra, rb in zip(A, B):
        if (ra["world"], ra["who"]) != (rb["world"], rb["who"]):
            print("pairs part at briefing {}: {} / {}".format(ra["n"], ra["who"], rb["who"]))
            parted = True
            break
        pairs += 1
        fa, fb = facts(ra["prompt"], names, goods), facts(rb["prompt"], names, goods)
        gone = set()
        for k, v in fa.items():
            if fb.get(k, 0) == 0:
                gone.add(k)
                lost_all[k.split(":")[0]] += 1
                examples.setdefault(k.split(":")[0], "{} ({} #{})".format(k, ra["world"], ra["n"]))
            elif fb[k] < v:
                lost_some[k.split(":")[0]] += 1
        la_, lb_ = links(ra["prompt"], names, goods), links(rb["prompt"], names, goods)
        for (x, y), where in la_.items():
            if (x, y) in lb_ or x in gone or y in gone:     # kept, or counted above with the fact itself
                continue
            link_lines[where[:110]] += 1
            kind = "{}+{}".format(x.split(":")[0] if not x.startswith("@") else "line", y.split(":")[0])
            lost_links[kind] += 1
            link_examples.setdefault(kind, "{} with {} ({} #{})".format(y, x, ra["world"], ra["n"]))
        la = collections.Counter(_mask(l, names) for l in ra["prompt"].split("\n") if l.strip())
        lb = collections.Counter(_mask(l, names) for l in rb["prompt"].split("\n") if l.strip())
        removed.update(la - lb)
        added.update(lb - la)
    print("paired: {}".format(pairs))
    print("facts gone from a briefing altogether (fact, briefings): {}".format(
        ", ".join("{} {}".format(k, v) for k, v in lost_all.most_common()) or "none"))
    for k, ex in examples.items():
        print("  e.g. {}".format(ex))
    print("links gone (two facts no longer on one line; kind, times): {}".format(
        ", ".join("{} {}".format(k, v) for k, v in lost_links.most_common()) or "none"))
    for k, ex in sorted(link_examples.items()):
        print("  e.g. {}".format(ex))
    print("  where they stood (the line before, masked; links):")
    for line, n in link_lines.most_common(show):
        print("  {:>7}  {}".format(n, line))
    print("facts said fewer times, still there: {}".format(
        ", ".join("{} {}".format(k, v) for k, v in lost_some.most_common()) or "none"))
    print("kinds of line removed (masked; times):")
    for line, n in removed.most_common(show):
        print("  -{:>5}  {}".format(n, line[:150]))
    print("kinds of line added (masked; times):")
    for line, n in added.most_common(show):
        print("  +{:>5}  {}".format(n, line[:150]))
    if len(A) != len(B):
        print("NOT paired in full: {} before, {} after".format(len(A), len(B)))
    unallowed = lambda C: any(v for k, v in C.items() if not any(x in allow for x in k.replace("+", " ").split()))
    ok = same_worlds and counted and not parted and len(A) == len(B) and not unallowed(lost_all) and not unallowed(lost_links)
    if allow:
        print("allowed to go (the change means to drop them): {}".format(", ".join(allow)))
    print("result: {}".format("nothing lost" if ok else "something lost or unpaired: read the lists above (exit 1)"))
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write"); w.add_argument("path")
    c = sub.add_parser("compare"); c.add_argument("before"); c.add_argument("after")
    c.add_argument("--show", type=int, default=12, help="kinds of line listed each way")
    c.add_argument("--allow", default="", help="fact kinds the change means to drop (e.g. house): their loss is listed "
                   "but does not fail the compare; a link counts as allowed when one of its two kinds is")
    args = ap.parse_args(argv)
    if args.cmd == "write":
        write(args.path)
        return 0
    return compare(args.before, args.after, args.show, tuple(x for x in args.allow.split(",") if x))


if __name__ == "__main__":
    sys.exit(main())
