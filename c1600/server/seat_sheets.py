"""c1600/server/seat_sheets.py -- the seat's sheets as data (docs/view/SEAT_UI_PLAN.md, stage S4).

What the brain reads as lines of English text, the person's screen lays out from the same record: the family
(the turn log's `people`), the dealings with each other house (`relations`), and the books' projection (the
table agent_actions.options writes). Nothing here decides anything and nothing is written back: these are
readers. The words are Spanish, as the rest of the seat's screen.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional

from c1600.server import seat_cards
from c1600.sim import config

GOVERNOR = "El Gobernador"

# The record between two houses, count by count: (key in the pair's `by`, what the count is). The order is the
# sheet's order. A key the list does not know is shown under its own name, so a new kind of dealing is never lost.
COUNTS = (
    ("wrote", "cartas escritas"), ("accepted", "ofertas aceptadas a la otra casa"), ("rejected", "ofertas rechazadas a la otra casa"),
    ("married_into", "bodas en la otra casa"),
    ("lent", "préstamos concedidos"), ("repaid", "deudas pagadas"), ("defaulted", "deudas sin pagar"),
    ("gave_gift", "regalos"), ("forgave", "deudas perdonadas"), ("demanded", "deudas reclamadas ante el Gobernador"),
    ("denounced", "denuncias"), ("accused_falsely", "denuncias falsas"), ("voted_for", "votos en el Cabildo por la otra casa"),
    ("joined_guild", "gremios compartidos"), ("broke_floor", "veces que rompió el precio del gremio"), ("left_guild", "veces que dejó el gremio"),
    ("was_expelled", "veces expulsada del gremio"), ("spied_on", "averiguaciones sobre la otra casa"),
    ("told_true", "noticias ciertas"), ("told_false", "noticias falsas"),
    ("petitioned", "peticiones"), ("granted", "peticiones concedidas"), ("granted_in_part", "concedidas en parte"),
    ("denied", "peticiones negadas"), ("ruined", "quiebras"),
)

# The head's temper, as the people's book names it, in the screen's words.
# The same, said of the house ("Tipo de casa"), which is what it describes while a steward keeps it.
HOUSE_KIND = {"Aggressive Speculator": "especuladora audaz", "Cautious Merchant": "mercader prudente",
              "Efficient Producer": "productora aplicada", "Smuggler": "contrabandista", "Royal Monopolist": "monopolista del Rey",
              "Grande Hacienda": "gran hacienda", "Pequeño Agricultor": "de pequeños labradores"}
TEMPER = {"Aggressive Speculator": "especulador audaz", "Cautious Merchant": "mercader prudente",
          "Efficient Producer": "productor aplicado", "Smuggler": "contrabandista", "Royal Monopolist": "monopolista del Rey",
          "Grande Hacienda": "gran hacendado", "Pequeño Agricultor": "pequeño labrador"}


def temper(t: Any) -> str:
    return TEMPER.get(str(t or ""), str(t or ""))


def family(people: Optional[dict], name: str) -> Optional[Dict[str, Any]]:
    """The house's own family and its blood and name, from the turn log's `people`. Its own truth is the
    house's to see (people.calidad_lines gives the brain the same)."""
    hh = (people or {}).get("households") or {}
    h = hh.get(name)
    if not h or not h.get("head"):
        return None
    hd, priv, pr = h["head"], h.get("private") or {}, h.get("probanza")
    blood = None
    if h.get("nacion"):
        blood = {"nacion": h["nacion"], "fama": h.get("fama", "limpio"), "linaje": priv.get("linaje") or "",
                 "secreto": bool(priv.get("secreto")), "forged": bool(priv.get("forged")),
                 "probanza": {"status": pr.get("status"), "due": pr.get("due")} if pr else None,
                 "kin": [{"name": k, "nacion": hh[k].get("nacion"), "fama": hh[k].get("fama")}
                         for k in h.get("kin") or [] if k in hh and hh[k].get("nacion")],
                 "cost": float(config.PROBANZA_COST), "turns": int(config.PROBANZA_TURNS),
                 "bribe_min": float(config.PROBANZA_BRIBE_MIN)}
    return {"year": int((people or {}).get("year", 0) or 0), "turns_per_year": int(config.TURNS_PER_YEAR),
            "surname": h.get("surname", ""), "title": h.get("title", ""), "steward": bool(h.get("steward")),
            "successions": int(h.get("successions", 0) or 0),
            "head": {"name": hd.get("name", ""), "age": hd.get("age", ""), "temper": temper(hd.get("temper")),
                     "kind": HOUSE_KIND.get(str(hd.get("temper") or ""), temper(hd.get("temper")))},
            "spouse": {"name": h["spouse"].get("name", ""), "age": h["spouse"].get("age", "")} if h.get("spouse") else None,
            "children": [{"name": c.get("name", ""), "sex": c.get("sex", ""), "age": c.get("age", ""),
                          "married": bool(c.get("married"))} for c in h.get("children") or []],
            "married_out": [{"name": x.get("name", ""), "into": x.get("into", "")} for x in h.get("married_out") or []],
            "kin": list(h.get("kin") or []), "blood": blood}


def record(relations: Optional[dict], name: str, events: int = 4) -> List[Dict[str, Any]]:
    """The record between the house and every other it has dealt with, the most recent first: each count once
    for each side, and the last things written. From the turn log's `relations`; every pair, not the few the
    briefing has room for."""
    mine = [p for p in (relations or {}).values() if name in (p.get("a"), p.get("b"))]
    mine.sort(key=lambda p: -(p["events"][-1]["turn"] if p.get("events") else p.get("since", 0)))
    out = []
    for p in mine:
        other = p["b"] if p["a"] == name else p["a"]
        me, them = (p.get("by") or {}).get(name, {}), (p.get("by") or {}).get(other, {})
        offers = lambda d: int(sum(v for k, v in d.items() if k.startswith("offered_")))
        rows = []
        if offers(me) or offers(them):
            rows.append({"what": "ofertas hechas", "mine": offers(me), "theirs": offers(them)})
        known = set()
        for key, what in COUNTS:
            known.add(key)
            if me.get(key) or them.get(key):
                rows.append({"what": what, "mine": int(me.get(key, 0)), "theirs": int(them.get(key, 0))})
        for key in sorted(set(me) | set(them)):
            if key not in known and not key.startswith("offered_") and (me.get(key) or them.get(key)):
                rows.append({"what": key.replace("_", " "), "mine": int(me.get(key, 0)), "theirs": int(them.get(key, 0))})
        # The record is written when the turn runs, with the turn that opens then: an act of the vuelta 40 is in the
        # log of the 41.  The page dates it as the book of orders and the report do: the vuelta it was done in.
        last = [{"turn": max(1, int(e.get("turn") or 1) - 1), "mine": e.get("by") == name, "text": seat_cards.terms_es(e.get("text", "")),
                 "said": seat_cards.history_es(e.get("text", ""), e.get("by") == name, other, name)}       # the line whole, as the page tells it
                for e in (p.get("events") or [])[-max(1, events):]]
        if not rows and not last and not p.get("kin") and not p.get("deals") and not p.get("guild_turns"):
            continue
        out.append({"other": other, "since": p.get("since"), "kin": bool(p.get("kin")), "deals": int(p.get("deals", 0) or 0),
                    "guild_turns": int(p.get("guild_turns", 0) or 0), "rows": rows, "last": last[::-1]})
    return out


