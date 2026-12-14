# -*- coding: utf-8 -*-
"""
c1600/systems/prologo.py  --  the prologue of 1585: its calendar and its news
==============================================================================
docs/PROLOGUE_1585.md §2-§4; Daniel's rulings N1, N2, N12, N13 (2026-12-08).

A season opens on 1 October 1585 in the city before the fire. The prologue is
config.PROLOGUE_TURNS turns of half a month each (P1 = 1 Oct 1585 ... P10 = 15 Feb 1586):
a turn is still one week of market, but the calendar moves half a month, and the slow
clock (ageing, the yearly marriages and proofs, interest, the city's growth, the yearly
calendar of Holy Week and the fleet) stops (ruling N12; the engine holds it while
SimEngine.prologue is set).

The news comes on its date (ruling N2), whatever the houses are doing. A rumour (Vigo,
Cape Verde, sails off Hispaniola) is uncertain and is marked so; the warning boat from
Santo Domingo is certain. From the first rumour the city lays in food that keeps, so its
price rises (config.PROLOGUE_STORES, config.PROLOGUE_PRICE_RISE).

Real names (ruling D9): the news names Drake ("el Draque"); the Governor of the mechanics
is the game's invented stand-in, so the news of his successor names nobody.

Dates are Spanish (Gregorian), as in docs/LORE_1586.md. What reached the city when is
game-placed; the events themselves are sourced in docs/LORE_1586.md §3 and §8.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config

MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre")

# (day, month, year) of each prologue turn: half a month apart from 1 October 1585.
DATES = [(1, 10, 1585), (15, 10, 1585), (1, 11, 1585), (15, 11, 1585), (1, 12, 1585),
         (15, 12, 1585), (1, 1, 1586), (15, 1, 1586), (1, 2, 1586), (15, 2, 1586)]

# The news of each turn: (turn, name, certain, chronicle line). docs/PROLOGUE_1585.md §4.
NEWS = [
    (1, "SUCESOR", True,
     "Llega aviso de Castilla: el Rey ha nombrado nuevo gobernador, que vendrá a tomar residencia al que lo es."),
    (4, "RUMOR_VIGO", False,
     "Dicen que una armada inglesa saqueó Vigo y Bayona, en Galicia, y robó sus iglesias."),
    (6, "RUMOR_CABO_VERDE", False,
     "Dicen que los ingleses quemaron Santiago de Cabo Verde. Nadie sabe adónde van ahora."),
    (8, "RUMOR_ESPANOLA", False,
     "Unos pescadores cuentan que vieron velas inglesas frente a la Española."),
    (9, "AVISO_SANTO_DOMINGO", True,
     "Llega aviso: Santo Domingo ha caído en manos inglesas. El Draque viene."),
    (9, "ALARDE", True,
     "El Gobernador llama a las armas a los vecinos; faltan pólvora y plomo. Salen de la ciudad mujeres, "
     "niños, oro y paños, camino de Turbaco."),
    (10, "VISPERA", True,
     "Víspera: los capitanes de las galeras no se ponen de acuerdo, y al norte se ven velas."),
]


def turns() -> int:
    return int(config.PROLOGUE_TURNS)


def date_of(turn: int) -> Optional[tuple]:
    """(day, month, year) of a prologue turn, or None past the prologue."""
    return DATES[turn - 1] if 1 <= turn <= min(turns(), len(DATES)) else None


def date_label(turn: int) -> str:
    """The date of a prologue turn as the game shows it: "15 de noviembre de 1585"."""
    d = date_of(turn)
    return "" if d is None else "{} de {} de {}".format(d[0], MONTHS_ES[d[1] - 1], d[2])


def news_of(turn: int) -> List[dict]:
    """The news that arrives on a prologue turn, as turn-log events."""
    return [{"name": name, "kind": "prologo", "certain": certain, "description": text}
            for t, name, certain, text in NEWS if t == turn]


def step(sim: Any, turn: int, turn_log: dict) -> Dict[str, Any]:
    """The engine's call on a prologue turn, before the market: the turn's news into the log,
    and the price of food that keeps raised when the turn brings a rumour or the warning
    (config.PROLOGUE_PRICE_RISE). Writes turn_log["prologue"]. Returns it."""
    events = turn_log.setdefault("events", [])
    news = news_of(turn)
    events.extend(news)
    rise = float(config.PROLOGUE_PRICE_RISE.get(turn, 1.0))
    raised: Dict[str, float] = {}
    if rise != 1.0:
        market = sim.market
        for good in config.PROLOGUE_STORES:
            if good in market.last_price:
                new = market._clamp_price(good, market.last_price[good] * rise)
                market.last_price[good] = new
                raised[good] = round(new, 2)
        if raised:
            events.append({"name": "ACOPIO", "kind": "prologo", "certain": True,
                           "description": "Los vecinos acopian bastimentos que se guardan: suben el pescado "
                                          "salado, la cecina, el grano y la harina."})
    out = {"turn": turn, "of": turns(), "date": date_label(turn), "news": [n["name"] for n in news],
           "stores": raised}
    turn_log["prologue"] = out
    return out
