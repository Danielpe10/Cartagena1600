"""
c1600/systems/censos.py -- censos: the convent lends against a building (docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §5;
rulings E41: now, with a convent lender; E52: the convent is a fund, founded with the world, and sells what it seizes
at auction).

- **The fund.** The convent (config.CENSO_LENDER) is a fund, not a house: it never trades, hires or fails. It is founded
  with the world (CENSO_FUND_START) and counted in the money stock (engine.money_stock). A world saved before censos,
  or run with them off, gets its fund on its first turn with them on, from outside the city (ledger CAMPO).
- **The censo.** A house pledges one of its buildings and takes up to CENSO_MAX_SHARE of its appraisal (the building's
  works at base prices in its material, as the licence values them, and a farm's fields at CENSO_FIELD_VALUE). One
  censo a building; a pledged building is not pledged again. Not a bodega (it holds other houses' goods), not a
  cistern (one a house, E51), not a ruin, not a building under works, not a player's.
- **Interest without end.** CENSO_RATE a turn on the principal (7.14% a year, the legal rate until 1608), no due date,
  until the house redeems the principal and what interest it owes (REDIMIR). Each turn the house pays what it owes
  from its cash above CENSO_PAY_RESERVE (nothing: a censo is a charge on the building); what it cannot pay is arrears. Interest pays the clergy (middle stratum,
  CENSO_CLERGY_SHARE) and church works (their hands, the poor stratum): sinks pay someone. Interest stops while the
  slow clock is held (the 1586 prologue), as a loan's does.
- **Seizure.** CENSO_ARREARS_TURNS turns running with interest unpaid, or the house's quiebra, and the convent takes the
  building: the quiebra path seizes it instead of writing the censo off. A building under works is taken when its
  work is done or abandoned.
- **The remate.** A seized building is cried for CENSO_REMATE_TURNS turns from a floor of CENSO_REMATE_FLOOR_SHARE of
  its appraisal (BID remate-<n> <pesos>, through the same gates as every bid). The highest bid wins (the first given,
  between equal bids). The convent keeps the principal and the interest owed; the rest goes back to the old owner.
  Unsold, the building stands idle in the convent's hands and is cried again after CENSO_RECRY_TURNS, the floor lowered.
  Sold under what was owed, the fund bears the loss.
- **The Crown's remates (E83).** A building the Governor revokes for cause (agent_actions, REVOKE <house> building;
  config.CROWN_REVOKE_ON) is cried here too, its seller the Crown (cry_for_crown): the same floor, turns, bids and
  second cries. The whole price goes to the Real Caja (the Governor's treasury; Daniel, 2026-12-22: the Crown keeps
  all); the house it was taken from may not bid for it; unsold, the building stands idle in the Crown's hands and is
  cried again.

State and rules only, like abasto.py. Orders reach it through agent_actions (CENSO, REDIMIR, BID), and the rule-driven
houses' orders are given there too (agent_actions.rule_house_censos, censo_turn), so every house passes the same gates.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from c1600.sim import config, ledger
from c1600.systems import obras

PLEDGE_KINDS = ("farm", "mill", "workshop")
REMATE = "remate-"                 # a remate's word in a BID: remate-3
PENNY = 0.005                      # arrears under half a centavo are no arrears (rounding)
CROWN = "crown"                    # a remate's seller when the Governor revoked the building (E83); else the convent
_CROWN_ES = {"El": "La Real Hacienda", "el": "la Real Hacienda", "al": "a la Real Hacienda", "del": "de la Real Hacienda",
             "": "Real Hacienda"}


def on(sim: Any = None) -> bool:
    return bool(getattr(config, "CENSOS_ON", False))


def in_arrears(c: dict) -> bool:
    """A censo with interest unpaid (more than PENNY)."""
    return float(c["arrears"]) > PENNY


def lender(article: str = "el") -> str:
    """The convent's name with an article: el / al / del Convento ..., or bare ("")."""
    name = str(getattr(config, "CENSO_LENDER", "Convento"))
    return "{} {}".format(article, name) if article else name


def seller(r: dict, article: str = "el") -> str:
    """Who cries this remate, with an article (as lender): the convent, or the Crown for a revoked building."""
    return _CROWN_ES[article] if r.get("seller") == CROWN else lender(article)


