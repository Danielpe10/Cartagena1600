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


def _depot_lots(log):
    """(good, qty, total PoE) for each DEPOT event of a turn."""
    import re
    out = []
    for ev in log["events"]:
        if isinstance(ev, dict) and ev.get("name") == "DEPOT":
            m = re.search(r"compró ([\d.]+) (\w+) .*\(total ([\d.]+) PoE\)", ev["description"])
            out.append((m.group(2), float(m.group(1)), float(m.group(3))))
    return out


def test_the_depot_spends_one_budget_per_turn():
    """Step 0b spends at most TOWN_DEPOT_TREASURY_SHARE of the treasury as it
    stood when the depot opened, over all its lots together (not per lot)."""
    e = SimEngine(seed=1700, verbose=False)
    after_depot = {}
    real_check = e.governor.health_check

    def health_check(*a, **kw):             # runs right after step 0b
        after_depot[e.turn] = e.governor.treasury
        return real_check(*a, **kw)

    e.governor.health_check = health_check
    binding = 0
    for _ in range(30):
        log = e.run_turn()
        lots = _depot_lots(log)
        spent = sum(c for _, _, c in lots)
        at_open = after_depot[log["turn"]] + spent
        budget = at_open * config.TOWN_DEPOT_TREASURY_SHARE
        assert spent <= budget + 0.05 * (len(lots) + 1), (log["turn"], spent, budget)
        assert abs(log["depot"]["spent"] - spent) <= 0.05 * (len(lots) + 1)
        binding += spent >= 0.95 * budget > 0
    assert binding, "the depot never reached its budget, so the test proves nothing"


# ── G4: the material gates ────────────────────────────────────────────────

import pytest
import buildings.housing as housing
from governor import _MATERIAL_SHORT_ES
from resources import building_inputs

NEW_GOODS = ("piedra", "cal", "teja")


def _tier(name):
    return next(t for t in housing.HOUSING_TIERS if t.name == name)


def _ready_to_build(monkeypatch, tier, stock):
    """A city that wants housing and has the fund for `tier` (the only tier the
    Governor may build), with the five depot goods at `stock`."""
    e = SimEngine(seed=1700, verbose=False)
    monkeypatch.setattr(housing, "HOUSING_TIERS", [tier])
    e.town.population = e.town.housing_capacity          # pop ratio 1.0
    e.governor.housing_build_fund = tier.construction_cost
    for g in config.TOWN_DEPOT_GOODS:
        e.town.endowment[g] = stock.get(g, 0.0)
    return e


def _act(e):
    report = e.governor.health_check(turn=1, agents=e.agents, market=e.market, town=e.town)
    return e.governor.act(report, e.town, directives=e.directives, market=e.market)


def test_every_tier_has_its_own_bill_of_materials():
    """A tier missing from GOV_HOUSING_MATERIAL_COSTS (or a misspelt good in it)
    would fall back to timber and brick, or stop requiring that good."""
    for tier in housing.HOUSING_TIERS:
        assert tier.name in config.GOV_HOUSING_MATERIAL_COSTS
        assert set(tier.materials) <= set(config.TOWN_DEPOT_GOODS)
    used = {g for t in housing.HOUSING_TIERS for g in t.materials}
    assert set(NEW_GOODS) <= used


@pytest.mark.parametrize("short", NEW_GOODS)
def test_a_tier_waits_when_any_one_new_material_is_short(monkeypatch, short):
    tier = _tier("casas_grandes")                        # needs all five goods
    need = tier.materials
    assert need.get(short, 0) > 0
    stock = dict(need, **{short: need[short] - 1})
    e = _ready_to_build(monkeypatch, tier, stock)
    cap = e.town.housing_capacity
    actions = _act(e)
    assert e.town.housing_capacity == cap, "built with a material short"
    for g in config.TOWN_DEPOT_GOODS:
        assert e.town.endowment[g] == stock.get(g, 0.0), f"{g} drawn by a deferred build"
    deferred = [a for a in actions if a.startswith(f"Construcción {tier.label} diferida")]
    assert len(deferred) == 1, actions
    assert _MATERIAL_SHORT_ES[short] in deferred[0] and f" {short} en depósito" in deferred[0]


@pytest.mark.parametrize("name", [t.name for t in housing.HOUSING_TIERS])
def test_a_build_draws_exactly_its_bill_of_materials(monkeypatch, name):
    tier = _tier(name)
    stock = {g: 100.0 for g in config.TOWN_DEPOT_GOODS}
    e = _ready_to_build(monkeypatch, tier, stock)
    cap = e.town.housing_capacity
    _act(e)
    assert e.town.housing_capacity == cap + tier.capacity_units
    drawn = {g: stock[g] - e.town.endowment[g] for g in config.TOWN_DEPOT_GOODS}
    assert drawn == {g: tier.materials.get(g, 0.0) for g in config.TOWN_DEPOT_GOODS}


