"""The contracts slice (branch construction-contracts): wear (A), the three old money
bugs (C), the wall by auction, remate (D). Design: docs/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes)
§5a, docs/REBUILDING_SYSTEM.md (branch art-ashes); plan: docs/HANDOFF_2026-12-04_ashes_and_construction.md (branch art-ashes) "The next build"."""
import os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pytest
from c1600.sim import config
from c1600.systems import obras
from c1600.sim.engine import SimEngine
from c1600.houses.casa import Casa


def _engine(seed=1700):
    return SimEngine(seed=seed, verbose=False, scenario="cartagena_1600")


# =========================================================================== A. wear
def _all_buildings(e):
    return [(a, b) for a in e.agents if not a.bankrupt for b in (getattr(a, "buildings", None) or [])]


def test_wear_goes_by_material_from_the_engines_generator(monkeypatch):
    """With thatch certain to wear and the others never: every sound thatch building is
    damaged, nothing else; one draw from sim.rng per sound building not under works."""
    e = _engine()
    e.run_turn()
    blds = _all_buildings(e)
    mats = ("thatch", "timber", "stone")
    for i, (_a, b) in enumerate(blds):
        b.condition, b.material = "sound", mats[i % 3]
    under = blds[1][1]
    w = e.obras.open(blds[1][0], under, "repair", obras.material_of(under), e.turn)   # under works: skipped
    under.condition = "sound"
    monkeypatch.setattr(config, "WEAR_ODDS_PER_TURN", {"thatch": 1.0, "timber": 0.0, "stone": 0.0})
    eligible = sum(1 for _a, b in blds if b is not under and not getattr(b, "is_player_owned", False))
    twin = random.Random()
    twin.setstate(e.rng.getstate())
    log = {"events": []}
    n = obras.wear(e, e.turn, log)
    for _ in range(eligible):
        twin.random()
    assert twin.getstate() == e.rng.getstate()                       # the engine's generator, once a building
    assert n == sum(1 for _a, b in blds if b is not under and b.material == "thatch")
    assert all(b.condition == ("damaged" if (b.material == "thatch" and b is not under) else "sound") for _a, b in blds)
    assert len([ev for ev in log["events"] if ev["kind"] == "worn"]) == n
    assert w in e.obras.works


def test_thatch_wears_fastest_and_stone_slowest():
    o = config.WEAR_ODDS_PER_TURN
    assert o["thatch"] > o["timber"] > o["stone"] > 0


def test_wear_off_draws_nothing_and_damages_nothing(monkeypatch):
    e = _engine()
    e.run_turn()
    monkeypatch.setattr(config, "WEAR_ENABLED", False)
    state = e.rng.getstate()
    assert obras.wear(e, e.turn, {"events": []}) == 0
    assert e.rng.getstate() == state


def test_player_buildings_do_not_wear(monkeypatch):
    e = _engine()
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000
    pb = e.add_player_building("grain", "finisher", operating_budget=1500)
    b = pb.agent.open_works[0]["_building"]
    b.condition, b.work = "sound", None
    pb.agent.buildings.append(b)
    monkeypatch.setattr(config, "WEAR_ODDS_PER_TURN", {"thatch": 1.0, "timber": 1.0, "stone": 1.0})
    obras.wear(e, e.turn, {"events": []})
    assert b.condition == "sound"


def test_the_rule_driven_city_keeps_up_with_wear():
    """Over 60 turns buildings wear and the rule-driven houses repair them: the city does
    not decay into ruin, and money stays explained."""
    e = _engine()
    worn = repaired = 0
    for _ in range(60):
        log = e.run_turn()
        worn += sum(1 for ev in log["events"] if ev.get("kind") == "worn")
        repaired += sum(1 for ev in log["events"] if ev.get("kind") == "work_done" and ev.get("work") == "repair")
        assert abs(log["flows"]["unexplained"]) < 1.0
    assert worn >= 10 and repaired >= worn * 0.6, (worn, repaired)
    assert log["city"]["rebuilt_share"] >= 0.85