# A row of the table: the move, six figures, then what options() may add (a note in brackets) and what the brain's
# seen_before adds to a "rivals answer" row ("2 of your 6 cuts"). The heading may carry seen_before's extra column.
_ROW = re.compile(r"^  (.+?)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+([+-]\d+)\s+(-?\d+)\s+(\S+)"
                  r"(?:\s+\((.*?)\))?(?:\s+(\d+) of your (\d+) (?:cuts|rises))?\s*$")
_NOT = re.compile(r"^  (.+?)\s+not possible: (.*)$")
_HEAD = re.compile(r"^\s*move\s+made\s+sold\s+takings\s+cash change\s+unsold at end\s+hands(\s+rivals did so before)?\s*$")


def _move(label: str) -> str:
    """The projection's move in the screen's words: "PRICE clothing -10%" -> "Bajar el precio de la ropa un 10 %"."""
    s = label.strip()
    m = re.match(r"^PRICE (\S+) ([+-])(\d+)%$", s)
    if m:
        return "{} el precio {} un {} %".format("Bajar" if m.group(2) == "-" else "Subir", seat_cards.de(seat_cards.good(m.group(1))), m.group(3))
    m = re.match(r"^\.\.\.and rivals (cut|raise) (\d+)% too$", s)
    if m:
        return "…y si los rivales también lo {}".format("bajan" if m.group(1) == "cut" else "suben")
    m = re.match(r"^(HIRE|FIRE) (\d+) (.+)$", s)
    if m:
        return "{} {} brazos {}".format("Tomar" if m.group(1) == "HIRE" else "Despedir", m.group(2), seat_cards.en(m.group(3)))
    return {"change nothing": "No cambiar nada", "(projection failed)": "(la cuenta no salió)"}.get(s, s)


def projection(lines: Optional[List[str]]) -> Optional[Dict[str, Any]]:
    """The books' projection as rows. agent_actions.options writes it as a table of text for the brain; this
    reads that table back (the same columns tools/agent_quiz.py reads). None when the table is not there or its
    heading is not the one known, so a change of the table shows as a missing sheet, never as wrong figures."""
    lines = [str(x) for x in lines or []]
    at = next((i for i, l in enumerate(lines) if _HEAD.match(l)), None)
    if at is None:
        return None
    m = re.search(r"next (\d+) turns", " ".join(lines[:at]))
    rows = []
    for l in lines[at + 1:]:
        if not l.strip():
            continue
        no, ok = _NOT.match(l), _ROW.match(l)
        label = (no or ok).group(1) if (no or ok) else l.strip()
        row: Dict[str, Any] = {"move": _move(label), "answer": label.strip().startswith("...")}
        if no:
            row["no"] = seat_cards.person(no.group(2))
        elif ok:
            row.update(made=int(ok.group(2)), sold=int(ok.group(3)), takings=int(ok.group(4)), cash=int(ok.group(5)),
                       unsold=int(ok.group(6)), hands=ok.group(7), note=seat_cards.note_es(ok.group(8) or ""))
            if ok.group(9):                                # how often the rivals have in fact answered so
                row["followed"] = [int(ok.group(9)), int(ok.group(10))]
        else:
            row["no"] = ""
        rows.append(row)
    return {"horizon": int(m.group(1)) if m else None, "rows": rows}


# ---- A works' standing (docs/view/SEAT_STORY_PLAN.md, T1) ----------------------------------------------------------------

def _f(x: Any) -> Optional[float]:
    try:
        return None if x is None else round(float(x), 2)
    except (TypeError, ValueError):
        return None


