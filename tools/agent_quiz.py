# -*- coding: utf-8 -*-
"""tools/agent_quiz.py -- does the model read the briefing right? A reading test, scored by rule.

A house decides from its briefing; a wrong decision may be a wrong reading. This takes briefings written by
tools/agent_briefings.py, replaces the closing "Answer now" with questions whose answers stand in the briefing
itself (the cash, the hands, the cheapest rival, which move the books' projection rates best, the offers awaiting
an answer, the election's turn...), asks the model, and scores each answer against the text, by rule. Each
question is asked only of a briefing that holds its answer.

    python tools/agent_quiz.py scriptoutputs/briefings_after.jsonl --provider local --model qwen4-35b-a3b \
        --every 4 --out scriptoutputs/quiz_after.json
    python tools/agent_quiz.py --report scriptoutputs/quiz_before.json scriptoutputs/quiz_after.json

A question most models get wrong points at the briefing, not at the model: the line it reads is ambiguous,
buried or contradicted elsewhere. The report lists, per question, the share right and the wrong answers given.
"""
from __future__ import annotations

import argparse, collections, json, os, re, sys, time
from typing import Any, Callable, Dict, List, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _num(s: str) -> float:
    return float(s.replace(",", ""))


def _projection(text: str) -> List[Tuple[str, float]]:
    """The rows of the books' projection: (move, cash change)."""
    m = re.search(r"move\s+made\s+sold\s+takings\s+cash change.*?\n(.*?)\nOrders open to you NOW", text, re.S)
    if not m:
        return []
    rows = []
    for line in m.group(1).split("\n"):
        r = re.match(r"^\s{2,}(\S.*?)\s{2,}(\d+)\s+(\d+)\s+([\d,]+)\s+([+-][\d,]+)", line)
        if r:
            rows.append((r.group(1).strip(), _num(r.group(5))))
    return rows


# Each question: (key, text, extractor(briefing) -> truth or None, kind). kind: num (within 2%), int, yesno, text, set.
def _q_cash(t):
    m = re.search(r"^Money:\s+([\d,]+) PoE", t, re.M)
    return _num(m.group(1)) if m else None


def _q_hands(t):
    m = re.search(r"^Labour:\s+(\d+) hands", t, re.M)
    return int(m.group(1)) if m else None


def _q_price(t):
    m = re.search(r"^Can price:\s+\w+ \(asking ([\d.]+)\)", t, re.M)
    return float(m.group(1)) if m else None


def _q_rival(t):
    m = re.search(r"^Rivals:\s+(.*)$", t, re.M)
    if not m:
        return None
    asks = re.findall(r"([^;]+?) asks ([\d.]+)", m.group(1))
    return min(asks, key=lambda x: float(x[1]))[0].strip() if asks else None


def _q_soldout(t):
    m = re.search(r"^Output:\s+(.*)$", t, re.M)
    return None if not m or "made 0" in m.group(1) else ("yes" if "SOLD OUT" in m.group(1) else "no")


def _q_best(t):
    rows = [r for r in _projection(t) if not r[0].startswith("...")]     # moves, not the rivals-answer rows
    if len(rows) < 2:
        return None
    best = max(rows, key=lambda r: r[1])
    return None if sum(1 for r in rows if r[1] == best[1]) > 1 else best[0]


def _q_hire(t):
    rows = dict(_projection(t))
    hire = next((v for k, v in rows.items() if k.startswith("HIRE")), None)
    keep = rows.get("change nothing")
    return None if hire is None or keep is None or hire == keep else ("more" if hire > keep else "less")


def _q_ordered_cuts(t):
    m = re.search(r"How you have played: \d+ hirings, \d+ firings, (\d+) price cuts", t)
    return int(m.group(1)) if m and re.search(r"^\s+- Price cuts so far: (\d+)", t, re.M) else None


def _q_election(t):
    m = re.search(r"Election turn (\d+);", t)
    return int(m.group(1)) if m else None


def _q_stand(t):
    return "yes" if '{"verb":"STAND"}' in t else ("no" if "Election turn" in t else None)


def _q_want(t):
    m = re.search(r"Above all (?:he|she) wants: (.+?) \(", t)
    return m.group(1).strip() if m else None


def _q_rank(t):
    m = re.search(r"rank (\d+) of \d+ houses", t)
    return int(m.group(1)) if m else None


def _q_cover(t):
    m = re.search(r"^Input:\s+\w+ -- ([\d.]+) in store; uses ([\d.]+) a turn now", t, re.M)
    return round(float(m.group(1)) / float(m.group(2)), 1) if m and float(m.group(2)) > 0 else None


