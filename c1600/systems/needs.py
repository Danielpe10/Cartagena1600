"""
needs.py — what each class asks for, as needs (ruling E40, docs/core/NEEDS_DESIGN.md)
================================================================================
Steps N1 and N2. With config.NEEDS_DEMAND on, Town.consumer_demand calls demand() here:
each class's needs (config.NEEDS_AMOUNT) are valued for the turn, each need's value is
split among its goods by how cheap each is against its base price and by whether the
class could get it lately, and the result is the town's demand for goods, class by class.
The market then sells those goods to each class from its purse, as it does today
(Market._fill_consumer_demand); the substitution chain is not used.

What a class asks for today that none of its needs lists (the high's cloth; dyes and quina
in other rosters) is passed through unchanged, so no good loses its buyers by omission.

The weights of config.NEEDS are not read here (see config). today_as_needs shares a good
that meets two needs of a class equally between them; NEEDS_AMOUNT and NEEDS_MIX were
calibrated with that rule.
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
        if g == "water" and not getattr(config, "WATER_ON", False):    # agua.py: switched off, no one asks for water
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
    if hasattr(town, "consumers"):               # residents and the fleet's people (E42)
        return town.consumers(cls) / max(1e-9, usual)
    return town.population * town.strata_fracs.get(cls, 0.0) / max(1e-9, usual)


def availability(town: Any, market: Any) -> Dict[str, float]:
    """{good: 0..1} how much of what was asked of a good was bought, smoothed over turns
    (town.needs_avail). Read at the start of a turn from last turn's demand and what was sold out
    (Market.needs_short): a good left on sale that a class could not pay for is not short."""
    avail = dict(getattr(town, "needs_avail", None) or {})
    last = getattr(town, "_last_demand", None) or {}
    unmet = getattr(market, "needs_short", None) or {}       # sold out, not merely unpaid for
    a = float(config.NEEDS_AVAIL_SMOOTH)
    for g, q in last.items():
        if q > 1e-9:
            got = max(0.0, min(1.0, 1.0 - unmet.get(g, 0.0) / q))
            avail[g] = (1.0 - a) * avail.get(g, 1.0) + a * got
    return avail


def mix(cls: str, need: str, market: Any = None, allowed: Optional[set] = None,
        avail: Optional[Dict[str, float]] = None) -> Dict[str, float]:
    """{good: share} of a class's need this turn: the mix it buys today (config.NEEDS_MIX), each
    good's share moved by its price against base and by whether the class could get it lately."""
    goods = goods_of(need, allowed)
    prior = config.NEEDS_MIX.get(cls, {}).get(need, {})
    named = [prior[g] for g in goods if prior.get(g, 0.0) > 0]
    new = sum(named) / len(named) if named else 1.0          # a good of a later era
    out = {}
    for g in goods:
        s = prior[g] if g in prior else new
        if s <= 0:
            continue
        if market is not None and BASE_PRICES.get(g, 0.0) > 0:
            s *= max(1e-9, market.get_price(g) / BASE_PRICES[g]) ** -float(config.NEEDS_SPLIT_POWER)
        if avail is not None:
            s *= max(float(config.NEEDS_AVAIL_FLOOR), avail.get(g, 1.0))
        out[g] = s
    tot = sum(out.values())
    return {g: s / tot for g, s in out.items()} if tot > 0 else {}


def price_index(need: str, market: Any, allowed: Optional[set] = None,
                shares: Optional[Dict[str, float]] = None) -> float:
    """The need's price against base: price / base of its goods, weighed by the mix the class
    buys (shares), or the plain mean without one."""
    if market is None:
        return 1.0
    goods = [g for g in goods_of(need, allowed) if BASE_PRICES.get(g, 0.0) > 0]
    if shares:
        goods = [g for g in goods if shares.get(g, 0.0) > 0]
        tot = sum(shares[g] for g in goods)
        return sum(shares[g] * market.get_price(g) / BASE_PRICES[g] for g in goods) / tot if tot > 0 else 1.0
    ratios = [market.get_price(g) / BASE_PRICES[g] for g in goods]
    return sum(ratios) / len(ratios) if ratios else 1.0


