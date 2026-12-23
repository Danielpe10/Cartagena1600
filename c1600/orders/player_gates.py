# -*- coding: utf-8 -*-
"""c1600/orders/player_gates.py -- the human player's orders pass the agents' gates (docs/project/DECISIONS.md, ruling A4).

Daniel, 2026-12-05: "bounds only". The player keeps absolute controls (a price, a head-count, a
standing order), and each one passes the same checks an agent's order passes, in the same order:

    shape     the order parses and its numbers make sense
    standing  the house may give it (it sells that good; the building exists; it is not the Governor's)
    legality  the good belongs to the scenario's era (engine.goods_allowed)
    bounds    a price inside the good's floor and ceiling (agent_actions._price_bounds)
    means     cash for at least one unit of a purchase; the price of a ship; the cargo on hand

A ship, a voyage, a route and every cancel pass here too (Daniel, 2026-12-07, after the trace in
docs/archive/reviews/2026-12/2026-12-07_c16-tracer_player-routes-vs-gates.md). A voyage's cargo above the hold is cut to
the hold; an unknown port is refused, never replaced by a default. A cancel is checked for standing (the
order is one the player has) and recorded.

A head-count is bounded by the most hands the player's building may hold (Building.hands_ceiling:
config.MAX_WORKERS_BY_GOOD for the mill and the bakery, else config.MAX_ABSOLUTE_WORKERS), not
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
    top = max([int(b.hands_ceiling(building_good(b))) for b in blds if hasattr(b, "hands_ceiling")]
              or [int(config.MAX_ABSOLUTE_WORKERS)])   # a staple works may hold more (config.MAX_WORKERS_BY_GOOD)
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


ALMACEN = "almacen"                     # the player's own storehouse, as the routes name it


def ship(sim: Any, player: Any, name: Any) -> Verdict:
    """Buying a ship: a name that is text (or none), and the deed's price in cash."""
    text = "SHIP {}".format(name)
    if name is not None and not isinstance(name, str):
        return _record(sim, player, text, False, "shape", "el nombre del barco debe ser texto")
    deed = float(config.SHIP_DEED_PRICE)
    gold = float(getattr(player, "gold", 0.0) or 0.0)
    if gold < deed:
        return _record(sim, player, text, False, "means", "el barco cuesta {:.0f} PoE; la caja tiene {:.0f}".format(deed, gold))
    return _record(sim, player, text, True, "ok", "compra un barco por {:.0f} PoE".format(deed), (name or "").strip())


def dispatch(sim: Any, player: Any, ship_id: Any, good: str, qty: Any, destination: Any) -> Verdict:
    """Sending a ship: a ship of the player's that lies in port, a port the ships sail to, a good of the era,
    cargo cut to the hold, and that cargo on hand."""
    text = "DISPATCH ship {} {} {} to {}".format(ship_id, good, qty, destination)
    q, sid = _qty(qty), _number(ship_id)
    if not good or q is None or sid is None or sid != int(sid) or not isinstance(destination, str) or not destination:
        return _record(sim, player, text, False, "shape", "faltan campos: ship_id, good, una cantidad mayor que 0 y un puerto")
    vessel = next((s for s in getattr(player, "ships", None) or [] if s.get("id") == int(sid)), None)
    if vessel is None:
        return _record(sim, player, text, False, "standing", "barco {} no encontrado".format(int(sid)))
    if vessel.get("status") != "docked":
        return _record(sim, player, text, False, "standing", "el barco «{}» no está en puerto".format(vessel.get("name", "")))
    if destination not in config.EXPORT_PORTS:
        return _record(sim, player, text, False, "standing", "puerto desconocido: {} (los barcos van a {})".format(
            destination, ", ".join(sorted(config.EXPORT_PORTS))))
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    hold = float(vessel.get("capacity", 0.0) or 0.0)
    cut = min(q, hold)
    note = "" if cut == q else " (recortado de {:g} a la bodega del barco, {:g})".format(q, hold)
    have = float((getattr(player, "inventory", None) or {}).get(good, 0.0) or 0.0)
    if cut <= 0 or have < cut:
        return _record(sim, player, text, False, "means", "en el almacén hay {:.1f} de {}; el barco pide {:.1f}".format(have, good, cut))
    return _record(sim, player, text, True, "ok",
                   "zarpa «{}» a {} con {:g} de {}{}".format(vessel.get("name", ""), destination, cut, good, note),
                   (int(sid), cut, destination))