# =========================================================================== C. three old money bugs
def test_reserve_stock_the_treasury_paid_for_is_sold_for_the_treasury_not_campo(monkeypatch):
    """Bug 1: a house buying from the reserve paid CAMPO for every unit, even the units the
    treasury had paid for (the Governor's stimulus grain): city money left twice. Now the
    treasury's units go first and their money reaches the treasury at step 10b."""
    from c1600.sim import ledger
    e = _engine()
    e.run_turn()
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.gold > 500)
    monkeypatch.setattr(a, "desired_purchase", lambda r: 25.0 if r == "grain" else 0.0)
    monkeypatch.setattr(a, "input_bid_cap", lambda r: None, raising=False)
    e.town.endowment["grain"] = 30.0
    e.town.add_crown_stock("grain", 20.0)            # the stimulus put 20 there, paid by the treasury
    book = ledger.Ledger()
    ledger.use(book)
    price = e.market._clamp_price("grain", e.market.last_price["grain"])
    e.market._fill_raw_buys(a, e.town, e.turn)
    assert a.inventory["grain"] >= 25.0 - 1e-9
    assert book.turn_out["CAMPO:reserve stock bought by houses"] == pytest.approx(-5 * price)   # only the countryside's 5
    assert e.town.crown_sales == pytest.approx(20 * price)
    t0 = e.governor.treasury
    assert e.town.take_crown_sales() == pytest.approx(20 * price) and e.town.crown_sales == 0.0
    assert e.governor.treasury == t0                  # paid in by the engine at step 10b, not here


def test_the_governors_stimulus_food_is_crown_stock_and_money_stays_explained(monkeypatch):
    """The stimulus marks the food it buys as the treasury's; a whole turn stays explained."""
    for k in ("GOV_RATCHET_AUSTERITY", "GOV_RATCHET_NORMAL", "GOV_RATCHET_INVESTMENT"):
        monkeypatch.setattr(config, k, -1.0)          # every turn in stimulus
    e = _engine()
    sold = 0
    for _ in range(6):
        e.governor.treasury = max(e.governor.treasury, 4000.0)     # a treasury that can pay for food
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        assert e.governor.ratchet_mode == "stimulus"
        sold += sum(1 for ev in log["events"] if "existencias pagadas por el tesoro" in ev.get("description", ""))
    assert sold > 0 or e.town.crown_stock.get("grain", 0.0) > 0


def test_a_player_buildings_loss_is_counted_once():
    """Bug 2: the player's building's house bore each turn's loss and the player was charged it
    again (a profit was credited twice). Now a profit moves house -> player, a loss stays with
    the house, and money stays explained while the building's work is paid for."""
    e = _engine()
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000
    pb = e.add_player_building("grain", "finisher", operating_budget=1500)
    after_purchase = e.player.gold
    losses = 0
    for _ in range(12):
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0, log["turn"]
        losses += pb._last_income < -0.01
        assert e.player.gold >= after_purchase - 1e-6       # a loss is never charged to the player again
    assert losses > 0                                         # the work and the wages were losses for the house


def test_a_players_building_keeps_its_float_and_pays_out_only_the_cash_above_it():
    """Daniel, 2026-12-04 (E33; QA finding 1): the house keeps the operating budget as a float;
    only cash above it goes to the player; a loss draws the float down and later profits
    refill it before anything is paid out; a top-up raises the float."""
    from c1600.houses.player import PlayerCasa, PlayerBuilding

    class House:
        gold, open_works = 200.0, []
    p, h = PlayerCasa(name="X", archetype="comerciante"), House()
    p.gold = 0.0
    pb = PlayerBuilding(agent=h, chain_key="grain", stage="finisher", label="L", deed_price=0.0, working_balance=200.0)

    def turn(net):
        pb.snapshot_turn_start()
        h.gold += net
        return p.building_income(pb)
    assert turn(50.0) == 50.0 and (p.gold, h.gold) == (50.0, 200.0)       # profit above the float: paid out
    assert turn(-80.0) == -80.0 and (p.gold, h.gold) == (50.0, 120.0)     # a loss draws the float down
    turn(30.0)
    assert (p.gold, h.gold) == (50.0, 150.0)                              # a profit refills it first
    turn(100.0)
    assert (p.gold, h.gold) == (100.0, 200.0) and pb._last_paid_out == 50.0
    assert p.fund_building(pb, 100.0) == 100.0 and pb.working_balance == 300.0
    turn(20.0)
    assert (p.gold, h.gold) == (20.0, 300.0)                              # the float is now 300
    h.open_works = [{"kind": "new"}]                                      # while its work is open, nothing is paid out
    turn(40.0)
    assert (p.gold, h.gold) == (20.0, 340.0)


