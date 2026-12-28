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


# The article each good's name takes on screen.  Data, not a guess from the last letter ("la cal", "la carne curada",
# "el agua"); tests/view/test_seat_words.py holds this table to play_server.GOOD_NAMES, so a new good gets its line.
ARTICLE = {
    "raw_cotton": "el", "cloth": "la", "clothing": "la", "sugar_cane": "la", "molasses": "la", "rum": "el",
    "tobacco_leaf": "la", "cured_tobacco": "el", "cigars": "los", "cacao_beans": "los", "cacao_paste": "la", "chocolate": "el",
    "grain": "el", "flour": "la", "bread": "el", "maize": "el", "cassava": "la", "casabe": "el",
    "livestock": "el", "cured_meat": "la", "sausages": "los", "fresh_fish": "el", "salted_fish": "el", "smoked_fish": "el",
    "raw_indigo": "el", "indigo_cake": "el", "indigo_dye": "el", "quinine_bark": "la", "dried_quina": "la", "quina_extract": "el",
    "gold_dust": "el", "gold_bar": "la", "gold_coin": "la", "iron_ore": "el", "iron_ingots": "los", "tools": "las",
    "fine_linen": "el", "wine_cask": "el", "paper_bundle": "la", "water": "el",
    "timber_log": "los", "cut_timber": "la", "clay": "la", "fired_brick": "el", "piedra": "la", "cal": "la", "teja": "la",
}
FEMININE_EL = {"agua"}                          # "el agua", and still "venderla"


def _articles() -> Dict[str, str]:
    """Each name the screen may put an article to, in lower case, with its article: the goods (ARTICLE), the
    buildings' own names with the gender the simulation keeps for them (resources.PLACE_ES, obras.KIND_ES) and the
    building materials."""
    out = {"paja": "la", "madera": "la", "piedra": "la"}
    try:
        from c1600.sim.resources import PLACE_ES
        from c1600.systems import obras
        for name, fem in PLACE_ES.values():
            out[name] = "la" if fem else "el"
        for kind, name in obras.KIND_ES.items():
            out.setdefault(name, "la" if kind in obras.KIND_FEMININE else "el")
    except Exception:                      # the cards still read without the simulation's tables
        pass
    for k, art in ARTICLE.items():
        out[good(k)] = art
    return out


ARTICLES = _articles()


def art(g: str) -> str:
    """The article of a good's or a building's name: "el", "la", "los" or "las".  From ARTICLES; a name the tables do
    not hold (a place's own name) is guessed from its ending."""
    g = str(g or "").strip().lower()
    if g in ARTICLES:
        return ARTICLES[g]
    w = g.split(" ")[0]
    if w.endswith("s"):
        return "las" if w.endswith("as") else "los"
    return "la" if w.endswith(("a", "ción", "dad")) and w not in FEMININE_EL else "el"


def de(g: str) -> str:
    """'ropa' -> 'de la ropa', 'algodón crudo' -> 'del algodón crudo', 'cigarros' -> 'de los cigarros', 'cal' -> 'de la cal'."""
    a = art(g)
    return "del " + g if a == "el" else "de {} {}".format(a, g)


def el(g: str) -> str:
    """'ropa' -> 'la ropa', 'algodón crudo' -> 'el algodón crudo', 'cigarros' -> 'los cigarros'; a negocio's name the same way."""
    return "{} {}".format(art(g), g) if g else ""


def lo(g: str) -> str:
    """The pronoun that stands for the name: 'tela' -> 'la', 'pan' -> 'lo', 'cigarros' -> 'los', 'agua' -> 'la'."""
    a = art(g)
    return "la" if str(g or "").split(" ")[0].lower() in FEMININE_EL else {"el": "lo"}.get(a, a)


def en(g: str) -> str:
    return "en " + el(g)


def un(g: str) -> str:
    return ("una " if lo(g) == "la" else "un ") + g


def units(n: Any, word: str) -> str:
    """A count with its noun in the right number: (1, "piezas") -> "1 pieza", (3, "brazos") -> "3 brazos",
    (1, "pesos la pieza") -> "1 peso la pieza".  Only the first word is turned."""
    first, sep, rest = str(word or "").partition(" ")
    if num(n) == "1" and first.endswith("s") and first not in ("%",):
        first = first[:-1]
    return "{} {}".format(num(n), first + sep + rest).strip()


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


_N = r"(\d+(?:[.,]\d+)?)"
# The Crown's lines of spending, as a petition names them (agent_actions._SPEND_ATTR), with their article.
SPEND_ES = {"garrison": "la guarnición", "guards": "los guardias", "patrols": "las patrullas", "sanitation": "la sanidad",
            "housing": "la vivienda", "escolta": "la escolta real"}


def _ask_es(s: str) -> str:
    """What a petition or a motion asks of the Governor, as the orders layer writes it for the model ("TAX 3%",
    "TARIFF cloth 10%", "SPEND guards 40": agent_actions._matter), in words: "una alcabala del 3 %"."""
    s = re.sub(r"\bTAX auto\b", "que la alcabala vuelva a su regla", s)
    s = re.sub(r"\bTAX {n} ?%".replace("{n}", _N), lambda m: "una alcabala del {} %".format(_q(m[1])), s)
    s = re.sub(r"\bTARIFF (\w+) {n} ?%".replace("{n}", _N), lambda m: "un arancel del {} % sobre {}".format(_q(m[2]), el(good(m[1]))), s)
    s = re.sub(r"\bSPEND (\w+) auto\b", lambda m: "que el gasto en {} vuelva a su regla".format(SPEND_ES.get(m[1], m[1])), s)
    s = re.sub(r"\bSPEND (\w+) {n}".replace("{n}", _N), lambda m: "un gasto de {} por vuelta en {}".format(pesos(_f(m[2])), SPEND_ES.get(m[1], m[1])), s)
    s = re.sub(r"\beleva(ría)? petición al Gobernador: ", "pide al Gobernador: ", s)
    return re.sub(r"\b(al Gobernador): (una alcabala|que la alcabala|un arancel|un gasto|que el gasto)\b", r"\1 \2", s)


# The engine's "postura" is three things on the seat's screen (docs/view/SEAT_WORDS.md): a guild's floor is "el precio
# mínimo del gremio", the most an abasto may be bid at is "el tope de la puja", the least a remate takes is "la puja
# mínima".  One list, with the article and the contraction that go with the new word, for every line that is rewritten.
_FLOOR = [(r"\(remate-\d+, postura (\d+)\)", r"(puja mínima: \1 pesos)"), (r"\b([Dd])e la postura máxima\b", r"\1el tope de la puja"), (r"\b(?:la )?postura máxima\b", "tope de la puja"),
          (r"\bla postura mínima\b", "la puja mínima"), (r"\bnueva postura\b", "nuevo precio mínimo"),
          (r"\bbajo la postura\b", "por debajo del precio mínimo"), (r"\b([Dd])e la postura\b", r"\1el precio mínimo"),
          (r"\b([Aa]) la postura\b", r"\1l precio mínimo"), (r"\bla postura\b", "el precio mínimo"), (r"\bLa postura\b", "El precio mínimo"),
          (r"\buna postura\b", "un precio mínimo"), (r"\bposturas\b", "precios mínimos"), (r"\b([Pp])ostura\b", lambda m: ("P" if m[1] == "P" else "p") + "recio mínimo")]


def floor_es(s: str) -> str:
    for pat, rep in _FLOOR:
        s = re.sub(pat, rep, s)
    return s


def _other_names() -> Dict[str, Dict[str, str]]:
    """The two other tables a good is named from in an engine's line: the brain's (the orders layer's results) and
    the chronicle's.  The seat's own is GOOD_ES; a result may say "cecina" where the card says "carne curada"."""
    try:
        from c1600.brain.cerebro_cartagena import GOOD_ES as brain
        from c1600.sim.chronicle import GOOD_ES as told
        return {"brain": dict(brain), "chronicle": dict(told)}
    except Exception:                      # the cards still read without the other tables
        return {"brain": {}, "chronicle": {}}


OTHER_NAMES = _other_names()
# Every name a good goes by, the longest first, as a pattern.
_NAMES = "|".join(re.escape(n) for n in sorted(set(GOOD_ES.values()) | {v for t in OTHER_NAMES.values() for v in t.values()}, key=len, reverse=True))
# The last pass over every line the seat rewrites (person, chronicle, history_es, deed_es, note_es): what no pattern
# of its own should have to remember.  tests/view/test_seat_guard.py holds every engine line to it.
_POLISH = [(r"\b([Dd])e El (Gobernador|Cabildo)\b", r"\1el \2"), (r"\b([Aa]) El (Gobernador|Cabildo)\b", r"\1l \2"),
           (r"\b([Dd])e el (?=[a-záéíóúñ])", r"\1el "), (r"\b([Aa]) el (?=[a-záéíóúñ])", r"\1l "),
           (r" ?\(#\d+\)", ""), (r"#(\d)", r"\1"), (r"\bPoE\b", "pesos"), (r"(\d) ?%", r"\1 %"), (r"(\d)\.(\d)(?!\d\d(?!\d))", r"\1,\2"),
           (r"(?<![\w.,])-(\d)", r"−\1"),
           (r"(?<![\d.,])1 (vuelta|pieza|peso|brazo|carta|punto|casa)s\b", r"1 \1"), (r"(?<![\d.,])1 veces\b", "1 vez"), (r"(?<![\d.,])1 órdenes\b", "1 orden"),
           (r"\b1 peso prestados\b", "1 peso prestado"), (r"\(unos 1 peso en total\)", "(1 peso en total)"),
           (r"\b(gremio|abasto) de (" + _NAMES + r")\b", lambda m: "{} {}".format(m[1], de(m[2])))]


def polish(s: str) -> str:
    for pat, rep in _POLISH:
        s = re.sub(pat, rep, s)
    return s


def es_text(s: str) -> str:
    """An engine phrase with the goods' ids in it ("tasa de fresh fish a 2.75"): the goods in Spanish."""
    s = re.sub(r"(\d)\.(\d)", r"\1,\2", goods_es(_ask_es(s)))
    s = re.sub(r"\btasa de (.+?) a (\d+(?:,\d+)?) la pieza", lambda m: "una tasa {}: {} pesos la pieza".format(de(m[1]), _p(m[2])), s)
    return re.sub(r"(?<!pesos)(?<!peso) la pieza", " pesos la pieza", s)


