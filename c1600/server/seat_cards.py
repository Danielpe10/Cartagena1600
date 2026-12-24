"""c1600/server/seat_cards.py -- the seat's order cards, in Spanish, for a person (docs/view/VISTA_PLAN.md F).

The engine offers a house its orders as help lines written for the model: an example order in JSON
and a note in English ("now 31.14; pct -30 to +30; allowed 12.0 to 120.0"). The person used to see
those lines as they were. Here each kind of order gets its own card: a section, a title, one sentence
saying what it does, the number or the choice the person sets, the facts read from the note, and the
risk. The order itself is the engine's own example with the person's number and choice put in it, so
nothing here decides what an order may be.

A note this module cannot read still makes a card (title and sentence, no facts): `card["read"]` is
False then, and tests/view/test_seat_cards.py fails, so a change to the engine's wording is seen.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

GOVERNOR = "El Gobernador"

GROUPS = [("taller", "Tu taller"), ("dinero", "Dinero y deudas"), ("tratos", "Gremio, abastos y obras"),
          ("cabildo", "Cabildo y Gobernador"), ("favor", "Favores y honra"), ("sombra", "En la sombra")]

# The seat's screen (docs/view/SEAT_UI_PLAN.md, ruling V21): four tabs at the foot of the city, each with its sub-tabs.
# CASA also gets one sub-tab for each works the house holds ("obra:<its name>"), put after Resumen by the page.
TABS = [("persona", "PERSONA", [("familia", "La familia"), ("relaciones", "Relaciones"), ("libros", "Los libros")]),
        ("casa", "CASA", [("resumen", "Resumen"), ("ordenes", "Órdenes dadas"), ("fundar", "Fundar y remates"),
                          ("dinero", "Dinero"), ("sombra", "En la sombra")]),
        ("gremio", "GREMIO", [("mio", "Mi gremio"), ("ciudad", "Los gremios de la ciudad")]),
        ("cabildo", "CABILDO", [("cabildo", "El Cabildo"), ("gobernador", "El Gobernador"), ("abastos", "Abastos y obras"),
                                ("justicia", "Justicia"), ("cronica", "Crónica")])]
OBRA = "obra:"                                  # a works' own sub-tab under CASA
PLAZA = ("plaza", "plaza")                      # the market sheet, opened from the bar (ruling V24): no tab of the four
PLAZA_NAME = "La plaza"
PLACE = {"PRICE": PLAZA, "DUMP": PLAZA, "STOCK": PLAZA,      # on their works' sub-tab when the house holds it, else on the market sheet
         "HIRE": PLAZA, "FIRE": PLAZA, "REPAIR": PLAZA, "REBUILD": PLAZA,
         "FOUND": ("casa", "fundar"), "CENSO": ("casa", "dinero"), "REDIMIR": ("casa", "dinero"), "REPAY": ("casa", "dinero"),
         "DEMAND": ("casa", "dinero"), "FORGIVE": ("casa", "dinero"), "SMUGGLE": ("casa", "sombra"), "OVERCHARGE": ("casa", "sombra"),
         "GIFT": ("persona", "relaciones"), "PROBANZA": ("persona", "familia"),     # a gift is an act on a house's page; the proof is the family's own (Daniel, 2026-12-24)
         "GREMIO": ("gremio", "mio"), "JOIN": ("gremio", "mio"), "LEAVE": ("gremio", "mio"), "BID": ("cabildo", "abastos"),
         "STAND": ("cabildo", "cabildo"), "WITHDRAW": ("cabildo", "cabildo"), "VOTE": ("cabildo", "cabildo"), "AYE": ("cabildo", "cabildo"),
         "NAY": ("cabildo", "cabildo"), "TASA": ("cabildo", "cabildo"), "BREAK": ("cabildo", "cabildo"), "NOMINATE": ("cabildo", "cabildo"),
         "RESOLVE": ("cabildo", "cabildo"), "INSPECT": ("cabildo", "cabildo"), "PETITION": ("cabildo", "gobernador"),
         "DENOUNCE": ("cabildo", "justicia"), "BRIBE": ("cabildo", "justicia")}

MATERIAL = {"thatch": "paja", "timber": "madera", "stone": "piedra", "cut_timber": "madera aserrada"}
KIND = {"farm": "hacienda", "mill": "molino", "workshop": "taller", "bodega": "bodega"}


def _goods() -> Dict[str, str]:
    try:
        from c1600.server.play_server import GOOD_NAMES
        return {k: v[0].lower() + v[1:] for k, v in GOOD_NAMES.items()}
    except Exception:                      # the cards still read without the server's table
        return {}


GOOD_ES = _goods()


def good(g: Any) -> str:
    g = str(g or "")
    return GOOD_ES.get(g) or g.replace("_", " ")


def de(g: str) -> str:
    """'ropa' -> 'de la ropa', 'algodón crudo' -> 'del algodón crudo', 'cigarros' -> 'de los cigarros', 'agua' -> 'del agua'."""
    w = g.split(" ")[0]
    if w.endswith("s"):
        return "de los " + g if not w.endswith("as") else "de las " + g
    if w.endswith("a") and w not in ("agua",):
        return "de la " + g
    return "del " + g


def goods_es(s: str) -> str:
    """The goods' ids in a line ("su clothing y el mío"), in Spanish; nothing else is touched."""
    for k in sorted(GOOD_ES, key=len, reverse=True):
        es = GOOD_ES[k]
        rest = r"(?!" + re.escape(es[len(k):]) + r")" if es.startswith(k + " ") else ""     # "piedra coralina" is not made "piedra coralina coralina"
        s = re.sub(r"\b" + re.escape(k) + r"\b" + rest, es, s)
        s = re.sub(r"\b" + re.escape(k.replace("_", " ")) + r"\b" + rest, es, s)
    return s