def appraisal(b: Any) -> float:
    """What the convent holds a building worth: its works at base prices in its material (a damaged one at
    CENSO_DAMAGED_SHARE, a ruin at nothing), and a farm's fields at CENSO_FIELD_VALUE each."""
    kind = obras.kind_of(b)
    if kind not in PLEDGE_KINDS:
        return 0.0
    cond = obras.condition_of(b)
    share = 1.0 if cond == "sound" else float(config.CENSO_DAMAGED_SHARE) if cond == "damaged" else 0.0
    works = obras.cost(obras.plan(kind, obras.material_of(b), "new")) * share
    land = float(getattr(b, "land", 0) or 0) * float(config.CENSO_FIELD_VALUE) if kind == "farm" else 0.0
    return round(works + land, 2)


def unfit(b: Any) -> Optional[str]:
    """Why this building cannot be pledged, in Spanish; None if it can (pledged already is the book's to say)."""
    from c1600.systems import agua
    kind = obras.kind_of(b)
    if kind not in PLEDGE_KINDS:
        return "una {} no se da en censo: guarda géneros ajenos".format(obras.KIND_ES.get(kind, kind))
    if getattr(b, "is_player_owned", False):
        return "es un edificio del jugador"
    if agua.is_cistern(b):
        return "un aljibe no se da en censo"
    if obras.condition_of(b) == "razed":
        return "en ruinas no vale de prenda"
    if obras.open_work(b) is not None:
        return "con la obra abierta no se da en prenda"
    return None


def word(text: Any) -> Optional[str]:
    """The remate a word names in a BID (remate-3, remate3, remate #3), or None."""
    t = "".join(str(text or "").lower().split()).replace("#", "").replace("_", "-")
    if t.startswith("remate"):
        n = t[len("remate"):].lstrip("-")
        if n.isdigit():
            return REMATE + n
    return None


def _find(sim: Any, name: str) -> Any:
    for a in getattr(sim, "agents", None) or []:
        if getattr(a, "name", None) == name:
            return a
    return None


