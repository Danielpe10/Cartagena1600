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
