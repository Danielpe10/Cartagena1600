# -*- coding: utf-8 -*-
"""The guard over the seat's words (Daniel, 2026-12-27, after the third words review:
docs/archive/reviews/2026-12/2026-12-27_c16-ux_seat-words-r3.md; the standard: docs/view/SEAT_WORDS.md).

The seat writes its Spanish by matching the engine's sentences and rewriting them (c1600/server/seat_cards.py:
person, chronicle, history_es, deed_es, note_es).  That holds only while every sentence the engine can write is
known, and each pass of the words a swapped word landed beside the wrong article or a new sentence slipped past.  So
this test gathers every result, refusal, chronicle and record line the engine can hand the seat, sends each through
the seat's rewriting, and fails on a short list of bad forms (BAD, below: a new form is one line).

The lines are gathered two ways:
  * from the engine's source: every string template of c1600/orders/agent_actions.py, c1600/systems/*.py and
    c1600/sim/chronicle.py, filled with plausible values (every good, one and many, the seat's own house, the
    Governor and the Cabildo as a party);
  * from a played game: a few turns of the 1586 start with the rule houses, where each house's open orders go through
    the gates, and the chronicle, the record and the seat's own screen are read as they come.

A line the view cannot put right is in ALLOW with its reason; a template the seat never reads is in FOR_THE_MODEL or
NOT_THE_SEATS with its reason.  Nothing is skipped in silence: the test counts what it gathered and fails if the count
falls."""
import ast
import glob
import json
import os
import re
import shutil
import string
import subprocess
import sys

import pytest

from c1600.server import seat_cards, seat_sheets

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ME, OTHER, THIRD = "Casa Aguirre", "Minas del Chocó", "Rancho del Norte"
CTX = {"works": {"sastrería": {"kind": "repair", "left": 1}}}
SOURCES = ("c1600/orders/agent_actions.py", "c1600/sim/chronicle.py", "c1600/systems/*.py")

# ---- The bad forms: (name, pattern, a line that must be caught).  A new form is one line. -------------------------------
BAD = [
    ("«de el», «a el»", r"\b(?:[Dd]e|[Aa]) el [a-záéíóúñ]", "pasa de el precio"),
    ("«de El Gobernador», «a El Cabildo»", r"\b(?:[Dd]e|[Aa]) El (?:Gobernador|Cabildo)\b", "la petición de El Cabildo"),
    ("«de la precio»", r"\bla precio\b", "por debajo de la precio mínimo"),
    ("«precio mínimo máxima»", r"\bprecio mínimo máxim", "el precio mínimo máxima del Cabildo"),
    ("«postura»", r"\b[Pp]osturas?\b", "con postura de 30 pesos"),
    ("1 with a plural", r"(?<![\d.,])1 (?:vueltas|piezas|pesos|brazos|veces|casas|órdenes|cartas|puntos)\b", "hace 1 vueltas"),
    ("a decimal point", r"\d\.\d(?!\d\d(?!\d))", "a 2.75 la pieza"),          # "24.650" is the thousands' full stop
    ("a hyphen for the minus sign", r"(?<![\w.,])-\d", "-20 puntos"),
    ("«%» with no space", r"\d%", "al 5% por vuelta"),
    ("a raw id", r"\b[a-z]+(?:_[a-z]+)+\b", "20 de raw_cotton"),
    ("an id's mark", r"#\d", "la moción #3"),
    ("a verb code in capitals", r"\b[A-ZÁÉÍÓÚÑ]{3,}\b", "pida al Gobernador: TAX 3 %"),
    ("«PoE»", r"\bPoE\b", "30 PoE"),
    ("the usted form", r"\b(?:usted|espere|agrándelo|use)\b", "espere respuesta"),
    ("a doubled word", r"(?i)\b([a-záéíóúñ]{2,}) \1\b", "piedra coralina coralina"),
    ("English", r"\b(?:the|your|you|of|and|with|turns?|fined|breaks|floor|guild|houses?|not|from|this|that|will|would|such|play)\b",
     "breaks the guild floor: fined"),
    ("the seat's own house by its name", re.escape(ME), "Casa Aguirre propone"),
]
# Only where the line is the seat's own (person): what is "su" there is the player's.
BAD_MINE = [
    ("«su» before the seat's own building", r"\b[Ss]us? (?:{})\b".format("|".join(sorted(
        re.escape(n) for n in seat_cards.ARTICLES if n not in seat_cards.GOOD_ES.values() and n not in ("paja", "madera", "piedra")))),
     "su sastrería no está dañada"),
]