def test_a_profitable_player_building_with_losing_turns_does_not_fail():
    """QA 2026-12-04, finding 1: with every profit swept out and every loss left in the house,
    this building (seed 1700, budget 200) failed at turn 63 after paying the player 1,977."""
    e = _engine()
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000
    pb = e.add_player_building("grain", "finisher", operating_budget=200)
    start = e.player.gold
    losing = 0
    for _ in range(100):
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        losing += pb._last_income < -0.01
        assert not pb.agent.bankrupt, e.turn
    assert losing >= 5 and e.player.gold > start and pb in e.player.buildings


def test_demolition_salvages_materials_and_makes_no_money():
    """Bug 3: Casa.remove_building refunded DEMOLISH_RETURN_RATE x the building's cost in gold
    paid by nobody. Now the salvage is a share of its materials, in kind."""
    e = _engine()
    e.run_turn()
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and x.workshops)
    b = a.workshops[0]
    gold, money = a.gold, e.money_stock()
    store = dict(a.inventory)
    value = a.remove_building(b)
    assert a.gold == gold and e.money_stock() == pytest.approx(money)
    assert b not in a.buildings and value > 0
    for g, q in obras.plan("workshop", obras.material_of(b))["materials"].items():
        assert a.inventory.get(g, 0.0) - store.get(g, 0.0) == int(q * config.DEMOLISH_RETURN_RATE)


# =========================================================================== D. the wall by auction (remate)
import json
from c1600.orders import agent_actions as aa
from c1600.systems import muralla


def _cried(seed=1700, turns=3, monkeypatch=None):
    """An engine with a stretch cried (the pregón) now; rule-driven houses kept out of it."""
    if monkeypatch is not None:
        monkeypatch.setattr(config, "MURALLA_RULE_BIDDER_CHAINS", ())
    e = _engine(seed)
    for _ in range(turns):
        e.run_turn()
    e.governor.treasury = 5000.0
    e.muralla._cry(e, e.turn, [])
    assert e.muralla.auction is not None
    return e, e.muralla


def _builder(e, *, but=()):
    """A live house that may bid: the licence, cash, no stretch in its charge."""
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt and config.MURALLA_BID_LICENCE in a.licenses and a.name not in but \
                and not any(getattr(b, "is_player_owned", False) for b in a.buildings):
            a.gold = max(a.gold, 2000.0)
            return a
    raise AssertionError("no house with the licence")


def _bid(e, name, price):
    return aa.apply_order(e, name, {"verb": "BID", "obra": "muralla", "price": price}, e.turn)


@pytest.mark.parametrize("text,want", [
    ("BID muralla 420",          {"verb": "BID", "obra": "muralla", "price": 420.0}),
    ("bid lienzo 400 pesos",     {"verb": "BID", "obra": "muralla", "price": 400.0}),
    ("**BID wall 380.5**",       {"verb": "BID", "obra": "muralla", "price": 380.5}),
    ("BID muralla",              None),
    ("BID castillo 400",         None),
    ("BID muralla 400 ahora",    None),
    ("BID muralla 0",            None),
])
def test_bid_parses_in_its_exact_form(text, want):
    assert aa.parse_action(text) == want


def test_bid_json_takes_exact_fields():
    assert aa.order_from_json({"verb": "BID", "obra": "muralla", "price": 400})[0] == {"verb": "BID", "obra": "muralla", "price": 400.0}
    assert aa.order_from_json({"verb": "BID", "obra": "muralla"})[0] is None
    assert aa.order_from_json({"verb": "BID", "obra": "puente", "price": 400})[0] is None
    assert aa.order_from_json({"verb": "BID", "obra": "muralla", "price": -5})[0] is None
    assert "BID" in aa.VERBS and "BID" in __import__("c1600.brain.cerebro_cartagena", fromlist=["x"]).action_grammar("house")


