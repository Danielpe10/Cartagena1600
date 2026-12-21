# -*- coding: utf-8 -*-
"""c1600/systems/muralla.py -- the wall by auction (remate): the contracts slice, step D.

Design: docs/core/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes) §5a (remate, por administración) and
docs/world/GAME_CONCEPT.md (branch human-seat) §6 (the wall as a public work); plan:
docs/archive/HANDOFF_2026-12-04_ashes_and_construction.md (branch art-ashes), "The next build" D.

The Governor's muralla line is config.MURALLA_STRETCHES stretches (lienzos). Each
stretch is a work in the book of works (obras.WorksBook, kind "public"): it takes
MURALLA_STRETCH_MATERIALS (piedra, cal, and since E74 fired brick and cut timber), MURALLA_STRETCH_LABOUR
and MURALLA_STRETCH_TURNS. A standing stretch is mended by the Crown every MURALLA_REPAIR_EVERY turns (E74).

The remate, each turn (Muralla.step, after the works advance):
  1. The Crown cries the next stretch (pregón) when no auction is open, fewer than
     MURALLA_MAX_UNDER_WORKS stretches are under works, and the treasury holds what it
     already owes on the line plus the stretch's ceiling plus MURALLA_TREASURY_FLOOR.
     Ceiling = materials at today's market prices + labour, x MURALLA_CEILING_MARGIN.
  2. For MURALLA_AUCTION_TURNS turns houses may `BID muralla <price>` (agent_actions,
     the same gates for agents, rule-driven houses and a player's building house):
     standing: a live house holding the MURALLA_BID_LICENCE licence; legality: a stretch
     is cried, the price is at most the ceiling and at least MURALLA_BID_FLOOR_SHARE of
     it; means: cash >= MURALLA_BID_MIN_CASH and >= MURALLA_BID_CASH_SHARE x the price;
     rate: no stretch already in its charge, and a second bid only lower than its first;
     a house whose contract failed bids for no stretch for MURALLA_FAILED_BAR_TURNS turns
     and never again for the stretch it failed (standing; QA 2026-12-04, finding 2).
  3. When the auction closes the lowest bid wins (the earliest on a tie). The stretch
     becomes a work of the winning house (mode "remate"): it buys the materials on the
     market (Casa.desired_purchase asks for what its works need) and pays the labour
     through ledger.household, as for any work. The treasury pays the winner in
     instalments as the stretch progresses: MURALLA_ADVANCE_SHARE at the award, the
     share of the price for each turn of work done, the MURALLA_RETENTION_SHARE when
     the stretch stands. Treasury -> house is inside the city: like the royal depot's
     purchases and the Crown's fines, it moves no outside account; each payment is in
     the stretch's "paid" and in turn_log["muralla"]["paid_this_turn"].
  4. A winner that fails to deliver (its work abandoned by the book: stalled or
     bankrupt; or not standing by award + turns + MURALLA_GRACE_TURNS) loses the
     contract and is fined MURALLA_PENALTY_SHARE x the price (agent_actions._crown_fine:
     what its cash cannot pay it owes the Crown), and is barred (step 2). The stretch is cried again.
  5. No bidder: the Crown builds it por administración, owner = the Crown (its cash
     is the treasury): MURALLA_ADMIN_COST_FACTOR x the materials and the labour; it
     buys the materials from the houses that hold them at the market price (never a
     house's own inputs or what its works need), at most MURALLA_ADMIN_TREASURY_SHARE
     of the treasury a turn, and pays the labour through ledger.household.

turn_log["muralla"] = {"built", "total", "in_progress", ...} for the spectator view.
State lives on the engine (sim.muralla) and is saved with it.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from c1600.sim import config
from c1600.systems import obras

OBRA = "muralla"
OBRA_WORDS = {"muralla": OBRA, "murallas": OBRA, "wall": OBRA, "lienzo": OBRA, "lienzos": OBRA}
CROWN_NAME = "La Corona"
MODE_ES = {"remate": "por remate", "administracion": "por administración"}


class Lienzo:
    """A stretch of the wall: what its work in the book of works stands on."""
    building_type = OBRA
    chain = None
    is_player_owned = False
    workers = 0

    def __init__(self, n: int) -> None:
        self.n = n
        self.condition = "razed"          # not built; "sound" once it stands
        self.material = "stone"
        self.work: Optional[dict] = None
        self.works_abandoned = None


class Crown:
    """The Crown as the owner of works por administración. Its cash is the treasury."""
    name = CROWN_NAME
    bankrupt = False

    def __init__(self, governor: Any) -> None:
        self.governor = governor
        self.inventory: Dict[str, float] = {}
        self.open_works: List[dict] = []
        self.buildings: list = []
        self.cost_this_turn = 0.0

    @property
    def gold(self) -> float:
        return float(self.governor.treasury)

    @gold.setter
    def gold(self, v: float) -> None:
        self.governor.treasury = v


def stretch_plan(admin: bool = False) -> dict:
    """{"materials", "labour", "turns"} of one stretch; por administración costs more."""
    f = float(config.MURALLA_ADMIN_COST_FACTOR) if admin else 1.0
    mats = {g: int(q * f + 0.999) for g, q in config.MURALLA_STRETCH_MATERIALS.items()}
    return {"materials": mats, "labour": round(float(config.MURALLA_STRETCH_LABOUR) * f, 2),
            "turns": max(1, int(config.MURALLA_STRETCH_TURNS))}


def repair_plan() -> dict:
    """A stretch's repair (E74): MURALLA_REPAIR_SHARE of its bill por administración, one turn or more."""
    p = stretch_plan(admin=True)
    f = float(config.MURALLA_REPAIR_SHARE)
    return {"materials": {g: max(1, int(q * f + 0.999)) for g, q in p["materials"].items()},
            "labour": round(p["labour"] * f, 2), "turns": max(1, int(p["turns"] * f + 0.5))}


