# -*- coding: utf-8 -*-
"""
cerebro/house_memory.py -- what a model-driven house remembers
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

from typing import Any, Dict, List, Optional

TREND_ROWS     = 10    # turns shown in the Trend table
CHAPTER_SIZE   = 10    # turns folded into one chapter line
MAX_CHAPTERS   = 6
MAX_LESSONS    = 6
MAX_LESSON_LEN = 170
MAX_CREED_LEN  = 220
MAX_PLAN_LEN   = 260
ORDERS_SHOWN   = 5


class HouseMemory:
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

    # ------------------------------------------------------------------ facts
    def observe(self, turn: int, good: Optional[str], price: float, made: float, sold: float,
                takings: float, hands: int, cash: float, worth: float, rank: int,
                rival_price: Optional[float], note: str = "") -> None:
        if self.rows and self.rows[-1]["turn"] == turn:
            return
        self.rows.append({"turn": turn, "good": good, "price": round(price, 2), "made": round(made, 1),
                          "sold": round(sold, 1), "takings": round(takings, 1), "hands": hands,
                          "cash": round(cash, 1), "worth": round(worth, 1), "rank": rank,
                          "rival": None if rival_price is None else round(rival_price, 2),
                          "note": note[:40]})

    def record_order(self, turn: int, action: str, applied: bool, result: str) -> None:
        self.orders.append({"turn": turn, "action": action, "applied": applied, "result": result, "outcome": ""})

    def close_last_order(self) -> None:
        """Fill in what happened the turn after the most recent order."""
        if not self.orders or self.orders[-1]["outcome"] or len(self.rows) < 2:
            return
        before, after = self.rows[-2], self.rows[-1]
        self.orders[-1]["outcome"] = "then: sold {:.0f} for {:.0f} PoE (before {:.0f}), cash {:+.0f}, hands {} -> {}".format(
            after["sold"], after["takings"], before["takings"], after["cash"] - before["cash"],
            before["hands"], after["hands"])

    # ---------------------------------------------------------------- opinion
    def set_plan(self, turn: int, text: str) -> str:
        """Returns "kept" or "new".  A plan reading KEEP (or identical) is kept."""
        t = (text or "").strip()
        if self.plan and (not t or t.upper().startswith("KEEP") or t == self.plan["text"]):
            self.plan["kept"] += 1
            return "kept"
        if not t or t.upper().startswith("KEEP"):
            return "kept"
        self.plan = {"set": turn, "text": t[:MAX_PLAN_LEN], "kept": 0}
        self.plans_made += 1
        return "new"

    def add_lesson(self, turn: int, text: str) -> bool:
        t = " ".join((text or "").split())[:MAX_LESSON_LEN]
        if len(t) < 12 or any(t.lower() == l["text"].lower() for l in self.lessons):
            return False
        self.lessons.append({"turn": turn, "text": t})
        del self.lessons[:-MAX_LESSONS]          # the oldest give way
        return True

    def drop_lesson(self, number: int) -> bool:
        if 1 <= number <= len(self.lessons):
            del self.lessons[number - 1]
            return True
        return False

    def set_creed(self, turn: int, text: str) -> None:
        t = " ".join((text or "").split())[:MAX_CREED_LEN]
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
        starved = [x["turn"] for x in recent if x.get("note")]
        if starved:
            out.append("On turn(s) {} your hands stood idle for want of inputs ({}): more hands will not help until inputs arrive.".format(
                ", ".join(str(t) for t in starved), recent[-1].get("note") or next(x["note"] for x in recent if x.get("note"))))
        last = r[-1]
        if last["rival"] is not None and last["price"] > 0:
            gap = 100.0 * (last["price"] - last["rival"]) / last["rival"] if last["rival"] else 0.0
            out.append("Your price is {:+.0f}% against your cheapest rival ({:.1f}).".format(gap, last["rival"]))
        return out[:7]

    def chapters(self) -> List[str]:
        """Turns older than the Trend table, one line per block."""
        old = self.rows[:-TREND_ROWS]
        lines = []
        for i in range(0, len(old), CHAPTER_SIZE):
            blk = old[i:i + CHAPTER_SIZE]
            if not blk:
                continue
            a, b = blk[0], blk[-1]
            acts = [o["action"].split()[0] for o in self.orders if a["turn"] <= o["turn"] <= b["turn"] and o["applied"]]
            did = ", ".join("{} {}".format(acts.count(v), v) for v in ("HIRE", "FIRE", "PRICE", "DUMP") if acts.count(v)) or "held"
            lines.append("Turns {}-{}: hands {} -> {}, price {:.1f} -> {:.1f}, takings {:.0f} -> {:.0f}, worth {:,.0f} -> {:,.0f}, rank {} -> {}. Orders: {}.".format(
                a["turn"], b["turn"], a["hands"], b["hands"], a["price"], b["price"], a["takings"], b["takings"],
                a["worth"], b["worth"], a["rank"], b["rank"], did))
        return lines[-MAX_CHAPTERS:]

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
        lines = ["turn  price   made   sold  takings  hands    cash    worth  rank  rival  note"]
        for x in r:
            lines.append("{:>4}  {:>5.1f}  {:>5.0f}  {:>5.0f}  {:>7.0f}  {:>5}  {:>6.0f}  {:>7,.0f}  {:>4}  {:>5}  {}".format(
                x["turn"], x["price"], x["made"], x["sold"], x["takings"], x["hands"], x["cash"], x["worth"], x["rank"],
                "-" if x["rival"] is None else "{:.1f}".format(x["rival"]), x.get("note", "")))
        return lines

    def tabs(self, turn: int) -> List[str]:
        """Lines for the prompt, in a fixed order."""
        L: List[str] = []
        L.append("-- YOUR MEMORY (facts are from the house's books; lessons, plan and creed are your own) --")
        if self.creed:
            L.append("Creed (yours, turn {}): {}".format(self.creed_turn, self.creed))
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
            L.append("Trend (your good: {}):".format(self.rows[-1].get("good") or "?"))
            L.extend("  " + x for x in tt)
        fnd = self.findings()
        if fnd:
            L.append("What the numbers show:")
            L.extend("  - " + x for x in fnd)
        if self.orders:
            L.append("Your last orders:")
            for o in self.orders[-ORDERS_SHOWN:]:
                L.append("  T{} {} -> {} ({}). {}".format(o["turn"], o["action"], "done" if o["applied"] else "REFUSED",
                                                          o["result"], o["outcome"]))
        if self.lessons:
            L.append("Lessons you have drawn:")
            L.extend("  {}. (turn {}) {}".format(i + 1, l["turn"], l["text"]) for i, l in enumerate(self.lessons))
        if self.plan:
            L.append("Your plan (set turn {}, kept {} turns): {}".format(self.plan["set"], self.plan["kept"], self.plan["text"]))
        else:
            L.append("Your plan: none yet -- make one this turn.")
        return L

    # ------------------------------------------------------------ reflection
    def reflection_prompt(self, turn: int, persona: str, lang: str) -> str:
        L = ["You are the head of the trading house {} in Cartagena de Indias, c. 1600.".format(self.name),
             "Character: {}".format(persona),
             "Step back from the daily orders. Below are the facts of your time at the helm.", ""]
        L.extend(self.record()); L.append("")
        L.extend(self.chapters())
        L.append("Trend:"); L.extend(self.trend_table(20)); L.append("")
        L.append("What the numbers show:"); L.extend("- " + x for x in self.findings()); L.append("")
        if self.lessons:
            L.append("Lessons you hold now:")
            L.extend("{}. {}".format(i + 1, l["text"]) for i, l in enumerate(self.lessons))
            L.append("")
        L += ["Answer with these lines only, in {}:".format(lang),
              "LESSON: WHEN <situation> DO <action> BECAUSE <what the numbers above showed>   (0 to 2 such lines;",
              "        only lessons the figures support; name prices, head counts or takings)",
              "DROP: <number of a lesson above that has proved wrong>   (optional)",
              "CREED: <at most two sentences, first person: how you mean to run this house from here>"]
        return "\n".join(L)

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
        kept = [t for t in added[:2] if self.add_lesson(turn, t)]
        self.reflections += 1
        return {"lessons_added": kept, "lessons_dropped": dropped, "creed": creed}

    def offline_reflection(self, turn: int) -> str:
        """No model: turn the computed findings into lessons, so the tab is never empty."""
        out = []
        r = self.rows
        cuts = [f for f in self.findings() if f.startswith("Price cuts")]
        if cuts and "rose after 0" in cuts[0]:
            out.append("LESSON: WHEN stock piles up DO make less rather than cut the price BECAUSE no price cut so far raised takings")
        if r and len(r) >= 5 and all(x["made"] > 0 and x["sold"] >= x["made"] * 0.98 for x in r[-5:]):
            out.append("LESSON: WHEN everything sells five turns running DO hire or raise the price BECAUSE buyers wanted more than was made")
        out.append("CREED: Llevo esta casa por lo que dicen los libros, no por lo que dice la plaza.")
        return "\n".join(out)

    def to_dict(self) -> dict:
        return {"name": self.name, "rows": self.rows, "orders": self.orders, "plan": self.plan,
                "plans_made": self.plans_made, "lessons": self.lessons, "creed": self.creed,
                "reflections": self.reflections}
