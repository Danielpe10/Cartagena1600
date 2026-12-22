"""c1600/systems/encomienda.py -- the encomiendas: the Indian towns' maize tribute (ruling E80; docs/core/STAPLES_DESIGN.md §8).

The city never fed itself: maize came from the towns round it, as tribute to the Spaniards who held them
(docs/world/LORE_1586.md §7). Daniel, 2026-12-21: a few landed houses and the Crown hold the towns ("A few landed
houses + the Crown"); each town owes a fixed tasa, sized to the city of 1586, and maize farms in town fill the gap as
the city grows ("Fixed towns, milpas fill the gap"); the towns shrink with sickness and recover ("Towns shrink and
recover"). Taking more than the tasa, flight, the protector de naturales and the inspector are a later step.

- **A town** (config.ENCOMIENDAS): its name, its holder (a house's name, or config.ENCOMIENDA_CROWN for the Crown's)
  and its tributaries at the start. While a fever is abroad it loses ENCOMIENDA_FEVER_LOSS of its people a turn;
  otherwise it regains ENCOMIENDA_RECOVER of what it lost.
- **The tribute**, each turn: people x ENCOMIENDA_TASA[good] of each good, in kind: maize, and part in casabe
  since S3 (Daniel, 2026-12-21: "Yes, part in casabe"). A house's goes to its store and onto its
  tribute book, offered in the city at the market's price (sell_tribute) so the money stays in the city; the Crown's
  goes to the town's reserve as the Crown's stock, sold for the treasury as the stimulus food is.
- **The doctrina**: the holder pays the doctrinero ENCOMIENDA_DOCTRINA a turn for each town, to the middle class
  (the clergy's stipend, a named flow); the Crown pays from the treasury.
- A holder that fails loses its towns to the Crown.
- **The towns' own maize and casabe.** Beyond the tasa, each town brings people x ENCOMIENDA_SURPLUS[good] of its
  own to the city and sells it (sell_surplus), priced as a holder prices its tribute; what it does not sell
  it takes home. The money goes to the countryside (CAMPO), free of alcabala. Daniel, 2026-12-21: "Towns also
  sell surplus" (with the tasa alone, sized to the city of 1586, the poor ate less than on wheat bread).
"""
from __future__ import annotations

from typing import Any, Dict, List

from c1600.sim import config
from c1600.sim import ledger
from c1600.sim.resources import BASE_PRICES

GOOD = "maize"        # the towns exist only in a world with maize


def _goods(table: dict, sim: Any) -> Dict[str, float]:
    """{good: per tributary} of a tasa or surplus table, for the goods this world has."""
    allowed = getattr(sim, "goods_allowed", None)
    return {g: float(v) for g, v in (table or {}).items() if v > 0 and (allowed is None or g in allowed)}


def found(sim: Any) -> List[dict]:
    """The towns of config.ENCOMIENDAS, for a world in which maize is a good and at least one of their holders
    is in the roster; a holder missing from it leaves its town to the Crown."""
    allowed = getattr(sim, "goods_allowed", None)
    if not getattr(config, "ENCOMIENDA_ON", False) or (allowed is not None and GOOD not in allowed):
        return []
    names = {a.name for a in sim.agents}
    if not any(row["holder"] in names for row in config.ENCOMIENDAS):
        return []                                    # a world without the city's landed houses (the frontier aldea): no towns
    out = []
    for row in config.ENCOMIENDAS:
        holder = row["holder"] if row["holder"] in names else config.ENCOMIENDA_CROWN
        out.append({"town": row["town"], "holder": holder, "people": float(row["people"]),
                    "start": float(row["people"])})
    return out