def deed_es(words: Any) -> str:
    """A deed of the closing page (c1600/systems/laurels.POINTS), said to the house: "elecciones en que diste tu voto"."""
    w = str(words or "")
    return polish(floor_es({"elecciones en que dio su voto": "elecciones en que diste tu voto", "mociones del Cabildo en que votó": "mociones del Cabildo en que votaste",
                            "vueltas en gremio guardando la postura": "vueltas en gremio respetando el precio mínimo",
                            "veces que vendió bajo la postura": "ventas por debajo del precio mínimo del gremio"}.get(w, w)))


def note_es(note: Any) -> str:
    """A note the books' projection puts beside a move (agent_actions._project), which the engine writes in English."""
    n = str(note or "")
    return polish(floor_es({"breaks the guild floor: fined": "rompe el precio mínimo del gremio: multa"}.get(n, es_text(n))))


def a_(name: Any) -> str:
    """'a Minas del Chocó', 'al Gobernador': the house a letter or a gift goes to."""
    name = str(name or "")
    return "al " + name[3:] if name.startswith("El ") else "a " + name


def none_of(g: str) -> str:
    """'no hay ninguna' (piedra), 'no hay ninguno' (ladrillo cocido): nothing of a good."""
    return "no hay " + ("ninguna" if lo(g) in ("la", "las") else "ninguno")


def _f(x: Any) -> float:
    return float(str(x).replace(",", "."))


def _loan(amount: Any, rate: Any, n: Any = None, due: Any = None) -> str:
    """', con 15 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 420 pesos en total)': what borrowed money
    costs, never as a bare rate (docs/view/SEAT_WORDS.md, rule 4).  `rate` is a per cent of what was lent, charged each
    turn on what is still owed of it (politics.accrue); `n` the turns it runs, or `due` the turn it falls due."""
    a, r = _f(amount), _f(rate)
    back = "en la vuelta {}".format(due) if due is not None else "en {}".format(turns(int(n)))
    whole = " (unos {} en total)".format(pesos(round(a * (1 + r / 100.0 * int(n))))) if n is not None else ""
    return ", con {} de réditos por vuelta, a devolver {}{}".format(pesos(round(a * r / 100.0, 2)), back, whole)


# An offer's terms as the messages write them for the model (c1600/systems/messages.terms_text), each with what it says
# to a person.  `view` is whose letter it is: "mine" (the seat's own, to another house: "le pides..."), "theirs"
# (another house's, to the seat: "te pide...") or "" (a noun phrase, where the line does not say whose it is).
def _t_loan(m, view, me, other):
    kind, cost = m[1], _loan(m[2], m[3], m[4])
    head = {("LOAN", "mine"): "le ofreces {} prestados", ("LOAN", "theirs"): "te ofrece {} prestados", ("LOAN", ""): "un préstamo de {}",
            ("BORROW", "mine"): "le pides {} prestados", ("BORROW", "theirs"): "te pide {} prestados", ("BORROW", ""): "una petición de {} prestados"}[(kind, view)]
    return head.format(pesos(_f(m[2]))) + cost


def _t_gremio(m, view, me, other):
    what = "un gremio {} con precio mínimo de {} pesos".format(de(good(m[1])), _p(m[2]))
    return {"mine": "le ofreces ", "theirs": "te propone "}.get(view, "") + what


def _t_marry(m, view, me, other):
    son, dowry = m[1], "con dote de {}".format(pesos(_f(m[2])))
    mine = (son == me) if me else (son != other) if other else None        # whose son it is: the seat's, the other's, or not known
    if mine is None or not view and not me:
        return "una boda: el hijo de {} con la hija de la otra casa, {}".format(son, dowry)
    if view == "mine":
        return ("le pides la mano de su hija para tu hijo, " if mine else "le ofreces la mano de tu hija para su hijo, ") + dowry
    if view == "theirs":
        return ("te ofrece la mano de su hija para tu hijo, " if mine else "te pide la mano de tu hija para su hijo, ") + dowry
    return ("una boda: tu hijo con su hija, " if mine else "una boda: su hijo con tu hija, ") + dowry


def _t_trade(m, view, me, other):
    what = "{} de {} a {} pesos la pieza".format(_q(m[3]), good(m[2]), _p(m[4]))
    head = {("SELL", "mine"): "le ofreces venderle ", ("SELL", "theirs"): "te ofrece ", ("SELL", ""): "vender ",
            ("BUY", "mine"): "le ofreces comprarle ", ("BUY", "theirs"): "quiere comprarte ", ("BUY", ""): "comprar "}[(m[1], view)]
    return head + what


def _t_bribe(m, view, me, other):
    what = "{} por romper el acta {}".format(pesos(_f(m[1])), m[2])
    return {"mine": "le ofreces ", "theirs": "te ofrece "}.get(view, "un soborno de ") + what


def _t_intel(m, view, me, other):
    return {"mine": "le ofreces ", "theirs": "te ofrece "}.get(view, "") + "una noticia sobre "


_TERMS = [(r"\b(LOAN|BORROW) {n} pesos al {n} ?% por vuelta, a (\d+) vueltas", _t_loan),
          (r"\bGREMIO (\S+) postura {n}", _t_gremio),
          (r"\bMARRY hijo de (.+?) con hija de la otra casa, dote {n}", _t_marry),
          (r"\b(SELL|BUY) (\S+) {n} a {n} la pieza", _t_trade),
          (r"\bBRIBE {n} pesos por romper el acta #(\d+) del fiel ejecutor", _t_bribe),
          (r"\bINTEL sobre ", _t_intel)]
_TERMS = [(re.compile(p.replace("{n}", _N)), f) for p, f in _TERMS]
_OFFER_OF = {"BORROW": "una petición de préstamo", "LOAN": "una oferta de préstamo", "GREMIO": "una oferta de gremio", "MARRY": "una propuesta de boda",
             "SELL": "una oferta de venta", "BUY": "una oferta de compra", "BRIBE": "un soborno", "INTEL": "una oferta de noticia"}


def terms_es(s: Any, view: str = "", me: str = "", other: str = "") -> str:
    """An offer's terms as the messages write them for the model ("GREMIO clothing postura 32", "BORROW 200 pesos al
    5% por vuelta, a 8 vueltas"), for a person: "un gremio de la ropa con precio mínimo de 32,00 pesos", "le pides 200
    pesos prestados, con 10 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 280 pesos en total)".  The terms
    may stand inside a longer line ("aceptó la oferta (GREMIO clothing postura 32)").  `view`: whose offer it is
    ("mine", "theirs", "" for a noun phrase); `me` the seat's house and `other` the other party, for a match."""
    s = str(s or "")
    for pat, f in _TERMS:
        s = pat.sub(lambda m, f=f: f(m, view, me, other), s)
    return es_text(s)


def outcome_es(outcome: Any, terms: Any, me: str = "", other: str = "") -> str:
    """What came of an offer the seat sent, as the other house's answer: "Te presta 300 pesos, con 15 pesos de réditos
    por vuelta, a devolver en 8 vueltas (unos 420 pesos en total)."  `terms` is the messages' own text."""
    o, t = str(outcome or ""), str(terms or "")
    m = _TERMS[0][0].match(t)
    if m:                                                    # a loan: who lends to whom, and its cost in pesos
        n, cost, ask = pesos(_f(m[2])), _loan(m[2], m[3], m[4]), m[1] == "BORROW"
        said = {"accepted": ("Te presta {}" if ask else "Toma los {} que le ofrecías") + "{}.",
                "rejected": ("No te presta los {} que le pedías" if ask else "No quiere los {} que le ofrecías") + ".",
                "failed": ("Quiso prestarte los {} que le pedías, pero su caja no alcanzó" if ask else "Aceptó los {} que le ofrecías, pero tu caja no alcanzó") + ".",
                "lapsed": ("No contestó a tu petición de {} prestados" if ask else "No contestó a tu oferta de {} prestados") + "."}.get(o)
        if said:
            return said.format(n, cost) if o == "accepted" else said.format(n)
    word = {"accepted": "Aceptó", "rejected": "Rechazó", "failed": "Aceptó, pero no se pudo cumplir,", "lapsed": "No contestó a"}.get(o, o.capitalize())
    return "{} tu oferta: {}.".format(word, terms_es(t, "", me, other))


def _q(x: str) -> str:
    """'40.0' -> '40', '13.40' -> '13,4': a quantity as the screen writes it."""
    return num(str(x).replace(",", "."))


def _qty(n: Any, g: str) -> str:
    """'1 pieza de tela', '20 de tela': a quantity with its good."""
    return ("1 pieza de " if _q(n) == "1" else _q(n) + " de ") + g


def _guild(msg: str, g: str = "") -> Optional[str]:
    """What the guilds' book says of a house that joins, seconds or forms (c1600/systems/gremios.py), for a person.
    `g`: the good in Spanish, where the line names it."""
    of = " " + de(g) if g else ""
    m = re.match(r"^acepta: queda formado el gremio con (.+) \(postura {n}\)$".replace("{n}", _N), msg)
    if m:
        return "queda formado el gremio{} con {} (precio mínimo {} pesos)".format(of, m[1], _p(m[2]))
    m = re.match(r"^entra al gremio \(postura {n}\)$".replace("{n}", _N), msg)
    if m:
        return "entras en el gremio{} (precio mínimo {} pesos)".format(of, _p(m[1]))
    m = re.match(r"^apoya la nueva postura de {n}$".replace("{n}", _N), msg)
    if m:
        return "apoyas el nuevo precio mínimo de {} pesos del gremio{}".format(_p(m[1]), of)
    m = re.match(r"^el gremio mueve la postura: {n} → {n}$".replace("{n}", _N), msg)
    if m:
        return "el gremio{} pasa su precio mínimo de {} a {} pesos".format(of, _p(m[1]), _p(m[2]))
    return None