def _price_fn(sim: Any):
    m = getattr(sim, "market", None)
    return (lambda g: float(m.get_price(g))) if m is not None else obras.base_price


def estimate(sim: Any, own: Optional[Any] = None) -> float:
    """What a stretch costs a builder at today's prices: materials + labour. With `own`, a
    house that makes one of the materials counts it at MURALLA_RULE_OWN_COST_SHARE of the price."""
    price = _price_fn(sim)
    made = _makes(own) if own is not None else set()
    p = stretch_plan()
    share = float(config.MURALLA_RULE_OWN_COST_SHARE)
    return sum(q * price(g) * (share if g in made else 1.0) for g, q in p["materials"].items()) + p["labour"]


def _makes(agent: Any) -> set:
    from c1600.sim.resources import building_good
    return {building_good(b) for b in (getattr(agent, "buildings", None) or [])} - {None}


class Muralla:
    def __init__(self) -> None:
        self.total = int(config.MURALLA_STRETCHES)
        self.stretches: List[dict] = [
            {"n": i + 1, "state": "planned", "mode": None, "builder": None, "price": 0.0, "ceiling": 0.0,
             "paid": 0.0, "awarded": None, "due": None, "built": None, "_lienzo": Lienzo(i + 1), "_work": None}
            for i in range(self.total)]
        self.auction: Optional[dict] = None
        self.seq = 0
        self.failed = 0
        self.paid_total = 0.0
        self.crown: Optional[Crown] = None
        self.repairs: List[dict] = []      # the Crown's repair works on standing stretches (E74)
        self.paid_this_turn = 0.0
        self.barred: Dict[str, int] = {}     # house -> the first turn it may bid again, after a failed contract

    # ---------------------------------------------------------------- queries
    def barred_for(self, name: str, turn: int, n: Optional[int] = None) -> Optional[str]:
        """Why `name` may not bid now (None: it may). A house whose contract failed is barred from
        bidding until MURALLA_FAILED_BAR_TURNS turns have passed, and never again for that stretch."""
        if n is not None and name in (self.stretches[n - 1].get("failed_by") or []):
            return "no cumplió el lienzo {}: no se le vuelve a rematar".format(n)
        until = (getattr(self, "barred", None) or {}).get(name)
        if until is not None and int(turn) < until:
            return "no cumplió un remate de la muralla: no puede pujar hasta la vuelta {}".format(until)
        return None

    def count(self, state: str) -> int:
        return sum(1 for s in self.stretches if s["state"] == state)

    def built(self) -> int:
        return self.count("built")

    def under_works(self) -> List[dict]:
        return [s for s in self.stretches if s["state"] in ("remate", "administracion")]

    def contract_of(self, name: str) -> Optional[dict]:
        return next((s for s in self.stretches if s["state"] == "remate" and s["builder"] == name), None)

    def owed(self) -> float:
        """What the treasury still owes on stretches let by remate (awarded, not fully paid)."""
        return sum(max(0.0, s["price"] - s["paid"]) for s in self.stretches if s["mode"] == "remate" and s["awarded"] is not None)

    def lowest_bid(self) -> Optional[Tuple[str, dict]]:
        if not self.auction or not self.auction["bids"]:
            return None
        return min(self.auction["bids"].items(), key=lambda kv: (kv[1]["price"], kv[1]["seq"]))

    # ---------------------------------------------------------------- the bid (gates)
    def bid(self, sim: Any, agent: Any, name: str, act: dict, turn: int, dry: bool) -> Tuple[bool, str]:
        """BID <obra> <price> through the gates; on refusal act["_gate"] names the gate."""
        from c1600.houses.casa import Casa
        price = float(act["price"])
        lic = config.MURALLA_BID_LICENCE
        if not isinstance(agent, Casa) or lic not in (getattr(agent, "licenses", None) or set()):
            act["_gate"] = "standing"
            return False, "sin licencia de {} no puede contratar obra pública".format({"industry": "obraje"}.get(lic, lic))
        a = self.auction
        if a is None or a["obra"] != act["obra"]:
            act["_gate"] = "legality"
            return False, "no hay lienzo de muralla en pregón"
        if price > a["ceiling"] + 1e-6:
            act["_gate"] = "legality"
            return False, "la puja ({:.0f}) pasa del techo de {:.0f} pesos".format(price, a["ceiling"])
        floor = a["ceiling"] * float(config.MURALLA_BID_FLOOR_SHARE)
        if price < floor - 1e-6:
            act["_gate"] = "legality"
            return False, "puja temeraria: por menos de {:.0f} pesos no hay obra".format(floor)
        why = self.barred_for(name, turn, a["n"])
        if why is not None:
            act["_gate"] = "standing"
            return False, why
        need = max(float(config.MURALLA_BID_MIN_CASH), float(config.MURALLA_BID_CASH_SHARE) * price)
        if float(agent.gold) < need:
            act["_gate"] = "means"
            return False, "para pujar {:.0f} hace falta caja de {:.0f} y tiene {:.0f}".format(price, need, float(agent.gold))
        held = self.contract_of(name)
        if held is not None:
            act["_gate"] = "rate"
            return False, "ya tiene a su cargo el lienzo {}".format(held["n"])
        mine = a["bids"].get(name)
        if mine is not None and price >= mine["price"] - 1e-6:
            act["_gate"] = "rate"
            return False, "ya pujó {:.0f}: sólo puede bajar su puja".format(mine["price"])
        low = self.lowest_bid()
        if not dry:
            self.seq += 1
            a["bids"][name] = {"price": round(price, 2), "turn": int(turn), "seq": self.seq}
        return True, "puja {:.0f} pesos por el lienzo {} de la muralla (techo {:.0f}; {}; se remata al cerrar la vuelta {})".format(
            price, a["n"], a["ceiling"], "la más baja hasta ahora {:.0f}".format(low[1]["price"]) if low else "primera puja",
            a["closes"])

    # ---------------------------------------------------------------- each turn
    def step(self, sim: Any, turn: int, turn_log: dict) -> None:
        if not config.MURALLA_ENABLED:
            turn_log["muralla"] = self.snapshot()
            return
        if self.crown is None:
            self.crown = Crown(sim.governor)
        self.crown.governor = sim.governor
        events = turn_log.setdefault("events", [])
        self.paid_this_turn = 0.0
        for s in self.under_works():
            self._follow(sim, s, turn, events)
        for s in self.stretches:               # what is still owed on stretches that stand
            if s["state"] == "built" and s["mode"] == "remate" and s["paid"] < s["price"] - 0.005:
                self._pay(sim, s, s["price"] - s["paid"])
        if self.auction is not None and turn >= self.auction["closes"]:
            self._close(sim, turn, events)
        if self.auction is None:
            self._cry(sim, turn, events)
        self._repairs(sim, turn, events)
        self._crown_buys(sim, turn, events)
        turn_log["muralla"] = self.snapshot()

    def _follow(self, sim: Any, s: dict, turn: int, events: List[dict]) -> None:
        """A stretch under works: built, failed, or one more instalment."""
        lz, w = s["_lienzo"], s["_work"]
        if lz.condition == "sound":
            s["state"], s["built"] = "built", int(turn)
            s["_work"] = None
            if s["mode"] == "remate":
                self._pay(sim, s, s["price"] - s["paid"])
            events.append(_event("MURALLA_BUILT", s, "Queda en pie el lienzo {} de la muralla, {} ({}); van {} de {}.".format(
                s["n"], MODE_ES[s["mode"]], s["builder"], self.built(), self.total)))
            return
        if lz.work is None:                                   # struck from the book: stalled, or a bankrupt owner
            self._fail(sim, s, turn, events, "stalled")
            return
        if s["mode"] == "remate" and s["due"] is not None and turn > s["due"]:
            sim.obras._abandon(w, events, "late")
            self._fail(sim, s, turn, events, "late")
            return
        if s["mode"] == "remate":
            done = w["turns"] - w["turns_left"]
            adv, ret = float(config.MURALLA_ADVANCE_SHARE), float(config.MURALLA_RETENTION_SHARE)
            target = s["price"] * (adv + (1.0 - adv - ret) * done / max(1, w["turns"]))
            self._pay(sim, s, target - s["paid"])

    def _pay(self, sim: Any, s: dict, amount: float) -> float:
        """Treasury -> the builder house (inside the city: no outside account moves)."""
        amount = min(float(amount), max(0.0, float(sim.governor.treasury)))
        house = next((a for a in sim.agents if a.name == s["builder"]), None)
        if amount <= 0.005 or house is None or getattr(house, "bankrupt", False):
            return 0.0                    # nothing is paid to a house that has failed
        sim.governor.treasury -= amount
        house.gold += amount
        house.revenue_this_turn = getattr(house, "revenue_this_turn", 0.0) + amount
        s["paid"] = round(s["paid"] + amount, 4)
        self.paid_total += amount
        self.paid_this_turn += amount
        return amount

    def _fail(self, sim: Any, s: dict, turn: int, events: List[dict], why: str) -> None:
        """The work is gone from the book. A builder that fails loses the contract and pays
        the penalty; the Crown's own work just stops. Either way the stretch is cried again."""
        lz = s["_lienzo"]
        fine = 0.0
        if s["mode"] == "remate":
            self.failed += 1
            # QA 2026-12-04, finding 2: a failed builder won the same stretch again and sank its
            # materials again. It never gets this stretch again, and bids for none for a while.
            s["failed_by"] = list(s.get("failed_by") or []) + [s["builder"]]
            if not isinstance(getattr(self, "barred", None), dict):
                self.barred = {}
            self.barred[s["builder"]] = int(turn) + int(config.MURALLA_FAILED_BAR_TURNS)
            house = next((a for a in sim.agents if a.name == s["builder"]), None)
            if house is not None and not getattr(house, "bankrupt", False):
                from c1600.orders import agent_actions
                fine = round(s["price"] * float(config.MURALLA_PENALTY_SHARE), 2)
                agent_actions._crown_fine(sim, house, fine, turn)
            events.append(_event("MURALLA_FAILED", s, "{} no cumple el lienzo {} de la muralla ({}): pierde el remate{}.".format(
                s["builder"], s["n"], {"late": "pasó el plazo", "stalled": "obra parada o casa quebrada"}.get(why, why),
                "" if not fine else " y paga {:.0f} pesos de pena".format(fine))) | {"why": why, "penalty": fine})
        else:
            events.append(_event("MURALLA_STOPPED", s, "La Corona deja parado el lienzo {} de la muralla: se volverá a pregonar.".format(s["n"])))
        lz.condition, lz.work, lz.works_abandoned = "razed", None, None
        s.update({"state": "planned", "mode": None, "builder": None, "price": 0.0, "ceiling": 0.0, "paid": 0.0,
                  "awarded": None, "due": None, "_work": None})

    def _close(self, sim: Any, turn: int, events: List[dict]) -> None:
        a, self.auction = self.auction, None
        s = self.stretches[a["n"] - 1]
        live = {x.name: x for x in sim.agents if not getattr(x, "bankrupt", False)}
        bids = sorted(((n, b) for n, b in a["bids"].items()
                       if n in live and self.contract_of(n) is None and self.barred_for(n, turn, a["n"]) is None),
                      key=lambda kv: (kv[1]["price"], kv[1]["seq"]))
        if bids:
            name, b = bids[0]
            house = live[name]
            s.update({"state": "remate", "mode": "remate", "builder": name, "price": b["price"], "ceiling": a["ceiling"],
                      "paid": 0.0, "awarded": int(turn), "due": int(turn) + int(config.MURALLA_STRETCH_TURNS) + int(config.MURALLA_GRACE_TURNS)})
            s["_work"] = sim.obras.open(house, s["_lienzo"], "public", "stone", turn, mode="remate", p=stretch_plan())
            events.append(_event("MURALLA_AWARDED", s, "Se remata el lienzo {} de la muralla en {} por {:.0f} pesos (techo {:.0f}; {} puja{}).".format(
                s["n"], name, b["price"], a["ceiling"], len(bids), "" if len(bids) == 1 else "s")) | {"bids": len(bids)})
            self._pay(sim, s, s["price"] * float(config.MURALLA_ADVANCE_SHARE))
        else:
            if self.crown is None:
                self.crown = Crown(sim.governor)
            p = stretch_plan(admin=True)
            s.update({"state": "administracion", "mode": "administracion", "builder": CROWN_NAME, "price": 0.0,
                      "ceiling": a["ceiling"], "paid": 0.0, "awarded": int(turn), "due": None})
            s["_work"] = sim.obras.open(self.crown, s["_lienzo"], "public", "stone", turn, mode="administracion", p=p)
            events.append(_event("MURALLA_ADMIN", s, "Nadie puja por el lienzo {} de la muralla: la Corona lo levanta por administración (unos {:.0f} pesos).".format(
                s["n"], obras.cost(p, _price_fn(sim)))))

    def _cry(self, sim: Any, turn: int, events: List[dict]) -> None:
        s = next((x for x in self.stretches if x["state"] == "planned"), None)
        if s is None or len(self.under_works()) >= int(config.MURALLA_MAX_UNDER_WORKS):
            return
        ceiling = round(estimate(sim) * float(config.MURALLA_CEILING_MARGIN), 2)
        if float(sim.governor.treasury) < self.owed() + ceiling + float(config.MURALLA_TREASURY_FLOOR):
            return
        s["state"] = "auction"
        self.auction = {"obra": OBRA, "n": s["n"], "ceiling": ceiling, "opened": int(turn),
                        "closes": int(turn) + int(config.MURALLA_AUCTION_TURNS), "bids": {}}
        events.append(_event("MURALLA_CRIED", s, "Pregón: la Corona saca a remate el lienzo {} de la muralla, con techo de {:.0f} pesos; se pujará hasta la vuelta {}.".format(
            s["n"], ceiling, self.auction["closes"])) | {"ceiling": ceiling})

    def _repairs(self, sim: Any, turn: int, events: List[dict]) -> None:
        """A standing stretch wants repair every MURALLA_REPAIR_EVERY turns (E74): a work of the Crown
        por administración of MURALLA_REPAIR_SHARE of a stretch's bill, on a stand-in for the stretch,
        so the stretch itself stays standing (and drawn) while it is mended. At most MURALLA_REPAIR_MAX_OPEN
        at once, the most overdue first, while the treasury holds the repair's cost over MURALLA_TREASURY_FLOOR;
        a repair struck from the book (stalled) waits MURALLA_REPAIR_RETRY turns before it is cried again (QA F2)."""
        every = int(getattr(config, "MURALLA_REPAIR_EVERY", 0) or 0)
        if every <= 0:
            return
        if self.crown is None:
            self.crown = Crown(sim.governor)
        repairs = self.__dict__.setdefault("repairs", [])         # a wall saved before E74 has none
        for r in list(repairs):
            if r["_lienzo"].condition == "sound":
                repairs.remove(r)
                r["_stretch"]["mended"] = int(turn)
                events.append(_event("MURALLA_REPAIRED", r["_stretch"], "Reparado el lienzo {} de la muralla.".format(r["n"])))
            elif r["_lienzo"].work is None:             # struck from the book (stalled): tried again later
                repairs.remove(r)
                r["_stretch"]["repair_after"] = int(turn) + int(config.MURALLA_REPAIR_RETRY)
                events.append(_event("MURALLA_REPAIR_STALLED", r["_stretch"], "Se para la reparación del lienzo {} de la muralla por falta de materiales.".format(r["n"])))
        busy = {r["n"] for r in repairs}
        due = [s for s in self.stretches if s["state"] == "built" and s["n"] not in busy
               and turn - int(s.get("mended") or s.get("built") or turn) >= every and turn >= int(s.get("repair_after") or 0)]
        due.sort(key=lambda s: int(s.get("mended") or s.get("built") or turn))
        p = repair_plan()
        cost = obras.cost(p, _price_fn(sim))
        opened = 0
        for s in due:
            if len(repairs) >= int(config.MURALLA_REPAIR_MAX_OPEN):
                break
            if float(sim.governor.treasury) < cost * (opened + 1) + float(config.MURALLA_TREASURY_FLOOR):
                break                                     # every repair opened this turn counted (QA round 2, finding 3)
            opened += 1
            lz = Lienzo(s["n"])
            lz.condition = "worn"
            work = sim.obras.open(self.crown, lz, "public", "stone", turn, mode="administracion", p=p)
            repairs.append({"n": s["n"], "_lienzo": lz, "_work": work, "_stretch": s, "opened": int(turn)})
            events.append(_event("MURALLA_REPAIR", s, "El salitre y las lluvias abren el lienzo {} de la muralla: la Corona lo repara (unos {:.0f} pesos).".format(
                s["n"], cost)))

    def _crown_buys(self, sim: Any, turn: int, events: List[dict]) -> None:
        """Materials for the Crown's own works: bought from the houses that hold them, at the
        market price, from the treasury (inside the city), into the Crown's store."""
        c = self.crown
        if c is None or not c.open_works:
            return
        short = obras.short_of(c)
        if not short:
            return
        budget = max(0.0, float(sim.governor.treasury)) * float(config.MURALLA_ADMIN_TREASURY_SHARE)
        price = _price_fn(sim)
        spent, got = 0.0, {}
        for agent in sim.agents:
            if getattr(agent, "bankrupt", False) or not short:
                continue
            keep = {g for b in (getattr(agent, "buildings", None) or []) for g in _inputs(b)}
            keep |= {g for w in (getattr(agent, "open_works", None) or []) for g, q in w["needs"].items() if q > 0}
            for g in list(short):
                have = float((getattr(agent, "inventory", None) or {}).get(g, 0.0) or 0.0)
                if g in keep or have < 0.5:
                    continue
                p = price(g)
                qty = min(have, short[g], (budget - spent) / max(p, 0.01))
                if qty < 0.5:
                    continue
                cost = qty * p
                agent.inventory[g] = have - qty
                from c1600.buildings.base import note_out
                note_out(agent, g, qty)                     # left its store, not by a sale (Building.sell_cap)
                agent.gold += cost
                agent.revenue_this_turn = getattr(agent, "revenue_this_turn", 0.0) + cost
                sim.governor.treasury -= cost
                spent += cost
                c.inventory[g] = c.inventory.get(g, 0.0) + qty
                got[g] = got.get(g, 0.0) + qty
                short[g] -= qty
                if short[g] < 0.5:
                    del short[g]
        if got:
            events.append({"name": "MURALLA_MATERIALS", "kind": "muralla_materials", "description":
                           "La Corona compra para la muralla {} por {:.0f} pesos.".format(
                               ", ".join("{:.0f} {}".format(q, g) for g, q in got.items()), spent)})

    # ---------------------------------------------------------------- log
    def snapshot(self) -> dict:
        a = self.auction
        low = self.lowest_bid()
        return {"built": self.built(), "total": self.total, "in_progress": len(self.under_works()),
                "by_remate": sum(1 for s in self.stretches if s["state"] == "built" and s["mode"] == "remate"),
                "by_administracion": sum(1 for s in self.stretches if s["state"] == "built" and s["mode"] == "administracion"),
                "failed": self.failed, "paid_this_turn": round(self.paid_this_turn, 2),
                "repairing": len(getattr(self, "repairs", None) or []),
                "auction": None if a is None else {"stretch": a["n"], "ceiling": a["ceiling"], "closes": a["closes"],
                                                    "bids": len(a["bids"]), "lowest": None if low is None else low[1]["price"]},
                "stretches": [{"n": s["n"], "state": s["state"], "mode": s["mode"], "builder": s["builder"],
                               "price": round(s["price"], 2), "paid": round(s["paid"], 2),
                               "turns_left": (s["_work"] or {}).get("turns_left")}
                              for s in self.stretches if s["state"] != "planned"]}