def asked(town: Any, market: Any = None, demand_mult: float = 1.0,
          avail: Optional[Dict[str, float]] = None, mixes: Optional[dict] = None) -> Dict[str, Dict[str, float]]:
    """{class: {need: value at base prices}} the needs ask this turn: the class's amount, by
    its headcount, by the turn's events (demand_mult, as today's demand: Holy Week, the fleet),
    by the need's elasticity against its price index (the prices of the mix the class buys).
    A need with no good in the era asks nothing. Basic food keeps a floor (NEEDS_FLOOR; today's
    staples keep 0.15 to 0.30 of their base). mixes, if given, is filled with each need's mix."""
    allowed = getattr(town, "allowed_goods", None)
    out: Dict[str, Dict[str, float]] = {c: {} for c in CLASSES}
    for c in CLASSES:
        k = headcount_ratio(town, c) * demand_mult
        for n in needs_of(c):
            shares = mix(c, n, market, allowed, avail)
            if not shares:
                continue
            base = config.NEEDS_AMOUNT[c][n] * k
            idx = price_index(n, market, allowed, shares)
            v = base * (max(1e-9, idx) ** float(config.NEEDS[n]["elasticity"]))
            out[c][n] = round(max(base * float(config.NEEDS_FLOOR.get(n, 0.0)), v), 2)
            if mixes is not None:
                mixes.setdefault(c, {})[n] = shares
    return out


def spill(need_parts: Dict[str, float], asked_c: Dict[str, float], rem_c: Dict[str, float], on_sale: set) -> tuple:
    """The second pass within a need, for one class: ({good it went short of: value at base},
    {good still on sale: extra quantity to ask}). need_parts is what the class asked of each good
    for this need, asked_c what it asked of each good in all, rem_c what it still wants. A good is
    short when it is sold out; NEEDS_SPILL_SHARE of the short value goes to the need's goods the
    class was served in full and that are still on sale, in the shares it asked for them."""
    short = {g: rem_c.get(g, 0.0) * q / asked_c[g] * BASE_PRICES[g] for g, q in need_parts.items()
             if asked_c.get(g, 0.0) > 0 and rem_c.get(g, 0.0) > 1e-9 and g not in on_sale}
    value = sum(short.values()) * float(config.NEEDS_SPILL_SHARE)
    served = {g: q * BASE_PRICES[g] for g, q in need_parts.items()
              if q > 0 and g in on_sale and rem_c.get(g, 0.0) <= 1e-9}
    tot = sum(served.values())
    if value <= 1e-6 or tot <= 0:
        return short, {}
    return short, {g: value * v / tot / BASE_PRICES[g] for g, v in served.items()}


def stood_in(short: Dict[str, float], good: str, got: float) -> Dict[str, float]:
    """{short good: units of it} that `got` units of `good` stand in for: the value bought, at
    base prices, shared among the short goods by the value each was short of."""
    tot = sum(short.values())
    if got <= 0 or tot <= 0:
        return {}
    return {gs: got * BASE_PRICES[good] * v / tot / BASE_PRICES[gs] for gs, v in short.items()}


def demand(town: Any, market: Any, demand_mult: float, today: Dict[str, float]) -> tuple:
    """The town's demand for goods from the needs (N2): ({good: qty}, {good: {class: share}},
    {class: {need: value}}). `today` is today's demand for goods this turn, with the class split
    Town.consumer_demand just reckoned (town._class_frac): what a class asks for that none of
    its needs lists is kept from it. The goods keep today's order (staples first)."""
    allowed = getattr(town, "allowed_goods", None)
    if market is not None:                       # a reckoning without a market (the Governor's) moves nothing
        town.needs_avail = availability(town, market)
    avail = dict(getattr(town, "needs_avail", None) or {})
    mixes: dict = {}
    ask = asked(town, market, demand_mult, avail, mixes)
    parts: Dict[str, Dict[str, float]] = {c: {} for c in CLASSES}
    by_need: Dict[str, Dict[str, Dict[str, float]]] = {c: {} for c in CLASSES}
    old = town.class_parts(today)
    for c in CLASSES:
        covered = {g for n in needs_of(c) for g in goods_of(n, allowed)}
        for g, q in old.get(c, {}).items():
            if g not in covered and q > 0:
                parts[c][g] = q                                    # no need of this class lists it
        for n, v in ask[c].items():
            for g, s in mixes[c][n].items():
                parts[c][g] = parts[c].get(g, 0.0) + v * s / BASE_PRICES[g]
                by_need[c].setdefault(n, {})[g] = v * s / BASE_PRICES[g]
    town.needs_parts = by_need                   # the market's second pass within a need reads it
    order = list(today) + sorted({g for c in CLASSES for g in parts[c]} - set(today))
    out, frac = {}, {}
    for g in order:
        tot = sum(parts[c].get(g, 0.0) for c in CLASSES)
        if tot > 0:
            out[g] = round(tot, 2)
            frac[g] = {c: parts[c].get(g, 0.0) / tot for c in CLASSES}
    return out, frac, ask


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
