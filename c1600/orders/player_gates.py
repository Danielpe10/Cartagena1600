# -*- coding: utf-8 -*-
"""c1600/orders/player_gates.py -- the human player's orders pass the agents' gates (docs/DECISIONS.md, ruling A4).

Daniel, 2026-12-05: "bounds only". The player keeps absolute controls (a price, a head-count, a
standing order), and each one passes the same checks an agent's order passes, in the same order:

    shape     the order parses and its numbers make sense
    standing  the house may give it (it sells that good; the building exists; it is not the Governor's)
    legality  the good belongs to the scenario's era (engine.goods_allowed)
    bounds    a price inside the good's floor and ceiling (agent_actions._price_bounds)
    means     cash for at least one unit of a purchase

A head-count is bounded by the most hands any building may hold (config.MAX_ABSOLUTE_WORKERS), not
by today's room: a mill or workshop grows its room by selling out, up to that bound, and a target
above today's room is kept for when it does (buildings/mill.py, workshop.py). A farm's room does
not grow under a player's order.
Every quantity must be a finite number above 0; NaN, infinity and text are refused at shape.

A number outside its bounds is cut to the bound and the cut is reported, as it is for an agent;
anything else that fails is refused. The agents' per-order step limits (price +/-30%, 10 hands,
half the cash) do not apply to the player: that is what "bounds only" means.

Every decision is written to the same decision record as an agent's (agent_actions._decide), so a
player order and an agent order leave the same trace. Nothing here changes money or state: the
route in play_server.py applies the value the gate returns.
"""
from __future__ import annotations

from typing import Any, Optional, Tuple

from c1600.orders import agent_actions
from c1600.sim import config
from c1600.sim.resources import RESOURCES, building_good

# (passed, gate, message in Spanish, the value to apply)
Verdict = Tuple[bool, str, str, Any]


def _name(player: Any) -> str:
    return str(getattr(player, "name", "jugador"))


def _turn(sim: Any) -> int:
    return int(getattr(sim, "turn", 0) or 0)


def _record(sim: Any, player: Any, text: str, passed: bool, gate: str, message: str, value: Any = None) -> Verdict:
    # The record uses the agents' words: a passed order says "passed", a refusal names one of
    # agent_actions.GATES. A cut to a bound is a pass; the message says what was cut.
    agent_actions._decide(sim, _name(player), _turn(sim), text, {"by": "player"}, passed,
                          gate if not passed else "passed", message)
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
    note = "" if abs(cut - price) < 0.005 else " (recortado de {:.4g} a los límites {:.2f}-{:.2f})".format(price, lo, hi)
    return cut, note


def _number(v: Any) -> Optional[float]:
    if isinstance(v, bool):                 # JSON true / false is not a number
        return None
    try:
        x = float(v)
    except (TypeError, ValueError, OverflowError):
        return None
    return x if x == x and abs(x) != float("inf") else None


def _qty(v: Any) -> Optional[float]:
    q = _number(v)
    return q if q is not None and q > 0 else None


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
    return _record(sim, player, text, True, "ok", "precio de {}: {:.2f} PoE{}".format(good, cut, note), cut)