def standing(me: Optional[dict], trades: Optional[List[dict]], prices: Optional[Dict[str, Any]],
             table: Optional[List[Optional[dict]]], uses_makes: Optional[List[tuple]] = None,
             before: Optional[dict] = None, events: Optional[List[dict]] = None) -> List[Dict[str, Any]]:
    """Each works of the seat's own house as its sheet shows it: what came in, what the hands did against what they
    could, what went out, the price asked beside the plaza's, what is set to stay, and in a line why it stood idle.

    Read from records the game already keeps and never from the orders' text: `me` is the house's row of the turn log,
    `trades` the turn's trades, `prices` the plaza's price of each good, and `table` one row for each building from the
    books of the orders layer (`agent_actions.buildings_table`, with the works' `wage` added; None for a building that
    makes nothing).  `uses_makes` gives each building's input and output good.  One entry for each building, in the
    house's own order.  The wage is the house's own figure; `cost` and `margin` are worked out here (the input a piece
    takes at the price paid or the plaza's, and the wage shared over the pieces), so the page marks them as estimates.
    The stock is the house's one store: two works of one good read the same stock.  `before` is the house's row of
    the turn before and `events` the turn's political events (a seizure): with them each works gets `store`, its
    input and its output through the turn step by step (store_steps)."""
    me, prices, out = me or {}, prices or {}, []
    name, store, sold = me.get("name"), me.get("inventory") or {}, me.get("sold_last_turn") or {}
    for i, b in enumerate(me.get("buildings") or []):
        row = (table[i] if table and i < len(table) else None) or {}
        uses, makes = (uses_makes[i] if uses_makes and i < len(uses_makes) else (None, None))
        makes = makes or row.get("makes")
        ask = _f((b.get("ask_prices") or {}).get(makes)) if makes else None
        fixed = _f((b.get("player_price_targets") or {}).get(makes)) if makes else None
        ask = fixed if fixed is not None else ask                     # a price the house fixed is the price it asks: the works sells at it
        plaza = {"makes": _f(prices.get(makes)), "uses": _f(prices.get(uses))}
        got = [t for t in trades or [] if t.get("seller") == name and t.get("resource") == makes] if makes else []
        paid = [t for t in trades or [] if t.get("buyer") == name and t.get("resource") == uses] if uses else []
        q_out, q_in = sum(float(t.get("qty") or 0) for t in got), sum(float(t.get("qty") or 0) for t in paid)
        takings = sum(float(t.get("qty") or 0) * float(t.get("price") or 0) for t in got)
        spent = sum(float(t.get("qty") or 0) * float(t.get("price") or 0) for t in paid)
        try:
            per = float(str(row.get("takes") or "").split()[0])
        except (IndexError, ValueError):
            per = 0.0
        hands, made, can = int(b.get("workers") or 0), float(row.get("made") or 0.0), row.get("can_make")
        books = {"can_make": can, "enough_for": row.get("enough_for")}    # the orders layer's own row: what its gate on taking hands compares
        real = row.get("real") or {}
        if real:                                                          # what the works makes with the tools the house holds
            can, per = real["can_make"], real["takes"]
        fed = real["enough_for"] if real and real.get("enough_for") is not None else row.get("enough_for")
        wage = _f(row.get("wage"))
        pieces = made or (can or 0)
        in_price = (spent / q_in) if q_in else plaza["uses"]
        cost = cost_in = cost_wage = None
        if makes and pieces and wage is not None and (not per or in_price is not None):
            cost_in, cost_wage = round(per * (in_price or 0.0), 2), round(wage / pieces, 2)
            cost = round(per * (in_price or 0.0) + wage / pieces, 2)
        inp = (b.get("player_input_orders") or {}).get(uses) if uses else None
        w = {"uses": uses, "makes": makes, "hands": hands, "room": int(b.get("capacity_top") or 0),
             "made": round(made, 1), "can_make": can, "takes": round(per, 2) if per else None,
             "on_hand": _f(row.get("on_hand")), "enough_for": fed, "books": books,
             "tools": {"held": real.get("tools"), "mult": real.get("mult")} if real else None,
             "skill": row.get("skill"), "quality": row.get("quality"),
             "cost_in": cost_in, "cost_wage": cost_wage, "in_price": _f(in_price),
             "left": round(takings - (wage or 0.0) - spent, 1) if makes else None,     # what the turn left: takings, less the wages and the input bought
             "stock": _f(store.get(makes)) if makes else None,
             "sold": round(q_out or float(sold.get(makes) or 0.0), 1) if makes else None, "takings": round(takings, 1),
             "bought": round(q_in, 1), "paid": _f(spent / q_in) if q_in else None,
             "ask": ask, "plaza": plaza, "wage": wage, "cost": cost,
             "margin": round(ask - cost, 2) if ask is not None and cost is not None else None,
             "set": {"price": _f((b.get("player_price_targets") or {}).get(makes)) if makes else None,
                     "hands": b.get("player_worker_target"),
                     "input": {"stock": _f(inp.get("stock")), "max_price": _f(inp.get("max_price"))} if isinstance(inp, dict) else None},
             "used": row.get("used"), "repair": _work(b.get("works"), prices, trades),
             "condition": b.get("condition")}
        took = _seized(events, name)
        used = made * per                                             # the input the turn's pieces took...
        if real and before is not None:                               # ...with the tools held when the work was done, in whole batches
            then = 1.0 + float(config.TOOLS_BONUS_MAX) * min(float((before.get("inventory") or {}).get("tools") or 0.0) / max(1, int(config.TOOLS_SATURATION_QTY)), 1.0)
            used = made * per * float(real.get("mult") or 1.0) / then
            if real.get("batch_in"):                                  # a batch gives its pieces less the fraction: the fewest batches that give so many
                used = math.ceil(used / real["batch_in"] - 1e-9) * real["batch_in"]
        w["seized"] = round(took.get(uses, 0.0), 1) if uses else 0.0
        w["store"] = None if before is None else {
            "uses": store_steps(uses, (before.get("inventory") or {}).get(uses), store.get(uses), took.get(uses, 0.0), bought=q_in, used=used) if uses else None,
            "makes": store_steps(makes, (before.get("inventory") or {}).get(makes), store.get(makes), took.get(makes, 0.0), made=made, sold=q_out) if makes else None}
        w["idle"], w["notes"] = _idle(w), _notes(w)
        w["holds"], w["hire_no"] = holds(w), hire_no(w)
        out.append(w)
    return out


def _seized(events: Optional[List[dict]], name: Optional[str]) -> Dict[str, float]:
    """What the Governor took from the house's store this turn, good by good (the turn log's political events)."""
    out: Dict[str, float] = {}
    for e in events or []:
        if e.get("kind") == "seized" and e.get("house") == name:
            for g, q in (e.get("goods") or {}).items():
                out[g] = out.get(g, 0.0) + float(q or 0.0)
    return out


def store_steps(good: Optional[str], had: Any, has: Any, seized: float = 0.0, bought: float = 0.0, used: float = 0.0,
                made: float = 0.0, sold: float = 0.0) -> List[Dict[str, Any]]:
    """One good of the house's store through the turn, in the turn's own order: what there was; what came or went
    between the seal and the turn (a landing off the books, a deal); what the Governor seized, who acts first; what the
    works used and made, with what was there then; what the plaza sold and bought, after the work; what there is.
    That order is why cloth bought this turn is worked the next.  Each step is {key, n}; a step of nothing is left
    out, save the first and the last.  What the figures do not explain is a step of its own (`other`), so the line
    always adds up: `used` is worked out from the pieces made, and tools wear."""
    had, has = float(had or 0.0), float(has or 0.0)
    other = has - (had - seized - used + made - sold + bought)
    steps = [("had", had), ("other", other), ("seized", -seized), ("used", -used), ("made", made), ("sold", -sold), ("bought", bought), ("has", has)]
    return [{"key": k, "n": round(n, 1)} for k, n in steps if k in ("had", "has") or abs(n) >= 0.5]


def real_output(b: Any, good: Optional[str], on_hand: Any) -> Optional[Dict[str, Any]]:
    """What a mill or a workshop makes with the tools its house holds: the pieces its hands can make, the pieces its
    input feeds, and the input one piece takes.  The orders layer's row (`agent_actions.buildings_table`) counts no
    tools, and a house with three of them makes twice that row's figure; the sheet shows what the works does.  The
    same sum as the building's own `produce`, read and never written (the tools' wear is production's to count).
    None for a farm (its sum is another, and the row stands) or where the sum cannot be done."""
    from c1600.sim.resources import RECIPES
    from c1600.systems import obras
    try:
        if str(getattr(b, "building_type", "")) not in ("mill", "workshop") or not good:
            return None
        rec = RECIPES[good]
        held = float(b.inventory.get("tools", 0.0) or 0.0)
        mult = 1.0 + float(config.TOOLS_BONUS_MAX) * min(held / max(1, int(config.TOOLS_SATURATION_QTY)), 1.0)
        prod = config.PLAYER_PRODUCTIVITY_MULT if getattr(b, "is_player_owned", False) else config.NPC_PRODUCTIVITY_MULT
        each = float(rec.get("output_qty", 1) or 1) * float(b.capital_efficiency()) * mult * float(prod) * float(b.skill_mult()) * obras.output_factor(b)
        batches = int(int(b.workers) * float(config.STAPLE_LABOUR_MULT.get(good, 1.0))) // max(1, int(rec.get("workers", 1) or 1))
        per = float(next(iter((rec.get("inputs") or {}).values()), 0.0) or 0.0)
        fed = int(int(float(on_hand or 0.0) / per) * each) if per else None
        return {"can_make": int(batches * each), "enough_for": fed, "takes": (per / each) if per and each > 0 else 0.0,
                "tools": round(held, 1), "mult": round(mult, 2), "batch_in": per}
    except Exception:
        return None