def _inputs(b: Any) -> Dict[str, float]:
    from c1600.sim.resources import building_inputs
    try:
        return building_inputs(b)
    except Exception:
        return {}


def _event(name: str, s: dict, text: str) -> dict:
    return {"name": name, "kind": name.lower(), "stretch": s["n"], "house": s["builder"], "mode": s["mode"],
            "description": text}


# --------------------------------------------------------------------------- the text and JSON form
def bid_line(sim: Any, agent: Any, name: str) -> Optional[Tuple[str, str]]:
    """(example order, note) for a house's briefing while a stretch is cried and the house
    could bid; None otherwise."""
    m = getattr(sim, "muralla", None)
    a = getattr(m, "auction", None)
    if a is None or not config.MURALLA_ENABLED:
        return None
    if config.MURALLA_BID_LICENCE not in (getattr(agent, "licenses", None) or set()) or m.contract_of(name) is not None:
        return None
    if m.barred_for(name, getattr(sim, "turn", 0), a["n"]) is not None:
        return None
    if float(agent.gold) < max(float(config.MURALLA_BID_MIN_CASH), float(config.MURALLA_BID_CASH_SHARE) * a["ceiling"] * float(config.MURALLA_BID_FLOOR_SHARE)):
        return None
    low = m.lowest_bid()
    cost = estimate(sim, agent)
    return ('{{"verb":"BID","obra":"muralla","price":{:.0f}}}'.format(min(a["ceiling"], cost * float(config.MURALLA_BRIEFING_BID_MARKUP))),
            "wall stretch {}: ceiling {:.0f}, your cost ~{:.0f} ({} piedra, {} cal, labour); {}; closes turn {}; paid in instalments".format(
                a["n"], a["ceiling"], cost, config.MURALLA_STRETCH_MATERIALS.get("piedra", 0), config.MURALLA_STRETCH_MATERIALS.get("cal", 0),
                "lowest bid {:.0f}".format(low[1]["price"]) if low else "no bid yet", a["closes"]))


