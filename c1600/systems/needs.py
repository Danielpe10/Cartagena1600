"""
needs.py — what each class asks for, as needs (ruling E40, docs/core/NEEDS_DESIGN.md)
================================================================================
Steps N1 to N6. The needs are the town's demand (on since N6, 2026-12-21): Town.consumer_demand calls demand() here:
each class's needs (config.NEEDS_AMOUNT) are valued for the turn, each need's value is
split among its goods by how cheap each is against its base price and by whether the
class could get it lately, and the result is the town's demand for goods, class by class.
The market then sells those goods to each class from its purse, as it does today
(Market._fill_consumer_demand).

The few goods none of a class's needs lists (the high's cloth; dyes and quina in later eras)
come from config.NEEDS_OTHER, so no good loses its buyers by omission.

The weights of config.NEEDS are not read when buying (see config); they are read at N3, when
what was bought is valued as each need met (met, mean_weight, contentment, basic_met), which
contentment, growth and leaving read. today_as_needs shares a good that meets two needs of a
class equally between them; NEEDS_AMOUNT and NEEDS_MIX were calibrated with that rule.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES

CLASSES = ("poor", "middle", "high")


class _AllBut:
    """Every good but a few: the goods a world without an era has, less its staples no one brings (allowed_of)."""
    def __init__(self, out) -> None:
        self.out = frozenset(out)

    def __contains__(self, g) -> bool:
        return g not in self.out


def allowed_of(town: Any):
    """The goods the needs may ask for in this town: its era's (town.allowed_goods; None, every good), less the
    local staples no house or Indian town of this world brings to market (town.staples_absent, set each turn by
    encomienda.staples_absent). Daniel, 2026-12-21: "Maize only where none is made" (E80, S3): in the frontier
    aldea, with no casabe-maker and no towns, the poor's starch stays on maize."""
    allowed = getattr(town, "allowed_goods", None)
    absent = getattr(town, "staples_absent", None)
    if not absent:
        return allowed
    if allowed is None:
        return _AllBut(absent)
    return {g for g in allowed if g not in absent}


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
    for staple, instead in getattr(config, "STAPLES_ONLY_WHERE_MADE", {}).items():
        if staple not in goods and instead in goods and prior.get(staple, 0.0) > 0:
            # A staple no one here makes: its share goes to the one good it stood beside (Daniel, 2026-12-22:
            # "To maize alone"), so the frontier's poor eat as they did before casabe.
            prior = dict(prior)
            prior[instead] = prior.get(instead, 0.0) + prior[staple]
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


def usual_spend(town: Any, cls: str) -> float:
    """What a class's residents spend on their needs in a usual turn: NEEDS_AMOUNT at their headcount,
    at base prices (no prices, no events, no fleet)."""
    return sum(config.NEEDS_AMOUNT.get(cls, {}).values()) * residents_ratio(town, cls)


def reserve(town: Any, cls: str) -> float:
    """What a class keeps before it asks for more: NEEDS_WEALTH_COVER turns of its usual spending, or
    the money promotion to the class above reads (Town.promotion_reserve), whichever is more. So a
    class saves to rise as it does today, and spends what it holds beyond (QA, N4: spending it all
    stopped the middle rising to the high)."""
    keep = usual_spend(town, cls) * float(config.NEEDS_WEALTH_COVER)
    rise = getattr(town, "promotion_reserve", None)
    return max(keep, rise(cls) if rise else 0.0)


def wealth(town: Any, cls: str) -> float:
    """N4: how much more a class with money asks of its needs that are not basic. Its residents' money
    (the fleet's stake left out) over its reserve, to the power NEEDS_WEALTH_POWER, between 1 and
    NEEDS_WEALTH_MAX."""
    gold = getattr(town, "strata_gold", None)
    if not gold:
        return 1.0
    own = gold.get(cls, 0.0) - (getattr(town, "fleet_stake", None) or {}).get(cls, 0.0)
    keep = reserve(town, cls)
    if own <= keep or keep <= 0:
        return 1.0
    return min(float(config.NEEDS_WEALTH_MAX), (own / keep) ** float(config.NEEDS_WEALTH_POWER))


def residents_ratio(town: Any, cls: str) -> float:
    """The class's residents against its usual size (headcount_ratio without the fleet's people)."""
    size = {"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE,
            "high": config.STRATA_HIGH_SHARE}[cls] * config.DEMAND_SCALE_POP
    return town.population * town.strata_fracs.get(cls, 0.0) / max(1e-9, size)