def lean(pair: Optional[dict], seat: str, regard: float, fama_penalty: float, total: Optional[float] = None) -> Dict[str, Any]:
    """How the record leans another house toward the seat's, with what it is made of: the rule houses' own measure
    (`agent_actions._score`), which they vote by in the Cabildo.  `pair` is the two houses' row of the turn log's
    `relations`, `regard` the seat's gifts to that house as they fade, `fama_penalty` what a doubted name costs
    with a house of clean name, `total` the measure itself.  Each part is a line in Spanish and its weight; if the
    parts do not add up to `total` (the measure changed), the difference is shown as its own line, never hidden."""
    me = ((pair or {}).get("by") or {}).get(seat, {})
    parts: List[Dict[str, Any]] = []

    def add(n: float, text: str) -> None:
        if abs(n) >= 0.05:
            parts.append({"n": round(n, 1), "text": text})
    k = lambda key: float(me.get(key, 0) or 0)                                                 # noqa: E731
    veces = lambda x: "{:g} {}".format(x, "vez" if x == 1 else "veces")                         # noqa: E731
    if (pair or {}).get("kin"):
        add(5.0, "las dos casas son parientes")
    add(float((pair or {}).get("deals", 0) or 0), "ventas entre las dos casas")
    add(k("accepted"), "ofertas suyas que aceptaste")
    add(k("voted_for"), "tus votos por ella en el Cabildo")
    if k("broke_floor"):
        add(-3.0 * k("broke_floor"), "rompiste el precio del gremio {}".format(veces(k("broke_floor"))))
    if k("defaulted"):
        add(-3.0 * k("defaulted"), "no le pagaste una deuda {}".format(veces(k("defaulted"))))
    if k("demanded"):
        add(-3.0 * k("demanded"), "la reclamaste ante el Gobernador {}".format(veces(k("demanded"))))
    add(float(regard or 0.0) / 20.0, "tus regalos, que se van olvidando")
    add(-float(fama_penalty or 0.0), "lo que se dice de tu sangre")
    got = sum(p["n"] for p in parts)
    score = float(total) if total is not None else got
    if abs(score - got) >= 0.15:
        add(score - got, "otras cuentas")
    word, tone = ("te tiene por amiga", "good") if score >= 4 else ("bien dispuesta", "good") if score >= 0.5 else \
        ("ni a favor ni en contra", "") if score > -0.5 else ("recelosa", "bad") if score > -4 else ("te tiene por enemiga", "bad")
    return {"score": round(score, 1), "word": word, "tone": tone, "parts": parts}


def _work(wk: Any, prices: Dict[str, Any], trades: Optional[List[dict]]) -> Optional[Dict[str, Any]]:
    """An open repair or rebuilding as the sheet shows it: how long it has to run, since when it is open, and each
    material it still waits for, with the plaza's price and how much of it changed hands in the city this turn (a
    works that finds no stone stands still, and the sheet says so)."""
    if not isinstance(wk, dict):
        return None
    need = []
    for g, q in sorted((wk.get("needs") or {}).items()):
        sold = sum(float(t.get("qty") or 0) for t in trades or [] if t.get("resource") == g)
        need.append({"good": g, "name": seat_cards.good(g), "qty": _f(q), "price": _f(prices.get(g)), "sold": round(sold, 1)})
    return {"kind": wk.get("kind"), "material": wk.get("material"), "turns_left": wk.get("turns_left"), "turns": wk.get("turns"),
            "started": wk.get("started"), "paid": _f(wk.get("paid")), "needs": need}


def holds(w: dict) -> List[Dict[str, str]]:
    """What holds a works back, the first the one that binds: `cause` (input, hands, damaged, sales, price) and a line
    in Spanish.  Read from the same figures the sheet shows, so the line and the figures cannot disagree.  A works'
    output is the least of what its hands can make and what its input feeds; a damaged building makes less with the
    same hands; and what does not sell piles up."""
    if not w.get("makes") or w.get("condition") == "razed":
        return []
    g = lambda k: seat_cards.good(k) if k else ""                                              # noqa: E731
    es = lambda x: ("{:.2f}".format(x)).replace(".", ",")                                      # noqa: E731
    n = lambda x: "{:g}".format(x).replace(".", ",")                                           # noqa: E731
    out, can, fed = [], w.get("can_make"), w.get("enough_for")
    s, p = (w.get("set") or {}).get("input"), (w.get("plaza") or {}).get("uses")
    if w.get("uses") and can and fed is not None and fed < can:
        if not s or not s.get("stock"):
            why = "no has ordenado comprarla: di cuánta tener en almacén."
        elif s.get("max_price") is not None and p is not None and p > s["max_price"]:
            why = "en la plaza está a {} pesos y tu tope es {}: sube el tope.".format(es(p), es(s["max_price"]))
        elif (w.get("on_hand") or 0) < (s.get("stock") or 0):
            why = "ordenaste tener {} y hay {}: nadie vende más por debajo de tu tope. Sube el tope o escribe a quien la vende.".format(
                n(s["stock"]), n(round(w.get("on_hand") or 0, 1)))
        else:
            why = "ordena tener más en almacén."
        out.append({"cause": "input", "text": "Falta {}: {} y tus brazos pueden hacer {}. {}".format(
            g(w["uses"]), "hay para " + seat_cards.units(fed, "piezas") if fed else "no hay para ninguna pieza", can, why[0].upper() + why[1:])})
    if w.get("condition") == "damaged":
        r = w.get("repair")
        wait = [x for x in (r or {}).get("needs") or [] if (x.get("qty") or 0) > 0]
        if r and wait:
            why = "La obra espera materiales: tu casa los compra sola en cuanto alguien los vende; si tienes prisa, escribe a quien los hace."
        elif r:
            why = "Está en obra."
        else:
            why = "Repáralo."
        out.append({"cause": "damaged", "text": "El edificio está dañado y hace menos con los mismos brazos. " + why})
    ask, pz = w.get("ask"), (w.get("plaza") or {}).get("makes")
    if (w.get("stock") or 0) > max(1.0, 2 * (w.get("sold") or 0)) and (w.get("made") or 0) > 0:
        over = ask is not None and pz is not None and ask > pz * 1.02
        out.append({"cause": "sales", "text": "No se vende todo: hay {} en almacén y esta vuelta se vendieron {}.{}".format(
            n(round(w["stock"], 1)), n(w.get("sold") or 0), " Vendes a {} pesos y en la plaza está a {}.".format(es(ask), es(pz)) if over else "")})
    if not any(x["cause"] in ("input", "sales") for x in out) and can is not None and w.get("hands", 0) < w.get("room", 0) \
            and (w.get("made") or 0) >= (can or 0) and (w.get("stock") or 0) <= 1.0:
        more = "" if not w.get("uses") or fed is None or fed > can else ", y hará falta más {} para ellos".format(g(w["uses"]))
        u = w.get("used")
        lack = "vende todo lo que hace, y con {} no hace más de {}".format(seat_cards.units(w["hands"], "brazos"), seat_cards.units(can, "piezas"))
        if u and not u.get("enough"):                                # the gate on taking hands would refuse them: say so before an order is spent
            out.insert(0, {"cause": "hands", "text": "Faltan brazos, y aún no puedes tomar más: {}. Caben {}{}, pero en las últimas {} vueltas tus brazos hicieron {} de las {} piezas que podían, y antes han de trabajar de lleno.".format(
                lack, w["room"] - w["hands"], more, u["turns"], n(u["made"]), n(u["could"]))})
        else:
            out.insert(0, {"cause": "hands", "text": "Faltan brazos: {}. Toma más brazos: caben {}{}.".format(lack, w["room"] - w["hands"], more)})
    return out


