"""Safety net for the simulation (Workstream A, Phase 1). Run:  python -m pytest tests -q"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from engine import SimEngine

TURN_LOG_KEYS = {"turn", "events", "agent_actions", "trades", "market", "town",
                 "governor", "agents", "world", "fleets"}
AGENT_KEYS = {"archetype", "agent_type", "gold", "true_cash_flow", "inventory",
              "sold_last_turn", "stm", "buildings"}


def _run(seed, turns):
    e = SimEngine(seed=seed, verbose=False)
    for _ in range(turns):
        e.run_turn()
    return e


def _fingerprint(e):
    return (round(sum(a.gold for a in e.agents), 4), round(e.governor.treasury, 4),
            sum(a.bankrupt for a in e.agents),
            tuple(round(p, 4) for p in e.log[-1]["market"].values()))


def test_same_seed_same_run():
    assert _fingerprint(_run(1700, 30)) == _fingerprint(_run(1700, 30))


@pytest.mark.parametrize("seed", [1700, 1701, 1702])
def test_smoke_60_turns(seed):
    e = _run(seed, 60)
    assert len(e.log) == 60


def test_turn_log_contract():
    log = _run(1700, 3).log[-1]
    assert TURN_LOG_KEYS <= set(log)
    assert all(isinstance(v, float) for v in log["market"].values())
    casa = next(a for a in log["agents"] if a.get("buildings"))
    assert AGENT_KEYS <= set(casa)


def test_market_clearing_does_not_conjure_goods():
    """Units held by houses plus the town reserve may only fall during clearing
    (households consume). Before Dec 2026 merchants received export cargo that
    no seller gave up."""
    e = SimEngine(seed=1700, verbose=False)
    real_clear = e.market.clear
    worst = [0.0]

    def units():
        return (sum(q for a in e.agents for q in a.inventory.values())
                + sum(e.town.endowment.values()))

    def clear(*args, **kw):
        before = units()
        out = real_clear(*args, **kw)
        worst[0] = max(worst[0], units() - before)
        return out

    e.market.clear = clear
    for _ in range(20):
        e.run_turn()
    assert worst[0] < 0.5


def test_buildings_report_production():
    e = _run(1700, 5)
    made = [b["production_this_turn"] for a in e.log[-1]["agents"] for b in a.get("buildings", [])]
    assert any(made), "every building snapshot has empty production_this_turn"


def test_money_only_moves_through_named_flows():
    """Open economy: the money stock changes only by named outside flows.
    A few PoE of rounding per turn is tolerated; a new unnamed sink is not."""
    e = _run(1700, 60)
    worst = max(abs(log["flows"]["unexplained"]) for log in e.log)
    total = sum(abs(log["flows"]["unexplained"]) for log in e.log)
    assert worst < 1 and total < 5, (worst, total)


def test_no_savings_skim():
    e = _run(1700, 10)
    assert not any(ev["name"] == "STRATA_REINVEST" for log in e.log for ev in log["events"])


def test_every_good_has_an_era():
    import resources as r
    assert set(r.RESOURCES) <= set(r.GOOD_ERA_FROM)
    assert set(r.GOOD_ERA_FROM.values()) <= set(r.ERAS)
    assert len(r.goods_in_era(None)) == len(r.RESOURCES)
    assert "rum" not in r.goods_in_era(1600) and "rum" in r.goods_in_era(1650)
    houses = _run(1700, 1).log[-1]["agents"]
    assert all(a["era_from"] in r.ERAS for a in houses if a["agent_type"] == "casa")


def test_1600_scenario_has_no_later_content():
    import resources as r
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(30):
        e.run_turn()
    later = set(r.RESOURCES) - set(r.goods_in_era(1600))
    log = e.log[-1]
    assert all(a["era_from"] <= 1600 for a in log["agents"] if a["agent_type"] == "casa")
    traded = {t["resource"] for L in e.log for t in L["trades"]}
    assert not (traded & later), traded & later
    assert max(abs(L["flows"]["unexplained"]) for L in e.log) < 10


def test_blended_scenario_keeps_every_house():
    assert len(SimEngine(seed=1700, verbose=False).agents) == 56


def test_1600_households_buy_molasses_and_cured_tobacco():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    assert e.town._last_demand.get("molasses", 0) > 0 and e.town._last_demand.get("cured_tobacco", 0) > 0
    blended = SimEngine(seed=1700, verbose=False)
    blended.run_turn()
    assert "molasses" not in blended.town._last_demand


def test_crown_buys_gold_in_1600():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(15):
        e.run_turn()
    bought = [t for L in e.log for t in L["trades"] if t["buyer"] == "CORONA"]
    assert bought and {t["resource"] for t in bought} <= {"gold_bar"}
    assert any("gold bought by the Crown" in k for L in e.log for k in L["flows"]["outside"])


def test_ontology_is_current_and_consistent():
    """studio/ontology.json is generated from the code (tools/build_ontology.py)."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "build_ontology.py")
    spec = importlib.util.spec_from_file_location("build_ontology", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    onto = mod.build()
    assert mod.problems(onto) == []
    assert open(mod.OUT, encoding="utf-8").read() == mod.dumps(onto), "run: python tools/build_ontology.py"


def _brain():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.join(root, "cerebro"))
    import cerebro_cartagena
    return cerebro_cartagena