def es_text(s: str) -> str:
    """An engine phrase with the goods' ids in it ("tasa de fresh fish a 2.75"): the goods in Spanish."""
    s = re.sub(r"(\d)\.(\d)", r"\1,\2", goods_es(s))
    return s.replace(" la pieza", " pesos la pieza")


_TERMS = [(r"\bGREMIO (.+?) postura ([\d.,]+)", r"un gremio de \1 con precio mínimo de \2 pesos"),
          (r"\bMARRY hijo de (.+?) con hija de la otra casa, dote ([\d.,]+)", r"una boda: el hijo de \1 con la hija de la otra casa, con dote de \2 pesos"),
          (r"\bBRIBE ", "un soborno de "), (r"\bSELL (.+?) ([\d.,]+) a ", r"vender \2 de \1 a "), (r"\bBUY (.+?) ([\d.,]+) a ", r"comprar \2 de \1 a "),
          (r"\bLOAN ", "un préstamo de "), (r"\bBORROW ", "pedir prestados "), (r"\bINTEL sobre ", "una noticia sobre ")]


def terms_es(s: Any) -> str:
    """An offer's terms as the messages write them for the model ("GREMIO clothing postura 32", "BORROW 200 pesos al
    5% por vuelta, a 8 vueltas"), for a person: "un gremio de ropa con precio mínimo de 32 pesos".  The terms may stand
    inside a longer line ("aceptó la oferta (GREMIO clothing postura 32)")."""
    s = str(s or "")
    for pat, to in _TERMS:
        s = re.sub(pat, to, s)
    return es_text(s)