def _gender_forms():
    """An article of the wrong gender or number before a name of the seat's table (seat_cards.ARTICLES)."""
    wrong = {"el": "la|las|los|una|unas", "la": "el|del|al|los|las|un|unos", "los": "el|la|las|del|al|un|una", "las": "el|la|los|del|al|un|una"}
    out = []
    for a, bad in wrong.items():
        names = sorted((re.escape(n) for n, x in seat_cards.ARTICLES.items() if x == a), key=len, reverse=True)
        out.append(("the wrong article before a name that takes «{}»".format(a), r"\b(?:{}) (?:{})\b".format(bad, "|".join(names)),
                    {"el": "la pan", "la": "del ropa", "los": "el cigarros", "las": "los herramientas"}[a]))
    return out


def _english_goods():
    """A good under its English id's words ("fresh fish"), where Spanish calls it otherwise."""
    words = sorted({k.replace("_", " ") for k, es in seat_cards.GOOD_ES.items() if k.replace("_", " ") != es and not es.startswith(k.replace("_", " ") + " ")},
                   key=len, reverse=True)
    return [("a good's English name", r"\b(?:{})\b".format("|".join(re.escape(w) for w in words)), "tasa de fresh fish")]


FORMS = BAD + _gender_forms() + _english_goods()

# ---- What is not gathered, and why ---------------------------------------------------------------------------------
# Functions that write for the model, in English: the briefing and the help lines.  The seat reads them only through
# the cards (seat_cards.card, held by tests/view/test_seat_cards.py) and the sheets from data (seat_sheets).
FOR_THE_MODEL = re.compile(r"(?:_open$|^orders_open$|^messages_open$|lines_for$|_lines?$|^lines$|^options$|^project$|^buildings_table$|^order_text$"
                           r"|^partners$|^decision_schema$|^__repr__$|^phrase$|^_pair_parts$|^intel_parts$|^_named$|^words$|^_what$|^censo_text$"
                           r"|^_queue_note$|^would_pass$|^summary$)")