def _accepted(m, me):
    """ "acepta la oferta de X: <what the deal did>": the second half is the deal's own line, about two houses."""
    frm, rest = m[1], m[2]
    k = re.match(r"^(.+) presta {n} a (.+) al {n} ?% por vuelta; vence la vuelta (\d+)(?: \(#\d+\))?$".replace("{n}", _N), rest)
    if k:
        mine = k[1] == me if me else k[1] != frm                 # the seat lends: the offer was a request
        return "aceptas la oferta de {}: {} {}{}".format(frm, "le prestas" if mine else "te presta", pesos(_f(k[2])), _loan(k[2], k[4], None, k[5]))
    k = re.match(r"^(.+) vende {n} de (.+) a (.+) a {n} \({n} pesos, alcabala {n}\)$".replace("{n}", _N), rest)
    if k:
        mine = k[1] == me if me else k[1] != frm
        return "aceptas la oferta de {}: {} {} de {} a {} pesos la pieza ({} en total; de alcabala, {})".format(
            frm, "le vendes" if mine else "te vende", _q(k[2]), k[3], _p(k[5]), pesos(_f(k[6])), pesos(_f(k[7])))
    g = _guild(rest)
    if g:
        g = re.sub(r" con .+? \(", " entre las dos casas (", g) if g.startswith("queda formado") else g.replace("entras en el gremio", "las dos casas quedan en el gremio")
        return "aceptas la oferta de {}: {}".format(frm, g)
    return "aceptas la oferta de {}: {}".format(frm, _gloss(rest))


def _work_line(m):
    kind = "reparación" if m[1] == "repara" else "reconstrucción"
    time = "1 vuelta: {}".format(pesos(_f(m[6]))) if str(m[5]) == "1" else "{} ({} la primera)".format(turns(m[5]), pesos(_f(m[6])))
    out = "empieza la {} de tu {}, en {}: unos {} pesos y, si hay materiales, {}".format(kind, m[2], m[3], _q(m[4]), time)
    if m[7]:
        have = "hay {}".format(_q(m[9])) if _f(m[9]) > 0 else none_of(m[7])
        out += ". Falta {} en la ciudad (otras obras necesitan {} y {}): puede tardar más".format(m[7], _q(m[8]), have)
    return out


def _censo_no(m, ctx):
    w = ((ctx or {}).get("works") or {}).get(m[1]) or {}
    kind = {"repair": "la reparación", "rebuild": "la reconstrucción"}.get(w.get("kind"), "la obra")
    # No date is promised: a work that waits for materials does not end on the turn its count says (review 2026-12-27, finding 8).
    return "el convento no presta sobre un edificio en obra. Pide el censo cuando acabe {}".format(kind)


def _motion_es(t: str, voted: bool = False) -> str:
    """A motion's text (agent_actions._CAB_TEXT, already through es_text) as it reads after "propones al Cabildo" or,
    `voted`, after the colon of the chronicle's line: "dar licencia de comercio a Bodega Castillo", "pedir al
    Gobernador una alcabala del 3 %", "una tasa de la tela, 6,00 pesos la pieza"."""
    t = re.sub(r"^proponer a (.+) para licencia de comercio$", r"dar licencia de comercio a \1", t)
    if voted:
        t = re.sub(r"^(una tasa .+?): (\S+ pesos la pieza)$", r"\1, \2", t)
        t = re.sub(r"^que la ciudad pida al Gobernador:? ", "pedir al Gobernador ", t)
    return t


def motion_es(text: Any) -> str:
    """A motion's text for the list of open motions: "una tasa de la tela: 6,00 pesos la pieza", "que la ciudad pida
    al Gobernador una alcabala del 3 %", "dar licencia de comercio a Bodega Castillo"."""
    return polish(floor_es(_motion_es(es_text(str(text or "")))))


def _in_force(m, me, ctx):
    t = m[1]
    k = re.match(r"^una alcabala del (.+) %$", t)
    if k:
        return "la alcabala ya es del {} %".format(k[1])
    k = re.match(r"^un arancel del (.+) % sobre (.+)$", t)
    if k:
        return "el arancel sobre {} ya es del {} %".format(k[2], k[1])
    k = re.match(r"^un gasto de (.+) por vuelta en (.+)$", t)
    if k:
        return "el gasto en {} ya es de {} por vuelta".format(k[2], k[1])
    return "eso ya está en vigor"


_LACKS = {"n": "la cantidad: pon 1 o más", "amount": "la cifra en pesos", "words": "el texto de la carta", "to": "la casa a la que escribes",
          "house": "la casa", "good": "el género", "where": "el edificio", "pct": "el tanto por ciento", "price": "el precio", "level": "la cantidad"}


def _is(g: str, one: str, many: str) -> str:
    return many if art(g) in ("los", "las") else one