def test_bid_gates_for_an_agent(monkeypatch):
    e, m = _cried(monkeypatch=monkeypatch)
    a = _builder(e)
    c = m.auction["ceiling"]
    # shape
    r = aa.apply_order(e, a.name, {"verb": "BID", "obra": "muralla"}, e.turn)
    assert not r["applied"] and r["gate"] == "shape"
    # standing: no licence; the Governor cries, he does not bid; a merchant has no licence
    farm = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and config.MURALLA_BID_LICENCE not in x.licenses)
    farm.gold = 5000.0
    assert _bid(e, farm.name, c * 0.9)["gate"] == "standing"
    assert _bid(e, aa.GOVERNOR, c * 0.9)["gate"] == "standing"
    merchant = next((x for x in e.agents if not isinstance(x, Casa)), None)
    if merchant is not None:
        assert _bid(e, merchant.name, c * 0.9)["gate"] == "standing"
    # legality: over the ceiling, a reckless bid under the floor share
    assert _bid(e, a.name, c + 1)["gate"] == "legality"
    assert _bid(e, a.name, c * config.MURALLA_BID_FLOOR_SHARE - 1)["gate"] == "legality"
    # means
    gold, a.gold = a.gold, config.MURALLA_BID_MIN_CASH - 1
    assert _bid(e, a.name, c * 0.9)["gate"] == "means"
    a.gold = gold
    # a preview records nothing
    assert aa.preview(e, a.name, [{"verb": "BID", "obra": "muralla", "price": c * 0.9}], e.turn)[0]["applied"]
    assert m.auction["bids"] == {}
    # passes; a second bid only lower (rate)
    r = _bid(e, a.name, c * 0.9)
    assert r["applied"] and r["text"] == "BID muralla {:g}".format(c * 0.9) and a.name in m.auction["bids"]
    assert _bid(e, a.name, c * 0.95)["gate"] == "rate"
    assert _bid(e, a.name, c * 0.85)["applied"] and m.auction["bids"][a.name]["price"] == pytest.approx(c * 0.85)
    # rate: a house with a stretch in its charge may not bid for another
    m.stretches[5].update({"state": "remate", "builder": a.name})
    assert _bid(e, a.name, c * 0.8)["gate"] == "rate"
    m.stretches[5].update({"state": "planned", "builder": None})
    # legality: nothing cried
    m.auction = None
    assert _bid(e, a.name, c * 0.8)["gate"] == "legality"


def test_bid_is_offered_in_the_briefing_only_while_a_stretch_is_cried(monkeypatch):
    e, m = _cried(monkeypatch=monkeypatch)
    a = _builder(e)
    o = aa.orders_open(e, a.name)
    assert "BID" in o["verbs"] and any('"verb":"BID"' in l for l in o["help"])
    sch = aa.decision_schema(e, a.name, ["calm"])
    assert "obra" in sch["properties"]["orders"]["items"]["properties"]
    m.auction = None
    assert "BID" not in aa.orders_open(e, a.name)["verbs"]
    assert "obra" not in aa.decision_schema(e, a.name, ["calm"])["properties"]["orders"]["items"]["properties"]


def test_the_briefings_example_bid_is_cost_times_the_configured_markup(monkeypatch):
    """QA 2026-12-04, finding 8: the example bid's markup lives in config."""
    e, m = _cried(monkeypatch=monkeypatch)
    a = _builder(e)
    cost = muralla.estimate(e, a)
    assert cost * 1.2 < m.auction["ceiling"]                              # the ceiling does not bind
    for k in (1.0, 1.2):
        monkeypatch.setattr(config, "MURALLA_BRIEFING_BID_MARKUP", k)
        order, _note = muralla.bid_line(e, a, a.name)
        assert json.loads(order)["price"] == round(cost * k)


def test_rule_driven_builders_bid_through_the_same_gates(monkeypatch):
    e, m = _cried()
    calls = []
    real = aa.apply
    monkeypatch.setattr(aa, "apply", lambda sim, n, text, t, *x: calls.append((n, text)) or real(sim, n, text, t, *x))
    for a in e.agents:
        if isinstance(a, Casa):
            a.gold = max(a.gold, 3000.0)
    n = muralla.rule_bids(e, e.turn)
    bidders = set(m.auction["bids"])
    assert n == len(bidders) > 0 and {c[0] for c in calls} >= bidders
    trades = set(config.MURALLA_RULE_BIDDER_CHAINS)
    for name in bidders:
        h = next(a for a in e.agents if a.name == name)
        assert any(getattr(getattr(b, "chain", None), "name", None) in trades for b in h.buildings)
        assert m.auction["bids"][name]["price"] <= m.auction["ceiling"]
    assert muralla.rule_bids(e, e.turn) == 0                       # once an auction
    # a rule house that cannot carry the work does not bid
    m.auction["bids"].clear()
    for a in e.agents:
        if isinstance(a, Casa):
            a.gold = 10.0
    assert muralla.rule_bids(e, e.turn) == 0 and not m.auction["bids"]


