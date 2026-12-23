# -*- coding: utf-8 -*-
"""
c1600/systems/prologo.py  --  the prologue of 1585: its calendar and its news
==============================================================================
docs/world/PROLOGUE_1585.md §2-§4; Daniel's rulings N1, N2, N12, N13 (2026-12-08).

A season opens on 1 October 1585 in the city before the fire. The prologue is
config.PROLOGUE_TURNS turns of half a month each (P1 = 1 Oct 1585 ... P10 = 15 Feb 1586):
a turn is still one week of market, but the calendar moves half a month, and the slow
clock (ageing, the yearly marriages and proofs, interest, the city's growth, the yearly
calendar of Holy Week and the fleet) stops (ruling N12; the engine holds it while
SimEngine.prologue is set).

The news comes on its date (ruling N2), whatever the houses are doing. A rumour (Vigo,
Cape Verde, sails off Hispaniola) is uncertain and is marked so; the warning boat from
Santo Domingo is certain. From the first rumour the households lay in food that keeps: on a
news turn they want more of it (config.PROLOGUE_STORES, config.PROLOGUE_HOARD; town.hoard,
read by town.consumer_demand), and pay the sellers for it, so the price rises only where the
stores run short (Daniel 2026-12-13, Q13).

The Cabildo holds one election in the prologue, on 1 January 1586 (config.PROLOGUE_ELECTION_TURN;
Q11): start() makes it the book's first and last election, so the turn log names it until it is
held and no election after it, and no house stands for one. A prologue world runs config.PROLOGUE_TURNS turns and no more (check_turn).

Real names (ruling D9): the news names Drake ("el Draque"); the Governor of the mechanics
is the game's invented stand-in, so the news of his successor names nobody.

Dates are Spanish (Gregorian), as in docs/world/LORE_1586.md. What reached the city when is
game-placed; the events themselves are sourced in docs/world/LORE_1586.md §3 and §8.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config

MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre")

# (day, month, year) of each prologue turn: half a month apart from 1 October 1585.
DATES = [(1, 10, 1585), (15, 10, 1585), (1, 11, 1585), (15, 11, 1585), (1, 12, 1585),
         (15, 12, 1585), (1, 1, 1586), (15, 1, 1586), (1, 2, 1586), (15, 2, 1586)]

# The news of each turn: (turn, name, certain, chronicle line). docs/world/PROLOGUE_1585.md §4.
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


def start(sim: Any) -> None:
    """At world creation, in a prologue world: the Cabildo's one election of the prologue falls on
    PROLOGUE_ELECTION_TURN (Q11). The book's later elections follow every CABILDO_TERM turns."""
    book = getattr(sim, "cabildo", None)
    if book is not None:
        book.first_election = book.last_election = int(config.PROLOGUE_ELECTION_TURN)


def check_turn(sim: Any) -> None:
    """Before a turn of a prologue world: the prologue ends on its eve. Past it the world is to be
    finished (sim/prologue.Prologue.finish), not run on with no date and the slow clock held."""
    if getattr(sim, "prologue", False) and int(sim.turn) >= turns():
        raise RuntimeError("the prologue ended at P{}: finish it (Prologue.finish) to reach 1586".format(turns()))


def step(sim: Any, turn: int, turn_log: dict) -> Dict[str, Any]:
    """The engine's call on a prologue turn, before the market: the turn's news into the log, and
    the households' hoarding of food that keeps on a turn that brings a rumour or the warning
    (config.PROLOGUE_HOARD, set on town.hoard for this turn's demand). Writes turn_log["prologue"],
    whose "stores" are the demand multipliers of the turn. Returns it."""
    events = turn_log.setdefault("events", [])
    news = news_of(turn)
    events.extend(news)
    mult = float(config.PROLOGUE_HOARD.get(turn, 1.0))
    hoard = {g: mult for g in config.PROLOGUE_STORES} if mult != 1.0 else {}
    sim.town.hoard = hoard
    if hoard:
        events.append({"name": "ACOPIO", "kind": "prologo", "certain": True,
                       "description": "Los vecinos acopian bastimentos que se guardan: piden más pescado "
                                      "salado, cecina, maíz, casabe y harina."})
    out = {"turn": turn, "of": turns(), "date": date_label(turn), "news": [n["name"] for n in news],
           "stores": dict(hoard)}
    turn_log["prologue"] = out
    return out
