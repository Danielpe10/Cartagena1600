# -*- coding: utf-8 -*-
"""
c1600/systems/tiendas.py  —  Shops (tiendas)
=============================================
Ruling E73 (Daniel, 2026-12-21): the well-off build the town's shops to rent, as the town
grows, and pay for them from the high stratum's purse.

Each turn, after the market:
  * the town wants one shop for config.TIENDAS_PEOPLE_PER_SHOP people; while it has fewer,
    TIENDAS_NEW_PER_TURN are under way at once, and one is begun only when no repair is owed;
  * the standing shops want TIENDAS_WEAR_RATE of a shop's bill a turn in repairs (owed,
    and carried until paid); past TIENDAS_RUIN_BACKLOG bills owed, a shop falls to ruin;
  * the materials (config.TIENDAS_BILL) are bought from what the market left unsold, cheapest
    first at the sellers' asks, paid to the sellers from the high purse; materials and builders'
    pay together take at most TIENDAS_PURSE_SHARE of the purse in a turn. The repairs come first;
    a new shop stands when its whole bill is in and its builders (TIENDAS_LABOUR, a share of it
    for repairs) can be paid, to the construction stratum. Money moves inside the city.
The town starts with its share of shops standing. State lives on the engine (sim.tiendas).
"""
from __future__ import annotations

from typing import Any, Dict, List

from c1600.sim import config, ledger

BUYER = "TIENDAS"


class Tiendas:
    def __init__(self, population: float) -> None:
        self.shops = int(population // max(1, int(config.TIENDAS_PEOPLE_PER_SHOP)))
        self.owed = 0.0                                   # repair bills owed
        self.store: Dict[str, float] = {}                 # materials bought, not yet used
        self.building = 0                                 # new shops started, not yet standing
        self.built = 0
        self.ruined = 0
        self.spent = 0.0

    def snapshot(self) -> dict:
        return {"shops": self.shops, "building": self.building, "built": self.built, "ruined": self.ruined,
                "owed": round(self.owed, 2), "spent": round(self.spent, 2)}


def book(sim: Any) -> Tiendas:
    t = getattr(sim, "tiendas", None)
    if t is None:
        t = Tiendas(float(getattr(sim.town, "population", 0)))
        sim.tiendas = t
    return t


def _bill(n: float) -> Dict[str, float]:
    return {g: float(q) * n for g, q in config.TIENDAS_BILL.items()}


def _buy(sim: Any, t: int, want: Dict[str, float], purse: float, records: List[dict]) -> float:
    """Buy `want` from the market's leftovers, cheapest first; returns what it spent."""
    m = getattr(sim, "market", None)
    if m is None:
        return 0.0
    by_id = {getattr(a, "id", None): a for a in (getattr(sim, "agents", None) or [])}
    spent = 0.0
    st = book(sim).store
    for g, need in want.items():
        for o in sorted((o for o in (getattr(m, "unsold", None) or [])
                         if o.resource == g and o.quantity > 1e-9 and not getattr(o, "is_import", False)
                         and not getattr(o, "paid_to", None)),
                        key=lambda o: float(o.ask_price)):
            if need <= 1e-9 or purse - spent <= 1e-9:
                break
            seller = by_id.get(o.agent_id)
            price = m._clamp_price(g, float(o.ask_price))
            if seller is None or getattr(seller, "bankrupt", False) or price <= 0:     # no house that has failed
                continue
            q = min(need, float(o.quantity), float(seller.inventory.get(g, 0.0)), (purse - spent) / price)
            if q < 0.01:
                continue
            seller.inventory[g] = max(0.0, seller.inventory.get(g, 0.0) - q)
            seller.gold += q * price
            if hasattr(seller, "revenue_this_turn"):
                seller.revenue_this_turn += q * price
            if hasattr(seller, "sold_last_turn"):
                seller.sold_last_turn[g] = seller.sold_last_turn.get(g, 0.0) + q
            o.quantity -= q
            need -= q
            spent += q * price
            st[g] = st.get(g, 0.0) + q
            records.append({"resource": g, "qty": round(q, 2), "price": round(price, 2), "buyer": BUYER,
                            "seller": seller.name, "tax": 0.0})
    return spent


def _use(bk: Tiendas, n: float) -> bool:
    """Take `n` shops' bills from the store if it holds them all."""
    bill = _bill(n)
    if any(bk.store.get(g, 0.0) < q - 1e-6 for g, q in bill.items()):
        return False
    for g, q in bill.items():
        bk.store[g] = bk.store.get(g, 0.0) - q
    return True


def step(sim: Any, t: int, turn_log: dict) -> None:
    if not getattr(config, "TIENDAS_ON", False):
        return
    town = sim.town
    bk = book(sim)
    target = int(float(town.population) // max(1, int(config.TIENDAS_PEOPLE_PER_SHOP)))
    bk.building = max(0, min(target - bk.shops, max(bk.building, int(config.TIENDAS_NEW_PER_TURN))))   # a few under way at once
    bk.owed += bk.shops * float(config.TIENDAS_WEAR_RATE)
    # The turn's budget, materials and builders' pay together: a share of the purse (QA F4). The repairs
    # owed come first, their materials and their builders; a new shop is begun only when no repair is
    # owed, so new building never takes the materials the standing shops need (QA round 2, finding 1).
    budget = max(0.0, float(town.strata_gold.get("high", 0.0))) * float(config.TIENDAS_PURSE_SHARE)
    pay = float(config.TIENDAS_LABOUR)
    records: List[dict] = []
    spent = labour = 0.0
    stood = 0
    if bk.owed > 0:
        want = {g: max(0.0, q - bk.store.get(g, 0.0)) for g, q in _bill(bk.owed).items()}
        if any(q > 1e-6 for q in want.values()):
            spent += _buy(sim, t, want, max(0.0, budget - pay * bk.owed), records)      # the builders' pay kept back
        if pay * bk.owed <= budget - spent + 1e-9 and _use(bk, bk.owed):
            labour += pay * bk.owed
            bk.owed = 0.0
    if bk.owed <= 1e-9 and bk.building > 0:
        want = {g: max(0.0, q - bk.store.get(g, 0.0)) for g, q in _bill(1.0).items()}
        if any(q > 1e-6 for q in want.values()):
            spent += _buy(sim, t, want, max(0.0, budget - spent - labour - pay), records)
        if pay <= budget - spent - labour + 1e-9 and _use(bk, 1.0):                   # it stands when its builders are paid
            bk.building -= 1
            bk.shops += 1
            bk.built += 1
            stood += 1
            labour += pay
    if spent + labour > 0:
        town.strata_gold["high"] = float(town.strata_gold.get("high", 0.0)) - spent - labour
    if labour > 0:
        ledger.household(config.PAY_STRATUM["construction"], labour, "shop works")
    if bk.owed > float(config.TIENDAS_RUIN_BACKLOG) and bk.shops > 0:
        bk.shops -= 1
        bk.ruined += 1
        bk.owed -= 1.0
        turn_log.setdefault("events", []).append({"name": "TIENDA_RUINA", "description":
            "Una tienda sin reparar se viene abajo: faltan materiales en la plaza."})
    bk.spent += spent + labour
    if stood:
        turn_log.setdefault("events", []).append({"name": "TIENDAS", "kind": "tiendas", "description":
            "Los vecinos principales levantan {} tienda{} para alquilar; la ciudad tiene {}.".format(
                stood, "" if stood == 1 else "s", bk.shops)})
    turn_log.setdefault("trades", []).extend(records)
    turn_log["tiendas"] = bk.snapshot()