def workers(sim: Any, player: Any, idx: int, value: Any) -> Verdict:
    text = "WORKERS {} @ building {}".format(value, idx)
    n = _number(value)
    if n is None or n < 0 or n != int(n):
        return _record(sim, player, text, False, "shape", "los brazos deben ser un número entero, 0 o más")
    pb = _building(player, idx)
    if pb is None:
        return _record(sim, player, text, False, "standing", "edificio {} no encontrado".format(idx))
    blds = getattr(pb.agent, "buildings", []) or []
    room = max([int(getattr(b, "_capacity_top", 0) or 0) for b in blds] or [0])
    top = int(config.MAX_ABSOLUTE_WORKERS)
    target = min(int(n), top)
    note = " (recortado de {} al máximo de un edificio, {})".format(int(n), top) if target < int(n) else ""
    if target > room:
        grows = any(str(getattr(b, "building_type", "")) in ("mill", "workshop") for b in blds)
        note += (" (cupo hoy {}; un molino o taller lo amplía vendiendo todo lo que hace)".format(room) if grows
                 else " (cupo hoy {}; una finca no amplía su cupo, los brazos de más no entran)".format(room))
    return _record(sim, player, text, True, "ok", "brazos: {}{}".format(target, note), target)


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
    return _record(sim, player, text, True, "ok",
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
    return _record(sim, player, text, True, "ok",
                   "venta: {:g} de {} a {:.2f} como mínimo{}".format(q, good, cut, note), (q, cut))


def place(v: Any) -> bool:
    """A route's source or destination: a name or an id, never a list or a table."""
    return isinstance(v, (str, int)) and not isinstance(v, bool)


def good_order(sim: Any, player: Any, verb: str, good: str, qty: Any) -> Verdict:
    """Dispatch and route: the good and the quantity. The order's own checks (a free ship,
    cargo on hand, two different places) stay in player.py and are not recorded here."""
    text = "{} {} {}".format(verb, good, qty)
    q = _qty(qty)
    if not good or q is None:
        return _record(sim, player, text, False, "shape", "faltan campos: good, y una cantidad mayor que 0")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    return _record(sim, player, text, True, "ok", "{} {:g} de {}".format(verb.lower(), q, good), q)


def contract(sim: Any, player: Any, good: str, qty: Any, max_price: Any) -> Verdict:
    """A supply contract: a quantity a turn and a price cap, which is a bid like a buy order's."""
    text = "CONTRACT {} {} max {}".format(good, qty, max_price)
    q, p = _qty(qty), _number(max_price)
    if not good or q is None or p is None or p <= 0:
        return _record(sim, player, text, False, "shape", "faltan campos: good, qty_per_turn (>0), max_price (>0)")
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    cut, note = _clamp_price(good, p)
    return _record(sim, player, text, True, "ok", "contrato: {:g} de {} por vuelta a {:.2f} como máximo{}".format(q, good, cut, note), (q, cut))


def building(sim: Any, player: Any, btype: str, budget: Any) -> Verdict:
    """Buying a building: a known type, a budget of 0 or more, and a good that is made in the scenario's era."""
    text = "BUILD {} budget {}".format(btype, budget)
    b = _number(budget)
    if not btype or ":" not in str(btype) or b is None or b < 0:
        return _record(sim, player, text, False, "shape", "faltan campos: building_type (etapa:cadena) y un presupuesto de 0 o más")
    from c1600.sim.resources import COMMODITY_CHAINS, producer_era, in_era
    stage, chain_name = str(btype).split(":", 1)
    chain = COMMODITY_CHAINS.get(chain_name)
    key = {"farm": "raw", "primary": "raw", "processor": "intermediate", "finisher": "finished"}.get(stage)
    good = getattr(chain, key, None) if chain is not None and key else None
    if good is None:
        return _record(sim, player, text, False, "shape", "tipo de edificio desconocido: {}".format(btype))
    era = getattr(sim, "era", None)
    if not in_era(producer_era(good), era):
        return _record(sim, player, text, False, "legality", "{} no se hace aquí en esta época".format(good))
    try:
        from c1600.houses.player import building_prices
        work = float((building_prices().get(str(btype)) or {}).get("work", 0.0) or 0.0)
    except Exception:          # a catalogue without prices: the engine's own check still stands
        work = 0.0
    gold = float(getattr(player, "gold", 0.0) or 0.0)
    if gold < work + b:
        return _record(sim, player, text, False, "means",
                       "la obra cuesta {:.0f} y el presupuesto {:.0f}; la caja tiene {:.0f}".format(work, b, gold))
    return _record(sim, player, text, True, "ok", "compra {} ({}): obra {:.0f} + presupuesto {:.0f}".format(btype, good, work, b), b)


def directives(sim: Any, player: Any) -> Verdict:
    """Tax, tariffs and spending are the Governor's verbs (TAX, TARIFF, SPEND). A house asks for them by PETITION."""
    who = player if player is not None else type("_Anon", (), {"name": "servidor"})()
    return _record(sim, who, "DIRECTIVES", False, "standing",
                   "impuestos, aranceles y gasto los ordena el Gobernador; una casa los pide con PETITION")