def staples_absent(sim: Any) -> frozenset:
    """The local staples of config.STAPLES_ONLY_WHERE_MADE that no one in this world brings to market: no house
    has a works that makes it and no Indian town pays or brings it (Daniel, 2026-12-21: "Maize only where none is
    made"). The needs leave them out (needs.allowed_of). Read every turn, so a works built later brings it back."""
    out = set()
    towns = getattr(sim, "encomiendas", None)
    if towns is None:
        towns = found(sim)
    for good in getattr(config, "STAPLES_ONLY_WHERE_MADE", ()):
        made = any(not hasattr(b, "land")                     # a works, not the farm that grows its input
                   and good in (getattr(b.chain, "intermediate", None), getattr(b.chain, "finished", None))
                   for a in sim.agents if not getattr(a, "bankrupt", False)
                   for b in (getattr(a, "buildings", None) or []) if getattr(b, "chain", None) is not None)
        brought = bool(towns) and (config.ENCOMIENDA_TASA.get(good, 0.0) > 0 or config.ENCOMIENDA_SURPLUS.get(good, 0.0) > 0)
        if not (made or brought):
            out.add(good)
    return frozenset(out)


def _fever(sim: Any) -> bool:
    return any("Fever" in str(getattr(ev, "name", "")) for ev in getattr(sim, "active_events", []) or [])


def tribute(sim: Any, turn: int) -> Dict[str, float]:
    """One turn of every town: its people move, it pays its tasa in kind, its holder pays the doctrina.
    Returns {town: {good: paid}}."""
    towns = getattr(sim, "encomiendas", None) or []
    if not towns:
        return {}
    by_name = {a.name: a for a in sim.agents}
    fever = _fever(sim)
    tasa = _goods(config.ENCOMIENDA_TASA, sim)
    paid: Dict[str, Dict[str, float]] = {}
    for t in towns:
        if fever:
            t["people"] *= 1.0 - float(config.ENCOMIENDA_FEVER_LOSS)
        else:
            t["people"] += (t["start"] - t["people"]) * float(config.ENCOMIENDA_RECOVER)
        house = by_name.get(t["holder"])
        if house is not None and getattr(house, "bankrupt", False):
            t["holder"] = config.ENCOMIENDA_CROWN          # a failed holder's towns return to the Crown
            house = None
        stipend = float(config.ENCOMIENDA_DOCTRINA)
        got: Dict[str, float] = {}
        for good, per in tasa.items():
            q = t["people"] * per
            if house is None:
                # The Crown's granary holds ENDOWMENT_CAP_TURNS of its towns' tasa and of the countryside's backstop;
                # what would overfill it is left in the town uncollected.
                regen = float(config.TOWN_MAIZE_REGEN) if good == "maize" else 0.0
                room = (q + regen) * float(config.TOWN_ENDOWMENT_CAP_TURNS)
                q = max(0.0, min(q, room - sim.town.endowment.get(good, 0.0)))
                sim.town.endowment[good] = sim.town.endowment.get(good, 0.0) + q
                if hasattr(sim.town, "add_crown_stock"):
                    sim.town.add_crown_stock(good, q)
            else:
                house.inventory[good] = house.inventory.get(good, 0.0) + q
                book = house.__dict__.setdefault("tribute_stock", {})
                book[good] = book.get(good, 0.0) + q
            got[good] = round(q, 2)
        if house is None:
            pay = min(stipend, max(0.0, sim.governor.treasury))
            sim.governor.treasury -= pay
        else:
            pay = min(stipend, max(0.0, house.gold))
            house.gold -= pay
            house.cost_this_turn = getattr(house, "cost_this_turn", 0.0) + pay
        if pay > 0:
            ledger.household("middle", pay, "doctrina")
        paid[t["town"]] = got
    return paid


