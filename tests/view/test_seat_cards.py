"""The seat's order cards (c1600/server/seat_cards.py): every kind of order a house can be offered reads as a Spanish card.

LINES are the engine's own help lines (c1600/orders/agent_actions.py orders_open), one of each kind, gathered from
two 1586 runs on 2026-12-22; the last eight are written from the format strings, for kinds those runs did not offer.
The slow test reads what a live 1586 city offers, so a change to the engine's wording fails here and not on the desk.
"""
import json, os, re, sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from c1600.server import seat_cards  # noqa: E402

LINES = [
    '{"verb":"AYE","n":1} motion #1 by Saladero El Ancla: tasa de fresh fish a 2.75 la pieza',
    '{"verb":"BID","obra":"cured_meat","price":7.35} abasto of cured_meat, 4 turns: yours sold first at equal prices, at no more than your bid; owe ~4 a turn or a fine; bids 5.25-7.35, no bid yet; closes turn 4',
    '{"verb":"BID","obra":"muralla","price":384} wall stretch 1: ceiling 434, your cost ~334 (30 piedra, 15 cal, labour); no bid yet; closes turn 56; paid in instalments',
    '{"verb":"BID","obra":"water","price":1.05} abasto of water, 4 turns: yours sold first at equal prices, at no more than your bid (3x in the dry season); owe ~16 a turn or a fine; bids 0.60-1.05, no bid yet; closes turn 4',
    '{"verb":"BRIBE","amount":1} acta #3 by fiel Minas del Chocó: fine 1 due turn 54; offer him pesos',
    '{"verb":"CENSO","where":"cañaveral","amount":537} borrows from the Convento de San Francisco on your cañaveral: up to 537, 7.14% a year (9.6 a turn), no due date; 4 turns unpaid and it is seized and sold',
    '{"verb":"DENOUNCE","house":"<house>"} for contraband; if false you pay 60',
    '{"verb":"DUMP","good":"raw_cotton"} asks 85% of the market price to clear stock (any good you sell)',
    '{"verb":"FIRE","n":2,"where":"algodonal"} any of your buildings',
    '{"verb":"FORGIVE","house":"La Casa Flamenca"} writes off what it owes you',
    '{"verb":"GIFT","house":"El Gobernador","amount":30} to the Governor or a house, at most 560; private',
    '{"verb":"GREMIO","good":"raw_cotton","floor":2} proposes a guild with that floor price',
    '{"verb":"HIRE","n":4,"where":"cañaveral"} 20 of 90 hands; at most 10 per order',
    '{"verb":"INSPECT","house":"Carnicería El Cuchillo"} Fiel Ejecutor next turn: over the cap fined 2x, Honra to you. Sold this turn: Carnicería El Cuchillo 8, Aljibe de Santo Domingo 6',
    '{"verb":"NAY","n":1} ',
    '{"verb":"NOMINATE","house":"<house>"} moves that a house be given a trade licence',
    '{"verb":"OVERCHARGE","good":"cured_meat"} ask over the cap 3 turns (cured_meat 5.58); sold last, fined 2x if caught',
    '{"verb":"PETITION","petition":{"verb":"TAX","rate":3}} asks the Governor for that order; also {"verb":"TARIFF","good":…,"rate":…} or {"verb":"SPEND","line":…,"amount":…}',
    '{"verb":"PRICE","good":"raw_cotton","pct":-10} now 2.00; pct -30 to +30; allowed 0.6 to 4.0',
    '{"verb":"PROBANZA","amount":0} proof of limpieza, 60 pesos, read in 2 turns; amount = pesos to the witnesses (120+ buys a clean proof)',
    '{"verb":"REBUILD","where":"cañaveral","material":"timber"} timber ~129/2t (but teja: other open works want 184, the city has 4 on hand; it is shared among them); stone ~262/4t (but piedra: other open works want 616, the city has 0 on hand; it is shared among them)',
    '{"verb":"REDIMIR","where":"chacinería"} Censo on your chacinería: 500 pesos, 8.9 a turn, no due date; 500 redeems it',
    '{"verb":"REPAIR","where":"trapiche"} to sound ~76/1t (but teja: other open works want 184, the city has 4 on hand; it is shared among them)',
    '{"verb":"REPAY","house":"Bodega del Puerto","amount":275} you owe 275',
    '{"verb":"RESOLVE","petition":{"verb":"TAX","rate":2.5}} moves that the CITY ask the Governor for an order (alcabala, now 4%; a tariff; a line of spending); carried, it is heard before any house\'s petition',
    '{"verb":"SMUGGLE","good":"raw_cotton","n":20} off the books, foreign price; 15% caught: goods lost, fine',
    '{"verb":"STAND"} for the Cabildo, election turn 5; it lasts until you WITHDRAW; a seat may move a price cap',
    '{"verb":"STOCK","good":"raw_cotton","level":40,"max_price":9} level ALWAYS kept in store (not a purchase); now 0; "auto":true = house rule',
    '{"verb":"TASA","good":"raw_cotton","amount":2.2} moves a price cap for 8 turns on a good you buy or sell (raw_cotton sells at 1.4 in the plaza; a cap between 0.6 and 4.0)',
    '{"verb":"VOTE","house":"Hacienda San Marcos"} one vote; you stand, and a vote for yourself counts; candidates: Cacao del Orinoco, Saladero El Ancla, Casa Aguirre, Charcutería La Salchicha, Trapiche Hernández, Secadero Bermúdez, Madereros del Río, Aljibe de los Portales, Minas del Chocó, Cañaveral de Ríos, Rancho del Norte, Hacienda San Marcos',
    '{"verb":"WITHDRAW"} ends your candidacy for the Cabildo, for this election and those to come',
    '{"verb":"BREAK","good":"clothing"} moves to break a guild: clothing, rum',
    '{"verb":"DEMAND","house":"Bodega del Puerto"} overdue: the Governor may seize to pay you, or let it lie',
    '{"verb":"FOUND","where":"Getsemaní"} new workshop, makes cigars (1.8x base): licence 120 + work ~300/3t',
    '{"verb":"JOIN","good":"clothing"} accepts what is on the table',
    '{"verb":"LEAVE","good":"clothing"}',
    '{"verb":"BID","obra":"remate-3","price":220} Convento de San Francisco\'s remate of the chacinería that was Charcutería La Salchicha\'s (madera, damaged): floor 200, best bid 210; highest bid wins, turn 30',
    '{"verb":"GREMIO","good":"clothing","floor":24} moves a new floor',
    '{"verb":"STAND"} for the Cabildo, election turn 5; it lasts until you WITHDRAW; a seat may move a price cap on what you buy: cloth (plaza 8.2, usual 14.0)',
]
OTHERS = ["Minas del Chocó", "Bodega del Puerto"]
ENGLISH = re.compile(r"\b(the|turn|turns|you|your|of|and|pesos to|house|now|allowed|hands|order|price|bid|guild)\b")


