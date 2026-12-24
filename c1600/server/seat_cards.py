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

GROUPS = [("taller", "Tu negocio"), ("dinero", "Dinero y deudas"), ("tratos", "Gremio, abastos y obras públicas"),
          ("cabildo", "Cabildo y Gobernador"), ("favor", "Favores y honra"), ("sombra", "En la sombra")]

# The seat's screen (docs/view/SEAT_UI_PLAN.md, ruling V21): four tabs at the foot of the city, each with its sub-tabs.
# CASA also gets one sub-tab for each works the house holds ("obra:<its name>"), put after Resumen by the page.
TABS = [("persona", "PERSONA", [("familia", "La familia"), ("relaciones", "Relaciones"), ("libros", "Los libros")]),
        ("casa", "CASA", [("resumen", "Resumen"), ("ordenes", "Órdenes dadas"), ("fundar", "Fundar y remates"),
                          ("dinero", "Dinero"), ("sombra", "En la sombra")]),
        ("gremio", "GREMIO", [("mio", "Tus gremios"), ("ciudad", "Los gremios de la ciudad")]),
        ("cabildo", "CABILDO", [("cabildo", "El Cabildo"), ("gobernador", "El Gobernador"), ("abastos", "Abastos y obras públicas"),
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


def el(g: str) -> str:
    """'ropa' -> 'la ropa', 'algodón crudo' -> 'el algodón crudo', 'cigarros' -> 'los cigarros'; a negocio's name the same way."""
    if not g:
        return ""
    d = de(g)
    return "el " + g if d.startswith("del ") else d[3:]


def en(g: str) -> str:
    return "en " + el(g)


def un(g: str) -> str:
    return ("una " if el(g).startswith("la ") else "un ") + g


def sentence(s: str) -> str:
    """A line with its capital and its full stop (docs/view/SEAT_WORDS.md, rule 6)."""
    s = str(s or "").strip()
    return s if not s else s[0].upper() + s[1:] + ("" if s[-1] in ".!?…»:" else ".")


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
          (r"\bLOAN ", "un préstamo de "), (r"\bBORROW ", "tomar prestados "), (r"\bINTEL sobre ", "una noticia sobre "),
          (r"\bal (\d+(?:[.,]\d+)?) ?% por vuelta", r"con réditos del \1 % por vuelta")]


def terms_es(s: Any) -> str:
    """An offer's terms as the messages write them for the model ("GREMIO clothing postura 32", "BORROW 200 pesos al
    5% por vuelta, a 8 vueltas"), for a person: "un gremio de ropa con precio mínimo de 32 pesos".  The terms may stand
    inside a longer line ("aceptó la oferta (GREMIO clothing postura 32)")."""
    s = str(s or "")
    for pat, to in _TERMS:
        s = re.sub(pat, to, s)
    return es_text(s)


def _q(x: str) -> str:
    """'40.0' -> '40', '13.40' -> '13,4': a quantity as the screen writes it."""
    return num(str(x).replace(",", "."))


# The orders layer's results and refusals, written in the third person for the model ("contrata brazos en la sastrería:
# 33 → 40 (la casa entera: 33 → 40)"), as one sentence for a person (docs/view/SEAT_WORDS.md, rule 2).  The commonest
# have a pattern; any other line has its third person turned, its identifiers and brackets taken out and the
# glossary's words put in, and is shown so.  Nothing here decides anything: the verdict is the gate's own.
_N = r"(\d+(?:[.,]\d+)?)"
_PERSON = [
    (r"^(sube|baja) (.+?): {n} → {n}(?: pesos| PoE)?(?P<w> \[.*\])?$", lambda m: "{} pasa de {} a {} pesos".format(el(m[2]), _p(m[3]), _p(m[4]))),
    (r"^liquida (.+?): {n} → {n}(?: pesos| PoE)?(?P<w> \[.*\])?$", lambda m: "{} sale a {} pesos hasta vaciar el almacén".format(el(m[1]), _p(m[3]))),
    (r"^(repara|reconstruye) su (.+?) (?:dañad\w+|en ruinas|arrasad\w+) en (.+?): unos {n} pesos a precios de hoy, (\d+) vueltas? \(.*?\)"
     r"(?:; pero de (.+?) otras obras abiertas piden {n} y en la ciudad hay {n}: .*)?$",
     lambda m: "empieza la {} {}, en {}: unos {} pesos y, si hay materiales, {}{}".format(
         "reparación" if m[1] == "repara" else "reconstrucción", de(m[2]), m[3], _q(m[4]), turns(m[5]),
         ". Falta {} en la ciudad (otras obras necesitan {} y hay {}): puede tardar más".format(m[6], _q(m[7]), _q(m[8])) if m[6] else "")),
    (r"^su (.+?): con la obra abierta no se da en prenda$", lambda m: "el convento no presta sobre un edificio en obra. Tómalo cuando acabe la obra"),
    (r"^toma {n} pesos a censo sobre su (.+?): {n} de réditos por vuelta \(([\d.,]+ ?%) al año\), sin plazo$",
     lambda m: "tomas {} pesos a censo sobre {}: pagas {} de réditos por vuelta ({} al año) hasta que lo redimas".format(_q(m[1]), el(m[2]), _q(m[3]), m[4].replace("%", " %").replace("  ", " "))),
    (r"^redime el censo de su (.+?): paga {n} pesos y la libra$", lambda m: "redimes el censo sobre {}: pagas {} pesos y el edificio queda libre".format(el(m[1]), _q(m[2]))),
    (r"^puja {n} pesos por el lienzo (\d+) de la muralla \(techo {n}; (.+?); se remata al cerrar la vuelta (\d+)\)$",
     lambda m: "pujas {} pesos por el lienzo {} de la muralla (tope de la puja: {}). Se remata al cerrar la vuelta {}".format(_q(m[1]), m[2], _q(m[3]), m[5])),
    (r"^puja {n} por el abasto de (.+?) \(postura máxima {n}; (.+?); se remata la vuelta (\d+); deberá dar unas {n} por vuelta\)$",
     lambda m: "pujas {} pesos por el abasto {} (tope de la puja: {}). Se remata en la vuelta {}; si lo ganas, entregas unas {} piezas por vuelta".format(
         _p(m[1]), de(m[2]), _p(m[3]), m[5], _q(m[6]))),
    (r"^puja {n} por (.+?) en el remate (.+?) \(cierra en la vuelta (\d+)\)(.*)$",
     lambda m: "pujas {} pesos por {} en el remate. Se cierra en la vuelta {}".format(_q(m[1]), m[2], m[4])),
    (r"^(contrata|despide) brazos en (.+?): (\d+) → (\d+) \(la casa entera: \d+ → \d+\)$",
     lambda m: "{} pasa de {} a {} brazos".format(m[2], m[3], m[4])),
    (r"^no hay margen para contratar brazos$", lambda m: "no cabe ni uno más: el edificio tiene todos los brazos que admite"),
    (r"^no hay margen para despedir brazos$", lambda m: "no queda a quién despedir"),
    (r"^(.+?): sus (\d+) brazos pueden hacer {n} y el insumo \((.+?)\) alcanza para {n}; primero insumo, después brazos$",
     lambda m: "{} alcanza para {} piezas y tus {} brazos pueden hacer {}. Compra más {} antes de tomar brazos".format(el(m[4]), _q(m[5]), m[2], _q(m[3]), m[4])),
    (r"^(.+?): un lote pide {n} (.+?) y hay {n}; primero insumo, después brazos$",
     lambda m: "una tanda gasta {} de {} y hay {}. Compra más antes de tomar brazos".format(_q(m[2]), m[3], _q(m[4]))),
    (r"^(.+?): en las últimas (\d+) vueltas sus brazos hicieron {n} de las {n} piezas que podían; primero insumo, después brazos$",
     lambda m: "en las últimas {} vueltas tus brazos hicieron {} de las {} piezas que podían. Dales con qué trabajar antes de tomar más".format(m[2], _q(m[3]), _q(m[4]))),
    (r"^(.+?): hay {n} de (.+?) sin vender y la casa vende {n} por vuelta; primero vender, después brazos$",
     lambda m: "hay {} de {} sin vender y vendes {} por vuelta. Vende antes de tomar más brazos".format(_q(m[2]), m[3], _q(m[4]))),
    (r"^manda tener siempre {n} de (.+?) en almacén \(hay {n}\)(?:, pagando hasta {n})?(?P<w> \[.*\])?$",
     lambda m: "tu casa comprará {} hasta tener {} en almacén (ahora hay {}){}".format(m[2], _q(m[1]), _q(m[3]), ", sin pagar más de {} pesos la pieza".format(m[4]) if m[4] else "")),
    (r"^desembarcaría {n} (.+?) sin registro por {n} \(por la aduana costaría {n}\)$",
     lambda m: "entrarán {} de {} sin registro por {} pesos; por la aduana costarían {}".format(_q(m[1]), m[2], _q(m[3]), _q(m[4]))),
    (r"^desembarca {n} (.+?) sin registro por {n} pesos \(por la aduana: {n}\)$",
     lambda m: "entraron {} de {} sin registro por {} pesos; por la aduana habrían costado {}".format(_q(m[1]), m[2], _q(m[3]), _q(m[4]))),
    (r"^desembarca {n} (.+?) sin registro y los oficiales lo sorprenden: decomiso y multa$",
     lambda m: "los oficiales sorprendieron el desembarco de {} de {}: decomisan la carga y pagas multa".format(_q(m[1]), m[2])),
    (r"^regala {n} pesos a (.+)$", lambda m: "regalas {} pesos a {}".format(_q(m[1]), m[2])),
    (r"^escribe a (.+?)(?:;.*)?$", lambda m: "tu carta va a {}".format(m[1])),
    (r"^manda averiguar los libros de (.+?) \({n} pesos\)$", lambda m: "mandas averiguar las cuentas de {} por {} pesos".format(m[1], _q(m[2]))),
    (r"^ofrec(?:e|ería) a (.+?)(?: \(#\d+\))?: (.+?)(?:;.*)?$", lambda m: "{} recibe tu oferta: {}".format(m[1], m[2])),
    (r"^aceptaría #\d+: (.+)$", lambda m: "aceptas la oferta: {}".format(m[1])),
    (r"^rechazaría #\d+$", lambda m: "rechazas la oferta"),
    (r"^acepta la oferta de (.+?): (.+)$", lambda m: "aceptas la oferta de {}: {}".format(m[1], m[2])),
    (r"^rechaza la oferta de (.+?) \((.+)\)$", lambda m: "rechazas la oferta de {} ({})".format(m[1], m[2])),
    (r"^se presenta a la elección del Cabildo \(vuelta (\d+)\)(.*)$", lambda m: "tu casa se presenta a la elección del Cabildo de la vuelta {}".format(m[1])),
    (r"^retira su candidatura al Cabildo$", lambda m: "retiras tu candidatura al Cabildo"),
    (r"^vota por (.+?) para el Cabildo$", lambda m: "votas a {} para regidor".format(m[1])),
    (r"^vota (sí|no) a la moción #\d+ \((.+)\)$", lambda m: "votas {} la moción: {}".format("a favor de" if m[1] == "sí" else "en contra de", m[2])),
    (r"^denuncia a (.+?) ante el Gobernador por contrabando$", lambda m: "denuncias a {} ante el Gobernador por contrabando".format(m[1])),
    (r"^reclama ante el Gobernador los {n} que le debe (.+)$", lambda m: "reclamas ante el Gobernador los {} pesos que te debe {}".format(_q(m[1]), m[2])),
    (r"^perdona a (.+?) los {n} que le debía$", lambda m: "perdonas a {} los {} pesos que te debía".format(m[1], _q(m[2]))),
    (r"^manda hacer probanza de limpieza \({n} pesos(?:, y {n} a los testigos)?\)$",
     lambda m: "pides la probanza de limpieza por {} pesos{}".format(_q(m[1]), ", y das {} a los testigos".format(_q(m[2])) if m[2] else "")),
    (r"^mantiene sus órdenes$", lambda m: "la casa sigue con sus órdenes"),
]
_PERSON = [(re.compile(p.replace("{n}", _N)), f) for p, f in _PERSON]
_TURNED = [(r" ?\(#\d+\)", ""), (r"\bla postura\b", "el precio mínimo"), (r"\bel techo\b", "el tope"), (r"\bun taller\b", "un negocio"), (r" #(\d+)", r" \1"), (r"\bsus (?=(?:\d+ )?(?:brazos|órdenes|talleres|edificios|obras))", "tus "), (r"\bsu (?=taller|sastrer|edificio|obra|propuesta|candidatura|probanza|caja|almac|molino|hacienda|mina|telar)", "tu "),
           (r"\binsumo\b", "materia prima"), (r"\bcontrata(r?)\b", r"toma\1"), (r"\bpostura\b", "precio mínimo"), (r"\bfabrica\b", "hace"),
           (r"\bel mercado\b", "la plaza"), (r"\bun lote\b", "una tanda"), (r"\busted\b", "ti"), (r"\bsólo\b", "solo"), (r"\bpagando hasta\b", "con tope de")]


def person(message: Any) -> str:
    """An engine's result or refusal as a sentence for a person, with its capital and full stop; "" for none."""
    s = terms_es(str(message or "").replace(" PoE", " pesos")).strip()
    if not s:
        return ""
    warn = ""
    w = re.search(r" \[(?:AVISO: )?(.*)\]$", s)
    if w:                                                    # the gate's warning, after the sentence
        warn = " " + sentence("Aviso: " + _turn(w[1]))
    for pat, f in _PERSON:
        m = pat.match(s)
        if m:
            return sentence(f(m)) + warn
    return sentence(_turn(s[:w.start()] if w else s)) + warn


# The verb a result opens with, from the third person the engine writes to the second the screen speaks in.
_VERBS = {"toma", "repara", "reconstruye", "funda", "pide", "regala", "redime", "paga", "puja", "propone", "entra", "sale", "deja", "retira",
          "eleva", "soborna", "inspecciona", "denuncia", "perdona", "reclama", "vota", "apoya", "acepta", "rechaza", "ofrece", "manda",
          "liquida", "sube", "baja", "escribe", "vende", "compra", "presta", "desembarca", "despide", "rompe", "nombra"}


def _turn(s: str) -> str:
    for pat, to in _TURNED:
        s = re.sub(pat, to, s)
    first, _, rest = s.partition(" ")
    if first in _VERBS:
        s = first + "s" + (" " + rest if rest else "")
    return s


def _p(x: str) -> str:
    """'27.0' -> '27,00': the price of one piece, with its two decimals."""
    try:
        return "{:.2f}".format(float(str(x).replace(",", "."))).replace(".", ",")
    except ValueError:
        return str(x)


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
        m = good(mat) if mat in GOOD_ES else MATERIAL.get(mat, mat.replace("_", " "))
        out.append("Falta {} en la ciudad: otras obras necesitan {} y hay {}. La obra puede tardar más.".format(m, want, have))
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
        c.update(group="taller", title="Cambiar el precio " + de(g),
                 what="Sube o baja tu precio de venta {}.".format(de(g)))
        m = _m(r"now ([\d.]+); pct -(\d+) to \+(\d+); allowed ([\d.]+) to ([\d.]+)", note)
        field("pct", "Cambiar", "%", step=5)
        if m:
            c["field"].update(min=-int(m[2]), max=int(m[3]))
            c["facts"] = ["Ahora vendes a {} pesos.".format(num(m[1])), "La ciudad admite de {} a {} pesos.".format(num(m[4]), num(m[5])),
                          "No más de un {} % de cambio por vuelta.".format(m[3])]
            c["field"]["say"] = "pct"
            c["preview"] = {"kind": "pct", "base": float(m[1]), "say": "quedaría en {} pesos"}
            c["bounds"] = [float(m[4]), float(m[5])]             # what the city admits, for the price slider's ends
        else:
            miss()
    elif v == "DUMP":
        c.update(group="taller", title="Liquidar " + el(g), what="Vendes ya lo que tienes en almacén, por debajo del precio de la plaza.")
        m = _m(r"asks (\d+)% of the market price", note)
        c["facts"] = ["Sale al {} % del precio de la plaza.".format(m[1])] if m else []
        c["dump_pct"] = int(m[1]) if m else None
        c["read"] = bool(m)
    elif v == "HIRE":
        c.update(group="taller", title="Tomar brazos " + en(where), what="Más brazos hacen más piezas y cobran más jornales.")
        m = _m(r"(\d+) of (\d+) hands; at most (\d+) per order", note)
        field("n", "Tomar", "brazos", 1)
        if m:
            c["field"]["max"] = int(m[3])
            c["facts"] = ["Ahora tiene {} brazos de {}.".format(m[1], m[2]), "No más de {} por orden.".format(m[3])]
        else:
            miss()
    elif v == "FIRE":
        c.update(group="taller", title="Despedir brazos " + en(where), what="Menos brazos cobran menos jornales y hacen menos piezas.")
        field("n", "Despedir", "brazos", 1)
        c["read"] = "any of your buildings" in note
    elif v == "STOCK":
        c.update(group="taller", title="Comprar " + g, what="Tu casa compra en la plaza lo que falte para tener siempre esta cantidad en almacén.")
        field("level", "Tener siempre", "de " + g + " en almacén", 0)
        c["field"]["say"] = "tener {}"
        m = _m(r"now ([\d.]+)", note)
        c["facts"] = (["Ahora hay {} en almacén.".format(num(m[1]))] if m else []) + (
            ["Tope: {} pesos la pieza.".format(num(o["max_price"]))] if o.get("max_price") is not None else [])
        c["read"] = bool(m)
    elif v == "REPAIR":
        c.update(group="taller", title="Reparar " + el(where), what="El edificio vuelve a estar en buen estado.")
        m = _m(r"to sound ~(\d+)/(\d+)t", note)
        c["facts"] = ["Cuesta unos {} pesos y tarda {} si hay materiales.".format(m[1], turns(m[2]))] if m else []
        c["risk"] = _short(note)
        c["read"] = bool(m)
    elif v == "REBUILD":
        c.update(group="taller", title="Reconstruir " + el(where), what="Levantas de nuevo el edificio, en el material que elijas.")
        opts = []
        for part in note.split("; "):
            m = _m(r"^(\w+) ~(\d+)/(\d+)t", part.strip())
            if m:
                opts.append({"value": m[1], "label": "en {} · unos {} pesos, {}".format(MATERIAL.get(m[1], m[1]), m[2], turns(m[3]))})
        if opts:
            choose(["material"], "", opts, o.get("material"))
        else:
            miss()
        c["risk"] = _short(note)
    elif v == "FOUND":
        c.update(group="taller", title="Fundar " + un(where))
        m = _m(r"new (\w+), makes ([\w ]+) \(([\d.]+)x base\): licence (\d+) \+ work ~(\d+)/(\d+)t", note)
        if m:
            c["what"] = "Un negocio nuevo: {} que hace {}.".format(KIND.get(m[1], m[1]), good(m[2].replace(" ", "_")))
            c["makes"] = m[2].replace(" ", "_")                     # the good it would make, for the plaza's price on the card
            c["facts"] = ["La licencia cuesta {} pesos.".format(m[4]), "La obra, unos {} pesos y {}.".format(m[5], turns(m[6])),
                          sentence("{} se paga hoy a {} veces su precio habitual".format(el(good(m[2].replace(" ", "_"))), num(m[3])))]
        else:
            miss()
    elif v == "OVERCHARGE":
        c.update(group="sombra", title="Vender {} por encima de la tasa".format(g), what="Vendes {} a más de lo que permite la tasa del Cabildo.".format(g))
        m = _m(r"over the cap (\d+) turns \(([^)]*)\); sold last, fined ([\d.]+)x", note)
        if m:
            c["facts"] = ["Durante {}.".format(turns(m[1])), sentence("Tasa: " + es_text(m[2]))]
            c["risk"] = ["Tu género se vende el último. Si te descubren, la multa es de {} veces.".format(num(m[3]))]
        else:
            miss()
    elif v == "CENSO":
        c.update(group="dinero", title="Tomar un censo sobre " + el(where))
        m = _m(r"borrows from (?:the )?(.+?) on your .+?: up to (\d+), ([\d.]+)% a year \(([\d.]+) a turn\), no due date; (\d+) turns unpaid", note)
        field("amount", "Tomar", "pesos", 1)
        if m:
            c["what"] = "El {} te presta con el edificio en prenda. No vence: pagas réditos cada vuelta hasta que lo redimas.".format(m[1])
            c["field"]["max"] = int(m[2])
            c["facts"] = ["Máximo: {} pesos.".format(m[2]), "Réditos: {} pesos por vuelta ({} % al año).".format(num(m[4]), num(m[3]))]
            c["risk"] = ["Si dejas {} sin pagar, te embargan el edificio y lo venden.".format(turns(m[5]))]
        else:
            miss()
    elif v == "REDIMIR":
        c.update(group="dinero", title="Redimir el censo sobre " + el(where), what="Pagas el censo entero y el edificio queda libre.")
        m = _m(r"(\d+) pesos, ([\d.]+) a turn.*; (\d+) redeems it", note)
        c["facts"] = ["Debes {} pesos y pagas {} de réditos por vuelta.".format(m[1], num(m[2])), "Con {} pesos queda redimido.".format(m[3])] if m else []
        c["read"] = bool(m)
    elif v == "REPAY":
        c.update(group="dinero", title="Pagar a " + str(o.get("house")), what="Le devuelves lo que le debes.")
        field("amount", "Pagar", "pesos", 1)
        m = _m(r"you owe (\d+)", note)
        if m:
            c["field"]["max"] = int(m[1])
            c["facts"] = ["Le debes {} pesos.".format(m[1])]
        else:
            miss()
    elif v == "DEMAND":
        c.update(group="dinero", title="Reclamar la deuda de " + str(o.get("house")),
                 what="Su deuda contigo está vencida: pides al Gobernador que la embargue para pagarte. El Gobernador puede no hacerlo.")
        c["read"] = "overdue" in note
    elif v == "FORGIVE":
        c.update(group="dinero", title="Perdonar la deuda de " + str(o.get("house")), what="Borras lo que te debe.")
        c["read"] = "writes off" in note
    elif v == "GIFT":
        c.update(group="favor", title="Hacer un regalo", what="Un regalo en privado gana favor.")
        field("amount", "Regalar", "pesos", 1)
        choose(["house"], "a", [GOVERNOR] + [h for h in others if h != GOVERNOR], o.get("house"))
        m = _m(r"at most (\d+)", note)
        if m:
            c["field"]["max"] = int(m[1])
            c["facts"] = ["No más de {} pesos.".format(m[1]), "Nadie más lo sabe."]
        else:
            miss()
    elif v == "PROBANZA":
        c.update(group="favor", title="Pedir la probanza de limpieza")
        field("amount", "Dar a los testigos", "pesos", 0)
        m = _m(r"proof of limpieza, ([\d.]+) pesos, read in (\d+) turns; .*\((\d+)\+ buys a clean proof\)", note)
        if m:
            c["what"] = "Un escribano levanta la probanza de limpieza de sangre de tu casa: cuesta {} pesos y se falla en {}.".format(num(m[1]), turns(m[2]))
            c["facts"] = ["Con {} pesos o más a los testigos, sale limpia.".format(m[3])]
            c["risk"] = ["Comprar a los testigos puede descubrirse."]
        else:
            miss()
    elif v == "GREMIO":
        new = "moves a new floor" in note
        c.update(group="tratos", title=("Cambiar el precio mínimo del gremio " if new else "Proponer un gremio ") + de(g),
                 what="Quien entre en el gremio no vende {} por debajo de este precio.".format(g))
        field("floor", "Precio mínimo", "pesos", 0, step=0.5)
        c["read"] = new or "proposes a guild" in note
    elif v == "JOIN":
        c.update(group="tratos", title="Entrar en el gremio " + de(g), what="Entras en el gremio y aceptas su precio mínimo.")
    elif v == "LEAVE":
        c.update(group="tratos", title="Salir del gremio " + de(g), what="Vuelves a vender al precio que quieras.")
    elif v == "BID":
        obra = str(o.get("obra") or "")
        field("price", "Tu puja", "pesos", 0, step=0.05 if not obra.startswith(("muralla", "remate")) else 1)
        c["group"] = "tratos"
        if obra == "muralla":
            m = _m(r"wall stretch (\d+): ceiling (\d+), your cost ~(\d+) \((\d+) piedra, (\d+) cal, labour\); (lowest bid (\d+)|no bid yet); closes turn (\d+)", note)
            c["title"] = "Pujar por un lienzo de la muralla"
            if m:
                c["what"] = "Construyes el lienzo {} de la muralla por lo que pujes. Gana la puja más baja.".format(m[1])
                c["field"]["max"] = int(m[2])
                c["facts"] = ["Tope de la puja: {} pesos.".format(m[2]), "Te costaría unos {} pesos ({} de piedra, {} de cal y jornales).".format(m[3], m[4], m[5]),
                              "Puja más baja: {} pesos.".format(m[7]) if m[7] else "Aún nadie ha pujado.", "Se cierra en la vuelta {}.".format(m[8]), "Se paga a plazos."]
            else:
                miss()
        elif obra.startswith("remate"):
            m = _m(r"remate of the (.+?) that was (.+?)'s \((\w+), (\w+)\): floor (\d+)(?:, best bid (\d+))?(?:, yours (\d+))?; highest bid wins, turn (\d+)", note)
            c["title"] = "Pujar en el remate del convento"
            field("price", "Ofrecer", "pesos", 0)
            if m:
                c["title"] = "Pujar en el remate: {} de {}".format(m[1], m[2])
                c["what"] = "El convento vende el edificio embargado. Gana la puja más alta."
                c["facts"] = ["Edificio de {}, {}.".format(MATERIAL.get(m[3], m[3]), {"sound": "en buen estado", "damaged": "dañado", "razed": "en ruinas"}.get(m[4], m[4])),
                              "Mínimo: {} pesos.".format(m[5])] + (["Mejor puja: {} pesos.".format(m[6])] if m[6] else []) + (
                              ["La tuya: {} pesos.".format(m[7])] if m[7] else []) + ["Se cierra en la vuelta {}.".format(m[8])]
            else:
                miss()
        else:
            m = _m(r"abasto of (\w+), (\d+) turns: .*?your bid( \(([\d.]+)x in the dry season\))?; owe ~(\d+) a turn or a fine; bids ([\d.]+)-([\d.]+), (lowest ([\d.]+)( \(yours\))?|no bid yet); closes turn (\d+)", note)
            ga = good(obra)
            c["title"] = "Pujar por el abasto " + de(ga)
            field("price", "Vender a no más de", "pesos la pieza", 0, step=0.05)
            if m:
                c["what"] = "Durante {} tu {} se vende antes que nada en la plaza, a no más de lo que pujes. Gana la puja más baja.".format(turns(m[2]), ga)
                c["field"].update(min=float(m[6]), max=float(m[7]))
                c["facts"] = ["Se admiten pujas de {} a {} pesos.".format(num(m[6]), num(m[7])),
                              ("Puja más baja: {} pesos{}.".format(num(m[9]), " (la tuya)" if m[10] else "") if m[9] else "Aún nadie ha pujado."),
                              "Se cierra en la vuelta {}.".format(m[11])] + (["En la estación seca vale {} veces.".format(num(m[4]))] if m[4] else [])
                c["risk"] = ["Te obliga a entregar unas {} piezas por vuelta; si no, pagas multa.".format(m[5])]
            else:
                miss()
    elif v == "SMUGGLE":
        c.update(group="sombra", title="Entrar {} de contrabando".format(g), what="Entras {} sin registro, al precio de fuera y sin pagar aduana.".format(g))
        field("n", "Entrar", "piezas", 1)
        m = _m(r"(\d+)% caught", note)
        c["risk"] = ["De cada 100 veces, {} te descubren: pierdes la carga y pagas multa.".format(m[1])] if m else []
        try:                                             # what a denunciation costs afterwards: the rule's own figures
            from c1600.systems import politics as _p
            c["risk"].append("Durante {} cualquier casa puede denunciarte: el Gobernador decomisa de tu almacén hasta lo que entraste y te multa con {} lo que pagaste.".format(
                turns(int(_p._cfg("SMUGGLE_MEMORY"))), "{} veces".format(num(_p._cfg("SMUGGLE_FINE_MULT"))) if float(_p._cfg("SMUGGLE_FINE_MULT")) != 1 else "otro tanto de"))
        except Exception:
            pass
        c["read"] = bool(m)
    elif v == "DENOUNCE":
        c.update(group="sombra", title="Denunciar a una casa", what="La acusas de contrabando ante el Gobernador.")
        choose(["house"], "a", [h for h in others if h != GOVERNOR])
        m = _m(r"if false you pay (\d+)", note)
        c["risk"] = ["Si la pesquisa no halla nada, pagas {} pesos.".format(m[1])] if m else []
        c["read"] = bool(m)
    elif v == "BRIBE":
        c.update(group="sombra", what="Le ofreces pesos para que el acta no siga adelante.")
        field("amount", "Ofrecerle", "pesos", 1)
        m = _m(r"acta #(\d+) by fiel (.+?): fine (\d+) due turn (\d+)", note)
        if m:
            c["title"] = "Sobornar al fiel ({})".format(m[2])
            c["facts"] = ["Acta {}: multa de {}.".format(m[1], pesos(m[3])), "Vence en la vuelta {}.".format(m[4])]
        else:
            c["title"] = "Sobornar al fiel"
            miss()
    elif v == "INSPECT":
        c.update(group="cabildo", title="Inspeccionar una casa",
                 what="Como Fiel Ejecutor, la vuelta que viene registras una casa que vende género con tasa.")
        m = _m(r"over the cap fined ([\d.]+)x, Honra to you\. Sold this turn: (.+)$", note)
        if m:
            sold = [s.rsplit(" ", 1) for s in m[2].split(", ")]
            choose(["house"], "a", [{"value": h, "label": "{} (vendió {})".format(h, q)} for h, q in sold], o.get("house"))
            c["facts"] = ["Si vende por encima de la tasa, la multa es de {} veces y tú ganas honra.".format(num(m[1]))]
        else:
            miss()
    elif v == "STAND":
        c.update(group="cabildo", title="Presentarse a regidor", what="Tu casa se presenta a regidor del Cabildo y sigue de candidata en cada elección hasta que la retires.")
        m = _m(r"election turn (\d+)", note)
        c["facts"] = (["Elección en la vuelta {}.".format(m[1])] if m else []) + (
            ["La cabeza de tu casa quiere un oficio: sin presentarse no hay asiento."] if "wants an office" in note else [])
        d = _m(r"a seat may move a price cap(?: on what you buy: (.+))?$", note)
        if d:
            dear = ["{} (en la plaza, a {}; precio habitual, {})".format(good(a), num(b), num(u)) for a, b, u in re.findall(r"(\w+) \(plaza ([\d.]+), usual ([\d.]+)\)", d[1] or "")]
            c["facts"].append("Con asiento podrás proponer tasas" + (" sobre lo que compras: " + ", ".join(dear) if dear else "") + ".")
        c["read"] = bool(m)
    elif v == "WITHDRAW":
        c.update(group="cabildo", title="Retirar la candidatura", what="Dejas de presentarte al Cabildo, en esta elección y en las siguientes.")
    elif v == "VOTE":
        c.update(group="cabildo", title="Votar a un regidor", what="Das tu voto en la elección del Cabildo.")
        m = _m(r"candidates: (.+)$", note)
        if m:
            cands = m[1].split(", ")
            pick = o.get("house") if o.get("house") in cands else None
            choose(["house"], "a", cands, pick)
            if "you stand" in note:
                c["facts"] = ["Te presentas: el voto por tu propia casa cuenta."]
        else:
            miss()
    elif v in ("AYE", "NAY"):
        c.update(group="cabildo")
        m = _m(r"motion #(\d+) by (.+?): (.+)$", note)
        if m:
            c["title"] = "Votar la moción de {}".format(m[2])
            c["what"] = sentence(es_text(m[3]))
        else:
            c["title"] = "Votar la moción {}".format(o.get("n"))
            c["read"] = v == "NAY"      # the NAY line carries no note: it is merged into its AYE card
        choose(["verb"], "", [{"value": "AYE", "label": "a favor"}, {"value": "NAY", "label": "en contra"}], v)
    elif v == "TASA":
        c.update(group="cabildo", title="Proponer una tasa para " + el(g))
        field("amount", "Tasa", "pesos la pieza", 0, step=0.1)
        m = _m(r"price cap for (\d+) turns .*\(\w+ sells at ([\d.]+) in the plaza; a cap between ([\d.]+) and ([\d.]+)\)", note)
        if m:
            c["what"] = "Propones al Cabildo una tasa, un precio máximo, para {} durante {}.".format(el(g), turns(m[1]))
            c["field"].update(min=float(m[3]), max=float(m[4]))
            c["facts"] = ["En la plaza, a {} pesos.".format(num(m[2])), "La tasa puede ir de {} a {} pesos.".format(num(m[3]), num(m[4]))]
        else:
            miss()
    elif v == "BREAK":
        c.update(group="cabildo", title="Proponer que se rompa un gremio", what="Propones al Cabildo deshacer un gremio y su precio mínimo.")
        m = _m(r"break a guild: (.+)$", note)
        if m:
            choose(["good"], "el de", [{"value": x, "label": good(x)} for x in m[1].split(", ")], o.get("good"))
        else:
            miss()
    elif v == "NOMINATE":
        c.update(group="cabildo", title="Proponer licencia para una casa", what="Propones que el Cabildo dé licencia de comercio a una casa.")
        choose(["house"], "a", [h for h in others if h != GOVERNOR])
    elif v in ("PETITION", "RESOLVE"):
        p = o.get("petition") or {}
        if p.get("verb") == "TAX":
            field("rate", "Alcabala al", "%", 0, step=0.5, path=["petition", "rate"])
        if v == "PETITION":
            c.update(group="cabildo", title="Pedir al Gobernador otra alcabala",
                     what="Le pides que fije la alcabala, el impuesto sobre cada venta, en esta cifra.")
            c["read"] = "asks the Governor" in note
        else:
            c.update(group="cabildo", title="Proponer que la ciudad pida otra alcabala",
                     what="Propones que el Cabildo pida al Gobernador esta alcabala. Si se aprueba, el Gobernador la atiende antes que la petición de cualquier casa.")
            m = _m(r"alcabala, now ([\d.]+)%", note)
            c["facts"] = ["La alcabala está ahora al {} %.".format(num(m[1]))] if m else []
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


def loan_cost(amount: Any, rate: Any, n: Any) -> str:
    """What a loan between houses costs, never as a bare rate (docs/view/SEAT_WORDS.md, rule 4): ": 10 pesos de réditos
    por vuelta, a devolver en 8 vueltas (unos 280 pesos en total)".  The rate is a per cent of what was lent, charged
    each turn on what is still owed of it (politics.accrue)."""
    try:
        a, r, k = float(amount), float(rate), int(n)
    except (TypeError, ValueError):
        return ""
    return ": {} de réditos por vuelta, a devolver en {} (unos {} en total)".format(pesos(round(a * r / 100.0, 2)), turns(k), pesos(round(a * (1 + r / 100.0 * k))))


def letter_words(m: Dict[str, Any], good_name: str = "") -> str:
    """A letter sent, in a person's words: "A Bodega Castillo: «Hola»", "A Minas del Chocó: pides un préstamo de 200 pesos".
    `m` is the message as the orders layer takes it (kind, to, words, terms, ref)."""
    kind, to, t = str(m.get("kind") or "").upper(), str(m.get("to") or ""), m.get("terms") or {}
    if kind == "SAY":
        return "A {}: «{}»".format(to, str(m.get("words") or "").strip())
    if kind == "SPY":
        return "Mandas averiguar las cuentas de {}".format(to)
    if kind in ("ACCEPT", "REJECT"):
        return "{} una oferta".format("Aceptas" if kind == "ACCEPT" else "Rechazas")
    v = str(t.get("verb") or "").upper()
    if v == "GREMIO":
        return "A {}: le ofreces un gremio de {} con precio mínimo de {}".format(to, good(t.get("good")) or good_name, pesos(t.get("floor")))
    if v in ("LOAN", "BORROW"):
        return "A {}: {} {} prestados{}".format(to, "le ofreces" if v == "LOAN" else "le pides", pesos(t.get("amount")), loan_cost(t.get("amount"), t.get("rate"), t.get("turns")))
    if v == "MARRY":
        mine = t.get("son_of") and t.get("son_of") != to
        return "A {}: {} con dote de {}".format(to, "pides la mano de su hija para tu hijo," if mine else "ofreces la mano de tu hija a su hijo,", pesos(t.get("dowry")))
    if v == "BUY":
        return "A {}: le ofreces comprarle {} de {} a {} la pieza".format(to, num(t.get("qty")), good(t.get("good")), pesos(t.get("price")))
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
        if val is not None and f.get("say") == "pct":
            out.append("{}{} %".format("+" if float(val) > 0 else "−" if float(val) < 0 else "", num(abs(float(val)))))
        elif val is not None and f.get("say"):
            out.append(f["say"].format(num(val)))
        elif val is not None:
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
        out.append("tope {} pesos".format(num(order["max_price"])))     # the input's ceiling, when the person moved it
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
