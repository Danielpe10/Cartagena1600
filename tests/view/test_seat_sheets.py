"""The seat's sheets as data (docs/view/SEAT_UI_PLAN.md, stage S4): the family, the record with each house and the
books' projection reach the screen as figures to lay out, not as the brain's lines of text."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
pytest.importorskip("flask")
from c1600.server import seat_cards, seat_sheets         # noqa: E402

PEOPLE = {"year": 3, "households": {
    "Casa Aguirre": {"surname": "Aguirre", "steward": False, "title": "don Sebastián de Aguirre", "successions": 1,
                     "head": {"name": "Sebastián", "age": 56, "temper": "Aggressive Speculator"}, "spouse": {"name": "Magdalena", "age": 51},
                     "children": [{"name": "Luis", "sex": "m", "age": 13, "married": False}],
                     "married_out": [{"name": "Ana", "into": "Finca Rodrigues"}], "kin": ["Finca Rodrigues", "Casa Ida"],
                     "nacion": "andaluza", "fama": "se murmura", "probanza": {"status": "pending", "due": 9},
                     "private": {"linaje": "viejo", "secreto": False, "forged": True}},
    "Finca Rodrigues": {"head": {"name": "Tomás"}, "nacion": "portuguesa", "fama": "limpio", "private": {"linaje": "nuevo"}},
    "Casa Ida": {"head": {"name": "Ida"}}}}


def test_the_family_is_the_houses_own_and_shows_of_its_kin_only_what_the_city_sees():
    f = seat_sheets.family(PEOPLE, "Casa Aguirre")
    assert f["title"] == "don Sebastián de Aguirre" and f["spouse"] == {"name": "Magdalena", "age": 51} and f["year"] == 3
    assert f["head"] == {"name": "Sebastián", "age": 56, "temper": "especulador audaz", "kind": "especuladora audaz"}
    assert f["children"] == [{"name": "Luis", "sex": "m", "age": 13, "married": False}]
    assert f["married_out"] == [{"name": "Ana", "into": "Finca Rodrigues"}] and f["successions"] == 1
    b = f["blood"]
    assert (b["nacion"], b["fama"], b["linaje"], b["forged"]) == ("andaluza", "se murmura", "viejo", True)
    assert b["probanza"] == {"status": "pending", "due": 9} and b["cost"] > 0 and b["turns"] > 0
    assert b["kin"] == [{"name": "Finca Rodrigues", "nacion": "portuguesa", "fama": "limpio"}]   # its fama; never its linaje
    assert "nuevo" not in repr(b["kin"])
    assert seat_sheets.family(PEOPLE, "Nadie") is None and seat_sheets.family(None, "Casa Aguirre") is None


def test_the_record_counts_each_side_once_and_loses_no_kind_of_dealing():
    rel = {"a|b": {"a": "Casa Aguirre", "b": "Finca Rodrigues", "since": 2, "kin": True, "deals": 3, "guild_turns": 0,
                   "by": {"Casa Aguirre": {"offered_marry": 1, "offered_loan": 2, "gave_gift": 1, "a_new_kind": 4},
                          "Finca Rodrigues": {"accepted": 2, "rejected": 1, "voted_for": 5}},
                   "events": [{"turn": t, "by": "Finca Rodrigues" if t % 2 else "Casa Aguirre", "text": "hizo algo"} for t in range(2, 9)]},
           "c|d": {"a": "Casa Ida", "b": "Casa Aguirre", "since": 7, "kin": False, "deals": 0, "guild_turns": 0, "by": {}, "events": []},
           "e|f": {"a": "Casa Ida", "b": "Finca Rodrigues", "since": 1, "kin": False, "deals": 9, "guild_turns": 0, "by": {}, "events": []}}
    rec = seat_sheets.record(rel, "Casa Aguirre")
    assert [r["other"] for r in rec] == ["Finca Rodrigues"]            # a pair with nothing written is not listed, nor another pair's
    r = rec[0]
    rows = {x["what"]: (x["mine"], x["theirs"]) for x in r["rows"]}
    assert rows["ofertas hechas"] == (3, 0) and rows["ofertas aceptadas a la otra casa"] == (0, 2)
    assert rows["regalos"] == (1, 0) and rows["votos en el Cabildo por la otra casa"] == (0, 5)
    assert rows["a new kind"] == (4, 0)                                # a count the sheet has no word for is still shown
    assert r["kin"] and r["deals"] == 3 and len(r["last"]) == 4
    # an act is dated by the vuelta it was done in, one before the log that wrote it (review 2026-12-27, finding 6)
    assert r["last"][0] == {"turn": 7, "mine": True, "text": "hizo algo", "said": "tu casa hizo algo"} and r["last"][1]["mine"] is False
    assert seat_sheets.record(None, "Casa Aguirre") == []


HEAD = "  move                             made   sold  takings  cash change  unsold at end  hands"
ROW = "  {:<31} {:>5.0f}  {:>5.0f}  {:>7.0f}  {:>+11.0f}  {:>13.0f}  {:>5}{}"
NOT = "  {:<31} not possible: {}"


def test_the_projection_reads_the_table_the_engine_writes():
    src = open(os.path.join(ROOT, "c1600", "orders", "agent_actions.py"), encoding="utf-8").read()
    assert HEAD in src and ROW in src and NOT in src                   # the three shapes this test reads are the engine's
    lines = ["What the house's books project for the next 3 turns. Each move is reckoned with every other house keeping",
             "the orders it has now.", HEAD,
             ROW.format("change nothing", 1, 6, 192, 64, 1, 3, ""),
             ROW.format("PRICE clothing -10%", 1, 7, 198, 90, 0, 3, ""),
             ROW.format("  ...and rivals cut 10% too", 1, 7, 34, -77, 0, 3, "   (a note)"),
             ROW.format("PRICE raw_cotton +10%", 0, 6, 246, 134, 0, 3, ""),
             NOT.format("HIRE 4 sastrería", "sastrería: sus 3 brazos pueden hacer 1"),
             ROW.format("FIRE 4 molino de harina y de maíz largo", 0, 6, 188, 94, 0, 0, "")]
    p = seat_sheets.projection(lines)
    assert p["horizon"] == 3 and len(p["rows"]) == 6
    r = p["rows"]
    assert r[0]["move"] == "No cambiar nada" and (r[0]["made"], r[0]["sold"], r[0]["takings"], r[0]["cash"], r[0]["unsold"], r[0]["hands"]) == (1, 6, 192, 64, 1, "3")
    assert r[1]["move"].startswith("Bajar el precio") and r[1]["cash"] == 90 and not r[1]["answer"]
    assert r[2]["answer"] and r[2]["move"] == "…y si los rivales también lo bajan" and r[2]["cash"] == -77 and r[2]["note"] == "a note"
    assert r[3]["move"].startswith("Subir el precio") and "raw_cotton" not in r[3]["move"]
    assert r[4]["move"] == "Tomar 4 brazos en la sastrería" and r[4]["no"].startswith("Sastrería: tus 3 brazos") and "cash" not in r[4]
    assert r[5]["move"] == "Despedir 4 brazos en el molino de harina y de maíz largo" and r[5]["cash"] == 94   # a name wider than its column
    brain = open(os.path.join(ROOT, "c1600", "brain", "cerebro_cartagena.py"), encoding="utf-8").read()
    assert 'l += "  rivals did so before"' in brain and '"  {:>2} of your {} {}"' in brain     # what the brain adds to the table
    seen = [lines[0], HEAD + "  rivals did so before", ROW.format("  ...and rivals cut 10% too", 6, 6, 107, 33, 0, 3, "") + "   2 of your 6 cuts",
            ROW.format("  ...and rivals raise 10% too", 6, 6, 131, 56, 0, 3, "   (a note)") + "   1 of your 3 rises"]
    q = seat_sheets.projection(seen)["rows"]
    assert q[0]["followed"] == [2, 6] and q[0]["hands"] == "3" and q[1]["followed"] == [1, 3] and q[1]["note"] == "a note"
    assert seat_sheets.projection([]) is None and seat_sheets.projection(["a table with another heading", "  x  1"]) is None


def test_the_dock_prints_none_of_the_brains_lines():
    dock = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()
    assert not any(k in dock for k in ("st.household", "st.dealings", "st.options"))
    assert all(k in dock for k in ("st.family", "st.record", "st.projection"))
    host = open(os.path.join(ROOT, "c1600", "server", "seat_play.py"), encoding="utf-8").read()
    assert all(k in host for k in ('"family": seat_sheets.family(', '"record": seat_sheets.record(', '"projection": seat_sheets.projection('))


# ---- a works' standing (docs/view/SEAT_STORY_PLAN.md, T1) ----

def _house(**b):
    row = {"building_type": "workshop", "workers": 3, "capacity_top": 11, "condition": "sound", "ask_prices": {"clothing": 30.0},
           "player_price_targets": {}, "player_worker_target": None, "player_input_orders": {}, "works": None}
    row.update(b)
    return {"name": "Casa Aguirre", "inventory": {"clothing": 6.0}, "sold_last_turn": {}, "buildings": [row]}


def _row(**r):
    row = {"makes": "clothing", "made": 0.0, "can_make": 1, "takes": "1.67 cloth", "on_hand": 0.0, "enough_for": 0, "wage": 4.5}
    row.update(r)
    return [row]


PRICES, UM = {"clothing": 20.0, "cloth": 8.0}, [("cloth", "clothing")]


def test_a_works_says_why_it_stood_idle():
    w = seat_sheets.standing(_house(), [], PRICES, _row(), UM)[0]
    assert w["idle"]["cause"] == "input" and "no has ordenado tener tela" in w["idle"]["text"]
    capped = _house(player_input_orders={"cloth": {"stock": 20, "max_price": 6}})
    w = seat_sheets.standing(capped, [], PRICES, _row(), UM)[0]
    assert w["idle"]["cause"] == "input" and "tu tope es 6,00" in w["idle"]["text"] and w["set"]["input"] == {"stock": 20.0, "max_price": 6.0}
    bought = [{"buyer": "Casa Aguirre", "seller": "x", "resource": "cloth", "qty": 7, "price": 6.0}]
    w = seat_sheets.standing(capped, bought, PRICES, _row(on_hand=7.0, enough_for=4), UM)[0]
    assert w["idle"]["cause"] == "arrived" and (w["bought"], w["paid"]) == (7.0, 6.0)
    assert seat_sheets.standing(_house(workers=0), [], PRICES, _row(), UM)[0]["idle"]["cause"] == "hands"
    assert seat_sheets.standing(_house(condition="razed"), [], PRICES, _row(), UM)[0]["idle"]["cause"] == "razed"
    assert seat_sheets.standing(_house(), [], PRICES, _row(made=1.0, on_hand=5.0, enough_for=3), UM)[0]["idle"] is None


def test_a_works_accounts_are_its_own_sales_and_an_estimate_of_a_piece():
    trades = [{"seller": "Casa Aguirre", "buyer": "el mercado", "resource": "clothing", "qty": 2, "price": 25.0},
              {"seller": "Otra Casa", "buyer": "el mercado", "resource": "clothing", "qty": 9, "price": 20.0},
              {"buyer": "Casa Aguirre", "seller": "x", "resource": "cloth", "qty": 4, "price": 7.0}]
    w = seat_sheets.standing(_house(), trades, PRICES, _row(made=1.0, on_hand=9.0, enough_for=5), UM)[0]
    assert (w["sold"], w["takings"], w["bought"], w["paid"]) == (2.0, 50.0, 4.0, 7.0)          # another house's sale is not this one's
    assert w["cost"] == round(1.67 * 7.0 + 4.5 / 1, 2) and w["margin"] == round(30.0 - w["cost"], 2)
    assert w["plaza"] == {"makes": 20.0, "uses": 8.0} and w["ask"] == 30.0
    assert any("con más brazos haría más" in n for n in w["notes"])                               # cloth for 5 pieces, hands for 1
    unsold = seat_sheets.standing(_house(), [], PRICES, _row(made=1.0, on_hand=2.0, enough_for=1), UM)[0]
    assert any(n.startswith("No vendió: vendes a 30,00") for n in unsold["notes"])
    loss = seat_sheets.standing(_house(ask_prices={"clothing": 10.0}), [], PRICES, _row(made=1.0, on_hand=2.0, enough_for=1), UM)[0]
    assert loss["margin"] < 0 and "A este precio pierdes en cada pieza. Sube el precio o baja lo que pagas por la tela." in loss["notes"]
    assert seat_sheets.standing(None, None, None, None) == []
    bodega = {"name": "c", "buildings": [{"building_type": "bodega", "workers": 0}]}                # a building that makes nothing
    b = seat_sheets.standing(bodega, [], PRICES, [None], [(None, None)])[0]
    assert b["makes"] is None and b["idle"] is None and b["cost"] is None


def test_the_seat_alone_is_sent_its_works_standing():
    host = open(os.path.join(ROOT, "c1600", "server", "seat_play.py"), encoding="utf-8").read()
    assert 'r["standing"] = w' in host and "seat_sheets.standing(me," in host
    room = open(os.path.join(ROOT, "c1600", "server", "spectate.py"), encoding="utf-8").read()
    assert "standing" not in room.split("def _house_room")[1].split("\ndef ")[0]                    # the spectator's room carries none of it
    dock = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()
    assert "b.standing" in dock and "dk-idle" in dock


def test_a_works_orders_are_settings_that_send_the_cards_own_orders():
    """T2: the slider, the steppers and the button pick the card they stand for; none builds an order of its own."""
    dock = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()
    assert all(k in dock for k in ("function mandos(", "data-mprice", "data-mhands", 'data-m="stock"', "data-mtoggle", "function setPick("))
    assert "mandos(cardsAt('casa', key), bs)" in dock
    assert dock.count("orders: [...picked].map(cardOf).filter(Boolean).map(orderOf)") == 1       # one way out for every order
    assert "picked.size >= st.max_orders" in dock                                              # a setting counts against the cap (V24)
    cards = open(os.path.join(ROOT, "c1600", "server", "seat_cards.py"), encoding="utf-8").read()
    assert 'c["bounds"] = [float(m[4]), float(m[5])]' in cards


# ---- the follow-up and the plaza (docs/view/SEAT_STORY_PLAN.md, T3 and T4) ----

HELP = ['{"verb":"PRICE","good":"clothing","pct":-10} now 30.0; pct -30 to +30; allowed 12.0 to 120.0',
        '{"verb":"HIRE","where":"sastrería","n":1} 3 of 11 hands; at most 10 per order',
        '{"verb":"GIFT","house":"El Gobernador","amount":20} a private gift buys favour; at most 200']
ROOMS = [{"name": "sastrería", "type": "workshop", "uses": "cloth", "makes": "clothing"}]


def test_an_order_given_is_kept_with_its_sheet_and_what_the_gates_said():
    orders = [{"verb": "PRICE", "good": "clothing", "pct": -10}, {"verb": "HIRE", "where": "sastrería", "n": 5},
              {"verb": "GIFT", "house": "El Gobernador", "amount": 40}, {"nonsense": 1}]
    results = [{"applied": True, "message": "baja ropa: 30.0 → 27.0 PoE", "text": "PRICE clothing -10%", "gate": "passed", "effect": "27 pesos"},
               {"applied": False, "message": "el insumo (cloth) alcanza para 0", "text": "HIRE 5 sastrería", "gate": "means", "effect": ""},
               {"applied": True, "message": "regala 40", "text": "GIFT", "gate": "passed", "effect": ""},
               {"applied": False, "message": "más de 3 en una decisión", "text": '{"nonsense": 1}', "gate": "rate", "effect": ""}]
    e = seat_sheets.given(orders, results, [{"applied": True, "message": "escribe a X", "text": "SAY X"}], HELP, ROOMS, 4, 1200.0)
    price, hire, gift, bad = e["orders"]
    assert (price["tab"], price["sub"], price["ok"], price["effect"]) == ("casa", "obra:sastrería", True, "27 pesos")
    assert price["words"] == "Cambiar el precio de la ropa · −10 %" and price["message"] == "La ropa pasa de 30,00 a 27,00 pesos."   # a sentence for a person (V27)
    assert (hire["sub"], hire["ok"], hire["gate"]) == ("obra:sastrería", False, "means") and "(tela)" in hire["message"]   # the good in Spanish
    assert (gift["tab"], gift["sub"]) == ("persona", "relaciones")
    assert bad["ok"] is False and bad["tab"] == "" and bad["words"]                          # an order with no verb is refused, not an error
    assert e["turn"] == 4 and e["gold"] == 1200.0 and e["after"] is None and e["letters"][0]["ok"]
    seat_sheets.close(e, {"gold": 1310.4, "revenue_this_turn": 150.0, "cost_this_turn": 39.6, "workers": 3})
    assert e["after"] == {"gold": 1310.4, "income": 150.0, "costs": 39.6, "hands": 3}
    seat_sheets.close(e, {"gold": 1.0})                                                      # a turn is closed once
    assert e["after"]["gold"] == 1310.4
    assert seat_cards.said({"nonsense": 1}, HELP) == "None" and seat_cards.said(orders[2], HELP).startswith("Hacer un regalo · 40 pesos")


def test_the_plaza_names_the_sellers_and_never_the_buyers():
    trades = [{"resource": "clothing", "qty": 6.0, "price": 30.0, "buyer": "TOWN", "seller": "Casa Aguirre"},
              {"resource": "clothing", "qty": 2.0, "price": 34.0, "buyer": "Casa Rica", "seller": "Obraje de Getsemaní"},
              {"resource": "clothing", "qty": 1.0, "price": 34.0, "buyer": "TOWN", "seller": "ENDOWMENT"},
              {"resource": "clothing", "qty": 1.0, "price": 34.0, "buyer": "TOWN", "seller": "TOWN"},
              {"resource": "cloth", "qty": 4.0, "price": 7.0, "buyer": "Casa Aguirre", "seller": "IMPORT"}]
    town = {"strata_demand": {"poor": {"clothing": 12.0}, "high": {"clothing": 8.0}}, "strata_filled": {"poor": {"clothing": 3.0}, "high": {"clothing": 5.0}}}
    works = [{"uses": "cloth", "makes": "clothing", "ask": 36.0, "stock": 2.0, "set": {"input": {"stock": 20.0, "max_price": 6.0}}}]
    p = seat_sheets.plaza({"clothing": 33.0, "cloth": 7.0, "tools": 61.6}, trades, town, {"clothing": list(range(1, 30)), "cloth": [16.1, 7.0]},
                          {"clothing": 40.0, "cloth": 14.0}, {"gremios": {"clothing": {"floor": 25.0, "members": ["x"]}}}, {"cloth": {"cap": 9.0, "until": 12}},
                          works, ["Casa Aguirre", "Obraje de Getsemaní", "Casa Rica"], 0.04, [{"state": "docked"}, {"state": "sailing"}], "Casa Aguirre")
    by = {g["good"]: g for g in p["goods"]}
    c = by["clothing"]
    assert (c["price"], c["usual"], c["sold"], c["wanted"], c["got"], c["short"], c["floor"]) == (33.0, 40.0, 10.0, 20.0, 8.0, 12.0, 25.0)
    assert len(c["series"]) == 12 and c["series"][-1] == 29.0
    assert [(s["name"], s["qty"], s["house"], s["me"]) for s in c["sellers"]] == [("Casa Aguirre", 6.0, False, True), ("Obraje de Getsemaní", 2.0, True, False),
                                                                                  ("los almacenes de la ciudad", 2.0, False, False)]
    assert "Casa Rica" not in str(p) and "buyer" not in str(p)                                # who buys is not told (V24)
    assert (c["role"], c["ask"]) == ("makes", 36.0)
    t = by["cloth"]
    assert (t["role"], t["buy_max"], t["cap"], t["cap_until"], t["wanted"], t["short"]) == ("uses", 6.0, 9.0, 12, None, None)   # what only workshops buy: not recorded
    assert t["sellers"][0]["name"] == "los mercaderes de ultramar"
    assert by["tools"]["sold"] == 0.0 and by["tools"]["role"] == ""
    assert (p["tax"], p["docked"], p["tasas"][0]["name"]) == (4.0, 1, "tela")
    assert seat_sheets.plaza(None, None, None, None, None, None, None, None, None)["goods"] == []


def test_the_seat_keeps_its_orders_for_the_game_and_shows_them_where_they_were_given():
    host = open(os.path.join(ROOT, "c1600", "server", "seat_play.py"), encoding="utf-8").read()
    assert '"orders": S["orders"]' in host and 'orders=list(side.get("orders") or [])' in host   # saved with the desk, read back
    assert "seat_sheets.given(orders," in host and "seat_sheets.close(S[\"orders\"][-1]" in host
    assert '"plaza": plaza, "report":' in host and '"orders_log": S["orders"]' in host
    dock = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()
    assert all(k in dock for k in ("function strip(", "function parteSheet(", "function ordersBook(", "function plazaSheet(", 'data-mode="plaza"', 'data-mode="parte"'))
    assert "strip(ui.tab, cur)" in dock and "Tus órdenes: " not in dock                        # the follow-up left the Crónica
    assert "buyer" not in dock


# ---- history, debts and the rest (docs/view/SEAT_STORY_PLAN.md, T5 and T6) ----

def test_the_series_take_one_point_a_turn_and_a_fixed_price_is_the_price_asked():
    me = {"name": "Casa Aguirre", "gold": 1200.0, "revenue_this_turn": 90.0, "cost_this_turn": 30.0, "workers": 3,
          "buildings": [{"ask_prices": {"clothing": 34.6}, "player_price_targets": {"clothing": 30.0}}, {"ask_prices": {}}]}
    rooms = [{"name": "sastrería", "makes": "clothing", "made": [{"qty": 2.0, "name": "ropa"}]}, {"name": "bodega", "makes": None}]
    trades = [{"seller": "Casa Aguirre", "resource": "clothing", "qty": 1.5, "price": 30.0}, {"seller": "Otra", "resource": "clothing", "qty": 9, "price": 30.0}]
    s = seat_sheets.tick(None, 3, me, rooms, {"clothing": 28.0}, trades)
    assert s["house"] == [{"turn": 3, "gold": 1200.0, "income": 90.0, "costs": 30.0, "hands": 3}]
    assert s["works"] == {"0": [{"turn": 3, "ask": 30.0, "plaza": 28.0, "made": 2.0, "sold": 1.5}]}      # the bodega makes nothing: no series
    assert seat_sheets.tick(s, 3, me, rooms, {}, []) is s and len(s["house"]) == 1                    # a game opened again does not write the turn twice
    for t in range(4, 200):
        seat_sheets.tick(s, t, me, rooms, {}, [])
    assert len(s["house"]) == 120 and len(s["works"]["0"]) == 120 and s["house"][-1]["turn"] == 199
    w = seat_sheets.standing(_house(player_price_targets={"clothing": 25.0}), [], PRICES, _row(), UM)[0]
    assert w["ask"] == 25.0 and w["set"]["price"] == 25.0                                             # not the works' own 30.0: it sells at what the house fixed


def test_the_debts_are_the_seats_own():
    me = {"name": "Casa Aguirre", "active_loans": [{"lender": "Compañía de Algodón", "balance": 120.0, "rate": 0.05, "due": 10}]}
    agents = [me, {"name": "Casa Rica", "active_loans": [{"lender": "Casa Aguirre", "balance": 50.0, "rate": 0.05, "due": 4},
                                                         {"lender": "Otra Casa", "balance": 999.0, "rate": 0.05, "due": 9}]}]
    censos = {"lender": "Convento de San Francisco", "censos": {"1": {"house": "Casa Aguirre", "place": "sastrería", "principal": 200.0, "arrears": 7.2, "arrears_turns": 2},
                                                               "2": {"house": "Casa Rica", "place": "x", "principal": 500.0}}}
    d = seat_sheets.debts(me, agents, censos, 6)
    assert d["owe"][0] == {"kind": "loan", "to": "Compañía de Algodón", "balance": 120.0, "rate": 5.0, "due": 10, "left": 4, "each": None}
    assert (d["owe"][1]["kind"], d["owe"][1]["on"], d["owe"][1]["balance"], d["owe"][1]["behind"]) == ("censo", "sastrería", 200.0, 2)
    assert d["owed"] == [{"kind": "loan", "from": "Casa Rica", "balance": 50.0, "rate": 5.0, "due": 4, "left": -2, "each": None}]
    me["active_loans"][0]["id"] = 7                                                                 # with the debts' book, the réditos in pesos a turn
    assert seat_sheets.debts(me, agents, censos, 6, {7: 100.0})["owe"][0]["each"] == 5.0
    assert "999" not in str(d) and "500" not in str(d)                                              # what one house owes another is not the seat's to read
    assert seat_sheets.debts(None, None, None, 1) == {"owe": [], "owed": []}


def test_the_seats_page_hides_what_is_not_the_seats_and_says_vuelta():
    page = open(os.path.join(ROOT, "static", "vista3d", "main.js"), encoding="utf-8").read()
    assert "t.plan && !SEAT" in page and "SEAT ? ' · vuelta '" in page and "SEAT ? ' pesos' : ' PoE'" in page    # V24, answer 4; one set of words
    dock = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()
    assert all(k in dock for k in ("function debtsSheet(", "function cabMandos(", "function plazaFacts(", "const ONLY = {", "data-msw", "data-mvote", "data-rf"))
    assert "cabMandos(cardsAt('cabildo', 'cabildo'))" in dock
    host = open(os.path.join(ROOT, "c1600", "server", "seat_play.py"), encoding="utf-8").read()
    assert '"series": S["series"]' in host and "seat_sheets.tick(S[\"series\"]" in host and "seat_sheets.debts(me," in host


# ---- play fixes and the Relaciones page (Daniel, 2026-12-23) -------------------------------------------------------

def _w(**kw):
    w = {"uses": "cloth", "makes": "clothing", "hands": 22, "room": 40, "made": 3.0, "can_make": 8, "takes": 1.67, "on_hand": 7.8,
         "enough_for": 3, "stock": 1.3, "sold": 3.0, "ask": 37.31, "plaza": {"makes": 38.16, "uses": 8.25},
         "set": {"price": 37.31, "hands": None, "input": {"stock": 30.0, "max_price": 9.0}}, "repair": None, "condition": "sound"}
    w.update(kw)
    return w


def test_what_holds_a_works_back_names_the_input_first_and_says_what_to_do():
    h = seat_sheets.holds(_w())
    assert h[0]["cause"] == "input" and "hay para 3 piezas y tus brazos pueden hacer 8" in h[0]["text"]
    assert "Ordenaste tener 30 y hay 7,8" in h[0]["text"]                       # the order stands, the plaza does not bring it
    low = seat_sheets.holds(_w(set={"price": None, "hands": None, "input": {"stock": 30.0, "max_price": 6.0}}))
    assert "tu tope es 6,00" in low[0]["text"]
    none = seat_sheets.holds(_w(set={"price": None, "hands": None, "input": None}))
    assert "no has ordenado comprarla" in none[0]["text"].lower()


def test_a_damaged_works_says_what_its_repair_waits_for():
    rep = seat_sheets._work({"kind": "repair", "material": "stone", "turns_left": 1, "turns": 1, "started": 2, "paid": 40.0,
                             "needs": {"piedra": 115.0}}, {"piedra": 2.12}, [{"resource": "piedra", "qty": 8.9, "seller": "X", "buyer": "Y"}])
    assert rep["needs"] == [{"good": "piedra", "name": "piedra coralina", "qty": 115.0, "price": 2.12, "sold": 8.9}] and rep["started"] == 2
    h = seat_sheets.holds(_w(condition="damaged", repair=rep, enough_for=9))
    assert [x["cause"] for x in h] == ["damaged"] and "La obra espera materiales: tu casa los compra sola en cuanto alguien los vende" in h[0]["text"]
    assert seat_sheets._work(None, {}, []) is None


def test_a_works_that_sells_all_it_makes_is_told_it_has_room_for_hands():
    h = seat_sheets.holds(_w(made=8.0, enough_for=12, stock=0.0, sold=8.0))
    assert [x["cause"] for x in h] == ["hands"] and "Toma más brazos: caben 18." in h[0]["text"] and "más tela" not in h[0]["text"]
    both = seat_sheets.holds(_w(made=8.0, enough_for=8, stock=0.0, sold=8.0, condition="damaged"))
    assert [x["cause"] for x in both] == ["hands", "damaged"] and "y hará falta más tela para ellos" in both[0]["text"]
    assert seat_sheets.holds(_w(makes=None)) == []


def test_a_letter_is_written_down_in_a_persons_words():
    from c1600.server import seat_cards
    lw = seat_cards.letter_words
    assert lw({"kind": "SAY", "to": "Bodega Castillo", "words": "Hola"}) == "A Bodega Castillo: «Hola»"
    assert lw({"kind": "OFFER", "to": "X", "terms": {"verb": "BORROW", "amount": 200.0, "rate": 5.0, "turns": 8}}) == "A X: le pides 200 pesos prestados, con 10 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 280 pesos en total)"
    assert "la mano de tu hija para su hijo" in lw({"kind": "OFFER", "to": "X", "terms": {"verb": "MARRY", "son_of": "X", "dowry": 300.0}})
    assert "la mano de su hija para tu hijo" in lw({"kind": "OFFER", "to": "X", "terms": {"verb": "MARRY", "son_of": "Casa Aguirre", "dowry": 300.0}})
    assert lw({"kind": "SPY", "to": "X"}) == "Mandas averiguar las cuentas de X"
    e = seat_sheets.given([], [], [{"applied": True, "message": "escribe a X", "text": "SAY X"}], HELP, ROOMS, 4, 1200.0,
                          [{"kind": "SAY", "to": "X", "words": "Saludos"}])
    assert e["letters"][0]["words"] == "A X: «Saludos»" and e["letters"][0]["to"] == "X"
    assert "SAY" not in e["letters"][0]["words"]


def test_a_good_already_in_spanish_is_not_translated_twice():
    from c1600.server import seat_cards
    assert seat_cards.es_text("repara en piedra coralina: de piedra hay 0") == "repara en piedra coralina: de piedra coralina hay 0"


def test_persona_holds_one_page_of_relations():
    from c1600.server import seat_cards
    subs = [k for k, _ in next(ss for t, _, ss in seat_cards.TABS if t == "persona")]
    assert subs == ["familia", "relaciones", "libros"]                                       # no Favores y honra: the gift is on Relaciones, the proof on La familia
    tabs = {t: [k for k, _ in ss] for t, _, ss in seat_cards.TABS}
    assert "abastos" in tabs["cabildo"] and "abastos" not in tabs["gremio"]
    assert seat_cards.PLACE["PROBANZA"] == ("persona", "familia")
    js = open(os.path.join(ROOT, "static", "seat", "dock.js"), encoding="utf-8").read()
    for word in ("relaciones()", "relSheet", "relActs", "data-ract", "data-rord", "QUÉ FRENA EL NEGOCIO", "obraLine", "letterWords"):
        assert word in js, word
    assert "otherSheet" not in js and "tratos()" not in js
    for gone in ("lettersSheet", "data-loan", 'data-mode="cartas"', "honra()"):               # letters, gifts and loans: on a house's page only
        assert gone not in js, gone


def test_lean_says_how_a_house_looks_at_the_seat_and_why():
    from c1600.server import seat_sheets
    none = seat_sheets.lean(None, "Casa Aguirre", 0.0, 0.0, 0.0)
    assert none["score"] == 0 and none["parts"] == [] and none["tone"] == ""
    gift = seat_sheets.lean({"by": {"Casa Aguirre": {"gave_gift": 1}}}, "Casa Aguirre", 10.0, 0.0, 0.5)
    assert gift["score"] == 0.5 and gift["tone"] == "good" and gift["parts"] == [{"n": 0.5, "text": "tus regalos, que se van olvidando"}]
    pair = {"kin": True, "deals": 2, "by": {"Casa Aguirre": {"accepted": 1, "voted_for": 1, "defaulted": 1, "demanded": 2}, "Otra": {"accepted": 9}}}
    bad = seat_sheets.lean(pair, "Casa Aguirre", 40.0, 1.0, 5 + 2 + 1 + 1 - 3 - 6 + 2 - 1)
    assert bad["score"] == 1.0 and sum(p["n"] for p in bad["parts"]) == 1.0                  # the other side's own deeds are not counted for it
    assert any("no le pagaste" in p["text"] and p["n"] == -3.0 for p in bad["parts"])
    off = seat_sheets.lean(None, "Casa Aguirre", 0.0, 0.0, -6.0)                             # a measure the parts do not explain is shown, not hidden
    assert off["parts"] == [{"n": -6.0, "text": "otras cuentas"}] and off["tone"] == "bad" and "enemiga" in off["word"]


def test_lean_is_the_rule_houses_own_measure():
    """The parts the sheet lists add up to agent_actions._score on a pair with every kind of deed in it."""
    from types import SimpleNamespace
    from c1600.orders import agent_actions
    from c1600.server import seat_sheets
    pair = {"a": "Casa Aguirre", "b": "Otra", "kin": True, "deals": 3,
            "by": {"Casa Aguirre": {"accepted": 2, "voted_for": 1, "broke_floor": 1, "defaulted": 1, "demanded": 1}, "Otra": {"accepted": 5, "defaulted": 4}}}
    sim = SimpleNamespace(relations=SimpleNamespace(pairs={"Casa Aguirre|Otra": pair}), politics=SimpleNamespace(regard=lambda frm, to, turn: 30.0 if frm == "Casa Aguirre" else 0.0),
                          people=SimpleNamespace(fama=lambda h: "se murmura" if h == "Casa Aguirre" else "limpio"))
    total = agent_actions._score(sim, "Otra", "Casa Aguirre", 7)
    got = seat_sheets.lean(pair, "Casa Aguirre", 30.0, 1.0, total)
    assert got["score"] == round(total, 1) and not any(p["text"] == "otras cuentas" for p in got["parts"])


def test_a_works_sheet_counts_the_tools_the_house_holds():
    from types import SimpleNamespace
    from c1600.server import seat_sheets
    from c1600.sim import config
    from c1600.sim.resources import RECIPES
    rec = RECIPES["clothing"]
    b = SimpleNamespace(building_type="workshop", workers=22, inventory={"tools": 4.5}, condition="damaged", capital_efficiency=lambda: 1.0, skill_mult=lambda: 1.0)
    with_tools = seat_sheets.real_output(b, "clothing", 33.7)
    b.inventory = {}
    without = seat_sheets.real_output(b, "clothing", 33.7)
    assert with_tools["mult"] == 1 + config.TOOLS_BONUS_MAX and without["mult"] == 1.0
    assert with_tools["can_make"] > without["can_make"] > 0 and with_tools["takes"] < without["takes"]
    assert without["can_make"] == int((22 // rec["workers"]) * rec["output_qty"] * config.NPC_PRODUCTIVITY_MULT * config.BUILD_CONDITION_OUTPUT["damaged"])
    assert seat_sheets.real_output(SimpleNamespace(building_type="farm"), "grain", 0) is None
    # the sheet shows the works' own figure; the gate on taking hands still reads the books' row
    row = {"makes": "clothing", "made": 16.0, "can_make": 8, "takes": "1.67 cloth", "on_hand": 33.7, "enough_for": 19, "wage": 33.0, "real": with_tools, "skill": 2.1}
    me = {"name": "Casa Aguirre", "inventory": {}, "buildings": [{"workers": 22, "capacity_top": 40, "condition": "damaged"}]}
    w = seat_sheets.standing(me, [], {"clothing": 42.9, "cloth": 7.88}, [row], [("cloth", "clothing")])[0]
    assert w["can_make"] == with_tools["can_make"] and w["books"] == {"can_make": 8, "enough_for": 19}
    assert w["tools"] == {"held": 4.5, "mult": with_tools["mult"]} and w["skill"] == 2.1
    assert w["cost"] == round(w["cost_in"] + w["cost_wage"], 2) and w["left"] == -33.0     # nothing sold in this made-up turn: the wages


def test_the_sheet_says_before_the_order_that_hands_would_be_refused():
    idle = {"made": 2.0, "could": 5.0, "turns": 3, "enough": False}
    w = _w(made=8.0, enough_for=12, stock=0.0, sold=8.0, used=idle)
    assert "Aún no: en las últimas 3 vueltas tus brazos hicieron 2 de las 5 piezas" in seat_sheets.hire_no(w)
    assert "aún no puedes tomar más" in seat_sheets.holds(w)[0]["text"]
    assert "la tela alcanza para 3 piezas y tus brazos pueden hacer 8" in seat_sheets.hire_no(_w())
    assert seat_sheets.hire_no(_w(enough_for=12, used={"made": 5.0, "could": 5.0, "turns": 3, "enough": True})) == ""


def test_an_offers_terms_and_a_houses_words_read_in_spanish():
    from c1600.server import seat_cards
    t = seat_cards.terms_es
    assert t("GREMIO clothing postura 32") == "un gremio de la ropa con precio mínimo de 32,00 pesos"
    assert t("BORROW 200 pesos al 5% por vuelta, a 8 vueltas") == ("una petición de 200 pesos prestados, con 10 pesos de réditos por vuelta, "
                                                                 "a devolver en 8 vueltas (unos 280 pesos en total)")
    assert t("LOAN 100 pesos al 5% por vuelta, a 8 vueltas").startswith("un préstamo de 100 pesos")
    assert t("MARRY hijo de Casa Aguirre con hija de la otra casa, dote 300") == "una boda: el hijo de Casa Aguirre con la hija de la otra casa, con dote de 300 pesos"
    assert seat_cards.goods_es("He visto el precio que pone a su clothing. Vale 2.5 la pieza") == "He visto el precio que pone a su ropa. Vale 2.5 la pieza"
    assert t("aceptó la oferta (GREMIO clothing postura 32)") == "aceptó la oferta (un gremio de la ropa con precio mínimo de 32,00 pesos)"
    assert t("ofrecería a Minas del Chocó: BORROW 200 pesos al 5% por vuelta, a 8 vueltas") .startswith("ofrecería a Minas del Chocó: una petición de 200 pesos prestados, con 10 pesos de réditos por vuelta")
    rec = seat_sheets.record({"k": {"a": "Yo", "b": "Otra", "since": 3, "events": [{"turn": 5, "by": "Otra", "text": "entró en gremio de clothing con Yo"}]}}, "Yo")
    assert rec[0]["last"][0]["text"] == "entró en gremio de ropa con Yo"
    assert rec[0]["last"][0]["said"] == "Otra entró contigo en el gremio de la ropa"


def test_a_works_store_is_told_step_by_step_in_the_turns_order():
    """Daniel's turn 14 (2026-12-24): 25.6 of cloth in store, the Governor seized 26 for a landing denounced, the works
    made nothing, and the plaza brought 17 after the work.  The sheet said only that cloth had arrived."""
    from c1600.server import seat_sheets
    me = {"name": "Casa Aguirre", "inventory": {"cloth": 17.0}, "buildings": [{"workers": 40, "capacity_top": 40, "condition": "damaged"}]}
    before = {"name": "Casa Aguirre", "inventory": {"cloth": 25.6}}
    events = [{"kind": "seized", "house": "Casa Aguirre", "to": "la Corona", "goods": {"cloth": 25.6}}, {"kind": "seized", "house": "Otra", "goods": {"cloth": 9}}]
    trades = [{"buyer": "Casa Aguirre", "resource": "cloth", "qty": 17.0, "price": 6.4}]
    row = {"makes": "clothing", "made": 0.0, "can_make": 15, "takes": "1.67 cloth", "on_hand": 17.0, "enough_for": 9, "wage": 60.0}
    w = seat_sheets.standing(me, trades, {"clothing": 61.9, "cloth": 7.36}, [row], [("cloth", "clothing")], before, events)[0]
    assert w["seized"] == 25.6 and w["idle"]["cause"] == "seized" and "decomisó 25,6 de tela" in w["idle"]["text"]
    assert w["store"]["uses"] == [{"key": "had", "n": 25.6}, {"key": "seized", "n": -25.6}, {"key": "bought", "n": 17.0}, {"key": "has", "n": 17.0}]
    assert w["store"]["makes"] == [{"key": "had", "n": 0.0}, {"key": "has", "n": 0.0}]
    # a landing off the books comes between the seal and the turn: a step of its own, and the line still adds up
    steps = seat_sheets.store_steps("cloth", 7.8, 33.7, bought=7.0, used=21.1)
    assert [x["key"] for x in steps] == ["had", "other", "used", "bought", "has"] and steps[1]["n"] == 40.0
    assert seat_sheets.standing(me, trades, {}, [row], [("cloth", "clothing")])[0]["store"] is None      # no turn before: no steps
    smuggle = seat_cards_card({"verb": "SMUGGLE", "good": "cloth", "n": 20}, "off the books, foreign price; 15% caught: goods lost, fine")
    assert len(smuggle["risk"]) == 2 and "denunciarte" in smuggle["risk"][1] and "decomisa" in smuggle["risk"][1]


def seat_cards_card(order, note):
    from c1600.server import seat_cards
    return seat_cards.card(order, note, [])


def test_an_inquiry_says_what_the_briefing_says_and_no_more():
    """seat_sheets.inquiries reads the turn log's `intel` as intel.lines_for does for a model: the three houses asked
    about last, the cash, three goods of the store and three prices, and who was caught asking after the seat."""
    facts = {"GOLD": 1240.4, "STOCK": {"cloth": 30.0, "clothing": 12.0, "tools": 2.0, "water": 9.0}, "PRICE": {"clothing": 27.0}}
    snap = {"learned": {"Casa Aguirre": {"A": {"about": "A", "turn": 2, "facts": facts}, "B": {"about": "B", "turn": 5, "facts": {"GOLD": 1.0}},
                                         "C": {"about": "C", "turn": 3, "facts": {}}, "D": {"about": "D", "turn": 1, "facts": facts}},
                        "Otra": {"Z": {"about": "Z", "turn": 9, "facts": facts}}},
            "watched": {"Casa Aguirre": [{"turn": 4, "by": "Minas del Chocó"}]}}
    got = seat_sheets.inquiries(snap, "Casa Aguirre")
    assert [(q["about"], q["turn"], q["found"]) for q in got["learned"]] == [("B", 5, False), ("C", 3, False), ("A", 2, False)]
    assert seat_sheets.inquiries(dict(snap, events=[{"kind": "SPY", "turn": 5, "by": "Casa Aguirre", "target": "B", "detected": True}]), "Casa Aguirre")["learned"][0]["found"]
    assert got["learned"][0]["said"] == "caja 1 peso." and got["learned"][1]["said"] == "nada que contar."
    assert got["learned"][2]["said"] == "caja 1240 pesos; guarda 30 de tela, 12 de ropa y 2 de herramientas; vende la ropa a 27,00 pesos."
    assert got["watched"] == [{"by": "Minas del Chocó", "turn": 4}]
    assert seat_sheets.inquiries(None, "Casa Aguirre") == {"learned": [], "watched": []}


def test_the_report_says_what_happened_to_the_house():
    """Review 2026-12-27, finding 7: a death, a debt collected, a proof of blood read and a price over the tasa are in
    the turn log; the report now has a line for each (seat_sheets.happened, over_tasa)."""
    me = "Casa Aguirre"
    people = [{"kind": "succession", "house": me, "text": "muere don Diego de Casa Aguirre; su hijo Luis tiene 12 años y el mayordomo guarda la casa hasta su mayoría"},
              {"kind": "succession", "house": me, "text": "muere don Diego de Casa Aguirre; hereda su hijo Luis, de 22 años"},
              {"kind": "probanza", "house": me, "text": "Casa Aguirre presenta probanza de limpieza de sangre: sus testigos juran un linaje limpio"},
              {"kind": "probanza", "house": me, "text": "la probanza de Casa Aguirre no prueba limpieza: los testigos hablan de abuelos conversos"},
              {"kind": "probanza_start", "house": me, "text": "Casa Aguirre manda hacer probanza de limpieza de sangre"},
              {"kind": "death", "house": "Minas del Chocó", "text": "muere doña Ana Ruiz, de Minas del Chocó"},
              {"kind": "birth", "house": me, "text": "nace Inés Aguirre en la casa Casa Aguirre"}]
    politics = [{"kind": "paid_off", "lender": "Minas del Chocó", "borrower": me, "amount": 340.2, "how": "paid", "loan_kind": "loan"},
                {"kind": "paid", "lender": "Minas del Chocó", "borrower": me, "amount": 100, "how": "seized", "balance": 240.0, "loan_kind": "loan"},
                {"kind": "paid_off", "lender": me, "borrower": "Bodega Castillo", "amount": 55, "how": "repaid", "loan_kind": "loan"},
                {"kind": "gift", "frm": me, "to": "X", "amount": 5}]
    assert seat_sheets.happened(people, politics, me) == [
        "Murió don Diego. Hasta que su hijo Luis, de 12 años, cumpla la mayoría, lleva la casa el mayordomo.",
        "Murió don Diego. Hereda la casa su hijo Luis, de 22 años.",
        "La probanza de limpieza de tu casa salió bien: tus testigos juran un linaje limpio.",
        "La probanza de limpieza de tu casa salió mal: los testigos hablan de abuelos conversos.",
        "Nació Inés Aguirre en tu casa.",
        "Venció tu deuda con Minas del Chocó: pagaste 340 pesos y queda saldada.",
        "Pagaste 100 pesos de tu deuda con Minas del Chocó por embargo del Gobernador; aún debes 240 pesos.",
        "Bodega Castillo saldó su deuda contigo: esta vuelta te pagó 55 pesos."]
    assert seat_sheets.happened(None, None, me) == []
    works = [{"makes": "cloth", "ask": 6.8}, {"makes": "clothing", "ask": 30.0}, {"makes": None, "ask": None}]
    tasas = {"cloth": {"cap": 6.0, "until": 15}}
    line = "Tu precio de la tela (6,80 pesos) pasa de la tasa del Cabildo (6,00 pesos): en la plaza se vende a 6,00."
    assert seat_sheets.over_tasa(works, tasas, set(), me) == [line] and works[0]["over_tasa"] == line and "over_tasa" not in works[1]
    assert seat_sheets.over_tasa([{"makes": "cloth", "ask": 6.8}], tasas, {(me, "cloth")}, me) == []       # with leave to sell over it
    assert seat_sheets.over_tasa([{"makes": "cloth", "ask": 6.0}], tasas, set(), me) == []
