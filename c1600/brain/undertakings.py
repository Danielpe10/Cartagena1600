# -*- coding: utf-8 -*-
"""c1600/brain/undertakings.py -- what a house is trying to bring about, and what stands in its way (the loop, L4).

docs/agents/AGENT_LOOP_DESIGN.md §7 and §10 (L4), docs/agents/AGENT_MEMORY_DESIGN.md §5.1 and §5.2 (ruled A22). A
house that decides through the loop may open an undertaking in its decision: an aim in its own words and a measure
the brain can check from the turn's facts ("hands making clothing at least 12, within 10 turns"). Its orders may name
the undertaking they serve. Then, each turn, the brain and not the model:

    measures it     met: closed as met; past its turns unmet: closed as stale
    blocks it       an order given for it the gates refused: the order, the gates' answer and what they found
                    wanting (agent_actions sets the typed `lack`) are kept as its blocker
    lifts it        the blocking order is put to the gates again (the preview: nothing is carried out); when it
                    would pass, the blocker is lifted and the house is woken to say so
    withholds       an order for a blocked undertaking that the gates would still refuse is not sent to them
                    (A22, 2): it is kept as withheld, not as one more refusal

At most OPEN_MAX open at once (A22, 1); an order may serve none. The house closes one itself with `close` and a
reason (given up). Undertakings are kept in the house's memory (HouseMemory.undertakings) and saved with it. What is
not built yet: a give-up condition on a figure (only a span of turns), measures of a building's state, a seat or a
debt, lessons drawn over ended undertakings (§5.5), and the Governor's (A22, 4: the Governor is not on the loop).
Standard library only."""
from typing import Any, Callable, Dict, List, Optional, Tuple

OPEN_MAX = 3                 # undertakings open at once (A22, 1)
WITHIN_MAX = 30              # the most turns an undertaking may be given
CLOSED_SHOWN = 2             # undertakings closed lately that the page still names
ORDERS_KEPT = 6              # orders kept with an undertaking
GOOD_FIGURES = ("stock", "hands", "made", "sold", "price", "margin")
HOUSE_FIGURES = ("cash", "takings", "worth")
FIGURES = GOOD_FIGURES + HOUSE_FIGURES
OPS = ("at least", "at most")
_WORDS = {"stock": "{good} in store", "hands": "hands making {good}", "made": "{good} made a turn",
          "sold": "{good} sold a turn", "price": "your price of {good}", "margin": "margin per piece of {good}",
          "cash": "cash", "takings": "takings a turn", "worth": "worth"}
_NOT_A_BLOCK = ("shape", "rate")       # an order the gates could not read, or one too many: no cause to lift


# --------------------------------------------------------------------------- the decision's part
def schema(goods: List[str]) -> Tuple[dict, dict, dict]:
    """The decide tool's two new fields and the order's new one, every field required (the decide tool is strict):
    `undertake` (a list of new undertakings), `close` (a list of numbers and reasons) and an order's `for`."""
    good = {"type": "string", "enum": [""] + sorted(goods),
            "description": "the good the figure is of; \"\" for cash, takings and worth"}
    undertake = {"type": "array", "maxItems": OPEN_MAX, "description": (
        "Undertakings to open: what you are trying to bring about over the coming turns, each with a figure the "
        "books can check. At most {} open at once; [] for none.".format(OPEN_MAX)),
        "items": {"type": "object", "additionalProperties": False,
                  "properties": {"aim": {"type": "string", "description": "in your own words, one line"},
                                 "figure": {"type": "string", "enum": list(FIGURES)}, "good": good,
                                 "op": {"type": "string", "enum": list(OPS)}, "value": {"type": "number"},
                                 "within": {"type": "integer", "minimum": 1, "maximum": WITHIN_MAX,
                                            "description": "turns to bring it about"}},
                  "required": ["aim", "figure", "good", "op", "value", "within"]}}
    close = {"type": "array", "maxItems": OPEN_MAX, "description": "Undertakings you give up, by number; [] for none.",
             "items": {"type": "object", "additionalProperties": False,
                       "properties": {"number": {"type": "integer", "minimum": 1}, "why": {"type": "string"}},
                       "required": ["number", "why"]}}
    serves = {"type": "integer", "minimum": 0,
              "description": "the number of the undertaking this order serves; 0 for none"}
    return undertake, close, serves