MODEL_KEEP = {"chronicle_lines"}                       # ...but these, named alike, are the chronicle's own
# Templates the seat's house can never be handed, by file or file:function.
NOT_THE_SEATS = {
    "governor.py": "the rule Governor's own diary of the turn, printed to the console",
    "fleet.py": "the fleets' console log", "world.py": "the sea routes' console log", "market.py": "the market's console log",
    "town.py": "the town's console log", "trade_policy.py": "the Governor's policy summary, for the old game page",
    "prologo.py": "the prologue's own text, read on the page of the prologue", "cards.py": "the event cards' keys",
    "agent_actions.py:_govern": "an order of the Governor's: the seat is never the Governor",
    "agent_actions.py:_gov_politics": "an order of the Governor's", "agent_actions.py:_veto": "an order of the Governor's",
    "agent_actions.py:_answer_request": "an order of the Governor's", "agent_actions.py:_decide_request": "the Governor's answer, told to the seat by the chronicle's own line",
    "agent_actions.py:_revoke_building": "an order of the Governor's", "agent_actions.py:rule_governor": "the rule Governor's orders, as text for the gates",
    "agent_actions.py:parse_action": "the model's free text, parsed",
    "agent_actions.py:_parse_terms": "the model's free text, parsed", "agent_actions.py:_claims_from_json": "a claim's shape: the seat's letters carry none",
    "agent_actions.py:_claims": "a claim in a letter: the seat's letters carry none",
    "agent_actions.py:rule_house_orders": "the rule houses' orders, as text for the gates", "agent_actions.py:rule_house_answers": "the rule houses' answers, as text for the gates",
    "agent_actions.py:cabildo_step": "the rule houses' motions, as text for the gates", "agent_actions.py:city_grants_step": "the rule Governor's grant, as text for the gates",
    "agent_actions.py:fiel_turn": "the rule fiel's order, as text for the gates", "agent_actions.py:rule_house_founds": "the rule houses' orders, as text for the gates",
    "agent_actions.py:rule_house_debts": "the rule houses' orders, as text for the gates", "agent_actions.py:rule_house_marriages": "the rule houses' letters, as text for the gates",
    "agent_actions.py:rule_house_probanzas": "the rule houses' orders, as text for the gates", "agent_actions.py:censo_turn": "the rule houses' bids, as text for the gates",
    "muralla.py:rule_bids": "the rule houses' bids, as text for the gates", "agent_actions.py:_works_words": "a parser's padding", "agent_actions.py:_place_word": "a parser's pattern",
    "agent_actions.py:settle_bankrupt": "the credit step's line for the engine's console; the seat is told by the chronicle's «Quiebra ...»",
    "agent_actions.py:": "the verbs' help for the model and the parser's word lists (module level)",
    "obras.py:rule_houses": "the rule houses' orders, as text for the gates", "obras.py:start_1586": "a key",
    "intel.py:terms_text": "an offer of news for sale: the seat's page offers none and reads its terms through terms_es",
    "intel.py:check": "a claim's gate: the seat's letters carry no claim", "intel.py:sell": "news for sale: not on the seat's page",
    "intel.py:phrase_es": "a claim, told only inside the record's line of an audit",
    "messages.py:terms_text": "an offer's terms, for the model: the seat reads them through terms_es (tests/view/test_seat_words.py)",
    "residencia.py": "the juicio de residencia: the Governor's own trial, told on the spectator's page",
    "laurels.py:": "handled apart: the deeds' words go through seat_cards.deed_es (below)",
    "character.py:": "the heads' traits and wants, as keys and English notes for the model",
    "people.py:": "the tempers' keys", "agua.py:": "the tempers' keys", "politics.py:": "names of the Crown's chests", "cabildo.py:": "the offices' names, shown from data",
    "relations.py:": "the record's keys",
}
# ---- What the view cannot put right: (pattern over the engine's line, the form or "" for any, why) ----------------------
ALLOW = [
    (r"^(?:Fire at the Aduana|War Rumour with England|Governor's Visita)\.?$", "", "an event's key in chronicle.WORLD_ES: the chronicle shows its Spanish line, gathered beside it"),
    (r"^(?:water|goods) (?:taken|sold) by the ", "", "a note in the money ledger (who was paid, for what): for the audit, never on a screen"),
]


def _skipped(fname, func):
    if fname in NOT_THE_SEATS or "{}:{}".format(fname, func) in NOT_THE_SEATS:
        return True
    return bool(func and func not in MODEL_KEEP and FOR_THE_MODEL.search(func))


# ---- Gathering from the source ---------------------------------------------------------------------------------------
def _templates(node):
    """[(template, [the source of each argument])] that a string expression may give: a literal, a literal's .format(),
    either arm of a choice, two of them joined."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [(node.value, [])]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        args = [ast.unparse(a) for a in node.args] + ["{}={}".format(k.arg, ast.unparse(k.value)) for k in node.keywords if k.arg]
        return [(t, args) for t, _ in _templates(node.func.value)]
    if isinstance(node, ast.IfExp):
        return _templates(node.body) + _templates(node.orelse)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _templates(node.left), _templates(node.right)
        return [(a + b, x + y) for a, x in left for b, y in right] if left and right else left or right
    return []


def source_templates():
    """Every string template of the engine's files that the seat may be handed: [(file, line, function, template, args)]."""
    out, seen = [], set()
    files = [f for pat in SOURCES for f in sorted(glob.glob(os.path.join(ROOT, pat)))]
    for path in files:
        fname = os.path.basename(path)
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        owner, inner = {}, set()
        for fn in ast.walk(tree):                                # each node's innermost function
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(fn):
                    if n is not fn:
                        owner[n] = fn.name                       # the walk goes outside in: the last to claim a node is the innermost
        for top in ast.walk(tree):                               # a part of a larger template is not a template of its own
            got = _templates(top) if isinstance(top, (ast.Call, ast.BinOp, ast.IfExp)) else []
            if got:
                inner.update(n for n in ast.walk(top) if n is not top)
        docs = {n.body[0].value for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module, ast.AsyncFunctionDef))
                and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
        for node in ast.walk(tree):
            if node in inner or node in docs or isinstance(node, ast.JoinedStr):
                continue
            func = owner.get(node, "")
            if _skipped(fname, func):
                continue
            for t, args in _templates(node):
                words = re.findall(r"[a-záéíóúñ]{2,}", re.sub(r"\{[^}]*\}", " ", t))
                if " " not in t.strip() or len(words) < 2 and not (words and "{" in t) or (fname, t) in seen:   # a key, a mark, a number's form: not a sentence
                    continue
                seen.add((fname, t))
                out.append((fname, getattr(node, "lineno", 0), func, t, args))
    return out