def num(x: Any) -> str:
    """12.0 -> 12, 31.14 -> 31,14 (the Spanish comma)."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    s = ("{:.2f}".format(v)).rstrip("0").rstrip(".")
    return s.replace(".", ",")


def pesos(x: Any) -> str:
    return "{} peso{}".format(num(x), "" if num(x) == "1" else "s")


def turns(t: Any) -> str:
    return "{} vuelta{}".format(t, "" if str(t) == "1" else "s")


def _short(note: str) -> List[str]:
    """'(but teja: other open works want 184, the city has 4 on hand; it is shared among them)' -> a risk line."""
    out = []
    for mat, want, have in re.findall(r"but ([\w ]+): other open works want (\d+), the city has (\d+) on hand", note):
        out.append("falta {}: otras obras piden {} y la ciudad tiene {}; se reparte".format(MATERIAL.get(mat, mat.replace("_", " ")), want, have))
    return out


def _m(pattern: str, note: str):
    return re.search(pattern, note)


def card(example: Dict[str, Any], note: str, others: List[str]) -> Dict[str, Any]:
    """One card from one help line. others: the other houses, for the choices that name a house."""
    v = example.get("verb")
    o = example
    g, where = good(o.get("good")), str(o.get("where") or "")
    c: Dict[str, Any] = {"verb": v, "order": example, "group": "cabildo", "title": v, "what": "", "field": None,
                         "choose": None, "facts": [], "risk": [], "preview": None, "read": True}

    def field(key, before, after, lo=None, hi=None, step=1, path=None):
        val = (o.get("petition") or {}).get(key) if path else o.get(key)
        c["field"] = {"path": path or [key], "before": before, "after": after, "value": val, "min": lo, "max": hi, "step": step}

    def choose(path, label, options, value=None):
        opts = [x if isinstance(x, dict) else {"value": x, "label": x} for x in options]
        c["choose"] = {"path": path, "label": label, "options": opts, "value": value if value is not None else (opts[0]["value"] if opts else "")}

    def miss():
        c["read"] = False

    if v == "PRICE":
        c.update(group="taller", title="Precio " + de(g),
                 what="Sube o baja lo que pides por {} en la plaza.".format(g))
        m = _m(r"now ([\d.]+); pct -(\d+) to \+(\d+); allowed ([\d.]+) to ([\d.]+)", note)
        field("pct", "Cambiar", "%", step=5)
        if m:
            c["field"].update(min=-int(m[2]), max=int(m[3]))
            c["facts"] = ["ahora pides {} pesos".format(num(m[1])), "la ciudad admite de {} a {}".format(num(m[4]), num(m[5])),
                          "como mucho ±{}% por vuelta".format(m[3])]
            c["preview"] = {"kind": "pct", "base": float(m[1]), "say": "quedaría en {} pesos"}
            c["bounds"] = [float(m[4]), float(m[5])]             # what the city admits, for the price slider's ends
        else:
            miss()
    elif v == "DUMP":
        c.update(group="taller", title="Liquidar existencias " + de(g), what="Vendes lo que tienes en almacén para sacarlo ya, por debajo de la plaza.")
        m = _m(r"asks (\d+)% of the market price", note)
        c["facts"] = ["pides el {}% del precio de la plaza".format(m[1])] if m else []
        c["read"] = bool(m)
    elif v == "HIRE":
        c.update(group="taller", title="Tomar brazos · " + where, what="Más brazos en tu {}: más que hacer, más jornales.".format(where))
        m = _m(r"(\d+) of (\d+) hands; at most (\d+) per order", note)
        field("n", "Tomar", "brazos", 1)
        if m:
            c["field"]["max"] = int(m[3])
            c["facts"] = ["ahora {} de {} brazos".format(m[1], m[2]), "como mucho {} por orden".format(m[3])]
        else:
            miss()
    elif v == "FIRE":
        c.update(group="taller", title="Despedir brazos · " + where, what="Menos brazos: menos jornales y menos que hacer.")
        field("n", "Despedir", "brazos", 1)
        c["read"] = "any of your buildings" in note
    elif v == "STOCK":
        c.update(group="taller", title="Insumo: " + g, what="Tu casa compra en la plaza lo que falte para tener siempre esta cantidad.")
        field("level", "Tener siempre", "de " + g + " en almacén", 0)
        m = _m(r"now ([\d.]+)", note)
        c["facts"] = (["ahora tienes {}".format(num(m[1]))] if m else []) + (
            ["paga como mucho {} pesos la pieza".format(num(o["max_price"]))] if o.get("max_price") is not None else [])
        c["read"] = bool(m)
    elif v == "REPAIR":
        c.update(group="taller", title="Reparar · " + where, what="El edificio vuelve a estar sano.")
        m = _m(r"to sound ~(\d+)/(\d+)t", note)
        c["facts"] = ["unos {} pesos, {}".format(m[1], turns(m[2]))] if m else []
        c["risk"] = _short(note)
        c["read"] = bool(m)
    elif v == "REBUILD":
        c.update(group="taller", title="Reconstruir · " + where, what="Levantas de nuevo el edificio, en el material que elijas.")
        opts = []
        for part in note.split("; "):
            m = _m(r"^(\w+) ~(\d+)/(\d+)t", part.strip())
            if m:
                opts.append({"value": m[1], "label": "en {} · ~{} pesos, {}".format(MATERIAL.get(m[1], m[1]), m[2], turns(m[3]))})
        if opts:
            choose(["material"], "", opts, o.get("material"))
        else:
            miss()
        c["risk"] = _short(note)
    elif v == "FOUND":
        c.update(group="taller", title="Fundar · " + where)
        m = _m(r"new (\w+), makes ([\w ]+) \(([\d.]+)x base\): licence (\d+) \+ work ~(\d+)/(\d+)t", note)
        if m:
            c["what"] = "Un negocio nuevo: {} que hace {}.".format(KIND.get(m[1], m[1]), good(m[2].replace(" ", "_")))
            c["makes"] = m[2].replace(" ", "_")                     # the good it would make, for the plaza's price on the card
            c["facts"] = ["licencia {} pesos".format(m[4]), "obra unos {} pesos, {}".format(m[5], turns(m[6])),
                          "{} se paga {} veces lo usual".format(good(m[2].replace(" ", "_")), num(m[3]))]
        else:
            miss()
    elif v == "OVERCHARGE":
        c.update(group="sombra", title="Vender sobre la tasa · " + g, what="Pides por {} más de lo que permite la tasa.".format(g))
        m = _m(r"over the cap (\d+) turns \(([^)]*)\); sold last, fined ([\d.]+)x", note)
        if m:
            c["facts"] = ["durante {}".format(turns(m[1])), "tasa: " + es_text(m[2])]
            c["risk"] = ["tu {} se vende la última; si te pillan, multa de {} veces".format(g, num(m[3]))]
        else:
            miss()
    elif v == "CENSO":
        c.update(group="dinero", title="Censo sobre tu " + where)
        m = _m(r"borrows from (?:the )?(.+?) on your .+?: up to (\d+), ([\d.]+)% a year \(([\d.]+) a turn\), no due date; (\d+) turns unpaid", note)
        field("amount", "Pedir", "pesos", 1)
        if m:
            c["what"] = "El {} te presta sobre el edificio. No hay plazo: pagas réditos cada vuelta.".format(m[1])
            c["field"]["max"] = int(m[2])
            c["facts"] = ["hasta {} pesos".format(m[2]), "{}% al año ({} pesos por vuelta)".format(num(m[3]), num(m[4]))]
            c["risk"] = ["{} sin pagar y te lo embargan y lo venden".format(turns(m[5]))]
        else:
            miss()
    elif v == "REDIMIR":
        c.update(group="dinero", title="Redimir el censo · " + where, what="Pagas el censo entero y el edificio queda libre.")
        m = _m(r"(\d+) pesos, ([\d.]+) a turn.*; (\d+) redeems it", note)
        c["facts"] = ["debes {} pesos, {} por vuelta".format(m[1], num(m[2])), "con {} pesos queda redimido".format(m[3])] if m else []
        c["read"] = bool(m)
    elif v == "REPAY":
        c.update(group="dinero", title="Pagar a " + str(o.get("house")), what="Devuelves lo que le debes.")
        field("amount", "Pagar", "pesos", 1)
        m = _m(r"you owe (\d+)", note)
        if m:
            c["field"]["max"] = int(m[1])
            c["facts"] = ["le debes {} pesos".format(m[1])]
        else:
            miss()
    elif v == "DEMAND":
        c.update(group="dinero", title="Reclamar a " + str(o.get("house")),
                 what="Su deuda contigo está vencida: pides al Gobernador que embargue para pagarte. Puede dejarlo estar.")
        c["read"] = "overdue" in note
    elif v == "FORGIVE":
        c.update(group="dinero", title="Perdonar a " + str(o.get("house")), what="Borras lo que te debe.")
        c["read"] = "writes off" in note
    elif v == "GIFT":
        c.update(group="favor", title="Hacer un regalo", what="Un regalo en privado compra favor.")
        field("amount", "Regalar", "pesos", 1)
        choose(["house"], "a", [GOVERNOR] + [h for h in others if h != GOVERNOR], o.get("house"))
        m = _m(r"at most (\d+)", note)
        if m:
            c["field"]["max"] = int(m[1])
            c["facts"] = ["como mucho {} pesos".format(m[1]), "nadie más lo sabe"]
        else:
            miss()
    elif v == "PROBANZA":
        c.update(group="favor", title="Probanza de limpieza")
        field("amount", "Pagar a los testigos", "pesos", 0)
        m = _m(r"proof of limpieza, ([\d.]+) pesos, read in (\d+) turns; .*\((\d+)\+ buys a clean proof\)", note)
        if m:
            c["what"] = "Un notario prueba la limpieza de sangre de tu casa: cuesta {} pesos y se lee en {}.".format(num(m[1]), turns(m[2]))
            c["facts"] = ["con {} pesos o más a los testigos, sale limpia".format(m[3])]
        else:
            miss()
    elif v == "GREMIO":
        new = "moves a new floor" in note
        c.update(group="tratos", title=("Nuevo precio mínimo del gremio de " if new else "Proponer un gremio de ") + g,
                 what="Los que hacen {} no venden por debajo de este precio.".format(g))
        field("floor", "Precio mínimo", "pesos", 0, step=0.5)
        c["read"] = new or "proposes a guild" in note
    elif v == "JOIN":
        c.update(group="tratos", title="Entrar al gremio de " + g, what="Aceptas lo que está sobre la mesa.")
    elif v == "LEAVE":
        c.update(group="tratos", title="Salir del gremio de " + g, what="Vuelves a vender al precio que quieras.")
    elif v == "BID":
        obra = str(o.get("obra") or "")
        field("price", "Tu precio", "pesos", 0, step=0.05 if not obra.startswith(("muralla", "remate")) else 1)
        c["group"] = "tratos"
        if obra == "muralla":
            m = _m(r"wall stretch (\d+): ceiling (\d+), your cost ~(\d+) \((\d+) piedra, (\d+) cal, labour\); (lowest bid (\d+)|no bid yet); closes turn (\d+)", note)
            c["title"] = "Pujar por un lienzo de muralla"
            if m:
                c["what"] = "Construyes el tramo {} de la muralla por el precio que pidas. Gana la puja más baja.".format(m[1])
                c["field"]["max"] = int(m[2])
                c["facts"] = ["techo {} pesos".format(m[2]), "te costaría unos {} ({} de piedra, {} de cal y jornales)".format(m[3], m[4], m[5]),
                              "puja más baja: {}".format(m[7]) if m[7] else "aún nadie ha pujado", "se cierra en la vuelta {}".format(m[8]), "se paga a plazos"]
            else:
                miss()
        elif obra.startswith("remate"):
            m = _m(r"remate of the (.+?) that was (.+?)'s \((\w+), (\w+)\): floor (\d+)(?:, best bid (\d+))?(?:, yours (\d+))?; highest bid wins, turn (\d+)", note)
            c["title"] = "Remate del convento"
            field("price", "Ofrecer", "pesos", 0)
            if m:
                c["title"] = "Remate: {} de {}".format(m[1], m[2])
                c["what"] = "El convento vende el edificio embargado. Gana la puja más alta."
                c["facts"] = ["de {}, {}".format(m[3], {"sound": "sano", "damaged": "dañado", "razed": "en ruinas"}.get(m[4], m[4])),
                              "mínimo {} pesos".format(m[5])] + (["mejor puja {}".format(m[6])] if m[6] else []) + (
                              ["la tuya {}".format(m[7])] if m[7] else []) + ["se cierra en la vuelta {}".format(m[8])]
            else:
                miss()
        else:
            m = _m(r"abasto of (\w+), (\d+) turns: .*?your bid( \(([\d.]+)x in the dry season\))?; owe ~(\d+) a turn or a fine; bids ([\d.]+)-([\d.]+), (lowest ([\d.]+)( \(yours\))?|no bid yet); closes turn (\d+)", note)
            ga = good(obra)
            c["title"] = "Abasto de " + ga
            field("price", "Vender a no más de", "pesos la pieza", 0, step=0.05)
            if m:
                c["what"] = "Durante {} tu {} se vende primero en la plaza, a no más de tu precio. Gana la puja más baja.".format(turns(m[2]), ga)
                c["field"].update(min=float(m[6]), max=float(m[7]))
                c["facts"] = ["pujas de {} a {}".format(num(m[6]), num(m[7])),
                              ("puja más baja: {}{}".format(num(m[9]), " (la tuya)" if m[10] else "") if m[9] else "aún nadie ha pujado"),
                              "se cierra en la vuelta {}".format(m[11])] + (["en la seca, {} veces".format(num(m[4]))] if m[4] else [])
                c["risk"] = ["te obliga a entregar unas {} por vuelta, o pagas multa".format(m[5])]
            else:
                miss()
    elif v == "SMUGGLE":
        c.update(group="sombra", title="Contrabando de " + g, what="Traes {} fuera de los libros, a precio extranjero.".format(g))
        field("n", "Traer", "piezas", 1)
        m = _m(r"(\d+)% caught", note)
        c["risk"] = ["{}% de las veces te pillan: pierdes la carga y pagas multa".format(m[1])] if m else []
        try:                                             # what a denunciation costs afterwards: the rule's own figures
            from c1600.systems import politics as _p
            c["risk"].append("durante {} cualquier casa puede denunciarte: el Gobernador embarga de tu almacén hasta lo que trajiste y te multa con {} lo que pagaste".format(
                turns(int(_p._cfg("SMUGGLE_MEMORY"))), "{} veces".format(num(_p._cfg("SMUGGLE_FINE_MULT"))) if float(_p._cfg("SMUGGLE_FINE_MULT")) != 1 else "otro tanto de"))
        except Exception:
            pass
        c["read"] = bool(m)
    elif v == "DENOUNCE":
        c.update(group="sombra", title="Denunciar a una casa", what="La acusas de contrabando ante el Gobernador.")
        choose(["house"], "a", [h for h in others if h != GOVERNOR])
        m = _m(r"if false you pay (\d+)", note)
        c["risk"] = ["si es falso, pagas {} pesos".format(m[1])] if m else []
        c["read"] = bool(m)
    elif v == "BRIBE":
        c.update(group="sombra", what="Le ofreces pesos para que el acta no siga.")
        field("amount", "Ofrecerle", "pesos", 1)
        m = _m(r"acta #(\d+) by fiel (.+?): fine (\d+) due turn (\d+)", note)
        if m:
            c["title"] = "Sobornar al fiel ({})".format(m[2])
            c["facts"] = ["acta #{}: multa de {}".format(m[1], pesos(m[3])), "vence en la vuelta {}".format(m[4])]
        else:
            c["title"] = "Sobornar al fiel"
            miss()
    elif v == "INSPECT":
        c.update(group="cabildo", title="Inspeccionar una casa",
                 what="Eres Fiel Ejecutor la próxima vuelta: registras a una casa que vende con tasa.")
        m = _m(r"over the cap fined ([\d.]+)x, Honra to you\. Sold this turn: (.+)$", note)
        if m:
            sold = [s.rsplit(" ", 1) for s in m[2].split(", ")]
            choose(["house"], "a", [{"value": h, "label": "{} (vendió {})".format(h, q)} for h, q in sold], o.get("house"))
            c["facts"] = ["si vende sobre la tasa, multa de {} veces y honra para ti".format(num(m[1]))]
        else:
            miss()
    elif v == "STAND":
        c.update(group="cabildo", title="Presentarse al Cabildo", what="Tu casa se presenta a regidor, y sigue presentándose hasta que se retire.")
        m = _m(r"election turn (\d+)", note)
        c["facts"] = (["elección en la vuelta {}".format(m[1])] if m else []) + (
            ["tu cabeza quiere un oficio: sin presentarse no hay asiento"] if "wants an office" in note else [])
        d = _m(r"a seat may move a price cap(?: on what you buy: (.+))?$", note)
        if d:
            dear = ["{} (plaza {}, lo usual {})".format(good(a), num(b), num(u)) for a, b, u in re.findall(r"(\w+) \(plaza ([\d.]+), usual ([\d.]+)\)", d[1] or "")]
            c["facts"].append("con asiento puedes proponer tasas" + (" a lo que compras: " + ", ".join(dear) if dear else ""))
        c["read"] = bool(m)
    elif v == "WITHDRAW":
        c.update(group="cabildo", title="Retirar la candidatura", what="Dejas de presentarte al Cabildo, en esta elección y en las que vengan.")
    elif v == "VOTE":
        c.update(group="cabildo", title="Votar regidor", what="Un voto en la elección del Cabildo.")
        m = _m(r"candidates: (.+)$", note)
        if m:
            cands = m[1].split(", ")
            pick = o.get("house") if o.get("house") in cands else None
            choose(["house"], "por", cands, pick)
            if "you stand" in note:
                c["facts"] = ["te presentas: tu voto por ti cuenta"]
        else:
            miss()
    elif v in ("AYE", "NAY"):
        c.update(group="cabildo")
        m = _m(r"motion #(\d+) by (.+?): (.+)$", note)
        if m:
            c["title"] = "Moción de {}".format(m[2])
            c["what"] = es_text(m[3])[0].upper() + es_text(m[3])[1:] + "."
        else:
            c["title"] = "Moción #{}".format(o.get("n"))
            c["read"] = v == "NAY"      # the NAY line carries no note: it is merged into its AYE card
        choose(["verb"], "", [{"value": "AYE", "label": "votar sí"}, {"value": "NAY", "label": "votar no"}], v)
    elif v == "TASA":
        c.update(group="cabildo", title="Moción: tasa " + de(g))
        field("amount", "Precio máximo", "pesos", 0, step=0.1)
        m = _m(r"price cap for (\d+) turns .*\(\w+ sells at ([\d.]+) in the plaza; a cap between ([\d.]+) and ([\d.]+)\)", note)
        if m:
            c["what"] = "Propones al Cabildo un precio máximo para {} durante {}.".format(g, turns(m[1]))
            c["field"].update(min=float(m[3]), max=float(m[4]))
            c["facts"] = ["en la plaza va a {}".format(num(m[2])), "la tasa va de {} a {}".format(num(m[3]), num(m[4]))]
        else:
            miss()
    elif v == "BREAK":
        c.update(group="cabildo", title="Moción: romper un gremio", what="Propones al Cabildo deshacer un gremio y su precio mínimo.")
        m = _m(r"break a guild: (.+)$", note)
        if m:
            choose(["good"], "el de", [{"value": x, "label": good(x)} for x in m[1].split(", ")], o.get("good"))
        else:
            miss()
    elif v == "NOMINATE":
        c.update(group="cabildo", title="Moción: licencia para una casa", what="Propones que el Cabildo dé licencia de comercio a una casa.")
        choose(["house"], "a", [h for h in others if h != GOVERNOR])
    elif v in ("PETITION", "RESOLVE"):
        p = o.get("petition") or {}
        if p.get("verb") == "TAX":
            field("rate", "Alcabala al", "%", 0, step=0.5, path=["petition", "rate"])
        if v == "PETITION":
            c.update(group="cabildo", title="Pedir al Gobernador",
                     what="Pides al Gobernador que ponga la alcabala, el impuesto sobre lo que se vende, en esta cifra.")
            c["read"] = "asks the Governor" in note
        else:
            c.update(group="cabildo", title="Moción: la ciudad pide al Gobernador",
                     what="Propones que el Cabildo pida al Gobernador esta alcabala. Si sale, se oye antes que cualquier casa.")
            m = _m(r"alcabala, now ([\d.]+)%", note)
            c["facts"] = ["la alcabala va ahora al {}%".format(num(m[1]))] if m else []
            c["read"] = bool(m)
    else:
        c.update(title=v.capitalize(), read=False)
    return c


def place(deck: List[Dict[str, Any]], rooms: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Each card's tab and sub-tab. rooms: the works the house holds (name, uses, makes), as the server's house
    route gives them. An order that names a works goes to that works; a price or a clearance to the works that makes
    the good; an input to the works that uses it. A card nobody placed goes to the Cabildo's own sub-tab and is
    marked `placed` False, so the test sees a new kind of order."""
    rooms = rooms or []
    names = {str(r.get("name") or "").lower(): str(r.get("name")) for r in rooms if r.get("name")}
    makes = {r.get("makes"): str(r.get("name")) for r in reversed(rooms) if r.get("makes") and r.get("name")}
    uses = {r.get("uses"): str(r.get("name")) for r in reversed(rooms) if r.get("uses") and r.get("name")}
    subs = {(t, k): n for t, _, ss in TABS for k, n in ss}
    for c in deck:
        v, o = c["verb"], c["order"]
        tab, sub = PLACE.get(v, ("cabildo", "cabildo"))
        c["placed"] = v in PLACE
        at = None
        if v in ("HIRE", "FIRE", "REPAIR", "REBUILD"):
            w = str(o.get("where") or "")
            at = names.get(w.lower()) or w or None                 # a works the list does not hold still gets its own sub-tab
        elif v in ("PRICE", "DUMP"):
            at = makes.get(o.get("good"))
        elif v == "STOCK":
            at = uses.get(o.get("good"))
        elif v == "BID" and str(o.get("obra") or "").startswith("remate"):
            tab, sub = "casa", "fundar"                            # the convent's sale of a seized building: a building to buy
        if at:
            tab, sub = "casa", OBRA + at
        c["tab"], c["sub"] = tab, sub
        c["sub_name"] = at[0].upper() + at[1:] if at else subs.get((tab, sub), PLAZA_NAME)
    return deck