# The orders layer's results and refusals, written in the third person for the model ("contrata brazos en la sastrería:
# 33 → 40 (la casa entera: 33 → 40)"), as one sentence for a person (docs/view/SEAT_WORDS.md, rule 2).  A family of
# lines has a pattern here: (pattern, what it says), the second called with the match, the seat's house and what the
# caller knows of the house's open works.  Any other line has its third person turned, its identifiers and brackets
# taken out and the glossary's words put in (_turn), and is shown so.  Nothing here decides anything: the verdict is
# the gate's own.  _RAW is tried on the line as the engine wrote it, before its offer terms are put into Spanish.
_RAW = [
    (r"^ofrec(?:e|ería) a (.+?)(?: \(#\d+\))?: (.+?)(?:; (?:el Gobernador no recibe informes|con \d+ afirmación.*|descartada: .*))?$",
     lambda m, me, ctx: "{} recibe tu carta: {}".format(m[1], terms_es(m[2], "mine", me, m[1]))),
    (r"^aceptaría #\d+: (.+)$", lambda m, me, ctx: "aceptas su oferta: {}".format(terms_es(m[1], "theirs", me))),
    (r"^rechazaría #\d+$", lambda m, me, ctx: "rechazas su oferta"),
    (r"^rechaza la oferta de (.+?) \((.+)\)$", lambda m, me, ctx: "rechazas la oferta de {}: {}".format(m[1], terms_es(m[2], "theirs", me, m[1]))),
    (r"^ya tiene una oferta de (\w+) abierta a (.+)$",
     lambda m, me, ctx: "ya tienes {} abierta a {}: espera su respuesta".format(_OFFER_OF.get(m[1], "una oferta"), m[2])),
    (r"^no hay oferta #\d+ abierta dirigida a usted$", lambda m, me, ctx: "esa oferta ya no está abierta: la retiraron o venció"),
    (r"^ya hay gremio de (.+): use JOIN \S+$", lambda m, me, ctx: "ya hay un gremio {}: entra en él".format(de(good(m[1])))),
    (r"^nadie ha propuesto gremio de (.+): use GREMIO \S+ <postura>$",
     lambda m, me, ctx: "nadie ha propuesto un gremio {}: proponlo tú, con su precio mínimo".format(de(good(m[1])))),
    (r"^ofrec(?:e|ería) {n} pesos a (.+?) (?:por|para que rompa) el acta #(\d+)(?: \(multa de {n}\)| \(#\d+\))?$",
     lambda m, me, ctx: "ofreces {} a {} para que rompa el acta {}{}".format(pesos(_f(m[1])), m[2], m[3], " (la multa es de {})".format(pesos(_f(m[4]))) if m[4] else "")),
]
_PERSON = [
    (r"^de 1 a (\d+) piezas por desembarco$", lambda m, me, ctx: "un desembarco lleva de 1 a {0} piezas: pide {0} o menos".format(m[1])),
    (r"^ya tiene una moción abierta$", lambda m, me, ctx: "ya tienes una moción abierta: propón esta cuando se vote la otra"),
    (r"^la tasa debe estar entre {n} y {n}$", lambda m, me, ctx: "la tasa debe estar entre {} y {} pesos".format(_p(m[1]), _p(m[2]))),
    (r"^ya rige una tasa de (.+) a {n}: .*$",
     lambda m, me, ctx: "ya rige una tasa {}, de {} pesos: una tasa en vigor se baja o se deja vencer, no se sube".format(de(m[1]), _p(m[2]))),
    (r"^no hay gremio de (.+)$", lambda m, me, ctx: "no hay gremio {}: proponlo antes a otra casa que {} haga".format(de(m[1]), lo(m[1]))),
    (r"^eso ya está en vigor \((.+)\)$", _in_force),
    (r"^(?:casa|parte) desconocida(?: o propia| o quebrada| o no inspeccionable)?(?:: (.*))?$",
     lambda m, me, ctx: "esa casa es la tuya: elige otra" if m[1] and m[1] == me else "no hay en la ciudad ninguna casa en pie con ese nombre{}".format(": " + m[1] if m[1] else "")),
    (r"^no es miembro de un gremio de (.+)$", lambda m, me, ctx: "no estás en el gremio {}".format(de(m[1]))),
    (r"^lo de los testigos debe ser 0 o más pesos$", lambda m, me, ctx: "lo que das a los testigos no puede ser menos de 0 pesos"),
    (r"^PROBANZA amount debe ser .*$", lambda m, me, ctx: "lo que das a los testigos tiene que ser una cifra en pesos"),
    (r"^la puja \({n}\) pasa de la postura máxima del Cabildo, {n}$",
     lambda m, me, ctx: "la puja ({} pesos) pasa del tope de la puja, {} pesos: puja menos".format(_p(m[1]), _p(m[2]))),
    (r"^falta (\w+) en [A-Z]+(?:: .*)?$", lambda m, me, ctx: "a esta orden le falta {}".format(_LACKS.get(m[1], "un dato"))),
    (r"^(?:[A-Z]{3,}\b.*|verbo sin forma JSON.*|una petición pide TAX.*)$", lambda m, me, ctx: "el escribano no entiende esa orden tal como está escrita"),
    (r"^(sube|baja) (.+?): {n} → {n}(?: pesos| PoE)?$", lambda m, me, ctx: "{} pasa de {} a {} pesos".format(el(m[2]), _p(m[3]), _p(m[4]))),
    (r"^liquida (.+?): {n} → {n}(?: pesos| PoE)?$", lambda m, me, ctx: "{} sale a {} pesos hasta vaciar el almacén".format(el(m[1]), _p(m[3]))),
    (r"^(.+?) ya está en el precio más (bajo|alto) que admite la plaza \({n}\): no puede (?:bajar|subir) más$",
     lambda m, me, ctx: "{} ya {} en el precio más {} que admite la plaza ({} pesos): no {} {} más".format(
         el(m[1]), _is(m[1], "está", "están"), m[2], _p(m[3]), _is(m[1], "puede", "pueden"), "bajar" if m[2] == "bajo" else "subir")),
    (r"^(repara|manda levantar|reconstruye) su (.+?) (?:dañad\w+|en ruinas|arrasad\w+|en pie) en (.+?): unos {n} pesos a precios de hoy, (\d+) vueltas?(?: de obra con los materiales en mano)? \({n} la primera\)"
     r"(?:; pero de (.+?) otras obras abiertas piden {n} y en la ciudad hay {n}: .*)?$", lambda m, me, ctx: _work_line(m)),
    (r"^su (.+?): con la obra abierta no se da en prenda$", lambda m, me, ctx: _censo_no(m, ctx)),
    (r"^toma {n} pesos a censo sobre su (.+?): {n} de réditos por vuelta \(([\d.,]+ ?%) al año\), sin plazo$",
     lambda m, me, ctx: "tomas {} a censo sobre tu {}: pagas {} de réditos por vuelta ({} al año) hasta que lo redimas".format(
         pesos(_f(m[1])), m[2], pesos(_f(m[3])), m[4].replace("%", " %").replace("  ", " "))),
    (r"^redime el censo de su (.+?): paga {n} pesos y la libra$", lambda m, me, ctx: "redimes el censo sobre tu {}: pagas {} y el edificio queda libre".format(m[1], pesos(_f(m[2])))),
    (r"^puja {n} pesos por el lienzo (\d+) de la muralla \(techo {n}; (.+?); se remata al cerrar la vuelta (\d+)\)$",
     lambda m, me, ctx: "pujas {} pesos por el lienzo {} de la muralla (tope de la puja: {} pesos). Se remata al cerrar la vuelta {}".format(_q(m[1]), m[2], _q(m[3]), m[5])),
    (r"^puja {n} por el abasto de (.+?) \(postura máxima {n}; (.+?); se remata la vuelta (\d+); deberá dar unas {n} por vuelta\)$",
     lambda m, me, ctx: "pujas {} pesos por el abasto {} (tope de la puja: {} pesos). Se remata en la vuelta {}; si lo ganas, entregas unas {} de {} por vuelta".format(
         _p(m[1]), de(m[2]), _p(m[3]), m[5], _q(m[6]), m[2])),
    (r"^puja {n} por (.+?) en el remate (.+?) \(cierra en la vuelta (\d+)\)(.*)$",
     lambda m, me, ctx: "pujas {} pesos por {} en el remate. Se cierra en la vuelta {}".format(_q(m[1]), m[2], m[4])),
    (r"^sin licencia de (.+?) no puede contratar obra pública$", lambda m, me, ctx: "necesitas licencia de {} para tomar obras públicas".format(m[1])),
    (r"^(contrata|despide) brazos en (.+?): (\d+) → (\d+) \(la casa entera: \d+ → \d+\)$",
     lambda m, me, ctx: "{} pasa de {} a {}".format(m[2], m[3], units(m[4], "brazos"))),
    (r"^no hay margen para contratar brazos$", lambda m, me, ctx: "no cabe ni uno más: el edificio tiene todos los brazos que admite"),
    (r"^no hay margen para despedir brazos$", lambda m, me, ctx: "no queda a quién despedir"),
    (r"^(.+?) no contrata brazos por orden$", lambda m, me, ctx: "{} no toma brazos por orden".format(el(m[1]))),
    (r"^(.+?): sus (\d+) brazos pueden hacer {n} y el insumo \((.+?)\) alcanza para {n}; primero insumo, después brazos$",
     lambda m, me, ctx: "{} alcanza para {} y tus {} pueden hacer {}. Compra más {} antes de tomar brazos".format(el(m[4]), units(_f(m[5]), "piezas"), units(m[2], "brazos"), _q(m[3]), m[4])),
    (r"^(.+?): un lote pide {n} (.+?) y hay {n}; primero insumo, después brazos$",
     lambda m, me, ctx: "una tanda gasta {} de {} y hay {}. Compra más antes de tomar brazos".format(_q(m[2]), m[3], _q(m[4]))),
    (r"^(.+?): en las últimas (\d+) vueltas sus brazos hicieron {n} de las {n} piezas que podían; primero insumo, después brazos$",
     lambda m, me, ctx: "en las últimas {} vueltas tus brazos hicieron {} de las {} piezas que podían. Dales con qué trabajar antes de tomar más".format(m[2], _q(m[3]), _q(m[4]))),
    (r"^(.+?): hay {n} de (.+?) sin vender y la casa vende {n} por vuelta; primero vender, después brazos$",
     lambda m, me, ctx: "hay {} de {} sin vender y vendes {} por vuelta. Vende antes de tomar más brazos".format(_q(m[2]), m[3], _q(m[4]))),
    (r"^manda tener siempre {n} de (.+?) en almacén \(hay {n}\)(?:, pagando hasta {n})?$",
     lambda m, me, ctx: "tu casa comprará {} hasta tener {} en almacén (ahora hay {}){}".format(m[2], _q(m[1]), _q(m[3]), ", sin pagar más de {} pesos la pieza".format(_p(m[4])) if m[4] else "")),
    (r"^desembarcaría {n} (.+?) sin registro por {n} \(por la aduana costaría {n}\)$",
     lambda m, me, ctx: "{} {} sin registro por {}; por la aduana {} {}".format(
         "entrará" if _q(m[1]) == "1" else "entrarán", _qty(m[1], m[2]), pesos(_f(m[3])), "costaría" if _q(m[1]) == "1" else "costarían", pesos(_f(m[4])))),
    (r"^desembarca {n} (.+?) sin registro por {n} pesos \(por la aduana: {n}\)$",
     lambda m, me, ctx: "{} {} sin registro por {}; por la aduana {} {}".format(
         "entró" if _q(m[1]) == "1" else "entraron", _qty(m[1], m[2]), pesos(_f(m[3])), "habría costado" if _q(m[1]) == "1" else "habrían costado", pesos(_f(m[4])))),
    (r"^desembarca {n} (.+?) sin registro y los oficiales lo sorprenden: decomiso y multa$",
     lambda m, me, ctx: "los oficiales sorprendieron el desembarco de {}: decomisan la carga y pagas multa".format(_qty(m[1], m[2]))),
    (r"^ya desembarcó esta vuelta$", lambda m, me, ctx: "ya desembarcaste esta vuelta: una carga por vuelta. Vuelve a ordenarlo la que viene"),
    (r"^(.+) no llega por mar o no es de su trato$",
     lambda m, me, ctx: "{} no {} por mar o no {} de tu trato".format(el(m[1]), _is(m[1], "llega", "llegan"), _is(m[1], "es", "son"))),
    (r"^{n} pesos pasan de (\d+) ?% de su caja$", lambda m, me, ctx: "{} pasan del {} % de tu caja: entra menos".format(pesos(_f(m[1])), m[2])),
    (r"^regala {n} pesos a (.+)$", lambda m, me, ctx: "regalas {} {}".format(pesos(_f(m[1])), a_(m[2]))),
    (r"^un regalo de {n} pasa de (\d+) ?% de su caja$", lambda m, me, ctx: "un regalo de {} pasa del {} % de tu caja: regala menos".format(pesos(_f(m[1])), m[2])),
    (r"^ya hizo un regalo esta vuelta$", lambda m, me, ctx: "ya hiciste un regalo esta vuelta; el próximo, la vuelta que viene"),
    (r"^escribe a (.+?)(?:;.*)?$", lambda m, me, ctx: "tu carta va {}".format(a_(m[1]))),
    (r"^manda averiguar los libros de (.+?) \({n} pesos\)$", lambda m, me, ctx: "mandas averiguar las cuentas de {} por {}".format(m[1], pesos(_f(m[2])))),
    (r"^ya mandó averiguar a alguien esta vuelta$", lambda m, me, ctx: "ya mandaste averiguar a una casa esta vuelta: solo una por vuelta"),
    (r"^averiguó sobre (.+) hace (\d+) vuelta\(s\); espere$",
     lambda m, me, ctx: "mandaste averiguar las cuentas de {} hace {}: aún es pronto para volver a preguntar por ella".format(m[1], turns(m[2]))),
    (r"^no se pudo averiguar nada de (.+)$", lambda m, me, ctx: "no se pudo averiguar nada de {}".format(m[1])),
    (r"^los libros del Gobernador no se averiguan$", lambda m, me, ctx: "las cuentas del Gobernador no se averiguan"),
    (r"^acepta la oferta de (.+?): (.+)$", lambda m, me, ctx: _accepted(m, me)),
    (r"^(.+?) — (.+)$", lambda m, me, ctx: _guild(m[2], m[1])),
    (r"^propone al gremio nueva postura de {n} para (.+?)(?: \[ajustada a {n}: límites de precio\])?$",
     lambda m, me, ctx: "propones al gremio {} un nuevo precio mínimo de {} pesos{}".format(de(m[2]), _p(m[3] or m[1]), " (lo más que admite la plaza)" if m[3] else "")),
    (r"^propone formar gremio con postura de {n} para (.+?)(?: \[ajustada a {n}: límites de precio\])?$",
     lambda m, me, ctx: "propones formar un gremio {} con precio mínimo de {} pesos{}".format(de(m[2]), _p(m[3] or m[1]), " (lo que admite la plaza)" if m[3] else "")),
    (r"^{n} ya es la postura del gremio$", lambda m, me, ctx: "el gremio ya tiene ese precio mínimo: {} pesos".format(_p(m[1]))),
    (r"^su propuesta de {n} sigue abierta: falta que otro miembro la apoye$", lambda m, me, ctx: "tu propuesta de {} pesos sigue abierta: falta que otro miembro la apoye".format(_p(m[1]))),
    (r"^ya tiene una petición abierta \(.+\): espere respuesta$", lambda m, me, ctx: "ya tienes una petición abierta ante el Gobernador: espera su respuesta"),
    (r"^sale del gremio de (.+)$", lambda m, me, ctx: "sales del gremio {}".format(de(m[1]))),
    (r"^expulsado del gremio de (.+): no puede volver todavía$", lambda m, me, ctx: "te expulsaron del gremio {}: aún no puedes volver".format(de(m[1]))),
    (r"^se presenta a la elección del Cabildo \(vuelta (\d+)\)(.*)$", lambda m, me, ctx: "tu casa se presenta a la elección del Cabildo de la vuelta {}".format(m[1])),
    (r"^ya se presenta a la elección: su candidatura sigue hasta que la retire$", lambda m, me, ctx: "ya te presentas a la elección: tu candidatura sigue hasta que la retires"),
    (r"^retira su candidatura al Cabildo$", lambda m, me, ctx: "retiras tu candidatura al Cabildo"),
    (r"^vota por (.+?) para el Cabildo$", lambda m, me, ctx: "votas a {} para regidor".format(m[1])),
    (r"^ya votó por (.+)$", lambda m, me, ctx: "ya votaste por {} en esta elección".format(m[1])),
    (r"^vota (sí|no) a la moción #\d+ \((.+)\)$", lambda m, me, ctx: "votas {} la moción ({})".format("a favor de" if m[1] == "sí" else "en contra de", m[2])),
    (r"^propon(?:e|dría) al Cabildo(?: \(#\d+\))?: (.+)$", lambda m, me, ctx: "propones al Cabildo {}".format(_motion_es(m[1]))),
    (r"^no tiene asiento en el Cabildo$", lambda m, me, ctx: "no tienes asiento en el Cabildo: preséntate a regidor para proponer"),
    (r"^el Cabildo no tasa (.+) por debajo de {n} mientras la plaza no lo venda a más de {n}$",
     lambda m, me, ctx: "el Cabildo no tasa {} por debajo de {} pesos mientras la plaza no {} venda a más de {}".format(el(m[1]), _p(m[2]), lo(m[1]), _p(m[3]))),
    (r"^vende (.+) sobre su tope de {n} hasta la vuelta (\d+); si el fiel ejecutor lo halla, multa de {n} veces lo cobrado de más$",
     lambda m, me, ctx: "vendes {} por encima de la tasa de {} pesos hasta la vuelta {}. Si el fiel ejecutor lo descubre, la multa es {} veces lo que cobres de más".format(m[1], _p(m[2]), m[3], _q(m[4]))),
    (r"^(.+) no tiene tasa ni es su abasto: no hay tope que pasar$", lambda m, me, ctx: "{} no {} tasa ni {} tu abasto: no hay precio que pasar".format(el(m[1]), _is(m[1], "tiene", "tienen"), _is(m[1], "es", "son"))),
    (r"^denuncia a (.+?) ante el Gobernador por contrabando$", lambda m, me, ctx: "denuncias a {} ante el Gobernador por contrabando".format(m[1])),
    (r"^reclama ante el Gobernador los {n} que le debe (.+)$", lambda m, me, ctx: "reclamas ante el Gobernador los {} que te debe {}".format(pesos(_f(m[1])), m[2])),
    (r"^perdona a (.+?) los {n} que le debía$", lambda m, me, ctx: "perdonas a {} los {} que te debía".format(m[1], pesos(_f(m[2])))),
    (r"^paga {n} a (.+) a cuenta de su deuda$", lambda m, me, ctx: "pagas {} a {} a cuenta de tu deuda".format(pesos(_f(m[1])), m[2])),
    (r"^no debe nada a (.+)$", lambda m, me, ctx: "no le debes nada a {}".format(m[1])),
    (r"^(.+) no le debe nada( vencido)?$", lambda m, me, ctx: "{} no te debe nada{}".format(m[1], m[2] or "")),
    (r"^mand(?:a|aría) hacer probanza de limpieza \({n} pesos(?:, y {n} a los testigos)?\)$",
     lambda m, me, ctx: "mandas hacer una probanza de limpieza: {}{}".format(pesos(_f(m[1])), ", y das {} a los testigos".format(pesos(_f(m[2]))) if m[2] else "")),
    (r"^ya tiene una probanza en curso$", lambda m, me, ctx: "ya tienes una probanza en curso: espera a que acabe"),
    (r"^el Gobernador no da licencia a quien no tiene en su gracia: su favor es {n} y pide {n} \(regalos: GIFT\)$",
     lambda m, me, ctx: "el Gobernador no da licencia a quien no tiene en su gracia: tu favor es {} y hacen falta {}. Se gana con regalos".format(_q(m[1]), _q(m[2]))),
    (r"^ya pide una licencia al Gobernador: espere su respuesta$", lambda m, me, ctx: "ya pides una licencia al Gobernador: espera su respuesta"),
    (r"^más de (\d+) en una decisión$", lambda m, me, ctx: "solo caben {} órdenes en una vuelta: quita una".format(m[1])),
    (r"^(?:orden no reconocida|verbo desconocido: .*|una orden debe ser un objeto)$", lambda m, me, ctx: "el escribano no entiende esa orden"),
    (r"^no hay a quién pedir en esta partida$", lambda m, me, ctx: "ninguna casa de la ciudad puede darte eso ahora"),
    (r"^mantiene sus órdenes$", lambda m, me, ctx: "tu casa sigue con las órdenes que tiene"),
    (r"^puja temeraria: (.+)$", lambda m, me, ctx: "puja temeraria: {}".format(m[1])),
    (r"^su (.+) vale {n} para el convento: da hasta {n} sobre él$",
     lambda m, me, ctx: "tu {} vale {} para el convento: presta hasta {} sobre {}".format(m[1], pesos(_f(m[2])), pesos(_f(m[3])), "ella" if art(m[1]) == "la" else "él")),
    (r"^ya pujó {n}: una segunda puja sólo más alta$", lambda m, me, ctx: "ya pujaste {}: una segunda puja tiene que ser más alta".format(pesos(_f(m[1])))),
    (r"^para pujar {n} hace falta caja de {n} y tiene {n}$",
     lambda m, me, ctx: "para pujar {} hacen falta {} en caja y tienes {}".format(pesos(_f(m[1])), pesos(_f(m[2])), pesos(_f(m[3])))),
    (r"^(.+) en ruinas: nadie puede trabajar ahí hasta (?:levantarlo \(REBUILD\)|que acabe la obra abierta \((\d+) vueltas\))$",
     lambda m, me, ctx: "{} {} está en ruinas: nadie puede trabajar ahí hasta {}".format(
         art(m[1]), m[1], "que acabe la obra abierta" if m[2]
         else "reconstruir{}".format(lo(m[1])))),
    (r"^funda (.+?) de (paja|madera|piedra(?: coralina)?): licencia de {n} pesos a la Real Caja, y la obra unos {n} a precios de hoy en (\d+) vueltas?$",
     lambda m, me, ctx: "fundas {} de {}: la licencia cuesta {}, que van a la Real Caja, y la obra unos {} en {}".format(
         m[1], m[2], pesos(_f(m[3])), pesos(_f(m[4])), units(int(m[5]), "vueltas"))),
    (r"^pide al Gobernador licencia para fundar (.+) \({n} pesos si la da\); si no responde en (\d+) vueltas?, decide la regla \(favor {n}; el suyo {n}\)$",
     lambda m, me, ctx: "pides al Gobernador licencia para fundar {} ({} si la da). Si no responde en {}, se decide por tu favor: hacen falta {} y tienes {}".format(
         m[1], pesos(_f(m[2])), units(int(m[3]), "vueltas"), _q(m[4]), _q(m[5]))),
]
_RAW = [(re.compile(p.replace("{n}", _N)), f) for p, f in _RAW]
_PERSON = [(re.compile(p.replace("{n}", _N)), f) for p, f in _PERSON]
# The glossary's words for the engine's, and the engine's marks taken out: for a line no pattern knows.
_GLOSS = [(r" ?\(#\d+\)", ""), (r" \(en ruinas se reconstruye: REBUILD\)", " (un edificio en ruinas se reconstruye: «Reconstruir»)"), (r"levantarlo \(REBUILD\)", "reconstruirlo"),
          (r" \(regalos: GIFT\)", " (se gana con regalos)"), (r"\bel techo\b", "el tope"), (r"\bun taller\b", "un negocio"), (r"\btalleres\b", "negocios"), (r"\bel taller\b", "el negocio"),
          (r"\btaller suyo\b", "negocio tuyo"), (r" #(\d+)", r" \1"),
          (r"\binsumo\b", "materia prima"), (r"\bcontrata(r?)\b", r"toma\1"), (r"\bfabrica\b", "hace"), (r"\botro fabricante\b", "otra casa que hace lo mismo"),
          (r"\bel mercado\b", "la plaza"), (r"\bun lote\b", "una tanda"), (r"\busted\b", "ti"), (r"\bsólo\b", "solo"), (r"\bpagando hasta\b", "con tope de"),
          (r"\bobra pública\b", "obras públicas"), (r"\bmensajes\b", "cartas"), (r"\bembargaría\b", "embargarías")]
