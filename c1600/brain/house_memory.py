# -*- coding: utf-8 -*-
"""
c1600/brain/house_memory.py -- what a model-driven house remembers
========================================================
One HouseMemory per cast house.  It is organised as tabs, each with an owner
and a size cap (docs/AGENT_SYSTEM_DESIGN.md, section 15):

  FACT tabs, written only from the turn log -- the agent cannot edit them:
    Record    career facts: peak worth, best and worst turn, how it has played
    Trend     the last turns as a table, plus what the numbers show
    Chapters  older turns folded into one line per block
    Orders    its last orders and what followed each

  OPINION tabs, written by the agent and shown back to it as its own:
    Plan      goal and the condition for dropping it; stays until revised
    Lessons   short rules it drew in reflection; capped, droppable
    Creed     two lines on how it likes to play

Stdlib only.  Nothing here assumes how long a turn is.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from c1600.brain.behaviour import order_args, order_kind, price_move

TREND_ROWS     = 10    # turns shown in the Trend table
CHAPTER_SIZE   = 10    # turns folded into one chapter line
MAX_CHAPTERS   = 6     # lines under "Earlier", whatever the length of the run
ERA_CHAPTERS   = 5     # chapters folded into one line once they are too old for a line each
MAX_LESSONS    = 6
MAX_LESSON_LEN = 320
MAX_CREED_LEN  = 260
MAX_PLAN_LEN   = 260
ORDERS_SHOWN   = 4     # kinds of order shown in "Your orders", the most recent first
ORDERS_WINDOW  = 12    # turns back that an order still counts as part of what the house is doing now
ORDER_MOVES_SHOWN = 4  # orders of one kind listed on its line
ORDER_WHY_LEN  = 150   # a refusal's reason is shown whole up to this length (it was cut at 80 and lost its last clause;
                       # the longest the hiring gates write is about 125)
MEMORY_PAGE_CHAR_BUDGET = 7000   # a tripwire, not a cap: the longest page the test can build is 6,874 (long kinds of order,
                                # refused and passed by turns, late in a long run).  Ruling A22 (6), as Daniel read it
                                # on 2026-12-08, is about the cast's MEAN page in a run (4,702 before M1, 4,610 after,
                                # fourth live run), not about every page: the longest page grew by about 300.  Kind
                                # names have no cap, so no page is "every cap full"; nothing at run time cuts a page


def _words(text: str) -> List[str]:
    return [w for w in "".join(ch.lower() if ch.isalnum() else " " for ch in text).split() if len(w) > 3]


class HouseMemory:
    BOOKS = "the house's books"
    TREND_TITLE = "Trend (your good: {}):"
    HEAD = "You are the head of the trading house {} in Cartagena de Indias, c. 1600."
    CHECKS_LESSONS = True
    REGISTER = ["Write as a man of business in a Spanish port of the Indies, c. 1600: sober and exact, in",
                "costs, prices and quantities. No prayers, oaths, curses or talk of glory. Say pesos, never PoE.",
                "Do not borrow English words from the figures above: lo cobrado (takings), oficiales (hands),",
                "existencias (stock), ganancia por pieza (margin), paño (cloth), ropa (clothing), vuelta (turn)."]

    def __init__(self, name: str) -> None:
        self.name = name
        self.rows:    List[dict] = []     # one per turn, facts only
        self.orders:  List[dict] = []
        self.plan:    Optional[dict] = None     # {"set": turn, "text": str, "kept": n}
        self.plans_made = 0
        self.lessons: List[dict] = []     # {"turn": t, "text": str}
        self.creed:   str = ""
        self.creed_turn = 0
        self.reflections = 0
        self.lessons_refused: List[dict] = []   # lessons the books contradicted when proposed
        self.calendar_seen: Dict[str, int] = {}  # calendar event -> times this house has lived through it
        self.calendar_quiet: List[int] = []      # turns on which a known event explains a fall in the books
        self.expectations: List[dict] = []   # forecasts of the cheapest rival, scored by the books
        self.deeds: List[dict] = []          # the gravest deed of each CHAPTER_SIZE turns, chosen by the engine (remember)

    # ------------------------------------------------------------------ facts
    def observe(self, turn: int, good: Optional[str], price: float, made: float, sold: float,
                takings: float, hands: int, cash: float, worth: float, rank: int,
                rival_price: Optional[float], note: str = "", stock: float = 0.0,
                rivals: Optional[Dict[str, float]] = None, margin: Optional[float] = None) -> None:
        if self.rows and self.rows[-1]["turn"] == turn:
            return
        self.rows.append({"turn": turn, "good": good, "price": round(price, 2), "made": round(made, 1),
                          "sold": round(sold, 1), "takings": round(takings, 1), "hands": hands,
                          "cash": round(cash, 1), "worth": round(worth, 1), "rank": rank,
                          "rival": None if rival_price is None else round(rival_price, 2),
                          "note": note[:40], "stock": round(stock, 1),
                          "margin": None if margin is None else round(margin, 2),
                          "rivals": {k: round(v, 2) for k, v in (rivals or {}).items()}})

    def remember(self, turn: int, gravity: int, text: str) -> None:
        """File a deed the engine marked as memorable (relations.MEMORABLE; the lower the gravity, the graver).
        One is kept for each CHAPTER_SIZE turns, the gravest, so the list grows by a line in ten turns; the
        line of a span under "Earlier" carries the gravest of its turns."""
        d = {"turn": turn, "gravity": int(gravity), "text": text[:120]}
        for i, old in enumerate(self.deeds):
            if (old["turn"] - 1) // CHAPTER_SIZE == (turn - 1) // CHAPTER_SIZE:
                if d["gravity"] < old["gravity"]:
                    self.deeds[i] = d
                return
        self.deeds.append(d)

    def record_order(self, turn: int, action: str, applied: bool, result: str,
                     gate: str = "", lack: Optional[dict] = None, standing: bool = False) -> None:
        """One order as the gates answered it.  `gate` is the gate that refused it and `lack` what that gate found
        wanting, typed (agent_actions sets it; docs/AGENT_MEMORY_DESIGN.md, 5.2).  `standing`: the brain cast it
        for the house with no decision asked (its vote of the last election, standing). It is shown on the page, and
        it is not the house's last order: the check-in, the rival's move and the outcome are counted from the order
        the house itself last gave."""
        o = {"turn": turn, "action": action, "applied": applied, "result": result, "outcome": ""}
        if standing:
            o["standing"] = True
        if gate and not applied:
            o["gate"] = gate
        if lack and not applied:
            o["lack"] = dict(lack)
        self.orders.append(o)

    def _own_last(self) -> Optional[dict]:
        """The last order the house itself gave (not a vote the brain cast for it as standing)."""
        return next((o for o in reversed(self.orders) if not o.get("standing")), None)

    def orders_tab(self, turn: int) -> List[str]:
        """The house's recent orders, one line for each kind of order (docs/AGENT_MEMORY_DESIGN.md, 5.3): what was
        asked each time, whether the gates passed it, a refusal's reason whole, and for what passed how the books
        moved over the turns it has stood.  Five separate lines held less than two decisions, cut the reason short
        and put the next turn's figures under whichever order came last."""
        recent = [o for o in self.orders if turn - int(o["turn"]) <= ORDERS_WINDOW]
        kinds: Dict[str, List[dict]] = {}
        for o in recent:
            kinds.setdefault(order_kind(o["action"]), []).append(o)
        out: List[str] = []
        for kind, group in sorted(kinds.items(), key=lambda kv: -int(kv[1][-1]["turn"]))[:ORDERS_SHOWN]:
            last = group[-1]
            if kind == "HOLD":                               # an order to change nothing: how often, and no more
                out.append("  HOLD: {} time{}, T{}{}.".format(len(group), "" if len(group) == 1 else "s", group[0]["turn"],
                                                         "" if len(group) == 1 else " to T{}".format(last["turn"])))
                continue
            if not last["applied"]:
                run = 0
                for o in reversed(group):
                    if o["applied"]:
                        break
                    run += 1
                first = group[-run]
                out.append("  {}: REFUSED{}, {}. Why: {}".format(
                    kind, "" if run == 1 else " {} times running".format(run),
                    "T{}".format(last["turn"]) if run == 1 else "T{} to T{}".format(first["turn"], last["turn"]),
                    str(last["result"])[:ORDER_WHY_LEN]))
                continue
            passed = [o for o in group if o["applied"]]
            done = passed[-ORDER_MOVES_SHOWN:]
            asked = ", ".join("T{} {}".format(o["turn"], order_args(o["action"]) or "given") for o in done)
            refused = sum(1 for o in group if not o["applied"])
            out.append("  {}: {}{}.{}".format(kind, asked, "" if not refused else " ({} refused before)".format(refused),
                                             self._since(kind, passed)))
        return out

    def _since(self, kind: str, passed: List[dict]) -> str:
        """How the books have run since orders of this kind began to pass, against the three turns before, by what
        that kind of order is for: a price by takings, pieces sold and margin; hands by what they made and sold; a
        stock order by the turns the works stood without input.  "" for other orders, or before a turn has passed.
        The rows hold the house's main good and the whole house's hands and no more (QA 2026-12-08), so a price on
        another good is given no figures, a run of cuts is not judged together with the rise before it, and the
        hands are named as the whole house's."""
        words = kind.split()
        verb, start = words[0], int(passed[0]["turn"])
        good = self.rows[-1].get("good") if self.rows else None
        if verb in ("PRICE", "DUMP"):
            if not good or words[1:2] != [good]:
                return ""
            way = price_move(passed[-1]["action"])
            for o in reversed(passed):                       # the moves of one direction that end at the newest
                if verb == "PRICE" and price_move(o["action"]) != way:
                    break
                start = int(o["turn"])
        after = [r for r in self.rows if int(r["turn"]) > start]
        before = [r for r in self.rows if int(r["turn"]) <= start][-3:]
        if not after or not before:
            return ""
        mean = lambda rows, key: sum(float(r.get(key) or 0.0) for r in rows) / len(rows)
        head = " Since T{} ({} turn{}): ".format(start, len(after), "" if len(after) == 1 else "s")
        if verb in ("PRICE", "DUMP"):
            s = "takings {:.0f} a turn (before {:.0f}), sold {:.0f} (before {:.0f})".format(
                mean(after, "takings"), mean(before, "takings"), mean(after, "sold"), mean(before, "sold"))
            m0, m1 = before[-1].get("margin"), after[-1].get("margin")
            if m0 is not None and m1 is not None:
                s += ", margin per piece {:+.1f} -> {:+.1f}".format(m0, m1)
        elif verb in ("HIRE", "FIRE"):
            s = "the whole house's hands {} -> {}; of {}, made {:.0f} a turn (before {:.0f}), sold {:.0f} (before {:.0f}), unsold now {:.0f}".format(
                before[-1]["hands"], after[-1]["hands"], good or "its good", mean(after, "made"), mean(before, "made"),
                mean(after, "sold"), mean(before, "sold"), float(after[-1].get("stock") or 0.0))
        elif verb == "STOCK":
            short = sum(1 for r in after if str(r.get("note") or "").startswith("no "))
            s = "the works stood without input on {} of {} turn{}".format(short, len(after), "" if len(after) == 1 else "s")
        else:                                                # a guild, a letter, a work: the books the turn after
            then = str(passed[-1].get("outcome") or "")
            return "" if not then else " After T{}: {}.".format(passed[-1]["turn"], then.split(": ", 1)[-1])
        return head + s + "."

    def close_last_order(self) -> None:
        """Fill in what happened the turn after the most recent order."""
        if not self._own_last() or self._own_last()["outcome"] or len(self.rows) < 2:
            return
        before, after = self.rows[-2], self.rows[-1]
        self._own_last()["outcome"] = "then: sold {:.0f} for {:.0f} PoE (before {:.0f}), cash {:+.0f}, hands {} -> {}".format(
            after["sold"], after["takings"], before["takings"], after["cash"] - before["cash"],
            before["hands"], after["hands"])

    def note_calendar(self, turn: int, shadows: Dict[str, tuple]) -> None:
        """Calendar events that began this turn, as {name: (first, last)}: the turns, counted from
        this one, on which the event's mark on the books is expected. The first time a house lives
        through an event its books wake it as any change would. After that the briefing has told it
        what is coming, so a fall in sales, output or cash on those turns does not (ruled 2026-12-04).
        Idle hands, piled stock, a rival's move and the cadence wake it as always."""
        if len(self.rows) < 3:      # too few books to judge a fall by: this one does not count as lived
            return
        for name, (first, last) in shadows.items():
            seen = self.calendar_seen.get(name, 0)
            self.calendar_seen[name] = seen + 1
            if seen >= 1:
                self.calendar_quiet.extend(range(turn + first, turn + last + 1))
        self.calendar_quiet = sorted({t for t in self.calendar_quiet if t >= turn})

    def wake_reasons(self, turn: int, every: int = 3) -> List[str]:
        """Why this house should be asked for an order now. Empty list = let its
        orders run. Asked on a fixed cadence and whenever the books change."""
        r = self.rows
        expected = turn in self.calendar_quiet      # a calendar event this house already knows
        if not self._own_last():
            return ["you have given no order yet"]
        last = self._own_last()
        since = turn - last["turn"]
        why: List[str] = []
        if since >= max(1, every):
            why.append("{} turns since your last order".format(since))
        if since >= 1 and not last["applied"] and (last.get("lack") or {}).get("what") != "price_bound":
            # A price already on the plaza's bound is no news the next turn: the finding says so at its next decision.
            why.append("your last order was refused")
        if len(r) >= 3 and since >= 1:
            now, prev = r[-1], r[-2]
            base = [x for x in r[-4:-1]]
            avg_sold = sum(x["sold"] for x in base) / float(len(base))
            if avg_sold >= 5 and now["sold"] < 0.6 * avg_sold and not expected:
                why.append("sales fell to {:.0f} from about {:.0f}".format(now["sold"], avg_sold))
            avg_made = sum(x["made"] for x in base) / float(len(base))
            if avg_made >= 5 and now["made"] < 0.6 * avg_made and now["hands"] >= prev["hands"] and not expected:
                why.append("output fell to {:.0f} from about {:.0f} with the same hands".format(now["made"], avg_made))
            if now.get("note") and not prev.get("note"):
                why.append("hands idle: {}".format(now["note"]))
            sold5 = [x["sold"] for x in r[-5:]]
            rate = sum(sold5) / float(len(sold5))
            if rate > 0 and now.get("stock", 0) >= 3 * rate > prev.get("stock", 0):
                why.append("unsold stock passed three turns of sales")
            at_order = next((x for x in reversed(r) if x["turn"] <= last["turn"]), None)
            if at_order and at_order.get("rival") and now.get("rival"):
                move = (now["rival"] - at_order["rival"]) / at_order["rival"]
                if abs(move) >= 0.10:
                    why.append("your cheapest rival moved {:+.0f}% since your last order".format(100 * move))
            if prev["cash"] > 0 and now["cash"] < 0.9 * prev["cash"] and not expected:
                why.append("cash fell {:.0f} PoE in one turn".format(prev["cash"] - now["cash"]))
        return why

    # ------------------------------------------------------- rivals (facts)
    MOVE = 0.05          # a price change smaller than this is "held"
    ANSWER_WITHIN = 2    # turns in which a rival's move counts as an answer to yours
    EXPECT_HORIZON = 3   # turns after which a forecast is scored

    def _rival_series(self, name: str) -> List[tuple]:
        return [(x["turn"], x["rivals"][name]) for x in self.rows if name in (x.get("rivals") or {})]

    def rivals_tab(self, limit: int = 3) -> List[str]:
        """How each rival has priced and how it answered this house's own price moves."""
        if not self.rows or not self.rows[-1].get("rivals"):
            return []
        now = self.rows[-1]["rivals"]
        my = [(x["turn"], x["price"]) for x in self.rows if x["price"] > 0]
        my_moves = [(t2, (p2 - p1) / p1) for (t1, p1), (t2, p2) in zip(my, my[1:]) if p1 > 0 and abs(p2 - p1) / p1 >= self.MOVE]
        out: List[str] = []
        for name, price in sorted(now.items(), key=lambda kv: kv[1])[:limit]:
            ser = self._rival_series(name)
            path = [p for _, p in ser][-12::3] + [price]
            first = ser[0][1]
            line = "{}: asks {:.1f} now ({:+.0f}% since turn {}); path {}".format(
                name, price, 100.0 * (price - first) / first if first else 0.0, ser[0][0],
                " -> ".join("{:.1f}".format(p) for p in path[-5:]))
            by_turn = dict(ser)
            def moved(t0, sign):
                base = by_turn.get(t0 - 1, by_turn.get(t0))
                later = [by_turn[t] for t in range(t0, t0 + self.ANSWER_WITHIN + 1) if t in by_turn]
                return bool(base and later and any(sign * (p - base) / base >= self.MOVE for p in later))
            cuts = [t for t, d in my_moves if d < 0]
            rises = [t for t, d in my_moves if d > 0]
            parts = []
            if cuts:
                parts.append("after your {} cuts it cut within {} turns {} times".format(
                    len(cuts), self.ANSWER_WITHIN, sum(moved(t, -1) for t in cuts)))
            if rises:
                parts.append("after your {} rises it rose {} times".format(len(rises), sum(moved(t, +1) for t in rises)))
            rv = [(t2, (p2 - p1) / p1) for (t1, p1), (t2, p2) in zip(ser, ser[1:]) if p1 > 0 and abs(p2 - p1) / p1 >= self.MOVE]
            mine = dict(my)
            led = sum(1 for t, d in rv if d < 0 and not any(
                mine.get(u) and mine.get(u - 1) and (mine[u] - mine[u - 1]) / mine[u - 1] <= -self.MOVE
                for u in range(t - self.ANSWER_WITHIN, t + 1)))
            if led:
                parts.append("it cut {} times when you had not".format(led))
            out.append(line + ("" if not parts else ". " + "; ".join(parts).capitalize() + "."))
        return out

    def record_expectation(self, turn: int, text: str) -> None:
        """EXPECT: CUT | HOLD | RAISE -- about the cheapest rival, over the next turns."""
        t = (text or "").strip().strip("*`[] ").upper()
        call = next((c for c in ("CUT", "HOLD", "RAISE") if t.startswith(c)), None)
        rivals = (self.rows[-1].get("rivals") or {}) if self.rows else {}
        if not call or not rivals:
            return
        name = min(rivals, key=rivals.get)
        self.expectations.append({"turn": turn, "rival": name, "call": call, "price": rivals[name],
                                  "said": (text or "").strip()[:120], "did": None, "right": None})

    def score_expectations(self) -> None:
        if not self.rows:
            return
        now = self.rows[-1]
        for e in self.expectations:
            if e["right"] is not None or now["turn"] < e["turn"] + self.EXPECT_HORIZON:
                continue
            p = (now.get("rivals") or {}).get(e["rival"])
            if p is None or not e["price"]:
                e["did"], e["right"] = "GONE", False
                continue
            d = (p - e["price"]) / e["price"]
            e["did"] = "CUT" if d <= -self.MOVE else ("RAISE" if d >= self.MOVE else "HOLD")
            e["then"] = p
            e["right"] = e["did"] == e["call"]

    def expectations_tab(self) -> List[str]:
        done = [e for e in self.expectations if e["right"] is not None]
        if not done:
            return []
        out = ["Your forecasts of rivals: right {} of {}.".format(sum(1 for e in done if e["right"]), len(done))]
        for e in done[-3:]:
            out.append("T{}: you expected {} to {}; it {} ({:.1f} -> {}).".format(
                e["turn"], e["rival"], e["call"], {"CUT": "cut", "HOLD": "held", "RAISE": "raised", "GONE": "left the trade"}[e["did"]],
                e["price"], "{:.1f}".format(e["then"]) if e.get("then") else "-"))
        return out

    # ---------------------------------------------------------------- opinion
    def set_plan(self, turn: int, text: str) -> str:
        """Returns "kept" or "new".  A plan reading KEEP (or identical) is kept."""
        t = (text or "").strip().strip("*`\"' ").strip()
        if self.plan and (not t or t.upper().startswith("KEEP") or t == self.plan["text"]):
            self.plan["kept"] += 1
            return "kept"
        if not t or t.upper().startswith("KEEP"):
            return "kept"
        self.plan = {"set": turn, "text": t[:MAX_PLAN_LEN], "kept": 0}
        self.plans_made += 1
        return "new"

    # ---- lessons checked against the books (docs/AGENTS_AND_WORLD.md, A3) --------------------
    # A lesson carries a test tag, [WHEN=<situation> DO=<move>], from these two small vocabularies.
    # The books then count: in that situation, how often did worth rise over the next turns when
    # the house made that move, and how often when it did something else.
    LESSON_WHEN = {"GLUT": "unsold stock is over two turns of sales",
                   "SOLD_OUT": "everything made was sold, three turns running",
                   "RIVAL_CHEAPER": "the cheapest rival asks less than you",
                   "RIVAL_CUT": "the cheapest rival has just cut its price",
                   "IDLE_HANDS": "your hands make under half of what they can",
                   "SALES_FELL": "sales fell well below the turns before",
                   "CASH_FALLING": "cash has fallen two turns running"}
    LESSON_DO = {"CUT_PRICE": "cut the price", "RAISE_PRICE": "raise the price", "HIRE": "hire", "FIRE": "dismiss hands",
                 "STOCK": "set or raise the input level", "GUILD": "propose, join or accept a guild", "HOLD": "change nothing"}
    LESSON_HORIZON = 3

    def _situation(self, i: int, when: str) -> bool:
        r, x = self.rows, self.rows[i]
        prev = r[max(0, i - 5):i + 1]
        avg_sold = sum(y.get("sold", 0) for y in prev) / len(prev)
        if when == "GLUT":
            return x.get("stock", 0) >= 5 and avg_sold > 0 and x.get("stock", 0) >= 2 * avg_sold
        if when == "SOLD_OUT":
            last3 = r[max(0, i - 2):i + 1]
            return len(last3) == 3 and all(y.get("made", 0) > 0 and y.get("sold", 0) >= 0.98 * y["made"] for y in last3)
        if when == "RIVAL_CHEAPER":
            return bool(x.get("rival")) and x.get("price", 0) > 0 and x["rival"] < 0.97 * x["price"]
        if when == "RIVAL_CUT":
            return i > 0 and bool(x.get("rival")) and bool(r[i - 1].get("rival")) and x["rival"] <= 0.95 * r[i - 1]["rival"]
        if when == "IDLE_HANDS":
            best = max([y["made"] / y["hands"] for y in r[:i + 1] if y.get("hands", 0) > 0 and y.get("made", 0) > 0], default=0.0)
            return bool(x.get("note")) or (x.get("hands", 0) >= 4 and best > 0 and x.get("made", 0) < 0.5 * best * x["hands"])
        if when == "SALES_FELL":
            base = r[max(0, i - 3):i]
            a = sum(y.get("sold", 0) for y in base) / len(base) if base else 0
            return a >= 5 and x.get("sold", 0) < 0.6 * a
        if when == "CASH_FALLING":
            return i >= 2 and x.get("cash", 0) < r[i - 1].get("cash", 0) < r[i - 2].get("cash", 0)
        return False

    def _moves_at(self, turn: int) -> set:
        out = set()
        for o in self.orders:
            if o["turn"] != turn or not o.get("applied"):
                continue
            a = o["action"].upper()
            v = a.split()[0] if a.split() else ""
            if v == "PRICE":
                out.add("CUT_PRICE" if "-" in a else "RAISE_PRICE")
            elif v == "DUMP":
                out.add("CUT_PRICE")
            elif v in ("HIRE", "FIRE", "STOCK"):
                out.add(v)
            elif v in ("GREMIO", "JOIN") or (v in ("OFFER", "ACCEPT") and "GREMIO" in a) or v == "ACCEPT":
                out.add("GUILD")
        return out or {"HOLD"}

    def test_lesson(self, when: str, do: str) -> Optional[dict]:
        """What the books say of 'in situation WHEN, do DO': cases and how many were followed by a rise in worth."""
        if when not in self.LESSON_WHEN or do not in self.LESSON_DO or "worth" not in (self.rows[0] if self.rows else {}):
            return None
        by_turn = {x["turn"]: i for i, x in enumerate(self.rows)}
        # "Did well" = worth grew MORE than this house usually grows in as many turns. A house that is
        # growing anyway would otherwise prove every lesson right.
        gains = sorted(self.rows[by_turn[x["turn"] + self.LESSON_HORIZON]]["worth"] - x["worth"]
                       for x in self.rows if x["turn"] + self.LESSON_HORIZON in by_turn)
        usual = gains[len(gains) // 2] if gains else 0.0
        did = did_up = other = other_up = 0
        for i, x in enumerate(self.rows):
            j = by_turn.get(x["turn"] + self.LESSON_HORIZON)
            if j is None or not self._situation(i, when):
                continue
            up = (self.rows[j]["worth"] - x["worth"]) > usual
            if do in self._moves_at(x["turn"]) | self._moves_at(x["turn"] + 1):
                did += 1; did_up += up
            else:
                other += 1; other_up += up
        return {"did": did, "did_up": did_up, "other": other, "other_up": other_up}

    LESSON_MIN_TRIES = 3      # times a move must have been tried in a situation before the books can judge it

    @staticmethod
    def _contradicted(res: Optional[dict]) -> bool:
        """Tried at least three times, worth rose a third of the time or less, and doing otherwise did better."""
        return bool(res and res["did"] >= HouseMemory.LESSON_MIN_TRIES and res["did_up"] * 3 <= res["did"]
                    and res["other"] >= 1 and res["other_up"] / res["other"] > res["did_up"] / res["did"])

    def followed(self) -> dict:
        """How often any rival answered this house's own price moves in kind: {"cut": (times followed, cuts), "rise": (...)}."""
        if not self.rows or not self.rows[-1].get("rivals"):
            return {}
        my = [(x["turn"], x["price"]) for x in self.rows if x["price"] > 0]
        moves = [(t2, (p2 - p1) / p1) for (t1, p1), (t2, p2) in zip(my, my[1:]) if p1 > 0 and abs(p2 - p1) / p1 >= self.MOVE]
        series = [dict(self._rival_series(n)) for n in self.rows[-1]["rivals"]]

        def any_moved(t0, sign):
            for by_turn in series:
                base = by_turn.get(t0 - 1, by_turn.get(t0))
                later = [by_turn[t] for t in range(t0, t0 + self.ANSWER_WITHIN + 1) if t in by_turn]
                if base and later and any(sign * (p - base) / base >= self.MOVE for p in later):
                    return True
            return False
        out = {}
        for key, sign in (("cut", -1), ("rise", +1)):
            ts = [t for t, d in moves if d * sign > 0]
            if ts:
                out[key] = (sum(any_moved(t, sign) for t in ts), len(ts))
        return out

    def lesson_support(self, l: dict) -> str:
        at = self.price_bound()
        if at and l.get("do") == {"floor": "CUT_PRICE", "ceiling": "RAISE_PRICE"}[at[0]]:
            return "CANNOT BE DONE NOW: your price of {} is at the {} the plaza allows ({:.1f})".format(
                at[2], "lowest" if at[0] == "floor" else "highest", at[1])
        t = self.test_lesson(l.get("when", ""), l.get("do", "")) if l.get("when") else None
        if t is None:
            return "UNTESTED: it carries no test the books can check"
        if t["did"] < self.LESSON_MIN_TRIES:
            return "UNTESTED: you have done this in that situation {} time(s); the books judge after {}. Doing otherwise, worth grew more than your usual {} of {} times".format(
                t["did"], self.LESSON_MIN_TRIES, t["other_up"], t["other"])
        return ("CONTRADICTED by the books: " if self._contradicted(t) else "") + "the books: in that situation, worth grew more than your usual over the next {} turns after {} of {} times you did this, and after {} of {} times you did otherwise".format(
            self.LESSON_HORIZON, t["did_up"], t["did"], t["other_up"], t["other"])

    def add_lesson(self, turn: int, text: str) -> bool:
        raw = " ".join((text or "").split()).strip("*` ")
        tag = re.search(r"\[\s*WHEN\s*=\s*([A-Z_]+)\s*[, ]\s*DO\s*=\s*([A-Z_]+)\s*\]", raw, flags=re.I)
        when, do = (tag.group(1).upper(), tag.group(2).upper()) if tag else ("", "")
        t = (raw[:tag.start()] + raw[tag.end():]).strip() if tag else raw
        t = t[:MAX_LESSON_LEN]
        if len(t) < 12:
            return False
        if when and when in self.LESSON_WHEN and do in self.LESSON_DO:
            res = self.test_lesson(when, do)
            # The books contradict it outright: tried at least three times, worth rose a third of the
            # time or less, and doing otherwise did better. It is not filed.
            if self._contradicted(res):
                self.lessons_refused.append({"turn": turn, "text": t, "when": when, "do": do, "books": res})
                del self.lessons_refused[:-6]
                return False
        else:
            when = do = ""
        # A lesson that says nearly the same as one already held replaces it.
        words = set(_words(t))
        for i, l in enumerate(self.lessons):
            other = set(_words(l["text"]))
            if words and other and len(words & other) / float(min(len(words), len(other))) >= 0.6:
                self.lessons[i] = {"turn": turn, "first": l.get("first", l["turn"]), "text": t,
                                   "restated": l.get("restated", 0) + 1, "when": when or l.get("when", ""), "do": do or l.get("do", "")}
                return False
        self.lessons.append({"turn": turn, "text": t, "when": when, "do": do})
        del self.lessons[:-MAX_LESSONS]          # the oldest give way
        return True

    def drop_lesson(self, number: int) -> bool:
        if 1 <= number <= len(self.lessons):
            del self.lessons[number - 1]
            return True
        return False

    def set_creed(self, turn: int, text: str) -> None:
        t = " ".join((text or "").replace("*", " ").replace("`", " ").split())[:MAX_CREED_LEN]
        if len(t) >= 12:
            self.creed, self.creed_turn = t, turn

    # ------------------------------------------------------------ fact digest
    def findings(self) -> List[str]:
        """What the numbers show.  Computed, never model-written."""
        out: List[str] = []
        r = self.rows
        if len(r) < 3:
            return out
        cuts = rises = cut_up = rise_up = 0
        for a, b, c in zip(r, r[1:], r[2:]):
            # price moved between a and b; its effect shows in c's takings vs b's
            if b["price"] < a["price"] * 0.985:
                cuts += 1
                cut_up += c["takings"] > b["takings"] * 1.03
            elif b["price"] > a["price"] * 1.015:
                rises += 1
                rise_up += c["takings"] >= b["takings"] * 0.97
        if cuts:
            out.append("Price cuts so far: {}. Takings rose after {} of them.".format(cuts, cut_up))
        if rises:
            out.append("Price rises so far: {}. Takings held or rose after {} of them.".format(rises, rise_up))
        sold = [x for x in r if x["sold"] > 0]
        if sold:
            best = max(sold, key=lambda x: x["takings"])
            most = max(sold, key=lambda x: x["sold"])
            out.append("Best takings: {:.0f} PoE on turn {} (price {:.1f}, {:.0f} sold, {} hands).".format(
                best["takings"], best["turn"], best["price"], best["sold"], best["hands"]))
            out.append("Most the city has bought from you in one turn: {:.0f} (turn {}, price {:.1f}).".format(
                most["sold"], most["turn"], most["price"]))
        recent = r[-5:]
        unsold = sum(1 for x in recent if x["made"] > x["sold"] * 1.15 and x["made"] > 0)
        if unsold >= 3:
            out.append("In {} of the last {} turns you made clearly more than you sold.".format(unsold, len(recent)))
        soldout = sum(1 for x in recent if x["made"] > 0 and x["sold"] >= x["made"] * 0.98)
        if soldout >= 3:
            out.append("In {} of the last {} turns everything you made was sold.".format(soldout, len(recent)))
        avg_sold = sum(x["sold"] for x in recent) / float(len(recent))
        stock = r[-1].get("stock", 0.0)
        if stock >= 5 and avg_sold > 0 and stock / avg_sold >= 1.5:
            out.append("Unsold in store now: {:.0f} = {:.1f} turns of sales.".format(
                stock, stock / avg_sold))
        # Hands that made far less than they have shown they can: short of input or of orders.
        rates = [x["made"] / x["hands"] for x in r if x["hands"] > 0 and x["made"] > 0]
        last_row = r[-1]
        if rates and last_row["hands"] > 0:
            could = max(rates) * last_row["hands"]
            if could >= 8 and last_row["made"] < 0.6 * could:
                out.append("Your {} hands made {:.0f} this turn; at your own best rate they make about {:.0f}.".format(
                               last_row["hands"], last_row["made"], could))
        starved = [x["turn"] for x in recent if x.get("note")]
        if starved:
            out.append("On turn(s) {} your hands stood idle for want of inputs ({}).".format(
                ", ".join(str(t) for t in starved), recent[-1].get("note") or next(x["note"] for x in recent if x.get("note"))))
        last = r[-1]
        if last["rival"] is not None and last["price"] > 0:
            gap = 100.0 * (last["price"] - last["rival"]) / last["rival"] if last["rival"] else 0.0
            out.append("Your price is {:+.0f}% against your cheapest rival ({:.1f}).".format(gap, last["rival"]))
        at = self.price_bound()
        if at:
            # A blocker, stated as a fact (docs/AGENT_MEMORY_DESIGN.md, 5.2): first in the list, so the cut to nine keeps it.
            out.insert(0, "Your price of {} is at the {} the plaza allows ({:.1f}): it cannot be {} further.".format(
                at[2], "lowest" if at[0] == "floor" else "highest", at[1], "cut" if at[0] == "floor" else "raised"))
        return out[:9]

    def price_bound(self) -> Optional[tuple]:
        """("floor" | "ceiling", the bound, the good) when the price of the good the memory follows (the house's main
        one) stands on one of the plaza's bounds; else None. Its other goods are not followed here: the gate names
        them when it refuses."""
        last = self.rows[-1] if self.rows else None
        if not last or not last.get("good") or not last.get("price"):
            return None
        try:
            from c1600.sim.resources import price_bounds
            lo, hi = price_bounds(last["good"])
        except KeyError:
            return None
        if last["price"] <= lo * 1.005:
            return ("floor", lo, last["good"])
        if last["price"] >= hi * 0.995:
            return ("ceiling", hi, last["good"])
        return None

    def _spans(self) -> List[List[dict]]:
        """The turns older than the Trend table, cut into the spans shown under "Earlier": never more than
        MAX_CHAPTERS, and no turn left out. The newest are chapters of CHAPTER_SIZE turns. When there are more
        chapters than lines, the older ones fold: the ERA_CHAPTERS-chapter era next before them is one line,
        and all that came before it is one line more. So age costs detail, not the record."""
        old = self.rows[:-TREND_ROWS]
        chapters = [old[i:i + CHAPTER_SIZE] for i in range(0, len(old), CHAPTER_SIZE)]
        if len(chapters) <= MAX_CHAPTERS:
            return chapters
        keep = MAX_CHAPTERS - 2                                   # two lines go to the folded past
        folded, recent = chapters[:-keep], chapters[-keep:]
        eras = [folded[i:i + ERA_CHAPTERS] for i in range(0, len(folded), ERA_CHAPTERS)]   # counted from turn 1: an era
        flat = lambda chs: [r for c in chs for r in c]                                     # keeps its bounds as the run grows
        before = flat([c for e in eras[:-1] for c in e])
        return ([before] if before else []) + [flat(eras[-1])] + recent

    def _chapter_line(self, blk: List[dict]) -> str:
        a, b = blk[0], blk[-1]
        acts = [o["action"].split()[0] for o in self.orders if a["turn"] <= o["turn"] <= b["turn"] and o["applied"]]
        did = ", ".join("{} {}".format(acts.count(v), v) for v in ("HIRE", "FIRE", "PRICE", "DUMP") if acts.count(v)) or "held"
        same = a.get("good") == b.get("good")                 # a span may see the house change its good: two prices of
        price = ("price {:.1f} -> {:.1f}".format(a["price"], b["price"]) if same else     # two goods are not one price moving
                 "price {:.1f} ({}) -> {:.1f} ({})".format(a["price"], a.get("good") or "?", b["price"], b.get("good") or "?"))
        deed = min((d for d in self.deeds if a["turn"] <= d["turn"] <= b["turn"]),
                   key=lambda d: (d["gravity"], d["turn"]), default=None)
        return "Turns {}-{}: hands {} -> {}, {}, takings {:.0f} -> {:.0f}, worth {:,.0f} -> {:,.0f}, rank {} -> {}. Orders: {}.{}".format(
            a["turn"], b["turn"], a["hands"], b["hands"], price, a["takings"], b["takings"],
            a["worth"], b["worth"], a["rank"], b["rank"], did,
            "" if deed is None else " Of note (turn {}): {}.".format(deed["turn"], deed["text"]))

    def chapters(self) -> List[str]:
        """Turns older than the Trend table: one line per span, the older spans longer (_spans)."""
        return [self._chapter_line(blk) for blk in self._spans() if blk]

    def record(self) -> List[str]:
        r = self.rows
        if not r:
            return []
        peak = max(r, key=lambda x: x["worth"])
        flows = [(b["cash"] - a["cash"], b["turn"]) for a, b in zip(r, r[1:])]
        acts = [o["action"].split()[0].upper() for o in self.orders if o["applied"]]
        cuts = sum(1 for o in self.orders if o["applied"] and o["action"].upper().startswith("PRICE") and "-" in o["action"])
        rises = sum(1 for o in self.orders if o["applied"] and o["action"].upper().startswith("PRICE") and "+" in o["action"])
        out = ["{} turns at the helm. Worth {:,.0f} -> {:,.0f} PoE; peak {:,.0f} on turn {}. Rank {} -> {}.".format(
            len(r), r[0]["worth"], r[-1]["worth"], peak["worth"], peak["turn"], r[0]["rank"], r[-1]["rank"])]
        if flows:
            best, worst = max(flows), min(flows)
            out.append("Best turn {:+.0f} PoE (turn {}); worst {:+.0f} (turn {}).".format(best[0], best[1], worst[0], worst[1]))
        out.append("How you have played: {} hirings, {} firings, {} price cuts, {} price rises, {} turns left alone; {} plans made.".format(
            acts.count("HIRE"), acts.count("FIRE"), cuts, rises, acts.count("HOLD"), self.plans_made))
        return out

    # ---------------------------------------------------------------- render
    def trend_table(self, rows: int = TREND_ROWS) -> List[str]:
        r = self.rows[-rows:]
        if not r:
            return []
        lines = ["turn  price  margin   made   sold  unsold  takings  hands    cash    worth  rank  rival  note"]
        for x in r:
            lines.append("{:>4}  {:>5.1f}  {:>6}  {:>5.0f}  {:>5.0f}  {:>6.0f}  {:>7.0f}  {:>5}  {:>6.0f}  {:>7,.0f}  {:>4}  {:>5}  {}".format(
                x["turn"], x["price"], "-" if x.get("margin") is None else "{:+.1f}".format(x["margin"]),
                x["made"], x["sold"], x.get("stock", 0.0), x["takings"], x["hands"], x["cash"], x["worth"], x["rank"],
                "-" if x["rival"] is None else "{:.1f}".format(x["rival"]), x.get("note", "")))
        return lines

    def tabs(self, turn: int) -> List[str]:
        """Lines for the prompt, in a fixed order."""
        L: List[str] = []
        L.append("-- YOUR MEMORY (facts are from {}; lessons, plan and creed are your own) --".format(self.BOOKS))
        if self.creed:
            L.append("Creed (yours, turn {}; a temper, not an order -- it binds you to nothing): {}".format(self.creed_turn, self.creed))
        rec = self.record()
        if rec:
            L.append("Record:")
            L.extend("  " + x for x in rec)
        ch = self.chapters()
        if ch:
            L.append("Earlier:")
            L.extend("  " + x for x in ch)
        tt = self.trend_table()
        if tt:
            L.append(self.TREND_TITLE.format(self.rows[-1].get("good") or "?"))
            L.extend("  " + x for x in tt)
        fnd = self.findings()
        if fnd:
            L.append("What the numbers show:")
            L.extend("  - " + x for x in fnd)
        rv = self.rivals_tab()
        if rv:
            L.append("Your rivals (from what they have posted in the plaza):")
            L.extend("  " + x for x in rv)
        ex = self.expectations_tab()
        if ex:
            L.extend(ex[:1])
            L.extend("  " + x for x in ex[1:])
        ot = self.orders_tab(turn)
        if ot:
            L.append("Your orders of late, by kind (newest first):")
            L.extend(ot)
        if self.lessons:
            L.append("Lessons you have drawn:")
            for i, l in enumerate(self.lessons):
                L.append("  {}. (turn {}) {}".format(i + 1, l["turn"], l["text"]))
                if self.CHECKS_LESSONS:
                    L.append("       ({})".format(self.lesson_support(l)))
        if self.plan:
            L.append("Your plan (set turn {}, kept {} turns): {}".format(self.plan["set"], self.plan["kept"], self.plan["text"]))
        else:
            L.append("Your plan: none yet -- make one this turn.")
        return L

    # ------------------------------------------------------------ reflection
    def reflection_prompt(self, turn: int, persona: str, lang: str) -> str:
        L = [self.HEAD.format(self.name),
             "Character: {}".format(persona),
             "Step back from the daily orders. Below are the facts of your time at the helm.", ""]
        L.extend(self.record()); L.append("")
        L.extend(self.chapters())
        L.append("Trend:"); L.extend(self.trend_table(20)); L.append("")
        L.append("What the numbers show:"); L.extend("- " + x for x in self.findings()); L.append("")
        rv = self.rivals_tab()
        if rv:
            L.append("Your rivals:"); L.extend("- " + x for x in rv); L.append("")
        ex = self.expectations_tab()
        if ex:
            L.extend(ex); L.append("")
        if self.lessons:
            L.append("Lessons you hold now:")
            for i, l in enumerate(self.lessons):
                L.append("{}. {}".format(i + 1, l["text"]))
                if self.CHECKS_LESSONS:
                    L.append("   ({})".format(self.lesson_support(l)))
            for x in self.lessons_refused[-2:]:
                b = x["books"]
                L.append("Refused earlier, the books said otherwise: {} (worth rose after {} of {} times you did it; {} of {} otherwise)".format(
                    x["text"][:110], b["did_up"], b["did"], b["other_up"], b["other"]))
            L.append("")
        es = lang.lower().startswith("span")
        when, do, because = ("CUANDO", "HACER", "PORQUE") if es else ("WHEN", "DO", "BECAUSE")
        L += ["Answer with these lines only, in {}:".format(lang),
              "LESSON: {} <situation> {} <action> {} <what the numbers above showed>   (0 to 2 such lines;".format(when, do, because),
              "        only what the figures above support: name the turns and the figures that show it. State a",
              "        general rule with a threshold taken from your own Trend table, not one turn's exact numbers.",
              "        If the figures show nothing new, write no lesson. Do not restate one you hold. It may be a warning.)",
              "DROP: <number of a lesson above that has proved wrong>   (optional)",
              "        Each lesson at most 40 words.",
              ] + self._lesson_test_help() + [
              "CREED: <one or two sentences, first person, at most 35 words: the kind of man of affairs you are --",
              "        what you value, what you will not do. A temper, not a rule: NO prices, quantities, thresholds",
              "        or 'from now on I will keep X at Y'. Figures belong in lessons and in the plan, which change.>",
              ] + self.REGISTER
        return "\n".join(L)

    def _lesson_test_help(self) -> List[str]:
        if not self.CHECKS_LESSONS:
            return []
        return ["        END each LESSON line with its test, so your books can check it:  [WHEN=<situation> DO=<move>]",
                "        situations: " + "; ".join("{} = {}".format(k, v) for k, v in self.LESSON_WHEN.items()),
                "        moves: " + "; ".join("{} = {}".format(k, v) for k, v in self.LESSON_DO.items()),
                "        The tag is only for the books: in the lesson itself write the situation and the move in",
                "        plain Spanish, never these code words. The books count how often worth then grew more than",
                "        your usual over {} turns when you did that, and when you did otherwise. A lesson the".format(self.LESSON_HORIZON),
                "        books contradict is not filed."]

    def apply_reflection(self, turn: int, raw: str) -> Dict[str, Any]:
        added, dropped, creed = [], [], False
        drops = []
        for line in (raw or "").splitlines():
            s = line.strip().strip("*").strip()
            up = s.upper()
            if up.startswith("DROP:"):
                digits = "".join(ch for ch in s[5:] if ch.isdigit())
                if digits:
                    drops.append(int(digits))
            elif up.startswith("LESSON:"):
                added.append(s[7:].strip())
            elif up.startswith("CREED:"):
                self.set_creed(turn, s[6:].strip()); creed = True
        for n in sorted(set(drops), reverse=True):      # before adding, so numbers match what was shown
            if self.drop_lesson(n):
                dropped.append(n)
        before = len(self.lessons_refused)
        kept = [t for t in added[:2] if self.add_lesson(turn, t)]
        self.reflections += 1
        return {"lessons_added": kept, "lessons_dropped": dropped, "creed": creed,
                "lessons_refused": len(self.lessons_refused) - before}

    def offline_reflection(self, turn: int) -> str:
        """No model: turn the computed findings into lessons, so the tab is never empty."""
        out = []
        r = self.rows
        cuts = [f for f in self.findings() if f.startswith("Price cuts")]
        if cuts and "rose after 0" in cuts[0]:
            out.append("LESSON: CUANDO se acumulen existencias HACER menos piezas antes que bajar el precio PORQUE ninguna rebaja ha subido hasta ahora lo cobrado [WHEN=GLUT DO=FIRE]")
        if r and len(r) >= 5 and all(x["made"] > 0 and x["sold"] >= x["made"] * 0.98 for x in r[-5:]):
            out.append("LESSON: CUANDO todo lo hecho se venda cinco vueltas seguidas HACER más oficiales o subir el precio PORQUE los compradores pedían más de lo fabricado [WHEN=SOLD_OUT DO=HIRE]")
        out.append("CREED: Llevo esta casa por lo que dicen los libros de cuentas, no por lo que se murmura en la plaza.")
        return "\n".join(out)

    def to_dict(self) -> dict:
        return {"kind": type(self).__name__, "name": self.name, "rows": self.rows, "orders": self.orders,
                "plan": self.plan, "plans_made": self.plans_made, "lessons": self.lessons, "creed": self.creed,
                "creed_turn": self.creed_turn, "expectations": self.expectations,
                "lessons_refused": self.lessons_refused, "reflections": self.reflections,
                "calendar_seen": self.calendar_seen, "calendar_quiet": self.calendar_quiet, "deeds": self.deeds}

    @classmethod
    def from_dict(cls, d: dict) -> "HouseMemory":
        """The inverse of to_dict. Unknown or missing keys keep their defaults, so a file written by an older
        version still loads; the lists are copied, not shared with the dict."""
        m = cls(str(d.get("name", "")))
        for key in ("rows", "orders", "lessons", "expectations", "lessons_refused", "calendar_quiet", "deeds"):
            v = d.get(key)
            if isinstance(v, list):
                setattr(m, key, [dict(x) if isinstance(x, dict) else x for x in v])
        if isinstance(d.get("plan"), dict):
            m.plan = dict(d["plan"])
        if isinstance(d.get("calendar_seen"), dict):
            m.calendar_seen = {str(k): int(v) for k, v in d["calendar_seen"].items()}
        m.creed = str(d.get("creed") or "")
        for key in ("plans_made", "creed_turn", "reflections"):
            setattr(m, key, int(d.get(key) or 0))
        return m


class OfficeMemory(HouseMemory):
    """Memory of an office-holder (the Governor). Same tabs, same owners, same caps as a
    house: only the facts differ -- the city's books instead of a counting-house's."""
    BOOKS = "the books of the Real Hacienda"
    TREND_TITLE = "Trend (the city and the treasury):"
    HEAD = "You are {}, Governor of Cartagena de Indias for the Crown, c. 1600."
    CHECKS_LESSONS = False        # the house vocabulary of situations and moves does not fit an office
    REGISTER = ["Write as a Crown officer in a Spanish port of the Indies, c. 1600: sober and exact, in rates,",
                "pesos and head counts. Your lessons are about governing -- the alcabala, the situado, what you",
                "spend and on what, the treasury, the city's contentment -- never about running a workshop.",
                "No prayers, oaths or talk of glory. Say pesos, never PoE; vuelta, never turno."]

    def observe_office(self, turn: int, tax: float, revenue: float, customs: float, spend: float,
                       treasury: float, happiness: float, population: int, idle: int, bankrupt: int,
                       petitions: int) -> None:
        if self.rows and self.rows[-1]["turn"] == turn:
            return
        self.rows.append({"turn": turn, "good": None, "tax": round(tax, 4), "revenue": round(revenue, 1),
                          "customs": round(customs, 1), "spend": round(spend, 1), "treasury": round(treasury, 1),
                          "happy": round(happiness, 3), "pop": population, "idle": idle, "bankrupt": bankrupt,
                          "petitions": petitions})

    def close_last_order(self) -> None:
        if not self._own_last() or self._own_last()["outcome"] or len(self.rows) < 2:
            return
        a, b = self.rows[-2], self.rows[-1]
        self._own_last()["outcome"] = "then: tax takings {:.0f} (before {:.0f}), treasury {:+.0f}, contentment {:.2f} -> {:.2f}".format(
            b["revenue"], a["revenue"], b["treasury"] - a["treasury"], a["happy"], b["happy"])

    def _since(self, kind: str, passed: List[dict]) -> str:
        """An office's orders are judged by the city's books the turn after: what `close_last_order` wrote.  It is the
        whole city's turn, so it is shown once, under the last order of that turn, not under each."""
        then = str(passed[-1].get("outcome") or "")
        return "" if not then else " After T{}: {}.".format(passed[-1]["turn"], then.split(": ", 1)[-1])

    def wake_reasons(self, turn: int, every: int = 3) -> List[str]:
        if not self.orders:
            return ["you have given no order yet"]
        last, r = self._own_last(), self.rows
        since = turn - last["turn"]
        why: List[str] = []
        if since >= max(1, every):
            why.append("{} turns since your last order".format(since))
        if since >= 1 and not last["applied"] and (last.get("lack") or {}).get("what") != "price_bound":
            # A price already on the plaza's bound is no news the next turn: the finding says so at its next decision.
            why.append("your last order was refused")
        if len(r) >= 2 and since >= 1:
            now, prev = r[-1], r[-2]
            if now["petitions"] > prev["petitions"]:
                why.append("a new petition has reached you")
            if prev["treasury"] > 0 and now["treasury"] < 0.8 * prev["treasury"]:
                why.append("the treasury fell {:.0f} PoE in one turn".format(prev["treasury"] - now["treasury"]))
            if now["bankrupt"] > prev["bankrupt"]:
                why.append("a house has failed")
            if now["happy"] < 0.40 <= prev["happy"]:
                why.append("the city has turned angry")
        return why

    def findings(self) -> List[str]:
        r, out = self.rows, []
        if len(r) < 3:
            return out
        moves = [(a, b) for a, b in zip(r, r[1:]) if abs(b["tax"] - a["tax"]) > 1e-4]
        cuts = [(a, b) for a, b in moves if b["tax"] < a["tax"]]
        rises = [(a, b) for a, b in moves if b["tax"] > a["tax"]]
        def after(pairs, up):
            n = 0
            for a, b in pairs:
                later = next((x for x in r if x["turn"] == b["turn"] + 2), None)
                n += bool(later and ((later["revenue"] > a["revenue"]) == up))
            return n
        if cuts:
            out.append("Tax cuts so far: {}. Tax takings were higher two turns later after {} of them.".format(len(cuts), after(cuts, True)))
        if rises:
            out.append("Tax rises so far: {}. Tax takings were higher two turns later after {} of them.".format(len(rises), after(rises, True)))
        recent = r[-5:]
        inc = sum(x["revenue"] + x["customs"] for x in recent) / len(recent)
        out.append("Last {} turns, per turn: alcabala {:.0f}, customs {:.0f}, spent {:.0f}.".format(
            len(recent), sum(x["revenue"] for x in recent) / len(recent), sum(x["customs"] for x in recent) / len(recent),
            sum(x["spend"] for x in recent) / len(recent)))
        out.append("Treasury {:+.0f} PoE over the last {} turns. Contentment {:.2f} -> {:.2f}. Free to hire {} -> {}.".format(
            r[-1]["treasury"] - recent[0]["treasury"], len(recent), recent[0]["happy"], r[-1]["happy"], recent[0]["idle"], r[-1]["idle"]))
        return out

    def _chapter_line(self, blk: List[dict]) -> str:
        a, b = blk[0], blk[-1]
        return "Turns {}-{}: tax {:.1%} -> {:.1%}, treasury {:,.0f} -> {:,.0f}, contentment {:.2f} -> {:.2f}, failed houses {} -> {}.".format(
            a["turn"], b["turn"], a["tax"], b["tax"], a["treasury"], b["treasury"], a["happy"], b["happy"], a["bankrupt"], b["bankrupt"])

    def record(self) -> List[str]:
        r = self.rows
        if not r:
            return []
        acts = [o["action"].split()[0].upper() for o in self.orders if o["applied"]]
        return ["{} turns in office. Treasury {:,.0f} -> {:,.0f} PoE. Population {:,} -> {:,}. Failed houses {} -> {}.".format(
                    len(r), r[0]["treasury"], r[-1]["treasury"], r[0]["pop"], r[-1]["pop"], r[0]["bankrupt"], r[-1]["bankrupt"]),
                "How you have governed: {} tax orders, {} tariff orders, {} spending orders, {} petitions denied, {} turns left alone; {} plans made.".format(
                    acts.count("TAX"), acts.count("TARIFF"), acts.count("SPEND"), acts.count("DENY"), acts.count("HOLD"), self.plans_made)]

    def trend_table(self, rows: int = TREND_ROWS) -> List[str]:
        r = self.rows[-rows:]
        if not r:
            return []
        lines = ["turn    tax  alcabala  customs  spent  treasury  content  people   free  failed  petitions"]
        for x in r:
            lines.append("{:>4}  {:>5.1%}  {:>8.0f}  {:>7.0f}  {:>5.0f}  {:>8,.0f}  {:>7.2f}  {:>6,}  {:>5,}  {:>6}  {:>9}".format(
                x["turn"], x["tax"], x["revenue"], x["customs"], x["spend"], x["treasury"], x["happy"], x["pop"], x["idle"],
                x["bankrupt"], x["petitions"]))
        return lines

    def rivals_tab(self, limit: int = 3) -> List[str]:
        return []

    def record_expectation(self, turn: int, text: str) -> None:
        return None

    def offline_reflection(self, turn: int) -> str:
        return "CREED: Gobierno por las cuentas de la Real Hacienda y el sosiego de la ciudad, no por el ruego del último que llega."


def memory_from_dict(d: dict) -> HouseMemory:
    """Rebuild a memory of the right kind (a house's or the Governor's) from what to_dict wrote."""
    cls = OfficeMemory if d.get("kind") == "OfficeMemory" else HouseMemory
    return cls.from_dict(d)
