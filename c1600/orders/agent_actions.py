# -*- coding: utf-8 -*-
"""
c1600/orders/agent_actions.py -- let the brain's ACTION line change what a house does
========================================================================
The brain (cerebro/) proposes one action per speaker.  This module validates
it and applies it through the SAME hooks the human player uses:

    Building.player_price_targets[good]   asking-price override
    Building.player_worker_target         head-count override

Nothing else in the simulation is touched, so an agent can never do something
a player could not.  Overrides are temporary: after config.AGENT_ACTION_TTL
turns they are lifted and the house's rule-based behaviour resumes, unless the
brain speaks for that house again.

Grammar (one per speaker):
    HOLD                      lift this house's overrides, let the rules run
    PRICE <good> <+/-N>%      move the asking price of something it sells
    DUMP <good>               undercut the market to clear stock
    HIRE <n>  |  FIRE <n>     change head-count in its main building
    STOCK <input> <units> [max <price>]
                              keep that many units of an input in store at all times
                              (the house rebuys up to that level every turn), paying at
                              most <price>; STOCK <input> 0 stops buying; STOCK <input>
                              auto = house rule.  "BUY" is accepted as another spelling:
                              the first live model read BUY 12 as "buy 12 more" and
                              starved its own workshop, so the verb was renamed.

Every order passes the gates in docs/agents/AGENT_SYSTEM_DESIGN.md section 5 (shape,
standing, legality, means, rate).  The verb table VERBS below is the single
definition: the parser, the ontology and the prompt are built from it.  Each
decision is appended to logs/decisions.jsonl.

Buildings owned by the human player are never touched.
"""

from __future__ import annotations

import copy
import os

import json
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES, PLACE_ES

# (building id, kind, good) -> (value we set, turn it expires)
_overrides: Dict[Tuple[int, str, str], Tuple[float, int]] = {}

_OUTPUT_ATTR = {"farm": "raw", "mill": "intermediate", "workshop": "finished"}
_INPUT_ATTR  = {"mill": "raw", "workshop": "intermediate"}

# The single definition of what a house may order.
VERBS: Dict[str, dict] = {
    "HOLD":  {"args": "", "standing": "any house", "limit": "", "es": "no cambia nada"},
    "PRICE": {"args": "<good> <+N or -N>%", "standing": "sells that good",
              "limit": "step capped at AGENT_ACTION_MAX_PRICE_STEP; inside the price floor and ceiling",
              "es": "mueve su precio"},
    "DUMP":  {"args": "<good>", "standing": "sells that good",
              "limit": "asks market price x AGENT_ACTION_DUMP_DISCOUNT", "es": "liquida existencias"},
    "HIRE":  {"args": "<n> [the building's name: telar, sastrería...]", "standing": "has a building (of that kind, if one is named)",
              "limit": "AGENT_ACTION_MAX_HEADCOUNT_STEP per order; building capacity; the input on hand must feed the hands already there, and a first crew one batch; a hire that would leave fewer hands than one batch takes brings a whole crew", "es": "contrata brazos"},
    "FIRE":  {"args": "<n> [the building's name: telar, sastrería...]", "standing": "has a building (of that kind, if one is named)",
              "limit": "AGENT_ACTION_MAX_HEADCOUNT_STEP per order; the cut comes from a building that keeps a whole crew after it; only when none can does a building lose all its hands",
              "es": "despide brazos"},
    "STOCK": {"args": "<input good> <units to keep in store> [max <price>]",
              "standing": "has a mill or workshop that uses that input",
              "limit": "stock cut to AGENT_BUY_MAX_TURNS_OF_USE turns of full use and to AGENT_BUY_MAX_CASH_FRACTION of cash",
              "es": "fija la reserva de insumo"},
    "GREMIO": {"args": "<good> <floor price>", "standing": "makes that good",
               "limit": "floor inside the price floor and ceiling; forms when a second maker answers with JOIN; "
                        "a member uses it to move a new floor",
               "es": "propone gremio o nueva postura"},
    "JOIN":  {"args": "<good>", "standing": "makes that good; a proposal, motion or gremio exists; not barred",
              "limit": "", "es": "entra al gremio o apoya la propuesta"},
    "LEAVE": {"args": "<good>", "standing": "member of that gremio", "limit": "", "es": "sale del gremio"},
    "PETITION": {"args": "<TAX rate% | TARIFF good rate% | SPEND line amount>", "standing": "any house",
                 "limit": "one open petition per house; lapses after GOV_PETITION_TTL turns",
                 "es": "pide al Gobernador una orden"},
    # The Governor's orders. Same table, same gates; only the standing differs.
    "TAX":    {"who": "governor", "args": "<rate>% | auto", "standing": "the Governor",
               "limit": "GOV_ORDER_TAX_STEP per order; between GOV_ORDER_TAX_MIN and GOV_ORDER_TAX_MAX",
               "es": "fija la alcabala"},
    "TARIFF": {"who": "governor", "args": "<good> <rate>%", "standing": "the Governor",
               "limit": "GOV_ORDER_TARIFF_STEP per order; up to GOV_ORDER_TARIFF_MAX", "es": "fija el arancel de entrada"},
    "SPEND":  {"who": "governor", "args": "<garrison|guards|patrols|sanitation|housing|escolta> <PoE per turn | auto>",
               "standing": "the Governor",
               "limit": "up to GOV_ORDER_SPEND_MAX_MULT × the line's full-effect level, or the rule's own cap where a full chest has raised it; housing only what the building fund has room for; paid pro rata if the treasury is short",
               "es": "manda el gasto de una partida"},
    "DENY":   {"who": "governor", "args": "<house> [request]",
               "standing": "the Governor; that house has an open petition, or with `request` an open licence request (E83)",
               "limit": "", "es": "deniega una petición o una licencia pedida"},
    # Messages between agents (messages.py). Same table, same gates; houses and the Governor alike.
    "OFFER":  {"who": "any", "args": "<to> | <terms: gremio good floor, sell good qty price, buy good qty price, or marry groom's-house dowry> | <words>",
               "standing": "terms you could keep; the recipient can keep them too",
               "limit": "MSG_MAX_OPEN_OFFERS open; lapses after MSG_OFFER_TTL turns", "es": "ofrece un trato"},
    "ACCEPT": {"who": "any", "args": "<offer id>", "standing": "the offer is open and addressed to you",
               "limit": "the deal must still be possible when accepted", "es": "acepta un trato"},
    "REJECT": {"who": "any", "args": "<offer id>", "standing": "the offer is open and addressed to you",
               "limit": "", "es": "rechaza un trato"},
    "SAY":    {"who": "any", "args": "<to> | <words> | <claims: about, fact, good, value>", "standing": "the recipient is alive",
               "limit": "MSG_MAX_PER_TURN messages a turn; INTEL_MAX_CLAIMS_PER_TURN claims", "es": "dice algo a otro"},
    "SPY":    {"who": "any", "args": "<house>", "standing": "the house is alive and is not the Governor",
               "limit": "SPY_COST pesos to the households; one a turn; SPY_COOLDOWN turns per target", "es": "manda averiguar los libros de otra casa"},
    "GIFT":    {"args": "<house or the Governor> <pesos>", "standing": "the receiver is alive and is not you",
                "limit": "GIFT_MAX_SHARE of cash; GIFTS_PER_TURN a turn; seen only by giver and receiver", "es": "hace un regalo"},
    "REPAY":   {"args": "<creditor> <pesos>", "standing": "you owe that creditor",
                "limit": "your cash", "es": "paga a cuenta de una deuda"},
    "DEMAND":  {"args": "<debtor>", "standing": "that house owes you and the debt is overdue",
                "limit": "one open case per debtor", "es": "reclama ante el Gobernador una deuda vencida"},
    "FORGIVE": {"args": "<debtor>", "standing": "that house owes you", "limit": "", "es": "perdona una deuda"},
    "GRANT":   {"who": "governor", "args": "<house> <trade|industry|farm|request>",
                "standing": "the Governor; the house lacks that licence, or with `request` it asks a new business's licence (E83)",
                "limit": "GOV_ACTS_PER_TURN acts a turn", "es": "concede una licencia"},
    "REVOKE":  {"who": "governor", "args": "<house> <trade|industry|farm|building>",
                "standing": "the Governor; the house holds that licence, or a building the Crown may take; a cause (E83): a "
                            "conviction within REVOKE_CONVICTION_TURNS turns, or a fine unpaid REVOKE_DEBT_TURNS turns",
                "limit": "GOV_ACTS_PER_TURN acts a turn; one revocation a conviction; a building goes to the Crown's remate",
                "es": "retira una licencia o un edificio"},
    "SEIZE":   {"who": "governor", "args": "<house> <pesos>", "standing": "the Governor; for a creditor, the case is before him this turn",
                "limit": "GOV_FINE_MAX for the Crown; cash first, then goods at the market price", "es": "embarga caja y géneros"},
    "FINE":    {"who": "governor", "args": "<house> <pesos>", "standing": "the Governor",
                "limit": "GOV_FINE_MAX; what the cash cannot pay is owed to the Crown", "es": "multa a una casa"},
    "PARDON":  {"who": "governor", "args": "<house>", "standing": "the Governor; the house owes the Crown or has goods held",
                "limit": "", "es": "perdona multas y devuelve lo embargado"},
    "DISMISS": {"who": "governor", "args": "<house that demanded>", "standing": "the Governor; its case is before him this turn",
                "limit": "", "es": "deja estar una demanda"},
    "SMUGGLE": {"args": "<good> <qty>", "standing": "a good brought by sea that you make, use or sell",
                "limit": "SMUGGLE_MAX_QTY; SMUGGLE_MAX_SHARE of cash; one a turn; officers may catch it", "es": "desembarca géneros sin registro"},
    "DENOUNCE": {"args": "<house>", "standing": "another live house", "limit": "one open denunciation; a false one is fined",
                 "es": "denuncia a una casa por contrabando"},
    "INQUIRE": {"who": "governor", "args": "<denounced house>", "standing": "the Governor; the denunciation is before him this turn",
                "limit": "GOV_ACTS_PER_TURN acts a turn", "es": "manda hacer pesquisa de contrabando"},
    "PROBANZA": {"args": "[pesos to the witnesses]", "standing": "your house has no proof under way",
                 "limit": "PROBANZA_COST pesos; read in PROBANZA_TURNS turns; PROBANZA_BRIBE_MIN or more to the witnesses buys a clean proof, which can be found out",
                 "es": "manda hacer probanza de limpieza de sangre"},
    "STAND":   {"args": "", "standing": "any live house", "limit": "once; it lasts, election after election, until WITHDRAW (A31)", "es": "se presenta a la elección del Cabildo"},
    "WITHDRAW": {"args": "", "standing": "the house stands, or its candidacy lasts", "limit": "-", "es": "retira su candidatura al Cabildo"},
    # "loop": not on the single-pass page, which is frozen (A31 (1)); the agent loop offers it
    "SEEK":    {"args": "<one line: what your house seeks>", "standing": "any live house",
                "limit": "one line a turn, at most CARD_SEEK_MAX_CHARS characters; it stands until the next; never checked against the books",
                "es": "dice en su tarjeta qué busca", "loop": True},
    "VOTE":    {"args": "<candidate>", "standing": "the candidate stands for the next election", "limit": "one vote per house",
                "es": "vota en la elección del Cabildo"},
    "TASA":    {"args": "<good> <price cap>", "standing": "holds a seat in the Cabildo", "limit": "one open motion per councillor; within the price bounds",
                "es": "propone una tasa (precio máximo)"},
    "BREAK":   {"args": "<good>", "standing": "holds a seat; a gremio of that good exists", "limit": "one open motion per councillor",
                "es": "propone romper un gremio"},
    "NOMINATE": {"args": "<house>", "standing": "holds a seat; the house lacks a trade licence", "limit": "one open motion per councillor",
                  "es": "propone a una casa para licencia de comercio"},
    "RESOLVE": {"args": "<TAX rate% | TARIFF good rate% | SPEND line amount>", "standing": "holds a seat; the city has no petition before the Governor",
                "limit": "one open motion per councillor; a rule-driven Governor grants the alcabala or a line of spending for CABILDO_ASK_TURNS turns; a tariff stays",
                "es": "propone que la ciudad pida una orden al Gobernador"},
    "AYE":     {"args": "<motion id>", "standing": "holds a seat; the motion is open", "limit": "", "es": "vota sí a una moción"},
    "NAY":     {"args": "<motion id>", "standing": "holds a seat; the motion is open", "limit": "", "es": "vota no a una moción"},
    "VETO":    {"who": "governor", "args": "<motion id>", "standing": "the Governor; the Cabildo carried that motion", "limit": "",
                "es": "veta un acuerdo del Cabildo"},
    # Works (obras.py; docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §5). Same gates for agents and rule-driven houses.
    "REBUILD": {"args": "<building> <thatch|timber|stone>",
                "standing": "owns that building; it is not already sound in that material",
                "limit": "one work per building; the first turn's materials and labour affordable; materials bought on the market, labour paid each turn",
                "es": "reconstruye un edificio"},
    "REPAIR":  {"args": "<building>", "standing": "owns that building and it is damaged",
                "limit": "one work per building; the first turn affordable; REPAIR_SHARE of the cost, REPAIR_TURNS turns",
                "es": "repara un edificio dañado"},
    # Public works by auction (muralla.py; docs/core/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes) §5a, remate). Same gates for
    # agents, rule-driven houses and a player's building house; the Governor cries, he does not bid.
    # The same verb bids for the Cabildo's abasto of a staple (abasto.py; ruling E44): <obra> is the staple, <price> a unit.
    "BID":     {"args": "<obra> <price>",
                "standing": "the wall: a live house holding the MURALLA_BID_LICENCE licence, no stretch already in its charge; "
                            "an abasto: a house that makes the staple, not barred for having failed its duty; "
                            "a building the convent seized (remate-n): a live house that runs its own buildings",
                "limit": "the wall: a stretch is cried; at most its ceiling, at least MURALLA_BID_FLOOR_SHARE of it; cash MURALLA_BID_MIN_CASH "
                         "and MURALLA_BID_CASH_SHARE of the bid. An abasto: its auction is cried; between its floor and ceiling "
                         "(ABASTO_GOODS). A second bid only lower; the lowest bid wins when the auction closes. "
                         "A seized building: at least its floor, the cash in hand; a second bid only higher; the highest bid wins",
                "es": "puja en el remate de una obra pública, del abasto de la ciudad o de un edificio embargado"},
    # A new business, by licence (ruling E38; docs/archive/ECONOMY_REVIEW_2026-12-09.md §8). Same gate for every house.
    "FOUND":   {"args": "<the new building's own name: panadería, telar, milpa...> [thatch|timber|stone]",
                "standing": "a live house with buildings of its own; a trade of this era",
                "limit": "the Governor's favour at GOV_RULE_FAVOUR_LICENCE or more (gifts); the licence costs LICENCE_FEE_MULT x the "
                         "building's work at base prices, paid at once to the Real Caja and not returned; cash for the licence and "
                         "the work's first turn; FOUND_MAX_OPEN new building under way per house; the building is a work and "
                         "serves when it is done",
                "es": "funda un negocio nuevo con licencia del Gobernador"},
    # Censos: the convent lends against a building (censos.py; rulings E41, E52). A seized building is sold by BID.
    "CENSO":   {"args": "<building> <pesos>",
                "standing": "owns that building: a farm, mill or workshop, not a cistern, not in ruins, no work open on it, not already pledged",
                "limit": "at least CENSO_MIN and at most CENSO_MAX_SHARE of the building's appraisal, as the convent's fund allows; "
                         "none while interest on another censo is unpaid; interest CENSO_RATE a turn without end and no due date; "
                         "CENSO_ARREARS_TURNS turns of interest unpaid, or a quiebra, and the convent takes the building and sells it at auction",
                "es": "toma dinero a censo del convento sobre un edificio"},
    "REDIMIR": {"args": "<building under censo>", "standing": "that building is pledged to the convent",
                "limit": "pays the principal and any interest owed, at once",
                "es": "redime un censo: paga el principal y libra el edificio"},
    # The Fiel Ejecutor (fiel.py; rulings E54-E57)
    "OVERCHARGE": {"args": "<good>", "standing": "sells that good; it is under the Cabildo's tasa, or you hold its abasto",
                   "limit": "FIEL_OVERCHARGE_TURNS turns: the plaza no longer holds your ask to the cap, and you sell after "
                            "the cheaper offers, at your ask. A breach: caught by the Fiel Ejecutor, the fine is "
                            "FIEL_FINE_MULT times what you took over the cap",
                   "es": "vende sobre la tasa o la postura del abasto"},
    "INSPECT":    {"args": "<house>", "standing": "you are the Fiel Ejecutor next turn (the regidores take it in turn)",
                   "limit": "one house a turn, not your own; you read its sales of goods under a tasa or an abasto that "
                            "turn, and a sale over the cap is fined",
                   "es": "inspecciona las ventas de una casa como fiel ejecutor"},
    "BRIBE":      {"args": "<pesos>", "standing": "the Fiel Ejecutor caught you and the fine is not yet collected",
                   "limit": "one offer an acta, no more than your cash; he may take it (no fine, the pesos are his) or "
                            "refuse it (the fine stands); either way it is in the record",
                   "es": "ofrece dinero al fiel ejecutor para que rompa el acta"},
}
FIEL_VERBS = ("OVERCHARGE", "INSPECT", "BRIBE")
WORKS_VERBS = ("REBUILD", "REPAIR")
_MATERIAL_WORDS = {"thatch": "thatch", "paja": "thatch", "bahareque": "thatch",
                   "timber": "timber", "madera": "timber", "wood": "timber",
                   "stone": "stone", "piedra": "stone", "cal y canto": "stone", "calicanto": "stone"}
CABILDO_VERBS = ("STAND", "WITHDRAW", "VOTE", "TASA", "BREAK", "NOMINATE", "RESOLVE", "AYE", "NAY")
CABILDO = "El Cabildo"                  # the city as a petitioner before the Governor (a carried RESOLVE)
HOUSE_POLITICS = ("GIFT", "REPAY", "DEMAND", "FORGIVE", "DENOUNCE")
GOV_POLITICS = ("GRANT", "REVOKE", "SEIZE", "FINE", "PARDON", "DISMISS", "INQUIRE")
_CAB_TEXT = {"TASA": "tasa de {good} a {amount:g} la pieza", "BREAK": "romper el gremio de {good}",
             "NOMINATE": "proponer a {house} para licencia de comercio", "RESOLVE": "que la ciudad pida al Gobernador: {text}"}
MESSAGE_VERBS = ("OFFER", "ACCEPT", "REJECT", "SAY", "SPY")
MAX_CLAIMS_PER_LETTER = 2
FOREIGN_NACION = ("portuguesa", "genovesa", "flamenca")
MAX_MESSAGES = 2        # messages one decision may carry (besides its orders)
_BUILDING_WORDS = {"farm": "farm", "hacienda": "farm", "finca": "farm", "campo": "farm",
                   "mill": "mill", "molino": "mill", "telar": "mill", "hilandería": "mill",
                   "workshop": "workshop", "taller": "workshop", "obraje": "workshop",
                   "bodega": "bodega", "almacén": "bodega", "almacen": "bodega", "warehouse": "bodega"}
# A building's own name by stage and chain (telar, trapiche, sastrería: resources.PLACE_ES) is what a house reads and
# may write; the stage words above stay accepted.  A name says which stage, and which building of that stage.
_PLACE_WORDS = {name: stage for (stage, _chain), (name, _fem) in PLACE_ES.items()}


def _fold(text: Any) -> str:
    """Lowercase, one space between words, no accents: sastreria is sastrería, obraje de anil is obraje de añil."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", " ".join(str(text or "").lower().split()))
                   if unicodedata.category(c) != "Mn")


_PLACE_FOLDED = {_fold(n): n for n in _PLACE_WORDS}
# FOUND names the trade as well as the stage: the first chain of a name (barrero is the brickmaker's before the tiler's).
_PLACE_CHAIN: Dict[str, Tuple[str, str]] = {}
for (_stage, _chain), (_n, _fem) in PLACE_ES.items():
    _PLACE_CHAIN.setdefault(_n, (_stage, _chain))
_BUILDING_FOLDED = {_fold(w): w for w in _BUILDING_WORDS}


def _place_word(word: Any) -> Optional[Tuple[str, Optional[str]]]:
    """(stage, own name or None) for one building word, or None."""
    w = re.sub(r"^(el|la|los|las|mi|su|the|my) ", "", _fold(word))        # "el telar", as the answers say it
    for w in (w, w[:-1] if w.endswith("s") else w, w[:-2] if w.endswith("es") else w):   # telares, talleres
        if w in _PLACE_FOLDED:
            return _PLACE_WORDS[_PLACE_FOLDED[w]], _PLACE_FOLDED[w]
        if w in _BUILDING_FOLDED:
            return _BUILDING_WORDS[_BUILDING_FOLDED[w]], None
    return None


def _place_in(text: str) -> Optional[Tuple[str, Optional[str]]]:
    """The building named somewhere in a text order, the longest name first (molino de harina before molino)."""
    folded = _fold(text)
    for w in sorted(set(_PLACE_FOLDED) | set(_BUILDING_FOLDED), key=lambda x: (-len(x), x)):   # a fixed order, whatever the hash seed
        if re.search(r"(?<!\w)%s(?:e?s)?(?!\w)" % re.escape(w), folded):
            return _place_word(w)
    return None


_HANDS_FILLER = {"de", "del", "el", "la", "los", "las", "en", "al", "a", "mi", "su", "mas", "the", "in", "at", "to", "from", "of", "my",
                 "more", "brazos", "brazo", "oficiales", "oficial", "hands", "hand", "workers", "worker", "hombres", "peones", "men"}


def _names_nothing(rest: str) -> bool:
    """A HIRE / FIRE in words that names something, and nothing we know: "FIRE 2 sastreira" is not "FIRE 2 anywhere"."""
    return any(not w.isdigit() and w not in _HANDS_FILLER for w in re.findall(r"\w+", _fold(rest)))


def _where(found: Optional[Tuple[str, Optional[str]]]) -> dict:
    return {} if not found else {"where": found[0]} if not found[1] else {"where": found[0], "place": found[1]}


def _name(b: Any) -> str:
    """What a house calls this building of its own."""
    from c1600.systems import obras
    return obras.place_of(b)


def _of_place(buildings: List[Any], act: dict) -> List[Any]:
    """Those of `buildings` that carry the own name the order gave; all of them when it gave none or none carries it."""
    return [b for b in buildings if _name(b) == act.get("place")] or buildings


GOVERNOR = "El Gobernador"
BUDGET_LINES = {"guards": "guards", "guardias": "guards", "patrols": "patrols", "patrullas": "patrols",
                "sanitation": "sanitation", "sanidad": "sanitation", "housing": "housing", "vivienda": "housing",
                "escolta": "escolta", "escort": "escolta",
                "garrison": "garrison", "guarnición": "garrison", "guarnicion": "garrison", "situado": "garrison"}
ALIASES = {"BUY": "STOCK"}
GATES = ("shape", "standing", "legality", "means", "rate")
from c1600 import ROOT as _ROOT
# C1600_DECISIONS_FILE moves the record (the tests set it, so a child process or a reload keeps it out of logs/).
DECISIONS_FILE = os.environ.get("C1600_DECISIONS_FILE") or os.path.join(_ROOT, "logs", "decisions.jsonl")
_DRY = False            # True while preview() runs: gates decide, nothing is recorded
_ON_COPY = False        # True while project() carries a house's orders out on a copy of the city: they act there,
                        # as they would in the city, and nothing is recorded (QA 2026-12-21, loop-tools F2)
MAX_ORDERS = 3          # orders one decision may carry


def max_orders() -> int:
    """The cap in force: MAX_ORDERS, or fewer when CEREBRO_MAX_ORDERS says so (for measuring; tools/agent_eval.py --max-orders)."""
    try:
        return max(1, min(MAX_ORDERS, int(os.environ.get("CEREBRO_MAX_ORDERS", MAX_ORDERS))))
    except ValueError:
        return MAX_ORDERS
last_decision: Dict[str, Any] = {}     # the most recent gate result, for hosts and tests
STATE_VERSION = 0                      # bumped by every order that may change the city: projections are cached per version
# Called with (sim, record) for every order the gates decide, from any actor; never for a preview or a projection.
# The books of a play listen here (c1600/brain/books.py, Books.attach). A listener that fails changes nothing.
DECISION_LISTENERS: List[Callable[[Any, dict], None]] = []


def _decide(sim: Any, name: str, turn: int, text: str, order: Optional[dict],
            passed: bool, gate: str, message: str) -> Tuple[bool, str]:
    """Record one decision (design doc, section 9) and return apply()'s answer."""
    if _DRY or _ON_COPY:
        return passed, message
    global STATE_VERSION
    if passed and not (order and order.get("verb") == "HOLD" and message == "mantiene sus órdenes"):
        STATE_VERSION += 1
    if order:                                    # the gates' own notes (_lack ...) are for the caller, not the record
        order = {k: v for k, v in order.items() if not str(k).startswith("_")}
    last_decision.clear()
    last_decision.update({"turn": turn, "house": name, "text": text, "order": order,
                          "passed": passed, "gate": gate, "message": message,
                          "seed": getattr(sim, "seed", None), "scenario": getattr(sim, "scenario", None)})
    try:
        os.makedirs(os.path.dirname(DECISIONS_FILE), exist_ok=True)
        # errors="replace": an order's text may carry a lone surrogate (valid JSON, not writable as UTF-8; #196, N2)
        with open(DECISIONS_FILE, "a", encoding="utf-8", errors="replace") as f:
            f.write(json.dumps(last_decision, ensure_ascii=False) + "\n")
    except OSError:
        pass
    for hear in list(DECISION_LISTENERS):
        try:
            hear(sim, dict(last_decision))
        except Exception:
            pass
    return passed, message


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _works_words(rest: str) -> List[str]:
    """The words of a REBUILD / REPAIR order, lowercased; a name of several words
    (cal y canto) counts as one word."""
    s = " {} ".format(" ".join(rest.lower().split()))
    for name in sorted({w for w in list(_BUILDING_WORDS) + list(_PLACE_WORDS) + list(_PLACE_FOLDED) + list(_MATERIAL_WORDS) if " " in w},
                       key=lambda x: (-len(x), x)):
        s = s.replace(" {} ".format(name), " {} ".format(name.replace(" ", "_")))
    return [w.replace("_", " ") for w in s.split()]


def parse_action(text: str, good_aliases: Optional[Dict[str, str]] = None) -> Optional[dict]:
    """Turn 'PRICE rum -10%' into {'verb': 'PRICE', 'good': 'rum', 'pct': -10}.
    Returns None when the text is not a valid action."""
    if not text:
        return None
    s = text.strip().strip("*`[]. ").strip()      # models wrap orders in ** ** or backticks
    m = re.match(r"^(%s)\b\s*(.*)$" % "|".join(list(VERBS) + list(ALIASES)), s, flags=re.I)
    if not m:
        return None
    verb, rest = m.group(1).upper(), m.group(2).strip()
    verb = ALIASES.get(verb, verb)
    if verb == "HOLD":
        return {"verb": "HOLD"}
    if verb == "STOCK":
        # STOCK cloth 40 max 9   |   STOCK cloth 0   |   STOCK cloth auto
        cap = None
        cm = re.search(r"\bmax\w*\s*([0-9]+(?:\.[0-9]+)?)", rest, flags=re.I)
        if cm:
            cap = float(cm.group(1))
            rest = rest[:cm.start()].strip()
        auto = bool(re.search(r"\bauto\b", rest, flags=re.I))
        qm = None if auto else re.search(r"([0-9]+(?:\.[0-9]+)?)\s*$", rest)
        if not auto and not qm:
            return None
        name = re.sub(r"\bauto\b", "", rest, flags=re.I).strip() if auto else rest[:qm.start()].strip()
        good = _resolve_good(name, good_aliases or {})
        if not good:
            return None
        return {"verb": "STOCK", "good": good, "stock": None if auto else float(qm.group(1)), "max_price": cap}
    if verb == "SPY":
        return {"verb": "SPY", "to": rest.strip(" .\"'")} if rest.strip() else None
    if verb in ("ACCEPT", "REJECT"):
        n = re.search(r"\d+", rest)
        return {"verb": verb, "ref": int(n.group())} if n else None
    if verb in ("SAY", "OFFER"):
        parts = [x.strip() for x in rest.split("|")]
        if verb == "SAY":
            return {"verb": "SAY", "to": parts[0], "words": "|".join(parts[1:]).strip()} if len(parts) >= 2 else None
        terms = _parse_terms(parts[1], good_aliases) if len(parts) >= 2 else None
        return {"verb": "OFFER", "to": parts[0], "terms": terms, "words": "|".join(parts[2:]).strip()} if terms else None
    if verb in ("STAND", "WITHDRAW"):
        return {"verb": verb}
    if verb == "SEEK":
        return {"verb": "SEEK", "text": rest} if rest else None          # the card's cleaning takes off wrapping quotes
    if verb in WORKS_VERBS:
        # Exactly: REPAIR <building>  |  REBUILD <building> <material>  (REBUILD mill stone, REPAIR taller,
        # REBUILD taller cal y canto). A leftover word, a second building or material: not an order.
        words = _works_words(rest)
        found = _place_word(words[0]) if words else None
        if verb == "REPAIR":
            return dict({"verb": "REPAIR"}, **_where(found)) if len(words) == 1 and found else None
        if len(words) != 2 or not found or words[1] not in _MATERIAL_WORDS:
            return None
        return dict({"verb": "REBUILD", "material": _MATERIAL_WORDS[words[1]]}, **_where(found))
    if verb == "FOUND":
        # Exactly: FOUND <building's own name> [material]  (FOUND panadería, FOUND telar stone, FOUND molino de harina timber)
        words = _works_words(rest)
        found = _place_word(words[0]) if words else None
        if not found or not found[1] or len(words) > 2 or (len(words) == 2 and words[1] not in _MATERIAL_WORDS):
            return None
        return {"verb": "FOUND", "place": found[1], "material": _MATERIAL_WORDS[words[1]] if len(words) == 2 else None}
    if verb == "BID":
        # Exactly: BID <obra> <price>  (BID muralla 420, BID lienzo 400 pesos, BID remate-3 240)
        from c1600.systems import muralla
        from c1600.systems import abasto
        from c1600.systems import censos
        bm = re.match(r"^(\S+)\s+(\d+(?:\.\d+)?)\s*(?:PoE|pesos)?$", rest, flags=re.I)
        obra = (muralla.OBRA_WORDS.get(bm.group(1).lower()) or abasto.word(bm.group(1)) or censos.word(bm.group(1))) if bm else None
        return {"verb": "BID", "obra": obra, "price": float(bm.group(2))} if obra and float(bm.group(2)) > 0 else None
    if verb == "CENSO":
        # Exactly: CENSO <building> <pesos>  (CENSO telar 150, CENSO molino de harina 120 pesos)
        bm = re.match(r"^(.+?)\s+(\d+(?:\.\d+)?)\s*(?:PoE|pesos)?$", rest.strip(), flags=re.I)
        words = _works_words(bm.group(1)) if bm else []
        found = _place_word(words[0]) if len(words) == 1 else None
        return dict({"verb": "CENSO", "amount": float(bm.group(2))}, **_where(found)) if found and float(bm.group(2)) > 0 else None
    if verb == "REDIMIR":
        # Exactly: REDIMIR <building under censo>  (REDIMIR telar)
        words = _works_words(rest)
        found = _place_word(words[0]) if len(words) == 1 else None
        return dict({"verb": "REDIMIR"}, **_where(found)) if found else None
    if verb == "OVERCHARGE":
        # Exactly: OVERCHARGE <good>  (OVERCHARGE bread, OVERCHARGE carne)
        good = _resolve_good(rest.strip(" .\"'"), good_aliases or {}) if rest.strip() else None
        return {"verb": "OVERCHARGE", "good": good} if good else None
    if verb == "INSPECT":
        return {"verb": "INSPECT", "house": rest.strip(" .\"'")} if rest.strip(" .\"'") else None
    if verb == "BRIBE":
        # Exactly: BRIBE <pesos> [pesos]
        bm = re.match(r"^(\d+(?:\.\d+)?)\s*(?:PoE|pesos)?$", rest.strip(), flags=re.I)
        return {"verb": "BRIBE", "amount": float(bm.group(1))} if bm and float(bm.group(1)) > 0 else None
    if verb == "PROBANZA":
        # Exactly: PROBANZA  |  PROBANZA <pesos to the witnesses> [pesos]. A sign, a second number or another word:
        # not an order (QA 2026-12-06: "PROBANZA -150" was read as a bribe of 150).
        if not rest.strip():
            return {"verb": "PROBANZA", "amount": 0.0}
        bm = re.match(r"^(\d+(?:\.\d+)?)\s*(?:PoE|pesos)?$", rest.strip(), flags=re.I)
        return {"verb": "PROBANZA", "amount": float(bm.group(1))} if bm else None
    if verb == "SMUGGLE":
        qm = re.search(r"(\d+(?:\.\d+)?)\s*$", rest)
        good = _resolve_good(rest[:qm.start()].strip(), good_aliases or {}) if qm else None
        return {"verb": "SMUGGLE", "good": good, "n": int(float(qm.group(1)))} if good else None
    if verb in ("DENOUNCE", "INQUIRE"):
        return {"verb": verb, "house": rest.strip(" .\"'")} if rest.strip() else None
    if verb in ("VOTE", "NOMINATE"):
        return {"verb": verb, "house": rest.strip(" .\"'")} if rest.strip() else None
    if verb in ("AYE", "NAY", "VETO"):
        n = re.search(r"\d+", rest)
        return {"verb": verb, "n": int(n.group())} if n else None
    if verb in ("TASA", "BREAK"):
        tm = re.search(r"(\d+(?:\.\d+)?)\s*(?:PoE|pesos)?\s*$", rest) if verb == "TASA" else None
        if verb == "TASA" and not tm:
            return None
        good = _resolve_good((rest[:tm.start()] if tm else rest).strip(), good_aliases or {})
        if not good:
            return None
        return {"verb": "TASA", "good": good, "amount": float(tm.group(1))} if tm else {"verb": "BREAK", "good": good}
    if verb in ("GIFT", "REPAY", "SEIZE", "FINE"):
        am = re.match(r"^(.+?)\s+(\d+(?:\.\d+)?)\s*(?:PoE|pesos)?\s*$", rest, flags=re.I)
        return {"verb": verb, "house": am.group(1).strip(" .\"'"), "amount": float(am.group(2))} if am else None
    if verb in ("DEMAND", "FORGIVE", "PARDON", "DISMISS"):
        return {"verb": verb, "house": rest.strip(" .\"'")} if rest.strip() else None
    if verb in ("GRANT", "REVOKE"):
        lm = re.match(r"^(.+?)\s+(trade|industry|farm|building|edificio|request|solicitud)\s*$", rest, flags=re.I)
        lic = {"edificio": "building", "solicitud": "request"}.get(lm.group(2).lower(), lm.group(2).lower()) if lm else None
        if lm is None or (verb == "GRANT" and lic == "building") or (verb == "REVOKE" and lic == "request"):
            return None                               # a building is founded (FOUND), not granted; a request is answered
        return {"verb": verb, "house": lm.group(1).strip(" .\"'"), "licence": lic}
    if verb in ("PETITION", "RESOLVE"):
        ask = parse_action(rest, good_aliases)
        return {"verb": verb, "ask": ask} if ask and ask["verb"] in ("TAX", "TARIFF", "SPEND") else None
    if verb == "DENY":
        rm = re.match(r"^(.+?)\s+(request|solicitud)\s*$", rest, flags=re.I)
        if rm:
            return {"verb": "DENY", "house": rm.group(1).strip(" .\"'"), "licence": "request"}
        return {"verb": "DENY", "house": rest.strip(" .\"'")} if rest.strip() else None
    if verb == "TAX":
        if re.search(r"\bauto\b", rest, flags=re.I):
            return {"verb": "TAX", "rate": None}
        tm = re.search(r"(\d+(?:\.\d+)?)\s*%?", rest)
        return {"verb": "TAX", "rate": float(tm.group(1)) / 100.0} if tm else None
    if verb == "SPEND":
        cm2 = re.match(r"^([A-Za-zñáéíóú]+)\s+(auto|\d+(?:\.\d+)?)", rest, flags=re.I)
        line = BUDGET_LINES.get(cm2.group(1).lower()) if cm2 else None
        if not line:
            return None
        return {"verb": "SPEND", "line": line, "amount": None if cm2.group(2).lower() == "auto" else float(cm2.group(2))}
    if verb == "TARIFF":
        tm = re.search(r"(\d+(?:\.\d+)?)\s*%", rest)
        good = _resolve_good(rest[:tm.start()].strip(), good_aliases or {}) if tm else None
        return {"verb": "TARIFF", "good": good, "rate": float(tm.group(1)) / 100.0} if good else None
    if verb in ("GREMIO", "JOIN", "LEAVE"):
        fm = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(?:PoE|pesos)?\s*$", rest, flags=re.I) if verb == "GREMIO" else None
        if verb == "GREMIO" and not fm:
            return None
        good = _resolve_good(re.sub(r"\b(of|de|floor|postura|at|a)\b", " ", rest[:fm.start()] if fm else rest,
                                    flags=re.I).strip(), good_aliases or {})
        if not good:
            return None
        return {"verb": verb, "good": good, "floor": float(fm.group(1))} if fm else {"verb": verb, "good": good}
    if verb in ("HIRE", "FIRE"):
        n = re.search(r"\d+", rest)
        if not n:
            return None
        found = _place_in(rest)
        if not found and _names_nothing(rest):
            return None
        return dict({"verb": verb, "n": int(n.group())}, **_where(found))
    pct = None
    pm = re.search(r"([+\-−]?\s*\d+(?:\.\d+)?)\s*%", rest)
    if pm:
        pct = float(pm.group(1).replace("−", "-").replace(" ", ""))
        rest = rest[:pm.start()].strip()
    good = _resolve_good(rest, good_aliases or {})
    if not good:
        return None
    if verb == "PRICE":
        return {"verb": "PRICE", "good": good, "pct": pct} if pct is not None else None
    return {"verb": "DUMP", "good": good}


def _parse_terms(text: str, good_aliases: Optional[Dict[str, str]] = None) -> Optional[dict]:
    lm = re.match(r"^\s*(LOAN|BORROW)\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\s*%\s+(\d+)\s*(?:turns?|vueltas?)?\s*$", text or "", flags=re.I)
    if lm:
        return {"verb": lm.group(1).upper(), "amount": float(lm.group(2)), "rate": float(lm.group(3)) / 100.0, "turns": int(lm.group(4))}
    mm = re.match(r"^\s*MARRY\s+(.+?)\s+(\d+(?:\.\d+)?)\s*$", text or "", flags=re.I)
    if mm:
        return {"verb": "MARRY", "son_of": mm.group(1).strip(), "dowry": float(mm.group(2))}
    m = re.match(r"^\s*(GREMIO|SELL|BUY)\s+(.+?)\s+(\d+(?:\.\d+)?)(?:\s+(?:at|a)?\s*(\d+(?:\.\d+)?))?\s*$", text or "", flags=re.I)
    if not m:
        return None
    verb, good = m.group(1).upper(), _resolve_good(m.group(2), good_aliases or {})
    if not good:
        return None
    if verb == "GREMIO":
        return {"verb": "GREMIO", "good": good, "floor": float(m.group(3))}
    if m.group(4) is None:
        return None
    return {"verb": verb, "good": good, "qty": float(m.group(3)), "price": float(m.group(4))}


