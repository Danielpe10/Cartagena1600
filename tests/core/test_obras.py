"""The book of works (obras.py): every building takes materials and time; condition and
material; REBUILD and REPAIR; the 1586 start by thirds; the royal depot keeps what it buys.
docs/core/REBUILDING_SYSTEM.md (branch art-ashes) (R1, R2) and docs/core/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes) §5a, §8."""
import copy, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import pytest
from c1600.sim import config
from c1600.systems import agua, obras
from c1600.orders import agent_actions as aa
from c1600.sim.engine import SimEngine
from c1600.houses.casa import Casa


@pytest.fixture(autouse=True)
def _no_player_licence(monkeypatch):
    """These tests are about the player's buildings, not their licence (tests/core/test_player_licence.py, E38)."""
    monkeypatch.setattr(config, "PLAYER_LICENCE_ON", False)


def _engine(seed=1700, start=False, monkeypatch=None):
    if monkeypatch is not None:
        monkeypatch.setattr(config, "START_1586_THIRDS", start)
    return SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")


def _workshop_house(e):
    """A live house with one workshop that made something last turn."""
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt and len(a.workshops) == 1 \
                and sum(a.workshops[0].production_this_turn.values()) > 0:
            return a, a.workshops[0]
    raise AssertionError("no producing workshop")


def _made(log, name, kind):
    me = next(a for a in log["agents"] if a.get("name") == name)
    b = next(x for x in me["buildings"] if x["building_type"] == kind)
    return sum((b.get("production_this_turn") or {}).values()), b


def _stock_materials(agent, kind, material, work="rebuild"):
    """Put a work's materials in the house's store, so it need not wait for the market."""
    for g, q in obras.plan(kind, material, work)["materials"].items():
        agent.inventory[g] = agent.inventory.get(g, 0.0) + q


# --------------------------------------------------------------------------- costs
def test_a_building_costs_what_it_cost_before_in_timber():
    """Calibration: materials at base prices + labour = BUILD_COST_SHARE x the old flat cost."""
    flat = {"farm": config.FARM_CONSTRUCTION_COST, "mill": config.MILL_CONSTRUCTION_COST,
            "workshop": config.WORKSHOP_CONSTRUCTION_COST, "bodega": config.BODEGA_CONSTRUCTION_COST}
    for kind, c in flat.items():
        for m in obras.MATERIALS:
            p = obras.plan(kind, m)
            assert obras.cost(p) == pytest.approx(c * config.BUILD_COST_SHARE[m], abs=0.01), (kind, m)
            assert p["turns"] == config.BUILD_TURNS[m] and p["labour"] > 0
        assert obras.cost(obras.plan(kind, "timber", "repair")) < 0.35 * c


# --------------------------------------------------------------------------- money and determinism
def test_money_only_moves_through_named_flows_with_works_on(monkeypatch):
    e = _engine(start=True, monkeypatch=monkeypatch)
    for _ in range(60):
        e.run_turn()
    worst = max(abs(log["flows"]["unexplained"]) for log in e.log)
    total = sum(abs(log["flows"]["unexplained"]) for log in e.log)
    assert worst < 1 and total < 5, (worst, total)
    assert e.obras.done > 0                                     # works were finished...
    labour = sum(v for log in e.log for k, v in log["flows"]["households"].items() if k.endswith(":works labour"))
    assert labour > 0                                           # ...and their hands were paid through the ledger


def test_same_seed_same_run_with_works_on(monkeypatch):
    def run():
        e = _engine(start=True, monkeypatch=monkeypatch)
        for _ in range(30):
            e.run_turn()
        return json.dumps([(l["city"], l["works"], l["market"]) for l in e.log], sort_keys=True), \
            round(sum(a.gold for a in e.agents), 4)
    assert run() == run()


def test_save_mid_work_load_and_run_on_equals_straight(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "WORKS_STALL_TURNS", 4)
    path = str(tmp_path / "works8.world")
    straight = _engine()
    # one house's works can never draw their materials, so a work is abandoned across the save
    stuck = next(a.name for a in straight.agents if isinstance(a, Casa)
                 and any(obras.condition_of(b) != "sound" for b in a.buildings))
    held = obras.held_for_works
    monkeypatch.setattr(obras, "held_for_works", lambda owner, good: 0.0 if owner.name == stuck else held(owner, good))
    for _ in range(20):
        straight.run_turn()
    e = _engine()
    for _ in range(8):           # works open, some stalled towards WORKS_STALL_TURNS
        e.run_turn()
    assert any(w["turns_left"] > 0 or any(q > 0 for q in w["needs"].values()) for w in e.obras.works)
    e.save(path)
    loaded = SimEngine.load(path)
    for _ in range(12):
        loaded.run_turn()
    assert json.dumps(loaded.log[8:], sort_keys=True, default=str) == json.dumps(straight.log[8:], sort_keys=True, default=str)
    assert any(ev.get("kind") == "work_abandoned" for l in straight.log[8:] for ev in l["events"])
    assert any(ev.get("kind") == "work_done" for l in straight.log[8:] for ev in l["events"])