def asked(town: Any, market: Any = None, demand_mult: float = 1.0,
          avail: Optional[Dict[str, float]] = None, mixes: Optional[dict] = None,
          residents: Optional[dict] = None, food_mult: Optional[float] = None) -> Dict[str, Dict[str, float]]:
    """{class: {need: value at base prices}} the needs ask this turn: the class's amount, by
    its headcount, by the turn's events (demand_mult, as today's demand: Holy Week, the fleet),
    by the need's elasticity against its price index (the prices of the mix the class buys),
    and, for a need that is not basic, by the residents' money (wealth, N4; the fleet's people
    spend their own stake and ask what they ask).
    A need with no good in the era asks nothing. Basic food keeps a floor (NEEDS_FLOOR; today's
    staples keep 0.15 to 0.30 of their base). mixes, if given, is filled with each need's mix;
    residents, if given, with each class's value asked by its residents (the rest is the fleet's).
    food_mult, if given, stands for demand_mult in the needs of config.EVENT_FOOD_NEEDS: Holy Week halts
    work and trade, not eating (Daniel, 2026-12-22)."""
    allowed = allowed_of(town)
    out: Dict[str, Dict[str, float]] = {c: {} for c in CLASSES}
    basic = set(config.NEEDS_BASIC)
    fed = set(getattr(config, "EVENT_FOOD_NEEDS", ())) if food_mult is not None else set()
    for c in CLASSES:
        for n in needs_of(c):
            mult = food_mult if n in fed else demand_mult
            k = headcount_ratio(town, c) * mult
            k_res = residents_ratio(town, c) * mult
            rich = wealth(town, c)
            k_rich = k + k_res * (rich - 1.0)
            shares = mix(c, n, market, allowed, avail)
            if not shares:
                continue
            base = config.NEEDS_AMOUNT[c][n] * (k if n in basic else k_rich)
            idx = price_index(n, market, allowed, shares)
            v = base * (max(1e-9, idx) ** float(config.NEEDS[n]["elasticity"]))
            out[c][n] = round(max(base * float(config.NEEDS_FLOOR.get(n, 0.0)), v), 2)
            if mixes is not None:
                mixes.setdefault(c, {})[n] = shares
            if residents is not None:
                own = k_res * (1.0 if n in basic else rich)
                residents[c] = residents.get(c, 0.0) + out[c][n] * min(1.0, own / max(1e-12, k if n in basic else k_rich))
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


def demand(town: Any, market: Any, demand_mult: float, other: Dict[str, Dict[str, float]],
           food_mult: Optional[float] = None) -> tuple:
    """The town's demand for goods from the needs (N2): ({good: qty}, {good: {class: share}},
    {class: {need: value}}). `other` is {class: {good: qty}} of the goods of config.NEEDS_OTHER
    (Town.consumer_demand): a class keeps its part of one only where none of its needs lists it.
    The goods come in config.NEEDS_FILL_ORDER (staples first), then, in an era without rum or cigars, the goods
    that stood in for them (config.NEEDS_FILL_STANDINS), then any other in name order: the old table's order."""
    allowed = allowed_of(town)
    if market is not None:                       # a reckoning without a market (the Governor's) moves nothing
        town.needs_avail = availability(town, market)
    avail = dict(getattr(town, "needs_avail", None) or {})
    mixes: dict = {}
    res: dict = {}
    ask = asked(town, market, demand_mult, avail, mixes, res, food_mult)
    if market is not None:                       # the residents' share of what each class asked (Town.residents_share)
        town.needs_resident_share = {c: (res.get(c, 0.0) / sum(ask[c].values()) if sum(ask[c].values()) > 0 else 1.0)
                                     for c in CLASSES}
    parts: Dict[str, Dict[str, float]] = {c: {} for c in CLASSES}
    by_need: Dict[str, Dict[str, Dict[str, float]]] = {c: {} for c in CLASSES}
    for c in CLASSES:
        covered = {g for n in needs_of(c) for g in goods_of(n, allowed)}
        for g, q in other.get(c, {}).items():
            if g not in covered and q > 0:
                parts[c][g] = q                                    # no need of this class lists it
        for n, v in ask[c].items():
            for g, s in mixes[c][n].items():
                parts[c][g] = parts[c].get(g, 0.0) + v * s / BASE_PRICES[g]
                by_need[c].setdefault(n, {})[g] = v * s / BASE_PRICES[g]
    town.needs_parts = by_need                   # the market's second pass within a need reads it
    first = [g for g in config.NEEDS_FILL_ORDER if g != "water" or getattr(config, "WATER_ON", False)]
    if allowed is not None:                      # an era: the stand-ins for its missing goods come next
        first += [g for missing, g in config.NEEDS_FILL_STANDINS.items()
                  if missing not in allowed and g in allowed and g not in first]
    order = first + sorted({g for c in CLASSES for g in parts[c]} - set(first))
    out, frac = {}, {}
    for g in order:
        tot = sum(parts[c].get(g, 0.0) for c in CLASSES)
        if tot > 0:
            out[g] = round(tot, 2)
            frac[g] = {c: parts[c].get(g, 0.0) / tot for c in CLASSES}
    return out, frac, ask