# From the third person the engine writes to the second the screen speaks in: what is the house's own, and the verb.
_YOURS = [(r"\bsus\b", "tus"), (r"\bsu\b(?! respuesta| gracia)", "tu"), (r"\b(es|el|la) suy([oa])\b", r"\1 tuy\2"), (r"^la casa no (tiene|vende)\b", r"tu casa no \1"),
          (r"\bespere\b", "espera"), (r"\bagrándelo\b", "agrándalo"), (r"\bno le ha levantado\b", "no te ha levantado"), (r" y tiene (\d)", r" y tienes \1"),
          (r"\bhasta que la retire\b", "hasta que la retires")]
# The verb a result opens with.  A regular present takes its -s (_VERBS); the others are written out.
_VERBS = {"toma", "repara", "reconstruye", "funda", "pide", "regala", "redime", "paga", "puja", "propone", "entra", "sale", "deja", "retira",
          "eleva", "soborna", "inspecciona", "denuncia", "perdona", "reclama", "vota", "apoya", "acepta", "rechaza", "ofrece", "manda",
          "liquida", "sube", "baja", "escribe", "vende", "compra", "presta", "desembarca", "despide", "rompe", "nombra",
          "tiene", "debe", "puede", "dirige", "levanta", "presenta", "mantiene"}
