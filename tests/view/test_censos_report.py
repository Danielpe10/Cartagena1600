"""The convent's book in the run's record: run.txt's final report and report.html's city tab (censos.report; c16-tracer
2026-12-17, docs/archive/reviews/2026-12/2026-12-17_c16-tracer_censos-seized-building.md, F4)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import golden                                # noqa: E402
from c1600.orders import agent_actions as aa  # noqa: E402
from c1600.sim import config                 # noqa: E402
from c1600.sim.engine import SimEngine       # noqa: E402
from c1600.systems import censos, obras      # noqa: E402

MILL_HOUSE = "Taller Moreau"                 # runs a telar, as in test_censos.py


def _book(turn, fund, lent, this_turn=None, open_censos=None, remates=None):
    t = dict(censos.CensoBook._blank(), **(this_turn or {}))
    oc = open_censos or {}
    return {"turn": turn, "censos": {
        "fund": fund, "lender": "Convento de San Francisco", "lent_out": lent, "open": len(oc),
        "in_arrears": sum(1 for c in oc.values() if c["arrears"] > 0.005), "censos": oc,
        "remates": remates or [], "turn": t}}


def test_no_book_no_report():
    assert censos.report([{"turn": 1}, {"turn": 2, "censos": None}]) is None
    assert censos.report_lines([{"turn": 1}]) == []


def test_the_report_sums_the_run_and_keeps_the_last_turns_book():
    c1 = {"house": "Taller Moreau", "place": "telar", "principal": 160.0, "arrears": 0.0, "arrears_turns": 0}
    c2 = {"house": "Tejar de Turbaco", "place": "tejar", "principal": 90.0, "arrears": 12.5, "arrears_turns": 3}
    rem = [{"id": 4, "place": "calera", "from": "Calera de la Bahía", "floor": 120.0, "closes": 30, "status": "open",
            "bids": 1, "next_cry": None},
           {"id": 5, "place": "horno", "from": "Horno de Ladrillo", "floor": 80.0, "closes": 22, "status": "idle",
            "bids": 0, "next_cry": 34}]
    log = [{"turn": 1},
           _book(2, 2840.0, 160.0, {"lent": 160.0}),
           _book(3, 2750.0, 250.0, {"lent": 90.0, "interest": 3.0, "clergy": 2.0, "works": 1.0, "seized": 1},
                 {"1": c1, "2": c2}, rem)]
    r = censos.report(log)
    assert r["turn"] == 3 and r["fund"] == 2750.0 and r["lent_out"] == 250.0 and r["in_arrears"] == 1
    assert r["totals"]["lent"] == 250.0 and r["totals"]["interest"] == 3.0 and r["totals"]["seized"] == 1
    assert [c["house"] for c in r["censos"]] == ["Tejar de Turbaco", "Taller Moreau"]      # the one in arrears first
    assert [p["turn"] for p in r["series"]] == [2, 3]
    text = "\n".join(censos.report_lines(log))
    assert "CONVENT (Convento de San Francisco)" in text and "fund=2750PoE" in text and "lent out=250PoE" in text
    assert "lent 250" in text and "Seized 1;" in text
    assert "remate-4" in text and "cried until turn 30, 1 bid" in text and "bids" not in text.split("remate-4")[1].split("\n")[0]
    assert "remate-5" in text and "cried again at turn 34" in text


@pytest.fixture()
def seized_world():
    """A world one turn on from the convent taking Taller Moreau's telar: the remate is open in the turn log."""
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        b = next(x for x in aa._find_agent(e, MILL_HOUSE).buildings if obras.place_of(x) == "telar")
        ok, msg = aa.apply(e, MILL_HOUSE, "CENSO telar 160", e.turn)
        assert ok, msg
        h = aa._find_agent(e, MILL_HOUSE)
        h.gold, h.bankrupt = -200.0, True
        e.censos.collect(e, e.turn)
        h.bankrupt, h.gold = False, 0.0
        assert b not in h.buildings
        e.run_turn()
        yield e


def test_run_txt_names_the_convent_and_the_building_it_holds(seized_world, tmp_path):
    e = seized_world
    r = censos.report(e.log)
    assert r is not None and r["remates"], "the seized telar should stand in an open remate"
    p = tmp_path / "run.txt"
    e.export_txt(str(p))
    text = p.read_text(encoding="utf-8")
    final = text.split("FINAL REPORT")[1]
    assert "CONVENT ({})".format(config.CENSO_LENDER) in final
    assert "remate-{}".format(r["remates"][0]["id"]) in final and MILL_HOUSE in final.split("CONVENT")[1]


def test_report_html_has_the_convents_card(seized_world):
    pytest.importorskip("matplotlib")
    from c1600.server.export_html import build_html
    e = seized_world
    r = censos.report(e.log)
    html = build_html(log=e.log, agents=e.agents, market=e.market, town=e.town, governor=e.governor)
    card = html.split("Censos del Convento")[1].split("<!-- /page-ciudad -->")[0]
    assert "remate-{}".format(r["remates"][0]["id"]) in card and MILL_HOUSE in card
    assert 'id="conventChart"' in card and "const CONVENT_SERIES = [" in html


def test_with_censos_off_the_reports_say_so_and_nothing_breaks(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "CENSOS_ON", False)
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        p = tmp_path / "run.txt"
        e.export_txt(str(p))
    assert "CONVENT" not in p.read_text(encoding="utf-8")
    pytest.importorskip("matplotlib")
    from c1600.server.export_html import build_html
    html = build_html(log=e.log, agents=e.agents, market=e.market, town=e.town, governor=e.governor)
    assert "Sin censos en esta partida." in html and "CONVENT_SERIES" not in html and "conventChart" not in html


def test_names_in_the_card_are_escaped():
    """A house or place name is shown as text in report.html, never read as markup (QA 2026-12-18, F2)."""
    pytest.importorskip("matplotlib")
    from c1600.server.export_html import _convent_card
    odd = "Casa <b>Ruiz</b> & Hijos"
    c = {"house": odd, "place": "telar", "principal": 90.0, "arrears": 4.0, "arrears_turns": 1}
    rem = [{"id": 7, "place": "<i>tejar</i>", "from": odd, "floor": 50.0, "closes": 9, "status": "open",
            "bids": 0, "next_cry": None}]
    card, script = _convent_card([_book(3, 2900.0, 90.0, None, {"1": c}, rem)])
    assert "<b>Ruiz</b>" not in card and "<i>tejar</i>" not in card
    assert card.count("Casa &lt;b&gt;Ruiz&lt;/b&gt; &amp; Hijos") == 2 and "&lt;i&gt;tejar&lt;/i&gt;" in card
    assert "4 sin pagar" in card and script.startswith("// ")