class CensoBook:
    def __init__(self, fund: float) -> None:
        self.fund = round(float(fund), 2)          # the convent's cash: counted in the money stock
        self.next_id = 1
        self.seq = 0
        self.censos: Dict[int, dict] = {}          # id -> {house, building, place, principal, arrears, arrears_turns, status ...}
        self.remates: Dict[int, dict] = {}         # id -> {building, place, from, floor, opened, closes, bids, status ...}
        self.events: List[dict] = []               # since the last snapshot
        self.this_turn = self._blank()

    @staticmethod
    def _blank() -> dict:
        return {"lent": 0.0, "interest": 0.0, "clergy": 0.0, "works": 0.0, "redeemed": 0.0, "seized": 0,
                "sold": 0.0, "to_owners": 0.0, "loss": 0.0, "crown_taken": 0, "crown_sold": 0.0}

    def _id(self) -> int:
        i = self.next_id
        self.next_id += 1
        return i

    def _ev(self, turn: int, kind: str, text: str, **kw: Any) -> None:
        self.events.append(dict(kw, turn=int(turn), kind=kind, description=text))

    # ------------------------------------------------------------------ queries
    def open_censos(self) -> List[dict]:
        return [c for c in self.censos.values() if c["status"] == "open"]

    def of(self, house: str) -> List[dict]:
        return sorted((c for c in self.open_censos() if c["house"] == house), key=lambda c: c["id"])

    def on_building(self, b: Any) -> Optional[dict]:
        return next((c for c in self.open_censos() if c["building"] is b), None)

    @staticmethod
    def interest(c: dict) -> float:
        return round(float(c["principal"]) * float(config.CENSO_RATE), 2)

    @classmethod
    def behind(cls, c: dict) -> bool:
        """A year of interest unpaid: the arrears have reached CENSO_ARREARS_TURNS turns' interest. A house that pays
        part of each turn's interest falls behind more slowly than one that pays nothing."""
        return float(c["arrears"]) >= int(config.CENSO_ARREARS_TURNS) * cls.interest(c) - PENNY

    @staticmethod
    def owed(c: dict) -> float:
        return round(float(c["principal"]) + float(c["arrears"]), 2)

    def lendable(self) -> float:
        return max(0.0, round(self.fund - float(config.CENSO_FUND_KEEP), 2))

    def most_on(self, b: Any) -> float:
        """The most the convent lends on this building now."""
        return round(min(float(config.CENSO_MAX_SHARE) * appraisal(b), self.lendable()), 2)

    def open_remates(self) -> List[dict]:
        return sorted((r for r in self.remates.values() if r["status"] == "open"), key=lambda r: r["id"])

    def remate(self, obra: str) -> Optional[dict]:
        w = word(obra)
        return self.remates.get(int(w[len(REMATE):])) if w else None

    def top_bid(self, r: dict) -> Optional[Tuple[str, dict]]:
        if not r["bids"]:
            return None
        return min(r["bids"].items(), key=lambda kv: (-kv[1]["price"], kv[1]["seq"]))

    # ------------------------------------------------------------------ money
    def _pay_church(self, amount: float) -> None:
        """Interest paid: the clergy (middle stratum) and church works (their hands, the poor stratum)."""
        amount = round(float(amount), 2)
        if amount <= 0:
            return
        clergy = round(amount * float(config.CENSO_CLERGY_SHARE), 2)
        ledger.household("middle", clergy, "censo: clero")
        ledger.household("poor", round(amount - clergy, 2), "censo: obras de la iglesia")
        self.this_turn["interest"] = round(self.this_turn["interest"] + amount, 2)
        self.this_turn["clergy"] = round(self.this_turn["clergy"] + clergy, 2)
        self.this_turn["works"] = round(self.this_turn["works"] + amount - clergy, 2)

    # ------------------------------------------------------------------ CENSO (gates)
    def take(self, sim: Any, agent: Any, name: str, b: Any, act: dict, turn: int, dry: bool) -> Tuple[bool, str]:
        """CENSO <building> <pesos> on this building, through the gates; on refusal act["_gate"] names the gate."""
        place = obras.place_of(b)
        why = unfit(b)
        if why is not None:
            act["_gate"] = "standing"
            return False, "su {}: {}".format(place, why)
        if self.on_building(b) is not None:
            act["_gate"] = "standing"
            return False, "su {} ya está dada en censo".format(place)
        late = [c for c in self.of(name) if in_arrears(c)]
        if late:
            act["_gate"] = "rate"
            return False, "debe {:.0f} pesos de réditos al convento: no da otro censo a quien no paga".format(
                sum(c["arrears"] for c in late))
        amount = round(float(act["amount"]), 2)
        if amount < float(config.CENSO_MIN):
            act["_gate"] = "legality"
            return False, "el convento no da censo de menos de {:.0f} pesos".format(float(config.CENSO_MIN))
        top_share = round(float(config.CENSO_MAX_SHARE) * appraisal(b), 2)
        if amount > top_share + 1e-6:
            act["_gate"] = "means"
            return False, "su {} vale {:.0f} para el convento: da hasta {:.0f} sobre él".format(place, appraisal(b), top_share)
        if amount > self.lendable() + 1e-6:
            act["_gate"] = "means"
            return False, "{} no tiene {:.0f} pesos que dar a censo: le quedan {:.0f}".format(lender("El"), amount, self.lendable())
        act["place"], act["amount"] = place, amount
        if not dry:
            cid = self._id()
            self.censos[cid] = {"id": cid, "house": name, "building": b, "place": place, "kind": obras.kind_of(b),
                                "principal": amount, "rate": float(config.CENSO_RATE), "issued": int(turn),
                                "arrears": 0.0, "arrears_turns": 0, "paid": 0.0, "status": "open"}
            self.fund = round(self.fund - amount, 2)
            agent.gold += amount
            self.this_turn["lent"] = round(self.this_turn["lent"] + amount, 2)
            self._ev(turn, "censo", "{} toma {:.0f} pesos a censo del {} sobre su {}.".format(name, amount, lender(""), place),
                     house=name, id=cid, amount=amount, place=place)
        return True, "toma {:.0f} pesos a censo sobre su {}: {:.1f} de réditos por vuelta ({:.2%} al año), sin plazo".format(
            amount, place, round(amount * float(config.CENSO_RATE), 2), float(config.CENSO_RATE) * int(config.TURNS_PER_YEAR))

    # ------------------------------------------------------------------ REDIMIR (gates)
    def redeem(self, sim: Any, agent: Any, name: str, c: dict, act: dict, turn: int, dry: bool) -> Tuple[bool, str]:
        owed = self.owed(c)
        if float(agent.gold) < owed:
            act["_gate"] = "means"
            return False, "redimir el censo de su {} cuesta {:.0f} pesos: la caja tiene {:.0f}".format(c["place"], owed, float(agent.gold))
        act["place"], act["paid"] = c["place"], owed
        if not dry:
            agent.gold -= owed
            self.fund = round(self.fund + c["principal"], 2)
            self._pay_church(c["arrears"])
            c["paid"] = round(c["paid"] + c["arrears"], 2)
            c["arrears"], c["status"], c["closed"] = 0.0, "redeemed", int(turn)
            self.this_turn["redeemed"] = round(self.this_turn["redeemed"] + c["principal"], 2)
            self._ev(turn, "redimido", "{} redime el censo de su {}: {:.0f} pesos al {}.".format(name, c["place"], owed, lender("")),
                     house=name, id=c["id"], amount=owed, place=c["place"])
        return True, "redime el censo de su {}: paga {:.0f} pesos y la libra".format(c["place"], owed)

    # ------------------------------------------------------------------ BID at a remate (gates)
    def bid(self, sim: Any, agent: Any, name: str, act: dict, turn: int, dry: bool) -> Tuple[bool, str]:
        r = self.remate(act["obra"])
        if r is None or r["status"] != "open":
            act["_gate"] = "legality"
            return False, "{} no remata ahora ese edificio".format(seller(r, "El") if r else lender("El"))
        if r.get("seller") == CROWN and name == r["from"]:
            act["_gate"] = "standing"                 # no buy-back (Daniel, 2026-12-22)
            return False, "la Real Hacienda no vende {} a la casa a la que se lo tomó".format(obras.place_art(r["building"], "el"))
        if not isinstance(getattr(agent, "licenses", None), set) or not hasattr(agent, "add_building") \
                or any(getattr(x, "is_player_owned", False) for x in getattr(agent, "buildings", None) or []):
            act["_gate"] = "standing"
            return False, "sólo una casa que dirige sus propios edificios puja en un remate"
        price = round(float(act["price"]), 2)
        if price < r["floor"] - 1e-6:
            act["_gate"] = "legality"
            return False, "la postura mínima del remate de {} es {:.0f}".format(r["place"], r["floor"])
        mine = r["bids"].get(name)
        if mine is not None and price <= mine["price"] + 1e-6:
            act["_gate"] = "rate"
            return False, "ya pujó {:.0f}: una segunda puja sólo más alta".format(mine["price"])
        if float(agent.gold) < price:
            act["_gate"] = "means"
            return False, "la puja es de {:.0f} pesos y la caja tiene {:.0f}".format(price, float(agent.gold))
        act["price"] = price
        if not dry:
            self.seq += 1
            r["bids"][name] = {"price": price, "turn": int(turn), "seq": self.seq}
        top = self.top_bid(r) if not dry else None
        lead = "" if top is None else (": va primera" if top[0] == name else ": la mejor es {:.0f}".format(top[1]["price"]))
        return True, "puja {:.0f} por {} en el remate {} (cierra en la vuelta {}){}".format(
            price, obras.place_art(r["building"], "el"), seller(r, "del"), r["closes"], lead)

    # ------------------------------------------------------------------ the turn: interest, arrears, seizure
    def collect(self, sim: Any, turn: int, held: bool = False) -> List[Any]:
        """Each turn, in the credit step: every open censo's interest is paid from the house's cash above
        CENSO_PAY_RESERVE, or falls into arrears; arrears of CENSO_ARREARS_TURNS turns' interest, or the house's quiebra,
        and the building is seized and cried. Returns the buildings that left their houses."""
        moved = []
        for c in sorted(self.open_censos(), key=lambda c: c["id"]):
            house, b = _find(sim, c["house"]), c["building"]
            if house is None or b not in (getattr(house, "buildings", None) or []):
                c["status"], c["closed"] = "lost", int(turn)            # no building left to take: the fund bears it
                self.this_turn["loss"] = round(self.this_turn["loss"] + c["principal"], 2)
                self._ev(turn, "censo_perdido", "{} pierde el censo de {} sobre su {}: el edificio ya no es suyo.".format(
                    lender("El"), c["house"], c["place"]), house=c["house"], id=c["id"], amount=c["principal"])
                continue
            if getattr(house, "bankrupt", False):
                if self._seize(sim, c, house, turn, "quiebra"):
                    moved.append(b)
                continue
            due = round(c["arrears"] + (0.0 if held else self.interest(c)), 2)
            pay = round(min(due, max(0.0, float(house.gold) - float(config.CENSO_PAY_RESERVE))), 2)
            if pay > 0:
                house.gold -= pay
                self._pay_church(pay)
                c["paid"] = round(c["paid"] + pay, 2)
            c["arrears"] = round(due - pay, 2)
            c["arrears_turns"] = c["arrears_turns"] + 1 if in_arrears(c) else 0
            if self.behind(c) and self._seize(sim, c, house, turn, "rezago"):
                moved.append(b)
        return moved

    def _seize(self, sim: Any, c: dict, house: Any, turn: int, why: str) -> bool:
        b = c["building"]
        if obras.open_work(b) is not None:            # taken when its work is done or abandoned
            c["waiting"] = why
            return False
        b.workers = 0
        b.player_worker_target, b.player_price_targets, b.player_input_orders = None, {}, {}
        b.owner = None
        house.buildings.remove(b)
        c["status"], c["closed"], c["why"] = "seized", int(turn), why
        rid = self._id()
        a = appraisal(b)
        floor = round(max(float(config.CENSO_BID_STEP), a * float(config.CENSO_REMATE_FLOOR_SHARE)), 2)
        self.remates[rid] = {"id": rid, "censo": c["id"], "building": b, "place": c["place"], "kind": c["kind"],
                             "material": obras.material_of(b), "condition": obras.condition_of(b), "from": c["house"],
                             "principal": c["principal"], "arrears": c["arrears"], "appraisal": a, "floor": floor,
                             "opened": int(turn), "closes": int(turn) + int(config.CENSO_REMATE_TURNS), "cries": 1,
                             "bids": {}, "status": "open", "next_cry": None}
        self.this_turn["seized"] += 1
        self._ev(turn, "censo_embargo", "{} toma {} de {} por {}{} y {} saca a remate (remate-{}, postura {:.0f}).".format(
            lender("El"), obras.place_art(b, "el"), c["house"], "quiebra" if why == "quiebra" else "réditos sin pagar",
            "" if why == "quiebra" else " ({:.0f} pesos)".format(c["arrears"]), "la" if obras.place_fem(b) else "lo", rid, floor),
            house=c["house"], id=c["id"], remate=rid, place=c["place"], why=why)
        return True

    # ------------------------------------------------------------------ the Crown's remates (E83)
    def cry_for_crown(self, sim: Any, house: Any, b: Any, turn: int, why: str) -> dict:
        """A building the Governor revoked for cause leaves its house and the Crown cries it here, from the convent's
        floor (CENSO_REMATE_FLOOR_SHARE of its appraisal), for CENSO_REMATE_TURNS turns. `why`: conviction or debt."""
        b.workers = 0
        b.player_worker_target, b.player_price_targets, b.player_input_orders = None, {}, {}
        b.owner = None
        house.buildings.remove(b)
        rid = self._id()
        a = appraisal(b)
        floor = round(max(float(config.CENSO_BID_STEP), a * float(config.CENSO_REMATE_FLOOR_SHARE)), 2)
        place = obras.place_of(b)
        self.remates[rid] = {"id": rid, "censo": None, "seller": CROWN, "why": why, "building": b, "place": place,
                             "kind": obras.kind_of(b), "material": obras.material_of(b), "condition": obras.condition_of(b),
                             "from": house.name, "principal": 0.0, "arrears": 0.0, "appraisal": a, "floor": floor,
                             "opened": int(turn), "closes": int(turn) + int(config.CENSO_REMATE_TURNS), "cries": 1,
                             "bids": {}, "status": "open", "next_cry": None}
        self.this_turn["crown_taken"] = self.this_turn.get("crown_taken", 0) + 1                 # a turn begun by older code
        self._ev(turn, "comiso", "{} pierde {} por {}: la Real Hacienda {} saca a remate (remate-{}, postura {:.0f}).".format(
            house.name, obras.place_art(b, "el"), "contrabando" if why == "conviction" else "multas sin pagar",
            "la" if obras.place_fem(b) else "lo", rid, floor), house=house.name, remate=rid, place=place, why=why)
        return self.remates[rid]

    # ------------------------------------------------------------------ the turn: remates close and are cried
    def step(self, sim: Any, turn: int) -> List[Any]:
        """Each turn, in the credit step before the convent collects: remates due close (the highest bid that can still
        pay wins); unsold buildings wait and are cried again, the floor lowered. Returns the buildings sold (now in
        their new houses; they hire from the next turn)."""
        sold = []
        for r in self.open_remates():
            if turn < r["closes"]:
                continue
            for bidder, bd in sorted(r["bids"].items(), key=lambda kv: (-kv[1]["price"], kv[1]["seq"])):
                buyer = _find(sim, bidder)
                if buyer is None or getattr(buyer, "bankrupt", False) or float(buyer.gold) < bd["price"]:
                    continue
                self._sell(sim, r, buyer, bd["price"], turn)
                sold.append(r["building"])
                break
            else:
                r["status"], r["next_cry"] = "idle", int(turn) + int(config.CENSO_RECRY_TURNS)
                low = round(r["appraisal"] * float(config.CENSO_REMATE_FLOOR_MIN), 2)
                r["floor"] = round(max(low, r["floor"] * float(config.CENSO_REMATE_FLOOR_STEP)), 2)
                self._ev(turn, "remate_desierto", "Nadie puja por {} que fue de {}: {} {} guarda y {} pregona otra vez en la vuelta {}.".format(
                    obras.place_art(r["building"], "el"), r["from"], seller(r, "el"), *(["la" if obras.place_fem(r["building"]) else "lo"] * 2),
                    r["next_cry"]), remate=r["id"], place=r["place"])
        for r in sorted(self.remates.values(), key=lambda r: r["id"]):
            if r["status"] == "idle" and r["next_cry"] is not None and turn >= r["next_cry"]:
                r.update(status="open", opened=int(turn), closes=int(turn) + int(config.CENSO_REMATE_TURNS),
                         cries=r["cries"] + 1, bids={}, next_cry=None)
                self._ev(turn, "remate", "{} pregona de nuevo {} que fue de {} (remate-{}, postura {:.0f}).".format(
                    seller(r, "El"), obras.place_art(r["building"], "el"), r["from"], r["id"], r["floor"]), remate=r["id"], place=r["place"])
        return sold

    def _sell(self, sim: Any, r: dict, buyer: Any, price: float, turn: int) -> None:
        price = round(float(price), 2)
        buyer.gold -= price
        if r.get("seller") == CROWN:                  # a revoked building: the Crown keeps the whole price (E83)
            sim.governor.treasury += price
            self.this_turn["crown_sold"] = round(self.this_turn.get("crown_sold", 0.0) + price, 2)   # a turn begun by older code
            self._hand_over(r, buyer, price, turn, 0.0)
            return
        to_principal = min(price, float(r["principal"]))
        self.fund = round(self.fund + to_principal, 2)
        rest = round(price - to_principal, 2)
        to_interest = round(min(rest, float(r["arrears"])), 2)
        self._pay_church(to_interest)
        surplus = round(rest - to_interest, 2)
        old = _find(sim, r["from"])
        if surplus > 0:
            if old is not None:
                old.gold += surplus
                self.this_turn["to_owners"] = round(self.this_turn["to_owners"] + surplus, 2)
            else:
                self.fund = round(self.fund + surplus, 2)
        loss = round(max(0.0, float(r["principal"]) - to_principal), 2)
        self.this_turn["loss"] = round(self.this_turn["loss"] + loss, 2)
        self.this_turn["sold"] = round(self.this_turn["sold"] + price, 2)
        self._hand_over(r, buyer, price, turn, surplus)

    def _hand_over(self, r: dict, buyer: Any, price: float, turn: int, surplus: float) -> None:
        """The building sold at a remate joins its buyer's house, which holds its licence from now."""
        b = r["building"]
        b.player_worker_target, b.player_price_targets, b.player_input_orders = None, {}, {}
        b.workers = 0
        buyer.add_building(b, pay_construction=False)
        kind = obras.kind_of(b)
        buyer.licenses.add("farm" if kind == "farm" else "industry")
        if hasattr(buyer, "_agent_type_from_licenses"):          # the alcabala tier follows the licences (as FOUND)
            buyer.agent_type = buyer._agent_type_from_licenses()
        b.licence = {"turn": int(turn), "fee": 0.0, "house": buyer.name, "how": "remate"}
        r.update(status="sold", winner=buyer.name, price=price, sold=int(turn))
        self._ev(turn, "remate_vendido", "{} compra en remate {} que fue de {} por {:.0f} pesos{}.".format(
            buyer.name, obras.place_art(b, "el"), r["from"], price,
            "" if surplus <= 0 else "; {:.0f} vuelven a {}".format(surplus, r["from"])),
            house=buyer.name, remate=r["id"], place=r["place"], price=price, surplus=surplus)

    # ------------------------------------------------------------------ the record
    def snapshot(self, turn: int) -> dict:
        out = {"fund": round(self.fund, 2), "lender": lender(""),
               "lent_out": round(sum(c["principal"] for c in self.open_censos()), 2),
               "open": len(self.open_censos()),
               "in_arrears": sum(1 for c in self.open_censos() if in_arrears(c)),
               "censos": {str(c["id"]): {"house": c["house"], "place": c["place"], "principal": c["principal"],
                                         "arrears": c["arrears"], "arrears_turns": c["arrears_turns"]}
                          for c in self.open_censos()},
               "remates": [{"id": r["id"], "place": r["place"], "from": r["from"], "floor": r["floor"], "seller": r.get("seller", "convent"),
                            "closes": r["closes"], "status": r["status"], "bids": len(r["bids"]),
                            "next_cry": r["next_cry"]}
                           for r in sorted(self.remates.values(), key=lambda r: r["id"]) if r["status"] != "sold"],
               "turn": dict(self.this_turn)}
        self.this_turn = self._blank()
        return out

    def take_events(self) -> List[dict]:
        ev, self.events = self.events, []
        return ev


