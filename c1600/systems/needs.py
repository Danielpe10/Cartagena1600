"""
needs.py — what each class asks for, as needs (ruling E40, docs/NEEDS_DESIGN.md)
================================================================================
Step N1 only: the needs table (config.NEEDS), each class's amounts (config.NEEDS_AMOUNT),
and what each class asks of each need this turn, in value at base prices. Nothing here
buys anything: with config.NEEDS_DEMAND on, the town records what the needs would ask
(Town.snapshot, key "needs") and the market still clears today's demand for goods.

Two things here are N1's own simplifications, to be replaced at N2:
  - a need's price index is the plain mean of its goods' price / base price (N2 has the
    mix the class actually bought);
  - a good that today's demand gives to a class with two needs for it (bread: basic food
    and good food) is shared equally between them when today's demand is read as needs
    (today_as_needs). The table of amounts was calibrated with that rule.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES

CLASSES = ("poor", "middle", "high")


def goods_of(need: str, allowed: Optional[set] = None) -> Dict[str, float]:
    """{good: weight} of a need: its goods that are not left out and that exist in the era."""
    out = {}
    for g, w in config.NEEDS[need]["goods"].items():
        if g in config.NEEDS_LEFT_OUT or (allowed is not None and g not in allowed):
            continue
        out[g] = float(w)
    return out


def needs_of(cls: str) -> list:
    """A class's needs, in the order it buys them (the order of config.NEEDS)."""
    row = config.NEEDS_AMOUNT.get(cls, {})
    return [n for n in config.NEEDS if row.get(n, 0.0) > 0]


def headcount_ratio(town: Any, cls: str) -> float:
    """The class's people against its usual size (its share of DEMAND_SCALE_POP)."""
    usual = {"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE,
             "high": config.STRATA_HIGH_SHARE}[cls] * config.DEMAND_SCALE_POP
    return town.population * town.strata_fracs.get(cls, 0.0) / max(1e-9, usual)


def price_index(need: str, market: Any, allowed: Optional[set] = None) -> float:
    """The need's price against base: the mean of price / base over its goods (N1)."""
    if market is None:
        return 1.0
    ratios = [market.get_price(g) / BASE_PRICES[g] for g in goods_of(need, allowed)
              if BASE_PRICES.get(g, 0.0) > 0]
    return sum(ratios) / len(ratios) if ratios else 1.0


def asked(town: Any, market: Any = None, demand_mult: float = 1.0) -> Dict[str, Dict[str, float]]:
    """{class: {need: value at base prices}} the needs ask this turn: the class's amount, by
    its headcount, by the turn's events (demand_mult, as today's demand: Holy Week, the fleet),
    by the need's elasticity against its price index. A need with no good in
    the era asks nothing. Basic food keeps a floor (NEEDS_FLOOR; today's staples keep 0.15 to 0.30 of their base)."""
    allowed = getattr(town, "allowed_goods", None)
    out: Dict[str, Dict[str, float]] = {c: {} for c in CLASSES}
    for c in CLASSES:
        k = headcount_ratio(town, c) * demand_mult
        for n in needs_of(c):
            if not goods_of(n, allowed):
                continue
            base = config.NEEDS_AMOUNT[c][n] * k
            idx = price_index(n, market, allowed)
            v = base * (max(1e-9, idx) ** float(config.NEEDS[n]["elasticity"]))
            out[c][n] = round(max(base * float(config.NEEDS_FLOOR.get(n, 0.0)), v), 2)
    return out


def today_as_needs(town: Any, demand: Dict[str, float]) -> Dict[str, Dict[str, float]]:
    """Today's demand for goods ({good: qty}) read as needs: {class: {need: value at base}}.
    Each class's part of a good (Town.class_parts) is valued at base and given to the class's
    needs that list the good, in equal parts. Goods no need of the class lists are under
    "(none)": the goods left out (NEEDS_LEFT_OUT) and any the table does not cover."""
    allowed = getattr(town, "allowed_goods", None)
    parts = town.class_parts(demand)
    out: Dict[str, Dict[str, float]] = {c: {} for c in CLASSES}
    for c in CLASSES:
        mine = {n: goods_of(n, allowed) for n in needs_of(c)}
        for g, q in parts.get(c, {}).items():
            v = q * BASE_PRICES.get(g, 0.0)
            if v <= 0:
                continue
            into = [n for n, goods in mine.items() if g in goods] or ["(none)"]
            for n in into:
                out[c][n] = out[c].get(n, 0.0) + v / len(into)
    return out