def mean_weight(cls: str, need: str, allowed: Optional[set] = None) -> float:
    """The weight of a class's usual mix of a need's goods at base prices (mix() with no market, so a
    good of a later era takes its share as when buying; QA F5) against config.NEEDS: the usual mix
    bought in full meets the need whole (N3)."""
    goods = goods_of(need, allowed)
    shares = mix(cls, need, None, allowed)
    if not shares:
        return sum(goods.values()) / len(goods) if goods else 1.0
    return sum(s * goods[g] for g, s in shares.items())


def met(town: Any, goods_out: Optional[dict] = None) -> Dict[str, Dict[str, tuple]]:
    """{class: {need: (met, usual)}} this turn, value at base prices (N3). usual is the need's amount
    for the class's residents (NEEDS_AMOUNT at their headcount: no prices, no events). met is what the
    class bought of the need's goods for itself, its residents' share, and what stood in for what it
    could not get (town.class_substituted), each good by its weight over the class's usual mix's
    (mean_weight). A good asked for two needs (bread) is shared between them as it was asked
    (town.needs_parts). Goods no need of the class lists do not count. goods_out, if given, is filled
    with {class: {need: {good: value}}}: each good's part of met, in met's measure, so a need's goods add up
    to its met (N5, the turn log)."""
    allowed = allowed_of(town)
    parts = getattr(town, "needs_parts", None) or {}
    out: Dict[str, Dict[str, tuple]] = {}
    for c in CLASSES:
        usual_size = {"poor": config.STRATA_POOR_SHARE, "middle": config.STRATA_MIDDLE_SHARE,
                      "high": config.STRATA_HIGH_SHARE}[c] * config.DEMAND_SCALE_POP
        k = town.population * town.strata_fracs.get(c, 0.0) / max(1e-9, usual_size)
        share = (getattr(town, "market_resident_share", None) or {}).get(c)
        if share is None:
            share = town.residents_share(c) if hasattr(town, "residents_share") else 1.0
        bought = getattr(town, "class_bought", {}).get(c, {})
        stood = getattr(town, "class_substituted", {}).get(c, {})
        asked_by_need = parts.get(c, {})
        row: Dict[str, tuple] = {}
        for n in needs_of(c):
            goods = goods_of(n, allowed)
            if not goods:
                continue                                         # no good of the need in the era
            wbar = max(1e-9, mean_weight(c, n, allowed))
            v = 0.0
            for g, w in goods.items():
                q = (bought.get(g, 0.0) + stood.get(g, 0.0)) * share
                if q <= 0:
                    continue
                mine = asked_by_need.get(n, {}).get(g, 0.0)
                tot = sum(asked_by_need.get(m, {}).get(g, 0.0) for m in asked_by_need)
                part = mine / tot if tot > 0 else 0.0           # the good's part bought for this need
                dv = q * part * BASE_PRICES.get(g, 0.0) * w / wbar
                v += dv
                if goods_out is not None and dv > 1e-9:
                    goods_out.setdefault(c, {}).setdefault(n, {})[g] = dv
            row[n] = (v, float(config.NEEDS_AMOUNT[c][n]) * k)
        out[c] = row
    return out


def contentment(row: Dict[str, tuple]) -> Optional[float]:
    """A class's contentment from its needs met: each need's share met (at most 1), weighed by
    NEEDS_CONTENT_WEIGHT. None when the class asks for nothing."""
    num = den = 0.0
    for n, (m, u) in row.items():
        if u <= 0:
            continue
        w = float(config.NEEDS_CONTENT_WEIGHT.get(n, 1.0))
        num += w * min(1.0, m / u)
        den += w
    return num / den if den > 0 else None


def basic_met(met_: Dict[str, Dict[str, tuple]], fracs: Dict[str, float], needs: tuple) -> Optional[float]:
    """The share met of `needs`, over the classes by their people: each class's needs met (each at most
    whole), weighed by NEEDS_CONTENT_WEIGHT as in contentment. Not by value: water asks little money
    and is as needed as bread (E75); by value a town with no water read 0.97 met."""
    num = den = 0.0
    for c, row in met_.items():
        share = contentment({n: mu for n, mu in row.items() if n in needs})
        if share is not None:
            num += fracs.get(c, 0.0) * share
            den += fracs.get(c, 0.0)
    return num / den if den > 0 else None


def today_as_needs(town: Any, demand: Dict[str, float]) -> Dict[str, Dict[str, float]]:
    """Today's demand for goods ({good: qty}) read as needs: {class: {need: value at base}}.
    Each class's part of a good (Town.class_parts) is valued at base and given to the class's
    needs that list the good, in equal parts. Goods no need of the class lists are under
    "(none)": the goods left out (NEEDS_LEFT_OUT) and any the table does not cover."""
    allowed = allowed_of(town)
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