def found() -> CensoBook:
    """The convent's book at the start of a world: its fund founded with the world (E52)."""
    return CensoBook(float(config.CENSO_FUND_START))


def book(sim: Any) -> Optional[CensoBook]:
    """The world's book, or None while censos are off. A world that has none (saved before censos, or run with them
    off) gets its fund on its first turn with them on, from outside the city (ledger CAMPO), so no peso is unexplained."""
    b = getattr(sim, "censos", None)
    if b is None and on(sim):
        b = sim.censos = found()
        ledger.outside(ledger.CAMPO, b.fund, "the convent's fund in an older world")
    return b


# --------------------------------------------------------------------------- the briefing
def lines_for(sim: Any, name: str) -> List[str]:
    """What a house owes the convent, and how near it stands to losing the building (for its briefing)."""
    b = getattr(sim, "censos", None)
    if b is None:
        return []
    return ["  " + censo_text(c) + "." for c in shown(b, name)] + rest_lines(b, name)


def censo_text(c: dict) -> str:
    """One censo as the briefing tells it (with its REDIMIR when the house can pay it off)."""
    year = int(config.CENSO_ARREARS_TURNS) * CensoBook.interest(c)
    late = "" if not in_arrears(c) else "; {:.0f} unpaid (at {:.0f} it is seized and sold)".format(c["arrears"], year)
    return "Censo on your {}: {:.0f} pesos, {:.1f} a turn, no due date{}".format(
        c["place"], c["principal"], CensoBook.interest(c), late)