_GOODS = sorted(seat_cards.GOOD_ES)
_TEXTS = ["TAX 3%", "tasa de fresh fish a 2.75 la pieza", "tasa de ropa a 27 la pieza", "romper el gremio de ropa",
          "proponer a Bodega Castillo para licencia de comercio", "que la ciudad pida al Gobernador: TAX 3%",
          "GREMIO clothing postura 32", "BORROW 300 pesos al 5% por vuelta, a 8 vueltas"]
_PLACES = ["sastrería", "trapiche"]
_HOUSES = [OTHER, THIRD, ME, "El Gobernador", "El Cabildo"]


def _choices(arg):
    """The words an argument chooses among, where the code spells them out: "sí" if ... else "no", {"granted": "concede",
    ...}[k], verb or "hace".  [] where it does not."""
    try:
        node = ast.parse(arg, mode="eval").body
    except SyntaxError:
        return []
    out = []

    def take(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n.value)
        elif isinstance(n, ast.IfExp):
            take(n.body), take(n.orelse)
        elif isinstance(n, ast.BoolOp):
            for v in n.values:
                take(v)
        elif isinstance(n, ast.Subscript) and isinstance(n.value, ast.Dict):
            for v in n.value.values:
                take(v)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and isinstance(n.func.value, ast.Dict):
            for v in n.func.value.values:
                take(v)
    take(node)
    return list(dict.fromkeys(out))


def _own_words(arg):
    """Whether an argument writes words of its own (" y {} más".format(n), "s" if n != 1 else ""): a string in it that
    is not a key (e["from"], d.get("house"))."""
    try:
        node = ast.parse(arg, mode="eval").body
    except SyntaxError:
        return bool(re.search(r"""['"]""", arg))
    keys = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Subscript):
            keys.update(id(c) for c in ast.walk(n.slice))
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "pop", "setdefault") and n.args:
            keys.update(id(c) for a in n.args for c in ast.walk(a))
    return any(isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in keys for n in ast.walk(node))


def _slot(arg, spec, fname):
    """What kind of value a template's field takes, from the code that fills it."""
    a = arg.lower()
    if spec and spec[-1] in "fgde%":
        return "num"
    if _choices(arg):
        return "choice"
    if ".join(" in a:
        return "names" if re.search(r"house|name|alc|stood|\bms\b|\bout\b|new", a) else "tail"
    if _own_words(arg):
        return "tail"                                    # a clause of its own, put after the sentence: left out here
    if re.fullmatch(r"(?:\w+\.)?[A-Z][A-Z0-9_]+", arg.strip()) or "_cfg(" in arg:
        return "num"
    if "label(" in a:
        return "good_brain"
    if "_g(" in a or (fname == "chronicle.py" and "good" in a):
        return "good_chronicle"
    if re.search(r"terms_text|text|why|msg|\bwhat\b|note", a):
        return "text"
    if re.search(r"good|resource|\buses\b|\bmakes\b|\bmat\b", a):
        return "good_id"
    if re.search(r"turn|due|until|len\(|count|\bleft\b|qty|amount|price|floor|\bcap\b|rate|pct|cost|\bfee\b|gold|cash|workers|hands|ayes|nays|\bn\b|\bid\b|\bref\b|acta|votes|stretch|years?|age", a):
        return "num"
    if re.search(r"where|place|_name\(|kind|building|\bb\b", a):
        return "place"
    if re.search(r"house|name|\bby\b|\bto\b|frm|from|who|lender|debtor|borrower|target|seller|buyer|other|winner|holder|about|groom|bride|voter|owner|member|cand|\bh\b|fiel|heir|head|stood|alc", a):
        return "house"
    return "num"


def _good_word(kind, g):
    if kind == "good_brain":                             # the table the orders layer names a good from in a result
        return seat_cards.OTHER_NAMES["brain"].get(g, g.replace("_", " "))
    if kind == "good_chronicle":
        return seat_cards.OTHER_NAMES["chronicle"].get(g, g.replace("_", " "))
    return g