def _after_depot(e):
    """Run one turn; return (inventories right after step 0b, the turn's DEPOT lots)."""
    seen = {}
    real_check = e.governor.health_check

    def health_check(*a, **kw):                          # runs right after step 0b
        seen.update({x.name: dict(x.inventory) for x in e.agents})
        return real_check(*a, **kw)

    e.governor.health_check = health_check
    log = e.run_turn()
    lots = []
    import re
    for ev in log["events"]:
        if isinstance(ev, dict) and ev.get("name") == "DEPOT":
            m = re.search(r"compró ([\d.]+) (\w+) de (.+) @", ev["description"])
            lots.append((m.group(2), m.group(3), float(m.group(1))))
    return seen, lots


def _house(e, word):
    return next(a for a in e.agents if word in a.name)


def test_the_depot_buys_each_new_good_from_a_house_that_holds_it():
    e = SimEngine(seed=1700, verbose=False)
    e.governor.treasury = 100_000.0                      # the budget never binds here
    for g in config.TOWN_DEPOT_GOODS:
        e.town.endowment[g] = 0.0
    holders = {"piedra": _house(e, "Cantera"), "cal": _house(e, "Calera"),
               "teja": _house(e, "Tejar")}
    for g, h in holders.items():
        h.inventory[g] = 10.0
    _, lots = _after_depot(e)
    for g, h in holders.items():
        bought = sum(q for good, who, q in lots if good == g and who == h.name)
        assert bought == pytest.approx(10.0), (g, h.name, lots)


def test_the_depot_never_buys_a_houses_own_inputs():
    """The Calera burns piedra into cal: the depot leaves its piedra alone."""
    e = SimEngine(seed=1700, verbose=False)
    e.governor.treasury = 100_000.0
    for g in config.TOWN_DEPOT_GOODS:
        e.town.endowment[g] = 0.0
    calera, cantera = _house(e, "Calera"), _house(e, "Cantera")
    calera.inventory["piedra"] = 30.0
    cantera.inventory["piedra"] = 30.0
    seen, lots = _after_depot(e)
    assert not [l for l in lots if l[1] == calera.name and l[0] == "piedra"]
    assert seen[calera.name]["piedra"] == 30.0
    assert any(l[1] == cantera.name and l[0] == "piedra" for l in lots)  # the control


def test_building_inputs_reads_the_recipe_of_the_buildings_good():
    e = SimEngine(seed=1700, verbose=False)
    (quarry,) = _house(e, "Cantera").buildings
    (kiln,) = _house(e, "Calera").buildings
    (tiles,) = _house(e, "Tejar").buildings
    assert building_inputs(quarry) == {}                 # a farm makes its good from nothing
    assert building_inputs(kiln) == {"piedra": 2}
    assert building_inputs(tiles) == {"clay": 2}


def test_the_depot_calls_its_sellers_from_a_rotating_start():
    """Daniel, 2026-12-04: the depot's one budget does not go by roster order. Each
    turn the call starts one holder further on, so with a budget that covers one lot
    the first lot goes to a different house turn after turn (in roster order it went
    to the Aserradero every time, and the quarry, lime kiln and tile works got what
    was left)."""
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    makers = {"cut_timber": _house(e, "Aserradero"), "fired_brick": _house(e, "Horno"),
              "piedra": _house(e, "Cantera"), "cal": _house(e, "Calera"), "teja": _house(e, "Tejar")}
    first = []
    for _ in range(10):
        for g, h in makers.items():
            h.inventory[g] = 10.0
            e.town.endowment[g] = 0.0
        e.governor.treasury = 30.0 / config.TOWN_DEPOT_TREASURY_SHARE   # about one lot a turn
        _, lots = _after_depot(e)
        if lots:
            first.append(lots[0][1])
    assert len(first) == 10
    assert len(set(first) & {h.name for h in makers.values()}) >= 4, first


def test_depot_call_order_rotates_over_the_holders_only():
    from engine import depot_call_order

    class H:
        def __init__(self, name, held, bankrupt=False):
            self.name, self.inventory, self.bankrupt = name, held, bankrupt
    a, b, c = H("a", {"piedra": 5}), H("b", {"teja": 2}), H("c", {"cal": 1})
    none, broke = H("x", {"grain": 9}), H("y", {"cal": 9}, bankrupt=True)
    roster = [a, none, b, broke, c]
    orders = [[h.name for h in depot_call_order(roster, t)] for t in range(3)]
    assert orders == [["a", "b", "c"], ["b", "c", "a"], ["c", "a", "b"]]
    assert depot_call_order(roster, 3) == depot_call_order(roster, 0)   # the turn alone decides
    assert depot_call_order([none], 7) == []
