"""c1600/systems/trigo.py -- wheat by sea: Sevilla's standing order with each fleet (ruling E80, step S2;
docs/core/STAPLES_DESIGN.md §4 and §7.1).

Cartagena did not grow its wheat: flour and grain came from Spain (and later down the river), and were the
bread of the soldiers, the officials and the well-off. Daniel, 2026-12-21: "grain and flour should only
arrive by trade and not locally"; "A standing order each fleet"; "Households first".

- **The cargo.** The turn the fleet comes in, Sevilla's standing order lands: SEA_WHEAT_PER_TURN of each good
  for SEA_WHEAT_TURNS turns (about the gap to the next fleet), at the usual town's size, times the middle's
  and the high's people against their usual number (they are who eat wheat). It is the shippers' (the
  fleet's cargadores), on no house's books: what it sells for, less the alcabala and the customs, leaves the
  city (EXTERIOR), as any import sold by a foreign merchant (market.py).
- **Households first.** Each turn the cargo is offered at the import price (FOB x IMPORT_MARKUP_FACTOR, with
  the customs). As much as the households asked of the good last turn is offered to them alone
  (households_only: the works' wholesale matching, Stage 1.5, does not see it); the rest is open to the mill
  and the bakery as well.
- **What is not sold** stays in the shippers' store for the next turn and spoils at the good's rate
  (RESOURCE_DECAY_RATES); the next fleet's cargo is added to it.
- **The game opens** with the last fleet's order in the store (one cargo), so the town has wheat before its
  first fleet comes in.
"""
from __future__ import annotations

from typing import Any, Dict, List

from c1600.sim import config
from c1600.sim.resources import RESOURCE_DECAY_RATES

GOODS = ("grain", "flour")


def grown_here(good: str) -> bool:
    """False for what no farm here grows while wheat comes by sea (SEA_WHEAT_NOT_GROWN: grain). A house's
    FOUND and the player's BUILD ask this before a farm (E80, S4)."""
    if not getattr(config, "SEA_WHEAT_ON", False):
        return True
    return good not in getattr(config, "SEA_WHEAT_NOT_GROWN", ())


NOT_GROWN_MSG = "el trigo no se da en esta tierra: llega de Sevilla con la flota"


def _people_ratio(town: Any) -> float:
    """The middle's and the high's people against their usual number (DEMAND_SCALE_POP)."""
    usual = (config.STRATA_MIDDLE_SHARE + config.STRATA_HIGH_SHARE) * config.DEMAND_SCALE_POP
    now = town.population * (town.strata_fracs.get("middle", 0.0) + town.strata_fracs.get("high", 0.0))
    return now / max(1e-9, usual)


def cargo(town: Any) -> Dict[str, float]:
    """The standing order one fleet brings: {good: units}."""
    k = _people_ratio(town) * float(config.SEA_WHEAT_TURNS)
    return {g: round(float(q) * k, 2) for g, q in config.SEA_WHEAT_PER_TURN.items()}


def land(sim: Any, fleet_in: bool) -> Dict[str, float]:
    """The turn the fleet comes in (in now, not last turn), its cargo goes into the shippers' store.
    Returns what landed ({} on any other turn)."""
    was_in = getattr(sim, "_wheat_fleet_in", False)
    sim._wheat_fleet_in = bool(fleet_in)
    if not getattr(config, "SEA_WHEAT_ON", False):
        return {}
    allowed = getattr(sim, "goods_allowed", None)
    if "sea_wheat" not in sim.__dict__:              # the last fleet's order, landed before the game began
        sim.sea_wheat = {g: q for g, q in cargo(sim.town).items() if q > 0 and (allowed is None or g in allowed)}
    if not fleet_in or was_in:
        return {}
    store = sim.sea_wheat
    got = {g: q for g, q in cargo(sim.town).items() if q > 0 and (allowed is None or g in allowed)}
    for g, q in got.items():
        store[g] = store.get(g, 0.0) + q
    return got


def import_price(sim: Any, good: str) -> tuple:
    """(price, customs rate): FOB x IMPORT_MARKUP_FACTOR x (1 + the import tariff), as a house's import."""
    tariff = sim.directives.trade_policy.import_tariff(good)
    return float(config.FOB_PRICES[good]) * float(config.IMPORT_MARKUP_FACTOR) * (1.0 + tariff), tariff


def usual_price(sim: Any, good: str, base: float) -> float:
    """A good's usual price for the council's own-input rule (agent_actions.cabildo_step): for wheat, which
    comes only by sea, what it lands at; for any other good, `base`."""
    if getattr(config, "SEA_WHEAT_ON", False) and good in GOODS and good in config.FOB_PRICES \
            and getattr(sim, "directives", None) is not None:
        return max(base, import_price(sim, good)[0])
    return base


def offer(sim: Any) -> List[Any]:
    """Post the store's offers before the market clears: the households' part (what they asked of the good
    last turn) for them alone, the rest open to all. Returns the orders posted, for settle()."""
    store = getattr(sim, "sea_wheat", None) or {}
    asked = getattr(sim.town, "_last_demand", None) or {}
    market = sim.market
    posted = []
    for g in GOODS:
        q = float(store.get(g, 0.0))
        if q < config.SEA_WHEAT_MIN_LOT:
            continue
        price, tariff = import_price(sim, g)
        mine = min(q, max(0.0, float(asked.get(g, 0.0))))
        for qty, only in ((mine, True), (q - mine, False)):
            if qty < config.SEA_WHEAT_MIN_LOT:
                continue
            market.post_import_sell_order(-1, g, qty, price, tariff)
            order = market.sell_orders[-1]
            order.households_only, order.to_works = only, not only
            posted.append(order)
    sim._sea_wheat_orders = posted
    return posted


def settle(sim: Any) -> Dict[str, float]:
    """After the market: the store keeps what its orders did not sell, less the good's spoilage.
    Returns {good: units sold this turn}."""
    store = getattr(sim, "sea_wheat", None)
    orders = getattr(sim, "_sea_wheat_orders", None) or []
    sim._sea_wheat_orders = []
    if store is None:
        return {}
    left: Dict[str, float] = {}
    for o in orders:
        left[o.resource] = left.get(o.resource, 0.0) + max(0.0, o.quantity)
    sold = {}
    for g in GOODS:
        had = float(store.get(g, 0.0))
        if had <= 0:
            continue
        rest = left.get(g, had) if orders else had
        sold[g] = round(had - rest, 2)
        store[g] = round(rest * (1.0 - float(RESOURCE_DECAY_RATES.get(g, 0.0))), 4)
    return sold


def snapshot(sim: Any) -> Dict[str, float]:
    """The shippers' store, for the turn log."""
    return {g: round(q, 1) for g, q in (getattr(sim, "sea_wheat", None) or {}).items()}