def _fill(t, kinds, pick):
    """The template with a value in each field; `pick(i, kind)` gives the i-th field's value."""
    out, i = "", 0
    for lit, field, spec, _conv in string.Formatter().parse(t):
        out += lit
        if field is None:
            continue
        v = pick(i, kinds[i])
        try:
            out += format(v, spec or "")
        except (ValueError, TypeError):
            out += format(3.0 if isinstance(v, str) else v, spec or "") if spec else str(v)
        i += 1
    return out


def lines_of(fname, t, args):
    """A template's lines: one with many of each thing, one with one of each, one for every good it names, one for each
    party it names as the seat's own house, the Governor and the Cabildo, and one for each text it carries."""
    fields = [(f, s) for _l, f, s, _c in string.Formatter().parse(t) if f is not None]
    named = {a.split("=", 1)[0]: a for a in args if re.match(r"^\w+=", a)}
    pos = [a for a in args if not re.match(r"^\w+=", a)]
    kinds, srcs = [], []
    for i, (f, s) in enumerate(fields):
        src = named.get(f, f) if f and not f.isdigit() else pos[int(f)] if f.isdigit() and int(f) < len(pos) else pos[i] if i < len(pos) else ""
        src = src.split("=", 1)[1] if re.match(r"^\w+=", src) else src
        kinds.append(_slot(src, s, fname))
        srcs.append(src)
    houses = [i for i, k in enumerate(kinds) if k == "house"]

    def base(i, k, many=True, good="clothing", text=_TEXTS[1], place=_PLACES[0], who=None, pick=None):
        if k == "num":
            spec = fields[i][1] or ""
            return (0.03 if many else 0.01) if spec.endswith("%") else (12.5 if many else 1.0) if spec and spec[-1] in "fge" else (3 if many else 1)
        if k.startswith("good"):
            return _good_word(k, good)
        if k == "text":
            return text
        if k == "place":
            return place
        if k == "choice":
            return (pick or {}).get(i, _choices(srcs[i])[0])
        if k == "tail":
            return ""
        if k == "names":
            return "{} y {}".format(OTHER, THIRD)
        return (who or {}).get(i) or _HOUSES[houses.index(i) % 2]
    out = [_fill(t, kinds, base), _fill(t, kinds, lambda i, k: base(i, k, many=False))]
    if any(k.startswith("good") for k in kinds):
        out += [_fill(t, kinds, lambda i, k, g=g: base(i, k, good=g)) for g in _GOODS]
    if "text" in kinds:
        out += [_fill(t, kinds, lambda i, k, x=x: base(i, k, text=x)) for x in _TEXTS]
    for i, k in enumerate(kinds):
        if k == "choice":
            out += [_fill(t, kinds, lambda j, kk, i=i, c=c: base(j, kk, pick={i: c})) for c in _choices(srcs[i])[1:]]
    if "place" in kinds:
        out += [_fill(t, kinds, lambda i, k: base(i, k, place=_PLACES[1]))]
    for i in houses:
        out += [_fill(t, kinds, lambda j, k, i=i, h=h: base(j, k, who={i: h})) for h in _HOUSES[2:]]
    return list(dict.fromkeys(out))


# ---- The seat's rewriting, by the way each line reaches the screen ----------------------------------------------------
def channel(fname, func, line):
    if fname == "laurels.py":
        return "deed"
    if func == "relation_counts" or (fname in ("politics.py", "relations.py", "gremios.py", "people.py") and func in ("absorb", "_count", "_ev", "note")):
        return "record"
    if func == "_project":
        return "note"
    if fname in ("chronicle.py", "people.py") or func == "chronicle_lines" or (line[:1].isupper() and line.rstrip()[-1:] in ".!"):
        return "chronicle"
    return "person"


def shown(ch, line):
    """What the seat's screen says of an engine's line: [(text, the forms that apply)]."""
    if ch == "deed":
        return [(seat_cards.deed_es(line), FORMS)]
    if ch == "note":
        return [(seat_cards.note_es(line), FORMS)]
    if ch == "record":
        return [(seat_cards.history_es(line, mine, OTHER, ME), FORMS) for mine in (True, False)]
    if ch == "chronicle":
        s = line.strip()
        return [(seat_cards.chronicle([(s[:1].upper() + s[1:]).rstrip(".") + "."], ME)[0], FORMS)]
    if ch == "screen":
        return [(line, FORMS)]
    return [(seat_cards.person(line, ME, CTX), FORMS + BAD_MINE)]