def take_apart(decision: dict) -> Tuple[List[dict], List[dict], List[int]]:
    """Take the undertakings' fields out of a decision, in place, so the gates see the orders as they know them.
    Returns (to open, to close, the undertaking each order serves, 0 for none: one per order, in order)."""
    opens = [x for x in decision.pop("undertake", None) or [] if isinstance(x, dict)]
    closes = [x for x in decision.pop("close", None) or [] if isinstance(x, dict)]
    if isinstance(decision.get("orders"), list):     # the parser keeps the objects only: so do the tags
        decision["orders"] = [o for o in decision["orders"] if isinstance(o, dict)]
    tags = [_int(o.pop("for", 0)) or 0 for o in decision.get("orders") or []]
    return opens, closes, tags


def _int(v: Any) -> Optional[int]:
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _num(v: Any) -> Optional[float]:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------- opening and closing
def _open(mem: Any) -> List[dict]:
    return [u for u in mem.undertakings if u["state"] in ("open", "blocked")]


def find(mem: Any, number: Any) -> Optional[dict]:
    n = _int(number)
    return next((u for u in mem.undertakings if u["id"] == n), None)


def problems(mem: Any, opens: List[dict], closes: List[dict], tags: List[int], goods: List[str]) -> List[str]:
    """What is wrong with this decision's undertakings, as lines the fix tells back. [] if nothing."""
    out = []
    shut = {_int(c.get("number")) for c in closes}
    for c in closes:
        u = find(mem, c.get("number"))
        if u is None or u["state"] not in ("open", "blocked"):
            out.append("close {}: no open undertaking has that number".format(c.get("number")))
    room = OPEN_MAX - len([u for u in _open(mem) if u["id"] not in shut])
    if len(opens) > room:
        out.append("{} undertakings to open and room for {}: at most {} are open at once; close one (close) to open "
                   "another".format(len(opens), max(0, room), OPEN_MAX))
    for x in opens:
        why = _bad_spec(x, goods)
        if why:
            out.append("undertake \"{}\": {}".format(str(x.get("aim") or "")[:60], why))
    new = range(mem.undertakings_made + 1, mem.undertakings_made + 1 + len(opens))
    for t in sorted({t for t in tags if t}):
        u = find(mem, t)
        if t not in new and (u is None or u["state"] not in ("open", "blocked") or t in shut):
            out.append("an order is for undertaking {}, which is not open; 0 for none".format(t))
    return out


def _bad_spec(x: dict, goods: List[str]) -> str:
    fig, good = str(x.get("figure") or ""), str(x.get("good") or "")
    if not str(x.get("aim") or "").strip():
        return "say its aim"
    if fig not in FIGURES:
        return "the figure is one of {}".format(", ".join(FIGURES))
    if fig in GOOD_FIGURES and not good:
        return "{} is the figure of a good: name the good".format(fig)
    if fig in GOOD_FIGURES and goods and good not in goods:
        return "{} is not a good of the plaza".format(good)
    if str(x.get("op") or "") not in OPS:
        return "op is \"at least\" or \"at most\""
    if _num(x.get("value")) is None:
        return "give the value as a number"
    w = _int(x.get("within"))
    if w is None or not 1 <= w <= WITHIN_MAX:
        return "within is 1 to {} turns".format(WITHIN_MAX)
    return ""


def apply(mem: Any, turn: int, opens: List[dict], closes: List[dict]) -> List[str]:
    """Close, then open (so a fourth may replace one). Returns what was done, a line each. A spec the brain cannot
    check is not opened (problems() names it to the house before)."""
    done = []
    for c in closes:
        u = find(mem, c.get("number"))
        if u is not None and u["state"] in ("open", "blocked"):
            _end(u, turn, "given up", str(c.get("why") or "")[:120])
            done.append("closed {}: given up".format(u["id"]))
    for x in opens:
        if _bad_spec(x, []) or len(_open(mem)) >= OPEN_MAX:
            continue
        mem.undertakings_made += 1
        fig = str(x["figure"])
        u = {"id": mem.undertakings_made, "aim": str(x["aim"]).strip()[:120], "figure": fig,
             "good": str(x.get("good") or "") if fig in GOOD_FIGURES else "", "op": str(x["op"]),
             "value": float(x["value"]), "opened": int(turn), "until": int(turn) + int(x["within"]),
             "state": "open", "closed": None, "why": "", "now": None, "blocker": None, "orders": [],
             "lifted": None}
        mem.undertakings.append(u)
        done.append("opened {}: {}".format(u["id"], u["aim"]))
    return done