def test_the_rule_bidder_sends_no_bid_the_gates_must_refuse(monkeypatch):
    """Trace 2026-12-07 (run 20261206_225848_s1700_1586): 137 rule bids in 178 turns, all refused -- 102 from the
    timber camp, the clay pit and the quarry, which hold "farm" and not the licence a bid needs, 35 from licensed
    houses under the cash the gate asks. A rule house now bids only where the gate would hear it."""
    e, m = _cried()
    calls = []
    real = aa.apply
    monkeypatch.setattr(aa, "apply", lambda sim, n, text, t, *x: calls.append(n) or real(sim, n, text, t, *x))
    trades = set(config.MURALLA_RULE_BIDDER_CHAINS)
    in_trade = [a for a in e.agents if isinstance(a, Casa) and not a.bankrupt
                and any(getattr(getattr(b, "chain", None), "name", None) in trades for b in a.buildings)]
    unlicensed = [a for a in in_trade if config.MURALLA_BID_LICENCE not in a.licenses]
    licensed = [a for a in in_trade if config.MURALLA_BID_LICENCE in a.licenses]
    assert unlicensed and licensed, "the roster has builders' trades on both sides of the licence"
    for a in in_trade:
        a.gold = 3000.0
    poor = licensed[0]
    poor.gold = float(config.MURALLA_BID_MIN_CASH) - 1.0
    rng_before = e.rng.getstate()
    muralla.rule_bids(e, e.turn)
    assert calls and not set(calls) & ({a.name for a in unlicensed} | {poor.name})
    assert set(calls) == set(m.auction["bids"]), "every bid sent was accepted"
    assert e.rng.getstate() != rng_before, "the margins are still drawn (the generator runs as it did)"
    held = next(a for a in licensed if a.name in m.auction["bids"])
    monkeypatch.setattr(m, "contract_of", lambda name: {"n": 1} if name == held.name else None)
    m.auction["bids"].clear(); calls.clear()
    muralla.rule_bids(e, e.turn)
    assert held.name not in calls, "a house with a stretch in its charge does not bid for another"


def test_a_players_building_house_bids_through_the_same_gates(monkeypatch):
    e, m = _cried(monkeypatch=monkeypatch)
    e.add_player("Don Diego", "comerciante")
    e.player.gold = 5000
    pb = e.add_player_building("grain", "finisher", operating_budget=1500)
    house = pb.agent
    c = m.auction["ceiling"]
    assert _bid(e, e.player.name, c * 0.9)["gate"] == "standing"            # the player bids through its house
    assert _bid(e, house.name, c + 5)["gate"] == "legality"
    assert _bid(e, house.name, c * 0.9)["applied"] and house.name in m.auction["bids"]
    m.auction["bids"].clear()
    ws = house.open_works[0]["_building"]                                   # in service, of a trade the rule would bid for
    house.buildings.append(ws)
    monkeypatch.setattr(config, "MURALLA_RULE_BIDDER_CHAINS", (ws.chain.name,))
    house.gold = 5000.0
    muralla.rule_bids(e, e.turn)
    assert house.name not in m.auction["bids"]                              # the rules never bid for the player


def _award(e, m, name, price):
    assert _bid(e, name, price)["applied"]
    while m.auction is not None:
        e.run_turn()
    return next(s for s in m.stretches if s["builder"] == name and s["state"] in ("remate", "built"))


