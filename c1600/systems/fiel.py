"""
c1600/systems/fiel.py -- the Fiel Ejecutor: the Cabildo's officer of the market (docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md
§4; rulings E54-E57, Daniel 2026-12-18).

- **The cap is law, not a clamp (E54).** A good under the Cabildo's tasa, and the abasto's staple for its obligado, has
  a cap. The plaza holds every ask to it, except for a house that OVERCHARGEs that good (FIEL_OVERCHARGE_TURNS turns):
  its ask stands, and as the plaza sells cheapest first it sells only after the cheaper offers, at its own ask. What it
  takes over the cap is a breach.
- **The office (E55).** The seated regidores take it in turn, one a turn, in the order of their names. Each turn the
  officer inspects one seller of a capped good: a model-played officer names it (INSPECT <house>), a rule-driven one
  draws it from the sellers of that turn, by what each sold. The inspection reads that turn's sales.
- **The fine (E56).** A breach caught opens an acta: FIEL_FINE_MULT times what was taken over the cap, to the
  Governor's treasury (a guild's or the abasto's fine goes there too), collected FIEL_GRACE_TURNS turns after the
  catch, as much of it as the house holds.
- **The bribe (E57).** Before then the caught house may offer the officer a sum (BRIBE <pesos>): a letter with terms,
  which he ACCEPTs or REJECTs. Taken, the acta is torn up: no fine, the pesos pass from one house to the other, and
  both gain Sombra; the letter stays in the record. Refused, the fine stands; the officer gains Honra, the briber Sombra.
  A fine collected earns the officer Honra and costs the house Honra (laurels.py).

State and rules only, like abasto.py and censos.py. Orders reach it through agent_actions (OVERCHARGE, INSPECT, BRIBE),
and the rule-driven houses' choices are made there too (agent_actions.fiel_turn), through the same gates. Every peso
moves between houses or to the treasury: none is made or lost.
"""
from __future__ import annotations

import random
import zlib
from typing import Any, Callable, Dict, List, Optional, Tuple

from c1600.sim import config
from c1600.sim.chronicle import GOOD_ES

CHEAT = ("codicioso", "astuto")       # a head who may overcharge and bribe (by rule)
HONEST = ("piadoso", "leal")          # ... unless he is one of these
TAKER = ("codicioso",)                # an officer who may take a bribe (by rule), unless HONEST


def on(sim: Any = None) -> bool:
    return bool(getattr(config, "FIEL_ON", False))


def regidores(sim: Any) -> List[str]:
    """The seated regidores, in the order the office passes among them (their names)."""
    seats = getattr(getattr(sim, "cabildo", None), "seats", None) or {}
    return sorted(h for h, office in seats.items() if office == "regidor")


def officer(sim: Any, turn: int) -> Optional[str]:
    """The Fiel Ejecutor of a turn: the regidores in turn (E55); None while the Cabildo has no regidor."""
    regs = regidores(sim)
    return regs[int(turn) % len(regs)] if regs else None


def caps(sim: Any) -> Dict[str, float]:
    """Each good under the Cabildo's tasa, with its cap (every seller's)."""
    return dict(getattr(getattr(sim, "cabildo", None), "tasas", None) or {})


def contracts(sim: Any) -> Dict[str, dict]:
    return dict(getattr(getattr(sim, "abasto", None), "contracts", None) or {})


def cap_of(sim: Any, house: str, good: str, turn: Optional[int] = None) -> Optional[float]:
    """What `house` may ask for `good`: the tasa, and for the obligado his contract price; the lower. None: no cap.
    The contract's price is the season's (abasto.price_now, E60): `turn`, or the world's turn."""
    found = []
    tasa = caps(sim).get(good)
    if tasa is not None:
        found.append(float(tasa))
    c = contracts(sim).get(good)
    if c and c.get("holder") == house:
        from c1600.systems import abasto
        found.append(abasto.price_now(good, c, getattr(sim, "turn", 0) if turn is None else turn))
    return min(found) if found else None


def capped(sim: Any, house: str) -> List[str]:
    """The goods this house may not sell over a cap."""
    goods = set(caps(sim)) | {g for g, c in contracts(sim).items() if c.get("holder") == house}
    return sorted(goods)