def letter_words(m: Dict[str, Any], good_name: str = "") -> str:
    """A letter sent, in a person's words: "A Bodega Castillo: «Hola»", "A Minas del Chocó: pides un préstamo de 200 pesos".
    `m` is the message as the orders layer takes it (kind, to, words, terms, ref)."""
    kind, to, t = str(m.get("kind") or "").upper(), str(m.get("to") or ""), m.get("terms") or {}
    if kind == "SAY":
        return "A {}: «{}»".format(to, str(m.get("words") or "").strip())
    if kind == "SPY":
        return "Mandas averiguar los libros de {}".format(to)
    if kind in ("ACCEPT", "REJECT"):
        return "{} la carta {}".format("Aceptas" if kind == "ACCEPT" else "Rechazas", m.get("ref"))
    v = str(t.get("verb") or "").upper()
    if v == "GREMIO":
        return "A {}: ofreces un gremio de {} con precio mínimo de {}".format(to, good(t.get("good")) or good_name, pesos(t.get("floor")))
    if v in ("LOAN", "BORROW"):
        return "A {}: {} un préstamo de {} al {} %, a {}".format(to, "ofreces" if v == "LOAN" else "pides", pesos(t.get("amount")),
                                                                 num(t.get("rate")), turns(t.get("turns")))
    if v == "MARRY":
        mine = t.get("son_of") and t.get("son_of") != to
        return "A {}: {} con dote de {}".format(to, "pides a su hija para tu hijo" if mine else "ofreces a tu hija para su hijo", pesos(t.get("dowry")))
    if v == "BUY":
        return "A {}: ofreces comprarle {} de {} a {}".format(to, num(t.get("qty")), good(t.get("good")), pesos(t.get("price")))
    return "Carta a {}".format(to) if to else "Carta"