# --------------------------------------------------------------------------- rule-driven houses
def rule_turn(sim: Any, turn: int) -> int:
    """Engine, before the turn's log: the wall (a world saved before it gets one), then the
    rule-driven builders' bids (rule_bids)."""
    if getattr(sim, "muralla", None) is None:
        sim.muralla = Muralla()
    return rule_bids(sim, turn)


def rule_bids(sim: Any, turn: int) -> int:
    """Rule-driven houses of the builders' trades (a building of MURALLA_RULE_BIDDER_CHAINS)
    bid by a plain rule, through the same verb and gates: once an auction, when cash covers
    MURALLA_RULE_CASH_COVER of their cost (and the gates' means); the bid is their cost (estimate(own=house)) x (1 + a margin drawn from the
    engine's generator in MURALLA_RULE_MARGIN), at most the ceiling."""
    m = getattr(sim, "muralla", None)
    a = getattr(m, "auction", None)
    if a is None or not config.MURALLA_ENABLED:
        return 0
    from c1600.orders import agent_actions as aa
    from c1600.houses.casa import Casa
    lo, hi = config.MURALLA_RULE_MARGIN
    n = 0
    for h in list(getattr(sim, "agents", None) or []):
        if not isinstance(h, Casa) or h.bankrupt or h.name in aa.PERSISTENT_HOUSES or h.name in a["bids"]:
            continue
        blds = getattr(h, "buildings", None) or []
        if not blds or any(getattr(b, "is_player_owned", False) for b in blds):
            continue                     # a player's building house bids only when the player says so
        if not any(getattr(getattr(b, "chain", None), "name", None) in config.MURALLA_RULE_BIDDER_CHAINS for b in blds):
            continue
        if m.barred_for(h.name, turn, a["n"]) is not None:
            continue                     # a failed builder waits out its bar (the gate would refuse it)
        cost = estimate(sim, h)
        if float(h.gold) < cost * float(config.MURALLA_RULE_CASH_COVER):
            continue
        if cost * (1.0 + lo) > a["ceiling"]:
            continue
        price = round(min(a["ceiling"], cost * (1.0 + sim.rng.uniform(lo, hi))), 0)
        ok, _ = aa.apply(sim, h.name, "BID muralla {:.0f}".format(price), turn)
        n += int(bool(ok))
    return n