def route(sim: Any, player: Any, good: str, qty: Any, source: Any, dest: Any) -> Verdict:
    """A standing transfer: two different places, each the storehouse or one of the player's buildings
    (by its label, as the engine reads a route), a good of the era and a quantity."""
    text = "ROUTE {} {} {} -> {}".format(good, qty, source, dest)
    q = _qty(qty)
    if not (place(source) and place(dest)):
        return _record(sim, player, text, False, "shape", "origen y destino deben ser un nombre o un número")
    if not good or q is None:
        return _record(sim, player, text, False, "shape", "faltan campos: good, y una cantidad mayor que 0")
    if source == dest:
        return _record(sim, player, text, False, "shape", "origen y destino deben ser distintos")
    labels = {getattr(b, "label", None) for b in getattr(player, "buildings", None) or []}
    for ref in (source, dest):
        if ref != ALMACEN and ref not in labels:
            return _record(sim, player, text, False, "standing", "{} no es el almacén ni un edificio suyo".format(ref))
    ok, gate, msg = _good_ok(sim, good)
    if not ok:
        return _record(sim, player, text, False, gate, msg)
    return _record(sim, player, text, True, "ok", "ruta: {:g} de {} por vuelta, {} -> {}".format(q, good, source, dest), q)


def cancel(sim: Any, player: Any, what: str, ref: Any) -> Verdict:
    """Taking back a standing order: it must be one the player has. `what` is contract, route, buy_order,
    sell_floor or workers; `ref` is its id, its good or the building's number. Recorded like any order."""
    text = "CANCEL {} {}".format(what, ref)
    if what in ("contract", "route"):
        held = getattr(player, "contracts" if what == "contract" else "routes", None) or []
        n = _number(ref)
        found = n is not None and any(x.get("id") == int(n) for x in held)
        missing = ("contrato {} no encontrado" if what == "contract" else "ruta {} no encontrada").format(ref)
    elif what in ("buy_order", "sell_floor"):
        if not ref or not isinstance(ref, str):
            return _record(sim, player, text, False, "shape", "falta campo: good")
        held = getattr(player, "_standing_buys" if what == "buy_order" else "_standing_sells", None) or []
        found = any(getattr(o, "good", None) == ref for o in held)
        missing = ("no hay orden de compra de {}" if what == "buy_order" else "no hay venta fijada de {}").format(ref)
    elif what == "workers":
        n = _number(ref)
        pb = _building(player, int(n)) if n is not None and n == int(n) else None
        found = pb is not None and any(getattr(b, "player_worker_target", None) is not None
                                       for b in getattr(pb.agent, "buildings", []) or [])
        missing = ("edificio {} no encontrado" if pb is None else "el edificio {} no tiene brazos fijados").format(ref)
    else:
        return _record(sim, player, text, False, "shape", "no se puede cancelar: {}".format(what))
    if not found:
        return _record(sim, player, text, False, "standing", missing)
    return _record(sim, player, text, True, "ok", "cancelado: {} {}".format(what, ref), ref)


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
    from c1600.systems import agua as _agua
    if good is None or not _agua.good_on(good):          # water while WATER_ON is off (QA 2026-12-17, F3)
        return _record(sim, player, text, False, "shape", "tipo de edificio desconocido: {}".format(btype))
    from c1600.systems import trigo as _trigo
    if key == "raw" and not _trigo.grown_here(good):     # wheat comes by sea (E80, S4)
        return _record(sim, player, text, False, "legality", _trigo.NOT_GROWN_MSG)
    from c1600.houses.player import BUILDING_CATALOGUE
    if str(btype) not in BUILDING_CATALOGUE:              # the engine builds only the catalogue's (QA 2026-12-22, finding 6)
        return _record(sim, player, text, False, "shape", "tipo de edificio desconocido: {}".format(btype))
    era = getattr(sim, "era", None)
    if not in_era(producer_era(good), era):
        return _record(sim, player, text, False, "legality", "{} no se hace aquí en esta época".format(good))
    try:
        from c1600.houses.player import building_prices
        work = float((building_prices().get(str(btype)) or {}).get("work", 0.0) or 0.0)
    except Exception:          # a catalogue without prices: the engine's own check still stands
        work = 0.0
    fee = float(player.licence_due(str(btype), _agua.material(chain_name))) if hasattr(player, "licence_due") else 0.0
    asks = fee > 0 and hasattr(sim, "player_licence_asks") and sim.player_licence_asks(str(btype))
    if asks and sim.politics.open_request(player.name) is not None:     # a model Governor decides (E83): one request at a time
        return _record(sim, player, text, False, "rate", "ya pide una licencia al Gobernador: espere su respuesta")
    if fee > 0 and not asks:                             # the licence (E38): the Governor's favour, as a house's FOUND
        from c1600.systems import politics as _p
        book = getattr(sim, "politics", None)
        need_f = float(_p._cfg("GOV_RULE_FAVOUR_LICENCE"))
        has_f = book.favour(player.name, int(getattr(sim, "turn", 0))) if book is not None else 0.0
        if has_f < need_f:
            return _record(sim, player, text, False, "legality",
                           "el Gobernador no da licencia a quien no tiene en su gracia: su favor es {:.0f} y pide {:.0f} "
                           "(regálele: Regalo al Gobernador)".format(has_f, need_f))
    gold = float(getattr(player, "gold", 0.0) or 0.0)
    if gold < work + fee + b:
        return _record(sim, player, text, False, "means",
                       "la obra cuesta {:.0f}, la licencia {:.0f} y el presupuesto {:.0f}; la caja tiene {:.0f}".format(work, fee, b, gold))
    lic = "licencia {:.0f} + ".format(fee) if fee > 0 else ""
    if asks:
        return _record(sim, player, text, True, "ok", "pide al Gobernador licencia para {} ({}): si la da, obra {:.0f} + {}presupuesto {:.0f}".format(
            btype, good, work, lic, b), b)
    return _record(sim, player, text, True, "ok", "compra {} ({}): obra {:.0f} + {}presupuesto {:.0f}".format(btype, good, work, lic, b), b)


