# -*- coding: utf-8 -*-
"""
c1600/sim/ledger.py  --  Cartagena | Named money flows
============================================
The city is an open economy. Money enters and leaves only through three
outside accounts, and every such movement is recorded here with a label:

  EXTERIOR  foreign ports      exports in; imports, insurance, ransoms out
  CORONA    Spain              endowment in; fines and land sales out
  CAMPO     hinterland         subsistence income in; reserve purchases out

Households are three strata ("poor", "middle", "high"). Anything paid to them
during a turn is held in `pending` and credited to the stratum's pool by
Town.allocate_strata_income() at the end of the turn (earn now, spend next
turn).

The engine owns one Ledger and makes it current at the start of each turn, so
domain modules call the module-level helpers without holding a reference:

    import ledger
    ledger.outside(ledger.EXTERIOR, +revenue, "exports")       # money in
    ledger.outside(ledger.CAMPO,    -cost,    "reserve stock") # money out
    ledger.household("poor", cost, "storage")                  # paid to people

These helpers only RECORD (and, for household, queue the income). The caller
still debits whoever pays.
"""
from __future__ import annotations
from typing import Dict

EXTERIOR = "EXTERIOR"
CORONA   = "CORONA"
CAMPO    = "CAMPO"
OUTSIDE  = (EXTERIOR, CORONA, CAMPO)
STRATA   = ("poor", "middle", "high")


class Ledger:
    def __init__(self) -> None:
        self.pending:   Dict[str, float] = {s: 0.0 for s in STRATA}
        self.turn_out:  Dict[str, float] = {}   # "ACCOUNT:label" -> signed PoE this turn
        self.turn_home: Dict[str, float] = {}   # "stratum:label" -> PoE paid to households this turn
        self.total_out: Dict[str, float] = {}
        self.between:   Dict[str, float] = {}   # "stratum:label" -> paid to households between turns (the player's gift)

    def begin_turn(self) -> None:
        """A new turn's flows start with what was paid to households since the last one (household_between),
        so a payment made between turns is named in the next turn's log."""
        self.turn_out = {}
        self.turn_home = dict(getattr(self, "between", None) or {})
        self.between = {}

    def outside(self, account: str, amount: float, label: str) -> None:
        """amount > 0: money enters the city; amount < 0: money leaves."""
        if not amount:
            return
        key = f"{account}:{label}"
        self.turn_out[key]  = self.turn_out.get(key, 0.0) + amount
        self.total_out[key] = self.total_out.get(key, 0.0) + amount

    def household(self, stratum: str, amount: float, label: str) -> None:
        if amount <= 0:
            return
        self.pending[stratum] += amount
        key = f"{stratum}:{label}"
        self.turn_home[key] = self.turn_home.get(key, 0.0) + amount

    def household_between(self, stratum: str, amount: float, label: str) -> None:
        """A payment to households made between turns (the server's orders): credited now, named in the next turn's
        flows (begin_turn)."""
        if amount <= 0:
            return
        self.pending[stratum] += amount
        key = f"{stratum}:{label}"
        self.between = getattr(self, "between", None) or {}
        self.between[key] = self.between.get(key, 0.0) + amount

    def take_pending(self) -> Dict[str, float]:
        out = dict(self.pending)
        self.pending = {s: 0.0 for s in STRATA}
        return out

    @property
    def net_outside(self) -> float:
        return sum(self.turn_out.values())

    def snapshot(self) -> dict:
        return {
            "outside":    {k: round(v, 2) for k, v in sorted(self.turn_out.items())},
            "households": {k: round(v, 2) for k, v in sorted(self.turn_home.items())},
            "net_outside": round(self.net_outside, 2),
        }


CURRENT = Ledger()


def use(ledger: Ledger) -> None:
    global CURRENT
    CURRENT = ledger


def outside(account: str, amount: float, label: str) -> None:
    CURRENT.outside(account, amount, label)


def household(stratum: str, amount: float, label: str) -> None:
    CURRENT.household(stratum, amount, label)