def test_the_lowest_bid_wins_and_is_paid_in_instalments(monkeypatch):
    e, m = _cried(monkeypatch=monkeypatch)
    a = _builder(e)
    b = _builder(e, but=(a.name,))
    c = m.auction["ceiling"]
    assert _bid(e, a.name, round(c * 0.95))["applied"]
    s = _award(e, m, b.name, round(c * 0.9))
    assert s["state"] == "remate" and s["builder"] == b.name and s["price"] == round(c * 0.9)
    w = s["_work"]
    assert w["mode"] == "remate" and w["_owner"] is b and w in b.open_works and w["kind"] == "public"
    adv = s["price"] * config.MURALLA_ADVANCE_SHARE
    assert s["paid"] >= adv - 0.01
    for g, q in w["total"].items():                       # the builder has the materials: the work keeps pace
        b.inventory[g] = b.inventory.get(g, 0.0) + q
    b.gold = max(b.gold, 2000.0)
    paid = [s["paid"]]
    for _ in range(config.MURALLA_STRETCH_TURNS + 2):
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        paid.append(s["paid"])
        if s["state"] == "built":
            break
    assert s["state"] == "built" and s["mode"] == "remate"
    assert paid == sorted(paid) and len(set(paid)) >= 3                     # in instalments, never back
    assert s["paid"] == pytest.approx(s["price"], abs=0.01)
    assert log["muralla"]["built"] >= 1 and log["muralla"]["by_remate"] >= 1
    assert any(ev.get("name") == "MURALLA_BUILT" for l in e.log[-3:] for ev in l["events"])


def test_no_bidder_the_crown_builds_por_administracion_at_a_higher_cost(monkeypatch):
    e, m = _cried(monkeypatch=monkeypatch)
    n = m.auction["n"]
    while m.auction is not None and m.auction["n"] == n:
        e.run_turn()
    s = m.stretches[n - 1]
    assert s["state"] == "administracion" and s["builder"] == muralla.CROWN_NAME
    w = s["_work"]
    plain = muralla.stretch_plan()
    assert w["labour"] == pytest.approx(plain["labour"] * config.MURALLA_ADMIN_COST_FACTOR)
    assert all(w["total"][g] > q for g, q in plain["materials"].items())
    seller = next(a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and a.buildings and not a.open_works
                  and not any(set(w["total"]) & set(muralla._inputs(b)) for b in a.buildings))
    for g, q in w["total"].items():                       # a house holds the materials the Crown needs
        seller.inventory[g] = seller.inventory.get(g, 0.0) + q
    e.governor.treasury = max(e.governor.treasury, 8000.0)
    sold_before = seller.gold
    labour = 0.0
    for _ in range(12):
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        labour += sum(v for k, v in log["flows"]["households"].items() if k.endswith(":works labour"))
        if s["state"] == "built":
            break
    assert s["state"] == "built" and s["mode"] == "administracion" and s["paid"] == 0.0
    assert labour >= w["labour"] - 0.01                   # the Crown paid the hands through the ledger
    assert any(ev.get("name") == "MURALLA_MATERIALS" for l in e.log[-12:] for ev in l["events"])


def test_a_winner_that_fails_to_deliver_loses_the_contract_and_pays_the_penalty(monkeypatch):
    e, m = _cried(monkeypatch=monkeypatch)
    a = _builder(e)
    s = _award(e, m, a.name, round(m.auction["ceiling"] * 0.9))
    price, n = s["price"], s["n"]
    for g in s["_work"]["total"]:
        a.inventory[g] = 0.0
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", 1e9)          # nothing new cried meanwhile
    s["due"] = e.turn                                                     # the deadline is this turn
    log = e.run_turn()
    assert abs(log["flows"]["unexplained"]) < 1.0
    fine = round(price * config.MURALLA_PENALTY_SHARE, 2)
    ev = next(x for x in log["events"] if x.get("name") == "MURALLA_FAILED")
    assert ev["penalty"] == pytest.approx(fine) and ev["house"] == a.name
    st = m.stretches[n - 1]
    assert st["state"] == "planned" and st["builder"] is None and st["_lienzo"].work is None
    assert m.failed == 1 and m.contract_of(a.name) is None and s["_work"] is None
    from c1600.systems import politics
    laid = [l for l in e.politics.loans.values() if l["borrower"] == a.name and l["lender"] == politics.CROWN
            and l["kind"] == "fine" and l["issued"] == e.turn]
    assert len(laid) == 1 and laid[0]["principal"] == pytest.approx(fine)  # the fine: cash first, the rest owed to the Crown
    assert laid[0]["paid"] + laid[0]["balance"] == pytest.approx(fine)