def _key(order: Dict[str, Any]) -> str:
    return "{}:{}".format(order.get("verb"), json.dumps({k: v for k, v in order.items() if k in ("good", "where", "house", "obra", "n")}, sort_keys=True))


def said(order: Dict[str, Any], help_lines: Optional[List[str]]) -> str:
    """An order sent, in the cards' words: "Precio de la ropa · -10 %", "Hacer un regalo · 40 pesos · a Minas del Chocó"."""
    return told(order, help_lines)["words"] or str(order.get("verb"))


def told(order: Dict[str, Any], help_lines: Optional[List[str]], rooms: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """An order sent, for the seat's follow-up (docs/view/SEAT_STORY_PLAN.md, T3): its words as `said` gives them, its
    verb, and the sheet it was given on (`tab`, `sub`), so that sheet can say next turn what came of it. An order no
    card stands for (a letter's answer) has no words here and no sheet."""
    v = order.get("verb")
    out = {"words": "", "verb": str(v or ""), "tab": "", "sub": ""}
    if not v:
        return out
    deck = cards(help_lines, [], rooms)
    look = dict(order, verb="AYE") if v == "NAY" else order              # a motion's no is on its AYE card
    c = next((c for c in deck if c["id"] == _key(look)), None) or next((c for c in deck if c["verb"] == look["verb"]), None)
    if c is None:
        return out
    out.update(tab=c["tab"], sub=c["sub"], words=_words(order, c))
    return out


def _words(order: Dict[str, Any], c: Dict[str, Any]) -> str:
    out = [c["title"]]
    f, ch = c["field"], c["choose"]
    if f:
        val = order
        for k in f["path"]:
            val = (val or {}).get(k) if isinstance(val, dict) else None
        if val is not None:
            out.append("{} {}".format(num(val), f["after"]))
    if ch:
        val = order
        for k in ch["path"]:
            val = (val or {}).get(k) if isinstance(val, dict) else None
        lab = next((o["label"] for o in ch["options"] if o["value"] == val), val)
        if lab and ch["path"] != ["verb"]:
            out.append((ch["label"] + " " if ch["label"] else "") + str(lab))
        elif ch["path"] == ["verb"]:
            out.append(lab)
    if order.get("max_price") is not None and order.get("max_price") != c["order"].get("max_price"):
        out.append("hasta {} pesos".format(num(order["max_price"])))     # the input's ceiling, when the person moved it
    return " · ".join(out)


def cards(help_lines: Optional[List[str]], others: List[str], rooms: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """The orders open to the house, each as a card; AYE and NAY on one motion make one card. rooms: the works the
    house holds, for the card's place on the seat's screen (place)."""
    out: List[Dict[str, Any]] = []
    for line in help_lines or []:
        t = line.strip()
        if not t.startswith("{"):
            continue
        try:
            order, end = json.JSONDecoder().raw_decode(t)
        except ValueError:
            continue
        if not isinstance(order, dict) or not order.get("verb") or order["verb"] == "HOLD":
            continue
        if order["verb"] == "NAY" and any(c["verb"] == "AYE" and c["order"].get("n") == order.get("n") for c in out):
            continue
        out.append(card(order, t[end:].strip(), others))
    rank = {k: i for i, (k, _) in enumerate(GROUPS)}
    names = dict(GROUPS)
    for i, c in enumerate(out):
        c["id"] = _key(c["order"])
        c["_i"] = i
        c["group_name"] = names.get(c["group"], c["group"])
    out.sort(key=lambda c: (rank.get(c["group"], 99), c["_i"]))
    for c in out:
        del c["_i"]
    return place(out, rooms)
