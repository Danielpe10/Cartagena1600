"""The contracts slice (branch construction-contracts): wear (A), the three old money
bugs (C), the wall by auction, remate (D). Design: docs/CONSTRUCTION_ECONOMY_REVIEW.md
§5a, docs/REBUILDING_SYSTEM.md; plan: HANDOFF_2026-12-04 "The next build"."""
import os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pytest
import config
import obras
from engine import SimEngine
from agents.casa import Casa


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
    import ledger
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