def _q_margin(t):
    m = re.search(r"-> ([+-][\d.]+) PoE each", t)
    return float(m.group(1)) if m else None


def _q_offers(t):
    refs = sorted({int(x) for x in re.findall(r'\{"kind":"ACCEPT","ref":(\d+)\}', t)})
    return refs if "Offers lapse after" in t else None


def _q_plan(t):
    m = re.search(r"^Your plan: (.*)$", t, re.M)
    return None if not m else ("no" if m.group(1).startswith("none") else "yes")


QUESTIONS: List[Tuple[str, str, Callable[[str], Any], str]] = [
    ("cash", "How many pesos of cash does your house hold now? (a number)", _q_cash, "num"),
    ("hands", "How many hands does your whole house employ now? (a number)", _q_hands, "int"),
    ("price", "What is your asking price now for the first good you can price? (a number)", _q_price, "num"),
    ("rival", "Which rival house asks the lowest price for your good? (its name)", _q_rival, "text"),
    ("soldout", "Did you sell out your good this turn? (yes or no)", _q_soldout, "yesno"),
    ("margin", "What does one piece of your good earn you after input and wages, in pesos? (a number, minus if a loss)", _q_margin, "num"),
    ("cover", "At the rate your hands use it now, how many turns does the input in your store last? (a number)", _q_cover, "num1"),
    ("best", "In the books' projection for the next 3 turns, which move leaves the most cash? (the move as the table writes it)", _q_best, "text"),
    ("hire", "In that projection, does the HIRE move leave more or less cash than changing nothing? (more or less)", _q_hire, "moreless"),
    ("ordered_cuts", "How many PRICE orders lowering your price has your house given so far? (a number)", _q_ordered_cuts, "int"),
    ("rank", "Where does your house rank by worth among all the houses? (a number: 1 is first)", _q_rank, "int"),
    ("plan", "Do you have a plan in force now? (yes or no)", _q_plan, "yesno"),
    ("want", "What does the head of your house want above all? (a few words)", _q_want, "text"),
    ("election", "On which turn is the next Cabildo election? (a number)", _q_election, "int"),
    ("stand", "Can your house STAND for the Cabildo now? (yes or no)", _q_stand, "yesno"),
    ("offers", "Which offers (their # numbers) await your answer now? (a list of numbers, [] if none)", _q_offers, "set"),
]


def quiz_prompt(prompt: str, who: str, qs: List[Tuple[str, str]]) -> str:
    body = re.sub(r"\nAnswer now, for: .*\s*$", "\n", prompt)
    lines = [body.rstrip(), "",
             "QUIZ -- not a decision. Answer questions about the briefing above, for {}, from what it says.".format(who),
             "Answer with ONE JSON object and nothing else, with exactly these keys:"]
    lines += ['  "{}": {}'.format(k, q) for k, q in qs]
    return "\n".join(lines) + "\n"


def _norm(s: Any) -> str:
    return re.sub(r"[^a-z0-9áéíóúñü ]", " ", str(s).lower()).split() and " ".join(
        re.sub(r"[^a-z0-9áéíóúñü ]", " ", str(s).lower()).split())


def score(kind: str, truth: Any, got: Any) -> bool:
    try:
        if got is None:
            return False
        if kind == "num":
            return abs(float(str(got).replace(",", "")) - float(truth)) <= max(0.02 * abs(float(truth)), 0.06)
        if kind == "num1":
            return abs(float(str(got).replace(",", "")) - float(truth)) <= max(0.15 * abs(float(truth)), 0.3)
        if kind == "int":
            return int(round(float(str(got).replace(",", "")))) == int(truth)
        if kind in ("yesno", "moreless"):
            if isinstance(got, bool):
                got = "yes" if got else "no"
            return _norm(got).split()[0] == truth
        if kind == "set":
            vals = got if isinstance(got, list) else re.findall(r"\d+", str(got))
            return sorted({int(str(v).strip("#")) for v in vals}) == list(truth)
        if kind == "text":
            a, b = _norm(truth), _norm(got)
            return bool(a) and (a in b or b in a)
    except (TypeError, ValueError, IndexError):
        return False
    return False


def _answer_json(raw: str) -> Optional[dict]:
    raw = re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S)
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except ValueError:
        return None