def hire_no(w: dict) -> str:
    """Why an order to take hands would be refused now, in a line, or "": the two gates of the orders layer that a
    person can see coming (the input does not feed the hands there are; those hands stood part idle these last turns).
    The scribe's check still has the last word."""
    bk, u = w.get("books") or w, w.get("used")
    can, fed = bk.get("can_make"), bk.get("enough_for")
    n = lambda x: "{:g}".format(x).replace(".", ",")                                           # noqa: E731
    if w.get("uses") and can and fed is not None and fed < can:
        return "Aún no: {} alcanza para {} piezas y tus brazos pueden hacer {}. Compra más {} antes de tomar brazos.".format(      # the gate compares the books' row; the line says the sheet's own figures
            seat_cards.el(seat_cards.good(w["uses"])), w.get("enough_for", fed), w.get("can_make", can), seat_cards.good(w["uses"]))
    if u and not u.get("enough"):
        return "Aún no: en las últimas {} vueltas tus brazos hicieron {} de las {} piezas que podían. Dales con qué trabajar antes de tomar más.".format(
            u["turns"], n(u["made"]), n(u["could"]))
    return ""


def _idle(w: dict) -> Optional[Dict[str, str]]:
    """Why a works made nothing this turn, as a cause the page can act on and a line in Spanish; None if it worked or
    makes nothing."""
    if not w["makes"] or w["made"] > 0:
        return None
    g = lambda k: seat_cards.good(k) if k else ""                                              # noqa: E731
    es = lambda x: ("{:.2f}".format(x)).replace(".", ",")                                      # noqa: E731
    if w["condition"] == "razed":
        return {"cause": "razed", "text": "El edificio está en ruinas: no trabaja hasta que se reconstruya."}
    if not w["hands"]:
        return {"cause": "hands", "text": "No tiene brazos: nadie trabaja aquí. Toma brazos."}
    if w["can_make"] == 0:
        return {"cause": "few", "text": "Con {} brazos no sale ni una pieza: toma más.".format(w["hands"])}
    if w["uses"] and w.get("seized"):
        return {"cause": "seized", "text": "El Gobernador decomisó {} de {} al empezar la vuelta y no quedó con qué trabajar.{}".format(
            "{:g}".format(w["seized"]).replace(".", ","), g(w["uses"]), " Lo que compraste después se trabaja la vuelta que viene." if w["bought"] else "")}
    if w["uses"] and w["enough_for"] == 0:
        s, p = w["set"]["input"], w["plaza"]["uses"]
        if not s or not s.get("stock"):
            why = "no has ordenado tener {} en almacén. Ordena una compra".format(g(w["uses"]))
        elif s.get("max_price") is not None and p is not None and p > s["max_price"]:
            why = "en la plaza está a {} pesos y tu tope es {}. Sube el tope".format(es(p), es(s["max_price"]))
        else:
            why = "no llegó lo que ordenaste comprar. Sube el tope o escribe a quien {} vende".format(seat_cards.lo(g(w["uses"])))
        return {"cause": "input", "text": "Falta {}: {}.".format(g(w["uses"]), why)}
    if w["uses"] and w["bought"]:
        return {"cause": "arrived", "text": "No había {} al empezar a trabajar. Lo que compraste llegó después: se trabaja la vuelta que viene.".format(seat_cards.good(w["uses"]))}
    return {"cause": "other", "text": "No trabajó esta vuelta."}


def _notes(w: dict) -> List[str]:
    """What else the figures say that a person would want pointed out."""
    es = lambda x: ("{:.2f}".format(x)).replace(".", ",")                                      # noqa: E731
    out, ask, p = [], w["ask"], w["plaza"]["makes"]
    if w["made"] > 0 and w["can_make"] and w["made"] < w["can_make"] and w["uses"] and (w["enough_for"] or 0) < w["can_make"]:
        out.append("Hizo {:g} de las {} piezas que podía: faltó {}.".format(w["made"], w["can_make"], seat_cards.good(w["uses"])))
    if w["uses"] and w["can_make"] and (w["enough_for"] or 0) > w["can_make"] and w["hands"] < w["room"]:
        out.append("Hay {} para {} piezas y brazos para {}: con más brazos haría más.".format(seat_cards.good(w["uses"]), w["enough_for"], w["can_make"]))
    if ask is not None and p is not None and w["stock"] and not w["sold"] and ask > p * 1.02:
        out.append("No vendió: vendes a {} pesos y en la plaza está a {}.".format(es(ask), es(p)))
    if w["margin"] is not None and w["margin"] < 0:
        out.append("A este precio pierdes en cada pieza. Sube el precio{}.".format(" o baja lo que pagas por {}".format(seat_cards.el(seat_cards.good(w["uses"]))) if w["uses"] else ""))
    return out