def _end(u: dict, turn: int, state: str, why: str) -> None:
    u["state"], u["closed"], u["why"], u["blocker"] = state, int(turn), why, None


# --------------------------------------------------------------------------- orders, refusals and the withheld
def kind(text: str) -> str:
    from c1600.brain.behaviour import order_kind
    return order_kind(str(text or ""))


def record(mem: Any, turn: int, tags: List[int], orders: List[dict], results: List[dict]) -> None:
    """The gates' answers to the orders that named an undertaking (`orders` as given, `results` the gates' answer to
    each, in order): kept with it; a refusal blocks it, with the order to put to the gates again; an order of the
    blocking kind that passed lifts it."""
    for n, order, r in zip(tags, orders, results):
        u = find(mem, n) if n else None
        if u is None or u["state"] not in ("open", "blocked") or r.get("message_"):
            continue
        u["orders"] = (u["orders"] + [{"turn": int(turn), "text": str(r.get("text") or ""),
                                       "applied": bool(r.get("applied")), "result": str(r.get("message") or "")[:160]}])[-ORDERS_KEPT:]
        if r.get("applied"):
            if u["blocker"] and kind(r.get("text")) == u["blocker"]["kind"]:
                u["state"], u["blocker"] = "open", None
        elif str(r.get("gate") or "") not in _NOT_A_BLOCK and isinstance(order, dict):
            u["state"] = "blocked"
            for o in reversed(getattr(mem, "orders", None) or []):    # the refusal wakes no one: the lifting will
                if int(o.get("turn", -1)) == int(turn) and o.get("action") == r.get("text") and not o.get("applied"):
                    o["blocks"] = u["id"]
                    break
            u["blocker"] = {"since": int(turn), "order": dict(order), "text": str(r.get("text") or ""),
                            "kind": kind(r.get("text")), "why": str(r.get("message") or "")[:200],
                            "lack": dict(r["lack"]) if isinstance(r.get("lack"), dict) else None}


def withhold(mem: Any, orders: List[dict], tags: List[int], seen: List[dict]) -> List[int]:
    """The orders (by place) to keep from the gates: each names a blocked undertaking, is of its blocking kind, and
    the gates would still refuse it (`seen`: their preview of these orders, one answer each). A22, 2."""
    out = []
    for i, (n, r) in enumerate(zip(tags, seen)):
        u = find(mem, n) if n else None
        if u and u["state"] == "blocked" and u["blocker"] and not r.get("applied") and kind(r.get("text")) == u["blocker"]["kind"]:
            out.append(i)
    return out


# --------------------------------------------------------------------------- each turn
def facts(me: dict, margins: Dict[str, float], cash: float, takings: float, worth: float) -> dict:
    """The figures an undertaking may be measured by, from the turn log's record of the house."""
    from c1600.brain.cerebro_cartagena import _output_of
    goods: Dict[str, Dict[str, float]] = {}

    def g(name: str) -> Dict[str, float]:
        return goods.setdefault(name, {"stock": 0.0, "hands": 0.0, "made": 0.0, "sold": 0.0, "price": 0.0})
    for good, q in (me.get("inventory") or {}).items():
        g(str(good))["stock"] = float(q or 0.0)
    for good, q in (me.get("sold_last_turn") or {}).items():
        g(str(good))["sold"] = float(q or 0.0)
    for b in me.get("buildings") or []:
        out = _output_of(b)
        if not out:
            continue
        row = g(out)
        row["hands"] += float(b.get("workers") or 0.0)
        row["made"] += float((b.get("production_this_turn") or {}).get(out, 0.0) or 0.0)
        ask = (b.get("player_price_targets") or {}).get(out) or (b.get("ask_prices") or {}).get(out)
        if ask:
            row["price"] = float(ask)
    for good, m in (margins or {}).items():
        g(str(good))["margin"] = float(m)
    return {"cash": float(cash), "takings": float(takings), "worth": float(worth), "goods": goods}