def faults(ch, line):
    """[(form, what the screen says)] for one engine line; an allowed fault is left out."""
    out = []
    for text, forms in shown(ch, line):
        for name, pat, _example in forms:
            if re.search(pat, text) and not any(re.search(a, line) and form in ("", name) for a, form, _why in ALLOW):
                out.append((name, text))
    return out


def _report(bad, total, what):
    by = {}
    for name, line, text in bad:
        by.setdefault(name, []).append((line, text))
    head = "{} of {} {} read badly on the seat's screen:".format(len({line for _n, line, _t in bad}), total, what)
    return "\n".join([head] + ["  [{}] x{}\n".format(n, len(v)) + "\n".join("      {!r}\n        -> {!r}".format(a, b) for a, b in v[:6]) for n, v in sorted(by.items(), key=lambda kv: -len(kv[1]))])


# ---- The tests ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name,pat,example", FORMS + BAD_MINE, ids=[f[0] for f in FORMS + BAD_MINE])
def test_each_bad_form_is_caught(name, pat, example):
    assert re.search(pat, example), "the form {!r} does not catch its own example".format(name)


def test_a_good_line_is_not_caught():
    for ok in ("La ropa pasa de 30,70 a 31,62 pesos.", "Tomas 200 pesos a censo sobre tu sastrería: pagas 3,6 pesos de réditos por vuelta (7,14 % al año) hasta que lo redimas.",
               "El Gobernador concede la petición del Cabildo.", "Caja 24.650 pesos; guarda 30 de tela y 1 pieza de ropa.", "La alcabala pasa del 4,4 al 3,6 %.",
               "Las herramientas, los cigarros, el agua, la cal y el pan no llegan por mar."):
        assert not [n for n, pat, _e in FORMS + BAD_MINE if re.search(pat, ok)], ok


def test_every_line_the_engine_can_write_reads_well_on_the_seats_screen():
    temps = source_templates()
    total, bad = 0, []
    for fname, _lineno, func, t, args in temps:
        for line in lines_of(fname, t, args):
            total += 1
            bad += [(name, line, text) for name, text in faults(channel(fname, func, line), line)]
    assert len(temps) >= 450 and total >= 4000, "the gatherer found too little: {} templates, {} lines".format(len(temps), total)
    assert not bad, _report(bad, total, "lines made from the engine's {} templates".format(len(temps)))