_SECOND = {"es": "eres", "está": "estás", "fabrica": "haces", "hace": "haces", "hizo": "hiciste", "votó": "votaste", "desembarcó": "desembarcaste",
           "envió": "enviaste", "pujó": "pujaste", "ofreció": "ofreciste", "nombró": "nombraste", "dio": "diste", "inspeccionará": "inspeccionarás",
           "ofrecería": "ofreces", "propondría": "propones", "mandaría": "mandas", "aceptaría": "aceptas", "rechazaría": "rechazas", "desembarcaría": "desembarcas"}
_REFLEXIVE = {"presenta"}                        # "se presenta" is the house's own act; "no se denuncia al Gobernador" is nobody's
_LEAD = re.compile(r"^((?:ya no|aún no|ya|no) )?(se )?(\S+)")


def _second(s: str) -> str:
    """The clause's opening verb in the second person, after "ya", "no", "aún no" or "se": "ya tiene" -> "ya tienes",
    "no se presenta" -> "no te presentas"; and a second verb joined to it by "y" ("retiras tus órdenes y dejas...")."""
    m = _LEAD.match(s)
    verb = m[3] if m else ""
    you = _SECOND.get(verb) or (verb + "s" if verb in _VERBS else "")
    if not you or (m[2] and verb not in _REFLEXIVE):
        return s
    head = (m[1] or "") + ("te " if m[2] else "") + you
    rest = s[m.end():]
    cut = re.search(r"[:;(]", rest)                      # the same subject holds to the first stop
    first, tail = (rest[:cut.start()], rest[cut.start():]) if cut else (rest, "")
    first = re.sub(r" y (\S+)", lambda k: " y " + (_SECOND.get(k[1]) or (k[1] + "s" if k[1] in _VERBS else k[1])), first)
    return head + first + tail


def _gloss(s: str) -> str:
    s = floor_es(s)
    for pat, rep in _GLOSS:
        s = re.sub(pat, rep, s)
    return s


def _turn(s: str) -> str:
    s = _gloss(s)
    for pat, rep in _YOURS:
        s = re.sub(pat, rep, s)
    return _second(s)


_WARN = [(r"recortado a {n}: {n} vueltas de uso", lambda m, g: "ordenaste más, pero se queda en {}: es lo que gastas en {}".format(_q(m[1]), turns(_q(m[2])))),
         (r"recortado a {n}: la caja no da para más", lambda m, g: "ordenaste más, pero se queda en {}: la caja no da para más".format(_q(m[1]))),
         (r"(?:AVISO: )?sus brazos gastan {n} por vuelta; con {n} en almacén quedarán parados",
          lambda m, g: "tus brazos gastan {} por vuelta: con {} en almacén quedarán parados".format(_q(m[1]), _q(m[2]))),
         (r"(?:AVISO: )?sin insumo el taller no produce", lambda m, g: "sin {} tu negocio no hace nada".format(g or "materia prima")),
         (r"el mercado está a {n}: con ese tope puede no llegar nada", lambda m, g: "en la plaza está a {} pesos: con ese tope puede que no compres nada".format(_p(m[1]))),
         (r"(?:AVISO: )?bajo la postura del gremio \({n}\): es infracción, con multa", lambda m, g: "vendes por debajo del precio mínimo del gremio ({} pesos): es infracción, con multa".format(_p(m[1])))]
_WARN = [(re.compile(p.replace("{n}", _N)), f) for p, f in _WARN]


def _warning(w: str, line: str) -> str:
    """The gate's notes after a result ("[recortado a 65: la caja no da para más; AVISO: ...]"), each a sentence."""
    g = re.search(r" de (.+?) en almacén", line)
    said, rest = [], w
    for pat, f in _WARN:
        for m in pat.finditer(rest):
            said.append((m.start(), f(m, g[1] if g else "")))
        rest = pat.sub("\0", rest)
    out = [t for _, t in sorted(said)] + [_turn(x.strip()) for x in re.split(r";|\0", re.sub(r"\bAVISO: ", "", rest)) if x.strip()]
    return " ".join(sentence(("Aviso: " if i == 0 else "") + t) for i, t in enumerate(out))


def _yours(s: str, me: str) -> str:
    """The seat's own house is never named in the third person (docs/view/SEAT_WORDS.md, rule 1)."""
    if not me:
        return s
    s = re.sub(r"\b(?:la (?:casa )?)?" + re.escape(me) + r"\b", "tu casa", s)
    return re.sub(r"^tu casa\b", "Tu casa", s)


def person(message: Any, me: str = "", ctx: Optional[Dict[str, Any]] = None) -> str:
    """An engine's result or refusal as a sentence for a person, with its capital and full stop; "" for none.
    `me`: the seat's own house, said as "tu casa" wherever the line names it.  `ctx`: what the caller knows that the
    line does not say ({"works": {place: {"kind", "left"}}}: the house's open works, for when one ends)."""
    raw = str(message or "").replace(" PoE", " pesos").strip()
    if not raw:
        return ""
    if re.match(r"^\[?AVISO: ", raw):                         # a warning alone
        return _yours(polish(es_text(_warning(raw.strip("[]"), ""))), me)
    warn = ""
    w = re.search(r" \[(?!ajustada)(.*)\]$", raw)
    if w:                                                    # the gate's warnings, after the sentence
        raw = raw[:w.start()]
        warn = " " + _warning(w[1], raw)
    said = None
    for pat, f in _RAW:
        m = pat.match(raw)
        if m:
            said = f(m, me, ctx)
            break
    if said is None:
        s = terms_es(raw, "", me)
        for pat, f in _PERSON:
            m = pat.match(s)
            if m:
                said = f(m, me, ctx)
                if said is not None:
                    break
        if said is None:
            said = _turn(s)
    return _yours(polish(sentence(es_text(said))), me) + (_yours(polish(es_text(warn)), me) if warn else "")


# ---- The chronicle and the record between two houses: the engine's lines, shown through the same rewriting ----------------

def _told(s: str, me: str) -> str:
    """A line the engine wrote about the city, with the goods' names, the screen's figures and its words."""
    s = terms_es(s, "", me)
    s = re.sub(r"\bcon postura de {n} pesos".replace("{n}", _N), lambda m: "con precio mínimo de {} pesos".format(_p(m[1])), s)
    return polish(floor_es(s))


def chronicle(lines: Optional[List[str]], me: str = "", ctx: Optional[Dict[str, Any]] = None) -> List[str]:
    """The turn's chronicle for the seat's screen.  The engine writes it for every reader; here the seat's house is "tu
    casa", a good has its name, a loan says its réditos in pesos, and what the Governor takes for contraband is
    "decomisar" (embargar is for a debt).  The lines are not changed where they are written.  `ctx`: what the caller
    knows that a line rounds away ({"tax": (the alcabala before, now), in per cent})."""
    lines = [str(x) for x in lines or []]
    smugglers = set(re.findall(r"halla contrabando en los almacenes de (.+?)(?: \(denunciado por .*\))?\.", " ".join(lines)))
    out = []
    for s in lines:
        m = re.match(r"^(.+) presta {n} pesos a (.+) al {n} ?% por vuelta\.$".replace("{n}", _N), s)
        if m:
            cost = "con {} de réditos por vuelta".format(pesos(round(_f(m[2]) * _f(m[4]) / 100.0, 2)))
            s = ("Prestas {} a {}, {}." if m[1] == me else "{0} te presta {1}, {3}." if m[3] == me else "{0} presta {1} a {2}, {3}.").format(
                *((pesos(_f(m[2])), m[3], cost) if m[1] == me else (m[1], pesos(_f(m[2])), m[3], cost)))
        m = re.match(r"^Por orden del Gobernador se embarga a (.+?) ({n} de .+)\.$".replace("{n}", _N), s)
        if m and m[1] in smugglers:
            s = "Por orden del Gobernador se decomisan a {} {}.".format(m[1], m[2])
        s = re.sub(r"; entran de regidores ([^,;.]+)\.$", lambda k: "; entra de regidor {}.".format(k[1]) if " y " not in k[1] else k[0], s)
        s = re.sub(r" negocio: (.+?)\.$", lambda k: " licencia para {}.".format(un(k[1])), s)
        s = re.sub(r"\bla casa (Casa |La Casa )", r"la \1", s)
        s = s.replace("mandó averiguar los libros de", "mandó averiguar las cuentas de")       # the page's word for an inquiry
        m = re.match(r"^La alcabala pasa del (\d+) al (\d+) por ciento\.$", s)
        if m:                                                    # the engine rounds to whole per cents: a change of less is lost
            was, now = ((ctx or {}).get("tax") or (m[1], m[2]))
            s = "La alcabala pasa del {} al {} %.".format(num(round(_f(was), 1)), num(round(_f(now), 1)))
        s = _told(s, me)
        m = re.match(r"^(En el Cabildo, .+? propone|El Cabildo aprueba la moción de .+? \((\d+) a (\d+)\)|El Cabildo rechaza la moción de .+?"
                     r"|Con el Cabildo nuevo decae la moción de .+?, que ya no tiene asiento|El Gobernador veta lo que aprobó el Cabildo): (.+)\.$", s)
        if m:                                                    # a motion: its text after the colon, and the count in words
            head = re.sub(r" \(\d+ a \d+\)$", ", {} a {}".format(units(m[2], "votos"), m[3]), m[1]) if m[2] else m[1]
            s = "{} {}.".format(head, _motion_es(m[4])) if head.endswith("propone") else "{}: {}.".format(head, _motion_es(m[4], True))
        s = re.sub(r"\b(tasa del Cabildo sobre) (" + _NAMES + r")\b", lambda k: "{} {}".format(k[1], el(k[2])), s)
        s = re.sub(r"\(el gasto en (\w+)\)", lambda k: "(el gasto en {})".format(SPEND_ES.get(k[1], k[1])), s)
        if me:
            s = re.sub(r"\bla oferta de " + re.escape(me) + r"\b", "tu oferta", s)
        out.append(_yours(s, me))
    return out