def test_cast_limits_who_the_model_drives():
    c = _brain()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    brain = c.Cerebro(provider="offline", background=False, cast=["Casa Aguirre"], governor_every=0)
    for _ in range(4):
        brain.submit(e.run_turn())
    assert {t["name"] for t in brain.thoughts_since(0)} == {"Casa Aguirre"}
    assert len(brain.thoughts_since(0)) == 4          # the cast decides every turn


def test_model_budget_stops_calls():
    c = _brain()
    c.PROVIDER_CALLS["fake"] = lambda prompt, model: "x" * 400
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        brain = c.Cerebro(provider="fake", background=False, cast=["Casa Aguirre"],
                          governor_every=0, budget_usd=0.000001)
        for _ in range(3):
            brain.submit(e.run_turn())
        st = brain.status()
        assert st["calls"] == 1 and st["budget_stopped"] and st["provider"] == "offline"
    finally:
        c.PROVIDER_CALLS.pop("fake", None)


def _memory_after(turns):
    c = _brain()
    import agent_actions
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre"}
    brain = c.Cerebro(provider="offline", background=False, cast=["Casa Aguirre"], governor_every=0)
    brain.on_action = lambda n, a, t: agent_actions.apply(e, n, a, e.turn, c.GOOD_ES)
    prompts = []
    for _ in range(turns):
        tl = e.run_turn()
        brain.submit(tl)
        city = c.build_city_context(tl)
        sp = brain._select_speakers(tl, city)
        brain._brief_cast(tl, city, sp)
        prompts.append(c.build_unified_prompt(city, sp, brain.memory, brain.lang))
    agent_actions.PERSISTENT_HOUSES = set()
    return brain, prompts


def test_house_memory_tabs_reach_the_prompt():
    brain, prompts = _memory_after(22)
    m = brain.mem["Casa Aguirre"]
    assert len(m.rows) == 22 and len(m.orders) == 22
    p = prompts[-1]
    for tab in ("YOUR MEMORY", "Record:", "Earlier:", "Trend (your good: clothing)", "What the numbers show:",
                "Your last orders:", "Lessons you have drawn:", "Your plan"):
        assert tab in p, tab
    assert brain.status()["reflections"] == 2            # turns 10 and 20
    assert all(o["outcome"] for o in m.orders[:-1])       # every order but the newest has its result


def test_prompt_static_part_comes_first_and_does_not_change():
    _, prompts = _memory_after(6)
    cut = [p.index("CITY STATE --") for p in prompts]
    assert len({p[:c] for p, c in zip(prompts[2:], cut[2:])}) == 1     # identical prefix turn after turn
    assert "== YOUR TASK ==" in prompts[-1][:cut[-1]]


def test_agent_cannot_rewrite_facts_and_opinion_tabs_are_capped():
    c = _brain()
    m = c.HouseMemory("X")
    for t in range(1, 8):
        m.observe(t, "clothing", 30.0 - t, 10, 10 - t, 200.0 - 10 * t, 5, 1000 + t, 1500 + t, 4, 20.0)
    rows = [dict(r) for r in m.rows]
    got = m.apply_reflection(7, "LESSON: WHEN x DO y BECAUSE z happened in the books\n" * 5
                                + "CREED: " + "a" * 900 + "\nRecord: worth 999999\nTrend: turn 1 price 0")
    assert m.rows == rows                                   # facts untouched by anything the model wrote
    assert len(got["lessons_added"]) <= 2 and len(m.creed) <= 220
    for i in range(20):
        m.add_lesson(8 + i, "WHEN case %d DO something BECAUSE the books said so" % i)
    assert len(m.lessons) == 6
    assert m.set_plan(8, "Grow to 20 hands UNTIL takings fall") == "new"
    assert m.set_plan(9, "KEEP") == "kept" and m.plan["set"] == 8 and m.plan["kept"] == 1
    assert any("Price cuts so far" in f for f in m.findings())
