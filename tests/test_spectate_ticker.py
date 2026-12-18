"""What the stream and the run's record say of a house left with no building, and which world events reach the
ticker (c16-tracer 2026-12-17, docs/reviews/2026-12-17_c16-tracer_censos-seized-building.md, F1 and F2)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

pytest.importorskip("flask")
import golden                                # noqa: E402
from c1600.server import spectate            # noqa: E402
from c1600.sim.engine import SimEngine       # noqa: E402


def _ev(name, kind=None, text="x"):
    return {"name": name, "kind": kind, "description": text}


# ---------------------------------------------------------------------------- F2: the ticker
def test_one_kind_of_news_cannot_crowd_out_the_rest():
    events = [_ev("IMPORT", text="import {}".format(i)) for i in range(12)] + [
        _ev("CENSO", "censo", "taken"), _ev("CENSO", "seize", "seized"), _ev("CENSO", "sold", "sold")]
    lines = spectate.ticker(events)
    assert len(lines) == spectate.TICKER_LINES
    for said in ("taken", "seized", "sold"):
        assert any(said in line for line in lines), said
    assert sum("import" in line for line in lines) == spectate.TICKER_LINES - 3


def test_the_ticker_keeps_the_logs_order_and_drops_the_crowns_lines():
    events = [_ev("CENSO", "sold", "b"), _ev("CROWN", text="crown"), _ev("IMPORT", text="a")]
    assert [x.split(": ")[-1] for x in spectate.ticker(events)] == ["b", "a"]


def test_few_events_are_all_shown():
    events = [_ev("IMPORT", text="i{}".format(i)) for i in range(3)]
    assert len(spectate.ticker(events)) == 3


def test_a_long_line_is_cut_at_a_word_not_in_a_figure():
    text = "El Convento de San Francisco toma la calera que fue de Calera de la Bahía y la pregona en remate-12, " \
           "postura 233 pesos, cierra en la vuelta 172."
    line = spectate._clip(text)
    assert len(line) <= spectate.TICKER_CHARS and line.endswith("…")
    assert text.startswith(line[:-1]) and text[len(line) - 1] == " "
    assert spectate._clip("corto") == "corto"


# ---------------------------------------------------------------------------- F1: a house with no building
def test_a_house_with_no_building_is_not_shown_at_work():
    tl = {"turn": 5, "agents": [
        {"name": "Tejar de Turbaco", "agent_type": "industry", "buildings": [], "bankrupt": False},
        {"name": "Taller Moreau", "agent_type": "industry", "buildings": [{"type": "mill"}], "bankrupt": False},
        {"name": "La Casa Flamenca", "agent_type": "merchant", "bankrupt": False}]}
    errands = spectate._errands(tl)
    assert errands["Tejar de Turbaco"][2].startswith("sin edificio")
    assert errands["Taller Moreau"][2] == "trabaja en su casa"
    assert errands["La Casa Flamenca"][2] == "vigila el muelle"
    assert not spectate.no_building({"agent_type": "industry", "buildings": [], "bankrupt": True})


def test_the_runs_record_names_a_house_with_no_building(tmp_path):
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        h = next(a for a in e.agents if a.name == "Tejar de Turbaco")
        h.buildings.clear()
        p = tmp_path / "run.txt"
        e.export_txt(str(p))
    line = next(x for x in p.read_text(encoding="utf-8").splitlines() if "Tejar de Turbaco" in x and "[" in x)
    assert "no building" in line and "active" not in line