DRIVER = r'''
import json, os, sys
ROOT, DIR, TURNS = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.path.insert(0, ROOT)
os.environ["CEREBRO_PROVIDER"] = "offline"
from c1600.server import seat_play, seat_cards
app = seat_play.main(["--no-browser", "--new", "--dir", DIR, "--turns", str(TURNS + 2), "--start", "1586"], serve=False)
c, S = app.test_client(), seat_play.S
sim, aa, name = S["sim"], S["aa"], S["name"]
class brain: GOOD_ES = seat_cards.OTHER_NAMES["brain"]     # the goods' names the orders layer writes its results with
out = {"person": [], "chronicle": [], "record": [], "screen": [], "house": name}

NOT_SHOWN = {"text", "effect", "verb", "tab", "sub", "gate", "from", "to", "other", "by", "name", "house", "head", "good", "kind", "cause", "key", "id", "order", "value"}
def walk(x, into):                                   # every sentence in a part of the seat's state that the page prints
    if isinstance(x, str):
        if " " in x.strip():
            into.append(x)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in NOT_SHOWN:                   # the engine's own line beside its rewriting, a key, a house's name
                walk(v, into)
    elif isinstance(x, list):
        for v in x:
            walk(v, into)

def gates(house, turn, wide):                        # each order open to a house through the gates, and undone (agent_actions.preview)
    helps = aa.orders_open(sim, house, brain.GOOD_ES)["help"]
    for card in seat_cards.cards(helps, [a.name for a in sim.agents if a.name != house]):
        o0, ch = json.loads(json.dumps(card["order"])), card.get("choose")
        if ch and ch.get("value") not in (None, ""):  # the card's choice put in the order, as the page does
            at = o0
            for k in ch["path"][:-1]:
                at = at.setdefault(k, {})
            at[ch["path"][-1]] = ch["value"]
        orders = [o0]
        card = dict(card, order=o0)
        f = card.get("field")
        if wide and f and len(f["path"]) == 1:        # and the same order asking for far too much, and for nothing: the refusals
            orders += [dict(card["order"], **{f["path"][0]: 100000}), dict(card["order"], **{f["path"][0]: 0})]
        for o in orders:
            for r in aa.preview(sim, house, [o], turn, brain.GOOD_ES):
                if r.get("message"):
                    out["person"].append(str(r["message"]))

others = [a.name for a in sim.agents if a.name != name and getattr(a, "buildings", None) and not getattr(a, "bankrupt", False)]
for t in range(TURNS):
    s = c.get("/api/seat/state").get_json()
    tl = S["pending"]["tl"]
    out["chronicle"] += [str(x) for x in tl.get("chronicle") or []]
    for p in (tl.get("relations") or {}).values():
        for e in p.get("events") or []:
            out["record"].append(str(e.get("text") or ""))
    for key in ("chronicle", "record", "report", "letters", "news", "motions", "projection", "debts", "family"):
        walk(s.get(key), out["screen"])
    for card in s.get("cards") or []:
        walk([card.get("title"), card.get("what"), card.get("facts"), card.get("risk"), (card.get("choose") or {}).get("options")], out["screen"])
    for b in (s.get("casa") or {}).get("buildings") or []:
        w = b.get("standing") or {}
        walk([w.get("holds"), w.get("idle"), w.get("notes"), w.get("hire_no")], out["screen"])
    gates(name, sim.turn, True)
    for h in others[(t * 5) % max(1, len(others)):][:5]:
        gates(h, sim.turn, t == 1)
    for d in (S["town"].did if S.get("town") else []):
        if len(str(d.get("result") or "")) < 158:    # the town's log cuts a long line short: half a sentence is not the engine's
            out["person"].append(str(d["result"]))
    # the seat acts, so its own lines are in the game: a repair, a gift, a letter, an inquiry, a price
    orders = [x["order"] for x in s.get("cards") or [] if x["verb"] in (("REPAIR", "GIFT", "PRICE") if t == 0 else ("STAND", "PROBANZA", "HIRE") if t == 1 else ("STOCK",))][:3]
    letters = ["say {}: Buenos días".format(others[0]), "spy {}".format(others[1])] if t == 0 else ["borrow {} 100 5 8".format(others[2])] if t == 1 else []
    p = c.post("/api/seat/preview", json={"orders": orders, "letters": letters}).get_json()
    walk(p, out["screen"])
    c.post("/api/seat/decide", json={"orders": orders, "letters": letters})
    c.post("/api/spectate/step")
s = c.get("/api/seat/state").get_json()
for key in ("chronicle", "record", "report", "orders_log", "news"):
    walk(s.get(key), out["screen"])
print("GUARD" + json.dumps(out))
'''


def test_the_lines_of_a_played_game_read_well_on_the_seats_screen():
    """Six turns of a real game (the 1586 start, the rule houses, no model): what the gates say of every order open to
    the seat and to other houses, the chronicle, the record, and the sentences of the seat's own state."""
    folder = os.path.join(ROOT, "runs", "_test_seat_guard")
    shutil.rmtree(folder, ignore_errors=True)
    try:
        run = subprocess.run([sys.executable, "-c", DRIVER, ROOT, folder, "6"], capture_output=True, text=True, encoding="utf-8",
                             env=dict(os.environ, PYTHONIOENCODING="utf-8", CEREBRO_PROVIDER="offline"), timeout=900)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    got = [l for l in run.stdout.splitlines() if l.startswith("GUARD")]
    assert got, run.stderr[-3000:]
    out = json.loads(got[-1][5:])
    assert out["house"] == ME
    total, bad = 0, []
    for ch in ("person", "chronicle", "record", "screen"):
        lines = list(dict.fromkeys(out[ch]))
        assert lines, "the played game gave no line of the kind {!r}".format(ch)
        total += len(lines)
        for line in lines:
            bad += [("{} · {}".format(ch, name), line, text) for name, text in faults(ch, line)]
    assert total >= 400, "the played game gave too little: {} lines".format(total)
    assert not bad, _report(bad, total, "lines of a played game")
