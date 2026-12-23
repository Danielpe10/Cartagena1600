"""The seat's sheets as data (docs/view/SEAT_UI_PLAN.md, stage S4): the family, the record with each house and the
books' projection reach the screen as figures to lay out, not as the brain's lines of text."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
pytest.importorskip("flask")
from c1600.server import seat_sheets         # noqa: E402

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
    assert f["head"] == {"name": "Sebastián", "age": 56, "temper": "especulador audaz"}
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
    assert rows["ofertas hechas"] == (3, 0) and rows["ofertas de la otra aceptadas"] == (0, 2)
    assert rows["regalos"] == (1, 0) and rows["votos en el Cabildo por la otra"] == (0, 5)
    assert rows["a new kind"] == (4, 0)                                # a count the sheet has no word for is still shown
    assert r["kin"] and r["deals"] == 3 and len(r["last"]) == 4
    assert r["last"][0] == {"turn": 8, "mine": True, "text": "hizo algo"} and r["last"][1]["mine"] is False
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
    assert r[2]["answer"] and r[2]["move"] == "…y los rivales lo bajan también" and r[2]["cash"] == -77 and r[2]["note"] == "a note"
    assert r[3]["move"].startswith("Subir el precio") and "raw_cotton" not in r[3]["move"]
    assert r[4]["move"] == "Tomar 4 brazos · sastrería" and r[4]["no"].startswith("sastrería: sus 3 brazos") and "cash" not in r[4]
    assert r[5]["move"] == "Despedir 4 brazos · molino de harina y de maíz largo" and r[5]["cash"] == 94   # a name wider than its column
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