def _text(c):
    f, ch = c["field"] or {}, c["choose"] or {}
    return " ".join([c["title"], c["what"], f.get("before", ""), f.get("after", ""), ch.get("label", "")]
                    + [o["label"] for o in ch.get("options", [])] + c["facts"] + c["risk"])


def _check(cards):
    for c in cards:
        t = _text(c)
        assert c["read"], ("the note was not read", c["verb"], c["order"])
        assert "{" not in t and '"verb"' not in t, ("JSON on a card", t)
        assert not ENGLISH.search(t), ("English on a card", ENGLISH.search(t).group(0), t)
        assert c["group_name"] in dict(seat_cards.GROUPS).values()


def test_every_kind_of_order_reads_as_a_spanish_card():
    cards = seat_cards.cards(LINES, OTHERS)
    assert {c["verb"] for c in cards} >= {json.loads(l[:l.index("}") + 1] if l.count("{") == 1 else l.split(" ")[0])["verb"]
                                         for l in LINES if l.count("{") == 1} - {"NAY"}
    _check(cards)
    by = {c["verb"]: c for c in cards}
    assert by["PRICE"]["field"]["min"] == -30 and by["PRICE"]["preview"]["base"] == 2.0
    assert by["HIRE"]["field"]["max"] == 10 and by["REPAY"]["field"]["max"] == 275
    assert [o["value"] for o in by["REBUILD"]["choose"]["options"]] == ["timber", "stone"]
    assert by["DENOUNCE"]["choose"]["options"][0]["value"] == "Minas del Chocó"      # a house, never the Governor
    assert "El Gobernador" not in [o["value"] for o in by["DENOUNCE"]["choose"]["options"]]
    assert by["GIFT"]["choose"]["options"][0]["value"] == "El Gobernador"
    assert "Casa Aguirre" in [o["value"] for o in by["VOTE"]["choose"]["options"]]    # the candidates, not every house
    assert by["PETITION"]["field"]["path"] == ["petition", "rate"]


def test_one_card_for_a_motion_and_the_sections_in_order():
    cards = seat_cards.cards(LINES, OTHERS)
    motion = [c for c in cards if c["verb"] in ("AYE", "NAY")]
    assert len(motion) == 1 and [o["value"] for o in motion[0]["choose"]["options"]] == ["AYE", "NAY"]
    rank = [k for k, _ in seat_cards.GROUPS]
    order = [rank.index(c["group"]) for c in cards]
    assert order == sorted(order)
    assert len({c["id"] for c in cards}) == len(cards) - 1      # only the two STAND lines of LINES share an id: a house is offered one


ROOMS = [{"name": "algodonal", "type": "farm", "uses": None, "makes": "raw_cotton"}, {"name": "cañaveral", "type": "farm", "uses": None, "makes": "sugar_cane"},
         {"name": "trapiche", "type": "mill", "uses": "sugar_cane", "makes": "molasses"}]