def _resolve_good(token: str, aliases: Dict[str, str]) -> Optional[str]:
    t = token.strip().lower().strip("<>\"'")
    if not t:
        return None
    key = t.replace(" ", "_")
    if key in BASE_PRICES:
        return key
    for good, alias in aliases.items():
        if alias.lower() == t:
            return good
    return None


# ---------------------------------------------------------------------------
# Applying
# ---------------------------------------------------------------------------

def _find_agent(sim: Any, name: str) -> Any:
    for a in getattr(sim, "agents", []) or []:
        if getattr(a, "name", None) == name:
            return a
    return None


def _crew(b: Any) -> int:
    """Hands one batch of a mill or workshop takes (the recipe's workers); 1 for anything else."""
    if str(getattr(b, "building_type", "")) not in ("mill", "workshop"):
        return 1
    from c1600.sim.resources import RECIPES
    return max(1, int((RECIPES.get(_output_good(b)) or {}).get("workers", 1) or 1))


def _output_good(b: Any) -> Optional[str]:
    attr = _OUTPUT_ATTR.get(str(getattr(b, "building_type", "")))
    chain = getattr(b, "chain", None)
    return getattr(chain, attr, None) if attr and chain is not None else None


def _npc_buildings(agent: Any) -> List[Any]:
    return [b for b in (getattr(agent, "buildings", None) or [])
            if not getattr(b, "is_player_owned", False)]


def hands_used(sim: Any, name: str, b: Any, turns: int = 0) -> Optional[Tuple[float, float, int]]:
    """(made, could have made, turns) for one building over the last turns in the log; None if the log is too short."""
    from c1600.sim.resources import RECIPES
    turns = turns or int(config.AGENT_HIRE_USE_TURNS)
    kind, good = str(getattr(b, "building_type", "")), _output_good(b)
    rec = RECIPES.get(good) or {}
    full = getattr(sim, "log", None) or []
    log = full[-turns:]
    if not rec or len(log) < turns:
        return None
    before = full[-turns - 1:-1] if len(full) > turns else [None] + log[:-1]     # the turn before each: the tools it began with
    made = could = 0.0
    agent = _find_agent(sim, name)                           # the log lists a house's buildings in its own order:
    chain = str(getattr(getattr(b, "chain", None), "name", getattr(b, "chain", "")) or "")
    of = lambda x: str(getattr(getattr(x, "chain", None), "name", getattr(x, "chain", "")) or "")
    same = [x for x in (getattr(agent, "buildings", None) or []) if str(getattr(x, "building_type", "")) == kind and of(x) == chain]
    nth = next((i for i, x in enumerate(same) if x is b), None)    # this building is the nth of its stage and chain
    for tl, prev in zip(log, before):
        me = next((a for a in tl.get("agents") or [] if a.get("name") == name), None)
        rows = [x for x in (me or {}).get("buildings") or [] if x.get("building_type") == kind and str(x.get("chain") or "") == chain]
        if nth is None or nth >= len(rows):                # not in the books of that turn (a new works): not judged
            return None
        rowb = rows[nth]
        # What its hands of that turn could make, by the sum `produce` uses (Building.can_make): the staple works'
        # extra a hand and the tools counted (Daniel's play, 2026-12: a works with tools made 16 and was judged
        # against 8). The tools are those the house's store held when that turn began: the books of the turn
        # before; with none (the log's first turn), that turn's own. The condition is that of the same books: a
        # repair ends after the work of its turn, so a works just made sound made that turn what a damaged one
        # makes (QA, 2026-12-27: judged as sound, it was refused hands for three turns after a repair). Capital
        # and skill are today's.
        was = next((a for a in (prev or tl).get("agents") or [] if a.get("name") == name), None) or me or {}
        rows_was = [x for x in was.get("buildings") or [] if x.get("building_type") == kind and str(x.get("chain") or "") == chain]
        state = (rows_was[nth] if nth < len(rows_was) else rowb).get("condition") or None     # None (books of before the condition was kept): today's
        try:
            c = float(b.can_make(good, int(rowb.get("workers", 0) or 0), float((was.get("inventory") or {}).get("tools", 0.0) or 0.0), state))
        except Exception:
            return None
        could += c
        made += min(c, float((rowb.get("production_this_turn") or {}).get(good, 0.0) or 0.0))
    return (made, could, turns) if could > 0 else None


def buildings_table(agent: Any, blds: List[Any]) -> List[dict]:
    """One row per building, from the books: hands, room, what it made, what its hands can make,
    what each piece takes, the input on hand (the store plus what the house's own building upstream
    made this turn) and how many pieces that is enough for."""
    from c1600.sim.resources import RECIPES
    made_here = {}
    for b in blds:
        for g, n in (getattr(b, "production_this_turn", None) or {}).items():
            made_here[g] = made_here.get(g, 0.0) + float(n or 0.0)
    out = []
    for b in blds:
        kind, good = str(getattr(b, "building_type", "")), _output_good(b)
        if kind not in _OUTPUT_ATTR:
            continue
        rec = RECIPES.get(good) or {}
        inp = _input_good(b)
        per = float((rec.get("inputs") or {}).get(inp, 0.0) or 0.0) if inp else 0.0
        hands = int(b.workers)
        # What the hands can make is the sum `produce` uses (Building.can_make): the staple works' extra a hand and
        # the tools the house holds are in it (Daniel's play, 2026-12: a works that made 16 a turn read "can make 8").
        # `each`, the pieces one batch gives, counts the same tools, so 'each takes' and 'enough for' are in step.
        can = each = None
        if rec:
            batches = b.hand_batches(good)
            tools = b.tools_bonus(batches)
            can = b.pieces(good, batches, tools)
            each = float(rec.get("output_qty", 1) or 1) * float(b.output_eff(tools))
        on_hand = (float(agent.inventory.get(inp, 0.0) or 0.0) + (made_here.get(inp, 0.0) if kind != "farm" else 0.0)) if per else None
        out.append({"where": kind, "name": _name(b), "hands": hands, "room": int(getattr(b, "_capacity_top", 0) or 0), "makes": good,
                    "made": float((getattr(b, "production_this_turn", None) or {}).get(good, 0.0) or 0.0) if good else None,
                    "can_make": can, "takes": "{:.3g} {}".format(per / each, inp) if per and each else "",
                    "on_hand": on_hand, "enough_for": b.pieces(good, int(on_hand / per), tools) if per else None,
                    "skill": round(float(getattr(b, "skill", config.SKILL_START)), 1), "quality": b.skill_level(),
                    "condition": str(getattr(b, "condition", "sound") or "sound")})
    return out


def unsold_glut(sim: Any, agent: Any, name: str, b: Any) -> Optional[Tuple[float, float, int]]:
    """(unsold in store, sold a turn of late, turns looked at) where a building's good is piling up: more in store
    than config.AGENT_HIRE_GLUT_TURNS turns of what the house has sold a turn over the last AGENT_HIRE_USE_TURNS
    (never less than one batch a turn), and more than the store held when those turns began: a stock that is not
    growing, such as the one a house starts with, is not a glut.
    None where there is no glut, where another works of the house takes the good as its input, or where the log is
    too short to say.  Live run 2026-12-07: a cane estate hired 20 -> 70
    hands with its store full and its wages above its takings, and a sawmill sawed 661 boards to sell 156."""
    from c1600.sim.resources import RECIPES
    good = _output_good(b)
    turns = int(config.AGENT_HIRE_USE_TURNS)
    log = (getattr(sim, "log", None) or [])[-turns:]
    if not good or len(log) < turns:
        return None
    if any(o is not b and _input_good(o) == good for o in _npc_buildings(agent)):
        return None                                   # the house's own mill or workshop takes it: feed, not a glut
    sold, first = 0.0, None
    for tl in log:
        me = next((a for a in tl.get("agents") or [] if a.get("name") == name), None)
        if me is None:
            return None
        if first is None:
            first = float((me.get("inventory") or {}).get(good, 0.0) or 0.0)
        sold += float((me.get("sold_last_turn") or {}).get(good, 0.0) or 0.0)
    a_turn = sold / turns
    batch = float((RECIPES.get(good) or {}).get("output_qty", 1) or 1)
    stock = float(agent.inventory.get(good, 0.0) or 0.0)
    if stock <= (first or 0.0):
        return None                                   # not piling up: a first stock that has not grown is not judged
    if stock > max(a_turn, batch) * int(config.AGENT_HIRE_GLUT_TURNS):
        return stock, a_turn, turns
    return None


def materials_queue(sim: Any, agent: Any, materials: Dict[str, float]) -> Optional[Tuple[str, float, float, float]]:
    """The material a new work would have to share: (good, units the house still needs for this work and the works
    it already has open, beyond its own store; units other houses' open works still want; units on hand in the
    city: its makers' stores and the town's reserve).  Only where the other works want more than is on hand; the
    good that is shortest.  None where there is no such want.

    No count of turns is given.  How fast an idle maker answers is not known beforehand (QA 2026-12-08: a first
    version reckoned turns from what makers had made of late and said "over 40" where the work took 4), and the
    market does not serve works in the order they opened: equal bids share a building material in proportion to
    what each asks (config.MARKET_TIE_SHARE_GOODS).  Live run 2026-12-08: a workshop was quoted 4 turns in stone
    and stood in ruins for 30, sharing the city's lime with every other stone work."""
    own: Dict[str, float] = {}
    others: Dict[str, float] = {}
    for w in (getattr(getattr(sim, "obras", None), "works", None) or []):
        into = own if w.get("_owner") is agent else others
        for g, q in (w.get("needs") or {}).items():
            into[g] = into.get(g, 0.0) + float(q or 0.0)
    reserve = getattr(getattr(sim, "town", None), "endowment", None) or {}
    worst: Optional[Tuple[str, float, float, float]] = None
    for g, q in materials.items():
        need = float(q) + own.get(g, 0.0) - float(agent.inventory.get(g, 0.0) or 0.0)
        wanted = others.get(g, 0.0)
        if need <= 0 or wanted <= 0:
            continue
        held = float(reserve.get(g, 0.0) or 0.0) + sum(
            float(a.inventory.get(g, 0.0) or 0.0) for a in getattr(sim, "agents", [])
            if a is not agent and not getattr(a, "bankrupt", False)
            and any(_output_good(b) == g for b in _npc_buildings(a)))
        if wanted > held and (worst is None or wanted - held > worst[2] - worst[3]):
            worst = (g, need, wanted, held)
    return worst


def _queue_note(sim: Any, agent: Any, p: dict) -> str:
    """The shortage in words for the briefing; "" where there is none."""
    w = materials_queue(sim, agent, p["materials"])
    if w is None:
        return ""
    return "but {}: other open works want {:.0f}, the city has {:.0f} on hand; it is shared among them".format(w[0], w[2], w[3])


def _price_bounds(good: str) -> Tuple[float, float]:
    from c1600.sim.resources import price_bounds
    return price_bounds(good)


def _market_price(sim: Any, good: str) -> float:
    log = getattr(sim, "log", None) or []
    if log:
        p = (log[-1].get("market") or {}).get(good)
        if isinstance(p, (int, float)):
            return float(p)
    return BASE_PRICES[good]


# Houses whose orders stay in force until they change them (the model-driven cast).
# For them HOLD means "change nothing"; for everyone else it hands the house back
# to its rules and orders lapse after AGENT_ACTION_TTL turns.
PERSISTENT_HOUSES = {c.strip() for c in os.environ.get("CEREBRO_CAST", "").split(",") if c.strip()}


def would_pass(sim: Any, name: str, action_text: str, turn: int) -> bool:
    """Whether a REBUILD / REPAIR order would pass its gates, asked dry: nothing is
    opened or recorded (the works gates have no other side effect; use preview() for
    orders that move money or state)."""
    global _DRY
    act = parse_action(action_text)
    if act is None or act["verb"] not in WORKS_VERBS:
        raise ValueError("would_pass is for works orders: {!r}".format(action_text))
    was, _DRY = _DRY, True
    try:
        return bool(_apply_act(sim, name, action_text, act, turn)[0])
    finally:
        _DRY = was


def apply(sim: Any, name: str, action_text: str, turn: int,
          good_aliases: Optional[Dict[str, str]] = None) -> Tuple[bool, str]:
    """Validate and apply one action.  Returns (applied, message in Spanish)."""
    act = parse_action(action_text, good_aliases)
    if act is None:
        return _decide(sim, name, turn, action_text, None, False, "shape", "orden no reconocida")
    return _apply_act(sim, name, action_text, act, turn, good_aliases)


def _apply_act(sim: Any, name: str, action_text: str, act: dict, turn: int,
               good_aliases: Optional[Dict[str, str]] = None) -> Tuple[bool, str]:
    """One parsed order through the gates. Text orders and JSON orders both end here."""
    if act["verb"] in MESSAGE_VERBS:
        label = lambda g: (good_aliases or {}).get(g, g.replace("_", " "))
        passed, message = _message(sim, name, act, turn, label)
        gate = "passed" if passed else act.pop("_gate", "standing")
        act.pop("_gate", None)
        return _decide(sim, name, turn, action_text, act, passed, gate, message)
    governs = VERBS[act["verb"]].get("who") == "governor"
    if name == GOVERNOR or governs:
        if name != GOVERNOR:
            return _decide(sim, name, turn, action_text, act, False, "standing", "sólo el Gobernador puede ordenar eso")
        if not governs and act["verb"] != "HOLD":
            return _decide(sim, name, turn, action_text, act, False, "standing", "el Gobernador no dirige una casa")
        passed, message = _govern(sim, act, turn, lambda g: (good_aliases or {}).get(g, g.replace("_", " ")))
        gate = "passed" if passed else act.pop("_gate", "standing")
        act.pop("_gate", None)
        return _decide(sim, name, turn, action_text, act, passed, gate, message)
    agent = _find_agent(sim, name)
    if agent is None:
        return _decide(sim, name, turn, action_text, act, False, "standing", "no dirige una casa")
    if getattr(agent, "bankrupt", False):
        return _decide(sim, name, turn, action_text, act, False, "standing", "la casa está en quiebra")
    passed, message = _execute(sim, agent, name, act, turn, good_aliases)
    gate = "passed" if passed else act.pop("_gate", "standing")
    act.pop("_gate", None)
    return _decide(sim, name, turn, action_text, act, passed, gate, message)


def _input_good(b: Any) -> Optional[str]:
    attr = _INPUT_ATTR.get(str(getattr(b, "building_type", "")))
    chain = getattr(b, "chain", None)
    return getattr(chain, attr, None) if attr and chain is not None else None