def _slow_builder(e, m, monkeypatch):
    """A stretch won by a house that makes neither piedra nor cal and buys nothing: its work
    takes in one piedra a turn (so the book never sees it stalled) and never stands."""
    stone = set(config.MURALLA_STRETCH_MATERIALS)
    a = _builder(e, but=tuple(x.name for x in e.agents if muralla._makes(x) & stone))
    monkeypatch.setattr(obras, "want", lambda owner, good: 0.0)
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", 1e9)          # nothing new cried meanwhile
    s = _award(e, m, a.name, round(m.auction["ceiling"] * 0.9))
    for g in stone:
        a.inventory[g] = 0.0
    return a, s


def test_a_won_stretch_not_standing_by_its_deadline_fails_late(monkeypatch):
    """QA 2026-12-04, finding 5: 'late' is the commonest failure and had no test. The deadline
    runs from the award (the stretch's turns + the grace): ten turns with the values in force."""
    e, m = _cried(monkeypatch=monkeypatch)
    a, s = _slow_builder(e, m, monkeypatch)
    n, awarded = s["n"], s["awarded"]
    failed = None
    for _ in range(16):
        a.inventory["piedra"] = a.inventory.get("piedra", 0.0) + 1.0
        log = e.run_turn()
        assert abs(log["flows"]["unexplained"]) < 1.0
        failed = next((x for x in log["events"] if x.get("name") == "MURALLA_FAILED"), None)
        if failed:
            break
    assert failed is not None and failed["why"] == "late" and failed["house"] == a.name
    assert e.turn == awarded + 4 + 6 + 1                                  # past award + 4 turns of work + 6 of grace
    assert m.stretches[n - 1]["state"] == "planned" and m.contract_of(a.name) is None


def test_the_retention_is_paid_only_when_the_stretch_stands(monkeypatch):
    """QA 2026-12-04, finding 5: without the retention the builder had 80% of the price before
    the stretch stood. Before it stands it has at most 1 - MURALLA_RETENTION_SHARE of it."""
    assert config.MURALLA_RETENTION_SHARE >= 0.1                          # a retention is kept (0.2 in force)
    e, m = _cried(monkeypatch=monkeypatch)
    a = _builder(e)
    s = _award(e, m, a.name, round(m.auction["ceiling"] * 0.9))
    for g, q in s["_work"]["total"].items():                              # materials in hand: the work keeps pace
        a.inventory[g] = a.inventory.get(g, 0.0) + q
    a.gold = max(a.gold, 2000.0)
    before = []
    for _ in range(config.MURALLA_STRETCH_TURNS + 2):
        paid = s["paid"]
        e.run_turn()
        if s["state"] == "built":
            break
        before.append(s["paid"])
    assert s["state"] == "built"
    keep = s["price"] * config.MURALLA_RETENTION_SHARE
    assert before and max(before) <= s["price"] - keep + 0.01             # the retention held back until it stands
    assert max(before) < 0.75 * s["price"]                                # 65% with the values in force; 80% without a retention
    assert s["paid"] - paid >= keep - 0.01                                 # and paid when it stands
    assert s["paid"] == pytest.approx(s["price"], abs=0.01)