def _ask(market: Any, good: str, offered: float, sold: float) -> float:
    """A seller of maize it did not grow: when it sold last turn, halfway from base to the market's price;
    when what it offered was left mostly unsold, ENCOMIENDA_ASK_CUT under the market's price; never under
    base x PRICE_FLOOR_MULT nor over the chain's ceiling (Farm.decide_pricing, simplified)."""
    base = BASE_PRICES.get(good, 1.0)
    mkt = market.get_price(good)
    if offered > 0 and sold < float(config.ENCOMIENDA_UNSOLD_SHARE) * offered:
        ask = mkt * (1.0 - float(config.ENCOMIENDA_ASK_CUT))
    else:
        ask = base + float(config.ENCOMIENDA_ASK_TOWARD_MARKET) * max(0.0, mkt - base)
    ceil = getattr(config, "PRICE_CEIL_" + good.upper(), config.PRICE_CEIL_MULT)
    return max(base * float(config.PRICE_FLOOR_MULT), min(ask, base * float(ceil)))


def sell_surplus(sim: Any) -> Dict[str, float]:
    """The towns' own goods (people x ENCOMIENDA_SURPLUS[good]) offered in the city before the market,
    paid to the countryside (OrderEntry.paid_to "campo"). Returns {good: units offered}."""
    from c1600.systems.market import OrderEntry
    towns = getattr(sim, "encomiendas", None) or []
    people = sum(t["people"] for t in towns)
    sales = getattr(sim, "_towns_sale", None) or {}               # last turn's offers: {good: {"order", "offered"}}
    sim._towns_sale = {}
    out: Dict[str, float] = {}
    for good, per in _goods(getattr(config, "ENCOMIENDA_SURPLUS", {}), sim).items():
        q = people * per
        sale = sales.get(good) or {}
        last, offered = sale.get("order"), float(sale.get("offered", 0.0))
        sold = offered - max(0.0, float(last.quantity)) if last is not None else offered
        if q < config.ENCOMIENDA_MIN_LOT:
            continue
        order = OrderEntry(agent_id=None, resource=good, quantity=q, ask_price=_ask(sim.market, good, offered, sold),
                           is_import=False, paid_to="campo")
        sim.market.sell_orders.append(order)
        sim._towns_sale[good] = {"order": order, "offered": q}
        out[good] = q
    return out


def towns_paid(revenue: float) -> None:
    """What the towns took for their goods, shared as ENCOMIENDA_TOWNS_SPEND says: a class's share is spent
    in the city on what they came for (salt, cloth, tools) and is that class's pay; "campo"'s share is taken
    home, out of the city."""
    shares = dict(getattr(config, "ENCOMIENDA_TOWNS_SPEND", {"campo": 1.0}))
    tot = sum(shares.values()) or 1.0
    for where, s in shares.items():
        v = revenue * s / tot
        if where == "campo":
            ledger.outside(ledger.CAMPO, -v, "goods sold by the Indian towns")
        else:
            ledger.household(where, v, "the Indian towns' purchases")


def sell_tribute(agent: Any, market: Any) -> None:
    """A holder offers the tribute it holds, priced by _ask. What it sold of it last turn comes off the
    book (no more than it offered), as a bodega's seized goods do."""
    book = getattr(agent, "tribute_stock", None)
    if not book:
        return
    posted = getattr(agent, "_tribute_posted", None) or {}
    sold = getattr(agent, "sold_last_turn", None) or {}
    agent._tribute_posted = {}
    for g in list(book):
        left = book[g] - min(float(sold.get(g, 0.0)), float(posted.get(g, 0.0)))
        q = min(left, agent.inventory.get(g, 0.0))
        if q < config.ENCOMIENDA_MIN_LOT:
            book[g] = max(0.0, q)
            continue
        book[g] = q
        ask = _ask(market, g, float(posted.get(g, 0.0)), float(sold.get(g, 0.0)))
        market.post_sell_order(agent.id, g, q, ask)
        agent._tribute_posted[g] = q


def snapshot(sim: Any) -> List[dict]:
    """The towns for the turn log: name, holder, people."""
    return [{"town": t["town"], "holder": t["holder"], "people": round(t["people"], 1)}
            for t in getattr(sim, "encomiendas", None) or []]