def rest_lines(b: CensoBook, name: str) -> List[str]:
    """The censos past CENSO_BRIEF_MAX, counted in one line."""
    mine = shown(b, name)
    rest = [c for c in b.of(name) if c not in mine]
    if not rest:
        return []
    return ["  ...and {} more censo{}, {:.0f} pesos in all, {:.0f} unpaid.".format(
        len(rest), "" if len(rest) == 1 else "s", sum(c["principal"] for c in rest), sum(c["arrears"] for c in rest))]


def shown(b: CensoBook, name: str) -> List[dict]:
    """The censos a house's briefing shows, CENSO_BRIEF_MAX of them: the nearest to seizure first, then the largest."""
    near = lambda c: c["arrears"] / max(1e-9, int(config.CENSO_ARREARS_TURNS) * CensoBook.interest(c))
    return sorted(b.of(name), key=lambda c: (-near(c), -c["principal"], c["id"]))[:max(0, int(config.CENSO_BRIEF_MAX))]


# --------------------------------------------------------------------------- the run's report
def report(log: List[dict]) -> Optional[dict]:
    """The convent's book over a run, read from the turn logs alone (for run.txt): the fund and what is
    lent out at the last turn, the run's totals, the censos still open and the remates not yet sold (a building in an
    open remate is in no house, so no other part of the report shows it). None when no turn carries the book."""
    turns = [tl for tl in log if tl.get("censos")]
    if not turns:
        return None
    last = turns[-1]["censos"]
    totals: Dict[str, float] = dict.fromkeys(CensoBook._blank(), 0.0)
    for tl in turns:
        for k, v in (tl["censos"].get("turn") or {}).items():
            totals[k] = totals.get(k, 0.0) + float(v or 0)
    return {"turn": int(turns[-1].get("turn", 0) or 0), "lender": last.get("lender") or lender(""),
            "fund": float(last.get("fund", 0.0)), "lent_out": float(last.get("lent_out", 0.0)),
            "open": int(last.get("open", 0)), "in_arrears": int(last.get("in_arrears", 0)),
            "totals": {k: round(v, 2) for k, v in totals.items()},
            "censos": sorted((dict(c, id=int(i)) for i, c in (last.get("censos") or {}).items()),
                             key=lambda c: (-float(c["arrears"]), -float(c["principal"]), c["id"])),
            "remates": list(last.get("remates") or []),
            "series": [{"turn": int(tl.get("turn", 0) or 0), "fund": float(tl["censos"].get("fund", 0.0)),
                        "lent_out": float(tl["censos"].get("lent_out", 0.0))} for tl in turns]}


