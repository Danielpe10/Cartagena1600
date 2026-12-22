"""What the stream and the run's record say of a house left with no building, and which world events reach the
ticker (c16-tracer 2026-12-17, docs/archive/reviews/2026-12/2026-12-17_c16-tracer_censos-seized-building.md, F1 and F2)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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


# ---------------------------------------------------------------------------- F3: smoke where the building stands
class _B:
    def __init__(self, kind="mill"):
        self.building_type = kind


class _H:
    def __init__(self, name, *buildings):
        self.name, self.buildings = name, list(buildings)


class _Sim:
    def __init__(self, *houses):
        self.agents = list(houses)


def _logged(h, made=None):
    return {"name": h.name, "agent_type": "industry", "bankrupt": False,
            "buildings": [{"building_type": b.building_type, "production_this_turn": dict(made or {})}
                          for b in h.buildings]}


def test_a_building_that_changes_house_smokes_where_it_stood(monkeypatch):
    monkeypatch.setattr(spectate, "_homes", {"Tejar de Turbaco": (10, 10), "Compañía de Algodón": (40, 30)})
    monkeypatch.setattr(spectate, "_sites", spectate.weakref.WeakKeyDictionary())
    kiln = _B()
    seller, buyer = _H("Tejar de Turbaco", kiln), _H("Compañía de Algodón")
    sim = _Sim(seller, buyer)
    smoke = spectate._smoke([_logged(seller, {"fired_brick": 5})], {}, spectate._building_sites([_logged(seller)], sim))
    assert smoke[0]["at"] == [10, 10]
    seller.buildings.remove(kiln)                                # seized and sold at a remate: the buyer holds it now
    buyer.buildings.append(kiln)
    agents = [_logged(seller), _logged(buyer, {"fired_brick": 5})]
    smoke = spectate._smoke(agents, {}, spectate._building_sites(agents, sim))
    assert [(s["name"], s["at"]) for s in smoke] == [("Compañía de Algodón", [10, 10])]
    new = _B()                                                   # one the buyer founds itself stands at its own home
    buyer.buildings.insert(0, new)
    agents = [_logged(buyer)]
    agents[0]["buildings"][0]["production_this_turn"] = {"fired_brick": 9}
    smoke = spectate._smoke(agents, {}, spectate._building_sites(agents, sim))
    assert smoke[0]["at"] == [40, 30]


def test_a_house_the_sim_holds_otherwise_than_its_log_smokes_by_its_home(monkeypatch):
    monkeypatch.setattr(spectate, "_homes", {"Tejar de Turbaco": (10, 10)})
    monkeypatch.setattr(spectate, "_sites", spectate.weakref.WeakKeyDictionary())
    h = _H("Tejar de Turbaco", _B())
    logged = _logged(h, {"fired_brick": 5})
    logged["buildings"].append({"building_type": "workshop", "production_this_turn": {}})   # the log and the sim differ
    sites = spectate._building_sites([logged], _Sim(h))
    assert sites == {} and "at" not in spectate._smoke([logged], {}, sites)[0]
    assert spectate._building_sites([logged], None) == {}           # no sim at all: no sites, no error


def test_in_a_real_world_a_telar_sold_at_remate_keeps_its_site(monkeypatch):
    from c1600.orders import agent_actions as aa
    from c1600.systems import obras
    monkeypatch.setattr(spectate, "_homes", {})
    monkeypatch.setattr(spectate, "_sites", spectate.weakref.WeakKeyDictionary())
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        agents = e.log[-1]["agents"]
        spectate._assign_homes(agents)
        spectate._building_sites(agents, e)
        old, rich = aa._find_agent(e, "Taller Moreau"), aa._find_agent(e, "Minas del Chocó")
        telar = next(b for b in old.buildings if obras.place_of(b) == "telar")
        assert aa.apply(e, old.name, "CENSO telar 160", e.turn)[0]
        old.gold, old.bankrupt = -200.0, True
        e.censos.collect(e, e.turn)
        old.bankrupt, old.gold = False, 0.0
        r = e.censos.open_remates()[-1]
        rich.gold = 5000.0
        assert aa.apply(e, rich.name, "BID remate-{} {}".format(r["id"], int(r["floor"] + 1)), e.turn)[0]
        e.censos.step(e, r["closes"])
        assert telar in rich.buildings
        agents = [a.snapshot() for a in e.agents]
        sites = spectate._building_sites(agents, e)
    assert sites[rich.name][rich.buildings.index(telar)] == spectate._homes[old.name] != spectate._homes[rich.name]