_PAST = [("le pides", "le pediste"), ("le ofreces", "le ofreciste"), ("te pide", "te pidió"), ("te ofrece", "te ofreció"), ("te propone", "te propuso"),
         ("quiere comprarte", "quiso comprarte")]


# The pair ledger's notes (c1600/systems/politics.py, relation_counts): the engine's note, what the seat did, what the other did.
_ACTS = [(r"^regaló {n} pesos$", "le regalaste {n}", "{who} te regaló {n}"),
         (r"^prestó {n} \(crédito de la plaza\)$", "le prestaste {n} (crédito de la plaza)", "{who} te prestó {n} (crédito de la plaza)"),
         (r"^saldó su deuda #\d+$", "saldaste tu deuda", "{who} saldó su deuda contigo"),
         (r"^quebró debiendo {n}$", "quebraste debiéndole {n}", "{who} quebró debiéndote {n}"),
         (r"^perdonó {n}$", "le perdonaste {n}", "{who} te perdonó {n}"),
         (r"^reclamó {n} ante el Gobernador$", "le reclamaste {n} ante el Gobernador", "{who} te reclamó {n} ante el Gobernador"),
         (r"^lo denunció por contrabando$", "lo denunciaste por contrabando", "{who} te denunció por contrabando"),
         (r"^lo denunció en falso$", "lo denunciaste en falso", "{who} te denunció en falso"),
         (r"^votó por él en el Cabildo$", "le diste tu voto en el Cabildo", "{who} te dio su voto en el Cabildo"),
         (r"^quebró$", "tu casa quebró", "{who} quebró"),
         (r"^mandó averiguar sus libros$", "mandaste averiguar sus cuentas", "se supo que {who} mandó averiguar tus cuentas"),
         (r"^emparentó por matrimonio \(dote {n}\)$", "emparentaste con su casa por matrimonio (dote de {n})", "{who} emparentó con tu casa por matrimonio (dote de {n})")]
# The same for what a house did in a guild both are in: the engine's note names the good by its id.
_GUILD_ACTS = [(r"^vendió bajo la postura del gremio de (.+)$", "vendiste por debajo del precio mínimo del gremio {g}", "{who} vendió por debajo del precio mínimo del gremio {g}"),
               (r"^salió del gremio de (.+)$", "saliste del gremio {g}", "{who} salió del gremio {g}"),
               (r"^fue expulsado del gremio de (.+)$", "te expulsaron del gremio {g}", "a {who} la expulsaron del gremio {g}")]
_ANSWERED = {"concedió": "concediste", "concedió en parte": "concediste en parte", "denegó": "denegaste"}


def history_es(text: Any, mine: bool, other: str, me: str = "") -> str:
    """One line of the record between the seat's house and another, as the page of that house tells it (_history)."""
    return polish(floor_es(_history(text, mine, other, me)))


def _history(text: Any, mine: bool, other: str, me: str = "") -> str:
    """One line of the record between the seat's house and another ("prestó 300 al 5%", "ofreció BORROW 300 pesos al
    5% por vuelta, a 8 vueltas", "entró en gremio de clothing con Casa Aguirre"), as the page of that house tells it:
    "Minas del Chocó te prestó 300 pesos (15 pesos de réditos por vuelta)", "le pediste 300 pesos prestados, ...".
    `mine`: the seat's house did it."""
    t = str(text or "").strip()
    m = re.match(r"^prestó {n} al {n} ?%$".replace("{n}", _N), t)
    if m:
        cost = "{} ({} de réditos por vuelta)".format(pesos(_f(m[1])), pesos(round(_f(m[1]) * _f(m[2]) / 100.0, 2)))
        return "le prestaste " + cost if mine else "{} te prestó {}".format(other, cost)
    m = re.match(r"^ofreció (.+)$", t)
    if m:
        said = terms_es(m[1], "mine" if mine else "theirs", me, other)
        for now, then in _PAST:
            if said.startswith(now):
                return then + said[len(now):] if mine else "{} {}{}".format(other, then, said[len(now):])
    m = re.match(r"^(aceptó|rechazó|no pudo cumplir|dejó sin respuesta) la oferta \((.+)\)$", t)
    k = _TERMS[0][0].match(m[2]) if m and m[1] in ("aceptó", "rechazó") else None
    if k:                                                    # a loan answered: who lends to whom, said outright
        n, cost, yes = pesos(_f(k[2])), _loan(k[2], k[3], k[4]), m[1] == "aceptó"
        lends = k[1] == "BORROW"                             # the one who answers a request lends; the one who answers an offer borrows
        if mine:
            return (("aceptaste prestarle {}{}" if yes else "no quisiste prestarle los {} que te pedía") if lends else
                    ("aceptaste los {} que te ofrecía prestados{}" if yes else "no quisiste los {} que te ofrecía prestados")).format(n, cost if yes else "")
        return (("{} aceptó prestarte {}{}" if yes else "{} no quiso prestarte los {} que le pedías") if lends else
                ("{} aceptó los {} que le ofrecías prestados{}" if yes else "{} no quiso los {} que le ofrecías prestados")).format(other, n, cost if yes else "")
    if m:                                                    # an answer to the other party's offer
        what = terms_es(m[2], "", me, other)
        you = {"aceptó": "aceptaste", "rechazó": "rechazaste", "no pudo cumplir": "no pudiste cumplir", "dejó sin respuesta": "dejaste sin respuesta"}[m[1]]
        return "{} su oferta: {}".format(you, what) if mine else "{} {} tu oferta: {}".format(other, m[1], what)
    m = re.match(r"^entró en gremio de (\S+) con (.+)$", t)
    if m:
        return ("entraste con {} en el gremio {}" if mine else "{} entró contigo en el gremio {}").format(other, de(good(m[1])))
    for pat, i, they in _GUILD_ACTS:
        m = re.match(pat, t)
        if m:
            return (i if mine else they).format(who=other, g=de(good(m[1])))
    m = re.match(r"^pidió (.+)$", t)
    if m:                                                    # a petition: the other party is the Governor
        return "le pediste {}".format(terms_es(m[1])) if mine else "{} te pidió {}".format(other, terms_es(m[1]))
    m = re.match(r"^(concedió|concedió en parte|denegó) la petición \((.+)\)$", t)
    if m:
        return "{} su petición: {}".format(_ANSWERED[m[1]], terms_es(m[2])) if mine else "{} {} tu petición: {}".format(other, m[1], terms_es(m[2]))
    for pat, i, they in _ACTS:                               # what one did to the other: the engine's "lo" is the other house
        m = re.match(pat.replace("{n}", _N), t)
        if m:
            return (i if mine else they).format(who=other, n=pesos(_f(m[1])) if m.groups() else "")
    return _yours("{} {}".format("tu casa" if mine else other, _told(t, me)), me) if not mine else "tu casa " + _yours(_told(t, me), me)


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
        out.append("Falta {} en la ciudad: otras obras necesitan {} y {}. La obra puede tardar más.".format(m, want, "hay " + have if int(have) else none_of(m)))
    return out


def _m(pattern: str, note: str):
    return re.search(pattern, note)