# --------------------------------------------------------------------------- condition
def test_condition_scales_what_a_workshop_makes(monkeypatch):
    """From the same state: razed makes nothing, damaged REBUILD_DAMAGED_OUTPUT, sound all of it."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(5):
        e.run_turn()
    a, _ws = _workshop_house(e)
    made = {}
    for cond in ("sound", "damaged", "razed"):
        twin_a, market, town = copy.deepcopy((a, e.market, e.town))
        twin_a.workshops[0].condition = cond
        twin_a.workshops[0]._hire_lock = 99                    # the same hands in each case
        twin_a.inventory[twin_a.workshops[0].chain.intermediate] = 500.0     # and input enough for them
        twin_a.decide_turn(market, town, {})
        made[cond] = sum(twin_a.workshops[0].production_this_turn.values())
    assert made["sound"] > 0 and made["razed"] == 0
    assert made["damaged"] == pytest.approx(made["sound"] * config.REBUILD_DAMAGED_OUTPUT, abs=1.0)


def test_razed_makes_nothing_and_repaired_makes_its_full_amount_after(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(5):
        e.run_turn()
    a, ws = _workshop_house(e)
    name = a.name
    aa.PERSISTENT_HOUSES = {name}                               # the rule does not act for it
    try:
        # razed: nothing is made there
        ws.condition = "razed"
        log = e.run_turn()
        assert _made(log, name, "workshop")[0] == 0 and ws.workers == 0
        # damaged, then repaired: the work is done in one turn, and the turn after the
        # workshop makes what a twin world, where it was never damaged, makes that turn
        ws.condition = "damaged"
        for _ in range(3):
            e.run_turn()
        a.gold += 2000
        _stock_materials(a, "workshop", obras.material_of(ws), "repair")
        twin = copy.deepcopy(e)
        ok, msg = aa.apply(e, name, "REPAIR workshop", e.turn)
        assert ok, msg
        log = e.run_turn()
        assert any(ev.get("kind") == "work_done" and ev["house"] == name for ev in log["events"])
        assert ws.condition == "sound" and ws.work is None
        tw = next(x for x in twin.agents if x.name == name)
        tw.workshops[0].condition = "sound"                     # the twin: never damaged, no works
        twin.run_turn()
        made_after = _made(e.run_turn(), name, "workshop")[0]
        assert made_after > 0
        assert made_after == _made(twin.run_turn(), name, "workshop")[0]
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_a_new_building_is_not_in_service_until_its_work_is_done(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000
    pb = e.add_player_building("grain", "finisher", operating_budget=1500)
    agent = pb.agent
    assert agent.buildings == [] and len(e.obras.works) == 1
    w = e.obras.works[0]
    assert w["kind"] == "new" and w["target"] == "workshop" and w["material"] == config.BUILD_NEW_MATERIAL
    done_at = None
    for _ in range(40):
        log = e.run_turn()
        if any(ev.get("kind") == "work_done" and ev["house"] == agent.name for ev in log["events"]):
            done_at = e.turn
            break
        assert agent.buildings == []                            # not in service, makes nothing
        assert not any(sum(a.get("production_this_turn", {}).values()) for a in log["agents"] if a.get("name") == agent.name)
    assert done_at is not None and done_at >= config.BUILD_TURNS[config.BUILD_NEW_MATERIAL]
    assert len(agent.buildings) == 1 and agent.buildings[0].is_player_owned
    assert obras.condition_of(agent.buildings[0]) == "sound"


UI_DEFAULT_BUDGET = 200.0       # play_server.player_buy_building: body.get("budget", 200)


@pytest.mark.parametrize("start", [False, True])
@pytest.mark.parametrize("stage,kind", [("finisher", "workshop"), ("processor", "mill"), ("farm", "farm")])
def test_a_player_building_with_the_default_budget_comes_into_service(stage, kind, start, monkeypatch):
    """W4: the player pays the house the work's cost (base prices + labour) on top of the
    operating budget, inside the city, so the work is done and the building opens.
    With the 1586 start on (PR #12 note, finding 1) the rule houses' works bid the same
    ceiling for cut_timber; equal bids share a short offer, so the player's house, posted
    last, gets its part and the work is not abandoned."""
    e = _engine(start=start, monkeypatch=monkeypatch)
    e.add_player("Don Diego", "comerciante")
    work = obras.cost(obras.plan(kind, config.BUILD_NEW_MATERIAL, "new"))
    e.player.gold = work + UI_DEFAULT_BUDGET + 50
    money = e.money_stock()
    pb = e.add_player_building("maize" if stage == "farm" else "grain", stage, operating_budget=UI_DEFAULT_BUDGET)   # no farm grows wheat (E80, S4)
    agent = pb.agent
    assert e.player.gold == pytest.approx(50)                          # paid the work and the budget
    assert agent.gold == pytest.approx(work + UI_DEFAULT_BUDGET)       # ...to the building's house
    assert e.money_stock() == pytest.approx(money)                     # nothing left the city
    for _ in range(40):
        e.run_turn()
        if agent.buildings:
            break
    assert len(agent.buildings) == 1 and obras.condition_of(agent.buildings[0]) == "sound"
    assert not e.obras.of_owner(agent) and pb in e.player.buildings
    assert not any(ev.get("house") == agent.name for L in e.log for ev in L["events"] if ev.get("kind") == "work_abandoned")


def test_an_abandoned_player_building_is_wound_up_and_its_money_returned(monkeypatch):
    """PR #12 note, finding 1: when a player's new building's work is abandoned, the money
    left in its house goes back to the player (inside the city), the building leaves the
    player's list and worth, and the empty house leaves the roster."""
    e = _engine(start=True, monkeypatch=monkeypatch)
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000.0
    pb = e.add_player_building("grain", "finisher", operating_budget=UI_DEFAULT_BUDGET)
    house = pb.agent
    house.desired_purchase = lambda r: 0.0                  # it never gets a unit of timber
    monkeypatch.setattr(config, "WORKS_STALL_TURNS", 2)
    for _ in range(6):
        log = e.run_turn()
        if not e.obras.of_owner(house):
            break
    assert any(ev.get("kind") == "work_abandoned" and ev.get("house") == house.name for ev in log["events"])
    assert house.gold == 0.0 and house not in e.agents
    assert pb not in e.player.buildings
    assert e.player.gold == pytest.approx(5000.0 - pb_cost(e, pb) + _handed_back(log))
    assert e.player.to_dict()["net_worth"] == pytest.approx(e.player.gold)          # no building in the worth
    assert abs(log["flows"]["unexplained"]) < 1.0


def test_a_player_building_whose_house_goes_bankrupt_during_its_work_is_wound_up(monkeypatch):
    """QA 2026-12-04, finding 10 (Daniel, E33): a player's work abandoned for any reason is
    wound up, the bankrupt case included: the money and goods left in the house go back to
    the player, the building leaves the player's list and worth, the house leaves the roster."""
    e = _engine(monkeypatch=monkeypatch)
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000.0
    pb = e.add_player_building("grain", "finisher", operating_budget=UI_DEFAULT_BUDGET)
    house = pb.agent
    e.run_turn()
    assert e.obras.of_owner(house)                          # its work is open
    house.inventory["flour"] = house.inventory.get("flour", 0.0) + 7.0
    have = {g: q for g, q in house.inventory.items() if q > 0}
    before = {g: e.player.inventory.get(g, 0.0) for g in have}
    cash = house.gold
    house.bankrupt = True
    log = e.run_turn()
    assert any(ev.get("kind") == "work_abandoned" and ev.get("why") == "bankrupt" and ev.get("house") == house.name
               for ev in log["events"])
    assert any(ev.get("kind") == "player_work_wound_up" for ev in log["events"])
    assert house not in e.agents and pb not in e.player.buildings
    assert house.gold == 0.0 and not any(q > 0 for q in house.inventory.values())
    for g, q in have.items():
        assert e.player.inventory.get(g, 0.0) == pytest.approx(before[g] + q)
    assert _handed_back(log) == pytest.approx(max(0.0, cash), abs=1.0)
    assert abs(log["flows"]["unexplained"]) < 1.0


def pb_cost(e, pb):
    return obras.cost(obras.plan("workshop", config.BUILD_NEW_MATERIAL, "new")) + UI_DEFAULT_BUDGET


def _handed_back(log):
    import re
    ev = next(ev for ev in log["events"] if ev.get("kind") == "player_work_wound_up")
    return float(re.search(r"recupera (\d+)", ev["description"]).group(1))


def test_a_player_building_the_player_cannot_pay_for_is_refused(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    e.add_player("Don Diego", "comerciante")
    work = obras.cost(obras.plan("workshop", config.BUILD_NEW_MATERIAL, "new"))
    e.player.gold = work + UI_DEFAULT_BUDGET - 1                       # short of the work + the budget
    n = len(e.agents)
    with pytest.raises(ValueError):
        e.add_player_building("grain", "finisher", operating_budget=UI_DEFAULT_BUDGET)
    assert e.player.gold == pytest.approx(work + UI_DEFAULT_BUDGET - 1) and len(e.agents) == n
    assert not e.obras.works and not e.player.buildings
    with pytest.raises(ValueError):                                     # a stage that does not exist costs nothing
        e.add_player_building("grain", "integrated", operating_budget=UI_DEFAULT_BUDGET)
    assert e.player.gold == pytest.approx(work + UI_DEFAULT_BUDGET - 1)


# --------------------------------------------------------------------------- verbs and gates
def test_rebuild_and_repair_gates(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    aa.PERSISTENT_HOUSES = {a.name}
    try:
        assert aa.parse_action("REBUILD taller piedra") == {"verb": "REBUILD", "where": "workshop", "material": "stone"}
        assert aa.parse_action("REPAIR mill") == {"verb": "REPAIR", "where": "mill"}
        assert aa.parse_action("REBUILD mill") is None
        assert aa.order_from_json({"verb": "REBUILD", "where": "mill", "material": "thatch"})[0] == \
            {"verb": "REBUILD", "where": "mill", "material": "thatch"}
        assert aa.order_from_json({"verb": "REBUILD", "where": "mill"})[0] is None
        r = aa.apply_order(e, a.name, {"verb": "REPAIR", "where": "workshop"}, e.turn)
        assert not r["applied"] and r["gate"] == "standing"         # it is sound: nothing to repair
        r = aa.apply_order(e, a.name, {"verb": "REBUILD", "where": "workshop", "material": obras.material_of(ws)}, e.turn)
        assert not r["applied"] and r["gate"] == "legality"         # already sound in that material
        r = aa.apply_order(e, a.name, {"verb": "REBUILD", "where": "bodega", "material": "stone"}, e.turn)
        assert not r["applied"] and r["gate"] == "standing"         # it owns no bodega
        gold = a.gold
        a.gold = 1.0
        ws.condition = "damaged"
        r = aa.apply_order(e, a.name, {"verb": "REPAIR", "where": "workshop"}, e.turn)
        assert not r["applied"] and r["gate"] == "means"
        a.gold = gold
        prev = aa.preview(e, a.name, [{"verb": "REPAIR", "where": "workshop"}], e.turn)
        assert prev[0]["applied"] and not e.obras.works                # a preview opens nothing
        r = aa.apply_order(e, a.name, {"verb": "REPAIR", "where": "workshop"}, e.turn)
        assert r["applied"] and r["text"] == "REPAIR " + obras.place_of(ws) and len(e.obras.works) == 1
        # the turns are the work's own, with its materials in hand: the line promises no date (Daniel, 2026-12-27)
        assert "1 vuelta de obra con los materiales en mano (" in r["message"], r["message"]
        r = aa.apply_order(e, a.name, {"verb": "REBUILD", "where": "workshop", "material": "stone"}, e.turn)
        assert not r["applied"] and r["gate"] == "rate"             # one work per building
        assert any("REBUILD" in l or "Buildings:" in l for l in aa.orders_open(e, a.name)["help"])
    finally:
        aa.PERSISTENT_HOUSES = set()


class _OrderBook:
    """Stands in for the market: keeps the buy orders a house posts."""
    _PRICE_CEIL_MULT: dict = {}

    def __init__(self):
        self.orders = {}

    def post_buy_order(self, buyer_id, buyer_name, good, quantity, max_price, is_persistent=False):
        self.orders[good] = self.orders.get(good, 0.0) + quantity


def _only_works_buy(a):
    """Every building of the house razed: it buys nothing for production, only for its works."""
    for b in a.buildings:
        b.condition = "razed"


@pytest.mark.parametrize("gold", [100.0, 255.0, 600.0, 5000.0])
def test_works_buy_orders_together_stay_under_one_cash_cap(gold, monkeypatch):
    """W2: the cash share is one cap over every good of the house's open works, not one per good."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    _only_works_buy(a)
    for g in obras.plan("workshop", "stone")["materials"]:
        a.inventory[g] = 0.0
    e.obras.open(a, ws, "rebuild", "stone", e.turn)        # 5 goods, about 1,050 at base prices
    a.gold = gold
    book = _OrderBook()
    a.post_buy_orders(book)
    value = sum(q * obras.base_price(g) for g, q in book.orders.items())
    cap = gold * config.WORKS_MATERIAL_CASH_SHARE
    assert value <= cap + 0.01, (value, cap)
    need = sum(q * obras.base_price(g) for g, q in obras.plan("workshop", "stone")["materials"].items())
    assert value == pytest.approx(min(cap, need), rel=1e-6)   # the whole cap is used, shared by value
    assert set(book.orders) == set(obras.plan("workshop", "stone")["materials"])


@pytest.mark.parametrize("text,want", [
    ("REBUILD mill stone",            {"verb": "REBUILD", "where": "mill", "material": "stone"}),
    ("rebuild taller piedra",         {"verb": "REBUILD", "where": "workshop", "material": "stone"}),
    ("REBUILD taller cal y canto",    {"verb": "REBUILD", "where": "workshop", "material": "stone"}),
    ("Rebuild  Almacén   madera",     {"verb": "REBUILD", "where": "bodega", "material": "timber"}),
    ("**REBUILD finca paja**",        {"verb": "REBUILD", "where": "farm", "material": "thatch"}),
    ("REPAIR mill",                   {"verb": "REPAIR", "where": "mill"}),
    ("repair molino",                 {"verb": "REPAIR", "where": "mill"}),
])
def test_works_orders_parse_in_their_exact_form(text, want):
    assert aa.parse_action(text) == want


@pytest.mark.parametrize("text", [
    "REBUILD farm mill stone",        # a second building
    "REBUILD mill stone thatch",      # a second material
    "REBUILD mill stone please",      # a leftover word
    "REBUILD the mill stone",         # a leftover word before
    "REBUILD stone mill",             # material before building
    "REBUILD mill",                   # no material
    "REBUILD mill granite",           # no such material
    "REBUILD cal y canto",            # no building
    "REPAIR mill stone",              # REPAIR takes no material
    "REPAIR mill extra words",        # leftover words
    "REPAIR farm mill",               # a second building
    "REPAIR",                         # nothing
])
def test_works_orders_refuse_extra_or_conflicting_words(text):
    assert aa.parse_action(text) is None


def test_works_json_orders_take_exact_fields():
    ok = lambda o: aa.order_from_json(o)[0]
    assert ok({"verb": "REBUILD", "where": "Taller", "material": "cal y canto"}) == \
        {"verb": "REBUILD", "where": "workshop", "material": "stone"}
    assert ok({"verb": "repair", "where": "molino"}) == {"verb": "REPAIR", "where": "mill"}
    order, err = aa.order_from_json({"verb": "REPAIR", "where": "mill", "material": "granite"})
    assert order is None and "material" in err                      # REPAIR names no material
    assert ok({"verb": "REPAIR", "where": "mill", "material": "stone"}) is None
    assert ok({"verb": "REBUILD", "where": "mill stone", "material": "stone"}) is None
    assert ok({"verb": "REBUILD", "where": "mill", "material": "stone thatch"}) is None


def test_rule_houses_repair_first_and_pick_material_by_cash(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    ws.condition = "razed"
    farm_or_mill = next((b for b in a.buildings if b is not ws and obras.kind_of(b) in ("farm", "mill")), None)
    if farm_or_mill is not None:
        farm_or_mill.condition = "damaged"
    a.gold = 50_000
    obras.rule_houses(e, e.turn)
    w = a.open_works[0]
    if farm_or_mill is not None:
        assert w["kind"] == "repair" and w["_building"] is farm_or_mill      # repair what produces, first
    else:
        assert w["kind"] == "rebuild" and w["material"] == "stone"           # rich: stone
    assert obras.rule_material(a, "workshop") == "stone"
    a.gold = 200
    assert obras.rule_material(a, "workshop") == "thatch"                    # poor: thatch


# --------------------------------------------------------------------------- labour waits
def _work_on_a_razed_workshop(monkeypatch, material="timber"):
    """A house with a razed workshop and a work open on it; nothing in its store for the work."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    ws.condition = "razed"
    for g in obras.plan("workshop", material)["materials"]:
        a.inventory[g] = 0.0
    w = e.obras.open(a, ws, "rebuild", material, e.turn)
    return e, a, ws, w


def _advance(e, a):
    """One turn of the book alone: returns the labour paid to the construction stratum."""
    before = a.gold
    e.obras.advance(e, e.turn + 1, {"events": []})
    e.turn += 1
    return before - a.gold


def test_labour_waits_for_cash(monkeypatch):
    """W6: materials all in, but the owner cannot pay a turn's labour: the turn is not done
    and the house's gold never goes below zero."""
    e, a, ws, w = _work_on_a_razed_workshop(monkeypatch)
    _stock_materials(a, "workshop", "timber")
    pay = w["labour"] / w["turns"]
    a.gold = pay * 0.5
    for _ in range(3):
        paid = _advance(e, a)
        assert paid == 0 and w["turns_left"] == w["turns"]
        assert a.gold == pytest.approx(pay * 0.5) and a.gold >= 0
    assert all(q == 0 for q in w["needs"].values())             # the materials did come in
    a.gold = pay * 3                                             # cash: the work goes on
    assert _advance(e, a) == pytest.approx(pay) and w["turns_left"] == w["turns"] - 1


def test_labour_waits_for_materials(monkeypatch):
    """W6: plenty of cash, but a turn of work is done only when the materials in hand keep
    pace with it: none in, no labour; half in (of two turns), one turn and no more."""
    e, a, ws, w = _work_on_a_razed_workshop(monkeypatch)
    assert w["turns"] == 2
    a.gold = 10_000
    for _ in range(2):
        assert _advance(e, a) == 0 and w["turns_left"] == 2   # nothing in: no labour paid
    for g, q in obras.plan("workshop", "timber")["materials"].items():
        a.inventory[g] = q / 2.0                                 # half of each good
    pay = w["labour"] / w["turns"]
    assert _advance(e, a) == pytest.approx(pay) and w["turns_left"] == 1
    for _ in range(2):
        assert _advance(e, a) == 0 and w["turns_left"] == 1   # the second half is not in
    _stock_materials(a, "workshop", "timber")
    assert _advance(e, a) == pytest.approx(pay) and ws.work is None and ws.condition == "sound"


# --------------------------------------------------------------------------- stalled works
def _no_materials_to_be_had(a, monkeypatch, kind="workshop", material="stone"):
    """The house can buy none of a work's materials and holds none: the work cannot advance."""
    monkeypatch.setattr(obras, "want", lambda owner, good: 0.0)
    for g in obras.plan(kind, material)["materials"]:
        a.inventory[g] = 0.0


def _abandoned(log, name):
    return [ev for ev in log["events"] if ev.get("kind") == "work_abandoned" and ev["house"] == name]


def test_a_stalled_work_is_abandoned_after_works_stall_turns(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    aa.PERSISTENT_HOUSES = {a.name}                             # the rule does not act for it
    try:
        ws.condition = "razed"
        _no_materials_to_be_had(a, monkeypatch)
        a.gold += 5000
        ok, msg = aa.apply(e, a.name, "REBUILD workshop stone", e.turn)
        assert ok, msg
        w = ws.work
        opened = e.turn
        for _ in range(config.WORKS_STALL_TURNS - 1):
            log = e.run_turn()
            assert ws.work is w and w in e.obras.works and not _abandoned(log, a.name)
        log = e.run_turn()
        ev = _abandoned(log, a.name)
        assert ev and ev[0]["why"] == "stalled" and log["turn"] - opened == config.WORKS_STALL_TURNS
        assert ws.work is None and w not in e.obras.works and w not in a.open_works
        assert ws.condition == "razed"                          # the building keeps what it had
        assert e.obras.abandoned == 1
        assert max(abs(l["flows"]["unexplained"]) for l in e.log) < 1   # no money from nowhere
        # the building can take a new work, after the cool-down
        assert not aa.apply(e, a.name, "REBUILD workshop thatch", e.turn)[0]
        ok, msg = aa.apply(e, a.name, "REBUILD workshop thatch", e.turn + config.WORKS_ABANDON_COOLDOWN_TURNS)
        assert ok, msg
        assert ws.work is not None and ws.work["material"] == "thatch"
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_a_bankrupt_owners_work_is_abandoned(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    ws.condition = "damaged"
    a.gold += 2000
    e.obras.open(a, ws, "repair", obras.material_of(ws), e.turn)
    gold = a.gold
    a.bankrupt = True
    log = e.run_turn()
    ev = _abandoned(log, a.name)
    assert ev and ev[0]["why"] == "bankrupt"
    assert ws.work is None and not a.open_works and not e.obras.of_owner(a)
    assert ws.condition == "damaged" and a.gold <= gold          # nothing paid back


def test_an_abandoned_new_building_never_comes_into_service(monkeypatch):
    from c1600.buildings.workshop import Workshop
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    n = len(a.buildings)
    _no_materials_to_be_had(a, monkeypatch, "workshop", "timber")
    new = Workshop(chain=ws.chain)
    e.obras.open(a, new, "new", "timber", e.turn)
    for _ in range(config.WORKS_STALL_TURNS + 1):
        e.run_turn()
    assert new.work is None and not e.obras.pending_new(a)
    assert new not in a.buildings and len(a.buildings) == n


def test_rule_houses_build_cheaper_after_an_abandoned_work(monkeypatch):
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    for b in a.buildings:
        b.condition = "sound"
    ws.condition = "razed"
    a.gold = 50_000                                             # rich: stone, unless stone was given up
    _no_materials_to_be_had(a, monkeypatch)
    obras.rule_houses(e, e.turn)
    assert ws.work["material"] == "stone"
    for _ in range(config.WORKS_STALL_TURNS + 1):
        if ws.work is None:
            break
        e.obras.advance(e, e.turn + 1, {"events": []})
        e.turn += 1
    assert ws.work is None and ws.works_abandoned == "stone"
    a.gold = 50_000
    obras.rule_houses(e, e.turn)
    assert ws.work is None                                      # the cool-down after an abandoned work
    e.turn += config.WORKS_ABANDON_COOLDOWN_TURNS
    obras.rule_houses(e, e.turn)
    assert ws.work is not None and ws.work["material"] == "timber"


def test_after_an_abandoned_repair_the_building_waits_before_another_work(monkeypatch):
    """PR #12 note, finding 5: a stalled repair was reopened at once and abandoned again.
    After an abandonment the building takes no new work for WORKS_ABANDON_COOLDOWN_TURNS:
    rule-driven houses wait, an agent's REPAIR is refused with the turn it may try again."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    for b in a.buildings:
        b.condition = "sound"
    ws.condition = "damaged"
    a.gold = 50_000
    _no_materials_to_be_had(a, monkeypatch, material=obras.material_of(ws))
    for g in obras.plan("workshop", obras.material_of(ws), "repair")["materials"]:
        a.inventory[g] = 0.0
    obras.rule_houses(e, e.turn)
    assert ws.work is not None and ws.work["kind"] == "repair"
    for _ in range(config.WORKS_STALL_TURNS + 1):
        if ws.work is None:
            break
        e.turn += 1
        e.obras.advance(e, e.turn, {"events": []})
    assert ws.work is None and obras.condition_of(ws) == "damaged"
    abandoned_at = e.turn
    for k in range(1, config.WORKS_ABANDON_COOLDOWN_TURNS):
        obras.rule_houses(e, abandoned_at + k)                  # rule-driven: it waits
        assert ws.work is None
        ok, msg = aa.apply(e, a.name, "REPAIR workshop", abandoned_at + k)
        assert not ok and aa.last_decision["gate"] == "rate"
        assert "vuelta {}".format(abandoned_at + config.WORKS_ABANDON_COOLDOWN_TURNS) in msg
    obras.rule_houses(e, abandoned_at + config.WORKS_ABANDON_COOLDOWN_TURNS)
    assert ws.work is not None and ws.work["kind"] == "repair"   # and then it may try again


# --------------------------------------------------------------------------- the 1586 start
def test_the_1586_start_spares_only_the_producers_of_building_materials(monkeypatch):
    """Daniel, 2026-12-04: the farms and mills of the timber, masonry, stone and tile
    chains are spared (the city rebuilds with what they make); so are the cisterns, stone
    tanks that do not burn (E51). Every other farm takes the thirds like the town's buildings."""
    assert config.START_1586_SPARED_KINDS == ()
    for seed in (1700, 42):
        e = _engine(seed=seed, start=True, monkeypatch=monkeypatch)
        every = [b for a in e.agents for b in getattr(a, "buildings", [])]
        chain = lambda b: getattr(getattr(b, "chain", None), "name", None)
        spared = [b for b in every if obras.spared_1586(b)]
        assert spared and all(chain(b) in config.START_1586_SPARED_CHAINS or agua.is_cistern(b) for b in spared)
        assert {chain(b) for b in spared if obras.kind_of(b) == "mill"} >= set(config.START_1586_SPARED_CHAINS)
        assert all(obras.condition_of(b) == "sound" for b in spared)
        other_farms = [b for b in every if obras.kind_of(b) == "farm" and chain(b) not in config.START_1586_SPARED_CHAINS
                       and not agua.is_cistern(b)]
        assert other_farms and not any(obras.spared_1586(b) for b in other_farms)
        assert any(obras.condition_of(b) != "sound" for b in other_farms)    # farms take the thirds now


@pytest.mark.parametrize("seed", [1700, 42])
def test_the_1586_start_by_thirds(seed, monkeypatch):
    e = _engine(seed=seed, start=True, monkeypatch=monkeypatch)
    every = [b for a in e.agents for b in getattr(a, "buildings", [])]
    assert all(obras.condition_of(b) == "sound" for b in every if obras.spared_1586(b))    # outside the town
    blds = [b for b in every if not obras.spared_1586(b)]
    n = len(blds)
    for cond in obras.CONDITIONS:
        k = sum(1 for b in blds if obras.condition_of(b) == cond)
        assert abs(k - n / 3.0) <= 1.0, (cond, k, n)
    assert all(b.workers == 0 for b in blds if obras.condition_of(b) == "razed")
    razed = sum(1 for b in blds if obras.condition_of(b) == "razed")
    log = e.run_turn()
    assert sum(1 for ev in log["events"] if ev.get("kind") == "razed") == razed       # each one told, on turn 1
    assert 0.0 < log["city"]["rebuilt_share"] < 1.0


def test_a_razed_bodega_stores_nothing_hires_nobody_and_earns_nothing(monkeypatch):
    """W5: with the 1586 start on, a bodega drawn razed holds no stock, has no dock workers
    or clerks, pays no wages and takes no fees; a damaged one keeps working."""
    for seed in (11, 42, 1700, 7, 3, 5, 13, 21):
        e = _engine(seed=seed, start=True, monkeypatch=monkeypatch)
        razed = [b for b in e.bodegas if obras.condition_of(b) == "razed"]
        if razed:
            break
    assert razed, "no seed drew a razed bodega"
    bod = razed[0]
    other = next(b for b in e.bodegas if b is not bod)
    other.condition = "damaged"
    aa.PERSISTENT_HOUSES = {bod.owner.name}                     # it is not rebuilt while we watch
    try:
        for _ in range(4):
            e.run_turn()
            assert obras.condition_of(bod) == "razed" and bod.capacity_free == 0 and bod.capacity_used == 0
            assert bod.dock_workers == 0 and bod.clerk_count == 0
            assert bod.labour_cost == 0 and bod.paper_needed == 0 and bod.storage_income == 0
            assert bod.desired_purchase("paper_bundle") == 0
        a = next(x for x in e.agents if isinstance(x, Casa) and not x.bodegas_owned and not x.bankrupt)
        a.inventory["grain"] = a.inventory.get("grain", 0.0) + 50
        assert bod.deposit(a.id, a.name, "grain", 50, a.inventory) == 0    # it takes nothing in
        assert other.dock_workers > 0 and other.clerk_count > 0 and other.labour_cost > 0   # damaged: works
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_stone_is_razed_at_least_as_often_as_thatch():
    """History (Daniel): two thirds of the 248 houses burned or pulled down in 1586 were
    of stone and tile, so stone is not spared: a stone building is razed more often than
    a thatch or timber one, and the razed hold more stone than the stock does."""
    seen = {m: [0, 0] for m in obras.MATERIALS}
    old = config.START_1586_THIRDS
    config.START_1586_THIRDS = True
    try:
        for seed in range(1, 13):
            e = SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")
            for b in (b for a in e.agents for b in getattr(a, "buildings", []) if not obras.spared_1586(b)):
                seen[obras.material_of(b)][0] += obras.condition_of(b) == "razed"
                seen[obras.material_of(b)][1] += 1
    finally:
        config.START_1586_THIRDS = old
    rate = {m: r / n for m, (r, n) in seen.items() if n}
    assert rate["stone"] >= rate["thatch"] and rate["stone"] >= rate["timber"], rate
    razed = sum(r for r, _ in seen.values())
    stock = sum(n for _, n in seen.values())
    assert seen["stone"][0] / razed > 1.3 * seen["stone"][1] / stock, seen


def test_about_two_thirds_of_the_razed_are_stone_and_farms_and_producers_keep_their_material(monkeypatch):
    """Daniel, 2026-12-04 (E32; QA finding 7a): the houses' own town buildings round the Plaza
    start mostly stone and tile, so about two thirds of the razed are stone (the governor's count
    of 1586). Farms and the spared producers of building materials keep their materials."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    for scenario in ("cartagena_1600", "default"):
        razed = stone = 0
        for seed in range(1, 13):
            e = SimEngine(seed=seed, verbose=False, scenario=scenario)
            monkeypatch.setattr(config, "START_1586_THIRDS", False)
            plain = SimEngine(seed=seed, verbose=False, scenario=scenario)
            monkeypatch.setattr(config, "START_1586_THIRDS", True)
            mine = [b for a in e.agents for b in getattr(a, "buildings", [])]
            was = [b for a in plain.agents for b in getattr(a, "buildings", [])]
            assert len(mine) == len(was)
            for b, b0 in zip(mine, was):
                if obras.spared_1586(b):
                    assert obras.material_of(b) == obras.material_of(b0)          # the producers and the cisterns keep theirs
                elif obras.kind_of(b) == "farm":
                    assert obras.material_of(b) != "stone"                        # farms stay thatch and timber
                if obras.condition_of(b) == "razed":
                    razed += 1
                    stone += obras.material_of(b) == "stone"
        assert 0.55 <= stone / razed <= 0.80, (scenario, stone, razed)


def test_the_start_is_off_by_default_and_moves_nothing():
    assert config.START_1586_THIRDS is False
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    assert obras.rebuilt_share(e.agents) == 1.0                     # nothing razed or damaged at the start
    log = e.run_turn()
    # Ordinary wear may still land on turn 1 (a thatch roof, WORN): only a worn building may be other than sound.
    worn = {ev.get("house") for ev in log.get("events") or [] if ev.get("kind") == "worn"}
    assert log["works"] == [] and all(a["name"] in worn or all(x["condition"] == "sound" for x in a.get("buildings") or [])
                                      for a in log["agents"])
    b = next(x for a in log["agents"] if a["name"] not in worn for x in a.get("buildings") or [])
    assert b["condition"] == "sound" and b["material"] in obras.MATERIALS and b["works"] is None


# --------------------------------------------------------------------------- the depot
def test_the_reserve_keeps_what_the_depot_bought():
    from c1600.systems.town import Town
    t = Town(population=8000)
    for good, regen in config.TOWN_DEPOT_GOODS.items():
        t.endowment[good] = t.depot_cap(good)              # filled by the depot to its cap
    t.regenerate()
    for good, regen in config.TOWN_DEPOT_GOODS.items():
        assert t.endowment[good] == t.depot_cap(good)       # nothing cut back, nothing added
        assert t.depot_cap(good) > regen * config.TOWN_ENDOWMENT_CAP_TURNS
        t.endowment[good] = 0.0
    t.regenerate()
    for good, regen in config.TOWN_DEPOT_GOODS.items():
        assert t.endowment[good] == regen                   # the free backstop still flows when low


def test_every_housing_tier_fits_under_the_depot_cap():
    """The reserve can hold a whole bill of each housing tier (Casas Grandes: 40 fired_brick)."""
    from c1600.systems.town import Town
    t = Town(population=8000)
    for tier, bill in config.GOV_HOUSING_MATERIAL_COSTS.items():
        for good, qty in bill.items():
            assert good in config.TOWN_DEPOT_GOODS, (tier, good)
            assert t.depot_cap(good) >= qty, (tier, good, qty, t.depot_cap(good))
    assert t.depot_cap("fired_brick") >= config.GOV_HOUSING_BRICK_CASAS_GRANDES
    assert t.depot_cap("grain") == 0.0                         # not a depot good


# --------------------------------------------------------------------------- works and the house's own inputs
def _calera(e):
    """The house whose mill burns piedra into cal."""
    from c1600.sim.resources import building_inputs
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt:
            m = next((b for b in a.buildings if "piedra" in building_inputs(b)), None)
            if m is not None:
                return a, m
    raise AssertionError("no calera")


def test_a_work_leaves_the_houses_production_inputs_alone(monkeypatch):
    """8a: a Calera rebuilding in stone neither counts nor draws the piedra its kiln burns
    in a turn; only what it holds above that goes into the work."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, kiln = _calera(e)
    kiln.condition = "damaged"
    kiln.workers = max(kiln.workers, 6)
    reserve = obras.input_reserve(a, "piedra")
    assert reserve >= 2 * 3                                    # three batches at six hands
    a.inventory["piedra"] = reserve + 5
    w = e.obras.open(a, kiln, "rebuild", "stone", e.turn)
    need = w["needs"]["piedra"]
    assert obras.short_of(a)["piedra"] == pytest.approx(need - 5)    # only the 5 above the reserve count
    a.gold = 50_000
    e.obras.advance(e, e.turn + 1, {"events": []})
    assert w["needs"]["piedra"] == pytest.approx(need - 5)           # ...and only they are drawn
    assert a.inventory["piedra"] == pytest.approx(reserve)           # the kiln keeps its turn of piedra
    kiln.condition = "razed"                                         # a ruin burns nothing: all of it is free
    assert obras.input_reserve(a, "piedra") == 0


def test_the_depot_does_not_buy_what_a_houses_works_still_need(monkeypatch):
    """8b: step 0b leaves a house the materials its own open works still need
    (it bought them back in the market the same turn)."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt
             and any(getattr(getattr(b, "chain", None), "name", None) == "timber" and obras.kind_of(b) == "mill"
                     for b in x.buildings))                    # the Aserradero: it makes cut_timber
    saw = next(b for b in a.buildings if obras.kind_of(b) == "mill")
    e.town.endowment["cut_timber"] = 0.0                       # room in the depot
    e.governor.treasury = 50_000.0                              # and money
    a.inventory["cut_timber"] = 20.0

    def depot_bought(sim):
        log = sim.run_turn()
        return [ev for ev in log["events"] if ev.get("name") == "DEPOT"
                and "cut_timber" in ev["description"] and a.name in ev["description"]]

    twin = copy.deepcopy(e)
    assert depot_bought(twin)                                   # no works: the depot buys its timber
    saw.condition = "damaged"
    e.obras.open(a, saw, "rebuild", "timber", e.turn)
    assert not depot_bought(e)                                  # its rebuild needs it: the depot leaves it


# --------------------------------------------------------------------------- nits
def test_a_rule_house_writes_one_decision_for_its_material_fallback(tmp_path, monkeypatch):
    """Stone, then timber, then thatch are asked dry; only the outcome is written down."""
    e = _engine(monkeypatch=monkeypatch)
    for _ in range(3):
        e.run_turn()
    a, ws = _workshop_house(e)
    ws.condition = "razed"
    monkeypatch.setattr(obras, "rule_material", lambda agent, kind, price=None: "stone")
    monkeypatch.setattr(aa, "DECISIONS_FILE", str(tmp_path / "decisions.jsonl"))
    read = lambda: [json.loads(l) for l in open(aa.DECISIONS_FILE, encoding="utf-8")] if os.path.exists(aa.DECISIONS_FILE) else []
    a.gold = 1.0                                                # nothing passes: one refusal, the cheapest
    obras.rule_houses(e, e.turn)
    mine = [d for d in read() if d["house"] == a.name]
    assert len(mine) == 1 and not mine[0]["passed"] and mine[0]["gate"] == "means"
    assert mine[0]["text"] == "REBUILD workshop thatch" and ws.work is None
    a.gold = 50_000                                             # stone passes: one line, the work opened
    obras.rule_houses(e, e.turn)
    mine = [d for d in read() if d["house"] == a.name]
    assert len(mine) == 2 and mine[1]["passed"] and mine[1]["text"] == "REBUILD workshop stone"
    assert ws.work is not None and ws.work["material"] == "stone"


def test_works_solvency_puts_the_1586_switch_back_as_it_was(monkeypatch):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import works_solvency
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    works_solvency.run(1700, 1, False)
    assert config.START_1586_THIRDS is True


def test_the_page_shows_what_the_engine_charges_and_the_worth_counts_what_was_paid(monkeypatch):
    """PR #12 note, finding 2; definitions note 9: the Construir page showed deed + budget
    while the engine charged the work's cost + budget, and the worth counted the deed."""
    from c1600.houses.player import BUILDING_CATALOGUE, building_prices, new_building_work_cost
    shown = building_prices()
    assert set(shown) == set(BUILDING_CATALOGUE)
    server = open(os.path.join(ROOT, "c1600/server/play_server.py"), encoding="utf-8").read()    # flask need not be installed
    page = open(os.path.join(ROOT, "static/game.html"), encoding="utf-8").read()             # the page, since 2026-12-21
    script = open(os.path.join(ROOT, "static/game.js"), encoding="utf-8").read()             # and its script
    assert '"building_catalogue": _building_prices()' in server                          # /api/game/page-values
    assert "BUILDING_CATALOGUE_JS = v.building_catalogue" in script
    assert "@@" not in page
    assert "'Obra: ' + spec.work + ' PoE + '" in script and "spec.deed_price" not in script
    assert "(spec.work + fee + budget)" in script and "_licenceFee(spec)" in script   # the licence too (E38)
    for key in ("finisher:grain", "processor:grain", "farm:maize"):   # no farm grows wheat (E80, S4)
        e = _engine(monkeypatch=monkeypatch)
        e.add_player("Don Diego", "comerciante")
        e.player.gold = 5000.0
        stage, chain = key.split(":")
        pb = e.add_player_building(chain, stage, operating_budget=UI_DEFAULT_BUDGET)
        charged = 5000.0 - e.player.gold - UI_DEFAULT_BUDGET
        assert shown[key]["work"] == pytest.approx(charged) == pytest.approx(new_building_work_cost(stage))
        assert pb.cost_paid == pytest.approx(charged)
        assert e.player.to_dict()["net_worth"] == pytest.approx(e.player.gold + charged)   # not the deed price


def test_a_damaged_bodega_holds_the_damaged_share_of_its_capacity(monkeypatch):
    """Definitions note 4: docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §4 and the briefing say damaged works at
    REBUILD_DAMAGED_OUTPUT for every building; a damaged bodega stored at full capacity."""
    e = _engine(monkeypatch=monkeypatch)
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bodegas_owned and not x.bankrupt)
    for cond, share in (("sound", 1.0), ("damaged", config.REBUILD_DAMAGED_OUTPUT)):
        bod = e.bodegas[0]
        bod.tenant_inventory = {}
        bod.capacity = 1000.0
        bod.condition = cond
        a.inventory["grain"] = 5000.0
        stored = bod.deposit(a.id, a.name, "grain", 5000.0, a.inventory)
        assert stored == pytest.approx(1000.0 * share), cond
        assert bod.capacity_free == pytest.approx(0.0)
    bod.owner.gold = 50_000.0
    assert bod.decide_upgrade() == "" and bod.capacity == 1000.0     # full, rich, damaged: repaired, not enlarged


def test_the_works_lines_agree_in_gender_and_number(monkeypatch):
    """Definitions note 11: "el bodega", "un hacienda", "su bodega no está dañado", "1 vueltas"."""
    assert obras.kind_es("bodega", "el") == "la bodega" and obras.kind_es("mill", "el") == "el molino"
    assert obras.kind_es("farm", "un") == "una hacienda" and obras.kind_es("workshop", "un") == "un taller"
    assert obras.agree("bodega", "dañado") == "dañada" and obras.agree("mill", "dañado") == "dañado"
    assert obras.turns_es(1) == "1 vuelta" and obras.turns_es(4) == "4 vueltas"
    e = _engine(monkeypatch=monkeypatch)
    a = next(x for x in e.agents if isinstance(x, Casa) and x.farms and not x.bankrupt)
    from c1600.buildings.farm import Farm
    new = Farm(chain=a.farms[0].chain, land=2, rng=e.rng)
    e.obras.open(a, new, "new", "thatch", e.turn)
    text = e.obras.pending_events[-1]["description"]
    assert "levanta un algodonal en paja" in text and "y 1 vuelta de obra, con los materiales en mano." in text, text
    e.obras._abandon(new.work, e.obras.pending_events, "stalled", e.turn)
    text = e.obras.pending_events[-1]["description"]
    assert "abandona el nuevo algodonal de paja" in text, text
    bod = e.bodegas[0]
    bod.condition = "sound"
    ok, msg = aa.apply(e, bod.owner.name, "REPAIR bodega", e.turn)
    assert not ok and "su bodega no está dañada" in msg, msg
    words = " ".join(ev["description"] for L in [e.run_turn()] for ev in L["events"] if ev.get("kind") in ("razed", "worn"))
    for bad in ("el bodega", "El bodega", "el hacienda", "El hacienda", "un hacienda", "un bodega", " 1 vueltas"):
        assert bad not in words