def gift(sim: Any, player: Any, amount: Any) -> Verdict:
    """A gift to the Governor, through a house's GIFT gates: a positive sum, no more than GIFT_MAX_SHARE of the cash,
    GIFTS_PER_TURN a turn. The favour it buys is what the player's licence asks (E38)."""
    from c1600.systems import politics as _p
    text = "GIFT {} {}".format(_p.GOVERNOR, amount)
    a = _number(amount)
    book = getattr(sim, "politics", None)
    if book is None:
        return _record(sim, player, text, False, "legality", "no hay libro de favores en esta partida")
    if a is None or a <= 0:
        return _record(sim, player, text, False, "shape", "regalo nulo: diga cuántos pesos")
    gold = max(0.0, float(getattr(player, "gold", 0.0) or 0.0))
    if a > gold * float(_p._cfg("GIFT_MAX_SHARE")):
        return _record(sim, player, text, False, "means",
                       "un regalo de {:.0f} pasa de {:.0%} de su caja".format(a, float(_p._cfg("GIFT_MAX_SHARE"))))
    if book.gifts_this_turn(player.name, int(getattr(sim, "turn", 0))) >= int(_p._cfg("GIFTS_PER_TURN")):
        return _record(sim, player, text, False, "rate", "ya hizo un regalo esta vuelta")
    return _record(sim, player, text, True, "ok", "regala {:.0f} pesos al Gobernador".format(a), a)


def directives(sim: Any, player: Any) -> Verdict:
    """Tax, tariffs and spending are the Governor's verbs (TAX, TARIFF, SPEND). A house asks for them by PETITION."""
    who = player if player is not None else type("_Anon", (), {"name": "servidor"})()
    return _record(sim, who, "DIRECTIVES", False, "standing",
                   "impuestos, aranceles y gasto los ordena el Gobernador; una casa los pide con PETITION")
