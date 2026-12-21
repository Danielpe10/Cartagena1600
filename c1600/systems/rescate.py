# -*- coding: utf-8 -*-
"""
c1600/systems/rescate.py  --  the ransom of 1586: the same start for every house, and its debt
============================================================================================
docs/world/PROLOGUE_1585.md §6-§7; Daniel's rulings N3-N10 (2026-12-08).

The English held the city until the vecinos paid about 107,000 ducats, part of it silver
taken from the King's chest against each man's signature. In the game every house comes
out of the raid the same (ruling N4, the reset):

  - its stock is gone (the plunder), its cash is the same small purse as every other
    house's (START_1586_PURSE: what was carried to Turbaco), ruling N9; a house that trades
    by sea (a merchant house) holds START_1586_SEA_PURSE, because its trade needs the cash
    for a cargo (Daniel 2026-12-08, Q9 option 3);
  - it owes the same share of the ransom (RANSOM_1586_SHARE) to the Real Caja, ruling N6.
    The Real Caja is the city's royal treasury: the Governor's treasury here, so what is
    repaid stays in the city.

The debt is lenient (rulings N7 and N10): no payment in the first RANSOM_1586_GRACE_TURNS
turns; after that a house pays at most RANSOM_1586_SURPLUS_SHARE of the cash it gained in
the turn, nothing in a turn it gained nothing, and never below its working cash (working_cash:
RANSOM_1586_KEEP_TURNS turns of what a bad turn costs it, its running costs or its worst loss
of the last RANSOM_1586_LOOKBACK_TURNS turns, whichever is more: a house that buys its inputs
loses more in a bad turn than its wages); what is still owed on RANSOM_1586_FORGIVE_TURN is
forgiven.

A merchant house also gets the Seville cargo (Daniel 2026-12-13, Q12 option 2): after the fire
the burned city has little to spare for export, so a house that trades by sea has nothing to
ship. Its correspondents in Seville send it config.SEVILLA_1586_CARGO on credit. The goods
arrive as an import consigned to the house (engine._pending_imports, on
SEVILLA_1586_ARRIVE_TURN), are sold in Cartagena to whoever buys, and the house owes Seville what
they cost there (sevilla_cost). That debt is a second RansomBook, sim.sevilla, repaid on the same
lenient terms after the turn's ransom payment, to the outside account EXTERIOR (ledger.outside);
what is still owed on RANSOM_1586_FORGIVE_TURN is written off.

The engine makes two calls: start() at world creation, after obras.start_1586, and collect()
each turn just before the owners draw their share of the turn's profit (a debt is paid
before a dividend). Both run only when START_1586_SAME_FOR_ALL is on. The book lives on the
engine as sim.rescate, so a save carries it.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.houses.merchant import Merchant
from c1600.sim import config, ledger
from c1600.systems.obras import running_cost


class RansomBook:
    """What each house owes the Real Caja for the ransom, and what it has paid."""

    def __init__(self, names: List[str], share: float) -> None:
        self.share = float(share)
        self.owed: Dict[str, float] = {n: float(share) for n in names}
        self.paid: Dict[str, float] = {n: 0.0 for n in names}
        self.forgiven: float = 0.0
        self.forgiven_turn: Optional[int] = None

    def total_owed(self) -> float:
        return round(sum(self.owed.values()), 2)

    def total_paid(self) -> float:
        return round(sum(self.paid.values()), 2)

    def owed_by(self, name: str) -> float:
        return round(self.owed.get(name, 0.0), 2)

    def due(self, agent: Any, gain: float, turn: int) -> float:
        """What `agent` pays this turn out of `gain`, the cash it gained in the turn."""
        owed = self.owed.get(agent.name, 0.0)
        if (owed <= 0.0 or self.forgiven_turn is not None or getattr(agent, "bankrupt", False)
                or turn <= int(config.RANSOM_1586_GRACE_TURNS) or gain <= 0.0):
            return 0.0
        pay = min(owed, float(config.RANSOM_1586_SURPLUS_SHARE) * gain, float(agent.gold) - working_cash(agent))
        return round(pay, 2) if pay >= 0.01 else 0.0

    def snapshot(self, paid_now: float) -> dict:
        return {
            "owed":         self.total_owed(),
            "paid":         round(paid_now, 2),
            "paid_total":   self.total_paid(),
            "forgiven":     round(self.forgiven, 2),
            "houses_owing": sum(1 for v in self.owed.values() if v > 0.0),
        }


def working_cash(agent: Any) -> float:
    """The cash a house keeps and never pays the ransom from: RANSOM_1586_KEEP_TURNS turns of
    what a bad turn costs it, the more of its running costs (obras.running_cost, wages and
    upkeep) and its worst fall in cash over the last RANSOM_1586_LOOKBACK_TURNS turns (which
    counts the inputs it bought; agent.gold_history holds the cash at the end of each turn)."""
    hist = list(getattr(agent, "gold_history", None) or [])[-(int(config.RANSOM_1586_LOOKBACK_TURNS) + 1):]
    worst = max([hist[i] - hist[i + 1] for i in range(len(hist) - 1)] or [0.0])
    return float(config.RANSOM_1586_KEEP_TURNS) * max(running_cost(agent), worst)


def purse_for(agent: Any) -> float:
    """What a house holds after the raid: the same purse for all, a larger one for a house that
    trades by sea (Q9 option 3)."""
    return float(config.START_1586_SEA_PURSE if isinstance(agent, Merchant) else config.START_1586_PURSE)


def sevilla_cost() -> float:
    """What one merchant house's Seville cargo cost in Seville, and so what it owes for it: each good's
    FOB price times MERCHANT_IMPORT_COST_FACTOR (what any import costs a house), times the units."""
    return round(sum(float(config.FOB_PRICES[g]) * float(config.MERCHANT_IMPORT_COST_FACTOR) * float(q)
                     for g, q in config.SEVILLA_1586_CARGO.items()), 2)


def start(sim: Any) -> dict:
    """The house as the raid leaves it: no stock, the same purse, an equal share of the ransom.
    At world creation, before turn 1; nothing here is a flow of a turn (the world starts so).
    Returns the counts."""
    names: List[str] = []
    taken_units = 0.0
    for a in sim.agents:
        inv = getattr(a, "inventory", None)
        if inv:
            taken_units += sum(float(q) for q in inv.values())
            for g in list(inv):
                inv[g] = 0.0
        purse = purse_for(a)
        a.gold = purse
        if getattr(a, "gold_history", None) is not None:
            a.gold_history = [round(purse, 2)]   # the turn's cash flow is measured from the purse
        names.append(a.name)
    sim.rescate = RansomBook(names, config.RANSOM_1586_SHARE)
    sea = sorted((a for a in sim.agents if isinstance(a, Merchant)), key=lambda a: a.id)
    sim.sevilla = RansomBook([a.name for a in sea], sevilla_cost()) if sea and config.SEVILLA_1586_CARGO else None
    for a in sea if sim.sevilla is not None else ():
        for good, qty in sorted(config.SEVILLA_1586_CARGO.items()):
            tariff = float(sim.directives.trade_policy.import_tariff(good))
            sim._pending_imports.append({
                "good": good, "qty": float(qty), "tariff_rate": tariff,
                "sell_price": float(config.FOB_PRICES[good]) * float(config.IMPORT_MARKUP_FACTOR) * (1.0 + tariff),
                "arrive_turn": int(config.SEVILLA_1586_ARRIVE_TURN), "importer_id": a.id,
                "upfront_cost": 0.0, "sevilla": True})
    return {"houses": len(names), "purse": float(config.START_1586_PURSE),
            "sea_purse": float(config.START_1586_SEA_PURSE), "share": float(config.RANSOM_1586_SHARE),
            "stock_taken": round(taken_units, 1)}


def collect(sim: Any, turn: int, gold_at_start: Dict[int, float], turn_log: dict) -> float:
    """The turn's repayments to the Real Caja, from each house's gain in the turn
    (RansomBook.due); on the forgiving turn, what is left is forgiven. Writes
    turn_log["rescate"] and its events. Returns what was paid."""
    book: Optional[RansomBook] = getattr(sim, "rescate", None)
    if book is None:
        return 0.0
    events = turn_log.setdefault("events", [])
    paid_now = 0.0
    if book.forgiven_turn is None and turn >= int(config.RANSOM_1586_FORGIVE_TURN):
        left = book.total_owed()
        if left > 0.0:
            book.forgiven = left
            book.owed = {n: 0.0 for n in book.owed}
            events.append({"name": "RESCATE_PERDONADO", "kind": "rescate",
                           "description": "Real cédula: el Rey perdona a la ciudad lo que aún se debía del rescate "
                                          "de 1586 ({:.0f} pesos).".format(left)})
        book.forgiven_turn = turn
    elif turn == int(config.RANSOM_1586_GRACE_TURNS) + 1:
        events.append({"name": "RESCATE_ESPERA", "kind": "rescate",
                       "description": "Se acaba la espera: la Real Caja empieza a cobrar el rescate, "
                                      "de lo que cada casa gane."})
    if book.forgiven_turn is None:
        for a in sim.agents:
            if getattr(a, "bankrupt", False):
                continue
            gain = float(a.gold) - float(gold_at_start.get(a.id, a.gold))
            pay = book.due(a, gain, turn)
            if pay <= 0.0:
                continue
            a.gold -= pay
            sim.governor.treasury += pay
            book.owed[a.name] = round(book.owed[a.name] - pay, 2)
            book.paid[a.name] = round(book.paid[a.name] + pay, 2)
            paid_now += pay
            if book.owed[a.name] <= 0.0:
                book.owed[a.name] = 0.0
                events.append({"name": "RESCATE_SALDADO", "kind": "rescate", "house": a.name,
                               "description": "{} salda su parte del rescate con la Real Caja.".format(a.name)})
    turn_log["rescate"] = book.snapshot(paid_now)
    _collect_sevilla(sim, turn, gold_at_start, turn_log)
    return paid_now


def _collect_sevilla(sim: Any, turn: int, gold_at_start: Dict[int, float], turn_log: dict) -> float:
    """The turn's repayments to Seville for the cargo on credit, after the ransom's: the same lenient
    terms (RansomBook.due, on the cash gained in the turn net of the ransom paid), to EXTERIOR. On the
    forgiving turn what is left is written off. Writes turn_log["sevilla"]. Returns what was paid."""
    book: Optional[RansomBook] = getattr(sim, "sevilla", None)
    if book is None:
        return 0.0
    events = turn_log.setdefault("events", [])
    paid_now = 0.0
    if turn == int(config.SEVILLA_1586_ARRIVE_TURN):
        events.append({"name": "SEVILLA_FIADO", "kind": "rescate",
                       "description": "Llega mercancía de Sevilla fiada a las casas de comercio: paños, ropa, "
                                      "vino y harina, que pagarán de lo que vendan."})
    if book.forgiven_turn is None and turn >= int(config.RANSOM_1586_FORGIVE_TURN):
        left = book.total_owed()
        if left > 0.0:
            book.forgiven = left
            book.owed = {n: 0.0 for n in book.owed}
            events.append({"name": "SEVILLA_INCOBRABLE", "kind": "rescate",
                           "description": "Los cargadores de Sevilla dan por perdido lo que aún se les debía de "
                                          "la mercancía fiada en 1586 ({:.0f} pesos).".format(left)})
        book.forgiven_turn = turn
    if book.forgiven_turn is None:
        for a in sim.agents:
            if a.name not in book.owed or getattr(a, "bankrupt", False):
                continue
            pay = book.due(a, float(a.gold) - float(gold_at_start.get(a.id, a.gold)), turn)
            if pay <= 0.0:
                continue
            a.gold -= pay
            ledger.outside(ledger.EXTERIOR, -pay, "Seville credit repaid")
            book.owed[a.name] = round(book.owed[a.name] - pay, 2)
            book.paid[a.name] = round(book.paid[a.name] + pay, 2)
            paid_now += pay
            if book.owed[a.name] <= 0.0:
                book.owed[a.name] = 0.0
                events.append({"name": "SEVILLA_SALDADO", "kind": "rescate", "house": a.name,
                               "description": "{} salda con Sevilla la mercancía fiada.".format(a.name)})
    turn_log["sevilla"] = book.snapshot(paid_now)
    return paid_now
