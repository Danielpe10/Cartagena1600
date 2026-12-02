"""
chronicle.py — the city's chronicle (docs/AGENTS_AND_WORLD.md, B8).

A few Spanish lines per turn, written by rule from the turn log: nothing here is invented,
every line is an event in the record. For the stream, the game and the reader of a run.
"""
from __future__ import annotations

from typing import Any, Dict, List

GOOD_ES = {"clothing": "ropa", "cloth": "paño", "raw_cotton": "algodón", "rum": "ron", "bread": "pan", "cigars": "cigarros",
           "chocolate": "chocolate", "flour": "harina", "grain": "trigo", "sugar_cane": "caña", "molasses": "melaza"}


def _g(good: str) -> str:
    return GOOD_ES.get(good, str(good).replace("_", " "))


def entries(tl: dict, prev: dict = None) -> List[str]:
    out: List[str] = []
    # ---- letters
    for e in (tl.get("messages") or {}).get("events") or []:
        if e.get("kind") == "OFFER" and (e.get("terms") or {}).get("verb") == "GREMIO":
            out.append("{} propone a {} un gremio de {} con postura de {:g} pesos.".format(
                e["from"], e["to"], _g(e["terms"]["good"]), e["terms"]["floor"]))
        elif e.get("kind") == "OUTCOME":
            verb = {"accepted": "acepta", "rejected": "rechaza", "lapsed": "deja sin respuesta", "failed": "no puede cumplir"}.get(e.get("outcome"))
            if verb and e.get("outcome") != "lapsed":
                out.append("{} {} la oferta de {}.".format(e["from"], verb, e["to"]))
    # ---- guilds
    members = {g: v.get("members") or [] for g, v in ((tl.get("gremios") or {}).get("gremios") or {}).items()}
    for e in (tl.get("gremios") or {}).get("events") or []:
        good, by, kind = _g(e.get("good")), e.get("by"), e.get("kind")
        if kind == "formed":
            ms = members.get(e.get("good")) or [by]
            out.append("Queda formado el gremio de {}: {}.".format(good, " y ".join(ms)))
        elif kind == "joined":
            out.append("{} entra en el gremio de {}.".format(by, good))
        elif kind == "floor":
            out.append("El gremio de {} mueve su postura: {}.".format(good, e.get("text", "").split(":")[-1].strip()))
        elif kind == "breach":
            out.append("{} vende {} por debajo de la postura del gremio y es multada.".format(by, good))
        elif kind == "left":
            out.append("{} abandona el gremio de {}.".format(by, good))
        elif kind == "expelled":
            out.append("El gremio de {} expulsa a {} por reincidente.".format(good, by))
        elif kind == "dissolved":
            out.append("El gremio de {} queda disuelto.".format(good))
    # ---- petitions
    for e in (tl.get("petitions") or {}).get("events") or []:
        k = e.get("kind")
        if k == "filed":
            out.append("{} eleva petición al Gobernador: {}.".format(e["house"], e.get("text", "")))
        elif k in ("granted", "granted in part", "denied"):
            out.append("El Gobernador {} la petición de {}.".format(
                {"granted": "concede", "granted in part": "concede en parte", "denied": "deniega"}[k], e["house"]))
    # ---- the Governor and the city, against the turn before
    gov, pgov = tl.get("governor") or {}, (prev or {}).get("governor") or {}
    if pgov and abs(float(gov.get("tax_rate", 0)) - float(pgov.get("tax_rate", 0))) >= 0.0049:
        out.append("La alcabala pasa del {:.0f} al {:.0f} por ciento.".format(100 * pgov["tax_rate"], 100 * gov["tax_rate"]))
    if gov.get("situado_received") and gov.get("garrison_spend", 0) < 0.9 * gov["situado_received"]:
        out.append("La guarnición cobra sólo {:.0f} de los {:.0f} pesos del situado.".format(gov["garrison_spend"], gov["situado_received"]))
    town, ptown = tl.get("town") or {}, (prev or {}).get("town") or {}
    if ptown and float(town.get("happiness", 1)) < 0.40 <= float(ptown.get("happiness", 1)):
        out.append("La ciudad amanece airada.")
    was = {a.get("name") for a in (prev or {}).get("agents") or [] if a.get("bankrupt")}
    for a in tl.get("agents") or []:
        if a.get("bankrupt") and prev is not None and a.get("name") not in was:
            out.append("Quiebra {}.".format(a.get("name")))
    # World events (storms, blights, fleets) are still written in English by events.py: not told here yet.
    return out[:8]
