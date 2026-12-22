"""
c1600/sim/chronicle.py — the city's chronicle (docs/agents/AGENTS_AND_WORLD.md, B8).

A few Spanish lines per turn, written by rule from the turn log: nothing here is invented,
every line is an event in the record. For the stream, the game and the reader of a run.
"""
from __future__ import annotations

from typing import Any, Dict, List

from c1600.systems import intel as _intel
from c1600.systems import politics as _politics
from c1600.systems import cabildo as _cabildo

GOOD_ES = {"clothing": "ropa", "cloth": "paño", "raw_cotton": "algodón", "rum": "ron", "bread": "pan", "cigars": "cigarros",
           "chocolate": "chocolate", "flour": "harina", "grain": "trigo", "maize": "maíz", "cassava": "yuca", "casabe": "casabe", "sugar_cane": "caña", "molasses": "melaza",
           "fresh_fish": "pescado fresco", "salted_fish": "pescado salado", "smoked_fish": "pescado ahumado",
           "cured_meat": "carne", "sausages": "embutidos"}


# One line per world event, keyed by the event's name in events.py and engine.py.
WORLD_ES = {
    "Pirate Raid":               "Piratas asaltan las naves frente a la costa; se pierde carga y sube el miedo en el puerto.",
    "Cotton Blight":             "Una plaga arruina la cosecha de algodón al norte de la ciudad.",
    "Fire at the Aduana":        "Arde la Aduana; se queman fardos y registros.",
    "Dutch Contraband":          "Entra contrabando holandés por la bahía y abarata los géneros en la plaza.",
    "Yellow Fever Outbreak":     "Brote de fiebre amarilla: faltan brazos en los obrajes y en los muelles.",
    "Holy Week":                 "Semana Santa: la ciudad deja el trabajo y llena las iglesias.",
    "Earthquake":                "Un temblor agrieta las murallas y asusta a mercaderes y compradores.",
    "Spanish Treasure Fleet":    "Fondea la Flota de Tierra Firme; la plaza se llena de compradores y de plata.",
    "New Settlers Arrive":       "Llegan nuevos pobladores de Castilla; crece el vecindario.",
    "War Rumour with England":   "Corre el rumor de guerra con Inglaterra; los navíos no se atreven a salir.",
    "Portuguese Carrack":        "Una carraca portuguesa entra en la bahía con géneros de fuera.",
    "Alcabala Doubled":          "Por orden del Virrey se dobla la alcabala mientras dure la urgencia.",
    "Governor's Visita":         "Visita del Gobernador a la plaza: la casa más rica, multada por concertar precios.",
    "DISEASE":                   "La enfermedad corre por los barrios pobres.",
    "TIER_UP":                   "La ciudad crece y sube de rango.",
    "SLUM":                      "Crecen los arrabales: no hay casas para tanta gente.",
}


def _g(good: str) -> str:
    return GOOD_ES.get(good, str(good).replace("_", " "))


def entries(tl: dict, prev: dict = None) -> List[str]:
    out: List[str] = []
    for e in (tl.get("residencia") or {}).get("events") or []:        # the Crown's verdict leads the day
        out.append(e["text"].rstrip(".") + ".")
    # ---- letters
    for e in (tl.get("messages") or {}).get("events") or []:
        if e.get("kind") == "OFFER" and (e.get("terms") or {}).get("verb") == "GREMIO":
            out.append("{} propone a {} un gremio de {} con postura de {:g} pesos.".format(
                e["from"], e["to"], _g(e["terms"]["good"]), e["terms"]["floor"]))
        elif e.get("kind") == "OFFER" and (e.get("terms") or {}).get("verb") == "MARRY":
            groom = e["terms"].get("son_of")
            bride = e["to"] if groom == e["from"] else e["from"]
            out.append("{} pide para su hijo la mano de una hija de {}, con dote de {:g} pesos.".format(groom, bride, e["terms"]["dowry"])
                       if groom == e["from"] else
                       "{} ofrece a {} una hija en matrimonio, con dote de {:g} pesos.".format(e["from"], e["to"], e["terms"]["dowry"]))
        elif e.get("kind") == "OUTCOME" and str(e.get("terms_text", "")).startswith("MARRY"):
            if e.get("outcome") == "rejected":
                out.append("{} niega el matrimonio que proponía {}.".format(e["from"], e["to"]))
        elif e.get("kind") == "OUTCOME":
            verb = {"accepted": "acepta", "rejected": "rechaza", "lapsed": "deja sin respuesta", "failed": "no puede cumplir"}.get(e.get("outcome"))
            if verb and e.get("outcome") != "lapsed":
                out.append("{} {} la oferta de {}.".format(e["from"], verb, e["to"]))
    # ---- what was told, and what the books showed
    out += _intel.chronicle_lines((tl.get("intel") or {}).get("events"))
    out += _politics.chronicle_lines((tl.get("politics") or {}).get("events"))
    out += _cabildo.chronicle_lines((tl.get("cabildo") or {}).get("events"))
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
    # ---- families
    for e in (tl.get("people") or {}).get("events") or []:
        t = e.get("text", "")
        out.append((t[:1].upper() + t[1:]).rstrip(".") + ".")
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
    # ---- what befalls the city (events.py names the event; the telling is ours, in Spanish)
    for ev in tl.get("events") or []:
        line = WORLD_ES.get(ev.get("name"))
        if line and line not in out:
            out.append(line)
    return out[:10]