def _buy(sim: Any, agent: Any, buildings: List[Any], act: dict, expires: int, label) -> Tuple[bool, str]:
    """STOCK (input order) through the gates. On refusal act["_gate"] names the gate that decided."""
    good = act["good"]
    users = [b for b in buildings if _input_good(b) == good]
    if not users:
        act["_gate"] = "standing"
        return False, "ningún taller suyo usa {}".format(label(good))
    allowed = getattr(sim, "goods_allowed", None)
    if allowed is not None and good not in allowed:
        act["_gate"] = "legality"
        return False, "{} no existe en esta época".format(label(good))
    b = max(users, key=lambda x: int(getattr(x, "_capacity_top", 0) or 0))
    key = (id(b), "input", good)
    if act["stock"] is None:                                         # back to the house rule
        b.player_input_orders.pop(good, None)
        _overrides.pop(key, None)
        return True, "deja la compra de {} a la regla de la casa".format(label(good))
    from c1600.sim.resources import RECIPES
    recipe = RECIPES.get(_output_good(b)) or {}
    per_batch = float((recipe.get("inputs") or {}).get(good, 1.0) or 1.0)
    batches = max(1, int(getattr(b, "_capacity_top", 0) or 0) // max(1, int(recipe.get("workers", 1) or 1)))
    price = _market_price(sim, good)
    cap = act.get("max_price")
    held = float(agent.inventory.get(good, 0.0) or 0.0)
    stock, notes = float(act["stock"]), []
    limit = per_batch * batches * config.AGENT_BUY_MAX_TURNS_OF_USE                 # rate
    if stock > limit:
        stock = limit
        notes.append("recortado a {:.0f}: {:.0f} vueltas de uso".format(limit, config.AGENT_BUY_MAX_TURNS_OF_USE))
    budget = max(0.0, float(agent.gold)) * config.AGENT_BUY_MAX_CASH_FRACTION       # means
    need = max(0.0, stock - held)
    if need > 0 and price > 0 and need * price > budget:
        affordable = held + budget / price
        if affordable < held + 1.0:
            act["_gate"] = "means"
            return False, "no hay caja para comprar {}".format(label(good))
        stock = float(int(affordable))
        notes.append("recortado a {:.0f}: la caja no da para más".format(stock))
    b.player_input_orders[good] = {"stock": round(stock, 1), "max_price": cap}
    _overrides[key] = (stock, expires)
    act["stock"] = round(stock, 1)
    msg = "manda tener siempre {:.0f} de {} en almacén (hay {:.0f}){}".format(
        stock, label(good), held, "" if cap is None else ", pagando hasta {:.2f}".format(cap))
    use_now = per_batch * (int(getattr(b, "workers", 0) or 0) // max(1, int(recipe.get("workers", 1) or 1)))
    if 0 < stock < use_now:
        notes.append("AVISO: sus brazos gastan {:.0f} por vuelta; con {:.0f} en almacén quedarán parados".format(use_now, stock))
    elif stock == 0:
        notes.append("AVISO: sin insumo el taller no produce")
    if cap is not None and cap < price:
        notes.append("el mercado está a {:.2f}: con ese tope puede no llegar nada".format(price))
    return True, msg + ("" if not notes else " [" + "; ".join(notes) + "]")


def _execute(sim: Any, agent: Any, name: str, act: dict, turn: int,
             good_aliases: Optional[Dict[str, str]]) -> Tuple[bool, str]:
    buildings = _npc_buildings(agent)
    persistent = name in PERSISTENT_HOUSES
    expires = 10 ** 9 if persistent else turn + config.AGENT_ACTION_TTL
    label = lambda g: (good_aliases or {}).get(g, g.replace("_", " "))

    if act["verb"] == "HOLD" and persistent:
        return True, "mantiene sus órdenes"

    if act["verb"] == "HOLD":
        lifted = 0
        for b in buildings:
            for key in [k for k in _overrides if k[0] == id(b)]:
                _lift(b, key)
                lifted += 1
        return True, "deja correr el negocio" if lifted == 0 else "retira sus órdenes y deja correr el negocio"

    if act["verb"] == "PETITION":
        return _petition(sim, name, act, turn, label)

    if act["verb"] == "SEEK":           # the house's line on its public card (A29, 2): a house with no works may write one
        from c1600.systems import cards
        ok, said, gate = cards.book(sim).write(name, act["text"], turn)
        if not ok:
            act["_gate"] = gate
            return False, said
        act["text"] = said
        return True, "su tarjeta dice ahora que busca: {}".format(said)

    if act["verb"] == "SMUGGLE":
        return _smuggle(sim, agent, name, act, turn, label)

    if act["verb"] == "PROBANZA":
        return _probanza(sim, agent, name, act, turn)

    if act["verb"] in HOUSE_POLITICS:
        return _house_politics(sim, agent, name, act, turn)

    if act["verb"] in CABILDO_VERBS:
        return _cabildo(sim, agent, name, act, turn, label)

    if act["verb"] == "BID":            # a contract, not an order to a building: a player's building house may bid too
        return _bid(sim, agent, name, act, turn)

    if act["verb"] == "FOUND":
        return _found(sim, agent, name, act, turn)

    if act["verb"] in ("CENSO", "REDIMIR"):
        return _censo(sim, agent, name, buildings, act, turn)

    if act["verb"] in FIEL_VERBS:       # the Fiel Ejecutor (fiel.py): before the building check, an officer may own none
        return _fiel(sim, agent, name, act, turn, label)

    if not buildings:
        return False, "no tiene talleres ni tierras que mandar"

    if act["verb"] in WORKS_VERBS:
        return _works(sim, agent, name, buildings, act, turn, label)

    if act["verb"] == "STOCK":
        return _buy(sim, agent, buildings, act, expires, label)

    if act["verb"] in ("GREMIO", "JOIN", "LEAVE"):
        return _gremio(sim, agent, name, buildings, act, turn, label)

    if act["verb"] in ("PRICE", "DUMP"):
        good = act["good"]
        b = next((x for x in buildings if _output_good(x) == good), None)
        if b is None:
            return False, "no vende {}".format(label(good))
        lo, hi = _price_bounds(good)
        current = b.player_price_targets.get(good) or b.ask_prices.get(good, BASE_PRICES[good])
        if act["verb"] == "PRICE":
            step = max(-config.AGENT_ACTION_MAX_PRICE_STEP,
                       min(config.AGENT_ACTION_MAX_PRICE_STEP, act["pct"] / 100.0))
            new = current * (1.0 + step)
        else:
            new = _market_price(sim, good) * config.AGENT_ACTION_DUMP_DISCOUNT
        new = round(max(lo, min(hi, new)), 2)
        if act["verb"] == "PRICE" and abs(new - current) < 0.005 and act["pct"] and (
                (act["pct"] < 0) == (current <= lo + 0.005)) and (
                current <= lo + 0.005 or current >= hi - 0.005):
            # Until 2026-12-13 this passed as "baja ropa: 12.00 -> 12.00": three clothiers cut at the floor for ten
            # turns of the live game of 2026-12-08 and their lessons went on saying "cut" (RUN_REVIEW, section 6, 3).
            act["_gate"] = "rate"
            at_floor = current <= lo + 0.005
            act["_lack"] = {"what": "price_bound", "bound": "floor" if at_floor else "ceiling", "good": good,
                            "at": round(lo if at_floor else hi, 2)}
            return False, ("{} ya está en el precio más bajo que admite la plaza ({:.2f}): no puede bajar más" if at_floor
                           else "{} ya está en el precio más alto que admite la plaza ({:.2f}): no puede subir más").format(
                               label(good), lo if at_floor else hi)
        b.player_price_targets[good] = new
        _overrides[(id(b), "price", good)] = (new, expires)
        verb = "liquida" if act["verb"] == "DUMP" else ("sube" if new > current else "baja")
        g = getattr(getattr(sim, "gremios", None), "gremios", {}).get(good)
        warn = ""
        if g is not None and name in g.members and new < g.floor * 0.995:
            warn = " [AVISO: bajo la postura del gremio ({:.2f}): es infracción, con multa]".format(g.floor)
        return True, "{} {}: {:.2f} → {:.2f} PoE{}".format(verb, label(good), current, new, warn)

    # HIRE / FIRE -- the building with the most room (hire) or most hands (fire)
    n = max(1, min(config.AGENT_ACTION_MAX_HEADCOUNT_STEP, act["n"]))
    cap = lambda x: int(getattr(x, "_capacity_top", 0) or 0)
    house_now = sum(int(getattr(x, "workers", 0) or 0) for x in buildings)
    if act.get("where"):
        if act["where"] not in _OUTPUT_ATTR:
            return False, "{} no contrata brazos por orden".format(act["where"])
        own = [x for x in buildings if str(getattr(x, "building_type", "")) in _OUTPUT_ATTR]
        named = [x for x in own if str(getattr(x, "building_type", "")) == act["where"]]
        kinds = sorted({_name(x) for x in own})
        if not named and len({str(getattr(x, "building_type", "")) for x in own}) == 1:
            named = own               # one kind of works only: the order can mean no other (a cotton mill told
                                      # "HIRE 2 workshop" was refused 15 turns running, live run 2026-12-07)
        if not named:
            return False, "la casa no tiene {}; tiene {}".format(act.get("place") or act["where"], ", ".join(kinds) or "ninguna obra que tome brazos")
        buildings = _of_place(named, act)
    if act["verb"] == "HIRE":
        standing = [x for x in buildings if str(getattr(x, "condition", "sound") or "sound") != "razed"]
        if not standing:              # hands in a ruin make nothing: the order passed and nobody came (same run)
            from c1600.systems import obras
            w = obras.open_work(buildings[0]) if getattr(sim, "obras", None) is not None else None
            act["_lack"] = {"what": "building", "where": str(getattr(buildings[0], "building_type", "")), "work_open": bool(w)}
            act["place"] = _name(buildings[0])
            return False, "{} en ruinas: nadie puede trabajar ahí hasta {}".format(
                _name(buildings[0]),
                "que acabe la obra abierta ({} vueltas)".format(w["turns_left"]) if w else "levantarlo (REBUILD)")
        buildings = standing
    if act["verb"] == "HIRE":
        b = max(buildings, key=lambda x: cap(x) - int(x.workers))
        act["place"] = _name(b)
        target = min(cap(b), int(b.workers) + n)
        crew = _crew(b)
        if 0 < target < crew:                     # fewer hands than a batch takes make nothing: a whole crew or none
            target = crew if cap(b) >= crew else int(b.workers)
        # means: no more hands to make what is not selling
        glut = unsold_glut(sim, agent, name, b) if target > int(b.workers) else None
        if glut:
            act["_gate"] = "means"
            act["_lack"] = {"what": "sales", "good": _output_good(b), "have": round(glut[0], 1), "sold_a_turn": round(glut[1], 1),
                            "where": str(getattr(b, "building_type", ""))}
            return False, "{}: hay {:.0f} de {} sin vender y la casa vende {:.0f} por vuelta; primero vender, después brazos".format(
                _name(b), glut[0], label(_output_good(b)), glut[1])
        # means: no more hands where the input on hand does not feed the hands already there
        works = [x for x in _npc_buildings(agent) if str(getattr(x, "building_type", "")) in _OUTPUT_ATTR]
        table = buildings_table(agent, works)                       # one row per works, in the same order
        row = table[next(i for i, x in enumerate(works) if x is b)] if any(x is b for x in works) and len(table) == len(works) else None
        # ...and a first crew only where the input on hand feeds one batch (QA 2026-12-04, N1: the round-up above put
        # a crew of two in a mill with no cotton, since the gate below looks only at the hands already there)
        if row and row["on_hand"] is not None and int(b.workers) < crew <= target:
            from c1600.sim.resources import RECIPES
            inp = _input_good(b)
            per = float(((RECIPES.get(_output_good(b)) or {}).get("inputs") or {}).get(inp, 0.0) or 0.0)
            if row["on_hand"] < per:
                act["_gate"] = "means"
                act["_lack"] = {"what": "input", "good": inp, "need": per, "have": round(float(row["on_hand"]), 1), "where": row["where"]}
                return False, "{}: un lote pide {:g} {} y hay {:.1f}; primero insumo, después brazos".format(
                    _name(b), per, inp, row["on_hand"])
        if row and row["enough_for"] is not None and row["can_make"] and target > int(b.workers) \
                and row["enough_for"] < row["can_make"] * config.AGENT_HIRE_MIN_INPUT_COVER:
            act["_gate"] = "means"
            act["_lack"] = {"what": "input", "good": _input_good(b), "need_for": row["can_make"], "have_for": row["enough_for"],
                            "where": row["where"]}
            return False, "{}: sus {} brazos pueden hacer {} y el insumo ({}) alcanza para {}; primero insumo, después brazos".format(
                _name(b), row["hands"], row["can_make"], row["takes"].split(" ", 1)[-1], row["enough_for"])
        # ...nor where the hands already there have stood part idle these last turns
        used = hands_used(sim, name, b)
        if row and row["enough_for"] is not None and target > int(b.workers) and used is not None \
                and used[0] < used[1] * config.AGENT_HIRE_MIN_USE:
            act["_gate"] = "means"
            act["_lack"] = {"what": "use", "made": round(used[0], 1), "could": round(used[1], 1), "turns": used[2], "where": row["where"]}
            return False, "{}: en las últimas {} vueltas sus brazos hicieron {:.0f} de las {:.0f} piezas que podían; primero insumo, después brazos".format(
                _name(b), used[2], used[0], used[1])
    else:
        # the cut comes from the building with most hands that keeps a whole crew after it (Daniel, 2026-12-04, D19:
        # take it from another building rather than close one); only when none can is a building cut to nothing,
        # since one hand left where a batch takes two makes nothing and costs wages
        keeps = [x for x in buildings if int(x.workers) - n >= _crew(x)]
        b = max(keeps or buildings, key=lambda x: int(x.workers))
        act["place"] = _name(b)
        target = max(0, int(b.workers) - n)
        if 0 < target < _crew(b):
            target = 0
    before = int(b.workers)
    if target == before:
        return False, "no hay margen para {} brazos".format("contratar" if act["verb"] == "HIRE" else "despedir")
    b.player_worker_target = target
    _overrides[(id(b), "workers", "")] = (float(target), expires)
    from c1600.systems import obras
    return True, "{} brazos en {}: {} → {} (la casa entera: {} → {})".format(
        "contrata" if target > before else "despide", obras.place_art(b, "el"),
        before, target, house_now, house_now + target - before)


_SPEND_ATTR = {"garrison": "garrison_spend", "guards": "guards_spend", "patrols": "patrols_spend", "sanitation": "sanitation_spend",
               "housing": "housing_spend", "escolta": "escolta_real_spend"}
_LINE_ES = {"garrison": "la guarnición y oficiales (situado)", "guards": "guardias", "patrols": "patrullas", "sanitation": "sanidad", "housing": "vivienda", "escolta": "escolta real"}


def spend_full_effect(line: str) -> float:
    """PoE per turn at which a spending line reaches its full effect."""
    if line == "garrison":
        return float(config.CROWN_ENDOWMENT_POOR + config.CROWN_ENDOWMENT_MIDDLE + config.CROWN_ENDOWMENT_HIGH)
    return float({"guards": config.GOV_GUARDS_MAX, "patrols": config.GOV_PATROLS_MAX, "sanitation": config.GOV_SANITATION_MAX,
                  "housing": config.GOV_HOUSING_MAX, "escolta": config.ESCOLTA_REAL_MAX}[line])


def spend_order_top(sim: Any, line: str) -> float:
    """Most a Governor's order may pay a line each turn. It is the limit the rule Governor works under:
    GOV_ORDER_SPEND_MAX_MULT times full effect, or the rule's own cap when a full chest has raised
    it further (ruled 2026-12-04: the agent's limit is raised to the rule's). The chest does not
    raise the escolta, for the rule or for the agent."""
    if line == "garrison":
        return float(getattr(sim.governor, "situado_received", 0.0) or spend_full_effect("garrison")) * 1.25
    mult = config.GOV_ORDER_SPEND_MAX_MULT
    if line != "escolta":
        rule = float(getattr(sim.governor, "cap_mult", 1.0) or 1.0)
        if line == "housing" and getattr(sim.governor, "ratchet_mode", "") in ("investment", "stimulus"):
            rule *= 1.25                           # the rule's own housing boost with a full chest
        mult = max(mult, rule)
    return spend_full_effect(line) * mult


def _matter(sim: Any, act: dict) -> Tuple[str, Optional[float], Optional[float], str]:
    """(subject, value asked, value in force now, canonical text) of a TAX / TARIFF / SPEND order."""
    d = sim.directives
    if act["verb"] == "TAX":
        want = act["rate"]
        return "", want, float(sim.governor.tax_rate), "TAX auto" if want is None else "TAX {:g}%".format(want * 100)
    if act["verb"] == "TARIFF":
        return act["good"], act["rate"], float(d.trade_policy.import_tariff(act["good"])), \
            "TARIFF {} {:g}%".format(act["good"], act["rate"] * 100)
    cur = float(getattr(sim.governor, _SPEND_ATTR[act["line"]], 0.0))
    return act["line"], act["amount"], cur, "SPEND {} {}".format(act["line"], "auto" if act["amount"] is None else "{:g}".format(act["amount"]))


def _petition(sim: Any, name: str, act: dict, turn: int, label) -> Tuple[bool, str]:
    book, ask = getattr(sim, "petitions", None), act["ask"]
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay a quién pedir en esta partida"
    allowed = getattr(sim, "goods_allowed", None)
    if ask["verb"] == "TARIFF" and allowed is not None and ask["good"] not in allowed:
        act["_gate"] = "legality"
        return False, "{} no existe en esta época".format(label(ask["good"]))
    if name in book.open:
        act["_gate"] = "rate"
        return False, "ya tiene una petición abierta ({}): espere respuesta".format(book.open[name]["text"])
    subject, want, base, text = _matter(sim, ask)
    book.file(name, ask["verb"], subject, want, base, text, turn)
    act["text"] = text
    return True, "eleva petición al Gobernador: {}".format(text)


def _govern(sim: Any, act: dict, turn: int, label) -> Tuple[bool, str]:
    """The Governor's orders, through the gates, onto PlayerDirectives (the levers governor.py already obeys)."""
    d, book, verb = sim.directives, getattr(sim, "petitions", None), act["verb"]
    if verb == "HOLD":
        return True, "mantiene sus órdenes"
    if verb in GOV_POLITICS:
        return _gov_politics(sim, act, turn)
    if verb == "VETO":
        return _veto(sim, act, turn)
    if verb == "DENY" and act.get("licence") == "request":
        return _answer_request(sim, act, turn, grant=False)
    if verb == "DENY":
        house = next((h for h in (book.open if book else {}) if h.lower() == act["house"].lower()), None)
        if house is None:
            act["_gate"] = "standing"
            return False, "{} no tiene petición abierta".format(act["house"])
        p = book.deny(house, turn)
        return True, "deniega a {} su petición ({})".format(house, p["text"])
    subject, want, cur, text = _matter(sim, act)
    note = ""
    if verb == "TAX":
        if want is None:
            d.tax_rate_override, new = None, None
            msg = "devuelve la alcabala a la regla de la Real Hacienda"
        else:
            new = max(cur - config.GOV_ORDER_TAX_STEP, min(cur + config.GOV_ORDER_TAX_STEP, want))      # rate
            new = round(max(config.GOV_ORDER_TAX_MIN, min(config.GOV_ORDER_TAX_MAX, new)), 4)
            if abs(new - want) > 1e-6:
                note = " [recortado: un punto por orden, entre {:.0%} y {:.0%}]".format(config.GOV_ORDER_TAX_MIN, config.GOV_ORDER_TAX_MAX)
            d.tax_rate_override = new
            act["rate"] = new
            msg = "alcabala: {:.1%} → {:.1%}".format(cur, new)
    elif verb == "TARIFF":
        allowed = getattr(sim, "goods_allowed", None)
        if allowed is not None and act["good"] not in allowed:
            act["_gate"] = "legality"
            return False, "{} no existe en esta época".format(label(act["good"]))
        new = max(cur - config.GOV_ORDER_TARIFF_STEP, min(cur + config.GOV_ORDER_TARIFF_STEP, want))    # rate
        new = round(max(0.0, min(config.GOV_ORDER_TARIFF_MAX, new)), 4)
        if abs(new - want) > 1e-6:
            note = " [recortado: {:.0%} por orden]".format(config.GOV_ORDER_TARIFF_STEP)
        d.trade_policy.import_tariffs[act["good"]] = new
        act["rate"] = new
        msg = "arancel de {}: {:.0%} → {:.0%}".format(label(act["good"]), cur, new)
    else:  # SPEND
        new = want
        if want is None:
            d.spending_orders.pop(act["line"], None)
            msg = "devuelve el gasto de {} a la regla de la Real Hacienda".format(_LINE_ES[act["line"]])
        else:
            top = spend_order_top(sim, act["line"])                                                    # rate
            new = round(max(0.0, min(top, float(want))), 1)
            if new < want:
                note = " [recortado al máximo de la partida: {:.0f}]".format(top)
            situado = float(getattr(sim.governor, "situado_received", 0.0))
            ordered = sum(v for k, v in d.spending_orders.items() if k != act["line"]) + new
            if act["line"] != "garrison" and "garrison" not in d.spending_orders:
                ordered += situado                      # the garrison is paid in full unless he has ordered otherwise
            income = situado + float(getattr(sim.governor, "_prev_tax_per_turn", 0.0) or 0.0) \
                + float(getattr(sim.governor, "customs_revenue_this_turn", 0.0) or 0.0)
            if new > cur and ordered > float(sim.governor.treasury) + income:                                    # means
                act["_gate"] = "means"
                return False, "el tesoro ({:.0f} pesos) y lo que entra por vuelta ({:.0f}) no cubren lo mandado gastar ({:.0f})".format(
                    sim.governor.treasury, income, ordered)
            d.spending_orders[act["line"]] = new
            act["amount"] = new
            msg = "gasto en {}: {:.0f} → {:.0f} pesos por vuelta".format(_LINE_ES[act["line"]], cur, new)
    answered = book.resolve(verb, subject, new, turn) if book else []
    return True, msg + note + ("" if not answered else " — responde a " + "; ".join(answered))


def _makers(sim: Any, good: str) -> List[Any]:
    return [a for a in (getattr(sim, "agents", []) or []) if not getattr(a, "bankrupt", False)
            and any(_output_good(b) == good for b in (getattr(a, "buildings", None) or []))]


def _hold_floor(sim: Any, good: str) -> None:
    """Price orders given before the floor existed are lifted to it; later ones are the house's own choice."""
    g = getattr(sim.gremios, "gremios", {}).get(good)
    if g is None:
        return
    for a in _makers(sim, good):
        if a.name not in g.members:
            continue
        for b in a.buildings:
            cur = (getattr(b, "player_price_targets", None) or {}).get(good)
            if cur is not None and cur < g.floor:
                b.player_price_targets[good] = round(g.floor, 2)
                key = (id(b), "price", good)
                if key in _overrides:
                    _overrides[key] = (round(g.floor, 2), _overrides[key][1])


def _gremio(sim: Any, agent: Any, name: str, buildings: List[Any], act: dict, turn: int, label) -> Tuple[bool, str]:
    """GREMIO / JOIN / LEAVE through the gates."""
    book, good, verb = getattr(sim, "gremios", None), act["good"], act["verb"]
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay gremios en esta partida"
    if not any(_output_good(b) == good for b in (getattr(agent, "buildings", None) or [])):
        act["_gate"] = "standing"
        return False, "no fabrica {}".format(label(good))
    allowed = getattr(sim, "goods_allowed", None)
    if allowed is not None and good not in allowed:
        act["_gate"] = "legality"
        return False, "{} no existe en esta época".format(label(good))
    g = book.gremios.get(good)
    member = g is not None and name in g.members
    if verb == "LEAVE":
        if not member:
            act["_gate"] = "standing"
            return False, "no es miembro de un gremio de {}".format(label(good))
        return True, "{} de {}".format(book.leave(name, good, turn), label(good))
    if book.is_banned(name, good, turn):
        act["_gate"] = "standing"
        return False, "expulsado del gremio de {}: no puede volver todavía".format(label(good))
    if verb == "GREMIO":
        if g is not None and not member:
            act["_gate"] = "standing"
            return False, "ya hay gremio de {}: use JOIN {}".format(label(good), good)
        if g is None and len(_makers(sim, good)) < config.GREMIO_MIN_MEMBERS:
            act["_gate"] = "standing"
            return False, "es el único que fabrica {}: no hay con quién agremiarse".format(label(good))
        if member and abs(g.floor - act["floor"]) < 0.005:
            act["_gate"] = "rate"
            return False, "{:.2f} ya es la postura del gremio".format(g.floor)
        if member and g.motion and g.motion["by"] == name and abs(g.motion["floor"] - act["floor"]) < 0.005:
            act["_gate"] = "rate"
            return False, "su propuesta de {:.2f} sigue abierta: falta que otro miembro la apoye".format(act["floor"])
        lo, hi = _price_bounds(good)
        floor = round(max(lo, min(hi, act["floor"])), 2)
        note = "" if floor == round(act["floor"], 2) else " [ajustada a {:.2f}: límites de precio]".format(floor)
        act["floor"] = floor
        return True, "{} para {}{}".format(book.propose(name, good, floor, turn), label(good), note)
    # JOIN
    if member and not g.motion:
        act["_gate"] = "standing"
        return False, "ya es miembro y no hay propuesta que apoyar"
    if g is None and good not in book.proposals:
        act["_gate"] = "standing"
        return False, "nadie ha propuesto gremio de {}: use GREMIO {} <postura>".format(label(good), good)
    if g is None and book.proposals[good]["by"] == name:
        act["_gate"] = "standing"
        return False, "la propuesta es suya: falta que otro fabricante la acepte"
    msg = book.join(name, good, turn)
    _hold_floor(sim, good)
    return True, "{} — {}".format(label(good), msg)


def rule_house_orders(sim: Any, turn: int) -> int:
    """Rule-driven houses answer open proposals and motions with the same verbs and gates.
    Rule: accept a floor that is not under the house's own asking price by more than a margin."""
    book, n = getattr(sim, "gremios", None), 0
    if book is None:
        return 0
    open_ = [(good, p["floor"], p["by"], p["declined"]) for good, p in book.proposals.items()]
    open_ += [(good, g.motion["floor"], g.motion["by"], g.motion.setdefault("declined", []))
              for good, g in book.gremios.items() if g.motion]
    for good, floor, by, declined in open_:
        g = book.gremios.get(good)
        for a in _makers(sim, good):
            if a.name == by or a.name in PERSISTENT_HOUSES or a.name in declined or getattr(a, "is_player", False):
                continue
            if g is not None and (a.name not in g.members or a.name in g.motion["agreed"]):
                continue
            ask = min([b.ask_prices.get(good, 0.0) for b in a.buildings if _output_good(b) == good] or [0.0])
            if ask > 0 and floor >= ask * config.GREMIO_RULE_JOIN_MIN:
                apply(sim, a.name, "JOIN " + good, turn)
                n += 1
            else:
                declined.append(a.name)
    return n


def _cheap_for(sim: Any, good: str, mult: float, turns: int) -> bool:
    """The good's price has averaged mult x its base or less over the last turns."""
    hist = (getattr(getattr(sim, "market", None), "price_history", {}).get(good) or [])[-int(turns):]
    base = float(BASE_PRICES.get(good, 0.0) or 0.0)
    return len(hist) >= int(turns) and base > 0 and sum(hist) / len(hist) <= base * float(mult)


def _its_turn(sim: Any, good: str, turn: int) -> bool:
    """One turn in RULE_OPENER_EVERY is the good's own: no state to save, and the goods do not all move at once."""
    every = max(1, int(config.RULE_OPENER_EVERY))
    return int(_roll(sim, "opener", good) * every) == int(turn) % every


def rule_house_openers(sim: Any, turn: int) -> int:
    """Rule-driven houses open what until now they only answered (ruling A3; the config block RULE_GREMIO_ON...):
    a guild proposed, a loan asked, contraband landed and denounced, a tariff petitioned. Each is the agent's own
    verb through the same gates; at most one of each kind a turn; the first house by name where several qualify
    equally. Returns the orders that passed."""
    from c1600.systems import fiel, obras, politics as _p
    pol, gremios, msgs, pets = _sim_politics(sim), getattr(sim, "gremios", None), getattr(sim, "messages", None), getattr(sim, "petitions", None)
    houses = sorted((a for a in (getattr(sim, "agents", None) or []) if _rule_house(sim, a.name) and _npc_buildings(a)
                     and not any(getattr(b, "is_player_owned", False) for b in a.buildings)), key=lambda a: a.name)
    made = sorted({g for a in houses for g in (_output_good(b) for b in a.buildings) if g})
    n = 0
    # 1. A guild: the richest rule maker of a good that has stayed cheap proposes one at the makers' dearest ask.
    if config.RULE_GREMIO_ON and gremios is not None:
        for good in made:
            if good in gremios.gremios or good in gremios.proposals or not _its_turn(sim, good, turn) \
                    or not _cheap_for(sim, good, config.RULE_GREMIO_PRICE_MULT, config.RULE_GREMIO_TURNS):
                continue
            makers = _makers(sim, good)
            mine = [a for a in houses if a in makers and not gremios.is_banned(a.name, good, turn)]
            asks = [b.ask_prices.get(good, 0.0) for a in makers for b in a.buildings if _output_good(b) == good]
            if len(makers) < int(config.GREMIO_MIN_MEMBERS) or not mine or max(asks or [0.0]) <= 0:
                continue
            a = max(mine, key=lambda x: (float(x.gold), x.name))
            if apply(sim, a.name, "GREMIO {} {:.2f}".format(good, max(asks)), turn)[0]:
                n += 1
                break
    # 2. A loan: a house short of cash that owes nobody asks the richest house.
    if config.RULE_BORROW_ON and pol is not None and msgs is not None:
        rate = (float(_p._cfg("RULE_LEND_RATE_MIN")) + float(_p._cfg("RULE_BORROW_RATE_MAX"))) / 2.0
        asking = {o["from"] for o in msgs.open.values() if o["terms"].get("verb") in ("LOAN", "BORROW")}
        for a in houses:
            if float(a.gold) >= float(_p._cfg("RULE_BORROW_CASH")) or pol.owed_by(a.name) or a.name in asking:
                continue
            amount = float(config.RULE_BORROW_AMOUNT)
            lenders = [x for x in (getattr(sim, "agents", None) or []) if x is not a and not getattr(x, "bankrupt", False)
                       and not getattr(x, "is_player", False) and float(x.gold) * float(_p._cfg("LOAN_MAX_SHARE")) >= amount]
            if not lenders:
                continue
            to = max(lenders, key=lambda x: (float(x.gold), x.name))
            if apply(sim, a.name, "OFFER {} | BORROW {:.0f} {:g}% {}".format(to.name, amount, 100.0 * rate, int(config.RULE_BORROW_TURNS)), turn)[0]:
                n += 1
                break
    # 3. Contraband: a head who may cheat lands an input that comes by sea, when it is well under the plaza's price.
    if config.RULE_SMUGGLE_ON and pol is not None:
        for a in houses:
            if not fiel.would_cheat(sim, a.name) or any(r["house"] == a.name and turn - r["turn"] <= int(_p._cfg("SMUGGLE_MEMORY"))
                                                        for r in pol.contraband):
                continue
            done = False
            for good in sorted({g for b in a.buildings for g in [_input_good(b)] if g and g in config.FOB_PRICES}):
                unit = float(config.FOB_PRICES[good]) * float(_p._cfg("SMUGGLE_PRICE_MULT"))
                qty = int(min(config.RULE_SMUGGLE_QTY, _p._cfg("SMUGGLE_MAX_QTY")))
                if unit > _market_price(sim, good) * (1.0 - float(config.RULE_SMUGGLE_MARGIN)) \
                        or float(a.inventory.get(good, 0.0) or 0.0) >= qty * float(config.RULE_SMUGGLE_STOCK_TURNS) \
                        or unit * qty > max(0.0, float(a.gold)) * float(_p._cfg("SMUGGLE_MAX_SHARE")) \
                        or float(a.gold) - unit * qty < obras.running_cost(a) * int(config.RULE_WORKS_CASH_TURNS):
                    continue
                done = apply(sim, a.name, "SMUGGLE {} {}".format(good, qty), turn)[0]
                break
            if done:
                n += 1
                break
    # 4. A denunciation: a rule house that makes or uses the good of a hidden landing may denounce the house.
    if config.RULE_DENOUNCE_ON and pol is not None:
        reach = int(_p._cfg("SMUGGLE_MEMORY"))
        open_by = {c["by"] for c in pol.open_cases() if c.get("kind") == "denounce"}
        accused = {c["against"] for c in pol.open_cases() if c.get("kind") == "denounce"}
        for r in [r for r in pol.contraband if r["status"] == "hidden" and 0 < turn - r["turn"] <= reach and r["house"] not in accused]:
            near = [a for a in houses if a.name != r["house"] and a.name not in open_by
                    and any(r["good"] in (_output_good(b), _input_good(b)) for b in a.buildings)
                    and _roll(sim, "denounce", turn, r["id"], a.name) < float(config.RULE_DENOUNCE_CHANCE)]
            if near and apply(sim, near[0].name, "DENOUNCE {}".format(r["house"]), turn)[0]:
                n += 1
                break
    # 5. A petition: the richest rule maker of a cheap good that also comes by sea asks the Governor for a higher
    #    tariff on it, and gives first what his favour still asks (as a rule house does before it founds).
    if config.RULE_PETITION_ON and pets is not None and pol is not None:
        need_f = float(_p._cfg("GOV_RULE_FAVOUR_GRANT"))
        for good in made:
            cur = float(sim.directives.trade_policy.import_tariff(good))
            if good not in config.FOB_PRICES or not _its_turn(sim, good, turn) \
                    or cur >= min(float(config.GOV_ORDER_TARIFF_MAX), float(config.RULE_PETITION_TARIFF_MAX)) - 1e-9 \
                    or not _cheap_for(sim, good, config.RULE_PETITION_PRICE_MULT, config.RULE_GREMIO_TURNS) \
                    or any(p.get("verb") == "TARIFF" and p.get("subject") == good for p in pets.open.values()):
                continue
            mine = [a for a in houses if a.name not in pets.open and any(_output_good(b) == good for b in a.buildings)]
            if not mine:
                continue
            a = max(mine, key=lambda x: (float(x.gold), x.name))
            gift = max(0.0, need_f - pol.favour(a.name, turn))
            gift = gift + float(config.RULE_FOUND_GIFT_MARGIN) if gift > 0 else 0.0
            if gift > 0 and gift <= float(a.gold) * float(_p._cfg("GIFT_MAX_SHARE")) \
                    and float(a.gold) - gift >= obras.running_cost(a) * int(config.RULE_PETITION_CASH_TURNS):
                apply(sim, a.name, "GIFT {} {:.0f}".format(GOVERNOR, gift), turn)
            want = min(float(config.GOV_ORDER_TARIFF_MAX), float(config.RULE_PETITION_TARIFF_MAX), cur + float(config.GOV_ORDER_TARIFF_STEP))
            if apply(sim, a.name, "PETITION TARIFF {} {:.0f}%".format(good, 100.0 * want), turn)[0]:
                n += 1
                break
    return n


def _lift(b: Any, key: Tuple[int, str, str]) -> None:
    """Remove one override, but only if it is still the value we set --
    a human player's own setting is never undone."""
    value, _ = _overrides.pop(key, (None, 0))
    _, kind, good = key
    if kind == "input":
        if (b.player_input_orders.get(good) or {}).get("stock") == round(float(value), 1):
            b.player_input_orders.pop(good, None)
    elif kind == "price":
        if b.player_price_targets.get(good) == value:
            b.player_price_targets.pop(good, None)
    elif b.player_worker_target is not None and float(b.player_worker_target) == value:
        b.player_worker_target = None


def expire(sim: Any, turn: int) -> int:
    """Lift every override whose time is up.  Call once per turn, before run_turn()."""
    hold_cast_hands(sim)
    due = [k for k, (_, until) in _overrides.items() if until <= turn]
    if not due:
        return 0
    by_id = {id(b): b for a in (getattr(sim, "agents", []) or [])
             for b in (getattr(a, "buildings", None) or [])}
    for key in due:
        b = by_id.get(key[0])
        if b is None:
            _overrides.pop(key, None)
        else:
            _lift(b, key)
    return len(due)


def hold_cast_hands(sim: Any) -> int:
    """A cast house's hands are its agent's to set: each of its works with no head-count order is held at the hands
    it has now, so only HIRE and FIRE move them.  Until 2026-12-07 the building's own rule went on hiring for a cast
    house that had given no accepted order (live run, seed 1700: a bakery went 3 -> 21 hands and a cotton mill
    3 -> 24 with no hiring of their own, at a loss).  A player's buildings and the Governor are not touched."""
    held = 0
    for a in (getattr(sim, "agents", None) or []):
        if a.name not in PERSISTENT_HOUSES or getattr(a, "bankrupt", False) or getattr(a, "is_player", False):
            continue
        for b in _npc_buildings(a):
            kind = str(getattr(b, "building_type", ""))               # an empty works takes its first crew by the rule
            if kind in _OUTPUT_ATTR and b.player_worker_target is None and int(b.workers) > 0:
                b.player_worker_target = int(b.workers)
                _overrides[(id(b), "workers", "")] = (float(b.player_worker_target), 10 ** 9)
                held += 1
    return held


def active_count() -> int:
    return len(_overrides)


# ---------------------------------------------------------------------------
# Typed orders (docs/agents/AGENT_ARCHITECTURE_REVIEW.md, step 1)
# A decision carries up to MAX_ORDERS orders as JSON objects. What an agent may
# write is narrowed to what it can do now (orders_open / decision_schema); every
# order still passes the same gates through _apply_act.
# ---------------------------------------------------------------------------

_ORDER_FIELDS = ("good", "pct", "n", "where", "level", "max_price", "floor", "rate", "line", "amount", "house", "auto")


def order_text(act: dict) -> str:
    """Canonical text of a parsed order: what memory, logs and the screen show."""
    v = act["verb"]
    if v in ("HOLD",):
        return "HOLD"
    if v == "PRICE":
        return "PRICE {} {:+g}%".format(act["good"], act["pct"])
    if v in ("DUMP", "JOIN", "LEAVE"):
        return "{} {}".format(v, act["good"])
    if v in ("HIRE", "FIRE"):
        return "{} {}{}".format(v, act["n"], " " + (act.get("place") or act["where"]) if act.get("where") else "")
    if v == "STOCK":
        return "STOCK {} {}{}".format(act["good"], "auto" if act["stock"] is None else "{:g}".format(act["stock"]),
                                      "" if act.get("max_price") is None else " max {:g}".format(act["max_price"]))
    if v == "GREMIO":
        return "GREMIO {} {:g}".format(act["good"], act["floor"])
    if v == "TAX":
        return "TAX auto" if act["rate"] is None else "TAX {:g}%".format(act["rate"] * 100)
    if v == "TARIFF":
        return "TARIFF {} {:g}%".format(act["good"], act["rate"] * 100)
    if v == "SPEND":
        return "SPEND {} {}".format(act["line"], "auto" if act["amount"] is None else "{:g}".format(act["amount"]))
    if v == "DENY":
        return "DENY {}{}".format(act["house"], " request" if act.get("licence") == "request" else "")
    if v in ("PETITION", "RESOLVE"):
        return v + " " + order_text(act["ask"])
    if v in ("ACCEPT", "REJECT"):
        return "{} #{}".format(v, act["ref"])
    if v == "SAY":
        return "SAY {}".format(act["to"])
    if v == "SPY":
        return "SPY {}".format(act["to"])
    if v == "OFFER":
        from c1600.systems import messages as _m
        return "OFFER {}: {}".format(act["to"], _m.terms_text(act["terms"]))
    if v in ("GIFT", "REPAY", "SEIZE", "FINE"):
        return "{} {} {:g}".format(v, act["house"], act["amount"])
    if v in ("DEMAND", "FORGIVE", "PARDON", "DISMISS"):
        return "{} {}".format(v, act["house"])
    if v in ("GRANT", "REVOKE"):
        return "{} {} {}".format(v, act["house"], act["licence"])
    if v in ("STAND", "WITHDRAW"):
        return v
    if v == "SEEK":
        return "SEEK {}".format(act["text"])
    if v == "PROBANZA":
        return "PROBANZA" + (" {:g}".format(act["amount"]) if act.get("amount") else "")
    if v == "SMUGGLE":
        return "SMUGGLE {} {}".format(act["good"], act["n"])
    if v == "REBUILD":
        return "REBUILD {} {}".format(act.get("place") or act["where"], act["material"])
    if v == "REPAIR":
        return "REPAIR {}".format(act.get("place") or act["where"])
    if v == "FOUND":
        return "FOUND {}{}".format(act["place"], " " + act["material"] if act.get("material") else "")
    if v == "BID":
        return "BID {} {:g}".format(act["obra"], act["price"])
    if v == "CENSO":
        return "CENSO {} {:g}".format(act.get("place") or act["where"], act["amount"])
    if v == "REDIMIR":
        return "REDIMIR {}".format(act.get("place") or act["where"])
    if v == "OVERCHARGE":
        return "OVERCHARGE {}".format(act["good"])
    if v == "INSPECT":
        return "INSPECT {}".format(act["house"])
    if v == "BRIBE":
        return "BRIBE {:g}".format(act["amount"])
    if v in ("DENOUNCE", "INQUIRE"):
        return "{} {}".format(v, act["house"])
    if v in ("VOTE", "NOMINATE"):
        return "{} {}".format(v, act["house"])
    if v in ("AYE", "NAY", "VETO"):
        return "{} #{}".format(v, act["n"])
    if v == "TASA":
        return "TASA {} {:g}".format(act["good"], act["amount"])
    if v == "BREAK":
        return "BREAK {}".format(act["good"])
    return v


def _alive_names(sim: Any) -> set:
    return {a.name for a in (getattr(sim, "agents", []) or []) if not getattr(a, "bankrupt", False)}


def _truth(sim: Any):
    """One figure from the real books, for intel.py to check a claim against (None: not known)."""
    def truth(name: str, fact: str, good: str) -> Optional[float]:
        a = _find_agent(sim, name)
        if a is None:
            return None
        if fact == "GOLD":
            return float(a.gold)
        if fact == "STOCK":
            return float(a.inventory.get(good, 0.0) or 0.0)
        asks = [float(b.ask_prices.get(good, 0.0) or 0.0) for b in (getattr(a, "buildings", None) or []) if _output_good(b) == good]
        asks = [x for x in asks if x > 0]
        return min(asks) if asks else None
    return truth


def _look(sim: Any):
    """What an inquiry into one house's books finds: cash, the largest stocks, the prices it asks."""
    def look(name: str) -> Optional[dict]:
        a = _find_agent(sim, name)
        if a is None or getattr(a, "bankrupt", False):
            return None
        inv = sorted(((g, float(n or 0.0)) for g, n in (a.inventory or {}).items()), key=lambda kv: -kv[1])
        stock = {g: round(n, 1) for g, n in inv[:5] if n >= 0.5}
        price: Dict[str, float] = {}
        for b in (getattr(a, "buildings", None) or []):
            g = _output_good(b)
            p = float(b.ask_prices.get(g, 0.0) or 0.0) if g else 0.0
            if g and p > 0:
                price[g] = round(min(p, price.get(g, p)), 2)
        return {"GOLD": round(float(a.gold), 0), "STOCK": stock, "PRICE": price}
    return look


def _pay_report(sim: Any):
    """Payment for a sold report: the same as a private sale (the alcabala goes to the treasury; no money is made)."""
    def pay(buyer: str, seller: str, amount: float, turn: int) -> Tuple[bool, str]:
        b, s = _find_agent(sim, buyer), _find_agent(sim, seller)
        if b is None or s is None:
            return False, "casa desconocida"
        if amount > max(0.0, float(b.gold)) * config.MSG_DEAL_MAX_CASH_FRACTION:
            return False, "{} no tiene caja para {:.0f} pesos".format(buyer, amount)
        tax = round(amount * float(getattr(sim.governor, "tax_rate", 0.0)), 2)
        b.gold -= amount
        s.gold += amount - tax
        sim.governor.treasury += tax
        return True, ""
    return pay


def _claims(sim: Any, name: str, to: str, act: dict, turn: int) -> str:
    """The claims a letter carries go to the book (which checks them against the real books and says nothing).
    A claim the gates refuse is dropped; the letter still goes."""
    ib, cl = getattr(sim, "intel", None), act.get("claims") or []
    if ib is None or not cl:
        return ""
    if to == GOVERNOR:
        return "; el Gobernador no recibe informes"
    alive, truth, done, dropped = _alive_names(sim), _truth(sim), 0, []
    for c in cl:
        about = _canon(sim, c.get("about", ""))
        if about is None or about == GOVERNOR:
            dropped.append("casa desconocida: {}".format(c.get("about")))
            continue
        _c, gate, why = ib.claim(turn, name, to, about, c["fact"], c.get("good") or "", c["value"], truth, alive, "SAY")
        if gate:
            dropped.append(why)
        else:
            done += 1
    return ("; con {} afirmación(es)".format(done) if done else "") + ("; descartada: " + "; ".join(dropped) if dropped else "")


def _spy(sim: Any, name: str, to: str, act: dict, turn: int) -> Tuple[bool, str]:
    """Pay to have another house's books looked into. The figures reach the briefing next turn."""
    from c1600.systems import intel as _intel
    from c1600.sim import ledger
    ib, a = getattr(sim, "intel", None), _find_agent(sim, name)
    if ib is None or a is None:
        act["_gate"] = "legality"
        return False, "no hay averiguaciones en esta partida"
    if to == GOVERNOR:
        act["_gate"] = "standing"
        return False, "los libros del Gobernador no se averiguan"
    cost = float(_intel._cfg("SPY_COST"))
    if float(a.gold) < cost:
        act["_gate"] = "means"
        return False, "no tiene {:.0f} pesos para pagar la averiguación".format(cost)
    rep, gate, why = ib.spy(turn, name, to, _look(sim), _alive_names(sim))
    if gate:
        act["_gate"] = gate
        return False, why
    a.gold -= cost
    if not _DRY:
        ledger.household("poor", cost, "informantes")        # the fee reaches the households: no money is made or lost
        ppl = getattr(sim, "people", None)
        if ppl is not None and to in ppl.households and (ppl.households[to].get("probanza") or {}).get("forged") \
                and _roll(sim, "probanza", turn, name, to) < config.PROBANZA_EXPOSE_ON_SPY:
            ppl.expose(to, turn, "lo averigua {}".format(name))
    return True, "manda averiguar los libros de {} ({:.0f} pesos)".format(to, cost)


def _claims_from_json(o: dict, good_aliases: Optional[Dict[str, str]]) -> List[dict]:
    out: List[dict] = []
    raw = o.get("claims") if isinstance(o.get("claims"), list) else []
    for c in raw[:MAX_CLAIMS_PER_LETTER]:
        if not isinstance(c, dict):
            continue
        fact, v = str(c.get("fact") or "").upper(), c.get("value")
        if fact not in ("PRICE", "STOCK", "GOLD") or not c.get("about") or isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        out.append({"about": str(c["about"]).strip(), "fact": fact,
                    "good": _resolve_good(str(c.get("good") or ""), good_aliases or {}) or "", "value": max(0.0, float(v))})
    return out


def order_from_json(o: Any, good_aliases: Optional[Dict[str, str]] = None) -> Tuple[Optional[dict], str]:
    """A JSON order -> the parsed form the executors take. Returns (act, '') or (None, why not)."""
    if not isinstance(o, dict):
        return None, "una orden debe ser un objeto"
    verb = ALIASES.get(str(o.get("verb", "")).upper().strip(), str(o.get("verb", "")).upper().strip())
    if verb not in VERBS:
        return None, "verbo desconocido: {}".format(o.get("verb"))
    num = lambda k: (float(o[k]) if isinstance(o.get(k), (int, float)) and not isinstance(o.get(k), bool) else None)
    good = _resolve_good(str(o["good"]), good_aliases or {}) if o.get("good") else None
    need = lambda cond, what: None if cond else "falta {} en {}".format(what, verb)
    auto = o.get("auto") is True
    if verb == "HOLD":
        return {"verb": "HOLD"}, ""
    if verb == "PRICE":
        err = need(good, "good") or need(num("pct") is not None, "pct")
        return (None, err) if err else ({"verb": "PRICE", "good": good, "pct": num("pct")}, "")
    if verb in ("DUMP", "JOIN", "LEAVE"):
        err = need(good, "good")
        return (None, err) if err else ({"verb": verb, "good": good}, "")
    if verb in ("HIRE", "FIRE"):
        err = need(num("n") is not None and num("n") >= 1, "n")
        if err:
            return None, err
        found = _place_word(o.get("where"))
        if str(o.get("where") or "").strip() and not found:      # an unknown word is not "anywhere": above all for FIRE
            return None, "no conozco el edificio '{}': nómbrelo como lo nombra su tabla".format(str(o.get("where")).strip()[:40])
        return dict({"verb": verb, "n": int(num("n"))}, **_where(found)), ""
    if verb == "STOCK":
        err = need(good, "good") or need(auto or num("level") is not None, "level")
        return (None, err) if err else ({"verb": "STOCK", "good": good, "stock": None if auto else num("level"),
                                         "max_price": num("max_price")}, "")
    if verb == "GREMIO":
        err = need(good, "good") or need(num("floor") is not None, "floor")
        return (None, err) if err else ({"verb": "GREMIO", "good": good, "floor": num("floor")}, "")
    if verb == "TAX":
        err = need(auto or num("rate") is not None, "rate")
        return (None, err) if err else ({"verb": "TAX", "rate": None if auto else num("rate") / 100.0}, "")
    if verb == "TARIFF":
        err = need(good, "good") or need(num("rate") is not None, "rate")
        return (None, err) if err else ({"verb": "TARIFF", "good": good, "rate": num("rate") / 100.0}, "")
    if verb == "SPEND":
        line = BUDGET_LINES.get(str(o.get("line") or "").lower())
        err = need(line, "line") or need(auto or num("amount") is not None, "amount")
        return (None, err) if err else ({"verb": "SPEND", "line": line, "amount": None if auto else num("amount")}, "")
    if verb == "DENY":
        err = need(o.get("house"), "house")
        req = str(o.get("licence") or "").lower().strip() == "request"     # a licence request (E83), else a petition
        return (None, err) if err else (dict({"verb": "DENY", "house": str(o["house"]).strip()}, **({"licence": "request"} if req else {})), "")
    if verb in ("ACCEPT", "REJECT"):
        err = need(num("ref") is not None, "ref")
        return (None, err) if err else ({"verb": verb, "ref": int(num("ref"))}, "")
    if verb == "SPY":
        err = need(str(o.get("to") or "").strip(), "to")
        return (None, err) if err else ({"verb": "SPY", "to": str(o["to"]).strip()}, "")
    if verb in ("SAY", "OFFER"):
        to = str(o.get("to") or "").strip()
        if not to:
            return None, "falta to en {}".format(verb)
        claims = _claims_from_json(o, good_aliases)
        if verb == "SAY":
            if not o.get("words"):
                return None, "falta words en SAY"
            return dict({"verb": "SAY", "to": to, "words": str(o.get("words") or "")}, **({"claims": claims} if claims else {})), ""
        t = o.get("terms") if isinstance(o.get("terms"), dict) else {}
        tv = str(t.get("verb") or "").upper()
        tg = _resolve_good(str(t.get("good") or ""), good_aliases or {})
        tn = lambda k: float(t[k]) if isinstance(t.get(k), (int, float)) and not isinstance(t.get(k), bool) else None
        if tv == "GREMIO" and tg and tn("floor") is not None:
            terms = {"verb": "GREMIO", "good": tg, "floor": tn("floor")}
        elif tv in ("SELL", "BUY") and tg and tn("qty") and tn("price"):
            terms = {"verb": tv, "good": tg, "qty": tn("qty"), "price": tn("price")}
        elif tv == "MARRY" and t.get("son_of") and tn("dowry") is not None:
            terms = {"verb": "MARRY", "son_of": str(t["son_of"]).strip(), "dowry": max(0.0, tn("dowry"))}
        elif tv in ("LOAN", "BORROW") and tn("amount") and tn("rate") is not None and tn("turns"):
            terms = {"verb": tv, "amount": tn("amount"), "rate": tn("rate") / 100.0, "turns": int(tn("turns"))}
        elif tv == "INTEL" and t.get("about") and str(t.get("fact") or "").upper() in ("PRICE", "STOCK", "GOLD") \
                and tn("value") is not None and tn("price") is not None:
            terms = {"verb": "INTEL", "about": str(t["about"]).strip(), "fact": str(t["fact"]).upper(), "good": tg or "",
                     "value": max(0.0, tn("value")), "price": max(0.0, tn("price"))}
        else:
            return None, "OFFER necesita terms: GREMIO good floor, SELL/BUY good qty price, MARRY son_of dowry, LOAN/BORROW amount rate turns, o INTEL about fact value price"
        return dict({"verb": "OFFER", "to": to, "terms": terms, "words": str(o.get("words") or "")}, **({"claims": claims} if claims else {})), ""
    if verb in ("STAND", "WITHDRAW"):
        return {"verb": verb}, ""
    if verb == "SEEK":
        text = o.get("text")
        if not isinstance(text, str) or not text.strip():
            return None, "falta text en SEEK: una línea, qué busca su casa"
        return {"verb": "SEEK", "text": text.strip()}, ""
    if verb == "PROBANZA":
        if o.get("amount") is None:               # no sum: an honest proof, nothing to the witnesses
            return {"verb": "PROBANZA", "amount": 0.0}, ""
        amt = num("amount")                       # a negative or endless sum is refused at the gate (shape), not made 0
        if amt is None:
            return None, "PROBANZA amount debe ser un número de pesos (o nada)"
        return {"verb": "PROBANZA", "amount": amt}, ""
    if verb == "SMUGGLE":
        err = need(good, "good") or need(num("n") is not None and num("n") >= 1, "n")
        return (None, err) if err else ({"verb": "SMUGGLE", "good": good, "n": int(num("n"))}, "")
    if verb in WORKS_VERBS:
        found = _place_word(o.get("where"))
        where = found[0] if found else None
        mat = _MATERIAL_WORDS.get(" ".join(str(o.get("material") or "").lower().split()))
        if verb == "REPAIR" and str(o.get("material") or "").strip():
            return None, "REPAIR no lleva material: repara en el que ya tiene (para cambiarlo, REBUILD)"
        err = need(where, "where") or (need(mat, "material") if verb == "REBUILD" else None)
        if err:
            return None, err
        return dict({"verb": "REBUILD", "material": mat} if verb == "REBUILD" else {"verb": "REPAIR"}, **_where(found)), ""
    if verb == "FOUND":
        found = _place_word(o.get("where"))
        raw_mat = " ".join(str(o.get("material") or "").lower().split())
        if not found or not found[1]:
            return None, "FOUND necesita where: el nombre propio del negocio nuevo (panadería, telar, milpa...)"
        if raw_mat and raw_mat not in _MATERIAL_WORDS:
            return None, "FOUND material: thatch, timber o stone (o nada)"
        return {"verb": "FOUND", "place": found[1], "material": _MATERIAL_WORDS[raw_mat] if raw_mat else None}, ""
    if verb == "BID":
        from c1600.systems import muralla
        from c1600.systems import abasto
        from c1600.systems import censos
        obra = muralla.OBRA_WORDS.get(str(o.get("obra") or "").lower().strip()) or abasto.word(o.get("obra")) or censos.word(o.get("obra"))
        err = need(obra, "obra") or need(num("price") is not None and num("price") > 0, "price")
        return (None, err) if err else ({"verb": "BID", "obra": obra, "price": num("price")}, "")
    if verb in ("CENSO", "REDIMIR"):
        found = _place_word(o.get("where"))
        if not found:
            return None, "{} necesita where: el edificio, como lo nombra su tabla".format(verb)
        if verb == "REDIMIR":
            return dict({"verb": "REDIMIR"}, **_where(found)), ""
        err = need(num("amount") is not None and num("amount") > 0, "amount")
        return (None, err) if err else (dict({"verb": "CENSO", "amount": num("amount")}, **_where(found)), "")
    if verb == "OVERCHARGE":
        err = need(good, "good")
        return (None, err) if err else ({"verb": "OVERCHARGE", "good": good}, "")
    if verb == "INSPECT":
        err = need(str(o.get("house") or "").strip(), "house")
        return (None, err) if err else ({"verb": "INSPECT", "house": str(o["house"]).strip()}, "")
    if verb == "BRIBE":
        err = need(num("amount") is not None and num("amount") > 0, "amount")
        return (None, err) if err else ({"verb": "BRIBE", "amount": num("amount")}, "")
    if verb in ("DENOUNCE", "INQUIRE"):
        err = need(str(o.get("house") or "").strip(), "house")
        return (None, err) if err else ({"verb": verb, "house": str(o["house"]).strip()}, "")
    if verb in ("VOTE", "NOMINATE"):
        err = need(str(o.get("house") or "").strip(), "house")
        return (None, err) if err else ({"verb": verb, "house": str(o["house"]).strip()}, "")
    if verb in ("AYE", "NAY", "VETO"):
        err = need(num("n") is not None, "n")
        return (None, err) if err else ({"verb": verb, "n": int(num("n"))}, "")
    if verb == "TASA":
        err = need(good, "good") or need(num("amount") is not None and num("amount") > 0, "amount")
        return (None, err) if err else ({"verb": "TASA", "good": good, "amount": num("amount")}, "")
    if verb == "BREAK":
        err = need(good, "good")
        return (None, err) if err else ({"verb": "BREAK", "good": good}, "")
    if verb in ("GIFT", "REPAY", "SEIZE", "FINE"):
        err = need(str(o.get("house") or "").strip(), "house") or need(num("amount") is not None and num("amount") > 0, "amount")
        return (None, err) if err else ({"verb": verb, "house": str(o["house"]).strip(), "amount": num("amount")}, "")
    if verb in ("DEMAND", "FORGIVE", "PARDON", "DISMISS"):
        err = need(str(o.get("house") or "").strip(), "house")
        return (None, err) if err else ({"verb": verb, "house": str(o["house"]).strip()}, "")
    if verb in ("GRANT", "REVOKE"):
        lic = str(o.get("licence") or "").lower().strip()
        err = need(str(o.get("house") or "").strip(), "house") or \
            need(lic in ("trade", "industry", "farm") or (verb == "REVOKE" and lic == "building")
                 or (verb == "GRANT" and lic == "request"), "licence")
        return (None, err) if err else ({"verb": verb, "house": str(o["house"]).strip(), "licence": lic}, "")
    if verb in ("PETITION", "RESOLVE"):
        ask, why = order_from_json(o.get("petition"), good_aliases)
        if ask is None or ask["verb"] not in ("TAX", "TARIFF", "SPEND"):
            return None, why or "una petición pide TAX, TARIFF o SPEND"
        return {"verb": verb, "ask": ask}, ""
    return None, "verbo sin forma JSON: {}".format(verb)


def _effect(sim: Any, name: str, act: dict, label) -> str:
    """The figure an executed order set, as a short Spanish phrase: speech slots are filled from this,
    so a house never has to do the arithmetic itself."""
    v = act["verb"]
    agent = _find_agent(sim, name)
    blds = _npc_buildings(agent) if agent is not None else []
    if v in ("PRICE", "DUMP"):
        b = next((x for x in blds if _output_good(x) == act["good"]), None)
        p = (b.player_price_targets.get(act["good"]) or b.ask_prices.get(act["good"])) if b is not None else None
        return "" if p is None else "{:.1f} pesos".format(p).replace(".0 ", " ").replace(".", ",")
    if v in ("HIRE", "FIRE"):
        total = sum(int(x.player_worker_target if getattr(x, "player_worker_target", None) is not None else x.workers) for x in blds)
        return "{} oficiales".format(total)
    if v == "STOCK":
        return "la regla de la casa" if act["stock"] is None else "{:.0f} de {}".format(act["stock"], label(act["good"]))
    if v == "GREMIO":
        return "{:g} pesos".format(act["floor"])
    if v in ("TAX", "TARIFF"):
        return "la regla de la Hacienda" if act["rate"] is None else "{:g} por ciento".format(round(act["rate"] * 100, 1))
    if v == "SPEND":
        return "la regla de la Hacienda" if act["amount"] is None else "{:.0f} pesos por vuelta".format(act["amount"])
    if v in WORKS_VERBS and act.get("cost") is not None:
        return "{:.0f} pesos".format(act["cost"])
    if v == "FOUND" and act.get("fee") is not None:
        return "{:.0f} pesos de licencia".format(act["fee"])
    if v == "BID":
        return "{:g} pesos".format(round(act["price"], 2))
    if v == "CENSO":
        return "{:.0f} pesos".format(act["amount"])
    if v == "REDIMIR" and act.get("paid") is not None:
        return "{:.0f} pesos".format(act["paid"])
    return ""


def apply_order(sim: Any, name: str, order: Any, turn: int,
                good_aliases: Optional[Dict[str, str]] = None) -> dict:
    """One JSON order through the gates. Returns {applied, message, text, gate, effect}."""
    label = lambda g: (good_aliases or {}).get(g, g.replace("_", " "))
    act, why = order_from_json(order, good_aliases)
    if act is None:
        text = json.dumps(order, ensure_ascii=False)[:120]
        _decide(sim, name, turn, text, None, False, "shape", why)
        return {"applied": False, "message": why, "text": text, "gate": "shape", "effect": ""}
    ok, msg = _apply_act(sim, name, order_text(act), act, turn, good_aliases)
    text = order_text(act)                       # after the gates: names are now in their canonical form
    gate = "passed" if ok else (last_decision.get("gate", "standing") if not _DRY else "refused")
    out = {"applied": ok, "message": msg, "text": text, "gate": gate, "effect": _effect(sim, name, act, label) if ok else ""}
    if not ok and act.get("_lack"):
        out["lack"] = act["_lack"]               # what the gate found wanting, typed (docs/agents/AGENT_MEMORY_DESIGN.md, 5.2)
    return out


def apply_orders(sim: Any, name: str, orders: List[Any], turn: int,
                 good_aliases: Optional[Dict[str, str]] = None, cap: Optional[int] = None) -> List[dict]:
    cap = max_orders() if cap is None else cap
    out = [apply_order(sim, name, o, turn, good_aliases) for o in (orders or [])[:cap]]
    for extra in (orders or [])[cap:]:
        out.append({"applied": False, "message": "más de {} en una decisión".format(cap),
                    "text": json.dumps(extra, ensure_ascii=False)[:120], "gate": "rate", "effect": ""})
    return out


def preview(sim: Any, name: str, orders: List[Any], turn: int,
            good_aliases: Optional[Dict[str, str]] = None, messages_: Optional[List[Any]] = None) -> List[dict]:
    """Run the orders through the gates and undo everything: what WOULD happen. Nothing is recorded."""
    global _DRY
    blds = [b for a in (getattr(sim, "agents", []) or []) for b in (getattr(a, "buildings", None) or [])]
    agents = [a for a in (getattr(sim, "agents", []) or [])]
    money = [(a, a.gold, dict(getattr(a, "inventory", {}) or {})) for a in agents]
    treasury = getattr(getattr(sim, "governor", None), "treasury", None)
    msgs = copy.deepcopy(getattr(sim, "messages", None))
    intel_ = copy.deepcopy(getattr(sim, "intel", None))
    pol = copy.deepcopy(getattr(sim, "politics", None))
    cab = copy.deepcopy(getattr(sim, "cabildo", None))
    from c1600.systems import cards
    cards_ = copy.deepcopy(cards.book(sim))      # made first: a world saved before the cards would keep the line (#196, F4)
    lics = [(a, set(a.licenses)) for a in agents if isinstance(getattr(a, "licenses", None), set)]
    snap = (copy.deepcopy(getattr(sim, "gremios", None)), copy.deepcopy(getattr(sim, "petitions", None)),
            copy.deepcopy(getattr(sim, "directives", None)), dict(_overrides),
            [(b, dict(getattr(b, "player_price_targets", {}) or {}), getattr(b, "player_worker_target", None),
              copy.deepcopy(getattr(b, "player_input_orders", {}) or {})) for b in blds])
    _DRY = True
    try:
        res = apply_orders(sim, name, orders, turn, good_aliases)
        if messages_:
            res += apply_orders(sim, name, [as_order(m) for m in messages_], turn, good_aliases, cap=MAX_MESSAGES)
        return res
    finally:
        _DRY = False
        for a, gold, inv in money:
            a.gold = gold
            if hasattr(a, "inventory"):
                a.inventory.clear(); a.inventory.update(inv)
        if treasury is not None:
            sim.governor.treasury = treasury
        if msgs is not None:
            sim.messages = msgs
        if intel_ is not None:
            sim.intel = intel_
        if pol is not None:
            sim.politics = pol
        if cab is not None:
            sim.cabildo = cab
            if getattr(sim, "market", None) is not None:
                sim.market.tasas = cab.tasas
        if cards_ is not None:
            sim.cards = cards_
        for a, ls in lics:
            a.licenses.clear(); a.licenses.update(ls)
        g, pt, d, ov, bs = snap
        if g is not None:
            sim.gremios = g
            if getattr(sim, "market", None) is not None:
                sim.market.gremios = g
        if pt is not None:
            sim.petitions = pt
        if d is not None:
            sim.directives = d
        _overrides.clear(); _overrides.update(ov)
        for b, prices, workers, inputs in bs:
            if hasattr(b, "player_price_targets"):
                b.player_price_targets.clear(); b.player_price_targets.update(prices)
            if hasattr(b, "player_worker_target"):
                b.player_worker_target = workers
            if hasattr(b, "player_input_orders"):
                b.player_input_orders.clear(); b.player_input_orders.update(inputs)


def orders_open(sim: Any, name: str, good_aliases: Optional[Dict[str, str]] = None) -> dict:
    """What this agent may order NOW, narrowed from the verb table by its own situation:
    {"verbs", "goods", "where", "lines", "houses", "help": [text lines]}. The prompt and the
    JSON schema are both built from this, so an order outside it cannot be written."""
    H: List[str] = []
    out = {"verbs": ["HOLD"], "goods": [], "where": [], "lines": [], "houses": [], "help": H}
    def add(verb, example, note=""):
        if verb not in out["verbs"]:
            out["verbs"].append(verb)
        H.append("  {:<62} {}".format(example, note).rstrip())
    if name == GOVERNOR:
        gov, d = sim.governor, sim.directives
        out["lines"] = list(_SPEND_ATTR)
        out["goods"] = sorted(getattr(sim, "goods_allowed", None) or BASE_PRICES)
        add("TAX", '{"verb":"TAX","rate":5}', "alcabala now {:.1%}; one point per order, {:.0%} to {:.0%}; {{\"verb\":\"TAX\",\"auto\":true}} returns it to the rule".format(
            gov.tax_rate, config.GOV_ORDER_TAX_MIN, config.GOV_ORDER_TAX_MAX))
        add("TARIFF", '{"verb":"TARIFF","good":"clothing","rate":40}', "duty on one imported good; {:.0f} points per order".format(config.GOV_ORDER_TARIFF_STEP * 100))
        for line in out["lines"]:
            top = spend_order_top(sim, line)
            room = ""
            if line == "housing":
                room = "; paid only what the building fund has room for ({:.0f} now)".format(
                    max(0.0, config.GOV_HOUSING_FUND_MAX - float(getattr(gov, "housing_build_fund", 0.0))))
            add("SPEND", '{{"verb":"SPEND","line":"{}","amount":{:.0f}}}'.format(line, getattr(gov, _SPEND_ATTR[line], 0.0)),
                "paid EVERY turn; now {:.0f}, full effect at {:.0f}, at most {:.0f}{}; \"auto\":true returns it to the rule".format(
                    getattr(gov, _SPEND_ATTR[line], 0.0), spend_full_effect(line), top, room))
        out["houses"] = sorted(getattr(sim, "petitions", None).open) if getattr(sim, "petitions", None) else []
        for h in out["houses"]:
            add("DENY", '{{"verb":"DENY","house":"{}"}}'.format(h), "refuses its petition ({})".format(sim.petitions.open[h]["text"]))
        _gov_open(sim, out, add)
        cb = getattr(sim, "cabildo", None)
        for m in (cb.awaiting() if cb is not None else []):
            add("VETO", '{{"verb":"VETO","n":{}}}'.format(m["id"]), "vetoes what the Cabildo carried: {}".format(m["text"]))
        H.append('  {"verb":"HOLD"}                                                  changes nothing')
        return out
    agent = _find_agent(sim, name)
    if agent is None or getattr(agent, "bankrupt", False):
        return out
    blds = _npc_buildings(agent)
    sells = sorted({g for g in (_output_good(b) for b in blds) if g})
    inputs = sorted({g for g in (_input_good(b) for b in blds) if g})
    out["where"] = sorted({str(getattr(b, "building_type", "")) for b in blds} & set(_OUTPUT_ATTR))
    # a kind of works that is all ruins and empty takes no HIRE and has nobody to FIRE: not offered (QA 2026-12-07)
    usable = sorted({str(getattr(b, "building_type", "")) for b in blds
                     if str(getattr(b, "condition", "sound") or "sound") != "razed" or int(getattr(b, "workers", 0) or 0) > 0}
                    & set(_OUTPUT_ATTR))
    out["where"] = usable or out["where"]
    # ...and each by its own name, which is what the table and the examples below show
    out["where"] = sorted(set(out["where"]) | {_name(b) for b in blds if str(getattr(b, "building_type", "")) in out["where"]})
    out["goods"] = sorted(set(sells) | set(inputs))
    main, _mb = _main_good(agent)
    for g in sells:
        b = next(x for x in blds if _output_good(x) == g)
        now = b.player_price_targets.get(g) or b.ask_prices.get(g, BASE_PRICES[g])
        lo, hi = _price_bounds(g)
        add("PRICE", '{{"verb":"PRICE","good":"{}","pct":-10}}'.format(g),
            "now {:.2f}; pct -{:.0f} to +{:.0f}; allowed {:.1f} to {:.1f}".format(
                now, config.AGENT_ACTION_MAX_PRICE_STEP * 100, config.AGENT_ACTION_MAX_PRICE_STEP * 100, lo, hi))
    if main:
        add("DUMP", '{{"verb":"DUMP","good":"{}"}}'.format(main), "asks {:.0%} of the market price to clear stock (any good you sell)".format(config.AGENT_ACTION_DUMP_DISCOUNT))
    if blds:
        rows = buildings_table(agent, blds)
        out["buildings"] = rows
        sk = bool(config.SKILLS_ENABLED)
        H.append("  Your buildings this turn (the books). 'input on hand' = in store + what your own building made of it this turn.")
        H.append("  Where 'enough for' is under 'hands can make', the hands will stand idle for want of input:")
        if sk:
            H.append("  'skill' (1-5) is the hands' average: a turn of work raises it, each new hand comes in at {:g} and lowers it; +{:.0%} output and +{:.0%} wage per level.".format(
                config.SKILL_NEW_HAND, config.SKILL_OUTPUT_PER_LEVEL, config.SKILL_WAGE_PER_LEVEL))
            H.append("  'quality' is the skill rounded: buyers rank offers by price for the quality, {:.0%} a level.".format(config.QUALITY_PREMIUM))
        H.append("    building           hands  room  makes         made  hands can make  each takes        input on hand  enough for" + ("  skill  quality" if sk else ""))
        for r in rows:
            n = lambda v: "-" if v is None else "{:.0f}".format(v)
            H.append("    {:<17} {:>6} {:>5}  {:<12} {:>5}  {:>14}  {:<16} {:>14}  {:>10}".format(
                r["name"], r["hands"], r["room"], r["makes"] or "-", n(r["made"]), n(r["can_make"]), r["takes"] or "-", n(r["on_hand"]), n(r["enough_for"]))
                + ("  {:>5.1f}  {:>7}".format(r["skill"], r["quality"]) if sk else ""))
        for r in rows:
            if r["condition"] == "razed":         # the gate refuses hands into a ruin: do not offer what it refuses
                continue
            _b = next((x for x in blds if _name(x) == r["name"]), None)
            _glut = unsold_glut(sim, agent, name, _b) if _b is not None else None
            if _glut:                             # ...nor hands to make what is not selling
                H.append("  No HIRE for the {}: {:.0f} {} unsold in store against {:.0f} sold a turn. Sell first (PRICE, DUMP) or FIRE.".format(
                    r["name"], _glut[0], r["makes"], _glut[1]))
                continue
            add("HIRE", '{{"verb":"HIRE","n":4,"where":"{}"}}'.format(r["name"]),
                "{} of {} hands; at most {} per order".format(r["hands"], r["room"], config.AGENT_ACTION_MAX_HEADCOUNT_STEP))
        if rows:
            idle = max(rows, key=lambda r: (r["can_make"] or 0) - (r["enough_for"] if r["enough_for"] is not None else (r["can_make"] or 0)))
            add("FIRE", '{{"verb":"FIRE","n":2,"where":"{}"}}'.format(idle["name"]), "any of your buildings")
        _works_open(sim, agent, blds, out, add)
        _found_open(sim, name, agent, blds, out, add)
        _censo_open(sim, name, agent, blds, out, add)
    _fiel_open(sim, name, agent, blds, out, add)
    for g in inputs:
        add("STOCK", '{{"verb":"STOCK","good":"{}","level":40,"max_price":9}}'.format(g),
            "level ALWAYS kept in store (not a purchase); now {:.0f}; \"auto\":true = house rule".format(
                float(agent.inventory.get(g, 0.0) or 0.0)))
    book = getattr(sim, "gremios", None)
    for g in sells if book is not None else []:
        gr, prop = book.gremios.get(g), book.proposals.get(g)
        member = gr is not None and name in gr.members
        if book.is_banned(name, g, getattr(sim, "turn", 0)):
            continue
        free = [m for m in _makers(sim, g) if m.name != name and not book.is_banned(m.name, g, getattr(sim, "turn", 0))]
        if ((gr is None and free) or member) and (g == main or member):
            add("GREMIO", '{{"verb":"GREMIO","good":"{}","floor":{:.0f}}}'.format(g, gr.floor if gr else BASE_PRICES[g] * 0.75),
                "moves a new floor" if member else "proposes a guild with that floor price")
        if (gr is not None and not member) or (member and gr.motion and name not in gr.motion["agreed"]) or (gr is None and prop and prop["by"] != name):
            add("JOIN", '{{"verb":"JOIN","good":"{}"}}'.format(g), "accepts what is on the table")
        if member:
            add("LEAVE", '{{"verb":"LEAVE","good":"{}"}}'.format(g))
    _house_open(sim, name, agent, out, add)
    _cabildo_open(sim, name, agent, out, add)
    from c1600.systems import muralla
    bid = muralla.bid_line(sim, agent, name)
    out["obras"] = []
    if bid:
        add("BID", *bid)
        out["obras"].append("muralla")
    from c1600.systems import abasto
    for example, note in abasto.bid_lines(sim, name, lambda g: _makes(agent, g)):
        add("BID", example, note)
        out["obras"].append(json.loads(example)["obra"])
    _remate_open(sim, name, agent, out, add)
    H.extend(abasto.contract_lines(sim, name))
    pet = getattr(sim, "petitions", None)
    if pet is not None and name not in pet.open:
        out["lines"] = list(_SPEND_ATTR)
        add("PETITION", '{"verb":"PETITION","petition":{"verb":"TAX","rate":3}}',
            "asks the Governor for that order; also {\"verb\":\"TARIFF\",\"good\":…,\"rate\":…} or {\"verb\":\"SPEND\",\"line\":…,\"amount\":…}")
    H.append('  {"verb":"HOLD"}                                                  changes nothing; your orders stay in force')
    return out


def messages_open(sim: Any, name: str) -> dict:
    """Who this agent may write to, what it may offer, and the offers awaiting its answer."""
    book = getattr(sim, "messages", None)
    out = {"to": [], "refs": [], "goods": [], "help": []}
    if book is None or not _alive(sim, name):
        return out
    H = out["help"]
    if name == GOVERNOR:
        out["to"] = sorted({a.name for a in sim.agents if not a.bankrupt and _npc_buildings(a)})[:40]
        H.append('  {"kind":"SAY","to":"<house>","words":"..."}   words to a house; recorded')
        return out
    p = partners(sim, name)
    who = lambda lst: [x.split(" (")[0] for x in lst]
    main_, _b = _main_good(_find_agent(sim, name))
    p["rivals"] = sorted(p["rivals"], key=lambda x: 0 if main_ and x.endswith("also makes {})".format(main_)) else 1)[:4]
    p["buy_from_you"], p["sell_to_you"] = p["buy_from_you"][:4], p["sell_to_you"][:4]
    out["to"] = sorted(set(who(p["rivals"]) + who(p["buy_from_you"]) + who(p["sell_to_you"])) | {GOVERNOR})
    a = _find_agent(sim, name)
    makes = sorted({g for g in (_output_good(b) for b in a.buildings) if g})
    uses = sorted({g for g in (_input_good(b) for b in _npc_buildings(a)) if g})
    out["goods"] = sorted(set(makes) | set(uses))
    book_g = getattr(sim, "gremios", None)
    if book_g is not None:
        p["rivals"] = [x for x in p["rivals"]
                       if not book_g.is_banned(x.split(" (")[0], x.split("also makes ")[1].rstrip(")"), sim.turn)
                       and not book_g.is_banned(name, x.split("also makes ")[1].rstrip(")"), sim.turn)]
    if p["rivals"]:
        H.append("  Makers of the same goods as you: " + "; ".join(p["rivals"]) + ".")
        g = next((x.split("also makes ")[1].rstrip(")") for x in p["rivals"]), makes[0] if makes else "")
        H.append('  {{"kind":"OFFER","to":"<maker>","terms":{{"verb":"GREMIO","good":"{}","floor":<price>}},"words":"..."}}'.format(g))
        H.append("      if accepted, you and that house form (or join) a guild at that floor: members share the city's")
        H.append("      buying while they keep the floor; selling under it is a fined breach.")
    if p["buy_from_you"]:
        H.append("  Houses that use what you make: " + "; ".join(p["buy_from_you"]) + ".")
        H.append('  {"kind":"OFFER","to":"<house>","terms":{"verb":"SELL","good":"<good>","qty":<n>,"price":<each>}}'
                 "   sells from your store, once, if accepted")
    if p["sell_to_you"]:
        H.append("  Houses that make what you use: " + "; ".join(p["sell_to_you"]) + ".")
        H.append('  {"kind":"OFFER","to":"<house>","terms":{"verb":"BUY","good":"<good>","qty":<n>,"price":<each>}}'
                 "   buys from their store, once, if accepted")
    ppl = getattr(sim, "people", None)
    if ppl is not None and name in ppl.households:
        son, daughter = ppl.eligible(name, "m"), ppl.eligible(name, "f")
        mine = ppl.households[name]["surname"]
        cands = []
        for o in sorted([x for x in sim.agents if x.name != name and not x.bankrupt and x.name in ppl.households
                         and ppl.households[x.name]["surname"] != mine], key=lambda x: -float(x.gold)):
            brides, grooms = ppl.eligible(o.name, "f"), ppl.eligible(o.name, "m")
            if (son and brides) or (daughter and grooms):
                hh = ppl.households[o.name]
                # nación and fama only where they bear on the match: a doubted blood, a foreign nación
                note = ", ".join(x for x in ((hh.get("nacion") if hh.get("nacion") in FOREIGN_NACION else ""),
                                             ("fama " + hh["fama"] if hh.get("fama", "limpio") != "limpio" else "")) if x)
                cands.append("{} ({}{}{})".format(o.name, "has a daughter to marry" if (son and brides) else "",
                                                ("; " if (son and brides) and (daughter and grooms) else "") +
                                                ("has a son to marry" if (daughter and grooms) else ""),
                                                "; " + note if note else ""))
            if len(cands) >= 4:
                break
        if cands:
            out["to"] = sorted(set(out["to"]) | {c.split(" (")[0] for c in cands})
            out["marry"] = True
            H.append("  Marriage: you have {} of age. Houses with a match: {}.".format(
                " and ".join(x for x in (("a son, " + son["name"]) if son else "", ("a daughter, " + daughter["name"]) if daughter else "") if x),
                "; ".join(cands)))
            H.append('  {"kind":"OFFER","to":"<house>","terms":{"verb":"MARRY","son_of":"<the house that gives the groom>","dowry":<pesos>}}')
            H.append("      the bride's house pays the dowry to the groom's house; the two houses become kin, and if a house is")
            H.append("      left without a son of age it passes to the husband of its married daughter.")
    if getattr(sim, "intel", None) is not None:
        out["spy"] = True
        out["intel_goods"] = sorted(getattr(sim, "goods_allowed", None) or BASE_PRICES)
        H.append('  {{"kind":"SPY","to":"<house>"}}   pay {:g} pesos to have that house\'s books looked into: next turn you read its cash,'.format(config.SPY_COST))
        H.append("      stock and prices as they stand now (true). It may learn who asked. One a turn.")
        H.append('  Any letter may carry "claims":[{"about":"<house>","fact":"PRICE|STOCK|GOLD","good":"<good>","value":<n>}] (two at most):')
        H.append("      a fact you state about a house. Nothing stops you stating what is not so; the engine keeps both figures and, {} turns".format(config.INTEL_REVEAL_TURNS))
        H.append("      later, shows the house you told what you said and what the books held that turn.")
        H.append('  {"kind":"OFFER","to":"<house>","terms":{"verb":"INTEL","about":"<a third house>","fact":"STOCK","good":"<good>","value":<n>,"price":<pesos>}}')
        H.append("      sells that statement; paid when accepted (the alcabala applies).")
    if getattr(sim, "politics", None) is not None:
        from c1600.systems import politics as _p
        out["loans"] = True
        H.append('  {{"kind":"OFFER","to":"<house>","terms":{{"verb":"LOAN","amount":<pesos>,"rate":<%>,"turns":<n>}}}}  (BORROW asks); <={:.0%} of lender cash, <={:g}%/turn; repaid when due'.format(
            _p._cfg("LOAN_MAX_SHARE"), _p._cfg("LOAN_MAX_RATE") * 100))
    H.append('  {"kind":"SAY","to":"<name>","words":"..."}   words only; to any of the above or the Governor')
    mine = sorted(book.offers_to(name), key=lambda m: m["id"])
    cap = max(0, int(config.BRIEFING_MAX_OPEN_OFFERS))
    for m in mine[-cap:] if cap else []:          # the newest, as the letters list them: the briefing has a bound
        out["refs"].append(m["id"])
        H.append('  {{"kind":"ACCEPT","ref":{0}}} or {{"kind":"REJECT","ref":{0}}}   answers #{0} from {1}: {2}'.format(
            m["id"], m["from"], m["terms_text"]))     # the terms here too: the letters are the turn's snapshot, the book may have more since (QA 2026-12-21, F1)
    H.append("  Offers lapse after {} turns; at most {} open at once and {} messages a turn.".format(
        config.MSG_OFFER_TTL, config.MSG_MAX_OPEN_OFFERS, config.MSG_MAX_PER_TURN))
    return out


def decision_schema(sim: Any, name: str, moods: List[str], good_aliases: Optional[Dict[str, str]] = None) -> dict:
    """JSON Schema of one decision for this agent now. Flat on purpose (no oneOf): providers that
    enforce schemas support this subset. The combination of fields is checked by order_from_json."""
    o = orders_open(sim, name, good_aliases)
    opt = lambda t: {"type": [t, "null"]}
    enum = lambda vals: {"type": ["string", "null"], "enum": list(vals) + [None]} if vals else {"type": "null"}
    pet_goods = sorted(getattr(sim, "goods_allowed", None) or BASE_PRICES) if {"PETITION", "RESOLVE"} & set(o["verbs"]) else []
    petition = {"type": ["object", "null"], "additionalProperties": False,
                "properties": {"verb": {"type": "string", "enum": ["TAX", "TARIFF", "SPEND"]}, "good": enum(pet_goods),
                               "rate": opt("number"), "line": enum(list(_SPEND_ATTR)), "amount": opt("number"), "auto": opt("boolean")},
                "required": ["verb", "good", "rate", "line", "amount", "auto"]}
    order = {"type": "object", "additionalProperties": False,
             "properties": {"verb": {"type": "string", "enum": o["verbs"]}, "good": enum(o["goods"]), "pct": opt("number"),
                            "n": opt("integer"), "where": enum(o["where"]), "level": opt("number"), "max_price": opt("number"),
                            "floor": opt("number"), "rate": opt("number"), "line": enum(o["lines"]), "amount": opt("number"),
                            "house": enum(o["houses"]), "auto": opt("boolean"), "petition": petition,
                            "material": enum(o.get("materials") or [])},
             "required": ["verb", "good", "pct", "n", "where", "level", "max_price", "floor", "rate", "line", "amount",
                          "house", "auto", "petition", "material"]}
    if "BID" in o["verbs"]:                     # only while a stretch of the wall or an abasto is cried
        order["properties"]["obra"] = enum(o.get("obras") or ["muralla"])
        order["properties"]["price"] = opt("number")
        order["required"] += ["obra", "price"]
    if name == GOVERNOR and any(v in o["verbs"] for v in ("GRANT", "REVOKE")):
        order["properties"]["licence"] = enum(["trade", "industry", "farm"] + (["building"] if _revoke_buildings(sim) else [])
                                              + (["request"] if _model_licences(sim) else []))
        order["required"].append("licence")
    mo = messages_open(sim, name)
    kinds = ["SAY"] + (["ACCEPT", "REJECT"] if mo["refs"] else []) + (["OFFER"] if name != GOVERNOR else []) + (["SPY"] if mo.get("spy") else [])
    intel_on = bool(mo.get("spy"))
    message = {"type": "object", "additionalProperties": False,
               "properties": {"kind": {"type": "string", "enum": kinds}, "to": enum(mo["to"]),
                              "ref": {"type": ["integer", "null"], "enum": mo["refs"] + [None]} if mo["refs"] else {"type": "null"},
                              "terms": {"type": ["object", "null"], "additionalProperties": False,
                                        "properties": {"verb": {"type": "string", "enum": ["GREMIO", "SELL", "BUY"] + (["MARRY"] if mo.get("marry") else []) + (["INTEL"] if intel_on else []) + (["LOAN", "BORROW"] if mo.get("loans") else [])},
                                                       "good": enum(sorted(set(mo["goods"]) | set(mo.get("intel_goods") or []))), "floor": opt("number"),
                                                       "qty": opt("number"), "price": opt("number"),
                                                       "son_of": enum(mo["to"] + [name]) if mo.get("marry") else {"type": "null"},
                                                       "dowry": opt("number"),
                                                       "about": opt("string") if intel_on else {"type": "null"},
                                                       "fact": enum(["PRICE", "STOCK", "GOLD"]) if intel_on else {"type": "null"},
                                                       "value": opt("number"),
                                                       "amount": opt("number") if mo.get("loans") else {"type": "null"},
                                                       "turns": opt("integer") if mo.get("loans") else {"type": "null"},
                                                       "rate": opt("number") if mo.get("loans") else {"type": "null"}},
                                        "required": ["verb", "good", "floor", "qty", "price", "son_of", "dowry", "about", "fact", "value",
                                                     "amount", "turns", "rate"]},
                              "claims": {"type": ["array", "null"], "items": {"type": "object", "additionalProperties": False,
                                         "properties": {"about": {"type": "string"}, "fact": {"type": "string", "enum": ["PRICE", "STOCK", "GOLD"]},
                                                        "good": {"type": ["string", "null"]}, "value": {"type": "number"}},
                                         "required": ["about", "fact", "good", "value"]}} if intel_on else {"type": "null"},
                              "words": opt("string")},
               "required": ["kind", "to", "ref", "terms", "claims", "words"]}
    return {"type": "object", "additionalProperties": False,
            "properties": {"plan": {"type": "string"}, "avoid": {"type": "string"},
                           "orders": {"type": "array", "items": order},
                           "messages": {"type": "array", "items": message},
                           "expect": {"type": ["object", "null"], "additionalProperties": False,
                                      "properties": {"move": {"type": "string", "enum": ["CUT", "HOLD", "RAISE"]}, "why": {"type": "string"}},
                                      "required": ["move", "why"]},
                           "mood": {"type": "string", "enum": list(moods)}, "say": {"type": "string"}},
            "required": ["plan", "avoid", "orders", "messages", "expect", "mood", "say"]}


def wire(brain: Any, sim: Any, good_aliases: Optional[Dict[str, str]] = None) -> None:
    """Give a Cerebro its only ways into this simulation: text orders, typed orders, preview, and
    the per-agent description of what may be ordered. Hosts call this once."""
    brain.on_action  = lambda n, a, t: apply(sim, n, a, sim.turn, good_aliases)
    def _orders(n, orders, t):
        if n == GOVERNOR:
            sim.governor_is_agent = True            # from now on the rule Governor stands aside
        return apply_orders(sim, n, orders, sim.turn, good_aliases)
    brain.on_orders  = _orders
    brain.on_preview = lambda n, orders, t, msgs=None: preview(sim, n, orders, sim.turn, good_aliases, msgs)
    brain.on_project = lambda n, orders, turns=OPTIONS_HORIZON, follow=False: project(sim, n, orders, turns, good_aliases, follow)
    brain.on_messages = lambda n, msgs, t: apply_orders(sim, n, [as_order(m) for m in (msgs or [])], sim.turn,
                                                        good_aliases, cap=MAX_MESSAGES)
    brain.order_help = lambda n: {"open": orders_open(sim, n, good_aliases), "messages": messages_open(sim, n),
                                  "options": options(sim, n, good_aliases) if getattr(brain, "show_options", True) else [],
                                  "schema": decision_schema(sim, n, getattr(brain, "moods", []) or [], good_aliases)}


# ---------------------------------------------------------------------------
# Messages between agents (messages.py)
# ---------------------------------------------------------------------------

def as_order(m: Any) -> Any:
    """A message object from a decision ({"kind": ...}) in order form ({"verb": ...})."""
    if isinstance(m, dict) and "verb" not in m and m.get("kind"):
        m = dict(m, verb=m["kind"])
    return m


def _alive(sim: Any, name: str) -> bool:
    if name == GOVERNOR:
        return True
    a = _find_agent(sim, name)
    return a is not None and not getattr(a, "bankrupt", False)


def _canon(sim: Any, name: str) -> Optional[str]:
    """Agent names may arrive without accents or capitals."""
    import unicodedata
    plain = lambda x: "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn").lower().strip()
    want = plain(name or "")
    names = [a.name for a in (getattr(sim, "agents", []) or [])] + [GOVERNOR]
    return next((n for n in names if plain(n) == want), None)


def _uses(agent: Any, good: str) -> bool:
    return any(_input_good(b) == good for b in _npc_buildings(agent))


def _makes(agent: Any, good: str) -> bool:
    return any(_output_good(b) == good for b in (getattr(agent, "buildings", None) or []))


def _sells(agent: Any, good: str) -> bool:
    """A stake in a good's price at the council: it makes the good, or takes it as an encomienda's tribute and sells
    it (encomienda.py; QA, 2026-12-21: the encomenderos selling tribute casabe moved and voted the brake on it)."""
    return _makes(agent, good) or good in (getattr(agent, "tribute_stock", None) or {})


def _terms_gate(sim: Any, frm: str, to: str, t: dict, label) -> Tuple[Optional[str], str]:
    """(failing gate or None, reason). Checked when an offer is made and again when it is accepted."""
    if t["verb"] == "BRIBE":                            # the Fiel Ejecutor's acta (fiel.py, E57)
        from c1600.systems import fiel
        fb = fiel.book(sim) if fiel.on(sim) else None
        a = fb.acta(t.get("acta")) if fb is not None else None
        if a is None or a["status"] != "open" or a["house"] != frm or a["officer"] != to:
            return "standing", "esa acta ya no está abierta"
        if not (_alive(sim, frm) and _alive(sim, to)):     # a house broken since the offer (QA 2026-12-18, F1)
            return "standing", "{} ya no está en pie".format(frm if not _alive(sim, frm) else to)
        payer = _find_agent(sim, frm)
        if payer is None or float(payer.gold) < float(t["amount"]):
            return "means", "{} ya no tiene {:.0f} pesos".format(frm, float(t["amount"]))
        return None, ""
    if t["verb"] == "MARRY":
        book = getattr(sim, "people", None)
        if book is None or GOVERNOR in (frm, to):
            return "standing", "no cabe matrimonio entre esas partes"
        groom_house = _canon(sim, t.get("son_of", ""))
        if groom_house not in (frm, to):
            return "shape", "son_of debe ser una de las dos casas"
        t["son_of"] = groom_house
        bride_house = to if groom_house == frm else frm
        if book.eligible(groom_house, "m") is None:
            return "standing", "{} no tiene hijo soltero en edad de casar".format(groom_house)
        if book.eligible(bride_house, "f") is None:
            return "standing", "{} no tiene hija soltera en edad de casar".format(bride_house)
        kin_why = book.blood_kin(groom_house, bride_house)
        if kin_why:
            return "legality", "{}: la Iglesia no lo consiente".format(kin_why)
        payer = _find_agent(sim, bride_house)
        if t["dowry"] > max(0.0, float(payer.gold)) * config.MARRIAGE_MAX_DOWRY_CASH:
            return "means", "{} no puede dotar con {:.0f} pesos".format(bride_house, t["dowry"])
        return None, ""
    if t["verb"] in ("LOAN", "BORROW"):
        return _loan_gate(sim, frm, to, t)
    if t["verb"] == "INTEL":
        ib = getattr(sim, "intel", None)
        if ib is None:
            return "legality", "no hay informes en esta partida"
        if GOVERNOR in (frm, to):
            return "standing", "el Gobernador no hace tratos de informes"
        about = _canon(sim, t.get("about", ""))
        if about is None or about == GOVERNOR:
            return "standing", "casa desconocida: {}".format(t.get("about"))
        t["about"] = about
        gate, why = ib.check(sim.turn, frm, to, about, t["fact"], t.get("good") or "", t["value"], _alive_names(sim), "INTEL")
        if gate:
            return gate, why
        from c1600.systems import intel as _intel
        if not 0 <= t["price"] <= _intel._cfg("INTEL_MAX_PRICE"):
            return "rate", "el precio de un informe va de 0 a {:g}".format(_intel._cfg("INTEL_MAX_PRICE"))
        buyer = _find_agent(sim, to)
        if t["price"] > max(0.0, float(buyer.gold)) * config.MSG_DEAL_MAX_CASH_FRACTION:
            return "means", "{} no tiene caja para {:.0f} pesos".format(to, t["price"])
        return None, ""
    good = t["good"]
    allowed = getattr(sim, "goods_allowed", None)
    if allowed is not None and good not in allowed:
        return "legality", "{} no existe en esta época".format(label(good))
    if frm == GOVERNOR or to == GOVERNOR:
        return "standing", "el Gobernador no hace tratos de mercader"
    a, b = _find_agent(sim, frm), _find_agent(sim, to)
    if t["verb"] == "GREMIO":
        if not (_makes(a, good) and _makes(b, good)):
            return "standing", "un gremio de {} es entre quienes lo fabrican".format(label(good))
        book = getattr(sim, "gremios", None)
        if book is None:
            return "legality", "no hay gremios en esta partida"
        if book.is_banned(frm, good, sim.turn) or book.is_banned(to, good, sim.turn):
            return "standing", "uno de los dos está expulsado del gremio de {}".format(label(good))
        lo, hi = _price_bounds(good)
        if not lo <= t["floor"] <= hi:
            return "rate", "la postura debe estar entre {:.1f} y {:.1f}".format(lo, hi)
        g = book.gremios.get(good)
        if g is not None and frm in g.members and to in g.members and abs(g.floor - t["floor"]) < 0.005:
            return "rate", "{:.2f} ya es la postura del gremio".format(g.floor)
        return None, ""
    seller, buyer = (a, b) if t["verb"] == "SELL" else (b, a)
    lo, hi = _price_bounds(good)
    if not lo <= t["price"] <= hi:
        return "rate", "el precio debe estar entre {:.1f} y {:.1f}".format(lo, hi)
    if t["qty"] <= 0:
        return "shape", "cantidad nula"
    if float(seller.inventory.get(good, 0.0) or 0.0) < t["qty"] and not _makes(seller, good):
        return "means", "{} no tiene {:g} de {} ni lo fabrica".format(seller.name, t["qty"], label(good))
    return None, ""


def _execute_terms(sim: Any, offer: dict, turn: int, label) -> Tuple[bool, str]:
    t, frm, to = offer["terms"], offer["from"], offer["to"]
    gate, why = _terms_gate(sim, frm, to, t, label)
    if gate:
        return False, why
    if t["verb"] == "BRIBE":
        from c1600.systems import fiel
        fb = fiel.book(sim)
        return True, fb.bribe_taken(sim, fb.acta(t["acta"]), turn)
    if t["verb"] == "MARRY":
        groom_house = t["son_of"]
        bride_house = to if groom_house == frm else frm
        payer, taker = _find_agent(sim, bride_house), _find_agent(sim, groom_house)
        payer.gold -= t["dowry"]
        taker.gold += t["dowry"]                        # a transfer between two houses: no money made
        return True, sim.people.marry(groom_house, bride_house, t["dowry"], turn)
    if t["verb"] == "INTEL":
        ok, _gate, msg = sim.intel.sell(turn, frm, to, t, _truth(sim), _alive_names(sim), _pay_report(sim))
        return ok, msg
    if t["verb"] in ("LOAN", "BORROW"):
        lender, borrower = (frm, to) if t["verb"] == "LOAN" else (to, frm)
        la, ba = _find_agent(sim, lender), _find_agent(sim, borrower)
        la.gold -= t["amount"]
        ba.gold += t["amount"]                          # a transfer between two houses: no money made
        loan = sim.politics.lend(turn, lender, borrower, t["amount"], t["rate"], turn + int(t["turns"]), "offer", la.id)
        ba._active_loans = sim.politics.view(borrower)
        return True, "{} presta {:.0f} a {} al {:.0%} por vuelta; vence la vuelta {} (#{})".format(
            lender, t["amount"], borrower, t["rate"], loan["due"], loan["id"])
    good = t["good"]
    if t["verb"] == "GREMIO":
        book = sim.gremios
        g = book.gremios.get(good)
        if g is None:
            book.propose(frm, good, t["floor"], turn)
            msg = book.join(to, good, turn)
        elif frm in g.members and to not in g.members:
            msg = book.join(to, good, turn)
        elif to in g.members and frm not in g.members:
            msg = book.join(frm, good, turn)
        else:                                     # both members: the offer is a new floor both agree on
            book.propose(frm, good, t["floor"], turn)
            msg = book.join(to, good, turn)
        _hold_floor(sim, good)
        return True, msg
    seller = _find_agent(sim, frm if t["verb"] == "SELL" else to)
    buyer = _find_agent(sim, to if t["verb"] == "SELL" else frm)
    qty, price = float(t["qty"]), float(t["price"])
    have = float(seller.inventory.get(good, 0.0) or 0.0)
    if have < qty:
        return False, "{} no tiene {:g} de {}".format(seller.name, qty, label(good))   # not how much it has: a rival's stock is private (A32)
    cost = qty * price
    if cost > max(0.0, buyer.gold) * config.MSG_DEAL_MAX_CASH_FRACTION:
        return False, "{} no tiene caja para {:.0f} pesos".format(buyer.name, cost)
    from c1600.systems import agua as _agua
    tax = round(cost * float(getattr(sim.governor, "tax_rate", 0.0)), 2) if _agua.taxed(good) else 0.0   # the alcabala on a private sale; none on water (E50)
    seller.inventory[good] = have - qty
    from c1600.buildings.base import note_out
    note_out(seller, good, qty)                   # left its store, not by a market sale (Building.sell_cap)
    buyer.inventory[good] = float(buyer.inventory.get(good, 0.0) or 0.0) + qty
    buyer.gold -= cost
    seller.gold += cost - tax
    sim.governor.treasury += tax                  # money stays in the city: no outside flow
    return True, "{} vende {:g} de {} a {} a {:g} ({:.0f} pesos, alcabala {:.0f})".format(
        seller.name, qty, label(good), buyer.name, price, cost, tax)


def _message(sim: Any, name: str, act: dict, turn: int, label) -> Tuple[bool, str]:
    book = getattr(sim, "messages", None)
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay correo en esta partida"
    if not _alive(sim, name):
        act["_gate"] = "standing"
        return False, "no dirige una casa"
    v = act["verb"]
    if v in ("ACCEPT", "REJECT"):
        offer = book.open.get(act["ref"])
        if offer is None or offer["to"] != name:
            act["_gate"] = "standing"
            return False, "no hay oferta #{} abierta dirigida a usted".format(act["ref"])
        if _DRY:
            if v == "REJECT":
                return True, "rechazaría #{}".format(act["ref"])
            gate, why = _terms_gate(sim, offer["from"], offer["to"], offer["terms"], label)
            return (gate is None), (why or "aceptaría #{}: {}".format(act["ref"], offer["terms_text"]))
        if v == "REJECT":
            book.close(act["ref"], "rejected", turn)
            if (offer.get("terms") or {}).get("verb") == "BRIBE":       # the fine stands (fiel.py, E57)
                from c1600.systems import fiel
                fb = fiel.book(sim) if fiel.on(sim) else None
                a = fb.acta(offer["terms"]["acta"]) if fb is not None else None
                if a is not None and a.get("bribe") and a["bribe"]["answer"] is None:
                    fb.bribe_refused(a, turn)
            return True, "rechaza la oferta de {} ({})".format(offer["from"], offer["terms_text"])
        ok, msg = _execute_terms(sim, offer, turn, label)
        book.close(act["ref"], "accepted" if ok else "failed", turn, msg)
        if not ok:
            act["_gate"] = "means"
        return ok, ("acepta la oferta de {}: {}".format(offer["from"], msg) if ok else "no se pudo cumplir: " + msg)
    to = _canon(sim, act.get("to", ""))
    if to is None or not _alive(sim, to) or to == name:
        act["_gate"] = "standing"
        return False, "destinatario desconocido: {}".format(act.get("to"))
    act["to"] = to
    if book.sent_this_turn(name, turn) >= config.MSG_MAX_PER_TURN:
        act["_gate"] = "rate"
        return False, "ya envió {} mensajes esta vuelta".format(config.MSG_MAX_PER_TURN)
    if v == "SPY":
        return _spy(sim, name, to, act, turn)
    if v == "SAY":
        words = (act.get("words") or "").strip()
        if not words:
            act["_gate"] = "shape"
            return False, "mensaje vacío"
        if not _DRY:
            book.post(turn, "SAY", name, to, None, words)
        return True, "escribe a {}".format(to) + _claims(sim, name, to, act, turn)
    t = act["terms"]
    mine = book.open_from(name)
    if len(mine) >= config.MSG_MAX_OPEN_OFFERS:
        act["_gate"] = "rate"
        return False, "ya tiene {} ofertas abiertas".format(len(mine))
    if any(m["to"] == to and m["terms"]["verb"] == t["verb"] for m in mine):
        act["_gate"] = "rate"
        return False, "ya tiene una oferta de {} abierta a {}".format(t["verb"], to)
    gate, why = _terms_gate(sim, name, to, t, label)
    if gate:
        act["_gate"] = gate
        return False, why
    if _DRY:
        return True, "ofrecería a {}: {}".format(to, __import__("c1600.systems.messages", fromlist=["x"]).terms_text(t)) + _claims(sim, name, to, act, turn)
    m = book.post(turn, "OFFER", name, to, t, act.get("words", ""))
    return True, "ofrece a {} (#{}): {}".format(to, m["id"], m["terms_text"]) + _claims(sim, name, to, act, turn)


def rule_house_answers(sim: Any, turn: int) -> int:
    """Rule-driven houses answer offers addressed to them, with the same verbs and gates."""
    book, n = getattr(sim, "messages", None), 0
    if book is None:
        return 0
    for offer in list(book.open.values()):
        to = offer["to"]
        a = _find_agent(sim, to)
        if a is None or to in PERSISTENT_HOUSES or getattr(a, "is_player", False):
            continue
        t = offer["terms"]
        # The offerer's name (Daniel, 2026-12-08): an honoured house is taken at somewhat worse terms, a dishonoured one must better them.
        k = 1.0 + config.MSG_RULE_HONRA_STEP * _honra(sim, offer["from"])
        if t["verb"] == "INTEL":                      # rule-driven houses neither buy nor sell reports
            apply(sim, to, "REJECT {}".format(offer["id"]), turn)
            n += 1
            continue
        if t["verb"] == "BRIBE":                      # a rule-driven Fiel Ejecutor, by his head's traits (fiel.py, E57)
            from c1600.systems import fiel
            fb = fiel.book(sim) if fiel.on(sim) else None
            a = fb.acta(t["acta"]) if fb is not None else None
            yes = a is not None and fiel.would_take(sim, to) and float(t["amount"]) >= float(a["fine"]) * float(config.FIEL_RULE_TAKE_SHARE)
            apply(sim, to, "{} {}".format("ACCEPT" if yes else "REJECT", offer["id"]), turn)
            n += 1
            continue
        if t["verb"] in ("LOAN", "BORROW"):
            from c1600.systems import politics as _p
            if t["verb"] == "BORROW":                     # they would lend
                yes = t["rate"] >= _p._cfg("RULE_LEND_RATE_MIN") / k and _loan_gate(sim, offer["from"], to, t)[0] is None \
                    and not _sim_politics(sim).owed_by(offer["from"])
            else:                                         # they would borrow
                yes = float(a.gold) < _p._cfg("RULE_BORROW_CASH") and t["rate"] <= _p._cfg("RULE_BORROW_RATE_MAX") * k
            apply(sim, to, "{} {}".format("ACCEPT" if yes else "REJECT", offer["id"]), turn)
            n += 1
            continue
        if t["verb"] == "MARRY":
            mine_pays = t["son_of"] != to                 # this house gives the bride and the dowry
            cash = max(1.0, float(a.gold))
            other = _find_agent(sim, offer["from"])
            ppl = getattr(sim, "people", None)
            their = config.MARRIAGE_FAMA_DOWRY_MULT.get(ppl.fama(offer["from"]) if ppl else "limpio", 1.0)
            # A doubted groom's house is worth less to a bride's house; a doubted bride's house must pay more.
            yes = (t["dowry"] <= cash * config.MARRIAGE_RULE_DOWRY_MAX * k / their and float(getattr(other, "gold", 0.0)) >= 0.8 * cash) \
                if mine_pays else (t["dowry"] >= cash * config.MARRIAGE_RULE_DOWRY_MIN * their / k)
            apply(sim, to, "{} {}".format("ACCEPT" if yes else "REJECT", offer["id"]), turn)
            n += 1
            continue
        good, yes = t["good"], False
        ask = min([b.ask_prices.get(good, 0.0) for b in a.buildings if _output_good(b) == good] or [0.0])
        if t["verb"] == "GREMIO":
            yes = ask > 0 and t["floor"] >= ask * config.GREMIO_RULE_JOIN_MIN / k
        elif t["verb"] == "SELL":                   # they would buy
            yes = _uses(a, good) and t["price"] <= _market_price(sim, good) * config.MSG_RULE_BUY_MAX * k
        elif t["verb"] == "BUY":                    # they would sell, from what is in store
            yes = (ask > 0 and t["price"] >= ask * config.MSG_RULE_SELL_MIN / k
                   and float(a.inventory.get(good, 0.0) or 0.0) >= t["qty"])
        apply(sim, to, "{} {}".format("ACCEPT" if yes else "REJECT", offer["id"]), turn)
        n += 1
    return n


def partners(sim: Any, name: str) -> Dict[str, List[str]]:
    """Who this agent has business with, from what each house makes and uses (the ontology's relations)."""
    a = _find_agent(sim, name)
    out = {"rivals": [], "buy_from_you": [], "sell_to_you": []}
    if a is None:
        return out
    makes = {g for g in (_output_good(b) for b in a.buildings) if g}
    uses = {g for g in (_input_good(b) for b in _npc_buildings(a)) if g}
    for o in getattr(sim, "agents", []) or []:
        if o.name == name or getattr(o, "bankrupt", False):
            continue
        omakes = {g for g in (_output_good(b) for b in (getattr(o, "buildings", None) or [])) if g}
        ouses = {g for g in (_input_good(b) for b in _npc_buildings(o)) if g}
        for g in sorted(makes & omakes):
            out["rivals"].append("{} (also makes {})".format(o.name, g))
        for g in sorted(makes & ouses):
            out["buy_from_you"].append("{} (uses {})".format(o.name, g))
        for g in sorted(uses & omakes):
            out["sell_to_you"].append("{} (makes {})".format(o.name, g))
    return out


# ---------------------------------------------------------------------------
# Options table (docs/agents/AGENTS_AND_WORLD.md, A2)
# Before a house decides, the engine plays a few candidate moves forward on a copy of
# the city and reports what each would bring. Facts to compare, not advice.
# ---------------------------------------------------------------------------

OPTIONS_HORIZON = 3


def _main_good(agent: Any) -> Tuple[Optional[str], Optional[Any]]:
    for stage in ("workshop", "mill", "farm"):
        for b in _npc_buildings(agent):
            if str(getattr(b, "building_type", "")) == stage and _output_good(b):
                return _output_good(b), b
    return None, None


_PROJ: Dict[str, Any] = {"key": None, "blob": None, "base": None, "live": {}}     # one city state: its snapshot, the options' baseline, project's by turns
_POOL: Dict[str, Any] = {"pool": None, "n": 0}


def _plain(x: Any) -> Any:
    """An order, ship or route as its fields (never its address), for the fingerprint."""
    d = x if isinstance(x, dict) else getattr(x, "__dict__", None)
    return sorted((k, repr(v)) for k, v in d.items()) if isinstance(d, dict) else repr(x)


def _fingerprint(sim: Any) -> int:
    """What can change the city inside a turn without moving STATE_VERSION.  Every player route that writes
    passes player_gates, whose record moves the version (since 2026-12-07 the ship, voyage, route and cancel
    routes too); what is left is a host or a tool setting an override or a book directly.  It reads every
    house's gold and stock, the player's too with its contracts, standing buys and sells, routes and ships;
    every building's hands and standing orders; the market's live buy orders; the treasury.  Cheap next to
    the pickle it guards (about 0.1% of options()).  STATE_VERSION alone missed these (QA, PR #32, 1; PR #35, 1).
    Not seen: the tax rate and ask prices, which change only through gated verbs or inside run_turn."""
    rows = []
    player = getattr(sim, "player", None)
    houses = list(getattr(sim, "agents", None) or [])
    if player is not None and player not in houses:
        houses.append(player)
        rows.append(repr(sorted((sorted(c.items()) for c in getattr(player, "contracts", None) or []), key=repr)))
        for k in ("_standing_buys", "_standing_sells", "routes", "ships"):
            rows.append(repr([_plain(x) for x in getattr(player, k, None) or []]))
    rows.append(repr([_plain(x) for x in getattr(getattr(sim, "market", None), "buy_orders", None) or []]))
    for a in houses:
        inv = getattr(a, "inventory", None) or {}
        rows.append((getattr(a, "name", ""), round(float(getattr(a, "gold", 0.0)), 6),
                     tuple(sorted((k, round(float(v), 6)) for k, v in inv.items() if v))))
        for b in getattr(a, "buildings", None) or []:
            rows.append((getattr(b, "workers", 0), getattr(b, "player_worker_target", None),
                         tuple(sorted((getattr(b, "player_price_targets", None) or {}).items())),
                         tuple(sorted((k, tuple(sorted(v.items())) if isinstance(v, dict) else v)
                                      for k, v in (getattr(b, "player_input_orders", None) or {}).items()))))
    gov = getattr(sim, "governor", None)
    rows.append(round(float(getattr(gov, "treasury", 0.0) or 0.0), 6))
    return hash(repr(rows))


def _state_key(sim: Any, horizon: int) -> tuple:
    return (id(sim), int(getattr(sim, "turn", 0)), len(getattr(sim, "log", []) or []), STATE_VERSION, horizon,
            _fingerprint(sim))


_CLONE_LOG_TURNS = max(2, int(config.AGENT_HIRE_USE_TURNS))   # what the gates read back: a copy with less passes a HIRE the city refuses


def _snapshot(sim: Any, horizon: int) -> Optional[bytes]:
    """The city pickled once per state (about 4x faster than a deep copy, same results); None if it cannot be pickled."""
    import pickle
    key = _state_key(sim, horizon)
    if _PROJ["key"] != key:
        full = sim.log
        sim.log = full[-_CLONE_LOG_TURNS:]       # the copy does not need the whole history
        try:
            blob = pickle.dumps(sim, protocol=pickle.HIGHEST_PROTOCOL)
        except Exception:
            blob = None
        finally:
            sim.log = full
        _PROJ.update(key=key, blob=blob, base=None, live={})
    return _PROJ["blob"]


def _clone(sim: Any, horizon: int) -> Any:
    import pickle
    blob = _snapshot(sim, horizon)
    if blob is not None:
        return pickle.loads(blob)
    full = sim.log
    sim.log = full[-_CLONE_LOG_TURNS:]
    try:
        return copy.deepcopy(sim)
    finally:
        sim.log = full


def _measure(tls: List[dict], me: Any, name: str, good: str, cash0: float) -> dict:
    made = sold = takings = 0.0
    for tl in tls:
        mine = next((a for a in tl["agents"] if a.get("name") == name), {})
        sold += float((mine.get("sold_last_turn") or {}).get(good, 0.0) or 0.0)
        for bd in mine.get("buildings") or []:
            made += float((bd.get("production_this_turn") or {}).get(good, 0.0) or 0.0)
        takings += sum(tr["qty"] * tr["price"] for tr in tl["trades"] if tr["seller"] == name and tr["resource"] == good)
    return {"made": made, "sold": sold, "takings": takings, "cash": float(me.gold) - cash0,
            "unsold": float(me.inventory.get(good, 0.0) or 0.0), "hands": sum(int(x.workers) for x in _npc_buildings(me))}


def _project(clone: Any, name: str, label: str, order: Optional[dict], good: str, rivals: List[str],
             horizon: int, good_aliases: Optional[Dict[str, str]]) -> Tuple[str, Optional[dict], str]:
    """One candidate move played `horizon` turns ahead on a copy. Runs with _DRY set (nothing recorded)."""
    import random
    clone.verbose = False
    clone.rng = random.Random(7919 * int(getattr(clone, "seed", 0) or 0) + int(clone.turn))   # not the real next draw
    me = _find_agent(clone, name)
    note = ""
    if order is not None:
        follow = bool(order.get("_follow"))
        order = {k: v for k, v in order.items() if k != "_follow"}
        if follow:
            for rn in rivals:                 # every other maker moves its price the same way
                for rb in _npc_buildings(_find_agent(clone, rn)):
                    if _output_good(rb) == good:
                        cur = rb.player_price_targets.get(good) or rb.ask_prices.get(good, BASE_PRICES[good])
                        lo_, hi_ = _price_bounds(good)
                        rb.player_price_targets[good] = round(max(lo_, min(hi_, cur * (1 + order["pct"] / 100.0))), 2)
        act, _why = order_from_json(order, good_aliases)
        ok, msg = _apply_act(clone, name, label, act, clone.turn, good_aliases)
        if not ok:
            return label, None, msg
        if "infracción" in msg:
            note = "breaks the guild floor: fined"
    cash0 = float(me.gold)
    tls = [clone.run_turn() for _ in range(horizon)]
    return label, _measure(tls, me, name, good, cash0), note


def _worker_project(blob: bytes, globals_: dict, name: str, label: str, order: Optional[dict], good: str,
                    rivals: List[str], horizon: int, good_aliases: Optional[Dict[str, str]]):
    """In a worker process: the same projection, from the pickled city and the module state it needs."""
    global _DRY, PERSISTENT_HOUSES
    import pickle
    from c1600.systems import market as _market
    _DRY = True
    PERSISTENT_HOUSES = set(globals_["persistent"])
    _market._effective_alcabala_ordinaria = globals_["alcabala"]
    _market._player_alcabala_rates = dict(globals_["alcabala_rates"])
    return _project(pickle.loads(blob), name, label, order, good, rivals, horizon, good_aliases)


def _pool(n: int):
    """A pool of worker processes for projections (CEREBRO_OPTIONS_WORKERS > 1), kept for the run."""
    if _POOL["pool"] is None or _POOL["n"] != n:
        import concurrent.futures as cf
        import multiprocessing as mp
        _POOL["pool"] = cf.ProcessPoolExecutor(max_workers=n, mp_context=mp.get_context("spawn"))
        _POOL["n"] = n
    return _POOL["pool"]


def options(sim: Any, name: str, good_aliases: Optional[Dict[str, str]] = None,
            horizon: int = OPTIONS_HORIZON) -> List[str]:
    """Lines for the briefing: each candidate move played `horizon` turns ahead on a copy of the
    simulation, everyone else keeping the orders they have now. The real simulation is untouched.
    The city is pickled once per state; the "change nothing" run is shared by every house asked in
    that state; with CEREBRO_OPTIONS_WORKERS > 1 the moves run in worker processes."""
    global _DRY
    from c1600.sim import ledger as _ledger
    from c1600.systems import market as _market
    agent = _find_agent(sim, name)
    if agent is None or getattr(agent, "bankrupt", False):
        return []
    good, b = _main_good(agent)
    if not good:
        return []
    where, stage = _name(b), str(getattr(b, "building_type", "workshop"))
    rivals = [o.name for o in _makers(sim, good) if o.name != name]
    moves = [("PRICE {} -10%".format(good), {"verb": "PRICE", "good": good, "pct": -10}),
             ("PRICE {} +10%".format(good), {"verb": "PRICE", "good": good, "pct": 10}),
             ("HIRE 4 {}".format(where), {"verb": "HIRE", "n": 4, "where": stage, "place": where}),
             ("FIRE 4 {}".format(where), {"verb": "FIRE", "n": 4, "where": stage, "place": where})]
    if rivals:      # a price move judged twice: the rivals hold, or they answer in kind
        moves[1:1] = [("  ...and rivals cut 10% too", {"verb": "PRICE", "good": good, "pct": -10, "_follow": True})]
        moves[3:3] = [("  ...and rivals raise 10% too", {"verb": "PRICE", "good": good, "pct": 10, "_follow": True})]
    saved = (dict(_overrides), _ledger.CURRENT, _market._effective_alcabala_ordinaria, dict(_market._player_alcabala_rates),
             dict(last_decision), _DRY)
    rows: List[Tuple[str, Optional[dict], str]] = []
    try:
        _DRY = True
        _snapshot(sim, horizon)
        if _PROJ["base"] is None:                # the "change nothing" run, once for this state
            clone = _clone(sim, horizon)
            import random
            clone.verbose = False
            clone.rng = random.Random(7919 * int(getattr(sim, "seed", 0) or 0) + int(sim.turn))
            cash0 = {a.name: float(a.gold) for a in clone.agents}
            _PROJ["base"] = {"tls": [clone.run_turn() for _ in range(horizon)], "clone": clone, "cash0": cash0}
        base = _PROJ["base"]
        rows.append(("change nothing", _measure(base["tls"], _find_agent(base["clone"], name), name, good,
                                                 base["cash0"].get(name, 0.0)), ""))
        workers = int(os.environ.get("CEREBRO_OPTIONS_WORKERS", "0") or 0)
        done = None
        if workers > 1 and _PROJ["blob"] is not None:
            try:
                g = {"persistent": sorted(PERSISTENT_HOUSES), "alcabala": _market._effective_alcabala_ordinaria,
                     "alcabala_rates": dict(_market._player_alcabala_rates)}
                futs = [_pool(workers).submit(_worker_project, _PROJ["blob"], g, name, label, order, good, rivals, horizon, good_aliases)
                        for label, order in moves]
                done = [f.result() for f in futs]
            except Exception:
                done = None                      # a pool that cannot start: reckon here instead
        if done is None:
            done = [_project(_clone(sim, horizon), name, label, order, good, rivals, horizon, good_aliases)
                    for label, order in moves]
        rows.extend(done)
    except Exception as e:                        # a projection must never stop a decision
        rows.append(("(projection failed)", None, str(e)[:80]))
    finally:
        sim._use_counters()                       # the copies put their own counters in use
        _overrides.clear(); _overrides.update(saved[0])
        _ledger.use(saved[1])
        _market._effective_alcabala_ordinaria = saved[2]
        _market._player_alcabala_rates = saved[3]
        last_decision.clear(); last_decision.update(saved[4])
        _DRY = saved[5]
    L = ["What the house's books project for the next {} turns. Each move is reckoned with every other house keeping".format(horizon),
         "the orders it has now; a price move is reckoned a second time with the rival makers answering in kind.",
         "Which of the two is likelier, 'Your rivals' and 'Who you deal with' tell. A reckoning, not a promise:",
         "  move                             made   sold  takings  cash change  unsold at end  hands"]
    for label, r, note in rows:
        if r is None:
            L.append("  {:<31} not possible: {}".format(label, note))
        else:
            L.append("  {:<31} {:>5.0f}  {:>5.0f}  {:>7.0f}  {:>+11.0f}  {:>13.0f}  {:>5}{}".format(
                label, r["made"], r["sold"], r["takings"], r["cash"], r["unsold"], r["hands"], "" if not note else "   (" + note + ")"))
    return L


def _house_worth(agent: Any, prices: Dict[str, float]) -> float:
    """Worth as the score sheet counts it (tools/agent_trial.worth): cash, and stock at AGENT_WORTH_STOCK_FACTOR."""
    return float(agent.gold) + float(config.AGENT_WORTH_STOCK_FACTOR) * sum(
        float(q or 0.0) * float(prices.get(g, 0.0)) for g, q in (getattr(agent, "inventory", None) or {}).items())


def _measure_house(tls: List[dict], me: Any, name: str, goods: List[str], cash0: float, worth0: float,
                   prices: Dict[str, float]) -> dict:
    """What `horizon` turns did to one house: cash and worth against now, hands at the end, and by good made, sold,
    takings and unsold at the end."""
    by: Dict[str, dict] = {}
    for g in goods:
        made = sold = takings = 0.0
        for tl in tls:
            mine = next((a for a in tl["agents"] if a.get("name") == name), {})
            sold += float((mine.get("sold_last_turn") or {}).get(g, 0.0) or 0.0)
            for bd in mine.get("buildings") or []:
                made += float((bd.get("production_this_turn") or {}).get(g, 0.0) or 0.0)
            takings += sum(tr["qty"] * tr["price"] for tr in tl["trades"] if tr["seller"] == name and tr["resource"] == g)
        by[g] = {"made": round(made, 1), "sold": round(sold, 1), "takings": round(takings, 1),
                 "unsold": round(float(me.inventory.get(g, 0.0) or 0.0), 1)}
    return {"cash": round(float(me.gold) - cash0, 1), "worth": round(_house_worth(me, prices) - worth0, 1),
            "hands": sum(int(x.workers) for x in _npc_buildings(me)), "goods": by}


def project(sim: Any, name: str, orders: List[Any], turns: int = OPTIONS_HORIZON,
            good_aliases: Optional[Dict[str, str]] = None, rivals_follow: bool = False) -> dict:
    """The agent loop's `project` tool (AGENT_LOOP_DESIGN.md §5, step L1): these orders played `turns` turns ahead on a
    copy of the city, every other house keeping the orders it has now, against changing nothing. Reported on cash and
    on worth as the score sheet counts it (cash, and stock at AGENT_WORTH_STOCK_FACTOR of the market price), so a move
    that buys input is not ranked as money lost (the loop audit, fix 3). With `rivals_follow`, the other makers of a
    good answer a PRICE order in kind. The real city is untouched and nothing is recorded: on the copies the orders and
    the turns after them are carried out (`_ON_COPY`: every house's orders act, so a rival's answer to an OFFER lands
    in the projection, and the gates record nothing), unlike the options table's copies, which run dry. Its own
    "change nothing" run is kept for the state, one for each number of turns. A refused order comes back with the
    gate's answer; no gate's answer names another house's cash or stock (A32), and the Desk charges each order that
    reaches another house a look of the decision's (loop_tools.Desk.probes_in)."""
    global _DRY, _ON_COPY, PERSISTENT_HOUSES
    from c1600.sim import ledger as _ledger
    from c1600.systems import market as _market
    import random
    agent = _find_agent(sim, name)
    if agent is None or getattr(agent, "bankrupt", False):
        return {"error": "no such house in play"}
    try:
        turns = max(1, min(int(config.AGENT_PROJECT_MAX_TURNS), int(turns or OPTIONS_HORIZON)))
    except (TypeError, ValueError):
        return {"error": "turns must be a whole number"}
    orders = list(orders or [])[:max_orders()] if isinstance(orders, (list, tuple)) else []
    goods = sorted({g for g in (_output_good(b) for b in _npc_buildings(agent)) if g}
                   | {o["good"] for o in orders if isinstance(o, dict) and isinstance(o.get("good"), str)
                      and o["good"] in BASE_PRICES})
    now = dict(BASE_PRICES)
    now.update(getattr(getattr(sim, "market", None), "last_price", None) or {})
    cash0, worth0 = float(agent.gold), _house_worth(agent, now)
    saved = (dict(_overrides), _ledger.CURRENT, _market._effective_alcabala_ordinaria, dict(_market._player_alcabala_rates),
             dict(last_decision), _DRY, _ON_COPY, set(PERSISTENT_HOUSES))
    out: Dict[str, Any] = {"turns": turns, "orders": [], "refused": []}
    seed = 7919 * int(getattr(sim, "seed", 0) or 0) + int(sim.turn)

    def change_nothing() -> dict:
        clone = _clone(sim, OPTIONS_HORIZON)
        clone.verbose = False
        clone.rng = random.Random(seed)
        cash = {a.name: float(a.gold) for a in clone.agents}                # before the turns run (F1)
        return {"tls": [clone.run_turn() for _ in range(turns)], "clone": clone, "cash0": cash}

    try:
        _DRY = True
        _snapshot(sim, OPTIONS_HORIZON)          # the options table's state: a shorter look does not throw it away (F7)
        _DRY, _ON_COPY = False, True             # the copies' turns are carried out, as the city's would be (QA r2, A)
        live = _PROJ.setdefault("live", {})
        if turns not in live:                    # the "change nothing" run, once for this state and length
            live[turns] = change_nothing()
        base = live[turns]
        px = dict(BASE_PRICES)
        px.update(base["clone"].market.last_price)
        out["change_nothing"] = _measure_house(base["tls"], _find_agent(base["clone"], name), name, goods, cash0, worth0, px)
        clone = _clone(sim, OPTIONS_HORIZON)
        clone.verbose = False
        clone.rng = random.Random(seed)          # as the base run
        me = _find_agent(clone, name)
        _ledger.use(clone.ledger)                # the orders act on the copy's own books and counters, never the city's
        clone._use_counters()                    # (a GIFT costs its pesos, F2)
        for o in orders:
            act, why = order_from_json(o, good_aliases)
            if act is None:
                out["refused"].append({"order": o, "why": why})
                continue
            text = order_text(act)
            if rivals_follow and act["verb"] == "PRICE":
                good = act["good"]
                for rival in _makers(clone, good):
                    if rival.name == name:
                        continue
                    for rb in _npc_buildings(rival):
                        if _output_good(rb) == good:
                            cur = rb.player_price_targets.get(good) or rb.ask_prices.get(good, BASE_PRICES[good])
                            lo_, hi_ = _price_bounds(good)
                            rb.player_price_targets[good] = round(max(lo_, min(hi_, cur * (1 + act["pct"] / 100.0))), 2)
            ok, msg = _apply_act(clone, name, text, act, clone.turn, good_aliases)
            (out["orders"] if ok else out["refused"]).append({"order": text, "answer": msg} if ok else {"order": text, "why": msg})
        tls = [clone.run_turn() for _ in range(turns)]
        px = dict(BASE_PRICES)
        px.update(clone.market.last_price)
        out["with_orders"] = _measure_house(tls, me, name, goods, cash0, worth0, px)
        out["difference"] = {k: round(out["with_orders"][k] - out["change_nothing"][k], 1) for k in ("cash", "worth")}
    except Exception as e:                        # a projection must never stop a decision
        out["error"] = "projection failed: {}".format(str(e)[:120])
    finally:
        sim._use_counters()                       # the copies put their own counters in use
        _overrides.clear(); _overrides.update(saved[0])
        _ledger.use(saved[1])
        _market._effective_alcabala_ordinaria = saved[2]
        _market._player_alcabala_rates = saved[3]
        last_decision.clear(); last_decision.update(saved[4])
        _DRY, _ON_COPY, PERSISTENT_HOUSES = saved[5], saved[6], saved[7]
    return out


def _probanza(sim: Any, agent: Any, name: str, act: dict, turn: int) -> Tuple[bool, str]:
    """A proof of limpieza: the notary and witnesses are paid now and the proof is read in PROBANZA_TURNS turns.
    Pesos to the witnesses (amount) may make them swear to a clean line that is not; a bought proof can be found out."""
    from c1600.sim import ledger
    ppl = getattr(sim, "people", None)
    if ppl is None or name not in ppl.households:
        act["_gate"] = "legality"
        return False, "no hay libro de familias en esta partida"
    status = (ppl.households[name].get("probanza") or {}).get("status")
    if status == "pending":
        act["_gate"] = "standing"
        return False, "ya tiene una probanza en curso"
    if status in ("failed", "exposed"):
        # Provisional (QA 2026-12-06, finding 1; question for Daniel): a proof that failed or was found bought
        # stays on the house's record, and a new one would wipe it. Until Daniel rules, it cannot be redone.
        act["_gate"] = "standing"
        return False, "su probanza {} consta en el libro: no se rehace".format("fallida" if status == "failed" else "comprada y descubierta")
    try:
        bribe = float(act.get("amount") or 0.0)
    except (TypeError, ValueError):
        bribe = float("nan")
    if not (bribe == bribe) or bribe < 0 or bribe == float("inf"):
        act["_gate"] = "shape"
        return False, "lo de los testigos debe ser 0 o más pesos"
    cost = float(config.PROBANZA_COST)
    if cost + bribe > max(0.0, float(agent.gold)):
        act["_gate"] = "means"
        return False, "no tiene {:.0f} pesos para la probanza".format(cost + bribe)
    words = "manda hacer probanza de limpieza ({:.0f} pesos{})".format(cost, ", y {:.0f} a los testigos".format(bribe) if bribe else "")
    if _DRY:
        return True, words.replace("manda hacer", "mandaría hacer")
    agent.gold -= cost + bribe
    ledger.household("middle", cost, "probanza")             # notary and witnesses: no money is made or lost
    if bribe:
        ledger.household("poor", bribe, "testigos")
    ppl.start_probanza(name, turn, bribe)
    return True, words


def rule_house_probanzas(sim: Any, turn: int) -> int:
    """Once a year a rule-driven house of clean blood that the city doubts has it proved, if it can easily pay.
    Rule houses never buy witnesses (they do not lie); a doubted New Christian house keeps quiet."""
    ppl, n = getattr(sim, "people", None), 0
    if ppl is None or turn % max(1, config.TURNS_PER_YEAR) != 0:
        return 0
    for a in sorted(getattr(sim, "agents", []) or [], key=lambda x: x.name):
        if not _rule_house(sim, a.name) or a.name not in ppl.households:
            continue
        h = ppl.households[a.name]
        if h.get("fama") == "se murmura" and ppl.linaje(a.name) == "viejo" and not h.get("probanza") \
                and float(a.gold) >= config.PROBANZA_RULE_CASH_TIMES * config.PROBANZA_COST:
            ok, _msg = apply(sim, a.name, "PROBANZA", turn)
            n += 1 if ok else 0
    return n


def rule_house_marriages(sim: Any, turn: int) -> int:
    """Once a year a rule-driven house with a son of age may seek a bride: an OFFER through the same gates.
    It writes to the richest house, not much poorer than itself, that has a daughter to marry."""
    ppl, book, n = getattr(sim, "people", None), getattr(sim, "messages", None), 0
    if ppl is None or book is None:
        return 0
    for a in sorted(getattr(sim, "agents", []) or [], key=lambda x: x.name):
        if a.bankrupt or a.name in PERSISTENT_HOUSES or getattr(a, "is_player", False) or a.name not in ppl.households:
            continue
        if ppl.eligible(a.name, "m") is None or ppl.rng.random() >= config.MARRIAGE_RULE_PROPOSE_CHANCE:
            continue
        if any(m["terms"]["verb"] == "MARRY" for m in book.open_from(a.name)):
            continue
        mine = ppl.households[a.name]["surname"]
        # A match among equals: a house neither much poorer nor far richer (which would refuse), and not
        # one that has already turned this house down.
        refused = getattr(sim, "_marriage_refusals", None)
        if refused is None:
            refused = sim._marriage_refusals = set()
        for m in book.log:
            if m["kind"] == "OFFER" and (m.get("terms") or {}).get("verb") == "MARRY" and m.get("outcome") in ("rejected", "lapsed"):
                refused.add((m["from"], m["to"]))
        brides = [o for o in sim.agents if o.name != a.name and not o.bankrupt and o.name in ppl.households
                  and ppl.households[o.name]["surname"] != mine and ppl.eligible(o.name, "f") is not None
                  and 0.6 * float(a.gold) <= float(o.gold) <= 1.25 * float(a.gold) and (a.name, o.name) not in refused]
        if not brides:
            continue
        o = ppl.rng.choice(sorted(brides, key=lambda x: x.name))
        dowry = int(max(0.0, float(o.gold)) * config.MARRIAGE_RULE_DOWRY_ASK
                    * config.MARRIAGE_FAMA_DOWRY_MULT.get(ppl.fama(o.name), 1.0))
        ok, _msg = apply(sim, a.name, "OFFER {} | MARRY {} {}".format(o.name, a.name, dowry), turn)
        n += 1 if ok else 0
    return n


# ---------------------------------------------------------------------------
# Debts, gifts and the Governor's court (politics.py; docs/core/POLITICS_DESIGN.md)
# ---------------------------------------------------------------------------

def _sim_politics(sim: Any):
    return getattr(sim, "politics", None)


def _loan_gate(sim: Any, frm: str, to: str, t: dict) -> Tuple[Optional[str], str]:
    from c1600.systems import politics as _p
    if _sim_politics(sim) is None:
        return "legality", "no hay préstamos en esta partida"
    if GOVERNOR in (frm, to):
        return "standing", "el Gobernador no presta ni toma prestado"
    if not (_p._cfg("LOAN_MIN") <= t["amount"]):
        return "shape", "un préstamo es de al menos {:g} pesos".format(_p._cfg("LOAN_MIN"))
    if not (0.0 <= t["rate"] <= _p._cfg("LOAN_MAX_RATE")):
        return "rate", "el interés va de 0 a {:.0%} por vuelta".format(_p._cfg("LOAN_MAX_RATE"))
    if not (1 <= int(t["turns"]) <= _p._cfg("LOAN_MAX_TURNS")):
        return "rate", "el plazo va de 1 a {} vueltas".format(_p._cfg("LOAN_MAX_TURNS"))
    lender = _find_agent(sim, frm if t["verb"] == "LOAN" else to)
    if lender is None or getattr(lender, "bankrupt", False):
        return "standing", "el prestamista no está en pie"
    if t["amount"] > max(0.0, float(lender.gold)) * _p._cfg("LOAN_MAX_SHARE"):
        return "means", "{} no puede prestar {:.0f}: a lo más {:.0%} de su caja".format(lender.name, t["amount"], _p._cfg("LOAN_MAX_SHARE"))
    return None, ""


def _value_of(sim: Any, good: str) -> float:
    try:
        return max(0.0, float(_market_price(sim, good)))
    except Exception:
        return float(BASE_PRICES.get(good, 0.0))


def _take(sim: Any, debtor: Any, value: float, to: Optional[Any]) -> Tuple[float, Dict[str, float], float]:
    """Take up to `value` pesos from a house: its cash first, then its goods at the market price.
    `to` is the receiving house, or None for the Crown (cash to the treasury, goods held by the book).
    Returns (cash taken, goods taken, total value)."""
    cash = round(min(max(0.0, float(debtor.gold)), value), 2)
    debtor.gold -= cash
    if to is None:
        sim.governor.treasury += cash
    else:
        to.gold += cash
    left, goods = value - cash, {}
    inv = getattr(debtor, "inventory", {}) or {}
    for good in sorted(inv, key=lambda g: -float(inv.get(g, 0.0) or 0.0) * _value_of(sim, g)):
        if left <= 0.01:
            break
        price, have = _value_of(sim, good), float(inv.get(good, 0.0) or 0.0)
        if price <= 0 or have <= 0:
            continue
        q = round(min(have, left / price), 3)
        if q <= 0:
            continue
        inv[good] = have - q
        from c1600.buildings.base import note_out
        note_out(debtor, good, q)                 # left its store, not by a sale (Building.sell_cap)
        if to is not None:
            to.inventory[good] = float(to.inventory.get(good, 0.0) or 0.0) + q
        goods[good] = goods.get(good, 0.0) + q
        left -= q * price
    return cash, goods, round(value - max(0.0, left), 2)


def settle_bankrupt(sim: Any, turn: int) -> List[str]:
    """A broken house's debts: its cash and goods go to its creditors, largest debt first, and what
    they cannot cover is written off and recorded. Interest stops; no debt is carried forever."""
    book, msgs = _sim_politics(sim), []
    if book is None:
        return msgs
    for debtor in [a for a in sim.agents if getattr(a, "bankrupt", False) and book.owed_by(a.name)]:
        for loan in sorted(book.owed_by(debtor.name), key=lambda l: -l["balance"]):
            creditor = None if loan["lender"] == _p_crown() else _find_agent(sim, loan["lender"])
            cash, goods, got = _take(sim, debtor, loan["balance"], creditor)
            if creditor is None and goods:
                book.impound(turn, debtor.name, goods, 0.0, "quiebra")
            if got > 0:
                book.pay(loan, got, turn, how="settled")
            if loan["status"] == "open":
                book.close(loan, turn, "written_off", "quiebra")
            msgs.append("QUIEBRA {} paga a {} {:.0f} PoE en caja y géneros; {}.".format(
                debtor.name, loan["lender"], got,
                "saldado" if loan["status"] == "paid" else "se pierden {:.0f}".format(loan["balance"])))
        debtor._active_loans = book.view(debtor.name)
    return msgs


def _p_crown() -> str:
    from c1600.systems import politics as _p
    return _p.CROWN


def _house_politics(sim: Any, agent: Any, name: str, act: dict, turn: int) -> Tuple[bool, str]:
    from c1600.systems import politics as _p
    book, v = _sim_politics(sim), act["verb"]
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay libro de deudas en esta partida"
    other = _canon(sim, act.get("house", ""))
    if other is None or other == name or not _alive(sim, other) or (other == GOVERNOR and v != "GIFT"):
        act["_gate"] = "standing"
        return False, "parte desconocida: {}".format(act.get("house"))
    act["house"] = other
    if v == "GIFT":
        amount = float(act["amount"])
        if amount <= 0:
            act["_gate"] = "shape"
            return False, "regalo nulo"
        if amount > max(0.0, float(agent.gold)) * _p._cfg("GIFT_MAX_SHARE"):
            act["_gate"] = "means"
            return False, "un regalo de {:.0f} pasa de {:.0%} de su caja".format(amount, _p._cfg("GIFT_MAX_SHARE"))
        if book.gifts_this_turn(name, turn) >= _p._cfg("GIFTS_PER_TURN"):
            act["_gate"] = "rate"
            return False, "ya hizo un regalo esta vuelta"
        if not _DRY:
            agent.gold -= amount
            if other == GOVERNOR:
                from c1600.sim import ledger
                ledger.household("high", amount, "regalos al gobernador")   # his purse is spent with the city's notables
            else:
                _find_agent(sim, other).gold += amount
            book.gift(turn, name, other, amount)
        return True, "regala {:.0f} pesos a {}".format(amount, other)
    if v == "REPAY":
        loans = book.owed_by(name, other)
        if not loans:
            act["_gate"] = "standing"
            return False, "no debe nada a {}".format(other)
        amount = min(float(act["amount"]), sum(l["balance"] for l in loans))
        if amount <= 0 or amount > max(0.0, float(agent.gold)):
            act["_gate"] = "means"
            return False, "no tiene {:.0f} pesos en caja".format(amount)
        if not _DRY:
            agent.gold -= amount
            _find_agent(sim, other).gold += amount
            left = amount
            for l in loans:
                part = min(left, l["balance"])
                book.pay(l, part, turn, how="repaid")
                left -= part
            agent._active_loans = book.view(name)
        return True, "paga {:.0f} a {} a cuenta de su deuda".format(amount, other)
    if v == "DEMAND":
        due = [l for l in book.owed_to(name, other) if book.overdue(l, turn)]
        if not due:
            act["_gate"] = "standing"
            return False, "{} no le debe nada vencido".format(other)
        if any(c["by"] == name and c["against"] == other for c in book.open_cases()):
            act["_gate"] = "rate"
            return False, "ya tiene una demanda abierta contra {}".format(other)
        last = [c for c in book.cases.values() if c["by"] == name and c["against"] == other and c["status"] == "dismissed"
                and turn - c.get("closed", -99) < _p._cfg("DEMAND_RETRY")]
        if last:
            act["_gate"] = "rate"
            return False, "el Gobernador dejó estar su demanda la vuelta {}: espere".format(last[-1]["closed"])
        if _nothing_to_take(sim, other):          # nothing a seizure could take: the case would be void (settle_cases)
            act["_gate"] = "means"
            return False, "{} no tiene caja ni géneros que embargar: la deuda sigue en pie, reclame cuando los tenga".format(other)
        amount = sum(l["balance"] for l in due)
        if not _DRY:
            book.file_case(turn, name, other, amount)
        return True, "reclama ante el Gobernador los {:.0f} que le debe {}".format(amount, other)
    if v == "DENOUNCE":
        if other == GOVERNOR:
            act["_gate"] = "standing"
            return False, "no se denuncia al Gobernador ante sí mismo"
        if any(c["by"] == name and c.get("kind") == "denounce" for c in book.open_cases()):
            act["_gate"] = "rate"
            return False, "ya tiene una denuncia abierta"
        if not _DRY:
            book.file_case(turn, name, other, 0.0, kind="denounce")
        return True, "denuncia a {} ante el Gobernador por contrabando".format(other)
    # FORGIVE
    loans = book.owed_to(name, other)
    if not loans:
        act["_gate"] = "standing"
        return False, "{} no le debe nada".format(other)
    total = sum(l["balance"] for l in loans)
    if not _DRY:
        for l in loans:
            book.close(l, turn, "forgiven", "perdón del acreedor")
        for c in book.open_cases():
            if c["by"] == name and c["against"] == other:
                book.close_case(c, turn, "withdrawn")
        _find_agent(sim, other)._active_loans = book.view(other)
    return True, "perdona a {} los {:.0f} que le debía".format(other, total)


def _gov_politics(sim: Any, act: dict, turn: int) -> Tuple[bool, str]:
    from c1600.systems import politics as _p
    book, v = _sim_politics(sim), act["verb"]
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay libro de deudas en esta partida"
    if v == "GRANT" and act.get("licence") == "request":
        return _answer_request(sim, act, turn, grant=True)
    house = _canon(sim, act.get("house", ""))
    agent = _find_agent(sim, house) if house and house != GOVERNOR else None
    if agent is None:
        act["_gate"] = "standing"
        return False, "casa desconocida: {}".format(act.get("house"))
    act["house"] = house
    if book.acts_left(turn) <= 0:
        act["_gate"] = "rate"
        return False, "ya dio {} órdenes de gracia o castigo esta vuelta".format(_p._cfg("GOV_ACTS_PER_TURN"))
    heard = book.heard(turn, getattr(getattr(sim, "petitions", None), "open", None))
    cause = book.cause(house, turn) if v == "REVOKE" and _revoke_for_cause() else None
    if v == "REVOKE" and _revoke_for_cause() and cause is None:
        act["_gate"] = "standing"
        return False, "{} no tiene causa: ni condena de contrabando en {} vueltas ni multa sin pagar de {} vueltas".format(
            house, int(config.REVOKE_CONVICTION_TURNS), int(config.REVOKE_DEBT_TURNS))
    if v == "REVOKE" and act["licence"] == "building":
        return _revoke_building(sim, book, agent, house, act, turn, cause)
    if v in ("GRANT", "REVOKE"):
        lic = act["licence"]
        held = getattr(agent, "licenses", None)
        if not isinstance(held, set):
            act["_gate"] = "standing"
            return False, "{} no es casa con licencias".format(house)
        if (v == "GRANT") == (lic in held):
            act["_gate"] = "standing"
            return False, "{} {} tiene {}".format(house, "ya" if v == "GRANT" else "no", _p.LICENCE_ES[lic])
        if not _DRY:
            (held.add if v == "GRANT" else held.discard)(lic)
            book.grant(turn, house, lic, revoked=(v == "REVOKE"), why=_CAUSE_ES.get(cause, ""))
            if cause is not None:
                book.answer_cause(house, turn, building=False)
            book.act(turn)
        return True, "{} a {} {}".format("concede" if v == "GRANT" else "retira", house, _p.LICENCE_ES[lic])
    if v == "DISMISS":
        case = next((c for c in heard if c["kind"] == "case" and c["house"] == house), None)
        if case is None:
            act["_gate"] = "standing"
            return False, "{} no tiene demanda ante usted esta vuelta".format(house)
        if not _DRY:
            book.close_case(book.cases[case["id"]], turn, "dismissed")
            book.act(turn)
        return True, "deja estar la demanda de {} contra {}".format(house, case["against"])
    if v == "INQUIRE":
        case = next((c for c in heard if c["kind"] == "case" and c.get("case_kind") == "denounce" and c["against"] == house), None)
        if case is None:
            act["_gate"] = "standing"
            return False, "no hay denuncia contra {} ante usted esta vuelta".format(house)
        if _DRY:
            return True, "mandaría hacer pesquisa en los almacenes de {}".format(house)
        found = book.hidden(house, turn)
        book.act(turn)
        if found:
            _convict(sim, agent, found, turn, by=case["house"])
            book.close_case(book.cases[case["id"]], turn, "proven")
            return True, "la pesquisa halla contrabando en {}: {} desembarcos".format(house, len(found))
        accuser = _find_agent(sim, case["house"])
        if accuser is not None:
            _crown_fine(sim, accuser, _p._cfg("DENOUNCE_FALSE_FINE"), turn)
        book._ev(turn, "false_accusation", by=case["house"], against=house)
        book.close_case(book.cases[case["id"]], turn, "unfounded")
        return True, "la pesquisa no halla nada en {}; {} paga la denuncia falsa".format(house, case["house"])
    if v == "PARDON":
        crown = book.owed_by(house, _p.CROWN)
        held = book.impounded.get(house)
        if not crown and not held:
            act["_gate"] = "standing"
            return False, "{} no debe nada a la Corona ni tiene bienes embargados".format(house)
        if not _DRY:
            for l in crown:
                book.close(l, turn, "pardoned", "perdón del Gobernador")
            for g, q in book.release(house).items():
                agent.inventory[g] = float(agent.inventory.get(g, 0.0) or 0.0) + q
            agent._active_loans = book.view(house)
            book.act(turn)
        return True, "perdona a {}{}".format(house, " y le devuelve lo embargado" if held else "")
    amount = float(act["amount"])
    if amount <= 0:
        act["_gate"] = "shape"
        return False, "cantidad nula"
    if v == "FINE":
        if amount > _p._cfg("GOV_FINE_MAX"):
            act["_gate"] = "rate"
            return False, "una multa es de a lo más {:g} pesos".format(_p._cfg("GOV_FINE_MAX"))
        paid = round(min(amount, max(0.0, float(agent.gold))), 2)
        if not _DRY:
            _crown_fine(sim, agent, amount, turn)
            book.act(turn)
        return True, "multa a {} con {:.0f} pesos ({:.0f} pagados{})".format(
            house, amount, paid, "" if paid >= amount else "; debe el resto a la Real Hacienda")
    # SEIZE: for a creditor whose case is before him, or for the Crown
    case = next((c for c in heard if c["kind"] == "case" and c.get("case_kind", "debt") == "debt" and c["against"] == house), None)
    if case is not None:
        creditor = _find_agent(sim, case["house"])
        loans = [l for l in book.owed_to(case["house"], house)]
        amount = min(amount, sum(l["balance"] for l in loans))
        worth = max(0.0, float(agent.gold)) + sum(float(q or 0.0) * _value_of(sim, g) for g, q in (agent.inventory or {}).items())
        if worth <= 0.5 or amount <= 0:
            act["_gate"] = "means"
            return False, "{} no tiene caja ni géneros que embargar".format(house)
        if _DRY:
            return True, "embargaría a {} hasta {:.0f} para pagar a {}".format(house, amount, case["house"])
        cash, goods, got = _take(sim, agent, amount, creditor)
        left = got
        for l in loans:
            part = min(left, l["balance"])
            book.pay(l, part, turn, how="seized")
            left -= part
        book._ev(turn, "seized", house=house, to=case["house"], cash=cash, goods={g: round(q, 2) for g, q in goods.items()}, value=got)
        book.close_case(book.cases[case["id"]], turn, "ruled", "embargo de {:.0f}".format(got))
        agent._active_loans = book.view(house)
        book.act(turn)
        return True, "embarga a {} {:.0f} (caja {:.0f} y géneros) y paga a {}".format(house, got, cash, case["house"])
    if amount > _p._cfg("GOV_FINE_MAX"):
        act["_gate"] = "rate"
        return False, "un embargo para la Corona es de a lo más {:g} pesos".format(_p._cfg("GOV_FINE_MAX"))
    worth = max(0.0, float(agent.gold)) + sum(float(q or 0.0) * _value_of(sim, g) for g, q in (agent.inventory or {}).items())
    if worth <= 0.5:
        act["_gate"] = "means"
        return False, "{} no tiene caja ni géneros que embargar".format(house)
    if _DRY:
        return True, "embargaría a {} hasta {:.0f} para la Corona".format(house, amount)
    cash, goods, got = _take(sim, agent, amount, None)
    book.impound(turn, house, goods, cash, "orden del Gobernador")
    book.act(turn)
    return True, "embarga a {} {:.0f} para la Corona (caja {:.0f}{})".format(
        house, got, cash, "".join(", {} {:.0f}".format(g, q) for g, q in goods.items()))


_CAUSE_ES = {"conviction": "condena de contrabando", "debt": "multas sin pagar"}


def _revoke_for_cause() -> bool:
    """E83: REVOKE needs a cause (config.CROWN_REVOKE_ON); off, the old licences at the Governor's will, as before."""
    return bool(getattr(config, "CROWN_REVOKE_ON", False))


def _model_licences(sim: Any) -> bool:
    """E83: a model Governor holds the office, and licence requests wait for him (config.LICENCE_REQUESTS_ON)."""
    return bool(getattr(config, "LICENCE_REQUESTS_ON", False)) and not _rule_governor_active(sim)


def _decide_request(sim: Any, r: dict, turn: int, grant: bool, by: str) -> Tuple[bool, str]:
    """Answer a licence request (E83). A grant builds what was asked through FOUND's own gates, the favour excepted
    (the player's through SimEngine.player_build_granted); a gate that fails then answers it `failed`."""
    book, house = sim.politics, r["house"]
    if not grant:
        book.answer_request(r, turn, "refused", by)
        return True, "deniega a {} la licencia para {}".format(house, r["text"])
    player = getattr(sim, "player", None)
    if r["what"].get("catalogue_key"):
        if player is None or player.name != house:
            ok, msg = False, "el jugador ya no está"
        else:
            try:
                pb = sim.player_build_granted(r)
                ok, msg = True, "funda {} con licencia de {:.0f} pesos".format(pb.label, r["fee"])
            except (KeyError, ValueError) as ex:
                ok, msg = False, str(ex)
    else:
        agent = _find_agent(sim, house)
        if agent is None or getattr(agent, "bankrupt", False):
            ok, msg = False, "la casa ya no está"
        else:
            ok, msg = _found(sim, agent, house, {"verb": "FOUND", "place": r["what"]["place"],
                                                 "material": r["what"].get("material")}, turn, granted=True)
    book.answer_request(r, turn, "granted" if ok else "failed", by, "" if ok else msg)
    return True, ("concede a {} la licencia: {}" if ok else "concede a {} la licencia, pero no puede fundar: {}").format(house, msg)


def _answer_request(sim: Any, act: dict, turn: int, grant: bool) -> Tuple[bool, str]:
    """GRANT <house> request | DENY <house> request: the Governor answers a licence request (E83)."""
    from c1600.systems import politics as _p
    book = _sim_politics(sim)
    if book is None or not getattr(config, "LICENCE_REQUESTS_ON", False):
        act["_gate"] = "legality"
        return False, "no se piden licencias al Gobernador en esta partida"
    want = str(act.get("house", "")).strip().lower()
    r = next((x for x in book.open_requests() if x["house"].lower() == want), None)
    if r is None:
        act["_gate"] = "standing"
        return False, "{} no le pide licencia".format(act.get("house"))
    act["house"] = r["house"]
    if book.acts_left(turn) <= 0:
        act["_gate"] = "rate"
        return False, "ya dio {} órdenes de gracia o castigo esta vuelta".format(_p._cfg("GOV_ACTS_PER_TURN"))
    if _DRY:
        return True, "{} a {} la licencia para {}".format("concedería" if grant else "denegaría", r["house"], r["text"])
    ok, msg = _decide_request(sim, r, turn, grant, GOVERNOR)
    book.act(turn)
    return ok, msg


def licence_requests_step(sim: Any, turn: int) -> int:
    """Each turn, with the Governor's docket: a licence request he has left unanswered LICENCE_REQUEST_TURNS turns, or
    any while the office is held by the rule, is decided by the rule: granted at GOV_RULE_FAVOUR_LICENCE favour,
    refused below, on the favour the house stood at when it asked (E83; after QA 2026-12-22, F1). Returns the requests decided."""
    from c1600.systems import politics as _p
    book = _sim_politics(sim)
    if book is None:
        return 0
    model, n = _model_licences(sim), 0
    for r in book.open_requests():
        if model and turn < r["decide_by"]:
            continue
        stood = r.get("favour", book.favour(r["house"], turn))      # the favour when it asked (Daniel, after QA F1)
        _decide_request(sim, r, turn, stood >= float(_p._cfg("GOV_RULE_FAVOUR_LICENCE")), "rule")
        n += 1
    return n


def _revoke_buildings(sim: Any) -> bool:
    """A building may be revoked: the switch, and the remates (censos.py) to cry it at."""
    from c1600.systems import censos
    return _revoke_for_cause() and censos.on(sim) and getattr(sim, "censos", None) is not None


def _crown_pick(sim: Any, agent: Any) -> Any:
    """The building the Crown takes from a house (E83): a farm, mill or workshop of its own (not a cistern, not
    pledged to the convent, not a ruin, not a player's; one under works may be taken, its work stops: Daniel,
    2026-12-22); the smallest that covers what the house owes the Crown, else its largest; with nothing owed (a
    conviction), the smallest. None if it has none."""
    from c1600.systems import agua, censos, obras
    from c1600.systems import politics as _p
    cb = getattr(sim, "censos", None)
    fit = [b for b in _npc_buildings(agent)
           if obras.kind_of(b) in censos.PLEDGE_KINDS and not agua.is_cistern(b) and obras.condition_of(b) != "razed"
           and (cb is None or cb.on_building(b) is None) and censos.appraisal(b) > 0]
    if not fit:
        return None
    owed = sum(l["balance"] for l in sim.politics.owed_by(agent.name, _p.CROWN))
    key = lambda b: (censos.appraisal(b), obras.place_of(b))
    cover = [b for b in fit if censos.appraisal(b) >= owed]
    return min(cover, key=key) if cover else max(fit, key=key)


def _revoke_building(sim: Any, book: Any, agent: Any, house: str, act: dict, turn: int, cause: str) -> Tuple[bool, str]:
    """REVOKE <house> building (E83): the building _crown_pick names leaves the house and the Crown cries it at a
    remate; a work open on it stops; the cause is answered (a conviction spent, or the debt's clock started again)
    and the house's fines to the Crown are cleared up to the building's appraisal (Daniel, 2026-12-22)."""
    from c1600.systems import censos, obras
    if not _revoke_buildings(sim):
        act["_gate"] = "legality"
        return False, "no hay remate de la Corona en esta partida"
    b = _crown_pick(sim, agent)
    if b is None:
        act["_gate"] = "standing"
        return False, "{} no tiene edificio que la Corona pueda tomar (hacienda, molino u obraje suyo, sin censo ni obras)".format(house)
    place = obras.place_of(b)
    act["place"] = place
    if _DRY:
        return True, "retiraría a {} {} por {}: pasaría a la Real Hacienda, que {} sacaría a remate".format(
            house, obras.place_art(b, "el"), _CAUSE_ES[cause], "la" if obras.place_fem(b) else "lo")
    value, work = censos.appraisal(b), obras.open_work(b)
    r = sim.censos.cry_for_crown(sim, agent, b, turn, cause)     # first: a failure leaves the fines and the cause as they were
    _drop_orders(b)
    works = getattr(sim, "obras", None)
    if work is not None and works is not None and work in works.works:
        works._abandon(work, sim.censos.events, "comiso", turn)
    cleared = book.answer_cause(house, turn, building=True, value=value)
    book.grant(turn, house, "edificio: " + place, revoked=True, why=_CAUSE_ES[cause])
    agent._active_loans = book.view(house)
    book.act(turn)
    return True, "retira a {} {} por {}{}: la Real Hacienda {} saca a remate (remate-{}, postura {:.0f})".format(
        house, obras.place_art(b, "el"), _CAUSE_ES[cause],
        "" if not cleared else " y le da por pagados {:.0f} pesos de multas".format(cleared),
        "la" if obras.place_fem(b) else "lo", r["id"], r["floor"])


def _rule_governor_active(sim: Any) -> bool:
    return not getattr(sim, "governor_is_agent", False) and GOVERNOR not in PERSISTENT_HOUSES


def _nothing_to_take(sim: Any, name: str) -> bool:
    """The house has no cash and no goods a seizure could take (the SEIZE gate's own measure)."""
    a = _find_agent(sim, name)
    if a is None:
        return True
    return max(0.0, float(a.gold)) + sum(float(q or 0.0) * _value_of(sim, g) for g, q in (a.inventory or {}).items()) <= 0.5


def settle_cases(sim: Any, turn: int) -> int:
    """A debt case the Governor could do nothing with is closed before he sits, whoever holds the office. "settled":
    nothing overdue is left between its two houses (the loan was repaid, collected when due or written off). "void":
    the debtor has no cash and no goods to take; the debt stands, and the creditor may demand again when he has.
    Until 2026-12-29 both stayed open, his SEIZE on them was refused every turn, and two of them filled what he hears
    in a turn (GOV_HEAR_PER_TURN) for the rest of the run (QA, 2026-12-29, F1 and round 2 R1)."""
    book, n = _sim_politics(sim), 0
    if book is None:
        return 0
    for c in book.open_cases():
        if c.get("kind", "debt") != "debt":
            continue
        if not any(book.overdue(l, turn) for l in book.owed_to(c["by"], c["against"])):
            book.close_case(c, turn, "settled", "nothing overdue is left")
            n += 1
        elif _nothing_to_take(sim, c["against"]):
            book.close_case(c, turn, "void", "nothing to take")
            n += 1
    return n


def rule_house_debts(sim: Any, turn: int) -> int:
    """Rule-driven creditors demand what is overdue, through the same verb and gates."""
    from c1600.systems import politics as _p
    book, n = _sim_politics(sim), 0
    if book is None:
        return 0
    for l in sorted(book.open_loans(), key=lambda x: x["id"]):
        if l["kind"] != "offer" or l["lender"] in PERSISTENT_HOUSES or l["due"] is None:
            continue
        a = _find_agent(sim, l["lender"])
        if a is None or getattr(a, "is_player", False) or getattr(a, "bankrupt", False):
            continue
        if turn > l["due"] + int(_p._cfg("DEMAND_GRACE")) and l["balance"] > 1.0 \
                and not any(c["by"] == l["lender"] and c["against"] == l["borrower"] for c in book.open_cases()) \
                and not _nothing_to_take(sim, l["borrower"]):     # a case against a man with nothing is void (settle_cases)
            ok, _m = apply(sim, l["lender"], "DEMAND {}".format(l["borrower"]), turn)
            n += 1 if ok else 0
    return n


def _rule_grants_city(sim: Any, p: dict) -> bool:
    """A rule-driven Governor grants what the city asks through its Cabildo unless his chest cannot bear it: a lower
    alcabala or more spending only with CABILDO_RULE_CHEST_TURNS turns of his own spending in the treasury."""
    from c1600.systems import cabildo as _c
    gov = sim.governor
    costs = (p["verb"] == "TAX" and p["want"] is not None and p["base"] is not None and p["want"] < p["base"]) or \
            (p["verb"] == "SPEND" and p["want"] is not None and p["base"] is not None and p["want"] > p["base"])
    if not costs:
        return True
    spend = sum(float(getattr(gov, attr, 0.0) or 0.0) for attr in _SPEND_ATTR.values())
    return float(gov.treasury) >= float(_c._cfg("CABILDO_RULE_CHEST_TURNS")) * spend


def city_grants_step(sim: Any, turn: int) -> int:
    """What a rule-driven Governor granted the city runs its term (CABILDO_ASK_TURNS); then the alcabala or the line
    of spending returns to his rule. A tariff stays: there is no rule to return it to."""
    book, n = getattr(sim, "cabildo", None), 0
    if book is None or not _rule_governor_active(sim):
        return 0
    d, pet = sim.directives, getattr(sim, "petitions", None)
    for verb, subject, value in book.grants_due(turn):
        now = d.tax_rate_override if verb == "TAX" else d.spending_orders.get(subject)
        if now is None or abs(float(now) - float(value)) > 1e-6:
            book.grant_ended(turn, verb, subject, False)      # a later order stands in its place: not his to undo (QA, 2026-12-08)
            continue
        # The end of a term answers nobody: what is asked on the same matter meanwhile stays open before him.
        held = {h: p for h, p in (pet.open if pet else {}).items() if p["verb"] == verb and p["subject"] == subject}
        for h in held:
            pet.open.pop(h)
        ok, _m = apply(sim, GOVERNOR, "TAX auto" if verb == "TAX" else "SPEND {} auto".format(subject), turn)
        if pet:
            pet.open.update(held)
        book.grant_ended(turn, verb, subject, ok)
        n += 1 if ok else 0
    return n


def rule_governor(sim: Any, turn: int) -> int:
    """A rule-driven Governor takes up the first few items of his docket, those who stand best with
    him first. He obliges the generous: their petitions are granted, a debt owed by a man who has
    given him more than the creditor is let lie. Every act passes the same gates as an agent's."""
    from c1600.systems import politics as _p
    book, pet, n = _sim_politics(sim), getattr(sim, "petitions", None), 0
    if book is None or not _rule_governor_active(sim):
        return 0
    for it in book.heard(turn, getattr(pet, "open", None)):
        if it["kind"] == "petition":
            p = pet.open.get(it["house"]) if pet else None
            if p is None or (it["favour"] < _p._cfg("GOV_RULE_FAVOUR_GRANT") and not (it["house"] == CABILDO and _rule_grants_city(sim, p))):
                continue                                  # not obliged: it waits, and lapses as before
            ask = {"verb": p["verb"]}
            if p["verb"] == "TAX":
                ask["rate"] = p["want"]
            elif p["verb"] == "TARIFF":
                ask.update(good=p["subject"], rate=p["want"])
            else:
                ask.update(line=p["subject"], amount=p["want"])
            city = it["house"] == CABILDO
            ok, _m = _apply_act(sim, GOVERNOR, order_text(ask), ask, turn)
            if ok and city and p["verb"] != "TARIFF" and getattr(sim, "cabildo", None) is not None:
                # For a term, then he returns it to his rule. A tariff has no rule to return to: it stays.
                sim.cabildo.granted(p["verb"], p["subject"], turn,
                                    sim.directives.tax_rate_override if p["verb"] == "TAX" else sim.directives.spending_orders.get(p["subject"]))
            n += 1 if ok else 0
        elif it.get("case_kind") == "denounce":
            if book.favour(it["against"], turn) - it["favour"] > _p._cfg("GOV_RULE_SHELVE_MARGIN"):
                ok, _m = apply(sim, GOVERNOR, "DISMISS {}".format(it["house"]), turn)
            else:
                ok, _m = apply(sim, GOVERNOR, "INQUIRE {}".format(it["against"]), turn)
            n += 1 if ok else 0
        else:
            debtor_f = book.favour(it["against"], turn)
            if debtor_f - it["favour"] > _p._cfg("GOV_RULE_SHELVE_MARGIN"):
                ok, _m = apply(sim, GOVERNOR, "DISMISS {}".format(it["house"]), turn)
            else:
                ok, _m = apply(sim, GOVERNOR, "SEIZE {} {:.2f}".format(it["against"], it["amount"]), turn)
            n += 1 if ok else 0
    if _revoke_buildings(sim):                    # a fine unpaid REVOKE_DEBT_TURNS turns: a building to the Crown (E83)
        for a in sorted(getattr(sim, "agents", []) or [], key=lambda x: x.name):
            if a.name == GOVERNOR or getattr(a, "bankrupt", False) or not book.crown_overdue(a.name, turn) \
                    or _crown_pick(sim, a) is None:
                continue
            ok, _m = apply(sim, GOVERNOR, "REVOKE {} building".format(a.name), turn)
            if ok:
                n += 1
                break                                 # one a turn
    granted = {(g["house"], g["what"]) for g in book.grants}
    for a in sorted(getattr(sim, "agents", []) or [], key=lambda x: (-book.favour(x.name, turn), x.name)):
        f = book.favour(a.name, turn)
        if f < _p._cfg("GOV_RULE_FAVOUR_LICENCE"):
            break
        if getattr(a, "bankrupt", False) or not isinstance(getattr(a, "licenses", None), set) \
                or "trade" in a.licenses or (a.name, "trade") in granted:
            continue
        ok, _m = apply(sim, GOVERNOR, "GRANT {} trade".format(a.name), turn)
        n += 1 if ok else 0
        break                                         # one such favour a turn
    return n


def _house_open(sim: Any, name: str, agent: Any, out: dict, add) -> None:
    """Gifts, repayments, demands and pardons this house may order now."""
    from c1600.systems import politics as _p
    book = _sim_politics(sim)
    if book is None:
        return
    turn = getattr(sim, "turn", 0)
    creditors = sorted({l["lender"] for l in book.owed_by(name) if l["lender"] != _p.CROWN})
    debtors = sorted({l["borrower"] for l in book.owed_to(name)})
    overdue = sorted({l["borrower"] for l in book.owed_to(name) if book.overdue(l, turn)}
                     - {c["against"] for c in book.open_cases() if c["by"] == name})
    p = partners(sim, name)
    near = [x.split(" (")[0] for x in (p.get("rivals", []) + p.get("buy_from_you", []) + p.get("sell_to_you", []))][:4]
    out["houses"] = sorted(set(out["houses"]) | {GOVERNOR} | set(creditors) | set(debtors) | set(near))
    top = max(0.0, float(agent.gold)) * _p._cfg("GIFT_MAX_SHARE")
    if top >= 1 and book.gifts_this_turn(name, turn) < _p._cfg("GIFTS_PER_TURN"):
        add("GIFT", '{"verb":"GIFT","house":"El Gobernador","amount":30}',
            "to the Governor or a house, at most {:.0f}; private".format(top))
    for c in creditors:
        owed = sum(l["balance"] for l in book.owed_by(name, c))
        add("REPAY", '{{"verb":"REPAY","house":"{}","amount":{:.0f}}}'.format(c, owed), "you owe {:.0f}".format(owed))
    for d in overdue:
        add("DEMAND", '{{"verb":"DEMAND","house":"{}"}}'.format(d), "overdue: the Governor may seize to pay you, or let it lie")
    for d in debtors:
        add("FORGIVE", '{{"verb":"FORGIVE","house":"{}"}}'.format(d), "writes off what it owes you")
    sea = sorted(g for g in out["goods"] if g in config.FOB_PRICES)
    if sea and float(agent.gold) * _p._cfg("SMUGGLE_MAX_SHARE") >= config.FOB_PRICES[sea[0]] * _p._cfg("SMUGGLE_PRICE_MULT") * 5 \
            and not any(r["house"] == name and r["turn"] == turn for r in book.contraband):
        add("SMUGGLE", '{{"verb":"SMUGGLE","good":"{}","n":20}}'.format(sea[0]),
            "off the books, foreign price; {:.0%} caught: goods lost, fine".format(_p._cfg("SMUGGLE_DETECT")))
    if not any(c["by"] == name and c.get("kind") == "denounce" for c in book.open_cases()):
        add("DENOUNCE", '{"verb":"DENOUNCE","house":"<house>"}', "for contraband; if false you pay {:g}".format(_p._cfg("DENOUNCE_FALSE_FINE")))
    ppl = getattr(sim, "people", None)
    hh = (ppl.households.get(name) if ppl is not None else None) or {}
    if hh and (hh.get("fama", "limpio") != "limpio" or ppl.linaje(name) == "nuevo") \
            and (hh.get("probanza") or {}).get("status") not in ("pending", "failed", "exposed") \
            and float(agent.gold) >= config.PROBANZA_COST:
        add("PROBANZA", '{"verb":"PROBANZA","amount":0}',
            "proof of limpieza, {:g} pesos, read in {} turns; amount = pesos to the witnesses ({:g}+ buys a clean proof)".format(
                config.PROBANZA_COST, config.PROBANZA_TURNS, config.PROBANZA_BRIBE_MIN))


def _gov_open(sim: Any, out: dict, add) -> None:
    """The Governor's acts of grace and punishment, and the cases before him this turn."""
    from c1600.systems import politics as _p
    book = _sim_politics(sim)
    if book is None:
        return
    turn = getattr(sim, "turn", 0)
    if book.acts_left(turn) <= 0:
        return
    heard = book.heard(turn, getattr(getattr(sim, "petitions", None), "open", None))
    live = [a for a in sim.agents if not getattr(a, "bankrupt", False) and isinstance(getattr(a, "licenses", None), set)]
    givers = {g["from"] for g in book.gifts if g["to"] == GOVERNOR and turn - g["turn"] < 12}
    names = set(out["houses"]) | givers | set(book.impounded) | {l["borrower"] for l in book.open_loans() if l["lender"] == _p.CROWN}
    for it in heard:
        if it["kind"] == "case" and it.get("case_kind") == "denounce":
            names |= {it["house"], it["against"]}
            add("INQUIRE", '{{"verb":"INQUIRE","house":"{}"}}'.format(it["against"]), "case #{}: officers search {}'s stores".format(it["id"], it["against"]))
            add("DISMISS", '{{"verb":"DISMISS","house":"{}"}}'.format(it["house"]), "lets the denunciation by {} lie".format(it["house"]))
        elif it["kind"] == "case":
            names |= {it["house"], it["against"]}
            add("SEIZE", '{{"verb":"SEIZE","house":"{}","amount":{:.0f}}}'.format(it["against"], it["amount"]),
                "case #{}: pays {} from {}'s cash, then its goods".format(it["id"], it["house"], it["against"]))
            add("DISMISS", '{{"verb":"DISMISS","house":"{}"}}'.format(it["house"]), "lets the demand of {} lie".format(it["house"]))
    reqs = book.open_requests() if _model_licences(sim) else []
    for r in reqs[:int(config.GOV_BRIEF_REQUESTS)]:              # licence requests (E83): his to grant or refuse
        names.add(r["house"])
        add("GRANT", '{{"verb":"GRANT","house":"{}","licence":"request"}}'.format(r["house"]),
            "{} asks to {}: fee {:.0f} to the Caja; favour {:.0f}; unanswered, the rule decides at turn {}".format(
                r["house"], r["text"], r["fee"], book.favour(r["house"], turn), r["decide_by"]))
    if reqs:
        add("DENY", '{"verb":"DENY","house":"<house>","licence":"request"}', "refuses a licence request")
        if len(reqs) > int(config.GOV_BRIEF_REQUESTS):
            out["help"].append("  {} more licence requests wait.".format(len(reqs) - int(config.GOV_BRIEF_REQUESTS)))
    if _revoke_for_cause():
        shown = 0
        for a in sorted(live, key=lambda x: x.name):             # houses he may revoke from now (E83)
            why = book.cause(a.name, turn)
            if why is None or a.name == GOVERNOR:
                continue
            if shown >= int(config.GOV_BRIEF_CAUSES):
                break
            b = _crown_pick(sim, a) if _revoke_buildings(sim) else None
            if why == "conviction":
                c = book.open_convictions(a.name, turn)[0]
                cause_t = "convicted of contraband at turn {}".format(c["turn"])
            else:
                owed = book.crown_overdue(a.name, turn)
                cause_t = "owes the Crown {:.0f} in fines unpaid since turn {}".format(sum(l["balance"] for l in owed), min(l["due"] for l in owed))
            names.add(a.name)
            if b is not None:
                from c1600.systems import censos, obras
                add("REVOKE", '{{"verb":"REVOKE","house":"{}","licence":"building"}}'.format(a.name),
                    "{}: {}; the Crown would take its {} (worth {:.0f})".format(a.name, cause_t, obras.place_of(b), censos.appraisal(b)))
            else:
                out["help"].append("  Cause to revoke a licence from {}: {}.".format(a.name, cause_t))
            shown += 1
    names |= {a.name for a in sorted(live, key=lambda a: -float(a.gold))[:6]}
    out["houses"] = sorted(n for n in names if n != GOVERNOR)
    add("GRANT", '{"verb":"GRANT","house":"<house>","licence":"trade"}', "gives a licence (trade, industry, farm): a new business for that house")
    add("REVOKE", '{"verb":"REVOKE","house":"<house>","licence":"trade"}',
        "takes one away{}".format(", or a building to the Crown's remate (licence building); only with cause: a "
                                  "conviction or a fine unpaid {} turns".format(int(config.REVOKE_DEBT_TURNS))
                                  if _revoke_buildings(sim) else ""))
    add("FINE", '{"verb":"FINE","house":"<house>","amount":100}', "to the treasury; at most {:g}; what it cannot pay it owes the Crown".format(_p._cfg("GOV_FINE_MAX")))
    add("SEIZE", '{"verb":"SEIZE","house":"<house>","amount":100}', "with no case before you: cash to the treasury, goods held for the Crown")
    if book.impounded or any(l["lender"] == _p.CROWN for l in book.open_loans()):
        add("PARDON", '{"verb":"PARDON","house":"<house>"}', "forgives what it owes the Crown and returns goods held")
    H = out["help"]
    H.append("  At most {} acts of grace or punishment a turn ({} left).".format(_p._cfg("GOV_ACTS_PER_TURN"), book.acts_left(turn)))


# ---------------------------------------------------------------------------
# The Cabildo (cabildo.py; docs/core/POLITICS_DESIGN.md, P3)
# ---------------------------------------------------------------------------

def _cabildo(sim: Any, agent: Any, name: str, act: dict, turn: int, label) -> Tuple[bool, str]:
    from c1600.systems import cabildo as _c
    book, v = getattr(sim, "cabildo", None), act["verb"]
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay Cabildo en esta partida"
    if v == "STAND":
        if not book.holds(book.next_election(turn)):
            act["_gate"] = "legality"
            return False, "no hay elección del Cabildo por delante"
        if name in book.candidates or book.stands_lasting(name):
            act["_gate"] = "rate"
            return False, "ya se presenta a la elección: su candidatura sigue hasta que la retire"
        lasting = not _rule_house(sim, name)          # a rule house decides again at each canvass (A31)
        if not _DRY:
            book.stand(name, turn, lasting=lasting)
        return True, "se presenta a la elección del Cabildo (vuelta {}){}".format(
            book.next_election(turn), "; sigue presentándose hasta que la retire" if lasting else "")
    if v == "WITHDRAW":
        if name not in book.candidates and not book.stands_lasting(name):
            act["_gate"] = "standing"
            return False, "no se presenta a la elección"
        if not _DRY:
            book.withdraw(name, turn)
        return True, "retira su candidatura al Cabildo"
    if v == "VOTE":
        cand = _canon(sim, act.get("house", ""))
        if cand is None or cand not in book.candidates:
            act["_gate"] = "standing"
            return False, "{} no se presenta a la elección".format(act.get("house"))
        act["house"] = cand
        if cand not in _may_vote_for(book, name):
            act["_gate"] = "rate"
            return False, "ya votó por {}".format(cand)
        if not _DRY:
            book.vote(name, cand)
            book._ev(turn, "ballot", voter=name, candidate=cand)
        return True, "vota por {} para el Cabildo".format(cand)
    if name not in book.seats:
        act["_gate"] = "standing"
        return False, "no tiene asiento en el Cabildo"
    if v in ("AYE", "NAY"):
        m = book.motions.get(act["n"])
        if m is None or m["status"] != "open":
            act["_gate"] = "standing"
            return False, "no hay moción #{} abierta".format(act["n"])
        if m["votes"].get(name) is (v == "AYE"):
            act["_gate"] = "rate"
            return False, "ya votó así la moción #{}".format(act["n"])
        if not _DRY:
            m["votes"][name] = (v == "AYE")
        return True, "vota {} a la moción #{} ({})".format("sí" if v == "AYE" else "no", m["id"], m["text"])
    if any(m["by"] == name for m in book.open_motions()):
        act["_gate"] = "rate"
        return False, "ya tiene una moción abierta"
    if v == "TASA":
        good = act["good"]
        allowed = getattr(sim, "goods_allowed", None)
        if allowed is not None and good not in allowed:
            act["_gate"] = "legality"
            return False, "{} no existe en esta época".format(label(good))
        lo, hi = _price_bounds(good)
        if not lo <= act["amount"] <= hi:
            act["_gate"] = "rate"
            return False, "la tasa debe estar entre {:.1f} y {:.1f}".format(lo, hi)
        from c1600.systems import trigo as _trigo
        landed = _trigo.usual_price(sim, good, 0.0)          # wheat: what Sevilla's fleet lands it at; other goods 0
        if act["amount"] < landed - 0.005:
            # Daniel, 2026-12-22 (E80, S3, QA round 2): no cap on wheat under what it lands at, or the fleet's
            # shippers would sell at a loss while it held (the bakery's flour cap carried 8 to 0 on seed 42).
            act["_gate"] = "rate"
            return False, "{} llega de Sevilla a {:.2f}: no se tasa por debajo".format(label(good), landed)
        held = book.tasas.get(good)
        if held is not None and act["amount"] > held + 0.005:
            act["_gate"] = "rate"
            return False, "ya rige una tasa de {} a {:g}: una tasa en vigor se baja o se deja vencer, no se sube".format(label(good), held)
        if good in _c._cfg("CABILDO_ABASTO_GOODS"):
            # A staple the council itself brakes (Daniel, 2026-12-14): a cap under the council's own is moved only
            # while the plaza sells it past the council's trigger. One councillor refiling a cap at the usual price
            # held bread there for a whole run, the neutral councillors agreeing because bread was merely dear.
            own = BASE_PRICES[good] * _c._cfg("CABILDO_ABASTO_AT") * _c._cfg("CABILDO_ABASTO_BINDS")
            trigger = BASE_PRICES[good] * _c._cfg("CABILDO_ABASTO_TRIGGER")
            if act["amount"] < own - 0.005 and _market_price(sim, good) <= trigger:
                act["_gate"] = "rate"
                return False, "el Cabildo no tasa {} por debajo de {:.2f} mientras la plaza no lo venda a más de {:.2f}".format(
                    label(good), own, trigger)
        args = {"good": good, "amount": round(act["amount"], 2)}
    elif v == "BREAK":
        if act["good"] not in getattr(getattr(sim, "gremios", None), "gremios", {}):
            act["_gate"] = "standing"
            return False, "no hay gremio de {}".format(label(act["good"]))
        args = {"good": act["good"]}
    elif v == "RESOLVE":
        pet, ask = getattr(sim, "petitions", None), act["ask"]
        if pet is None:
            act["_gate"] = "legality"
            return False, "no hay a quién pedir en esta partida"
        allowed = getattr(sim, "goods_allowed", None)
        if ask["verb"] == "TARIFF" and allowed is not None and ask["good"] not in allowed:
            act["_gate"] = "legality"
            return False, "{} no existe en esta época".format(label(ask["good"]))
        if CABILDO in pet.open or any(m["kind"] == "RESOLVE" and m["status"] in ("open", "passed") for m in book.motions.values()):
            act["_gate"] = "rate"
            return False, "la ciudad ya tiene una petición en curso: una a la vez"
        _subject, want, cur, text = _matter(sim, ask)
        if want is not None and cur is not None and abs(want - cur) < 1e-9:
            act["_gate"] = "rate"
            return False, "eso ya está en vigor ({})".format(text)
        args = {"ask": dict(ask), "text": text}
    else:  # NOMINATE
        h = _canon(sim, act.get("house", ""))
        ha = _find_agent(sim, h) if h and h != GOVERNOR else None
        if ha is None or h == name or getattr(ha, "bankrupt", False) or not isinstance(getattr(ha, "licenses", None), set):
            act["_gate"] = "standing"
            return False, "casa desconocida o propia: {}".format(act.get("house"))
        if "trade" in ha.licenses:
            act["_gate"] = "standing"
            return False, "{} ya tiene licencia de comercio".format(h)
        act["house"] = h
        args = {"house": h}
    text = _CAB_TEXT[v].format(**{**args, "good": _motion_good(args["good"], label) if args.get("good") else ""})
    if _DRY:
        return True, "propondría al Cabildo: " + text
    m = book.move(turn, name, v, args, text)
    return True, "propone al Cabildo (#{}): {}".format(m["id"], text)


def _veto(sim: Any, act: dict, turn: int) -> Tuple[bool, str]:
    book = getattr(sim, "cabildo", None)
    m = book.motions.get(act["n"]) if book is not None else None
    if m is None or m["status"] != "passed":
        act["_gate"] = "standing"
        return False, "el Cabildo no ha aprobado una moción #{} pendiente".format(act["n"])
    if not _DRY:
        book.veto(m, turn, shielded=_hurt_by(sim, m))
    return True, "veta el acuerdo del Cabildo: {}".format(m["text"])


def _motion_good(good: str, label=None) -> str:
    """A good as a motion's text and its enactment name it: the mover's own word for it where it has one, else the
    chronicle's (Daniel's play, 2026-12: "tasa de fresh fish a 2.75 la pieza", and the raw id once enacted)."""
    from c1600.sim import chronicle
    named = label(good) if label is not None else None
    return named if named and named != good.replace("_", " ") else chronicle._g(good)


def _enact(sim: Any, m: dict, turn: int) -> str:
    book, a = sim.cabildo, m["args"]
    if m["kind"] == "TASA":
        held = book.tasas.get(a["good"])
        if held is not None and a["amount"] > held + 0.005:
            # A cap in force is lowered or left to lapse, never raised (QA, 2026-12-14): two caps on one good can be
            # carried the same turn, and the dearer one, enacted last, would undo the council's.
            return "sin efecto: rige una tasa más baja de {} ({:g}), que sigue hasta su término".format(_motion_good(a["good"]), held)
        book.set_tasa(a["good"], a["amount"], turn)
        return m.get("text") or _CAB_TEXT["TASA"].format(good=_motion_good(a["good"]), amount=a["amount"])   # as it was moved
    if m["kind"] == "BREAK":
        gb = getattr(sim, "gremios", None)
        if gb is not None and a["good"] in gb.gremios:
            del gb.gremios[a["good"]]
            gb._event(turn, a["good"], "dissolved", m["by"], "el Cabildo rompe el gremio")
            return "se rompe el gremio de {}".format(_motion_good(a["good"]))
        return "el gremio de {} ya no existía".format(_motion_good(a["good"]))
    if m["kind"] == "RESOLVE":
        pet = getattr(sim, "petitions", None)
        if pet is None or CABILDO in pet.open:
            return "la petición de la ciudad queda sin efecto"
        subject, want, base, text = _matter(sim, a["ask"])
        pet.file(CABILDO, a["ask"]["verb"], subject, want, base, text, turn)
        return "la ciudad pide al Gobernador: {}".format(text)
    h = _find_agent(sim, a["house"])
    if h is None or getattr(h, "bankrupt", False) or "trade" in h.licenses:
        return "la recomendación de {} queda sin efecto".format(a["house"])
    h.licenses.add("trade")
    if getattr(sim, "politics", None) is not None:
        sim.politics.grant(turn, a["house"], "trade", why="acuerdo del Cabildo")
    return "{} recibe licencia de comercio por recomendación del Cabildo".format(a["house"])


def _score(sim: Any, voter: str, other: str, turn: int) -> float:
    """How the record leans a rule-driven house toward another: kin, gifts received, deals; breaches and demands against."""
    rel = getattr(getattr(sim, "relations", None), "pairs", {}) or {}
    p = rel.get("|".join(sorted((voter, other))))
    s = 0.0
    if p:
        them = p["by"].get(other, {})
        s += 5.0 if p.get("kin") else 0.0
        s += float(p.get("deals", 0)) + float(them.get("accepted", 0)) + float(them.get("voted_for", 0))
        s -= 3.0 * (float(them.get("broke_floor", 0)) + float(them.get("defaulted", 0)) + float(them.get("demanded", 0)))
    pol = getattr(sim, "politics", None)
    if pol is not None:
        s += pol.regard(other, voter, turn) / 20.0
    ppl = getattr(sim, "people", None)
    if ppl is not None and ppl.fama(voter) == "limpio":        # a doubted voter does not hold it against another
        s -= config.CABILDO_FAMA_PENALTY.get(ppl.fama(other), 0.0)
    return s


def characters_step(sim: Any, turn: int) -> int:
    """Each head of a house gets his two traits and his want (character.py), drawn once per person: at the start,
    and again for an heir. Returns how many were drawn this turn. The rivals a want may name are the houses of
    the same trade, which is why this is done here and not in the people's book."""
    from c1600.systems import character as _ch
    ppl = getattr(sim, "people", None)
    if ppl is None:
        return 0
    chars, wants = ppl.__dict__.setdefault("characters", {}), ppl.__dict__.setdefault("wants", {})
    n = 0
    for a in getattr(sim, "agents", None) or []:
        h = ppl.households.get(a.name)
        if h is None or getattr(a, "bankrupt", False):
            continue
        head = ppl.head(a.name)
        hh = {"head": {"name": head["name"]} if head else {}, "successions": h["successions"], "children": ppl._living(a.name, "child")}
        key = _ch.person_key(a.name, hh)
        if (chars.get(a.name) or {}).get("key") == key:
            continue
        rivals = [x.split(" (")[0] for x in partners(sim, a.name)["rivals"]] if getattr(a, "buildings", None) else []
        chars[a.name] = dict(_ch.draw(getattr(sim, "seed", 0) or 0, a.name, hh, rivals, wants), key=key)
        n += 1
    return n


def _want(sim: Any, name: str) -> Tuple[str, str]:
    """(want, the rival it names) of the head of this house; ("", "") when none is drawn."""
    c = getattr(getattr(sim, "people", None), "__dict__", {}).get("characters", {}).get(name) or {}
    return c.get("want", ""), c.get("rival", "")


def _trade(agent: Any) -> Tuple[set, set]:
    """(goods the house makes, goods its works take in)."""
    if agent is None:
        return set(), set()
    return ({g for g in (_output_good(b) for b in (getattr(agent, "buildings", None) or [])) if g},
            {g for g in (_input_good(b) for b in _npc_buildings(agent)) if g})


def _interest(sim: Any, voter: str, other: str) -> float:
    """How a rule-driven voter's trade leans it toward a candidate. The council caps prices: a candidate who makes
    what the voter makes, or buys what it buys, would vote as the voter would; one who buys what the voter makes,
    or makes what it buys, would vote against it. Counted per good; nothing here is shown to an agent."""
    from c1600.systems import cabildo as _c
    mk, us = _trade(_find_agent(sim, voter))
    cmk, cus = _trade(_find_agent(sim, other))
    return float(_c._cfg("CABILDO_RULE_INTEREST")) * (len(mk & cmk) + len(us & cus) - len(mk & cus) - len(us & cmk))


def _peak_price(sim: Any, good: str) -> float:
    """The dearest the plaza quoted a good in the last CABILDO_TERM turns (the quote, not a sale: a capped good
    trades at its cap while its quote may read more). A cap is judged by it, not by one turn's quote: the quote of
    a capped good dips under the cap now and then while its seller still asks far more."""
    from c1600.systems import cabildo as _c
    logs = (getattr(sim, "log", None) or [])[-int(_c._cfg("CABILDO_TERM")):]
    seen = [float(p) for p in ((l.get("market") or {}).get(good) for l in logs) if isinstance(p, (int, float))]
    return max(seen) if seen else BASE_PRICES[good]


def _poor_table(sim: Any) -> set:
    """The goods the poor buy in this world: every good with a share in one of their needs as the needs give it
    here (needs.mix over the world's goods: rum and cigars where they exist, no casabe where none is made).
    Daniel, 2026-12-21 (E80, S3): "The needs' poor mix"; 2026-12-22: "What the poor buy in that world". The old
    demand table's row (STRATA_BASE_DEMAND) before, which still named wheat bread, flour and grain and never maize
    or casabe."""
    from c1600.systems import needs as _needs
    allowed = _needs.allowed_of(sim.town)
    return {g for n in _needs.needs_of("poor") for g, s in _needs.mix("poor", n, None, allowed).items() if s > 0}


def _abasto(sim: Any, good: str, cap: float) -> bool:
    """A cap on a staple of the poor's table that the plaza sells dear, set no lower than its usual price: the
    council's own business (the posturas of 1586, docs/world/LORE_1586.md), so a councillor with no stake in it agrees.
    A staple already under a tasa counts as dear while the plaza sells it at the cap, for a cap no higher than the
    one in force: he agrees to keep what holds the price, never to lift it."""
    from c1600.systems import cabildo as _c
    base = BASE_PRICES.get(good, 0.0)
    if not (base and good in _poor_table(sim) and base <= cap < _price_bounds(good)[1] - 0.005):
        return False                                  # under the usual price, or at the plaza's own ceiling: no cap at all
    held = (getattr(getattr(sim, "cabildo", None), "tasas", None) or {}).get(good)
    price = _market_price(sim, good)
    dear = price > base * _c._cfg("CABILDO_RULE_TASA_TRIGGER")
    if held is not None:
        return bool(cap <= held + 0.005 and (dear or _peak_price(sim, good) >= held * _c._cfg("CABILDO_ABASTO_BINDS")))
    return bool(dear and cap < price)                 # a cap above what the plaza asks caps nothing


def _honra(sim: Any, name: str) -> float:
    """What a house's Honra is worth in another's leaning: a vote for it, an aye to what it moves (Daniel, 2026-12-08).
    One point of leaning per CABILDO_RULE_HONRA_PER points of Honra, at most CABILDO_RULE_HONRA_MAX either way."""
    from c1600.systems import cabildo as _c
    led = getattr(sim, "laurels", None)
    if led is None:
        return 0.0
    top = float(_c._cfg("CABILDO_RULE_HONRA_MAX"))
    return max(-top, min(top, led.points([name])[name]["honra"] / float(_c._cfg("CABILDO_RULE_HONRA_PER"))))


def _rule_house(sim: Any, name: str) -> bool:
    a = _find_agent(sim, name)
    return a is not None and name not in PERSISTENT_HOUSES and not getattr(a, "is_player", False) and not getattr(a, "bankrupt", False)


def cabildo_step(sim: Any, turn: int) -> int:
    """Each turn: seats of failed houses fall; carried motions take effect or are vetoed; elections when due;
    rule-driven councillors vote and may move a tasa; motions are counted. Every order passes the same gates."""
    from c1600.systems import cabildo as _c
    from c1600.systems import politics as _p
    book, n = getattr(sim, "cabildo", None), 0
    if book is None:
        return 0
    alive = _alive_names(sim)
    book.sweep(turn, alive)
    n += city_grants_step(sim, turn)
    for m in [m for m in book.awaiting() if m.get("passed", turn) < turn]:
        if _rule_governor_active(sim) and _rule_veto(sim, m, turn):
            apply(sim, GOVERNOR, "VETO {}".format(m["id"]), turn)
        else:
            book.enacted(m, turn, _enact(sim, m, turn))
        n += 1
    if book.canvass_open(turn) and not book.canvassed(turn):
        book.redeclare(turn, {h for h in alive if not _rule_house(sim, h)})   # candidacies that last (A31) stand again, before the rule houses declare
        # Rule-driven houses declare ahead of the vote, so the names are public while a house may still vote for
        # them or court them: first the heads who want an office (character.py), then the richest, up to
        # CABILDO_RULE_STAND_TOP. Counted among rule houses: a cast house's wealth takes no place.
        rich = sorted([a for a in sim.agents if _npc_buildings(a) and _rule_house(sim, a.name)],
                      key=lambda a: (_want(sim, a.name)[0] != "oficio", -float(a.gold), a.name))
        for a in rich[:int(_c._cfg("CABILDO_RULE_STAND_TOP"))]:
            if a.name not in book.candidates:
                apply(sim, a.name, "STAND", turn)
        book.canvass_done(turn)
    if book.election_due(turn):
        for a in sorted(sim.agents, key=lambda x: x.name):
            if not _rule_house(sim, a.name) or a.name in book.ballots or not book.candidates:
                continue
            if a.name in book.candidates:
                choice = a.name
            else:
                # The record between them, then its trade; the richer only between two it leans to alike. A house
                # that leans to no candidate does not vote: wealth alone wins no vote (cabildo.py; ruling P2).
                # Honra (Daniel, 2026-12-08): dishonour counts against a candidate with every voter; between two a
                # voter leans to alike the more honoured has the vote; and a voter with no leaning of its own gives
                # its vote by name alone, each candidate's chance in proportion to his Honra (the voter's own die).
                foe = _want(sim, a.name)                     # a head who wants a rival's fall does not seat him
                hon = {c: _honra(sim, c) for c in book.candidates}
                lean = {c: _score(sim, a.name, c, turn) + _interest(sim, a.name, c) + min(0.0, hon[c])
                           - (float(_c._cfg("CABILDO_RULE_FOE")) if foe == ("ruina", c) else 0.0) for c in book.candidates}
                choice = max(book.candidates, key=lambda c: (lean[c], hon[c], float(getattr(_find_agent(sim, c), "gold", 0.0)), c))
                if lean[choice] <= 0:
                    named = [c for c in book.candidates if hon[c] > 0 and lean[c] >= 0]
                    if not named:
                        continue
                    x, choice = _roll(sim, "voto", turn, a.name) * sum(hon[c] for c in named), named[-1]
                    for c in named:
                        x -= hon[c]
                        if x < 0:
                            choice = c
                            break
            apply(sim, a.name, "VOTE {}".format(choice), turn)
        book.elect(turn, alive, {a.name: float(a.gold) for a in sim.agents})
        n += 1
    for m in book.open_motions():
        for h in sorted(book.seats):
            if h in m["votes"] or not _rule_house(sim, h):
                continue
            apply(sim, h, "{} {}".format("AYE" if _rule_aye(sim, h, m, turn) else "NAY", m["id"]), turn)
            n += 1
    if not book.open_motions():
        for h in sorted(book.seats):
            if not _rule_house(sim, h):
                continue
            a = _find_agent(sim, h)
            for good in sorted({g for g in (_input_good(b) for b in _npc_buildings(a)) if g}):
                from c1600.systems import trigo as _trigo
                base = _trigo.usual_price(sim, good, BASE_PRICES.get(good, 0.0))   # wheat: its landed price (E80)
                tried = any(m["by"] == h and m["kind"] == "TASA" and m["args"]["good"] == good and turn - m["filed"] < int(_c._cfg("CABILDO_TERM"))
                            for m in book.motions.values())
                if base and not tried and good not in book.tasas and _market_price(sim, good) > base * _c._cfg("CABILDO_RULE_TASA_TRIGGER"):
                    ok, _m = apply(sim, h, "TASA {} {:.2f}".format(good, base * _c._cfg("CABILDO_RULE_TASA_AT")), turn)
                    n += 1 if ok else 0
                    break
            if book.open_motions():
                break                                     # one rule motion at a time
    pet = getattr(sim, "petitions", None)
    rate = float(sim.governor.tax_rate)
    if not book.open_motions() and pet is not None and rate >= float(_c._cfg("CABILDO_RULE_TAX_TRIGGER")):
        for h in sorted(book.seats, key=lambda x: (-_honra(sim, x), x)):       # the most honoured councillor speaks for the city
            if not _rule_house(sim, h) or _want(sim, h)[0] == "favor":
                continue
            asked = any(m["kind"] == "RESOLVE" and turn - m["filed"] < int(_c._cfg("CABILDO_TERM")) for m in book.motions.values())
            if not asked:
                ok, _m = apply(sim, h, "RESOLVE TAX {:g}%".format((rate - config.GOV_ORDER_TAX_STEP) * 100), turn)
                n += 1 if ok else 0
            break
    if not any(_rule_house(sim, m["by"]) for m in book.open_motions()):
        # Last, when the rule councillors have nothing else before the council (a request to the Governor comes
        # first). A cast councillor's open motion does not stay it: he could keep one open every turn.
        # The abasto: a staple of the poor's table sold dear is the council's own business, whoever's trade it is.
        # Until 2026-12-13 a councillor moved a tasa only on his own input, so nobody moved one on bread: in the
        # live game of 2026-12-08 the one baker held it at its ceiling for twenty turns (RUN_REVIEW_2026-12-08.md).
        # It is a brake, not the city's usual price: moved only when a staple sells at CABILDO_ABASTO_TRIGGER times
        # its usual price, and it caps it at CABILDO_ABASTO_AT times that price. The dearest such staple, moved by
        # the most honoured councillor who does not make it. The council keeps its own cap and no other: a tasa in
        # force above its cap is no brake (a baker could move one at the ceiling) and counts as none; one under it
        # is left to whoever moved it. Its own cap, about to lapse and still binding (the plaza quoted the cap or
        # near it in the last term), is moved again in time to be in force when the old one ends.
        brake = lambda g: round(BASE_PRICES[g] * _c._cfg("CABILDO_ABASTO_AT"), 2)
        # Its own: a cap at its price or a shade under it (a baker who moves one a cent lower has not made it his).
        own = lambda g: g in book.tasas and brake(g) * _c._cfg("CABILDO_ABASTO_BINDS") <= book.tasas[g] <= brake(g) + 0.005
        ending = lambda g: book._tasa_until.get(g, turn) - turn <= int(_c._cfg("CABILDO_MOTION_TTL")) + 1
        gouged = lambda g: (ending(g) and _peak_price(sim, g) >= book.tasas[g] * _c._cfg("CABILDO_ABASTO_BINDS") if own(g)
                            else (g not in book.tasas or book.tasas[g] > brake(g))
                            and _market_price(sim, g) > BASE_PRICES[g] * _c._cfg("CABILDO_ABASTO_TRIGGER"))
        dear = sorted(((_market_price(sim, g) / BASE_PRICES[g], g) for g in _c._cfg("CABILDO_ABASTO_GOODS")
                       if BASE_PRICES.get(g) and gouged(g)), reverse=True)
        for _ratio, good in dear[:1]:
            cap = book.tasas[good] if own(good) else brake(good)      # a cap in force is never raised: renewed as held
            # Tried this term: a rule house's own motion that was put to the council. A cast councillor's does not
            # stay the council, nor does one that fell with its mover's seat at an election.
            tried = any(m["kind"] == "TASA" and m["args"]["good"] == good and _rule_house(sim, m["by"]) and m["status"] != "lapsed"
                        and turn - m["filed"] < int(_c._cfg("CABILDO_TERM")) for m in book.motions.values())
            for h in sorted(book.seats, key=lambda x: (-_honra(sim, x), x)):
                if tried or not _rule_house(sim, h) or _sells(_find_agent(sim, h), good):
                    continue
                ok, _m = apply(sim, h, "TASA {} {:.2f}".format(good, cap), turn)
                n += 1 if ok else 0
                break
    book.tally(turn)
    return n


def abasto_turn(sim: Any, turn: int, turn_log: dict) -> int:
    """Each turn, before the market: the abasto's contracts end, its auctions close and are cried (abasto.py),
    and the rule-driven makers of a cried staple bid, through the same verb and gates, once an auction: the
    good's recent price less ABASTO_RULE_UNDERCUT (for a staple with a dry season's price, so that the year's
    mean of the two comes to that; E60), not under the floor. A rule maker bids only if it already
    sells the town the duty, and none bids while that price is over the ceiling."""
    from c1600.systems import abasto
    from c1600.houses.casa import Casa
    book = abasto.book(sim)
    sim.market.abasto = book
    book.step(sim, turn, turn_log.setdefault("events", []))
    n = 0
    for good, a in sorted(book.auctions.items()):
        recent = float(sim.market.recent_avg_price(good, int(config.ABASTO_CRY_TURNS) * 2) or BASE_PRICES[good])
        # The bid is the rains price; with a dry season's price too (E60) the year's mean comes to the plaza's less
        # the undercut
        bid = recent * (1.0 - float(config.ABASTO_RULE_UNDERCUT)) / abasto.year_mult(good)
        if bid > a["ceiling"]:                       # the plaza pays more than the postura: no rule house binds itself
            continue
        price = round(max(a["floor"], bid), 2)
        owed = abasto.duty(sim, good)
        for h in sorted(sim.agents, key=lambda x: x.name):
            if not isinstance(h, Casa) or h.bankrupt or not _rule_house(sim, h.name) or h.name in a["bids"]:
                continue
            if not _npc_buildings(h) or not _makes(h, good) or book.barred_for(good, h.name, turn) is not None:
                continue
            if book.supplied_by(good, h.name) < owed:   # it does not sell the town the duty now: it would be fined
                continue
            ok, _m = apply(sim, h.name, "BID {} {:.2f}".format(good, price), turn)
            n += int(bool(ok))
    return n


def _rule_aye(sim: Any, voter: str, m: dict, turn: int) -> bool:
    a, args = _find_agent(sim, voter), m["args"]
    if m["kind"] == "TASA":
        if _sells(a, args["good"]):
            return False
        if _uses(a, args["good"]) or _abasto(sim, args["good"], float(args["amount"])):
            return True
    elif m["kind"] == "BREAK":
        g = getattr(sim, "gremios", None)
        if g is not None and args["good"] in g.gremios and voter in g.gremios[args["good"]].members:
            return False
        if _uses(a, args["good"]):
            return True
    elif m["kind"] == "RESOLVE":
        ask = args["ask"]
        _subject, want, cur, _text = _matter(sim, ask)
        if ask["verb"] == "TAX" and want is not None:
            if _want(sim, voter)[0] == "favor" and want < cur:
                return False                              # a head who courts the Governor does not vote to cut his purse
            return want < cur                             # every house pays the alcabala on what it sells
        if ask["verb"] == "TARIFF":
            if _makes(a, ask["good"]):
                return want > cur                         # a duty on what comes by sea shelters the one who makes it here
            if _uses(a, ask["good"]):
                return want < cur
    else:
        h = _find_agent(sim, args["house"])
        mine, _b = _main_good(a)
        if h is not None and mine and _makes(h, mine):
            return False                                  # a rival in its own trade
    return _score(sim, voter, m["by"], turn) + _honra(sim, m["by"]) > 0      # no stake: the record with the mover, and his name


def _rule_veto(sim: Any, m: dict, turn: int) -> bool:
    """A rule Governor vetoes what would hurt a house that has courted him."""
    from c1600.systems import politics as _p
    pol = getattr(sim, "politics", None)
    if pol is None:
        return False
    return any(pol.favour(h, turn) >= _p._cfg("GOV_RULE_FAVOUR_GRANT") for h in _hurt_by(sim, m))


def _hurt_by(sim: Any, m: dict) -> List[str]:
    """Houses a motion would hurt: makers under a tasa, members of a broken guild, rivals of a nominated house."""
    args = m["args"]
    if m["kind"] == "TASA":
        return sorted(x.name for x in _makers(sim, args["good"]))
    if m["kind"] == "BREAK":
        g = getattr(sim, "gremios", None)
        return sorted(g.gremios[args["good"]].members) if g is not None and args["good"] in g.gremios else []
    if m["kind"] == "RESOLVE":
        ask = args["ask"]
        if ask["verb"] == "TARIFF" and ask["rate"] < float(sim.directives.trade_policy.import_tariff(ask["good"])):
            return sorted(x.name for x in _makers(sim, ask["good"]))
        return []
    h = _find_agent(sim, args["house"])
    mine, _b = _main_good(h) if h is not None else (None, None)
    return sorted(x.name for x in _makers(sim, mine) if x.name != args["house"]) if mine else []


def _may_vote_for(book: Any, name: str) -> List[str]:
    """The candidates a house's VOTE is taken for: every one who stands but the one its ballot already names (a vote
    for another moves the ballot). The order's check and the list of orders open both read this."""
    return [c for c in book.candidates if c != book.ballots.get(name)]


def _cabildo_open(sim: Any, name: str, agent: Any, out: dict, add) -> None:
    book = getattr(sim, "cabildo", None)
    if book is None:
        return
    turn = getattr(sim, "turn", 0)
    uses = sorted(_trade(agent)[1])
    if name in book.candidates or book.stands_lasting(name):
        add("WITHDRAW", '{"verb":"WITHDRAW"}', "ends your candidacy for the Cabildo, for this election and those to come")
    elif book.holds(book.next_election(turn + 1)):
        dear = ["{} (plaza {:.1f}, usual {:.1f})".format(g, _market_price(sim, g), BASE_PRICES[g]) for g in uses if BASE_PRICES.get(g)]
        add("STAND", '{"verb":"STAND"}', "for the Cabildo, election turn {}; it lasts until you WITHDRAW".format(book.next_election(turn + 1)) + (
            "; your head wants an office: no seat without standing" if _want(sim, name)[0] == "oficio" else "") + (
            "" if name in book.seats else "; a seat may move a price cap{}".format(" on what you buy: " + ", ".join(dear[:2]) if dear else "")))
    others = _may_vote_for(book, name)        # the candidates a VOTE would not be refused for: not the one it voted for
    if others:
        out["houses"] = sorted(set(out["houses"]) | set(book.candidates))
        # The example is not a choice made for the house (the audit of 2026-12-21: a model copies it; standing
        # houses voted for the first candidate named). A house that stands is shown its own name.
        mine = name in others
        add("VOTE", '{{"verb":"VOTE","house":"{}"}}'.format(name if mine else "<a candidate>"),
            ("one vote; you stand, and a vote for yourself counts; " if mine else "one vote; ")
            + ("you voted for {}, a new vote moves it; ".format(book.ballots[name]) if name in book.ballots else "")
            # every one it may still vote for: a house votes on its ties, not on Honra (QA 2026-12-21, F2); the one it
            # voted for is left out, since the order would be refused ("ya votó por ...": Daniel's play, 2026-12)
            + "candidates: {}".format(", ".join(others)))
    if name not in book.seats:
        return
    for m in book.open_motions():
        if name not in m["votes"]:
            add("AYE", '{{"verb":"AYE","n":{}}}'.format(m["id"]), "motion #{} by {}: {}".format(m["id"], m["by"], m["text"]))
            add("NAY", '{{"verb":"NAY","n":{}}}'.format(m["id"]))
    if any(m["by"] == name for m in book.open_motions()):
        return
    from c1600.systems import cabildo as _c
    goods = [g for g in uses if BASE_PRICES.get(g)] + sorted(set(out["goods"]) - set(uses))    # what it buys first
    if goods:
        g = goods[0]
        lo, hi = _price_bounds(g)
        out["goods"] = sorted(set(out["goods"]) | {g})
        add("TASA", '{{"verb":"TASA","good":"{}","amount":{:.1f}}}'.format(g, min(hi, max(lo, BASE_PRICES[g] * _c._cfg("CABILDO_RULE_TASA_AT")))),
            "moves a price cap for {} turns on a good you buy or sell ({} sells at {:.1f} in the plaza; a cap between {:.1f} and {:.1f})".format(
                _c._cfg("CABILDO_TASA_TURNS"), g, _market_price(sim, g), lo, hi))
    gg = sorted(getattr(getattr(sim, "gremios", None), "gremios", {}) or {})
    if gg:
        out["goods"] = sorted(set(out["goods"]) | set(gg))
        add("BREAK", '{{"verb":"BREAK","good":"{}"}}'.format(gg[0]), "moves to break a guild: " + ", ".join(gg))
    add("NOMINATE", '{"verb":"NOMINATE","house":"<house>"}', "moves that a house be given a trade licence")
    pet = getattr(sim, "petitions", None)
    if pet is not None and CABILDO not in pet.open and not any(m["kind"] == "RESOLVE" and m["status"] in ("open", "passed") for m in book.motions.values()):
        rate = float(sim.governor.tax_rate)
        out["lines"] = list(_SPEND_ATTR)
        add("RESOLVE", '{{"verb":"RESOLVE","petition":{{"verb":"TAX","rate":{:g}}}}}'.format(max(config.GOV_ORDER_TAX_MIN, rate - config.GOV_ORDER_TAX_STEP) * 100),
            "moves that the CITY ask the Governor for an order (alcabala, now {:.0%}; a tariff; a line of spending); carried, it is heard before any house's petition".format(rate))


# ---------------------------------------------------------------------------
# Contraband and denunciation (politics.py; docs/core/POLITICS_DESIGN.md, P4)
# ---------------------------------------------------------------------------

def _crown_fine(sim: Any, agent: Any, amount: float, turn: int) -> float:
    """A fine to the treasury from cash; what the cash cannot pay is owed to the Crown. Returns what was paid."""
    from c1600.systems import politics as _p
    book = sim.politics
    paid = round(min(amount, max(0.0, float(agent.gold))), 2)
    agent.gold -= paid
    sim.governor.treasury += paid
    loan = book.lend(turn, _p.CROWN, agent.name, amount, 0.0, turn, "fine")
    book.pay(loan, paid, turn, how="fine")
    agent._active_loans = book.view(agent.name)
    return paid


def _roll(sim: Any, *parts: Any) -> float:
    """A die of its own, from the seed and the facts: never the simulation's random stream."""
    import hashlib
    h = hashlib.sha256("|".join(str(x) for x in (getattr(sim, "seed", 0),) + parts).encode("utf-8")).hexdigest()
    return int(h[:12], 16) / float(16 ** 12)


def _convict(sim: Any, agent: Any, records: List[dict], turn: int, by: str = "") -> None:
    """Contraband found: what is left of those goods is taken for the Crown and a fine laid on their cost."""
    from c1600.systems import politics as _p
    book = sim.politics
    goods: Dict[str, float] = {}
    for r in records:
        have = float(agent.inventory.get(r["good"], 0.0) or 0.0)
        q = min(have, r["qty"])
        if q > 0:
            agent.inventory[r["good"]] = have - q
            goods[r["good"]] = goods.get(r["good"], 0.0) + q
        r["status"] = "found"
    if goods:
        book.impound(turn, agent.name, goods, 0.0, "contrabando")
    _crown_fine(sim, agent, round(sum(r["cost"] for r in records) * _p._cfg("SMUGGLE_FINE_MULT"), 2), turn)
    book._ev(turn, "convicted", house=agent.name, by=by, landings=len(records))
    book.convicted(turn, agent.name)                  # a cause for one revocation (E83)


def _smuggle(sim: Any, agent: Any, name: str, act: dict, turn: int, label) -> Tuple[bool, str]:
    from c1600.sim import ledger
    from c1600.systems import politics as _p
    book = _sim_politics(sim)
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay libro de la Corona en esta partida"
    good, qty = act["good"], int(act["n"])
    fob = config.FOB_PRICES.get(good)
    allowed = getattr(sim, "goods_allowed", None)
    mine = {g for b in _npc_buildings(agent) for g in (_output_good(b), _input_good(b)) if g} | \
           {g for g, q in (agent.inventory or {}).items() if q}
    if fob is None or (allowed is not None and good not in allowed) or good not in mine:
        act["_gate"] = "standing"
        return False, "{} no llega por mar o no es de su trato".format(label(good))
    if not 1 <= qty <= int(_p._cfg("SMUGGLE_MAX_QTY")):
        act["_gate"] = "rate"
        return False, "de 1 a {} piezas por desembarco".format(_p._cfg("SMUGGLE_MAX_QTY"))
    if any(r["house"] == name and r["turn"] == turn for r in book.contraband):
        act["_gate"] = "rate"
        return False, "ya desembarcó esta vuelta"
    cost = round(qty * fob * _p._cfg("SMUGGLE_PRICE_MULT"), 2)
    if cost > max(0.0, float(agent.gold)) * _p._cfg("SMUGGLE_MAX_SHARE"):
        act["_gate"] = "means"
        return False, "{:.0f} pesos pasan de {:.0%} de su caja".format(cost, _p._cfg("SMUGGLE_MAX_SHARE"))
    legal = round(qty * fob * config.IMPORT_MARKUP_FACTOR * (1.0 + sim.directives.trade_policy.import_tariff(good)), 2)
    if _DRY:
        return True, "desembarcaría {} {} sin registro por {:.0f} (por la aduana costaría {:.0f})".format(qty, label(good), cost, legal)
    agent.gold -= cost
    ledger.outside(ledger.EXTERIOR, -cost, "contrabando")
    agent.inventory[good] = float(agent.inventory.get(good, 0.0) or 0.0) + qty
    r = book.land(turn, name, good, qty, cost)
    chance = _p._cfg("SMUGGLE_DETECT") / (1.0 + book.favour(name, turn) / _p._cfg("SMUGGLE_SHIELD"))
    if _roll(sim, "smuggle", turn, name, good, r["id"]) < chance:
        book._ev(turn, "caught", house=name, good=good, qty=qty)
        _convict(sim, agent, [r], turn)
        return True, "desembarca {} {} sin registro y los oficiales lo sorprenden: decomiso y multa".format(qty, label(good))
    return True, "desembarca {} {} sin registro por {:.0f} pesos (por la aduana: {:.0f})".format(qty, label(good), cost, legal)


# ---------------------------------------------------------------------------
# Public works: BID (muralla.py; the remate)
# ---------------------------------------------------------------------------

def _bid(sim: Any, agent: Any, name: str, act: dict, turn: int) -> Tuple[bool, str]:
    """BID <obra> <price> through the gates (muralla.Muralla.bid, or abasto.AbastoBook.bid for a staple):
    standing, legality, means, rate."""
    from c1600.systems import abasto, censos
    if act["obra"] in abasto.table(sim):
        return abasto.book(sim).bid(sim, agent, name, act, turn, _DRY, _makes(agent, act["obra"]))
    if censos.word(act["obra"]):
        cb = censos.book(sim) if censos.on(sim) else None
        if cb is None:
            act["_gate"] = "legality"
            return False, "no hay censos en esta partida"
        return cb.bid(sim, agent, name, act, turn, _DRY)
    m = getattr(sim, "muralla", None)
    if m is None or not config.MURALLA_ENABLED:
        act["_gate"] = "legality"
        return False, "no hay obras públicas en remate en esta partida"
    return m.bid(sim, agent, name, act, turn, _DRY)


# ---------------------------------------------------------------------------
# A new business by licence: FOUND (ruling E38; docs/archive/ECONOMY_REVIEW_2026-12-09.md §8; docs/core/ECONOMY_JOURNAL.md)
# ---------------------------------------------------------------------------

def _found_what(sim: Any, place: str) -> Optional[Tuple[str, Any, str]]:
    """(kind, chain, the good it makes) for a building's own name, or None: no such trade, or not of this era."""
    from c1600.sim.resources import COMMODITY_CHAINS, in_era, producer_era
    stage, chain_name = _PLACE_CHAIN.get(place, (None, None))
    chain = COMMODITY_CHAINS.get(chain_name) if chain_name else None
    if chain is None or stage not in _OUTPUT_ATTR:
        return None
    good = getattr(chain, _OUTPUT_ATTR[stage], None)
    allowed = getattr(sim, "goods_allowed", None)
    if not good or (allowed is not None and good not in allowed):
        return None
    if not in_era(producer_era(good), getattr(sim, "era", None)):   # sold here but not yet made here: tools and
        return None                                   # ingots before 1650 (the player's gate already held it; E82, QA)
    from c1600.systems import agua as _agua
    if not _agua.good_on(good):                       # water while WATER_ON is off: no cistern (QA 2026-12-17, F3)
        return None
    if _wheat_farm(place):                            # no farm grows wheat: it comes by sea (E80, S4)
        return None
    return stage, chain, good


def _wheat_farm(place: str) -> bool:
    """True for a farm of what no farm here grows while wheat comes by sea (trigo.grown_here: the labranza)."""
    from c1600.sim.resources import COMMODITY_CHAINS
    from c1600.systems import trigo as _trigo
    stage, chain_name = _PLACE_CHAIN.get(place, (None, None))
    chain = COMMODITY_CHAINS.get(chain_name) if chain_name else None
    return stage == "farm" and chain is not None and not _trigo.grown_here(chain.raw)


def licence_fee(kind: str, material: str) -> float:
    """What the licence for a new building costs: LICENCE_FEE_MULT x its work at base prices (ruling E38:
    "the same as building the business"), the figure a player's new building is charged for its work."""
    from c1600.systems import obras
    return round(float(config.LICENCE_FEE_MULT) * obras.cost(obras.plan(kind, material, "new")), 2)


def _found(sim: Any, agent: Any, name: str, act: dict, turn: int, granted: bool = False) -> Tuple[bool, str]:
    """FOUND <building> [material], through the gates: legality (licences are on; the trade is of this era;
    the Governor's favour), standing (a house that runs buildings), rate (FOUND_MAX_OPEN new buildings under
    way), means (the licence and the work's first turn). The licence is paid at once to the Real Caja (the
    Governor's treasury: the money stays in the city) and is not returned if the work is abandoned. The
    building is a work (obras.py): it serves when its materials are bought and its turns are done."""
    from c1600.systems import agua as _agua, obras, politics as _p
    book, pol = getattr(sim, "obras", None), _sim_politics(sim)
    if not config.LICENCES_ON or book is None or pol is None:
        act["_gate"] = "legality"
        return False, "no se conceden licencias de negocio nuevo en esta partida"
    what = _found_what(sim, act["place"])
    if what is None:
        act["_gate"] = "legality"
        if _wheat_farm(act["place"]):                       # wheat comes by sea (E80, S4)
            from c1600.systems import trigo as _trigo
            return False, _trigo.NOT_GROWN_MSG
        return False, "no hay tal negocio en esta época: {}".format(act["place"])
    kind, chain, good = what
    if good == _agua.GOOD and any(_agua.is_cistern(b) for b in list(getattr(agent, "buildings", []) or [])
                                  + [w.get("_building") for w in book.pending_new(agent)]):
        act["_gate"] = "rate"                         # one cistern a house: it holds one stock (QA round 2, F14)
        return False, "ya tiene un aljibe: uno por casa; agrándelo vendiendo el agua cara"
    if not isinstance(getattr(agent, "licenses", None), set) or not hasattr(agent, "add_building") \
            or not (_npc_buildings(agent) or (not agent.buildings and pol is not None and pol.crown_emptied(name))):
        act["_gate"] = "standing"                     # a house the Crown emptied may found again (E83; Daniel, 2026-12-22)
        return False, "solo una casa con obrajes o tierras propias funda un negocio"
    if len(book.pending_new(agent)) >= int(config.FOUND_MAX_OPEN):
        act["_gate"] = "rate"
        return False, "ya levanta un negocio nuevo: uno a la vez"
    ask = not granted and _model_licences(sim)        # a model Governor decides: the request waits for him (E83)
    if ask and pol.open_request(name) is not None:
        act["_gate"] = "rate"
        return False, "ya pide una licencia al Gobernador: espere su respuesta"
    need_f, has_f = float(_p._cfg("GOV_RULE_FAVOUR_LICENCE")), pol.favour(name, turn)
    if not ask and not granted and has_f < need_f:
        act["_gate"] = "legality"
        return False, "el Gobernador no da licencia a quien no tiene en su gracia: su favor es {:.0f} y pide {:.0f} (regalos: GIFT)".format(has_f, need_f)
    mat = _agua.material(good, act.get("material"))          # a cistern in stone (E50)
    p = obras.plan(kind, mat, "new")
    fee = licence_fee(kind, mat)
    price = lambda g: _market_price(sim, g)
    total, first = obras.cost(p, price), obras.first_turn_cost(p, price)
    if float(agent.gold) < fee + first:
        act["_gate"] = "means"
        return False, "la licencia cuesta {:.0f} pesos y la primera vuelta de obra {:.0f}: la caja tiene {:.0f}".format(fee, first, float(agent.gold))
    act["material"], act["fee"], act["cost"] = mat, fee, round(total, 1)
    pn = act["place"]
    if ask:
        art = ("una " if PLACE_ES[(kind, chain.name)][1] else "un ") + pn
        if not _DRY:
            pol.request(turn, name, {"place": pn, "material": act.get("material")}, fee, "fundar " + art)
        return True, "pide al Gobernador licencia para fundar {} ({:.0f} pesos si la da); si no responde en {} vueltas, decide la regla (favor {:.0f}; el suyo {:.0f})".format(
            art, fee, int(config.LICENCE_REQUEST_TURNS), need_f, has_f)
    if not _DRY:
        from c1600.buildings.farm import Farm
        from c1600.buildings.mill import Mill
        from c1600.buildings.workshop import Workshop
        if kind == "farm":
            from c1600.buildings.aljibe import make_farm
            new = make_farm(chain, sim.rng.randint(config.FARMER_LAND_MIN, config.FARMER_LAND_MAX), rng=sim.rng)
        else:
            new = (Mill if kind == "mill" else Workshop)(chain=chain)
        new.licence = {"turn": int(turn), "fee": fee, "house": name}     # the building's own licence (E38)
        agent.gold -= fee
        sim.governor.treasury += fee                  # to the Real Caja: the money stays in the city, no outside flow
        agent.licenses.add("farm" if kind == "farm" else "industry")
        if hasattr(agent, "_agent_type_from_licenses"):      # the alcabala tier follows the licences: a hacendado who opens
            agent.agent_type = agent._agent_type_from_licenses()   # a workshop is no longer exempt (QA 2026-12-10, finding 5)
        pol.grant(turn, name, "negocio: " + pn, why="licencia de {:.0f} pesos".format(fee))
        book.open(agent, new, "new", mat, turn)
    return True, "funda {} de {}: licencia de {:.0f} pesos a la Real Caja, y la obra unos {:.0f} a precios de hoy en {} vuelta{}".format(
        ("una " if PLACE_ES[(kind, chain.name)][1] else "un ") + pn, obras.MATERIAL_ES[mat], fee, total, p["turns"], "" if p["turns"] == 1 else "s")


def _found_open(sim: Any, name: str, agent: Any, blds: List[Any], out: dict, add) -> None:
    """The FOUND order, offered to a house that could pass its gates now: the trades of the house's own chains it
    does not yet run and the dearest goods in the city against their base price, FOUND_OFFER_MAX in all. A house
    with the cash and not the favour is told in one line what the Governor asks."""
    from c1600.systems import obras, politics as _p
    book, pol = getattr(sim, "obras", None), _sim_politics(sim)
    if not config.LICENCES_ON or book is None or pol is None or not isinstance(getattr(agent, "licenses", None), set) \
            or len(book.pending_new(agent)) >= int(config.FOUND_MAX_OPEN):
        return
    from c1600.systems import agua as _agua
    turn = int(getattr(sim, "turn", 0) or 0)
    asked = pol.open_request(name)
    if asked is not None:                             # one line in place of the FOUND lines (E83)
        out["help"].append("  Your licence request for the {} is before the Governor; unanswered, the rule decides at turn {}.".format(
            asked["what"].get("place", "?"), asked["decide_by"]))
        return
    price = lambda g: _market_price(sim, g)
    gold = float(agent.gold)
    keep = obras.running_cost(agent) * int(config.RULE_WORKS_CASH_TURNS)
    have = {(obras.kind_of(b), getattr(getattr(b, "chain", None), "name", None)) for b in blds}
    mine = {c for _k, c in have}
    cands = []
    for place in sorted(_PLACE_CHAIN):
        kind, chain_name = _PLACE_CHAIN[place]
        what = _found_what(sim, place)
        if what is None or (kind, chain_name) in have:
            continue
        mat = _agua.material(what[2])                      # what FOUND will charge: a cistern in stone (E50)
        p = obras.plan(kind, mat, "new")
        if gold < licence_fee(kind, mat) + obras.cost(p, price) + keep:
            continue
        base = float(BASE_PRICES.get(what[2], 0.0) or 0.0)
        dear = price(what[2]) / base if base > 0 else 0.0
        cands.append((chain_name not in mine, -dear, place, kind, p, what[2], dear, mat))
    if not cands:
        return
    need_f, has_f = float(_p._cfg("GOV_RULE_FAVOUR_LICENCE")), pol.favour(name, turn)
    if has_f < need_f and not _model_licences(sim):
        out["help"].append("  FOUND (a new business) needs the Governor's favour: yours {:.0f}, he asks {:.0f} (GIFT).".format(has_f, need_f))
        return
    for _own, _d, place, kind, p, good, dear, mat in sorted(cands)[:int(config.FOUND_OFFER_MAX)]:
        add("FOUND", '{{"verb":"FOUND","where":"{}"}}'.format(place),
            "new {}, makes {} ({:.1f}x base): licence {:.0f} + work ~{:.0f}/{}t".format(
                kind, good.replace("_", " "), dear, licence_fee(kind, mat), obras.cost(p, price), p["turns"]))
        out["where"] = sorted(set(out["where"]) | {place})


def rule_house_founds(sim: Any, turn: int) -> int:
    """Rule-driven houses found a new business through the same gates as agents (ruling A3; config.RULE_FOUND_ON).
    The dearest good that has stayed dear (RULE_FOUND_PRICE_MULT x base on average over RULE_FOUND_TURNS turns) and
    whose works nobody has founded in RULE_FOUND_COOLDOWN turns; the richest house that does not run those works and
    can carry the licence, the work at today's prices, the gift the Governor's favour still asks and
    RULE_WORKS_CASH_TURNS turns of its running costs. It gives (GIFT) and founds (FOUND). One founding a turn."""
    from c1600.systems import obras, politics as _p
    from c1600.houses.casa import Casa
    book, pol, market = getattr(sim, "obras", None), _sim_politics(sim), getattr(sim, "market", None)
    if book is None or pol is None or market is None:
        return 0
    n_t = int(config.RULE_FOUND_TURNS)
    recent = {g["what"] for g in pol.grants if not g["revoked"] and turn - g["turn"] < int(config.RULE_FOUND_COOLDOWN)} \
        | {"negocio: " + str(r["what"].get("place")) for r in pol.open_requests()}      # asked of a model Governor (E83)
    rising = {(w["target"], w["chain"]) for w in book.works if w["kind"] == "new"}     # being built: prices cannot see them yet
    dear = []
    for place in sorted(_PLACE_CHAIN):
        what = _found_what(sim, place)
        hist = (market.price_history.get(what[2]) or [])[-n_t:] if what else []
        base = float(BASE_PRICES.get(what[2], 0.0) or 0.0) if what else 0.0
        if len(hist) < n_t or base <= 0 or "negocio: " + place in recent or (what[0], what[1].name) in rising:
            continue
        ratio = sum(hist) / len(hist) / base
        if ratio >= float(config.RULE_FOUND_PRICE_MULT):
            dear.append((-ratio, place, what[0], what[1].name, what[2]))
    from c1600.systems import agua as _agua
    price = lambda g: _market_price(sim, g)
    need_f = float(_p._cfg("GOV_RULE_FAVOUR_LICENCE"))
    for _r, place, kind, chain_name, good in sorted(dear):
        mat = _agua.material(good)                          # what FOUND will charge: a cistern in stone (E50)
        cost = licence_fee(kind, mat) + obras.cost(obras.plan(kind, mat, "new"), price)
        best = None
        for a in getattr(sim, "agents", None) or []:
            if not isinstance(a, Casa) or getattr(a, "bankrupt", False) or a.name in PERSISTENT_HOUSES \
                    or pol.open_request(a.name) is not None \
                    or not (a.buildings or (pol is not None and pol.crown_emptied(a.name))) or any(getattr(b, "is_player_owned", False) for b in a.buildings) \
                    or getattr(a, "open_works", None) or book.pending_new(a) \
                    or any((obras.kind_of(b), getattr(getattr(b, "chain", None), "name", None)) == (kind, chain_name) for b in a.buildings):
                continue
            gift = max(0.0, need_f - pol.favour(a.name, turn))
            gift = gift + float(config.RULE_FOUND_GIFT_MARGIN) if gift > 0 else 0.0
            if gift > float(a.gold) * float(_p._cfg("GIFT_MAX_SHARE")) \
                    or float(a.gold) < cost + gift + obras.running_cost(a) * int(config.RULE_WORKS_CASH_TURNS):
                continue
            if best is None or float(a.gold) > float(best[0].gold):
                best = (a, gift)
        if best is None:
            continue
        a, gift = best
        if gift > 0 and not apply(sim, a.name, "GIFT {} {:.0f}".format(GOVERNOR, gift), turn)[0]:
            continue
        ok, _m = apply(sim, a.name, "FOUND {}".format(place), turn)
        if ok:
            return 1
    return 0


# Censos: the convent lends against a building (censos.py; docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §5; rulings E41, E52)
# ---------------------------------------------------------------------------

def _censo(sim: Any, agent: Any, name: str, buildings: List[Any], act: dict, turn: int) -> Tuple[bool, str]:
    """CENSO <building> <pesos> | REDIMIR <building>, through the gates (censos.CensoBook.take, redeem): legality
    (censos are on), standing (a house that runs its own buildings; owns that building; for REDIMIR, it is pledged),
    rate (no new censo while interest is unpaid), means (the building's appraisal, the convent's fund, the cash)."""
    from c1600.systems import censos, obras
    cb = censos.book(sim) if censos.on(sim) else None
    if cb is None:
        act["_gate"] = "legality"
        return False, "no hay censos en esta partida"
    if not isinstance(getattr(agent, "licenses", None), set) or not hasattr(agent, "add_building"):
        act["_gate"] = "standing"
        return False, "sólo una casa con edificios propios toma o redime un censo"
    kind = act["where"]
    mine = _of_place([b for b in buildings if obras.kind_of(b) == kind], act)
    if not mine:
        act["_gate"] = "standing"
        return False, "la casa no tiene {}".format(act.get("place") or obras.KIND_ES.get(kind, kind))
    if act["verb"] == "REDIMIR":
        c = next((cb.on_building(b) for b in mine if cb.on_building(b) is not None), None)
        if c is None:
            act["_gate"] = "standing"
            return False, "su {} no está dada en censo".format(obras.place_of(mine[0]))
        return cb.redeem(sim, agent, name, c, act, turn, _DRY)
    free = [b for b in mine if cb.on_building(b) is None and censos.unfit(b) is None]
    b = max(free, key=censos.appraisal) if free else mine[0]
    return cb.take(sim, agent, name, b, act, turn, _DRY)


# The Fiel Ejecutor: OVERCHARGE, INSPECT, BRIBE (fiel.py; rulings E54-E57)
# ---------------------------------------------------------------------------

def _fiel(sim: Any, agent: Any, name: str, act: dict, turn: int, label) -> Tuple[bool, str]:
    """OVERCHARGE <good> | INSPECT <house> | BRIBE <pesos>, through the gates: legality (the office is on); standing
    (OVERCHARGE: the house sells that good and it has a cap for it; INSPECT: it is the officer of the next turn, and
    names another live house; BRIBE: it has an acta open and its officer lives); rate (one INSPECT a turn, one BRIBE an
    acta); means (BRIBE: no more than its cash). An order given now is for the next turn's market."""
    from c1600.systems import fiel
    fb = fiel.book(sim) if fiel.on(sim) else None
    if fb is None:
        act["_gate"] = "legality"
        return False, "no hay fiel ejecutor en esta partida"
    v = act["verb"]
    if v == "OVERCHARGE":
        good = act["good"]
        if not any(_output_good(b) == good for b in _npc_buildings(agent)):
            act["_gate"] = "standing"
            return False, "la casa no vende {}".format(label(good))
        cap = fiel.cap_of(sim, name, good, int(turn) + 1)   # the cap of the turn the order is for (a season's price, E60)
        if cap is None:
            act["_gate"] = "standing"
            return False, "{} no tiene tasa ni es su abasto: no hay tope que pasar".format(label(good))
        until = int(turn) + int(config.FIEL_OVERCHARGE_TURNS)
        if not _DRY:
            fb.ask_over(name, good, until)
        return True, "vende {} sobre su tope de {:.2f} hasta la vuelta {}; si el fiel ejecutor lo halla, multa de {:g} veces lo cobrado de más".format(
            label(good), cap, until, float(config.FIEL_FINE_MULT))
    if v == "INSPECT":
        nxt = int(turn) + 1
        if fiel.officer(sim, nxt) != name:
            act["_gate"] = "standing"
            return False, "el fiel ejecutor de la vuelta {} es {}".format(nxt, fiel.officer(sim, nxt) or "nadie: no hay regidores")
        house = _canon(sim, act.get("house", ""))
        if house is None or not _alive(sim, house) or house == name or house == GOVERNOR:
            act["_gate"] = "standing"
            return False, "casa desconocida o no inspeccionable: {}".format(act.get("house"))
        prior = fb.orders.get(nxt)
        if prior is not None and prior[0] == name:
            act["_gate"] = "rate"
            return False, "ya nombró a {} para la vuelta {}".format(prior[1], nxt)
        act["house"] = house
        if not _DRY:
            fb.inspect_order(nxt, name, house)
        return True, "inspeccionará las ventas de {} en la vuelta {}".format(house, nxt)
    # BRIBE
    open_ = fb.open_actas(name)
    if not open_:
        act["_gate"] = "standing"
        return False, "el fiel ejecutor no le ha levantado acta"
    a = open_[-1]
    if a.get("bribe"):
        act["_gate"] = "rate"
        return False, "ya ofreció {:.0f} pesos por el acta #{}".format(a["bribe"]["amount"], a["id"])
    if not _alive(sim, a["officer"]):
        act["_gate"] = "standing"
        return False, "el fiel ejecutor {} ya no está".format(a["officer"])
    amount = float(act["amount"])
    if amount > float(agent.gold):
        act["_gate"] = "means"
        return False, "no tiene {:.0f} pesos".format(amount)
    book = getattr(sim, "messages", None)
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay correo en esta partida"
    if _DRY:
        return True, "ofrecería {:.0f} pesos a {} por el acta #{} (multa de {:.0f})".format(amount, a["officer"], a["id"], a["fine"])
    m = book.post(turn, "OFFER", name, a["officer"], {"verb": "BRIBE", "acta": a["id"], "amount": round(amount, 2)},
                  words="Por el acta #{}: que quede entre nosotros.".format(a["id"]))
    fb.bribe_offered(a, amount, m["id"], turn)
    return True, "ofrece {:.0f} pesos a {} para que rompa el acta #{} (#{})".format(amount, a["officer"], a["id"], m["id"])


def fiel_turn(sim: Any, turn: int) -> int:
    """Rule-driven houses before the Fiel Ejecutor, through the same gates (after the market, in the credit step): a
    head who would cheat (fiel.would_cheat) overcharges a capped good it sells when the plaza went short of it this turn
    by FIEL_RULE_SHORT of what the town asked or more (OVERCHARGE), and, caught, offers the officer
    FIEL_RULE_BRIBE_SHARE of the fine, as much as its cash allows (BRIBE). Returns the orders that passed."""
    from c1600.systems import fiel
    from c1600.houses.casa import Casa
    fb = fiel.book(sim) if fiel.on(sim) else None
    if fb is None:
        return 0
    n = 0
    short = getattr(fb, "short", None) or {}
    for a in sorted(getattr(sim, "agents", None) or [], key=lambda x: x.name):
        if not isinstance(a, Casa) or not _rule_house(sim, a.name) or not fiel.would_cheat(sim, a.name):
            continue
        acta = (fb.open_actas(a.name) or [None])[-1]       # BRIBE goes to the newest acta: sized on it (QA 2026-12-18, F5)
        if acta is not None and not acta.get("bribe"):
            amount = float(int(min(float(a.gold), acta["fine"] * float(config.FIEL_RULE_BRIBE_SHARE))))
            if amount >= 1.0:
                n += int(bool(apply(sim, a.name, "BRIBE {:.0f}".format(amount), turn)[0]))
        for good in fiel.capped(sim, a.name):
            if short.get(good, 0.0) >= float(config.FIEL_RULE_SHORT) \
                    and int((fb.overcharge.get(a.name) or {}).get(good, -1)) <= int(turn) \
                    and any(_output_good(b) == good for b in _npc_buildings(a)):
                n += int(bool(apply(sim, a.name, "OVERCHARGE {}".format(good), turn)[0]))
    return n


def _censo_open(sim: Any, name: str, agent: Any, blds: List[Any], out: dict, add) -> None:
    """What the house owes the convent; REDIMIR for a censo it can pay off now; CENSO on its best unpledged building,
    up to what the convent gives on it (none while interest is unpaid)."""
    from c1600.systems import censos, obras
    cb = getattr(sim, "censos", None)
    if cb is None or not censos.on(sim) or not isinstance(getattr(agent, "licenses", None), set):
        return
    for c in censos.shown(cb, name):                 # each censo shown once: as its REDIMIR when the house can pay it off
        if float(agent.gold) >= cb.owed(c):
            add("REDIMIR", '{{"verb":"REDIMIR","where":"{}"}}'.format(c["place"]),
                "{}; {:.0f} redeems it".format(censos.censo_text(c), cb.owed(c)))
            out["where"] = sorted(set(out["where"]) | {c["place"]})
        else:
            out["help"].append("  " + censos.censo_text(c) + ".")
    out["help"].extend(censos.rest_lines(cb, name))
    if any(c["arrears"] > 0.005 for c in cb.of(name)):
        return
    free = [b for b in blds if cb.on_building(b) is None and censos.unfit(b) is None]
    if not free:
        return
    b = max(free, key=censos.appraisal)
    top = float(int(cb.most_on(b)))
    if top < float(config.CENSO_MIN):
        return
    place = obras.place_of(b)
    add("CENSO", '{{"verb":"CENSO","where":"{}","amount":{:.0f}}}'.format(place, top),
        "borrows from {} on your {}: up to {:.0f}, {:.2%} a year ({:.1f} a turn), no due date; {} turns unpaid and it is "
        "seized and sold".format("the " + censos.lender(""), place, top, float(config.CENSO_RATE) * int(config.TURNS_PER_YEAR),
                                                       top * float(config.CENSO_RATE), int(config.CENSO_ARREARS_TURNS)))
    out["where"] = sorted(set(out["where"]) | {place})


def _fiel_open(sim: Any, name: str, agent: Any, blds: List[Any], out: dict, add) -> None:
    """The Fiel Ejecutor in a house's briefing (fiel.py, E54-E57): an acta open against it, with BRIBE while none is
    offered; OVERCHARGE for a capped good it sells; INSPECT when it is the officer next turn, with the sellers of capped
    goods by what they sold this turn (FIEL_BRIEF_MAX of them)."""
    from c1600.systems import fiel
    fb = fiel.book(sim) if fiel.on(sim) else None
    if fb is None:
        return
    turn = int(getattr(sim, "turn", 0) or 0)
    mult = float(config.FIEL_FINE_MULT)
    actas = fb.open_actas(name)
    if actas:                                   # a bribe goes to the newest acta (BRIBE); the older ones counted in its line
        a = actas[-1]
        text = "acta #{} by fiel {}: fine {:.0f} due turn {}".format(a["id"], a["officer"], a["fine"], a["due"])
        if len(actas) > 1:
            text += ", +{} more ({:.0f})".format(len(actas) - 1, sum(x["fine"] for x in actas[:-1]))
        if a.get("bribe"):
            out["help"].append("  {}; you offered him {:.0f}.".format(text[0].upper() + text[1:], a["bribe"]["amount"]))
        else:
            add("BRIBE", '{{"verb":"BRIBE","amount":{:.0f}}}'.format(max(1.0, a["fine"] * float(config.FIEL_RULE_BRIBE_SHARE))), text + "; offer him pesos")
    caps, asking = [], []
    for g in sorted({_output_good(b) for b in blds if _output_good(b)}):
        cap = fiel.cap_of(sim, name, g, turn + 1)      # the cap of the turn the order is for (a season's price, E60)
        if cap is None:
            continue
        until = int((fb.overcharge.get(name) or {}).get(g, -1))
        (asking if until > turn else caps).append((g, cap, until))
    if asking:
        out["help"].append("  You ask over the cap on {}.".format(", ".join("{} until turn {}".format(g, u) for g, _c, u in asking)))
    if caps:
        add("OVERCHARGE", '{{"verb":"OVERCHARGE","good":"{}"}}'.format(caps[0][0]),
            "ask over the cap {} turns ({}); sold last, fined {:g}x if caught".format(
                int(config.FIEL_OVERCHARGE_TURNS), ", ".join("{} {:g}".format(g, round(c, 2)) for g, c, _u in caps[:int(config.FIEL_BRIEF_MAX)]), mult))
    if fiel.officer(sim, turn + 1) != name:
        return
    sold: Dict[str, float] = {}
    for t in ((getattr(sim, "log", None) or [{}])[-1].get("trades") or []):
        if t["seller"] != name and t["buyer"] != "FLOTA" and _alive(sim, t["seller"]) and fiel.cap_of(sim, t["seller"], t["resource"]) is not None:
            sold[t["seller"]] = sold.get(t["seller"], 0.0) + float(t["qty"])
    top = sorted(sold.items(), key=lambda kv: (-kv[1], kv[0]))[:max(1, int(config.FIEL_BRIEF_MAX))]
    if not top:
        return
    out["houses"] = sorted(set(out["houses"]) | {h for h, _q in top})
    add("INSPECT", '{{"verb":"INSPECT","house":"{}"}}'.format(top[0][0]),
        "Fiel Ejecutor next turn: over the cap fined {:g}x, Honra to you. Sold this turn: {}".format(
            mult, ", ".join("{} {:.0f}".format(h, q) for h, q in top)))


def _remate_open(sim: Any, name: str, agent: Any, out: dict, add) -> None:
    """BID for the remates (the convent's, and the Crown's of a revoked building: E83) this house can pay for,
    CENSO_OFFER_MAX at most."""
    from c1600.systems import censos, obras
    cb = getattr(sim, "censos", None)
    if cb is None or not censos.on(sim) or not hasattr(agent, "add_building") \
            or any(getattr(b, "is_player_owned", False) for b in getattr(agent, "buildings", None) or []):
        return
    shown = 0
    for r in cb.open_remates():
        if shown >= int(config.CENSO_OFFER_MAX):
            break
        top = cb.top_bid(r)
        mine = r["bids"].get(name)
        least = float(int(r["floor"] + 0.999)) if top is None else top[1]["price"] + float(config.CENSO_BID_STEP)
        if (top is not None and top[0] == name) or float(agent.gold) < least:
            continue
        add("BID", '{{"verb":"BID","obra":"remate-{}","price":{:.0f}}}'.format(r["id"], least),
            "{}'s remate of the {} that was {}'s ({}, {}): floor {:.0f}{}{}; highest bid wins, turn {}".format(
                censos.seller(r, ""), r["place"], r["from"], obras.MATERIAL_ES.get(r["material"], r["material"]),
                r["condition"], r["floor"], "" if top is None else ", best bid {:.0f}".format(top[1]["price"]),
                "" if mine is None else ", yours {:.0f}".format(mine["price"]), r["closes"]))
        out["obras"].append("remate-{}".format(r["id"]))
        shown += 1


def _drop_orders(b: Any) -> None:
    """A building that left its house (seized, or sold at a remate) keeps no standing order of its old owner."""
    for key in [k for k in _overrides if k[0] == id(b)]:
        _overrides.pop(key, None)


def censo_collect(sim: Any, turn: int) -> List[str]:
    """The convent's turn, in the credit step (engine._credit_step), before the debts of a broken house are settled:
    the remates due close and the unsold are cried again (censos.CensoBook.step); the convent collects its interest and
    seizes what is a year behind or whose house has failed (collect), and cries it; the rule-driven houses take and
    redeem censos (rule_house_censos) and bid at a remate no one has bid for (censo_turn). Returns the step's lines."""
    from c1600.systems import censos
    cb = censos.book(sim) if censos.on(sim) else None
    if cb is None:
        return []
    for b in cb.step(sim, turn):
        _drop_orders(b)
    for b in cb.collect(sim, turn, held=bool(getattr(sim, "slow_clock_held", False))):
        _drop_orders(b)
    rule_house_censos(sim, turn)
    censo_turn(sim, turn, close=False)
    return []


def censo_turn(sim: Any, turn: int, close: bool = True) -> int:
    """The remates (censos.py): with `close`, those due close and the unsold are cried again. Then, for each one cried
    with no bid yet, one rule-driven house bids the floor, through the same verb and gates: of those with the floor and
    RULE_WORKS_CASH_TURNS of their running costs in hand, the richest that already runs that trade, or else the richest
    that runs a building of that kind (a farm, a mill, a workshop). Returns the rule bids given."""
    from c1600.systems import censos, obras
    from c1600.houses.casa import Casa
    cb = censos.book(sim) if censos.on(sim) else None
    if cb is None:
        return 0
    for b in (cb.step(sim, turn) if close else []):
        _drop_orders(b)
    n, pol = 0, _sim_politics(sim)
    for r in cb.open_remates():
        if r["bids"]:
            continue
        trade = (r["kind"], getattr(getattr(r["building"], "chain", None), "name", None))
        price = float(int(r["floor"] + 0.999))
        best = None
        for h in sim.agents:
            if not isinstance(h, Casa):
                continue
            emptied = not h.buildings and pol is not None and pol.crown_emptied(h.name)   # E83: it may buy again
            if h.name == r["from"] or not _rule_house(sim, h.name) \
                    or not (_npc_buildings(h) or emptied) or any(getattr(x, "is_player_owned", False) for x in h.buildings):
                continue
            runs = {(obras.kind_of(x), getattr(getattr(x, "chain", None), "name", None)) for x in h.buildings}
            if r["kind"] not in {k for k, _c in runs} and not emptied:
                continue
            if float(h.gold) < price + obras.running_cost(h) * int(config.RULE_WORKS_CASH_TURNS):
                continue
            rank = (trade in runs, not emptied, float(h.gold))   # its own trade first, a house that runs the kind, the richest
            if best is None or rank > best[0]:
                best = (rank, h)
        best = best[1] if best is not None else None
        if best is not None:
            ok, _m = apply(sim, best.name, "BID remate-{} {:.0f}".format(r["id"], price), turn)
            n += int(bool(ok))
    return n


def rule_house_censos(sim: Any, turn: int) -> int:
    """Rule-driven houses, through the same gates: a house that holds what it owes and CENSO_RULE_REDEEM_KEEP more
    redeems (REDIMIR); a house under CENSO_RULE_CASH in hand, with fewer than CENSO_RULE_MAX_OPEN censos, whose cash
    grew over the last CENSO_RULE_INCOME_TURNS turns by at least the censo's interest a turn, takes one on its best
    unpledged building, as much as the convent gives (CENSO). Returns the orders that passed."""
    from c1600.systems import censos, obras
    from c1600.houses.casa import Casa
    cb = getattr(sim, "censos", None)
    if cb is None or not censos.on(sim):
        return 0
    n = 0
    for a in sorted(getattr(sim, "agents", None) or [], key=lambda x: x.name):
        if not isinstance(a, Casa) or not _rule_house(sim, a.name):
            continue
        for c in cb.of(a.name):
            if float(a.gold) >= cb.owed(c) + float(config.CENSO_RULE_REDEEM_KEEP):
                n += int(bool(apply(sim, a.name, "REDIMIR {}".format(c["place"]), turn)[0]))
        if float(a.gold) >= float(config.CENSO_RULE_CASH) or len(cb.of(a.name)) >= int(config.CENSO_RULE_MAX_OPEN):
            continue
        free = [b for b in _npc_buildings(a) if cb.on_building(b) is None and censos.unfit(b) is None]
        if not free:
            continue
        b = max(free, key=censos.appraisal)
        amount = float(int(cb.most_on(b)))
        if amount < float(config.CENSO_MIN):
            continue
        hist, n_t = list(getattr(a, "gold_history", None) or []), int(config.CENSO_RULE_INCOME_TURNS)
        if len(hist) <= n_t or (hist[-1] - hist[-1 - n_t]) / n_t < amount * float(config.CENSO_RATE):
            continue                                       # it loses money: a censo would only cost it the building
        n += int(bool(apply(sim, a.name, "CENSO {} {:.0f}".format(obras.place_of(b), amount), turn)[0]))
    return n


# Works: REBUILD and REPAIR (obras.py; docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §5)
# ---------------------------------------------------------------------------

_COND_ORDER = {"razed": 0, "damaged": 1, "sound": 2}


def _works(sim: Any, agent: Any, name: str, buildings: List[Any], act: dict, turn: int,
           label: Callable[[str], str] = lambda g: g.replace("_", " ")) -> Tuple[bool, str]:
    """REBUILD <building> <material> | REPAIR <building>, through the gates:
    standing (owns it; REPAIR: it is damaged), legality (not already sound in that material),
    rate (one work per building), means (the first turn's share affordable)."""
    from c1600.systems import obras
    book = getattr(sim, "obras", None)
    if book is None:
        act["_gate"] = "legality"
        return False, "no hay libro de obras en esta partida"
    kind = act["where"]
    mine = [b for b in buildings if obras.kind_of(b) == kind]
    if not mine:
        act["_gate"] = "standing"
        return False, "la casa no tiene {}".format(act.get("place") or obras.KIND_ES.get(kind, kind))
    mine = _of_place(mine, act)
    ref = mine[0]
    pn = act["place"] = obras.place_of(ref)
    if act["verb"] == "REPAIR":
        cands = [b for b in mine if obras.condition_of(b) == "damaged"]
        if not cands:
            act["_gate"] = "standing"
            return False, "su {} no está {} (en ruinas se reconstruye: REBUILD)".format(pn, obras.agree_b(ref, "dañado"))
    else:
        from c1600.systems import agua as _agua           # a cistern is rebuilt in stone, whatever is named (E51)
        cands = [b for b in mine if not (obras.condition_of(b) == "sound"
                                         and obras.material_of(b) == _agua.rebuild_material(b, act["material"]))]
        if not cands:
            act["_gate"] = "legality"
            return False, "su {} ya está en pie en {}".format(pn, obras.MATERIAL_ES[_agua.rebuild_material(ref, act["material"])])
    free = sorted((b for b in cands if obras.open_work(b) is None), key=lambda b: _COND_ORDER.get(obras.condition_of(b), 3))
    if not free:
        act["_gate"] = "rate"
        return False, "ya hay obra en su {}".format(pn)
    ready = [b for b in free if not obras.cooling_down(b, turn)]
    if not ready:                      # an abandoned work: WORKS_ABANDON_COOLDOWN_TURNS before another
        act["_gate"] = "rate"
        wait = min(obras.cooling_down(b, turn) for b in free)
        return False, "la última obra de su {} se abandonó: no se empieza otra hasta la vuelta {}".format(
            pn, int(turn) + wait)
    free = ready
    b = free[0]
    pn = act["place"] = obras.place_of(b)
    work = "repair" if act["verb"] == "REPAIR" else "rebuild"
    if work == "rebuild":
        from c1600.systems import agua as _agua
        act["material"] = _agua.rebuild_material(b, act["material"])
    mat = obras.material_of(b) if work == "repair" else act["material"]
    p = obras.plan(kind, mat, work)
    price = lambda g: _market_price(sim, g)
    total, first = obras.cost(p, price), obras.first_turn_cost(p, price)
    if float(agent.gold) < first:
        act["_gate"] = "means"
        return False, "la primera vuelta de obra cuesta {:.0f} pesos y la caja tiene {:.0f}".format(first, float(agent.gold))
    act["cost"] = round(total, 1)
    # The turns named are the work's own, once its materials are in hand: how long they take to come the order
    # cannot know (Daniel, 2026-12-27: a repair quoted "1 vuelta" stood open 40 turns, short 1.5 of lime).
    msg = "{} su {} {} en {}: unos {:.0f} pesos a precios de hoy, {} vuelta{} de obra con los materiales en mano ({:.0f} la primera)".format(
        "repara" if work == "repair" else "manda levantar", pn,
        {"razed": "en ruinas", "damaged": obras.agree_b(b, "dañado"), "sound": "en pie"}[obras.condition_of(b)],
        obras.MATERIAL_ES[mat], total, p["turns"], "" if p["turns"] == 1 else "s", first)
    line = materials_queue(sim, agent, p["materials"])
    if line is not None:              # the quote above is the work's own time with its materials in hand
        msg += "; pero de {} otras obras abiertas piden {:.0f} y en la ciudad hay {:.0f}: se reparte entre todas y la obra tardará más".format(
            label(line[0]), line[2], line[3])
        act["queue"] = {"good": line[0], "ahead": round(line[2], 1), "held": round(line[3], 1)}
    if not _DRY:
        book.open(agent, b, work, mat, turn)
    return True, msg


def _works_open(sim: Any, agent: Any, blds: List[Any], out: dict, add) -> None:
    """The fabric of the house in one line, and the REPAIR / REBUILD orders open, with costs at today's prices."""
    from c1600.systems import agua as _agua, obras
    if getattr(sim, "obras", None) is None or not blds:
        return
    price = lambda g: _market_price(sim, g)
    if all(obras.condition_of(b) == "sound" and obras.open_work(b) is None for b in blds):
        out["help"].append("  Buildings: all sound ({})".format("; ".join(
            "{} {}".format(obras.place_of(b), obras.material_of(b)) for b in blds)))
    else:
        fabric = []
        for b in blds:
            w = obras.open_work(b)
            fabric.append("{} {} {}{}".format(obras.place_of(b), obras.condition_of(b), obras.material_of(b),
                                              "" if not w else " (works: {}, {} turns left)".format(w["kind"], w["turns_left"])))
        out["help"].append("  Buildings: " + "; ".join(fabric) + " (output: razed 0, damaged {:.0%})".format(
            config.REBUILD_DAMAGED_OUTPUT))
    gold = float(agent.gold)
    keep = obras.running_cost(agent) * int(config.RULE_WORKS_CASH_TURNS)
    seen = set()
    for b in sorted(blds, key=lambda x: _COND_ORDER.get(obras.condition_of(x), 3)):
        kind, cond = obras.kind_of(b), obras.condition_of(b)
        if obras.open_work(b) is not None or kind in seen or obras.cooling_down(b, int(getattr(sim, "turn", 0) or 0)):
            continue
        seen.add(kind)
        offered = False
        if cond == "damaged":
            p = obras.plan(kind, obras.material_of(b), "repair")
            if gold >= obras.first_turn_cost(p, price):
                offered = True
                add("REPAIR", '{{"verb":"REPAIR","where":"{}"}}'.format(obras.place_of(b)),
                    "to sound ~{:.0f}/{}t".format(obras.cost(p, price), p["turns"])
                + ("" if not _queue_note(sim, agent, p) else " (" + _queue_note(sim, agent, p) + ")"))
        if cond == "damaged":
            continue                   # repaired, not rebuilt, by the rule; REBUILD stays in the grammar
        mats = [m for m in _agua.materials_for(b) if not (cond == "sound" and m == obras.material_of(b))]   # a cistern: stone (E51)
        if cond == "sound":            # an upgrade: offered only to a house that can carry it
            mats = [m for m in mats if obras.MATERIALS.index(m) > obras.MATERIALS.index(obras.material_of(b))
                    and gold >= obras.cost(obras.plan(kind, m), price) + keep]
        costs = [(m, obras.plan(kind, m)) for m in mats]
        costs = [(m, p) for m, p in costs if gold >= obras.first_turn_cost(p, price)]
        if costs:
            offered = True
            add("REBUILD", '{{"verb":"REBUILD","where":"{}","material":"{}"}}'.format(obras.place_of(b), costs[0][0]),
                "; ".join("{} ~{:.0f}/{}t".format(m, obras.cost(p, price), p["turns"])
                          + ("" if not _queue_note(sim, agent, p) else " (" + _queue_note(sim, agent, p) + ")") for m, p in costs))
            out.setdefault("materials", [])
            out["materials"] = sorted(set(out["materials"]) | {m for m, _ in costs}, key=obras.MATERIALS.index)
        if offered:
            out["where"] = sorted(set(out["where"]) | {kind, obras.place_of(b)})
