# -*- coding: utf-8 -*-
"""
c1600/systems/retornos.py  —  The fleet's return cargo (retornos)
==================================================================
Ruling E70 (Daniel, 2026-12-21): when the fleet is in port, its merchants buy the
export goods for the run home to Spain (config.RETORNO_GOODS: tobacco leaf and cured
tobacco, cacao, molasses for sugar, indigo cake), up to config.RETORNO_BUDGET a visit.
On the fleet's last turn in port, after the town's market:
  1. from what the market left unsold that turn, cheapest first, at each seller's ask;
  2. then from the stock waiting in the bodegas, at the market's price, paid to the
     house that stored it.
The budget is shared out evenly among the goods first, and what one good could not
use then goes to the others. The money comes from abroad (ledger EXTERIOR). Raw cane
is not shipped: the cane estates gain through the molasses their buyers make.
"""
from __future__ import annotations

from typing import Any, Dict, List

from c1600.sim import config, ledger
from c1600.sim.resources import BASE_PRICES
from c1600.systems import agua

FLEET = agua.FLEET                                # the buyer's name on the fleet's trades


def goods(sim: Any) -> List[str]:
    allowed = getattr(sim, "goods_allowed", None)
    return [g for g in config.RETORNO_GOODS if allowed is None or g in allowed]


def _pay(seller: Any, good: str, q: float, price: float) -> None:
    rev = q * price
    seller.gold += rev
    if hasattr(seller, "revenue_this_turn"):
        seller.revenue_this_turn += rev
    if hasattr(seller, "sold_last_turn"):
        seller.sold_last_turn[good] = seller.sold_last_turn.get(good, 0.0) + q
    ledger.outside(ledger.EXTERIOR, rev, "goods taken by the fleet (retornos)")


def load(sim: Any, t: int, turn_log: dict) -> float:
    """The fleet's return cargo on its last turn in port. Returns the money paid."""
    if not (getattr(config, "RETORNO_ON", False) and agua.fleet_sails_after(sim)):
        return 0.0
    m = getattr(sim, "market", None)
    gs = goods(sim)
    if m is None or not gs:
        return 0.0
    by_id = {getattr(a, "id", None): a for a in (getattr(sim, "agents", None) or [])}
    left = float(config.RETORNO_BUDGET)
    spent: Dict[str, float] = {g: 0.0 for g in gs}
    took: Dict[str, float] = {g: 0.0 for g in gs}
    records: List[dict] = []
    fleet_trades = list(getattr(m, "fleet_trades", None) or [])
    from c1600.systems.market import TradeRecord

    def room(g: str, share: float) -> float:
        return min(left, share - spent[g]) if share else left

    for share in (left / len(gs), 0.0):             # an even share each, then what is left to any
        for g in gs:
            # 1. what the market left unsold, cheapest first
            for o in sorted((o for o in (getattr(m, "unsold", None) or [])
                             if o.resource == g and o.quantity > 1e-9 and not getattr(o, "is_import", False)
                             and not getattr(o, "paid_to", None)),
                            key=lambda o: float(o.ask_price)):
                seller = by_id.get(o.agent_id)
                price = m._clamp_price(g, float(o.ask_price))
                if seller is None or getattr(seller, "bankrupt", False) or price <= 0:
                    continue
                q = min(float(o.quantity), float(seller.inventory.get(g, 0.0)), room(g, share) / price)
                if q < 0.05:
                    continue
                seller.inventory[g] = max(0.0, seller.inventory.get(g, 0.0) - q)
                o.quantity -= q
                _pay(seller, g, q, price)
                left -= q * price
                spent[g] += q * price
                took[g] += q
                records.append({"resource": g, "qty": round(q, 1), "price": round(price, 2), "buyer": FLEET,
                                "seller": seller.name, "tax": 0.0})
                fleet_trades.append(TradeRecord(t, g, FLEET, seller.name, q, price, 0.0))   # a guild's floor binds it
            # 2. the stock waiting in the bodegas, at the market's price
            price = m._clamp_price(g, float(m.last_price.get(g, BASE_PRICES.get(g, 0.0))))
            if price <= 0:
                continue
            for bod in getattr(sim, "bodegas", None) or []:
                if getattr(bod, "bankrupt", False):
                    continue
                for aid in sorted(bod.tenant_inventory):
                    inv = bod.tenant_inventory[aid]
                    tenant = by_id.get(aid)
                    if tenant is None or getattr(tenant, "bankrupt", False):
                        continue
                    q = min(float(inv.get(g, 0.0)), room(g, share) / price)
                    if q < 0.05:
                        continue
                    inv[g] = inv.get(g, 0.0) - q
                    _pay(tenant, g, q, price)
                    left -= q * price
                    spent[g] += q * price
                    took[g] += q
                    records.append({"resource": g, "qty": round(q, 1), "price": round(price, 2), "buyer": FLEET,
                                    "seller": tenant.name, "tax": 0.0})
    m.fleet_trades = fleet_trades
    paid = round(float(config.RETORNO_BUDGET) - left, 2)
    turn_log.setdefault("trades", []).extend(records)
    turn_log.setdefault("events", []).append({
        "name": "RETORNOS", "kind": "retornos", "paid": paid,
        "took": {g: round(q, 1) for g, q in took.items() if q > 0.05},
        "description": ("La flota carga sus retornos para Castilla: {} por {:.0f} pesos.".format(
            ", ".join("{:.0f} {}".format(q, g) for g, q in took.items() if q > 0.5), paid)
            if paid > 0.5 else "La flota zarpa sin retornos: no había géneros de la tierra que cargar.")})
    return paid