def card(example: Dict[str, Any], note: str, others: List[str], me: str = "") -> Dict[str, Any]:
    """One card from one help line. others: the other houses, for the choices that name a house; me: the seat's own
    house, which a list of candidates says as "tu casa"."""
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
            c["facts"] = ["Ahora vendes a {} pesos.".format(_p(m[1])), "La ciudad admite de {} a {} pesos.".format(_p(m[4]), _p(m[5])),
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
        c.update(group="taller", title="Tomar brazos " + en(where), what="Más brazos hacen más y cobran más jornales.")
        m = _m(r"(\d+) of (\d+) hands; at most (\d+) per order", note)
        field("n", "Tomar", "brazos", 1)
        if m:
            c["field"]["max"] = int(m[3])
            c["facts"] = ["Ahora tiene {} brazos de {}.".format(m[1], m[2]), "No más de {} por orden.".format(m[3])]
        else:
            miss()
    elif v == "FIRE":
        c.update(group="taller", title="Despedir brazos " + en(where), what="Menos brazos cobran menos jornales y hacen menos.")
        field("n", "Despedir", "brazos", 1)
        c["read"] = "any of your buildings" in note
    elif v == "STOCK":
        c.update(group="taller", title="Comprar " + g, what="Tu casa compra en la plaza lo que falte para tener siempre esta cantidad en almacén.")
        field("level", "Tener siempre", "de " + g + " en almacén", 0)
        c["field"]["say"] = "tener {}"
        m = _m(r"now ([\d.]+)", note)
        c["facts"] = (["Ahora hay {} en almacén.".format(num(m[1]))] if m else []) + (
            ["Tope: {} pesos la pieza.".format(_p(o["max_price"]))] if o.get("max_price") is not None else [])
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
            c["risk"] = ["Tu género se vende el último. Si te descubren, la multa es {} veces lo que cobraste de más.".format(num(m[3]))]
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
                 what="Su deuda contigo está vencida: reclamas ante el Gobernador, que puede embargar a esa casa para pagarte o no hacerlo.")
        c["read"] = "overdue" in note
    elif v == "FORGIVE":
        c.update(group="dinero", title="Perdonar la deuda de " + str(o.get("house")), what="Borras lo que te debe.")
        c["read"] = "writes off" in note
    elif v == "GIFT":
        c.update(group="favor", title="Hacer un regalo", what="Un regalo en privado: gana el favor del Gobernador o mejora cómo te mira una casa.")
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
                c["facts"] = ["Se admiten pujas de {} a {} pesos.".format(_p(m[6]), _p(m[7])),
                              ("Puja más baja: {} pesos{}.".format(_p(m[9]), " (la tuya)" if m[10] else "") if m[9] else "Aún nadie ha pujado."),
                              "Se cierra en la vuelta {}.".format(m[11])] + (["En la estación seca vale {} veces.".format(num(m[4]))] if m[4] else [])
                c["risk"] = ["Te obliga a entregar unas {} de {} por vuelta; si no, pagas multa.".format(m[5], ga)]
            else:
                miss()
    elif v == "SMUGGLE":
        c.update(group="sombra", title="Entrar {} de contrabando".format(g), what="Entras {} sin registro, al precio de fuera y sin pagar aduana.".format(g))
        field("n", "Entrar", "piezas", 1)
        m = _m(r"(\d+)% caught", note)
        c["risk"] = ["De cada 100 veces, {} te descubren: pierdes la carga y pagas multa.".format(m[1])] if m else []
        try:                                             # what a denunciation costs afterwards: the rule's own figures
            from c1600.systems import politics as _pol
            c["field"]["max"] = int(_pol._cfg("SMUGGLE_MAX_QTY"))
            c["facts"] = ["No más de {} por desembarco.".format(units(c["field"]["max"], "piezas"))]
            c["risk"].append("Durante {} cualquier casa puede denunciarte: el Gobernador decomisa de tu almacén hasta lo que entraste y te multa con {} lo que pagaste.".format(
                turns(int(_pol._cfg("SMUGGLE_MEMORY"))), "{} veces".format(num(_pol._cfg("SMUGGLE_FINE_MULT"))) if float(_pol._cfg("SMUGGLE_FINE_MULT")) != 1 else "otro tanto de"))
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
            choose(["house"], "a", [{"value": h, "label": "{} (vendió {})".format(h, units(q, "piezas"))} for h, q in sold], o.get("house"))
            c["facts"] = ["Si vende por encima de la tasa, paga de multa {} veces lo que cobró de más, y tú ganas honra.".format(num(m[1]))]
        else:
            miss()
    elif v == "STAND":
        c.update(group="cabildo", title="Presentarse a regidor", what="Si te presentas, tu casa sigue de candidata a regidor en cada elección hasta que la retires.")
        m = _m(r"election turn (\d+)", note)
        c["facts"] = (["Elección en la vuelta {}.".format(m[1])] if m else []) + (
            ["La cabeza de tu casa quiere un oficio: sin presentarse no hay asiento."] if "wants an office" in note else [])
        d = _m(r"a seat may move a price cap(?: on what you buy: (.+))?$", note)
        if d:
            dear = ["{} (en la plaza, a {} pesos; precio habitual, {} pesos)".format(good(a), _p(b), _p(u)) for a, b, u in re.findall(r"(\w+) \(plaza ([\d.]+), usual ([\d.]+)\)", d[1] or "")]
            c["facts"].append("Con asiento podrás proponer tasas" + (" sobre lo que compras: " + ", ".join(dear) if dear else "") + ".")
        c["read"] = bool(m)
    elif v == "WITHDRAW":
        c.update(group="cabildo", title="Retirar la candidatura", what="Si la retiras, dejas de presentarte al Cabildo, en esta elección y en las siguientes.")
    elif v == "VOTE":
        c.update(group="cabildo", title="Votar a un regidor", what="Das tu voto en la elección del Cabildo.")
        m = _m(r"candidates: (.+)$", note)
        if m:
            cands = m[1].split(", ")
            pick = o.get("house") if o.get("house") in cands else None
            choose(["house"], "a", [{"value": h, "label": "tu casa" if me and h == me else h} for h in cands], pick)
            if "you stand" in note:
                c["facts"] = ["Te presentas: el voto por tu propia casa cuenta."]
        else:
            miss()
    elif v in ("AYE", "NAY"):
        c.update(group="cabildo")
        m = _m(r"motion #(\d+) by (.+?): (.+)$", note)
        if m:
            c["title"] = "Votar tu moción" if me and m[2] == me else "Votar la moción de {}".format(m[2])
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
            c["facts"] = ["En la plaza, a {} pesos.".format(_p(m[2])), "La tasa puede ir de {} a {} pesos.".format(_p(m[3]), _p(m[4]))]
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
            c.update(group="cabildo", title="Proponer que el Cabildo pida otra alcabala",
                     what="Propones que el Cabildo pida al Gobernador esta alcabala. Si se aprueba, el Gobernador la atiende antes que la petición de cualquier casa.")
            m = _m(r"alcabala, now ([\d.]+)%", note)
            c["facts"] = ["La alcabala está ahora al {} %.".format(num(m[1]))] if m else []
            c["read"] = bool(m)
    else:
        c.update(title="Otra orden", what="El escribano aún no sabe explicar esta orden.", read=False)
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
    """What a loan between houses costs, never as a bare rate (docs/view/SEAT_WORDS.md, rule 4): ", con 10 pesos de
    réditos por vuelta, a devolver en 8 vueltas (unos 280 pesos en total)" (_loan); "" where a figure is missing."""
    try:
        return _loan(amount, rate, n)
    except (TypeError, ValueError):
        return ""


def letter_words(m: Dict[str, Any], good_name: str = "") -> str:
    """A letter sent, in a person's words (_letter); the person's own words in a plain letter are left as written."""
    w = _letter(m, good_name)
    return w if str(m.get("kind") or "").upper() == "SAY" else polish(w)


def letter_result(message: str) -> str:
    """What the gates said of a letter, without the letter's own sentence a second time: the page prints the letter
    beside it ("Minas del Chocó recibe tu carta: le pides..." -> "Minas del Chocó recibe tu carta.")."""
    s = re.sub(r"^(.+? recibe tu carta): .*$", r"\1.", str(message or ""))
    s = re.sub(r"^Mandas averiguar las cuentas de .+ por (.+?)\.$", r"Cuesta \1.", s)
    return re.sub(r"^Tu carta va al? .+\.$", "Enviada.", s)


def _letter(m: Dict[str, Any], good_name: str = "") -> str:
    """A letter sent, in a person's words: "A Bodega Castillo: «Hola»", "A Minas del Chocó: le pides 200 pesos prestados,
    con 10 pesos de réditos por vuelta, ...".  `m` is the message as the orders layer takes it (kind, to, words, terms,
    ref).  The one place a letter of the seat's is put into words: the chip, the scribe, the report and the book of
    orders all read it (the page asks /api/seat/words)."""
    kind, who, t = str(m.get("kind") or "").upper(), str(m.get("to") or ""), m.get("terms") or {}
    to = a_(who)[:1].upper() + a_(who)[1:]                    # "A Minas del Chocó", "Al Gobernador"
    if kind == "SAY":
        return "{}: «{}»".format(to, str(m.get("words") or "").strip())
    if kind == "SPY":
        return "Mandas averiguar las cuentas de {}".format(who)
    if kind in ("ACCEPT", "REJECT"):
        return "{} una oferta".format("Aceptas" if kind == "ACCEPT" else "Rechazas")
    v = str(t.get("verb") or "").upper()
    if v == "GREMIO":
        return "{}: le ofreces un gremio {} con precio mínimo de {} pesos".format(to, de(good(t.get("good")) or good_name), _p(t.get("floor")))
    if v in ("LOAN", "BORROW"):
        return "{}: {} {} prestados{}".format(to, "le ofreces" if v == "LOAN" else "le pides", pesos(t.get("amount")), loan_cost(t.get("amount"), t.get("rate"), t.get("turns")))
    if v == "MARRY":
        mine = t.get("son_of") and t.get("son_of") != who
        return "{}: {} con dote de {}".format(to, "le pides la mano de su hija para tu hijo," if mine else "le ofreces la mano de tu hija para su hijo,", pesos(t.get("dowry")))
    if v in ("BUY", "SELL"):
        return "{}: le ofreces {} {} de {} a {} pesos la pieza".format(to, "comprarle" if v == "BUY" else "venderle", num(t.get("qty")), good(t.get("good")), _p(t.get("price")))
    return "Carta {}".format(a_(who)) if who else "Carta"


def _key(order: Dict[str, Any]) -> str:
    return "{}:{}".format(order.get("verb"), json.dumps({k: v for k, v in order.items() if k in ("good", "where", "house", "obra", "n")}, sort_keys=True))


def said(order: Dict[str, Any], help_lines: Optional[List[str]], me: str = "") -> str:
    """An order sent, in the cards' words: "Precio de la ropa · -10 %", "Hacer un regalo · 40 pesos · a Minas del Chocó"."""
    return told(order, help_lines, None, me)["words"] or str(order.get("verb"))


def told(order: Dict[str, Any], help_lines: Optional[List[str]], rooms: Optional[List[Dict[str, Any]]] = None, me: str = "") -> Dict[str, Any]:
    """An order sent, for the seat's follow-up (docs/view/SEAT_STORY_PLAN.md, T3): its words as `said` gives them, its
    verb, and the sheet it was given on (`tab`, `sub`), so that sheet can say next turn what came of it. An order no
    card stands for (a letter's answer) has no words here and no sheet."""
    v = order.get("verb")
    out = {"words": "", "verb": str(v or ""), "tab": "", "sub": ""}
    if not v:
        return out
    deck = cards(help_lines, [], rooms, me)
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
        elif val is not None and c["verb"] == "PROBANZA" and not float(val):
            out.append("sin pagar a los testigos")
        elif val is not None and str(f["after"]).startswith("pesos") and (f.get("step") or 1) < 1:
            out.append("{} {}".format(_p(val), f["after"]))          # a price: always with its two decimals
        elif val is not None:
            out.append(units(val, f["after"]))
    if ch:
        val = order
        for k in ch["path"]:
            val = (val or {}).get(k) if isinstance(val, dict) else None
        lab = next((o["label"] for o in ch["options"] if o["value"] == val), val)
        if lab and c["verb"] == "VOTE":
            out = ["Votar a {}".format(lab)]
        elif lab and ch["path"] != ["verb"]:
            out.append(a_(lab) if ch["label"] == "a" else (ch["label"] + " " if ch["label"] else "") + str(lab))
        elif ch["path"] == ["verb"]:
            out.append(lab)
    if order.get("max_price") is not None and order.get("max_price") != c["order"].get("max_price"):
        out.append("tope {} pesos".format(_p(order["max_price"])))     # the input's ceiling, when the person moved it
    return " · ".join(out)


def cards(help_lines: Optional[List[str]], others: List[str], rooms: Optional[List[Dict[str, Any]]] = None, me: str = "") -> List[Dict[str, Any]]:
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
        out.append(card(order, t[end:].strip(), others, me))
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