def measure(u: dict, f: dict) -> Optional[float]:
    if u["figure"] in HOUSE_FIGURES:
        return f.get(u["figure"])
    return ((f.get("goods") or {}).get(u["good"]) or {}).get(u["figure"], 0.0 if u["figure"] != "margin" else None)


def _met(u: dict, now: Optional[float]) -> bool:
    if now is None:
        return False
    return now >= u["value"] if u["op"] == "at least" else now <= u["value"]


def check(mem: Any, turn: int, f: dict, preview: Optional[Callable[[List[dict]], List[dict]]]) -> List[str]:
    """Each turn: measure every open undertaking, close the met and the stale, put each blocker to the gates again.
    Returns the lines that wake the house (an undertaking met, gone stale, or its blocker lifted)."""
    wake = []
    for u in _open(mem):
        now = measure(u, f)
        u["now"] = now
        if _met(u, now):
            _end(u, turn, "met", "")
            wake.append("undertaking {} met: {} ({} now {})".format(u["id"], u["aim"], words(u), _fig(now)))
            continue
        if turn > u["until"]:
            _end(u, turn, "stale", "not met by turn {}".format(u["until"]))
            wake.append("undertaking {} went stale: {} ({} {} by turn {}; it is {})".format(
                u["id"], u["aim"], words(u), _target(u), u["until"], _fig(now)))
            continue
        b = u["blocker"]
        if u["state"] == "blocked" and b and preview is not None:
            try:
                seen = preview([b["order"]]) or []
            except Exception:
                seen = []
            if seen and seen[0].get("applied"):
                u["state"], u["blocker"] = "open", None
                u["lifted"] = {"turn": int(turn), "text": b["text"], "since": b["since"]}
                wake.append("undertaking {}'s blocker lifted: {} would now pass the gates (refused turn {}: {})".format(
                    u["id"], b["text"], b["since"], b["why"][:120]))
    return wake


# --------------------------------------------------------------------------- the page
def words(u: dict) -> str:
    return _WORDS[u["figure"]].format(good=u["good"])


def _target(u: dict) -> str:
    return "{} {}".format(u["op"], _fig(u["value"]))


def _fig(v: Optional[float]) -> str:
    if v is None:
        return "unknown"
    return "{:.0f}".format(v) if abs(v) >= 10 or float(v).is_integer() else "{:.1f}".format(v)


def page_lines(mem: Any, turn: int) -> List[str]:
    """The house's undertakings as its page shows them: the open with their measure, state and blocker; the last
    few closed; and the number the next one takes."""
    us = list(getattr(mem, "undertakings", None) or [])
    open_ = [u for u in us if u["state"] in ("open", "blocked")]
    L = ["Undertakings (at most {} open; a new one takes number {}; an order names the one it serves in for):".format(
        OPEN_MAX, getattr(mem, "undertakings_made", 0) + 1)]
    if not open_:
        L.append("  none open: open one for what you are trying to bring about over the coming turns.")
    for u in open_:
        line = "  {}. {} -- {} {}, now {}; opened turn {}, until turn {}".format(
            u["id"], u["aim"], words(u), _target(u), _fig(u.get("now")), u["opened"], u["until"])
        if u["state"] == "blocked" and u["blocker"]:
            b = u["blocker"]
            line += ". BLOCKED since turn {}: {} was refused: {}. An order of that kind for it is withheld until " \
                    "the cause clears; you are woken when it does".format(b["since"], b["text"], b["why"])
        elif u.get("lifted"):
            line += ". Its blocker lifted on turn {}: {} would now pass".format(u["lifted"]["turn"], u["lifted"]["text"])
        given = [o for o in u.get("orders") or [] if o["applied"]]
        if given:
            line += ". Orders for it: " + ", ".join("T{} {}".format(o["turn"], o["text"]) for o in given[-3:])
        L.append(line + ".")
    closed = sorted([u for u in us if u["state"] not in ("open", "blocked")], key=lambda u: -u["closed"])[:CLOSED_SHOWN]
    for u in closed:
        L.append("  closed: {}. {} -- {} on turn {}{}.".format(
            u["id"], u["aim"], u["state"], u["closed"], ": " + u["why"] if u["why"] else ""))
    return L
