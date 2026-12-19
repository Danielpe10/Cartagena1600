"""What viewers read in the stream views' text: no raw good id, ledger account or bookkeeping left in it.

c16-qa, 2026-12-19 (pull request 115, finding 1): the cleaning added for studio QA of 2026-12-17 had no test; each of
these fails with its defect put back. The offline voice line's test is in tests/agents/test_offline_voice.py.
"""
import pytest


@pytest.fixture(scope="module")
def spectate():
    pytest.importorskip("flask")
    from c1600.server import spectate
    return spectate


def test_goods_named_in_spanish_and_at_said_as_a(spectate):
    line = spectate._goods_es("Vende 3 cut_timber @ 2.10 y tobacco_leaf")
    assert "cut_timber" not in line and "tobacco_leaf" not in line
    assert "madera" in line and " a 2.10" in line and "@" not in line


def test_no_del_before_a_good_named_in_spanish(spectate):
    line = spectate._goods_es("50% del tools robado; 20% del molasses")      # the pirates' line, fleet.py
    assert "del " not in line and "de herramientas" in line and "de melaza" in line


def test_goods_leave_other_text_alone(spectate):
    assert spectate._goods_es(None) is None
    assert spectate._goods_es("") == ""
    assert spectate._goods_es("Los molinos callan.") == "Los molinos callan."


def test_thoughts_refused_order_in_spanish(spectate):
    out = spectate._thoughts_es([{"name": "Casa X", "action_result": "refused: no molasses in store"}, "not a dict"])
    assert "molasses" not in out[0]["action_result"] and "melaza" in out[0]["action_result"]
    assert out[1] == "not a dict"


@pytest.mark.parametrize("party", ["TOWN", "MERCADO", "ENDOWMENT", "CROWN", "CORONA", "EXTERIOR", "CAMPO",
                                   "IMPORT", "STOCK", "FLOTA", "AGUADORES"])
def test_every_named_party_said_in_spanish(spectate, party):
    said = spectate._PARTY.get(party)
    assert said and said != party and not said.isupper()


def test_bookkeeping_kept_off_the_ticker(spectate):
    line = spectate._event_line({"name": "FLETE", "description": "Llega azúcar (costo 120, llega vuelta 3, spread 36%)"})
    assert "costo" not in line and "spread" not in line


def test_ticker_cut_after_the_goods_are_named(spectate):
    # Spanish names are longer than the ids ("tools" -> "herramientas"): cutting first let a line run past the ticker
    desc = ("tools " * 30).strip()
    line = spectate._event_line({"name": "EVENTO_X", "description": desc})
    assert "tools" not in line and len(line) <= spectate.TICKER_CHARS


def test_maracaibo_capitalised(spectate):
    assert "Maracaibo" in spectate._event_line({"name": "FLOTA_X", "description": "La flota sale para maracaibo"})



class _Brain:                                                  # a brain with one refused order, wired by nobody
    def thoughts_since(self, since=0):
        return [{"id": 1, "name": "Casa X", "action_result": "refused: no molasses in store"}]

    def status(self):
        return {}


def test_the_routes_send_the_cleaned_text(spectate, monkeypatch):
    # c16-qa, 2026-12-19 (round 3, finding C): the helpers are tested above; this checks the routes call them
    from flask import Flask
    from c1600.sim.engine import SimEngine
    sim = SimEngine(seed=1700)
    sim.run_turn()
    sim.log[-1]["trades"].append({"resource": "tools", "qty": 1e4, "price": 9.0, "buyer": "TOWN", "seller": "IMPORT"})   # the biggest: the six largest are shown
    monkeypatch.setattr(spectate, "_get_sim", lambda: sim)
    monkeypatch.setattr(spectate, "_brain", _Brain())
    app = Flask(__name__)
    app.register_blueprint(spectate.bp)
    c = app.test_client()
    state = c.get("/api/spectate/state").get_json()
    for t in state["trades"]:
        assert not str(t["buyer"]).isupper() and not str(t["seller"]).isupper(), t
    assert any(t["seller"] == "la importación" and t["good"] == "herramientas" for t in state["trades"])
    for got in (state, c.get("/api/spectate/thoughts").get_json()):
        assert "melaza" in got["thoughts"][0]["action_result"] and "molasses" not in got["thoughts"][0]["action_result"]
