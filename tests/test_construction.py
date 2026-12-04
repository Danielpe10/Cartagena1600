"""Construction goods: the royal depot (engine step 0b), the Governor's housing
materials and the houses that make piedra, cal and teja. Run:
python -m pytest tests/test_construction.py -q"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from engine import SimEngine


def test_houses_never_buy_the_depots_stock_from_the_reserve():
    """The treasury paid a house for the depot's stock; no house may buy it back
    from the reserve (and pay CAMPO for it). The Calera gets its piedra from the
    Cantera on the market instead, and money stays explained."""
    e = SimEngine(seed=1700, verbose=False)
    from_reserve, from_cantera, worst = [], 0.0, 0.0
    for _ in range(80):
        log = e.run_turn()
        worst = max(worst, abs(log["flows"]["unexplained"]))
        for tr in log["trades"]:
            if tr["resource"] in config.TOWN_DEPOT_GOODS and tr["seller"] == "TOWN":
                from_reserve.append((log["turn"], tr["buyer"], tr["resource"], tr["qty"]))
            if tr["resource"] == "piedra" and "Calera" in tr["buyer"] \
                    and "Cantera" in tr["seller"]:
                from_cantera += tr["qty"]
    assert from_reserve == []
    assert from_cantera > 0, "the Calera bought no piedra from the Cantera"
    assert worst <= 0.05


def test_ciudad_spawns_the_whole_default_roster():
    """Ciudad takes the default roster; it must reach the quarry, lime kiln and
    tile works (and the sawmill and brick kiln) at the tail of it."""
    e = SimEngine(seed=1700, scenario="ciudad", verbose=False)
    names = {a.name for a in e.agents}
    for house in ("Cantera de Tierrabomba", "Calera de la Bahía", "Tejar de Turbaco",
                  "Aserradero del Río", "Horno de Ladrillo"):
        assert house in names, f"{house} missing from the ciudad scenario"