def traits(sim: Any, house: str) -> List[str]:
    c = getattr(getattr(sim, "people", None), "__dict__", {}).get("characters", {}).get(house) or {}
    return list(c.get("traits") or [])


def would_cheat(sim: Any, house: str) -> bool:
    t = traits(sim, house)
    return any(x in t for x in CHEAT) and not any(x in t for x in HONEST)


def would_take(sim: Any, house: str) -> bool:
    t = traits(sim, house)
    return any(x in t for x in TAKER) and not any(x in t for x in HONEST)


class FielBook:
    def __init__(self) -> None:
        self.overcharge: Dict[str, Dict[str, int]] = {}  # house -> {good: the last turn it asks over the cap}
        self.orders: Dict[int, Tuple[str, str]] = {}      # turn -> (the officer who gave it, the house he inspects)
        self.actas: Dict[int, dict] = {}                  # id -> {house, officer, goods, excess, fine, turn, due, status, bribe}
        self.next_id = 1
        self.events: List[dict] = []                      # since the last snapshot
        self.last: dict = {}                              # the last inspection
        self.short: Dict[str, float] = {}                 # capped good -> share of the town's demand unmet this turn
        self.this_turn = self._blank()

    @staticmethod
    def _blank() -> dict:
        return {"over": 0.0, "fines": 0.0, "bribes": 0.0}

    def _ev(self, turn: int, kind: str, text: str, **kw: Any) -> dict:
        e = dict(kw, turn=int(turn), kind=kind, description=text)
        self.events.append(e)
        return e

    # ------------------------------------------------------------------ queries
    def overcharging(self, turn: int) -> set:
        """(house, good) pairs whose ask the plaza does not hold to the cap this turn."""
        return {(h, g) for h, goods in self.overcharge.items() for g, until in goods.items() if int(until) >= int(turn)}

    def open_actas(self, house: Optional[str] = None) -> List[dict]:
        return sorted((a for a in self.actas.values() if a["status"] == "open" and (house is None or a["house"] == house)),
                      key=lambda a: a["id"])

    def acta(self, aid: Any) -> Optional[dict]:
        try:
            return self.actas.get(int(aid))
        except (TypeError, ValueError):
            return None

    # ------------------------------------------------------------------ orders (the gates are in agent_actions)
    def ask_over(self, house: str, good: str, until: int) -> None:
        self.overcharge.setdefault(house, {})[good] = int(until)

    def inspect_order(self, turn: int, by: str, house: str) -> None:
        self.orders[int(turn)] = (by, house)

    def bribe_offered(self, a: dict, amount: float, msg_id: int, turn: int) -> None:
        a["bribe"] = {"amount": round(float(amount), 2), "msg": int(msg_id), "turn": int(turn), "answer": None}
        self._ev(turn, "bribe_offered", "{} ofrece {:.0f} pesos al fiel ejecutor {} por el acta #{}.".format(
            a["house"], amount, a["officer"], a["id"]), house=a["house"], officer=a["officer"], acta=a["id"],
            amount=round(float(amount), 2))

    def bribe_taken(self, sim: Any, a: dict, turn: int) -> str:
        """The officer takes it: the pesos pass from the house to him, the acta is torn up."""
        amount = float(a["bribe"]["amount"])
        payer, taker = _find(sim, a["house"]), _find(sim, a["officer"])
        payer.gold -= amount
        taker.gold += amount                                # a transfer between two houses: no money made
        a["bribe"]["answer"], a["status"], a["closed"] = "taken", "bought", int(turn)
        self.this_turn["bribes"] = round(self.this_turn["bribes"] + amount, 2)
        self._ev(turn, "bribe_taken", "{} rompe el acta de {} por {:.0f} pesos.".format(a["officer"], a["house"], amount),
                 house=a["house"], officer=a["officer"], acta=a["id"], amount=round(amount, 2))
        return "el fiel ejecutor {} toma {:.0f} pesos y rompe el acta #{}".format(a["officer"], amount, a["id"])

    def bribe_refused(self, a: dict, turn: int) -> None:
        a["bribe"]["answer"] = "refused"
        self._ev(turn, "bribe_refused", "{} rechaza lo que {} le ofrece; la multa sigue.".format(a["officer"], a["house"]),
                 house=a["house"], officer=a["officer"], acta=a["id"], amount=a["bribe"]["amount"])

    # ------------------------------------------------------------------ the turn
    def settle(self, sim: Any, trades: list, turn: int, turn_log: dict, rule: Callable[[str], bool]) -> None:
        """After the market: the breaches of the turn, the officer's inspection, the fines due. Writes the book into
        the turn's log, and its events into the turn's events. `rule(name)`: the house is rule-driven (agent_actions)."""
        over: Dict[str, Dict[str, dict]] = {}            # house -> good -> {qty, excess, cap}
        sold: Dict[str, float] = {}                      # house -> what it sold of capped goods this turn
        for tr in trades:
            cap = cap_of(sim, tr.seller, tr.resource, turn)
            if cap is None or _find(sim, tr.seller) is None:
                continue
            sold[tr.seller] = sold.get(tr.seller, 0.0) + float(tr.quantity)
            if float(tr.price) > cap + float(config.FIEL_PENNY):
                g = over.setdefault(tr.seller, {}).setdefault(tr.resource, {"qty": 0.0, "excess": 0.0, "cap": cap})
                g["qty"] += float(tr.quantity)
                g["excess"] += (float(tr.price) - cap) * float(tr.quantity)
        self.this_turn["over"] = round(sum(g["excess"] for gs in over.values() for g in gs.values()), 2)
        unmet = getattr(getattr(sim, "market", None), "unmet_demand", None) or {}
        to_town: Dict[str, float] = {}
        for tr in trades:
            if tr.buyer == "TOWN":
                to_town[tr.resource] = to_town.get(tr.resource, 0.0) + float(tr.quantity)
        self.short = {}
        for good in set(caps(sim)) | set(contracts(sim)):
            want = to_town.get(good, 0.0) + float(unmet.get(good, 0.0) or 0.0)
            self.short[good] = round(float(unmet.get(good, 0.0) or 0.0) / want, 4) if want > 0 else 0.0
        self._inspect(sim, turn, over, sold, rule)
        self._collect(sim, turn)
        for t in [t for t in self.orders if t <= turn]:
            self.orders.pop(t)
        for h in list(self.overcharge):
            self.overcharge[h] = {g: u for g, u in self.overcharge[h].items() if int(u) > int(turn)}
            if not self.overcharge[h]:
                self.overcharge.pop(h)
        turn_log["events"] = turn_log.get("events") or []
        turn_log["events"].extend(dict(e, name="FIEL") for e in self.events if e["kind"] != "inspected")
        turn_log["fiel"] = self.snapshot(sim, turn, over)

    def _inspect(self, sim: Any, turn: int, over: Dict[str, Dict[str, dict]], sold: Dict[str, float],
                 rule: Callable[[str], bool]) -> None:
        who = officer(sim, turn)
        self.last = {"turn": int(turn), "officer": who, "house": None, "found": False}
        if who is None:
            return
        order = self.orders.get(int(turn))
        if order is not None and order[0] == who:
            house = order[1]
        elif rule(who):
            pool = sorted((h, q) for h, q in sold.items() if h != who and q > 0)
            if not pool:
                return
            # Its own dice, seeded by the world's seed and the turn, not sim.rng: a draw from the engine's generator
            # would move every later draw of the run, so the office could not be switched on without changing the
            # rest of the world; the same seed and turn give the same officer's draw in any process (QA 2026-12-18, F6).
            r = random.Random(zlib.crc32("{}|fiel|{}".format(getattr(sim, "seed", 0), turn).encode("utf-8")))
            x, house = r.uniform(0.0, sum(q for _h, q in pool)), pool[-1][0]
            for h, q in pool:
                x -= q
                if x <= 0:
                    house = h
                    break
        else:
            return                                       # a model-played officer who named no one inspects no one
        found = over.get(house) or {}
        excess = round(sum(g["excess"] for g in found.values()), 2)
        self.last.update(house=house, found=excess > 0)
        if excess <= 0:
            self._ev(turn, "inspected", "{} inspecciona a {}: nada sobre la tasa.".format(who, house), house=house, officer=who)
            return
        aid, self.next_id = self.next_id, self.next_id + 1
        goods = {g: {"qty": round(v["qty"], 2), "excess": round(v["excess"], 2), "cap": v["cap"]} for g, v in found.items()}
        fine = round(excess * float(config.FIEL_FINE_MULT), 2)
        self.actas[aid] = {"id": aid, "house": house, "officer": who, "goods": goods, "excess": excess, "fine": fine,
                           "turn": int(turn), "due": int(turn) + int(config.FIEL_GRACE_TURNS), "status": "open", "bribe": None}
        self.last.update(acta=aid, excess=excess)
        self._ev(turn, "caught", "El fiel ejecutor {} halla a {} vendiendo {} sobre la tasa: {:.0f} pesos de más; multa de {:.0f} "
                 "en la vuelta {}.".format(who, house, ", ".join(_es(g) for g in sorted(goods)), excess, fine,
                                          self.actas[aid]["due"]),
                 house=house, officer=who, acta=aid, excess=excess, fine=fine)

    def _collect(self, sim: Any, turn: int) -> None:
        """The fines due: as much as the house holds, to the Governor's treasury."""
        for a in self.open_actas():
            if int(turn) < a["due"]:
                continue
            house = _find(sim, a["house"])
            paid = round(min(max(0.0, float(getattr(house, "gold", 0.0) or 0.0)), a["fine"]), 2) if house is not None else 0.0
            if paid > 0:
                house.gold -= paid
                sim.governor.treasury += paid               # stays inside the city: no outside flow
            a["status"], a["paid"], a["closed"] = "fined", paid, int(turn)
            self.this_turn["fines"] = round(self.this_turn["fines"] + paid, 2)
            book = getattr(sim, "messages", None)
            if a.get("bribe") and book is not None and a["bribe"]["msg"] in getattr(book, "open", {}):
                book.close(a["bribe"]["msg"], "expired", turn, "el acta se cobró")
            self._ev(turn, "fined", "{} paga {:.0f} pesos de multa por vender sobre la tasa (acta #{} del fiel ejecutor {}).".format(
                a["house"], paid, a["id"], a["officer"]), house=a["house"], officer=a["officer"], acta=a["id"], fine=a["fine"], paid=paid)

    # ------------------------------------------------------------------ the record
    def snapshot(self, sim: Any, turn: int, over: Optional[dict] = None) -> dict:
        out = {"officer": officer(sim, turn), "next_officer": officer(sim, int(turn) + 1),
               "inspected": dict(self.last),
               "short": dict(getattr(self, "short", {}) or {}),
               "over_cap": {h: {g: dict(v, qty=round(v["qty"], 2), excess=round(v["excess"], 2)) for g, v in gs.items()}
                            for h, gs in (over or {}).items()},
               "overcharging": {h: dict(gs) for h, gs in self.overcharge.items()},
               "actas": [{k: (dict(v) if isinstance(v, dict) else v) for k, v in a.items()} for a in self.open_actas()],
               "events": list(self.events),
               "turn": dict(self.this_turn)}
        self.events, self.this_turn = [], self._blank()
        return out


def _find(sim: Any, name: str) -> Any:
    return next((a for a in getattr(sim, "agents", None) or [] if a.name == name and not getattr(a, "bankrupt", False)), None)


def _es(good: str) -> str:
    return GOOD_ES.get(good) or str((getattr(config, "ABASTO_GOODS", {}).get(good) or {}).get("name") or good.replace("_", " "))


def book(sim: Any) -> Optional[FielBook]:
    """The world's book, or None while the office is off. A world that has none (saved before it) gets one."""
    b = getattr(sim, "fiel", None)
    if b is None and on(sim):
        b = sim.fiel = FielBook()
    market = getattr(sim, "market", None)
    if b is not None and market is not None and getattr(market, "fiel", None) is not b:
        market.fiel = b                                  # the plaza reads who asks over the cap (market.clear)
    return b