def test_every_kind_of_order_has_one_place_on_the_seats_screen():
    """docs/view/SEAT_UI_PLAN.md, S1: each card lands on one sub-tab of one of the four tabs; an order that names a
    works, the price of what a works makes and the input a works uses land on that works' own sub-tab."""
    cards = seat_cards.cards(LINES, OTHERS, ROOMS)
    subs = {(t, k) for t, _, ss in seat_cards.TABS for k, _ in ss}
    assert [t for t, _, _ in seat_cards.TABS] == ["persona", "casa", "gremio", "cabildo"]
    for c in cards:
        assert c["placed"], ("a kind of order with no place on the screen", c["verb"])
        assert (c["tab"], c["sub"]) in subs or (c["tab"] == "casa" and c["sub"].startswith(seat_cards.OBRA)) or (c["tab"], c["sub"]) == seat_cards.PLAZA, (c["verb"], c["tab"], c["sub"])
        assert c["sub_name"] and not ENGLISH.search(c["sub_name"])
    at = lambda verb, **kw: next(c for c in cards if c["verb"] == verb and all(c["order"].get(k) == v for k, v in kw.items()))
    assert at("HIRE")["sub"] == "obra:cañaveral" and at("HIRE")["sub_name"] == "Cañaveral"
    assert at("FIRE")["sub"] == "obra:algodonal" and at("REPAIR")["sub"] == "obra:trapiche"
    assert at("PRICE")["sub"] == "obra:algodonal" and at("DUMP")["sub"] == "obra:algodonal"          # the works that makes the good
    assert (at("STOCK")["tab"], at("STOCK")["sub"]) == seat_cards.PLAZA                              # raw cotton is nobody's input here: the market sheet (V24)
    assert ("casa", "plaza") not in subs and ("casa", "ordenes") in subs                            # "Ventas y compras" is gone; the book of orders is there
    assert (at("CENSO")["tab"], at("CENSO")["sub"]) == ("casa", "dinero")
    assert (at("SMUGGLE")["tab"], at("SMUGGLE")["sub"]) == ("casa", "sombra") and at("OVERCHARGE")["sub"] == "sombra"
    assert (at("DENOUNCE")["tab"], at("DENOUNCE")["sub"]) == ("cabildo", "justicia") and at("BRIBE")["sub"] == "justicia"
    assert (at("GIFT")["tab"], at("GIFT")["sub"]) == ("persona", "relaciones")                       # a gift is an act on a house's page (2026-12-24)
    assert (at("BID", obra="muralla")["tab"], at("BID", obra="muralla")["sub"]) == ("cabildo", "abastos")   # the city's contracts are the Cabildo's
    assert (at("BID", obra="remate-3")["tab"], at("BID", obra="remate-3")["sub"]) == ("casa", "fundar")
    assert at("PETITION")["sub"] == "gobernador" and at("VOTE")["sub"] == "cabildo"
    bare = seat_cards.cards(LINES, OTHERS)                                       # with no list of works, a named works still gets its sub-tab
    assert next(c for c in bare if c["verb"] == "HIRE")["sub"] == "obra:cañaveral"
    assert next(c for c in bare if c["verb"] == "PRICE")["sub"] == "plaza"


@pytest.mark.slow
def test_a_live_1586_city_offers_only_cards_that_read():
    from c1600.sim import config
    from c1600.orders import agent_actions as aa
    kept = config.START_1586_THIRDS
    config.START_1586_THIRDS = True
    try:
        from c1600.sim.engine import SimEngine
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        seen = set()
        for _ in range(12):
            e.run_turn()
            houses = [a for a in e.agents if not a.bankrupt and hasattr(a, "buildings")]
            for a in houses:
                cards = seat_cards.cards(aa.orders_open(e, a.name)["help"], [h.name for h in houses if h is not a])
                _check(cards)
                seen |= {c["verb"] for c in cards}
        assert {"PRICE", "HIRE", "STOCK", "GIFT", "STAND"} <= seen
    finally:
        config.START_1586_THIRDS = kept


def test_an_order_sent_is_told_in_the_cards_words():
    assert seat_cards.said({"verb": "PRICE", "good": "raw_cotton", "pct": -20}, LINES) == "Cambiar el precio del algodón crudo · −20 %"
    assert seat_cards.said({"verb": "GIFT", "house": "Minas del Chocó", "amount": 40}, LINES) == "Hacer un regalo · 40 pesos · a Minas del Chocó"
    assert seat_cards.said({"verb": "NAY", "n": 1}, LINES).endswith("· en contra")
    assert seat_cards.said({"verb": "PETITION", "petition": {"verb": "TAX", "rate": 4}}, LINES) == "Pedir al Gobernador otra alcabala · 4 %"
    assert seat_cards.said({"verb": "HOLD"}, LINES) == "HOLD"