def report_lines(log: List[dict]) -> List[str]:
    """The convent's part of run.txt's final report (report() as text); nothing when censos were off."""
    r = report(log)
    if r is None:
        return []
    t = r["totals"]
    out = ["  CONVENT ({})  |  fund={:.0f}PoE  lent out={:.0f}PoE  open censos={} ({} in arrears)".format(
               r["lender"], r["fund"], r["lent_out"], r["open"], r["in_arrears"]),
           "    Over the run: lent {:.0f}, redeemed {:.0f}, interest {:.0f} (clergy {:.0f}, church works {:.0f})".format(
               t["lent"], t["redeemed"], t["interest"], t["clergy"], t["works"]),
           "    Seized {:.0f}; sold at remate for {:.0f} ({:.0f} back to old owners); the fund lost {:.0f}".format(
               t["seized"], t["sold"], t["to_owners"], t["loss"])]
    if t.get("crown_taken"):
        out.append("    The Crown (E83): {:.0f} buildings revoked for cause; sold at remate for {:.0f}, all to the Real Caja".format(
            t["crown_taken"], t.get("crown_sold", 0.0)))
    if r["censos"]:
        out.append("    Open censos:")
        out += ["      {:<24} {:<16} principal {:>6.0f}  unpaid {:>6.0f}".format(
                    c["house"], c["place"], float(c["principal"]), float(c["arrears"])) for c in r["censos"]]
    if r["remates"]:
        out.append("    Remates not sold (the building stands in the convent's hands):")
        out += ["      {}{:<4} {:<16} was {:<24} floor {:>5.0f}  {}".format(
                    REMATE, m["id"], m["place"], m["from"], float(m["floor"]),
                    "cried until turn {}, {} bid{}".format(m["closes"], m["bids"], "" if m["bids"] == 1 else "s")
                    if m["status"] == "open" else "cried again at turn {}".format(m["next_cry"]))
                for m in r["remates"]]
    return out
