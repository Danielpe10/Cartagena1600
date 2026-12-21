"""Construction goods: the royal depot (engine step 0b), the Governor's housing
materials and the houses that make piedra, cal and teja. Run:
python -m pytest tests/core/test_construction.py -q"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
from c1600.sim.engine import SimEngine


def test_houses_never_buy_the_depots_stock_from_the_reserve():
    """The treasury paid a house for the depot's stock (Town.crown_stock); no house buys
    it back from the reserve. Houses may buy the countryside's units of those goods (its
    regen backstop) and pay CAMPO for them. Over a long run the Crown's units only grow by
    the depot's purchases and fall by the Governor's own draws, and money stays explained."""
    e = SimEngine(seed=1700, verbose=False)
    t = e.town
    drawn = {}
    real_draw = t.draw_for_crown

    def draw_for_crown(good, qty):
        drawn[good] = drawn.get(good, 0.0) + min(float(qty), t.crown_held(good))
        return real_draw(good, qty)
    t.draw_for_crown = draw_for_crown
    worst, sold_to_houses = 0.0, 0.0
    for _ in range(80):
        before = {g: t.crown_held(g) for g in config.TOWN_DEPOT_GOODS}
        drawn.clear()
        log = e.run_turn()
        worst = max(worst, abs(log["flows"]["unexplained"]))
        for g in config.TOWN_DEPOT_GOODS:
            depot_in = sum(q for gg, _who, q in _lots_by_seller(log) if gg == g)
            assert t.crown_held(g) >= before[g] + depot_in - drawn.get(g, 0.0) - 0.1, (log["turn"], g)   # the events round to 0.1
        sold_to_houses += sum(tr["qty"] for tr in log["trades"]
                              if tr["resource"] in config.TOWN_DEPOT_GOODS and tr["seller"] == "TOWN")
    assert worst <= 0.05
    assert sold_to_houses > 0, "houses bought none of the countryside's units"


def _lots_by_seller(log):
    """(good, seller, qty) for each DEPOT event of a turn."""
    import re
    out = []
    for ev in log["events"]:
        if isinstance(ev, dict) and ev.get("name") == "DEPOT":
            m = re.search(r"compró ([\d.]+) (\w+) de (.+) @", ev["description"])
            out.append((m.group(2), m.group(3), float(m.group(1))))
    return out


def test_a_house_buys_only_the_countrysides_units_of_a_depot_good_and_pays_campo():
    """Reserve of 50 cut_timber, 40 of them the Crown's: a house that wants 30 gets the
    countryside's 10, pays CAMPO for them, and the Crown's 40 stay."""
    from c1600.sim import ledger
    e = SimEngine(seed=1700, verbose=False)
    t = e.town
    t.endowment["cut_timber"] = 50.0
    t.crown_stock = {"cut_timber": 40.0}
    buyer = _house(e, "Horno")
    buyer.gold = 10_000.0
    buyer.desired_purchase = lambda r: 30.0 if r == "cut_timber" else 0.0
    book = ledger.Ledger()
    ledger.use(book)
    recs = e.market._fill_raw_buys(buyer, t, 1)
    got = sum(r.quantity for r in recs if r.resource == "cut_timber")
    assert got == pytest.approx(10.0)
    assert t.crown_held("cut_timber") == pytest.approx(40.0)
    assert t.endowment["cut_timber"] == pytest.approx(40.0)
    assert t.crown_sales == 0.0                     # nothing of the Crown's was sold
    price = next(r.price for r in recs if r.resource == "cut_timber")
    assert book.turn_out["CAMPO:reserve stock bought by houses"] == pytest.approx(-10.0 * price)


def test_the_depots_purchases_are_the_crowns_and_the_countryside_regenerates_beside_them():
    from c1600.systems.town import Town
    t = Town()
    g = "fired_brick"
    free = config.TOWN_DEPOT_GOODS[g] * config.TOWN_ENDOWMENT_CAP_TURNS
    t.crown_stock = {}
    t.endowment[g] = 30.0
    t.add_crown_stock(g, 30.0)                      # what the depot bought
    for _ in range(40):
        t.regenerate()
    assert t.crown_held(g) == pytest.approx(30.0)   # kept, never cut back
    assert t.countryside_held(g) == pytest.approx(free)
    assert t.for_sale(g) == pytest.approx(free)
    t.draw_for_crown(g, 35.0)                       # the Governor's housing: his own first
    assert t.crown_held(g) == pytest.approx(0.0)
    assert t.countryside_held(g) == pytest.approx(free - 5.0)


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
from c1600.buildings import housing
from c1600.systems.governor import _MATERIAL_SHORT_ES
from c1600.sim.resources import building_inputs

NEW_GOODS = ("piedra", "cal", "teja")


def _tier(name):
    return next(t for t in housing.HOUSING_TIERS if t.name == name)


def _ready_to_build(monkeypatch, tier, stock):
    """A city that wants housing and has the fund for `tier` (the only tier the
    Governor may build), with the five depot goods at `stock`. The dwellings' wear (E72), which
    draws from the depot before the build, is off: it has its own tests (test_building_demand.py)."""
    monkeypatch.setattr(config, "HOUSING_WEAR_RATE", 0.0)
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
    from c1600.sim.engine import depot_call_order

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


def _sawmill(e, workers, cut, logs):
    a = _house(e, "Aserradero")
    (b,) = a.buildings
    a.gold = 5_000.0
    b.workers, b._capacity_top, b._hire_lock = workers, 40, 0
    b._sold_out_streak = b._idle_streak = 0
    a.inventory["cut_timber"], a.inventory["timber_log"] = float(cut), float(logs)
    a.sold_last_turn = {}
    return b


def test_a_mill_with_unsold_stock_and_no_inputs_sheds_hands():
    """The Aserradero under the 1586 start hired up to 26 hands with 100+ cut_timber
    unsold and no logs, and failed. The hiring rule now looks at what it can use."""
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    b = _sawmill(e, workers=20, cut=100, logs=0)
    b.decide_hiring(e.town)
    assert b.workers < 20                                    # sheds the idle hands
    b = _sawmill(e, workers=20, cut=100, logs=200)           # inputs, but a glut: hires nobody
    b.decide_hiring(e.town)
    assert b.workers == 20
    b = _sawmill(e, workers=20, cut=0, logs=0)               # sold out, but no logs: hires nobody
    b.decide_hiring(e.town)
    assert b.workers == 20
    b = _sawmill(e, workers=20, cut=0, logs=200)             # the control: logs and no stock, it hires
    b.decide_hiring(e.town)
    assert b.workers > 20


def test_staffing_cap_holds_a_workshop_to_its_stock_and_inputs():
    e = SimEngine(seed=1700, scenario="cartagena_1600", verbose=False)
    from c1600.sim.resources import RECIPES
    ws = next(w for a in e.agents for w in getattr(a, "workshops", []) or [])
    fin = ws.chain.finished
    inputs = RECIPES[fin]["inputs"]
    ws.workers = 12
    for g in inputs:
        ws.inventory[g] = 0.0
    ws.inventory[fin] = 1_000.0
    assert ws.staffing_cap(fin, 30) < 12                     # glut and starved: shed
    for g, q in inputs.items():
        ws.inventory[g] = q * 100
    assert ws.staffing_cap(fin, 30) == 12                    # glut only: hold
    ws.inventory[fin] = 0.0
    assert ws.staffing_cap(fin, 30) == 30                    # neither: the rule's own target