def test_a_builder_that_failed_never_gets_that_stretch_again_and_waits_to_bid(monkeypatch):
    """QA 2026-12-04, finding 2: a failed builder won the same stretch again and sank its
    materials again. It may not bid for that stretch again, nor for any for
    MURALLA_FAILED_BAR_TURNS turns; a bid it had standing is not awarded; the rules skip it."""
    e, m = _cried(monkeypatch=monkeypatch)
    a, s = _slow_builder(e, m, monkeypatch)
    n = s["n"]
    s["due"] = e.turn                                                      # the deadline is this turn
    log = e.run_turn()
    assert any(x.get("name") == "MURALLA_FAILED" and x["house"] == a.name for x in log["events"])
    failed_at = e.turn
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", 0.0)
    e.governor.treasury = 5000.0
    m._cry(e, e.turn, [])
    assert m.auction["n"] == n                                             # the same stretch, cried again
    c = m.auction["ceiling"]
    a.gold = max(a.gold, 2000.0)
    r = _bid(e, a.name, round(c * 0.9))
    assert not r["applied"] and r["gate"] == "standing"
    assert muralla.bid_line(e, a, a.name) is None                         # not offered in its briefing
    later = failed_at + config.MURALLA_FAILED_BAR_TURNS
    bid = lambda t: aa.apply_order(e, a.name, {"verb": "BID", "obra": "muralla", "price": round(c * 0.9)}, t)
    assert bid(later)["gate"] == "standing"                                # that stretch: never again
    m.auction["n"] = n + 1                                                 # another stretch...
    assert bid(later - 1)["gate"] == "standing"                            # ...not while the bar runs
    assert bid(later)["applied"]                                           # ...and freely once it is over
    # a standing bid of a barred house is not awarded; a clean bidder wins at a higher price
    b = _builder(e, but=(a.name,))
    m.auction.update({"n": n, "closes": e.turn})
    m.auction["bids"] = {a.name: {"price": round(c * 0.6), "turn": e.turn, "seq": 1},
                         b.name: {"price": round(c * 0.9), "turn": e.turn, "seq": 2}}
    m._close(e, e.turn, [])
    assert m.stretches[n - 1]["builder"] == b.name
    # the rules do not bid for a barred house
    m.auction = {"obra": muralla.OBRA, "n": n + 2, "ceiling": c, "opened": e.turn, "closes": e.turn + 2, "bids": {}}
    monkeypatch.setattr(config, "MURALLA_RULE_BIDDER_CHAINS", tuple({b2.chain.name for b2 in a.buildings if getattr(b2, "chain", None)}))
    a.gold = 50000.0
    muralla.rule_bids(e, e.turn)
    assert a.name not in m.auction["bids"]


def test_turn_log_carries_the_wall_for_the_view():
    e = _engine()
    log = e.run_turn()
    w = log["muralla"]
    assert {"built", "total", "in_progress"} <= set(w)
    assert w["total"] == config.MURALLA_STRETCHES and w["built"] == 0 and isinstance(w["in_progress"], int)


def test_the_wall_over_a_long_run_keeps_money_explained_and_is_deterministic(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    def run(save_at=None):
        e = _engine(42)
        for t in range(70):
            if save_at is not None and t == save_at:
                path = str(tmp_path / "wall.world")
                e.save(path)
                e = SimEngine.load(path)
            log = e.run_turn()
            assert abs(log["flows"]["unexplained"]) < 1.0
        return e, json.dumps([l["muralla"] for l in e.log], sort_keys=True)
    e, a = run()
    _, b = run()
    assert a == b
    assert e.muralla.built() > 0
    mid = next(i for i, l in enumerate(e.log) if l["muralla"]["in_progress"] > 0) + 1
    _, c = run(save_at=mid)                                                # saved with a stretch under works
    assert c == a


# --------------------------------------------------------------------------- market ties (PR #12 note, finding 1)
def test_equal_bids_take_turns_and_share_a_short_offer():
    from c1600.systems.market import rotate_ties, tie_share

    class B:
        def __init__(self, n, p):
            self.buyer_name, self.max_price = n, p
    a, b, c, hi = B("a", 18.0), B("b", 18.0), B("c", 18.0), B("hi", 20.0)
    for book in ([hi, a, b, c], [a, b, c, hi], [a, hi, b, c]):              # wherever the higher bid stands
        firsts = [rotate_ties(book, t)[1].buyer_name for t in range(3)]
        assert all(rotate_ties(book, t)[0] is hi for t in range(3))         # the highest bid first, always
        assert sorted(firsts) == ["a", "b", "c"], (book, firsts)            # each equal bid first once in 3 turns
    # many higher bids posted before the tied group (QA 2026-12-04, finding 6: a was first 110 times in 120)
    his = [B("h{}".format(i), 30.0 + i) for i in range(20)]
    p = B("player", 18.0)
    counts = {"a": 0, "b": 0, "player": 0}
    for t in range(120):
        counts[rotate_ties(his + [a, b, p], t)[20].buyer_name] += 1
    assert counts == {"a": 40, "b": 40, "player": 40}
    assert rotate_ties([a, b, c], 4) == rotate_ties([a, b, c], 1)            # the turn alone decides
    assert tie_share(30.0, 8.0, 130.0) == pytest.approx(8.0 * 30 / 130)      # short offer: pro rata
    assert tie_share(30.0, 200.0, 130.0) == 30.0                             # enough for all: all it wants

