# -*- coding: utf-8 -*-
"""player_gates.py -- the human player's orders pass the agents' gates (docs/DECISIONS.md, ruling A4).

Daniel, 2026-12-05: "bounds only". The player keeps absolute controls (a price, a head-count, a
standing order), and each one passes the same checks an agent's order passes, in the same order:

    shape     the order parses and its numbers make sense
    standing  the house may give it (it sells that good; the building exists; it is not the Governor's)
    legality  the good belongs to the scenario's era (engine.goods_allowed)
    bounds    a price inside the good's floor and ceiling (agent_actions._price_bounds),
              a head-count inside the building's room (_capacity_top)
    means     cash for at least one unit of a purchase

A number outside its bounds is cut to the bound and the cut is reported, as it is for an agent;
anything else that fails is refused. The agents' per-order step limits (price +/-30%, 10 hands,
half the cash) do not apply to the player: that is what "bounds only" means.

Every decision is written to the same decision record as an agent's (agent_actions._decide), so a
player order and an agent order leave the same trace. Nothing here changes money or state: the
route in play_server.py applies the value the gate returns.
"""
from __future__ import annotations

from typing import Any, Optional, Tuple

import agent_actions
from resources import RESOURCES, building_good

# (passed, gate, message in Spanish, the value to apply)
Verdict = Tuple[bool, str, str, Any]


def _name(player: Any) -> str:
    return str(getattr(player, "name", "jugador"))


def _turn(sim: Any) -> int:
    return int(getattr(sim, "turn", 0) or 0)


def _record(sim: Any, player: Any, text: str, passed: bool, gate: str, message: str, value: Any = None) -> Verdict:
    agent_actions._decide(sim, _name(player), _turn(sim), text, {"by": "player"}, passed, gate, message)
    return passed, gate, message, value


def _good_ok(sim: Any, good: str) -> Tuple[bool, str, str]:
    if good not in RESOURCES:
        return False, "shape", "bien desconocido: {}".format(good)
    allowed = getattr(sim, "goods_allowed", None)
    if allowed is not None and good not in allowed:
        return False, "legality", "{} no existe en esta época".format(good)
    return True, "", ""


def _clamp_price(good: str, price: float) -> Tuple[float, str]:
    lo, hi = agent_actions._price_bounds(good)
    cut = round(max(lo, min(hi, price)), 2)
    note = "" if abs(cut - price) < 0.005 else " (recortado de {:.2f} a los límites {:.2f}-{:.2f})".format(price, lo, hi)
    return cut, note


def _number(v: Any) -> Optional[float]:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if x == x and abs(x) != float("inf") else None


def _building(player: Any, idx: int) -> Any:
    pbs = getattr(player, "buildings", None) or []
    return pbs[idx] if 0 <= idx < len(pbs) else None


# -- orders ------------------------------------------------------------------

def price(sim: Any, player: Any, idx: int, good: str, value: Any) -> Verdict:
    text = "PRICE {} {} @ building {}".format(good, value, idx)
    p = _number(value)
    if p is None or p <= 0:
        return _record(sim, player, text, False, "shape", "el precio debe ser un número mayor que 0")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    pb = _building(player, idx)
    if pb is None:
        return _record(sim, player, text, False, "standing", "edificio {} no encontrado".format(idx))
    if not any(building_good(b) == good for b in getattr(pb.agent, "buildings", []) or []):
        return _record(sim, player, text, False, "standing", "ese edificio no vende {}".format(good))
    cut, note = _clamp_price(good, p)
    return _record(sim, player, text, True, "bounds" if note else "ok", "precio de {}: {:.2f} PoE{}".format(good, cut, note), cut)


def workers(sim: Any, player: Any, idx: int, value: Any) -> Verdict:
    text = "WORKERS {} @ building {}".format(value, idx)
    n = _number(value)
    if n is None or n < 0 or n != int(n):
        return _record(sim, player, text, False, "shape", "los brazos deben ser un número entero, 0 o más")
    pb = _building(player, idx)
    if pb is None:
        return _record(sim, player, text, False, "standing", "edificio {} no encontrado".format(idx))
    room = max([int(getattr(b, "_capacity_top", 0) or 0) for b in getattr(pb.agent, "buildings", []) or []] or [0])
    target = min(int(n), room)
    note = "" if target == int(n) else " (recortado de {} al cupo del edificio, {})".format(int(n), room)
    return _record(sim, player, text, True, "bounds" if note else "ok", "brazos: {}{}".format(target, note), target)


def buy_order(sim: Any, player: Any, good: str, qty: Any, max_price: Any) -> Verdict:
    text = "BUY {} {} max {}".format(good, qty, max_price)
    q, p = _number(qty), _number(max_price)
    if not good or q is None or p is None or q <= 0 or p <= 0:
        return _record(sim, player, text, False, "shape", "faltan campos: good, quantity (>0), max_price (>0)")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    cut, note = _clamp_price(good, p)
    if float(getattr(player, "gold", 0.0) or 0.0) < cut:
        return _record(sim, player, text, False, "means", "la caja ({:.0f}) no alcanza ni para una unidad a {:.2f}".format(
            float(getattr(player, "gold", 0.0) or 0.0), cut))
    return _record(sim, player, text, True, "bounds" if note else "ok",
                   "orden de compra: {:g} de {} a {:.2f} como máximo{}".format(q, good, cut, note), (q, cut))


def sell_floor(sim: Any, player: Any, good: str, qty: Any, min_price: Any) -> Verdict:
    text = "SELL {} {} min {}".format(good, qty, min_price)
    q, p = _number(qty), _number(min_price)
    if not good or q is None or p is None or q <= 0 or p <= 0:
        return _record(sim, player, text, False, "shape", "faltan campos: good, quantity (>0), min_price (>0)")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    cut, note = _clamp_price(good, p)
    return _record(sim, player, text, True, "bounds" if note else "ok",
                   "venta: {:g} de {} a {:.2f} como mínimo{}".format(q, good, cut, note), (q, cut))


def good_order(sim: Any, player: Any, verb: str, good: str) -> Verdict:
    """Orders whose only gate here is the good itself: dispatch, supply contract, route.
    Their own checks (ship free, cargo on hand, agent exists) stay where they are."""
    text = "{} {}".format(verb, good)
    if not good:
        return _record(sim, player, text, False, "shape", "falta campo: good")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    return _record(sim, player, text, True, "ok", "{} {}".format(verb.lower(), good), good)


def contract_price(sim: Any, player: Any, good: str, max_price: Any) -> Verdict:
    """A supply contract's price cap is a bid like a buy order's: inside the good's bounds."""
    text = "CONTRACT {} max {}".format(good, max_price)
    p = _number(max_price)
    if p is None or p <= 0:
        return _record(sim, player, text, False, "shape", "max_price debe ser mayor que 0")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    cut, note = _clamp_price(good, p)
    return _record(sim, player, text, True, "bounds" if note else "ok", "contrato de {} a {:.2f} como máximo{}".format(good, cut, note), cut)


def directives(sim: Any, player: Any) -> Verdict:
    """Tax, tariffs and spending are the Governor's verbs (TAX, TARIFF, SPEND). A house asks for them by PETITION."""
    who = player if player is not None else type("_Anon", (), {"name": "servidor"})()
    return _record(sim, who, "DIRECTIVES", False, "standing",
                   "impuestos, aranceles y gasto los ordena el Gobernador; una casa los pide con PETITION")