# ---- The follow-up and the plaza (docs/view/SEAT_STORY_PLAN.md, T3 and T4) ----------------------------------------------

def given(orders: List[dict], results: List[dict], letters: List[dict], help_lines: Optional[List[str]],
          rooms: Optional[List[dict]], turn: int, gold: Any, said: Optional[List[dict]] = None, me: str = "",
          ctx: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """One turn's entry in the seat's book of orders: each order in the cards' words with the sheet it was given on,
    whether the gates carried it out, what they said and the figure it set; and the letters the same way (`said`: the letters as they were sent, for their words). `results`
    and `letters` are the orders layer's own answers (`agent_actions.apply_orders`), in the order the orders went."""
    rows = []
    es = lambda t: seat_cards.person(t, me, ctx)                                             # noqa: E731  the gates' words, as a sentence for a person
    for i, o in enumerate(orders or []):
        r = results[i] if i < len(results or []) else {}
        t = seat_cards.told(o, help_lines, rooms, me)
        rows.append({"words": t["words"] or seat_cards.es_text(str(r.get("text") or t["verb"])), "verb": t["verb"], "tab": t["tab"], "sub": t["sub"],
                     "ok": bool(r.get("applied")), "message": es(r.get("message")), "effect": str(r.get("effect") or ""),
                     "gate": str(r.get("gate") or "")})
    sent = []
    for i, r in enumerate(letters or []):
        m = (said or [])[i] if i < len(said or []) else None
        sent.append({"words": seat_cards.letter_words(m) if isinstance(m, dict) else str(r.get("text") or ""), "to": (m or {}).get("to") or "",
                     "kind": str((m or {}).get("kind") or "").upper(),
                     "ok": bool(r.get("applied")), "message": seat_cards.letter_result(es(r.get("message")))})
    return {"turn": int(turn), "gold": _f(gold), "orders": rows, "letters": sent, "after": None}


MOTIONS = ("TASA", "BREAK", "NOMINATE", "RESOLVE")       # the orders that move a motion in the Cabildo


def batch_no(orders: Optional[List[dict]]) -> Dict[int, str]:
    """What the scribe must say of an order that another order of the same batch will undo: {its place in the
    list: why}.  The gates read each order alone, and the orders are carried out in the list's order: a censo on a
    building that an earlier order of the batch sets to repair is refused when its turn comes, for the convent does
    not lend on a building in works (censos.unfit).  Nothing is decided here: the line says what the gate will."""
    out: Dict[int, str] = {}
    opened: Dict[str, str] = {}
    moved = False
    for i, o in enumerate(orders or []):
        v, where = str(o.get("verb") or ""), str(o.get("where") or "")
        if v in MOTIONS:                                              # a seat holds one open motion (agent_actions._cabildo): the second of a batch is refused
            if moved:
                out[i] = "Solo puedes tener una moción abierta, y esta vuelta ya propones otra. Quita una de las dos."
            moved = True
        elif v in ("REPAIR", "REBUILD"):
            opened.setdefault(where, v)
        elif v == "CENSO" and where in opened:
            rep = opened[where] == "REPAIR"
            out[i] = ("El convento no presta sobre un edificio en obra, y esta vuelta mandas {} antes. Quita las dos órdenes y "
                      "elige primero el censo, o tómalo cuando acabe la {}.").format("repararlo" if rep else "reconstruirlo", "reparación" if rep else "reconstrucción")
    return out


def inquiries(intel: Optional[dict], name: str, limit: int = 3) -> Dict[str, List[dict]]:
    """What the seat's letters of inquiry found, and who was found asking after the seat's own books: what the
    briefing tells a model-played house (c1600/systems/intel.lines_for), no more.  From the turn log's `intel`:
    the `limit` houses asked about last, each with its cash, up to three goods of its store and up to three of its
    prices, true as of the turn shown (`learned`); and the houses caught asking about the seat (`watched`).  `found`
    marks an inquiry the city learned of, on the turn its news came (the chronicle tells every house then)."""
    snap, out = intel or {}, {"learned": [], "watched": []}
    found = {(e.get("target"), e.get("turn")) for e in snap.get("events") or [] if e.get("kind") == "SPY" and e.get("by") == name and e.get("detected")}
    for about, r in sorted(((snap.get("learned") or {}).get(name) or {}).items(), key=lambda kv: -int(kv[1].get("turn") or 0))[:limit]:
        f, bits = r.get("facts") or {}, []
        if "GOLD" in f:
            bits.append("caja {}".format(seat_cards.pesos(round(float(f["GOLD"])))))
        stock = ["{} de {}".format(seat_cards.num(round(float(q), 1)), seat_cards.good(g)) for g, q in sorted((f.get("STOCK") or {}).items())[:3]]
        if stock:
            bits.append("guarda " + (", ".join(stock[:-1]) + " y " + stock[-1] if len(stock) > 1 else stock[0]))
        price = ["{} a {} pesos".format(seat_cards.el(seat_cards.good(g)), seat_cards._p(p)) for g, p in sorted((f.get("PRICE") or {}).items())[:3]]
        if price:
            bits.append("vende " + (", ".join(price[:-1]) + " y " + price[-1] if len(price) > 1 else price[0]))
        out["learned"].append({"about": about, "turn": r.get("turn"), "said": "; ".join(bits) + "." if bits else "nada que contar.",
                               "found": (about, r.get("turn")) in found})     # the city learned who asked: the chronicle of that turn says so to every house
    for w in reversed((snap.get("watched") or {}).get(name) or []):
        out["watched"].append({"by": w.get("by"), "turn": w.get("turn")})
    return out


_PAID_HOW = {"seized": "por embargo del Gobernador", "comiso": "con un edificio que la Real Hacienda te quitó", "settled": "al liquidarse tu casa", "fine": ""}


def happened(people: Optional[List[dict]], politics: Optional[List[dict]], name: str) -> List[str]:
    """What happened to the seat's own house this turn that no order of its own explains, each a sentence for the
    report (review 2026-12-27, finding 7): a death and who takes the house, a birth, a wedding, a proof of blood
    read or found bought (the turn log's `people` events), and a debt paid off, collected or lost (its `politics`
    events).  Only what the turn log carries; nothing is worked out here."""
    out: List[str] = []
    n = re.escape(name)
    for e in people or []:
        k, t = e.get("kind"), str(e.get("text") or "")
        if name not in (e.get("house"), e.get("other")) or k == "probanza_start":
            continue
        if k == "probanza":
            good = "no prueba" not in t
            t = "La probanza de limpieza de tu casa salió {}: {}".format("bien" if good else "mal", t.split(": ", 1)[-1].replace("sus testigos", "tus testigos"))
        else:
            t = re.sub(r"^muere (don|doña) (.+?),? de " + n + r"\b", r"Murió \1 \2", t)
            t = re.sub(r"^muere (.+?), (\w+) de " + n + r"$", r"Murió \1, \2 de tu casa", t)
            t = re.sub(r"; su hijo (.+?) tiene (\d+) años y el mayordomo guarda la casa hasta su mayoría$", r". Hasta que su hijo \1, de \2 años, cumpla la mayoría, lleva la casa el mayordomo", t)
            t = re.sub(r"; hereda su hijo ", ". Hereda la casa su hijo ", t)
            t = re.sub(r"^(.+?) de " + n + r" cumple la mayoría", r"\1 cumple la mayoría", t)
            t = re.sub(r"^nace (.+?) en la casa " + n + r"$", r"Nació \1 en tu casa", t)
            t = re.sub(r"^se descubre que los testigos de la probanza de " + n + r" fueron comprados", "Se descubrió que los testigos de tu probanza fueron comprados", t)
            t = seat_cards.chronicle([t], name)[0]
        out.append(seat_cards.sentence(t))
    for e in politics or []:
        k, amount = e.get("kind"), seat_cards.pesos(round(float(e.get("amount") or 0.0)))
        fine = e.get("loan_kind") == "fine"
        if e.get("borrower") == name and k in ("paid_off", "paid"):
            how = _PAID_HOW.get(str(e.get("how") or ""), "")
            what = "la multa" if fine else "tu deuda con {}".format(e.get("lender"))
            if k == "paid_off" and str(e.get("how") or "paid") == "paid":        # the credit step, at the loan's term (credit_steps)
                out.append("Venció {}: pagaste {} y queda saldada.".format(what, amount))
            elif k == "paid_off":
                out.append("Quedó saldada {}: esta vuelta salieron {} de tu caja{}.".format(what, amount, " " + how if how else ""))
            else:
                out.append("Pagaste {} de {}{}; aún debes {}.".format(amount, what, " " + how if how else "", seat_cards.pesos(round(float(e.get("balance") or 0.0)))))
        elif e.get("lender") == name and k == "paid_off":
            out.append("{} saldó su deuda contigo: esta vuelta te pagó {}.".format(e.get("borrower"), amount))
        elif e.get("lender") == name and k == "written_off":
            out.append("{} quebró: pierdes los {} que te debía.".format(e.get("borrower"), amount))
    return [seat_cards.polish(x) for x in out]


def over_tasa(works: Optional[List[dict]], tasas: Optional[dict], free: Optional[set] = None, name: str = "") -> List[str]:
    """For each works whose price stands above the Cabildo's tasa on its good, the line that says so: the plaza sells
    it at the tasa (market: "no one asks more than the cap"), unless the house has an order to sell over it (`free`:
    fiel.overcharging).  The line is put on the works' row too (`over_tasa`)."""
    out = []
    for w in works or []:
        cap = ((tasas or {}).get(w.get("makes")) or {}).get("cap")
        if cap is None or w.get("ask") is None or float(w["ask"]) <= float(cap) + 0.005 or (name, w.get("makes")) in (free or set()):
            continue
        w["over_tasa"] = "Tu precio {} ({} pesos) pasa de la tasa del Cabildo ({} pesos): en la plaza se vende a {}.".format(
            seat_cards.de(seat_cards.good(w["makes"])), seat_cards._p(w["ask"]), seat_cards._p(cap), seat_cards._p(cap))
        if w["over_tasa"] not in out:
            out.append(w["over_tasa"])
    return out


def abc(name: Any) -> str:
    """A name as Spanish puts it in order: the accents folded ("Índigo" among the i, not after the z)."""
    import unicodedata
    s = unicodedata.normalize("NFD", str(name or "").lower()).replace("n\u0303", "n\uffff")     # the ñ is its own letter, after the n
    return "".join(c for c in s if not unicodedata.combining(c))


def close(entry: Optional[dict], me: Optional[dict]) -> None:
    """The turn those orders were given for has run: what the house had at its end, beside what it had when it sealed."""
    if entry is not None and entry.get("after") is None and me:
        entry["after"] = {"gold": _f(me.get("gold")), "income": _f(me.get("revenue_this_turn")), "costs": _f(me.get("cost_this_turn")),
                          "hands": int(me.get("workers") or 0)}


SELLERS = {"IMPORT": "los mercaderes de ultramar", "PUEBLOS": "los pueblos de indios", "AGUADORES": "los aguadores",
           "TOWN": "los almacenes de la ciudad", "ENDOWMENT": "los almacenes de la ciudad", "MERCADO": "los mercaderes",
           "STOCK": "otros vendedores", "UNKNOWN": "otros vendedores"}


def plaza(prices: Optional[Dict[str, Any]], trades: Optional[List[dict]], town: Optional[dict], history: Optional[Dict[str, list]],
          usual: Optional[Dict[str, float]], gremios: Optional[dict], tasas: Optional[dict], works: Optional[List[dict]],
          houses: Optional[List[str]], tax: Any = None, fleets: Optional[List[dict]] = None, me: str = "", span: int = 12) -> Dict[str, Any]:
    """The market sheet: for every good its price, the usual price, the last turns' prices, what was sold this turn
    and who sold it, what the town's people wanted and got, a guild's floor and a tasa's cap, and the seat's own hand
    in it (what it asks for what it makes, what it will pay for what it uses).

    A plaza is public (ruling V24): the sellers are named with their amounts; the buyers are not, and nothing of
    another house's store or cash is read.  `prices` is the plaza's price of each good, `trades` the turn's trades,
    `town` the turn log's town (what each estate wanted and got), `history` the market's own series, `usual` the
    goods' base prices, `works` the seat's own standing rows (seat_sheets.standing).  What went unmet for goods only
    workshops buy is not recorded by the game: `wanted` is None for them."""
    prices, town, history, usual = prices or {}, town or {}, history or {}, usual or {}
    known = set(houses or [])
    mine: Dict[str, Dict[str, Any]] = {}
    for w in works or []:
        if w.get("uses"):
            inp = (w.get("set") or {}).get("input") or {}
            mine.setdefault(w["uses"], {}).update(role="uses", buy_max=inp.get("max_price"), buy_level=inp.get("stock"))
        if w.get("makes"):                                            # what the house makes wins over what it also uses
            mine.setdefault(w["makes"], {}).update(role="makes", ask=w.get("ask"), stock=w.get("stock"))
    want: Dict[str, float] = {}
    got: Dict[str, float] = {}
    for src, into in ((town.get("strata_demand"), want), (town.get("strata_filled"), got)):
        for row in (src or {}).values():
            for g, q in (row or {}).items():
                into[g] = into.get(g, 0.0) + float(q or 0.0)
    by: Dict[str, Dict[str, Any]] = {}
    for t in trades or []:
        g, q = t.get("resource"), float(t.get("qty") or 0.0)
        if not g or q <= 0:
            continue
        d = by.setdefault(g, {"qty": 0.0, "value": 0.0, "sellers": {}})
        d["qty"] += q
        d["value"] += q * float(t.get("price") or 0.0)
        s = str(t.get("seller") or "UNKNOWN")
        s = SELLERS.get(s, s)                                         # the game's own sellers by one name each
        d["sellers"][s] = d["sellers"].get(s, 0.0) + q
    floors = {g: v.get("floor") for g, v in ((gremios or {}).get("gremios") or {}).items() if v.get("floor")}
    goods = []
    for g in sorted(set(prices) | set(by), key=lambda k: abc(seat_cards.good(k))):
        d, p = by.get(g) or {"qty": 0.0, "value": 0.0, "sellers": {}}, _f(prices.get(g))
        if p is None and not d["qty"]:
            continue
        cap = (tasas or {}).get(g) or {}
        sellers = [{"name": n, "qty": round(q, 1), "house": n in known and n != me, "me": n == me}
                   for n, q in sorted(d["sellers"].items(), key=lambda kv: -kv[1])]
        w = want.get(g)
        row = {"good": g, "name": seat_cards.good(g), "price": p, "usual": _f(usual.get(g)),
               "series": [round(float(x), 2) for x in (history.get(g) or [])[-span:]],
               "sold": round(d["qty"], 1), "paid": _f(d["value"] / d["qty"]) if d["qty"] else None, "sellers": sellers,
               "wanted": round(w, 1) if w is not None else None, "got": round(got.get(g, 0.0), 1) if w is not None else None,
               "short": round(max(0.0, w - got.get(g, 0.0)), 1) if w is not None else None,
               "floor": _f(floors.get(g)), "cap": _f(cap.get("cap")), "cap_until": cap.get("until")}
        row.update(mine.get(g) or {"role": ""})
        goods.append(row)
    return {"tax": _f(float(tax) * 100) if tax is not None else None,
            "tasas": [{"good": g, "name": seat_cards.good(g), "cap": _f((t or {}).get("cap")), "until": (t or {}).get("until")} for g, t in sorted((tasas or {}).items())],
            "docked": sum(1 for f in fleets or [] if str(f.get("state")) == "docked"), "goods": goods}


# ---- History and debts (docs/view/SEAT_STORY_PLAN.md, T5 and T6) --------------------------------------------------------

def tick(series: Optional[dict], turn: int, me: Optional[dict], rooms: Optional[List[dict]], prices: Optional[Dict[str, Any]],
         trades: Optional[List[dict]], keep: int = 120) -> Dict[str, Any]:
    """One turn more in the seat's short series, for the small charts: the house's cash, takings, costs and hands, and
    for each works (by its place in the house's list) the price asked, the plaza's price, what it made and what the
    house sold of its good.  Read from the turn log; a turn already written is not written twice.  The host keeps the
    series and saves them with the desk."""
    series = series if isinstance(series, dict) else {}
    house, works = series.setdefault("house", []), series.setdefault("works", {})
    if not me or (house and house[-1]["turn"] >= int(turn)):
        return series
    name, prices = me.get("name"), prices or {}
    house.append({"turn": int(turn), "gold": _f(me.get("gold")), "income": _f(me.get("revenue_this_turn")), "costs": _f(me.get("cost_this_turn")),
                  "hands": int(me.get("workers") or 0)})
    for i, (b, r) in enumerate(zip(me.get("buildings") or [], rooms or [])):
        makes = r.get("makes")
        if not makes:
            continue
        fixed = (b.get("player_price_targets") or {}).get(makes)
        made = sum(float(x.get("qty") or 0.0) for x in r.get("made") or [] if isinstance(x, dict))
        sold = sum(float(t.get("qty") or 0.0) for t in trades or [] if t.get("seller") == name and t.get("resource") == makes)
        works.setdefault(str(i), []).append({"turn": int(turn), "ask": _f(fixed if fixed is not None else (b.get("ask_prices") or {}).get(makes)),
                                             "plaza": _f(prices.get(makes)), "made": round(made, 1), "sold": round(sold, 1)})
    del house[:-keep]
    for k in works:
        del works[k][:-keep]
    return series


def debts(me: Optional[dict], agents: Optional[List[dict]], censos: Optional[dict], turn: int,
          lent: Optional[Dict[Any, float]] = None) -> Dict[str, List[dict]]:
    """What the house owes and what it is owed, as a table: loans between houses (the balance, the interest, the turn
    it falls due and the turns left) and censos on its buildings (no due date; the turns it is behind).  Only the
    seat's own debts and its own loans to others: another house's debts to a third are not read.  `lent`: what is
    still owed of what was lent in each loan, by the loan's id (the debts' book keeps it; the house's row does not): with it a loan says its
    réditos in pesos a turn (`each`), which the standard asks for in place of a rate."""
    me, name = me or {}, (me or {}).get("name")

    def each(l: dict) -> Optional[float]:
        p = (lent or {}).get(l.get("id"))
        return _f(float(p) * float(l.get("rate") or 0)) if p is not None else None
    whole = lambda x: None if x is None else float(round(float(x)))                            # noqa: E731  in whole pesos, rounded as the orders' cards round it ("you owe 304")
    owe = [{"kind": "loan", "to": l.get("lender"), "balance": whole(l.get("balance")), "rate": _f(float(l.get("rate") or 0) * 100), "each": each(l),
            "due": l.get("due"), "left": (int(l["due"]) - int(turn)) if l.get("due") is not None else None}
           for l in me.get("active_loans") or [] if isinstance(l, dict)]
    for c in ((censos or {}).get("censos") or {}).values():
        if c.get("house") == name:
            owe.append({"kind": "censo", "to": (censos or {}).get("lender"), "on": c.get("place"), "balance": _f(c.get("principal")), "rate": None,
                        "due": None, "left": None, "arrears": _f(c.get("arrears")), "behind": int(c.get("arrears_turns") or 0)})
    owed = [{"kind": "loan", "from": a.get("name"), "balance": whole(l.get("balance")), "rate": _f(float(l.get("rate") or 0) * 100), "each": each(l),
             "due": l.get("due"), "left": (int(l["due"]) - int(turn)) if l.get("due") is not None else None}
            for a in agents or [] if a.get("name") != name for l in a.get("active_loans") or [] if isinstance(l, dict) and l.get("lender") == name]
    return {"owe": owe, "owed": owed}