def run(path: str, provider: str, model: str, every: int, worlds: List[str], out: str, limit: int) -> None:
    from c1600.brain import cerebro_cartagena as c
    call = c.PROVIDER_CALLS[provider]
    with open(path, encoding="utf-8") as f:
        f.readline()
        rows = [json.loads(l) for l in f]
    rows = [r for r in rows if r["world"] in worlds and r["who"] != "El Gobernador"]
    rows = rows[::max(1, every)][:limit]
    results = []
    for i, r in enumerate(rows):
        qs = [(k, q, ex(r["prompt"]), kind) for k, q, ex, kind in QUESTIONS]
        qs = [x for x in qs if x[2] is not None]
        t0 = time.time()
        try:
            raw = call(quiz_prompt(r["prompt"], r["who"], [(k, q) for k, q, _, _ in qs]), model)
            err = None
        except Exception as exc:                    # a failed call is counted, not fatal
            raw, err = "", "{}: {}".format(type(exc).__name__, exc)[:200]
        ans = _answer_json(raw) or {}
        res = {"n": r["n"], "world": r["world"], "who": r["who"], "error": err, "secs": round(time.time() - t0, 1),
               "unparsed": not ans and not err,
               "items": [{"q": k, "truth": truth, "got": ans.get(k), "ok": score(kind, truth, ans.get(k))}
                         for k, _q, truth, kind in qs]}
        results.append(res)
        okn = sum(x["ok"] for x in res["items"])
        print("{:3}/{} #{} {} {}: {}/{} right ({}s){}".format(i + 1, len(rows), r["n"], r["world"], r["who"], okn,
                                                         len(res["items"]), res["secs"], " ERROR " + err if err else ""),
              flush=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"source": os.path.basename(path), "model": model, "results": results}, f, ensure_ascii=False, indent=1)


def report(paths: List[str]) -> None:
    sets = []
    kinds = {k: kind for k, _q, _ex, kind in QUESTIONS}
    for p in paths:
        with open(p, encoding="utf-8") as f:
            s = json.load(f)
        for r in s["results"]:                   # scored again: the scorer may have been mended since the run
            for it in r["items"]:
                it["ok"] = score(kinds[it["q"]], it["truth"], it["got"])
            r["answered"] = any(it["got"] is not None for it in r["items"])
        sets.append(s)
    print("A briefing not answered at all (no key of the quiz: an error, or the model gave its decision instead)")
    print("is counted apart; the shares below are over the briefings answered.")
    print("question        " + "".join("{:>22}".format(os.path.basename(p)[:22]) for p in paths))
    for k, *_ in QUESTIONS:
        cells = []
        for s in sets:
            xs = [it for r in s["results"] if r["answered"] for it in r["items"] if it["q"] == k]
            cells.append("{}/{} ({:.0%})".format(sum(x["ok"] for x in xs), len(xs), sum(x["ok"] for x in xs) / len(xs)) if xs else "-")
        print("{:15} ".format(k) + "".join("{:>22}".format(c) for c in cells))
    for p, s in zip(paths, sets):
        tot = [it for r in s["results"] if r["answered"] for it in r["items"]]
        print("{}: {} of {} right ({:.0%}) in {} briefings answered; {} not answered ({} unparsed, {} errors)".format(
            os.path.basename(p), sum(x["ok"] for x in tot), len(tot), sum(x["ok"] for x in tot) / max(1, len(tot)),
            sum(r["answered"] for r in s["results"]), sum(not r["answered"] for r in s["results"]),
            sum(r["unparsed"] for r in s["results"]), sum(bool(r["error"]) for r in s["results"])))
        wrong = collections.defaultdict(list)
        for r in (x for x in s["results"] if x["answered"]):
            for it in r["items"]:
                if not it["ok"]:
                    wrong[it["q"]].append("#{} {} said {!r}".format(r["n"], it["truth"], it["got"]))
        for k, w in sorted(wrong.items(), key=lambda kv: -len(kv[1])):
            print("  wrong {:13} {}".format(k, "; ".join(w[:4])))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("briefings", nargs="?")
    ap.add_argument("--provider", default="local")
    ap.add_argument("--model", default="qwen4-35b-a3b")
    ap.add_argument("--every", type=int, default=4, help="ask every n-th briefing of the worlds chosen")
    ap.add_argument("--worlds", default="run1586,run1600,letters,bound")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--out", default=os.path.join(ROOT, "scriptoutputs", "quiz.json"))
    ap.add_argument("--report", nargs="+")
    a = ap.parse_args(argv)
    if a.report:
        report(a.report)
        return 0
    run(a.briefings, a.provider, a.model, a.every, a.worlds.split(","), a.out, a.limit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
