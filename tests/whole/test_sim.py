"""Safety net for the simulation (Workstream A, Phase 1). Run:  python -m pytest tests -q"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
import pytest
from c1600.sim.engine import SimEngine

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


@pytest.mark.slow
def test_same_seed_same_run():
    assert _fingerprint(_run(1700, 30)) == _fingerprint(_run(1700, 30))


@pytest.mark.parametrize("seed", [1700, 1701, 1702])
@pytest.mark.slow
def test_smoke_60_turns(seed):
    e = _run(seed, 60)
    assert len(e.log) == 60


def test_turn_log_contract():
    log = _run(1700, 3).log[-1]
    assert TURN_LOG_KEYS <= set(log)
    assert all(isinstance(v, float) for v in log["market"].values())
    casa = next(a for a in log["agents"] if a.get("buildings"))
    assert AGENT_KEYS <= set(casa)


@pytest.mark.slow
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


@pytest.mark.slow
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
    from c1600.sim import resources as r
    assert set(r.RESOURCES) <= set(r.GOOD_ERA_FROM)
    assert set(r.GOOD_ERA_FROM.values()) <= set(r.ERAS)
    assert len(r.goods_in_era(None)) == len(r.RESOURCES)
    assert "rum" not in r.goods_in_era(1600) and "rum" in r.goods_in_era(1650)
    houses = _run(1700, 1).log[-1]["agents"]
    assert all(a["era_from"] in r.ERAS for a in houses if a["agent_type"] == "casa")


@pytest.mark.slow
def test_1600_scenario_has_no_later_content():
    from c1600.sim import resources as r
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
    # 57 roster houses (engine._DEFAULT_ROSTER, all spawned) + 2 bodegas + 5 merchants + 2 cisterns (agua.ROSTER)
    assert len(SimEngine(seed=1700, verbose=False).agents) == 66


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
    assert bought and {t["resource"] for t in bought} <= {"gold_bar", "gold_dust"}    # dust since E65 (a mine's, unsold)
    assert "gold_bar" in {t["resource"] for t in bought}
    assert any("gold bought by the Crown" in k for L in e.log for k in L["flows"]["outside"])


def test_ontology_is_current_and_consistent():
    """studio/ontology.json is generated from the code (tools/build_ontology.py)."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools", "build_ontology.py")
    spec = importlib.util.spec_from_file_location("build_ontology", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    onto = mod.build()
    assert mod.problems(onto) == []
    assert open(mod.OUT, encoding="utf-8").read() == mod.dumps(onto), "run: python tools/build_ontology.py"


def test_ontology_lists_every_book_and_log_key_a_run_has():
    """The systems map is read from the source; a run is the proof it found everything: every
    key of a turn's log, and every book the engine holds, the ones a system module attaches on
    first use included (sim.fiel, sim.abasto; QA fiel-ejecutor F9)."""
    import json
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    onto = json.load(open(os.path.join(root, "studio", "ontology.json"), encoding="utf-8"))
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    seen = set()
    for _ in range(3):
        seen |= set(e.run_turn())
    assert {"fiel", "abasto", "agua", "muralla"} <= seen, "the run no longer has the keys this test is about"
    assert sorted(seen - set(onto["turn_log_keys"]["items"])) == []
    books = {k for k, v in vars(e).items() if type(v).__module__.startswith("c1600.")}
    assert {"fiel", "abasto", "agua"} <= books
    assert sorted(books - set(onto["engine_holds"]["items"])) == []
    assert "player" in onto["engine_holds"]["items"]                          # set in add_player (QA loose-ends, F5)
    assert {"c1600/systems/abasto.py", "c1600/orders/agent_actions.py"} <= set(onto["turn_log_keys"]["items"]["events"]["also_set_in"])


def _brain():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from c1600.brain import cerebro_cartagena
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


def _scripted(prompt, model):
    """A stand-in model: hires on its first turns, then holds; writes a lesson in reflection."""
    if "Answer with these lines only" in prompt:
        return "LESSON: WHEN stock piles past two turns of sales DO make less BECAUSE the books showed it\nCREED: Libros antes que plaza."
    import re as _re
    names = _re.search(r"Answer now, for: (.*)", prompt).group(1).split(", ")
    turn = int(_re.search(r"CITY STATE -- TURN (\d+)", prompt).group(1))
    act = "HIRE 3" if turn <= 4 else "HOLD"
    return "\n".join("### %s\nPLAN: %s\nAVOID: x\nACTION: %s\nEXPECT: HOLD nothing forces its hand\nMOOD: calculador\nVOICE: voz %d"
                     % (n, "Crecer UNTIL caiga la venta" if turn == 1 else "KEEP", act, turn) for n in names)


def _memory_after(turns, every=1):
    c = _brain()
    from c1600.orders import agent_actions
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre"}
    c.PROVIDER_CALLS["script"] = _scripted
    brain = c.Cerebro(provider="script", background=False, cast=["Casa Aguirre"], governor_every=0)
    brain.decide_every = every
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


@pytest.mark.slow
def test_house_memory_tabs_reach_the_prompt():
    brain, prompts = _memory_after(22)
    m = brain.mem["Casa Aguirre"]
    assert len(m.rows) == 22 and len(m.orders) == 22
    p = prompts[-1]
    for tab in ("YOUR MEMORY", "Record:", "Earlier:", "Trend (your good: clothing)", "What the numbers show:",
                "Your orders of late, by kind (newest first):", "Lessons you have drawn:", "Your plan"):
        assert tab in p, tab
    assert brain.status()["reflections"] == 2            # turns 10 and 20
    assert m.plan["set"] == 1 and m.plan["kept"] == 21     # one plan, kept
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
    assert len(got["lessons_added"]) <= 2 and len(m.creed) <= 260
    topics = ['cloth runs short', 'rivals undercut heavily', 'takings fall twice', 'stock piles unsold', 'workers stand idle', 'taxes double suddenly', 'pirates raid harbour', 'prices spike upward', 'bread grows scarce', 'fever strikes town']
    for i, topic in enumerate(topics):
        assert m.add_lesson(8 + i, "WHEN %s DO answer number%d BECAUSE ledger%d proved it" % (topic, i, i))
    assert len(m.lessons) == 6                                # capped; the oldest give way
    before = len(m.lessons)
    assert not m.add_lesson(40, m.lessons[-1]["text"] + " and more") and len(m.lessons) == before   # a restatement replaces
    assert m.set_plan(8, "Grow to 20 hands UNTIL takings fall") == "new"
    assert m.set_plan(9, "KEEP") == "kept" and m.plan["set"] == 8 and m.plan["kept"] == 1
    assert any("Price cuts so far" in f for f in m.findings())


def test_bold_markers_from_the_model_do_not_break_orders_or_plans():
    c = _brain()
    from c1600.orders import agent_actions
    got = c.parse_output("**### Casa Aguirre**\n**PLAN:** KEEP\n**AVOID:** x\n**ACTION:** HOLD\n"
                         "**MOOD:** triunfante\n**VOICE:** Hola", ["Casa Aguirre"])["Casa Aguirre"]
    assert got["plan"] == "KEEP" and got["action"] == "HOLD"
    assert agent_actions.parse_action("** HOLD") == {"verb": "HOLD"}
    assert agent_actions.parse_action("**HIRE 3**") == {"verb": "HIRE", "n": 3}
    m = c.HouseMemory("X")
    m.set_plan(1, "Grow UNTIL takings fall")
    assert m.set_plan(2, "** KEEP") == "kept" and m.plan["text"].startswith("Grow")


def _sim_1600():
    import importlib; from c1600.orders import agent_actions
    importlib.reload(agent_actions)
    agent_actions.DECISIONS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "logs", "_test_decisions.jsonl")
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    return e, agent_actions


def test_buy_order_passes_the_gates_and_brings_in_inputs():
    c = _brain()
    e, aa = _sim_1600()
    house = next(a for a in e.agents if a.name == "Casa Aguirre")
    ok, msg = aa.apply(e, "Casa Aguirre", "BUY tela 30 max 40", e.turn, c.GOOD_ES)       # Spanish alias
    assert ok and aa.last_decision["gate"] == "passed" and aa.last_decision["order"]["good"] == "cloth"
    ws = house.buildings[0]
    short = 30 - house.inventory.get("cloth", 0)
    assert ws.player_input_orders["cloth"]["stock"] == 30 and ws.desired_purchase("cloth") == max(0, short)
    # Cloth is thin in 1600: the order fills over several turns (the house works
    # cloth up meanwhile). Without the order the house buys 15 in these 5 turns.
    for _ in range(5):
        e.run_turn()
    bought = sum(t["qty"] for L in e.log[-5:] for t in L["trades"]
                 if t["resource"] == "cloth" and t["buyer"] == "Casa Aguirre")
    assert bought >= short                                         # the whole order arrived
    assert e.log[-1]["flows"]["unexplained"] == 0 or abs(e.log[-1]["flows"]["unexplained"]) < 1


def test_buy_order_is_refused_or_cut_by_the_right_gate():
    c = _brain()
    e, aa = _sim_1600()
    assert aa.apply(e, "Casa Aguirre", "BUY", e.turn, c.GOOD_ES)[0] is False and aa.last_decision["gate"] == "shape"
    assert aa.apply(e, "Casa Aguirre", "BUY grain 10", e.turn, c.GOOD_ES)[0] is False and aa.last_decision["gate"] == "standing"
    farm = next(a.name for a in e.agents if a.buildings and a.buildings[0].building_type == "farm")
    assert aa.apply(e, farm, "BUY cloth 10", e.turn, c.GOOD_ES)[0] is False and aa.last_decision["gate"] == "standing"
    ok, msg = aa.apply(e, "Casa Aguirre", "BUY cloth 100000", e.turn, c.GOOD_ES)       # rate: cut, not refused
    assert ok and "recortado" in msg and aa.last_decision["order"]["stock"] < 100000
    house = next(a for a in e.agents if a.name == "Casa Aguirre")
    house.gold = 0.5
    assert aa.apply(e, "Casa Aguirre", "BUY cloth 500", e.turn, c.GOOD_ES)[0] is False and aa.last_decision["gate"] == "means"
    house.gold = 1500.0
    ok, _ = aa.apply(e, "Casa Aguirre", "BUY cloth auto", e.turn, c.GOOD_ES)
    assert ok and "cloth" not in house.buildings[0].player_input_orders


def test_a_lapsed_buy_order_hands_buying_back_to_the_house_rule():
    c = _brain()
    e, aa = _sim_1600()
    house = next(a for a in e.agents if a.name == "Casa Aguirre")
    aa.apply(e, "Casa Aguirre", "BUY cloth 20", e.turn, c.GOOD_ES)                     # not a cast house: lapses
    for _ in range(4):
        e.run_turn(); aa.expire(e, e.turn)
    assert "cloth" not in house.buildings[0].player_input_orders


def test_prompt_offers_exactly_the_verbs_in_the_table():
    c = _brain()
    from c1600.orders import agent_actions
    assert set(__import__("re").findall(r"\b([A-Z]{3,12})\b", c.action_grammar())) == set(agent_actions.VERBS)   # 12: OVERCHARGE
    _, prompts = _memory_after(4)
    assert "STOCK <input good>" in prompts[-1] and "Input:      cloth" in prompts[-1]
    assert agent_actions.parse_action("BUY cloth 12 max 14") == {"verb": "STOCK", "good": "cloth", "stock": 12.0, "max_price": 14.0}


def test_a_stock_level_below_one_turn_of_use_is_flagged():
    c = _brain()
    e, aa = _sim_1600()
    house = next(a for a in e.agents if a.name == "Casa Aguirre")
    house.buildings[0].workers = 30
    ok, msg = aa.apply(e, "Casa Aguirre", "STOCK cloth 4", e.turn, c.GOOD_ES)
    assert ok and "AVISO" in msg
    m = c.HouseMemory("X")
    for t in range(1, 6):
        m.observe(t, "clothing", 25.0, 40 if t < 5 else 10, 10, 250.0, 40, 1000, 1500, 4, 20.0)
    f = [x for x in m.findings() if "at your own best rate" in x]
    assert f and "check" not in f[0] and "STOCK" not in f[0]          # the fact, without advice


def test_when_the_model_is_silent_a_cast_house_holds_its_orders():
    c = _brain()
    from c1600.orders import agent_actions
    def boom(prompt, model):
        raise RuntimeError("timed out")
    c.PROVIDER_CALLS["fake"] = boom
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre"}
        brain = c.Cerebro(provider="fake", background=False, cast=["Casa Aguirre"], governor_every=0)
        brain.on_action = lambda n, a, t: agent_actions.apply(e, n, a, e.turn, c.GOOD_ES)
        for _ in range(5):
            brain.submit(e.run_turn())
        assert {t["action"] for t in brain.thoughts_since(0)} == {"HOLD"}
        assert not brain.mem["Casa Aguirre"].orders        # a missed call is not an order: asked again next turn
        assert brain.status()["cast_turns_missed"] == 5 and brain.status()["plans_new"] == 0
    finally:
        c.PROVIDER_CALLS.pop("fake", None); agent_actions.PERSISTENT_HOUSES = set()


def test_cast_house_is_asked_on_a_cadence_and_when_something_changes():
    brain, _ = _memory_after(15, every=3)
    st = brain.status()
    asked = [o["turn"] for o in brain.mem["Casa Aguirre"].orders]
    assert asked[0] == 1 and st["cast_turns_rested"] >= 3 and len(asked) + st["cast_turns_rested"] == 15   # 3 measured (11 asked before E15, 10 after; 12 since 2026-12-08: asked once when the Cabildo's candidates declare, turns 3, 7 and 11)
    assert all(b - a <= 3 for a, b in zip(asked, asked[1:]))           # never left longer than the cadence
    c = _brain()
    m = c.HouseMemory("X")
    for t in range(1, 6):
        m.observe(t, "clothing", 25.0, 20, 20 if t < 5 else 6, 500.0, 20, 1000 + 50 * t, 1500, 4, 20.0, "", 5)
    m.record_order(4, "HOLD", True, "")
    assert any("sales fell" in w for w in m.wake_reasons(5, every=3))    # woken early by a drop in sales
    m2 = c.HouseMemory("Y")
    for t in range(1, 6):
        m2.observe(t, "clothing", 25.0, 20, 20, 500.0, 20, 1000 + 50 * t, 1500, 4, 20.0, "", 5)
    m2.record_order(4, "HOLD", True, "")
    assert m2.wake_reasons(5, every=3) == []


def test_two_cast_houses_get_separate_calls_and_never_see_each_others_books():
    c = _brain()
    from c1600.orders import agent_actions
    seen = []
    def spy(prompt, model):
        seen.append(prompt)
        return _scripted(prompt, model)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón"]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        brain.decide_every = 1
        brain.on_action = lambda n, a, t: agent_actions.apply(e, n, a, e.turn, c.GOOD_ES)
        for _ in range(4):
            brain.submit(e.run_turn())
        assert len(seen) == 8                                             # one call per house per turn
        for p in seen:
            me = "Casa Aguirre" if "Answer now, for: Casa Aguirre" in p else "Compañía de Algodón"
            other = [n for n in cast if n != me][0]
            assert "### " + other not in p                               # no rival block
            assert p.count("-- YOUR MEMORY") == 1
        assert brain.mem["Compañía de Algodón"].rows[-1]["good"] == "clothing"   # main good of an integrated house
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def test_rivals_tab_and_forecasts_are_built_from_posted_prices():
    c = _brain()
    m = c.HouseMemory("Aguirre")
    mine  = [30, 30, 25, 25, 25, 20, 20, 20, 20, 20]          # this house cuts on turns 3 and 6
    theirs = [30, 30, 30, 26, 26, 26, 21, 21, 21, 21]         # the rival answers one turn later, both times
    for t, (p, r) in enumerate(zip(mine, theirs), start=1):
        m.observe(t, "clothing", p, 10, 10, p * 10.0, 5, 1000 + 10 * t, 1500, 4, r, "", 0, {"Compañía": r})
        m.score_expectations()
        if t == 2:
            m.record_expectation(t, "CUT they follow every move")       # right: 30 -> 26 by turn 5
        if t == 7:
            m.record_expectation(t, "**RAISE** to recover margin")      # wrong: it held at 21
    tab = " ".join(m.rivals_tab())
    assert "Compañía: asks 21.0 now" in tab and "after your 2 cuts it cut within 2 turns 2 times" in tab.lower()
    done = [e for e in m.expectations if e["right"] is not None]
    assert [e["right"] for e in done] == [True, False] and done[1]["did"] == "HOLD"
    assert m.expectations_tab()[0] == "Your forecasts of rivals: right 1 of 2."
    assert "Your rivals" in "\n".join(m.tabs(10))


def test_rivals_see_each_others_ordered_price_and_are_asked_to_forecast():
    c = _brain()
    from c1600.orders import agent_actions
    seen = []
    def spy(prompt, model):
        seen.append(prompt)
        return _scripted(prompt, model)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón"]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        brain.decide_every = 1
        brain.on_action = lambda n, a, t: agent_actions.apply(e, n, a, e.turn, c.GOOD_ES)
        for _ in range(6):
            brain.submit(e.run_turn())
        assert "EXPECT: [exactly one of CUT, HOLD or RAISE" in seen[-1] and "Your rivals (from what they have posted" in seen[-1]
        m = brain.mem["Casa Aguirre"]
        assert "Compañía de Algodón" in m.rows[-1]["rivals"]
        assert any(x["right"] is not None for x in m.expectations)          # forecasts get scored
        assert all("expect" in t for t in brain.thoughts_since(0))
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def _clothing_sim():
    from c1600.orders import agent_actions
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(4):
        e.run_turn()
    e.messages = type(e.messages)()          # a clean letter book: rule houses may already have written (marriages)
    return e, agent_actions, "Casa Aguirre", "Compañía de Algodón"


def test_gremio_forms_holds_the_floor_and_shares_the_market():
    e, aa, a, b = _clothing_sim()
    assert aa.apply(e, "Molino del Río", "GREMIO clothing 24", e.turn)[0] is False      # standing: not a maker
    assert aa.apply(e, a, "JOIN clothing", e.turn)[0] is False                           # nothing proposed yet
    assert aa.apply(e, a, "GREMIO clothing 24", e.turn)[0]
    assert aa.apply(e, a, "JOIN clothing", e.turn)[0] is False                           # cannot accept one's own
    assert aa.apply(e, b, "JOIN ropa", e.turn, {"clothing": "ropa"})[0]
    assert e.gremios.gremios["clothing"].members == [a, b]
    sold = {}
    for _ in range(6):
        for ag in e.agents:                     # both members ask the floor, as a member keeping it does
            if ag.name in (a, b):
                for bld in ag.buildings:
                    if "clothing" in getattr(bld, "ask_prices", {}):
                        bld.player_price_targets["clothing"] = 24.0
        log = e.run_turn()
        sold = {}
        for tr in log["trades"]:
            if tr["resource"] == "clothing" and tr["buyer"] == "TOWN" and tr["seller"] in (a, b):
                assert tr["price"] >= 24 * 0.995                                         # the floor holds
                sold[tr["seller"]] = sold.get(tr["seller"], 0.0) + tr["qty"]
        assert abs(log["flows"]["unexplained"]) < 1.0
    assert len(sold) == 2 and min(sold.values()) > 0.3 * max(sold.values())              # both sell: shared, not cheapest-first
    assert log["gremios"]["gremios"]["clothing"]["floor"] == 24.0
    assert aa.apply(e, b, "LEAVE clothing", e.turn)[0] and "clothing" not in e.gremios.gremios


def test_gremio_breach_is_fined_then_expelled_and_money_is_conserved():
    e, aa, a, b = _clothing_sim()
    aa.PERSISTENT_HOUSES = {a, b}
    try:
        aa.apply(e, a, "GREMIO clothing 24", e.turn)
        aa.apply(e, b, "JOIN clothing", e.turn)
        ok, msg = aa.apply(e, b, "PRICE clothing -20%", e.turn)
        assert ok and "infracción" in msg
        treasury_events = []
        for _ in range(8):
            log = e.run_turn()
            treasury_events += [x for x in log["gremios"]["events"] if x["kind"] in ("breach", "expelled", "dissolved")]
            assert abs(log["flows"]["unexplained"]) < 1.0
        kinds = [x["kind"] for x in treasury_events]
        assert kinds.count("breach") == config.GREMIO_MAX_BREACHES and "expelled" in kinds and "dissolved" in kinds
        assert aa.apply(e, a, "GREMIO clothing 24", e.turn)[0]
        assert aa.apply(e, b, "JOIN clothing", e.turn)[0] is False                       # barred
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_brain_shows_the_gremio_tab_and_wakes_on_a_proposal():
    c = _brain()
    from c1600.orders import agent_actions
    seen = {}
    def spy(prompt, model):
        name = re.search(r"Answer now, for: (.*)", prompt).group(1).strip()
        seen.setdefault(name, []).append(prompt)
        act = "GREMIO clothing 24" if name == "Casa Aguirre" and len(seen[name]) == 2 else "HOLD"
        return "### %s\nPLAN: KEEP\nAVOID: x\nACTION: %s\nEXPECT: HOLD\nMOOD: calculador\nVOICE: v" % (name, act)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón"]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        brain.decide_every = 50                                   # only events wake a house after its first order
        brain.on_action = lambda n, a, t: agent_actions.apply(e, n, a, e.turn, c.GOOD_ES)
        brain.mem_every = None
        for _ in range(2):
            brain.submit(e.run_turn())
        brain.decide_every = 1
        brain.submit(e.run_turn())                                # Aguirre's second call: proposes
        brain.decide_every = 50
        brain.submit(e.run_turn())                                # Algodón is woken by the proposal alone
        last = seen["Compañía de Algodón"][-1]
        # The rule-driven third maker (Obraje de Getsemaní) answers first and the guild forms without Algodón.
        assert "Postura (floor price): 24.00" in last and "You are NOT a member" in last
        assert "because:" in last and "gremio of clothing" in last
        assert "GREMIO <good> <floor price>" in last and "Any maker may propose one" in seen["Casa Aguirre"][0]
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def test_governor_orders_and_petitions_pass_the_same_gates():
    e, aa, a, b = _clothing_sim()
    gov = aa.GOVERNOR
    assert aa.apply(e, a, "TAX 3%", e.turn) == (False, "sólo el Gobernador puede ordenar eso")
    assert aa.apply(e, gov, "PRICE clothing -10%", e.turn)[0] is False and aa.last_decision["gate"] == "standing"
    assert aa.apply(e, a, "PETITION TARIFF clothing 60%", e.turn)[0]
    assert aa.apply(e, a, "PETITION TAX 3%", e.turn)[0] is False and aa.last_decision["gate"] == "rate"
    assert aa.apply(e, b, "PETITION TAX 2%", e.turn)[0]
    ok, msg = aa.apply(e, gov, "TARIFF clothing 60%", e.turn)                 # 25% -> 40%: one step
    assert ok and e.directives.trade_policy.import_tariff("clothing") == 0.40 and "granted in part" in msg
    assert aa.last_decision["house"] == gov and aa.last_decision["passed"]    # same decision record
    assert aa.apply(e, gov, "DENY " + b, e.turn)[0] and not e.petitions.open
    before = e.governor.tax_rate
    assert aa.apply(e, gov, "TAX 9%", e.turn)[0] and abs(e.directives.tax_rate_override - (before + 0.01)) < 1e-9
    e.governor.treasury = 500.0
    assert aa.apply(e, gov, "SPEND guardias 45", e.turn)[0]
    assert aa.apply(e, gov, "SPEND patrullas 900", e.turn)[0] and e.directives.spending_orders["patrols"] == 120.0   # rate
    e.governor.treasury = 100.0
    assert aa.apply(e, gov, "SPEND escolta 100", e.turn)[0] is False and aa.last_decision["gate"] == "means"
    assert aa.apply(e, gov, "SPEND patrullas auto", e.turn)[0] and "patrols" not in e.directives.spending_orders
    e.governor.treasury = 5000.0
    assert aa.apply(e, gov, "SPEND guarnición 300", e.turn)[0]
    log = e.run_turn(); log = e.run_turn()
    assert log["governor"]["situado_received"] == 600.0 and log["governor"]["garrison_spend"] == 300.0
    assert log["flows"]["outside"]["CORONA:situado"] == 600.0
    assert abs(log["governor"]["tax_rate"] - (before + 0.01)) < 1e-9 and log["governor"]["guards_spend"] == 45.0
    assert [p["outcome"] for p in log["petitions"]["closed"]] == ["granted in part", "denied"]
    assert abs(log["flows"]["unexplained"]) < 1.0
    assert aa.apply(e, gov, "TAX auto", e.turn)[0] and e.directives.tax_rate_override is None


def test_governor_in_the_cast_is_briefed_asked_and_remembered_like_a_house():
    c = _brain()
    from c1600.orders import agent_actions
    seen = {}
    def spy(prompt, model):
        name = re.search(r"Answer now, for: (.*)", prompt).group(1).strip()
        seen.setdefault(name, []).append(prompt)
        act = "HOLD"
        if name == "Casa Aguirre" and len(seen[name]) == 1:
            act = "PETITION TAX 3%"
        if name == c.GOVERNOR and "Casa Aguirre (house" in prompt:
            act = "TAX 3%"
        return "### %s\nPLAN: Sostener la caja HASTA QUE baje de 200 pesos\nAVOID: x\nACTION: %s\nEXPECT: HOLD\nMOOD: calculador\nVOICE: v" % (name, act)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        assert c.GOVERNOR == agent_actions.GOVERNOR
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", c.GOVERNOR]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        brain.decide_every = 50
        brain.on_action = lambda n, a, t: agent_actions.apply(e, n, a, e.turn, c.GOOD_ES)
        for _ in range(4):
            brain.submit(e.run_turn())
        g = seen[c.GOVERNOR]
        woke = [p for p in g[1:] if "a new petition has reached you" in p]       # woken by the inbox, not the calendar
        assert woke and all("turns since your last order" not in p for p in g[1:])
        w = woke[0]
        assert "TAX <rate>% | auto" in w and "SPEND <garrison|guards" in w and "situado" in w and "level of full effect" in w and "PRICE <good>" not in w and "HIRE" not in w
        assert "PETITION <TAX" in seen["Casa Aguirre"][0] and "TARIFF <good> <rate>%" not in seen["Casa Aguirre"][0].split("ACTION:")[1].split("]")[0]
        m = brain.mem[c.GOVERNOR]
        tax = [o for o in m.orders if o["action"] == "TAX 3%"]       # a later wake (treasury) may add a HOLD after it
        assert tax and tax[-1]["applied"] and m.plan and "books of the Real Hacienda" in w
        assert e.directives.tax_rate_override == 0.03
        last = [t for t in brain.thoughts_since(0) if t["name"] == c.GOVERNOR and t["action"] == "TAX 3%"][-1]
        assert last["action_applied"] and last["expect"] == ""
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def test_the_brain_has_no_path_to_the_simulation_but_on_action():
    """No drift: a model-driven agent, house or Governor, acts only through agent_actions.apply."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for f in ("c1600/brain/cerebro_cartagena.py", "c1600/brain/house_memory.py"):
        src = open(os.path.join(root, f), encoding="utf-8").read()
        for needle in ("import engine", "from engine", "c1600.sim.engine", "from c1600.sim import engine", "SimEngine(", "set_directives", ".tax_rate_override =",
                       "player_price_targets[", "player_worker_target =", "player_input_orders["):
            body = src.split("def _main(")[0]                 # the console demo at the bottom builds its own sim
            assert needle not in body, (f, needle)
    from c1600.orders import agent_actions
    assert all({"args", "standing", "limit", "es"} <= set(v) for v in agent_actions.VERBS.values())


def test_buyers_judge_each_offer_by_its_own_price():
    """A seller far above the rest is not simply handed what the cheap ones could not supply."""
    def sold_by_dear(flag):
        old = config.DEMAND_AT_OFFER_PRICE
        config.DEMAND_AT_OFFER_PRICE = flag
        try:
            e, aa, a, b = _clothing_sim()
            for ag in e.agents:
                if ag.name == a:
                    for bld in ag.buildings:
                        if "clothing" in getattr(bld, "ask_prices", {}):
                            bld.player_price_targets["clothing"] = 110.0
            total = 0.0
            for _ in range(6):
                log = e.run_turn()
                total += sum(tr["qty"] for tr in log["trades"]
                             if tr["resource"] == "clothing" and tr["buyer"] == "TOWN" and tr["seller"] == a)
                assert abs(log["flows"]["unexplained"]) < 1.0
            return total
        finally:
            config.DEMAND_AT_OFFER_PRICE = old
    assert config.DEMAND_AT_OFFER_PRICE is True
    assert sold_by_dear(True) < 0.6 * sold_by_dear(False)


def test_typed_orders_narrowed_schema_preview_and_gates():
    e, aa, a, b = _clothing_sim()
    op = aa.orders_open(e, a)
    assert "PRICE" in op["verbs"] and "TAX" not in op["verbs"] and "clothing" in op["goods"] and "rum" not in op["goods"]
    assert "JOIN" not in op["verbs"]                                         # nothing on the table to join
    gov = aa.orders_open(e, aa.GOVERNOR)
    assert {"TAX", "TARIFF", "SPEND"} <= set(gov["verbs"]) and "PRICE" not in gov["verbs"] and "DENY" not in gov["verbs"]
    sch = aa.decision_schema(e, a, ["calculador"])
    assert sch["properties"]["orders"]["items"]["properties"]["verb"]["enum"] == op["verbs"]
    orders = [{"verb": "HIRE", "n": 4, "where": "workshop"}, {"verb": "PRICE", "good": "clothing", "pct": -10},
              {"verb": "PRICE", "good": "rum", "pct": 5}]
    before = dict(aa.last_decision)
    next(x for x in e.agents if x.name == a).inventory["cloth"] = 200.0     # cloth on hand and hands busy: the hire gates pass
    for tl in e.log[-config.AGENT_HIRE_USE_TURNS:]:
        for row in next(x for x in tl["agents"] if x["name"] == a)["buildings"]:
            row["production_this_turn"] = {"clothing": 99}
    seen = aa.preview(e, a, orders, e.turn)
    assert [r["applied"] for r in seen] == [True, True, False] and seen[1]["effect"].endswith("pesos")
    house = next(x for x in e.agents if x.name == a)
    assert all(not bld.player_price_targets and bld.player_worker_target is None for bld in house.buildings)   # undone
    assert aa.last_decision == before                                        # and nothing recorded
    done = aa.apply_orders(e, a, orders + [{"verb": "HOLD"}], e.turn)
    assert [r["applied"] for r in done] == [True, True, False, False] and done[3]["gate"] == "rate"
    assert done[0]["text"] == "HIRE 4 sastrería" and "oficiales" in done[0]["effect"]
    aa.apply_orders(e, a, [{"verb": "GREMIO", "good": "clothing", "floor": 30}], e.turn)
    assert "JOIN" in aa.orders_open(e, b)["verbs"] and "JOIN" not in aa.orders_open(e, a)["verbs"]
    aa.apply_orders(e, a, [{"verb": "PETITION", "petition": {"verb": "TARIFF", "good": "clothing", "rate": 40}}], e.turn)
    assert "DENY" in aa.orders_open(e, aa.GOVERNOR)["verbs"] and "PETITION" not in aa.orders_open(e, a)["verbs"]


def test_cast_agent_answers_in_json_is_repaired_once_and_its_figures_are_filled_in():
    c = _brain()
    import json as _json; from c1600.orders import agent_actions
    calls = []
    def typed(prompt, model, schema=None):
        calls.append((prompt, schema))
        if "would be REFUSED" in prompt:                                    # the repair
            orders = [{"verb": "PRICE", "good": "clothing", "pct": -10}, {"verb": "HIRE", "n": 3, "where": "workshop"}]
        elif len(calls) == 1:
            orders = [{"verb": "PRICE", "good": "clothing", "pct": -10}, {"verb": "PRICE", "good": "rum", "pct": 5}]
        else:
            orders = []
        return _json.dumps({"plan": "Vender más HASTA QUE sobren existencias", "avoid": "x", "orders": orders,
                            "expect": None, "mood": "calculador",
                            "say": "Pongo la ropa a {1} y quedamos en {2}; en dos turnos veremos el stock."}, ensure_ascii=False)
    c.PROVIDER_CALLS["typed"] = typed
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre"}
        brain = c.Cerebro(provider="typed", background=False, cast=["Casa Aguirre"], governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        tl0 = e.run_turn()
        next(a for a in e.agents if a.name == "Casa Aguirre").inventory["cloth"] = 60.0      # cloth on hand: the hire gate lets hands in
        brain.submit(tl0)
        first, schema = calls[0]
        assert schema and "Answer with ONE JSON object" in first and "Orders open to you NOW" in first
        assert "ACTION: [exactly one order" not in first and '{"verb":"PRICE","good":"clothing","pct":-10}' in first
        assert len(calls) == 2 and "PRICE rum" in calls[1][0]                # one repair, naming the refused order
        t = brain.thoughts_since(0)[-1]
        assert t["action"] == "PRICE clothing -10%; HIRE 3 sastrería" and t["action_applied"]
        assert "{1}" not in t["voice"] and "pesos" in t["voice"] and "oficiales" in t["voice"]
        assert "turnos" not in t["voice"] and "vueltas" in t["voice"] and "existencias" in t["voice"]
        m = brain.mem["Casa Aguirre"]
        assert [o["action"] for o in m.orders] == ["PRICE clothing -10%", "HIRE 3 sastrería"]
        st = brain.status()
        assert st["answers_json"] == 2 and st["repairs_taken"] == 1 and st["speech_repairs"] >= 2 and st["typed_orders"]
        assert c.MAX_ORDERS_PER_DECISION == agent_actions.MAX_ORDERS
    finally:
        c.PROVIDER_CALLS.pop("typed", None); agent_actions.PERSISTENT_HOUSES = set()


def test_messages_offer_accept_deal_and_gremio_conserve_money():
    e, aa, a, b = _clothing_sim()
    A, B = aa._find_agent(e, a), aa._find_agent(e, b)
    B.inventory["cloth"] = 30.0
    before = e.money_stock()
    r = aa.apply_order(e, b, {"verb": "OFFER", "to": "casa aguirre", "terms": {"verb": "SELL", "good": "cloth", "qty": 20, "price": 7},
                              "words": "Paño de mi molino."}, e.turn)
    assert r["applied"] and r["text"] == "OFFER Casa Aguirre: SELL cloth 20 a 7 la pieza"
    assert aa.apply_order(e, b, {"verb": "OFFER", "to": a, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 28}}, e.turn)["applied"]
    assert aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 99}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, b, {"verb": "ACCEPT", "ref": 1}, e.turn)["applied"] is False        # not addressed to it
    cloth_a = float(A.inventory.get("cloth", 0.0))
    assert aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 1}, e.turn)["applied"]
    assert A.inventory["cloth"] == cloth_a + 20 and B.inventory["cloth"] == 10
    assert abs(e.money_stock() - before) < 1e-6                                                   # a transfer, not a mint
    assert aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 2}, e.turn)["applied"]
    assert e.gremios.gremios["clothing"].members == [b, a] and e.gremios.gremios["clothing"].floor == 28
    assert aa.apply_order(e, a, {"verb": "OFFER", "to": aa.GOVERNOR, "terms": {"verb": "BUY", "good": "cloth", "qty": 5, "price": 9}},
                          e.turn)["applied"] is False
    sent = [aa.apply_order(e, a, {"verb": "SAY", "to": b, "words": "Palabra {}.".format(i)}, e.turn)["applied"] for i in range(4)]
    assert sent.count(True) == config.MSG_MAX_PER_TURN and sent[-1] is False            # a cap on messages a turn
    log = e.run_turn()
    assert abs(log["flows"]["unexplained"]) < 1.0 and any(m["kind"] == "SAY" for m in log["messages"]["recent"])


def test_rule_houses_answer_offers_and_offers_lapse():
    e, aa, a, b = _clothing_sim()
    r = aa.apply_order(e, a, {"verb": "OFFER", "to": "Taller Moreau", "terms": {"verb": "BUY", "good": "cloth", "qty": 1, "price": 30}}, e.turn)
    assert r["applied"]
    seller = aa._find_agent(e, "Taller Moreau")
    seller.inventory["cloth"] = 5.0
    log = e.run_turn()
    out = [x for x in log["messages"]["events"] if x.get("kind") == "OUTCOME"]
    assert out and out[0]["outcome"] == "accepted"                    # a generous price, stock in store: the rule says yes
    aa.PERSISTENT_HOUSES = {b}
    try:
        assert aa.apply_order(e, a, {"verb": "OFFER", "to": b, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 30}}, e.turn)["applied"]
        for _ in range(config.MSG_OFFER_TTL + 1):
            log = e.run_turn()
        assert not e.messages.open                                      # a cast house that never answers: it lapses
    finally:
        aa.PERSISTENT_HOUSES = set()


@pytest.mark.slow
def test_cast_agents_see_their_letters_and_send_messages_in_json():
    c = _brain()
    import json as _json; from c1600.orders import agent_actions
    calls = {}
    def typed(prompt, model, schema=None):
        name = re.search(r"Answer now, for: (.*)", prompt).group(1).strip()
        calls.setdefault(name, []).append((prompt, schema))
        msgs = []
        if name == "Casa Aguirre" and len(calls[name]) == 1:
            msgs = [{"kind": "OFFER", "to": "Compañía de Algodón", "terms": {"verb": "GREMIO", "good": "clothing", "floor": 28},
                     "words": "Dejemos de bajar."}]
        if name == "Compañía de Algodón" and "OFFER GREMIO clothing postura 28" in prompt:
            ref = int(re.search(r"#(\d+) from Casa Aguirre", prompt).group(1))
            msgs = [{"kind": "ACCEPT", "ref": ref}]
        return _json.dumps({"plan": "KEEP", "avoid": "x", "orders": [], "messages": msgs, "expect": None,
                            "mood": "calculador", "say": "Sea."})
    c.PROVIDER_CALLS["typed"] = typed
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón"]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="typed", background=False, cast=cast, governor_every=0)
        brain.decide_every = 50
        agent_actions.wire(brain, e, c.GOOD_ES)
        for _ in range(3):
            brain.submit(e.run_turn())
        first = calls["Casa Aguirre"][0]
        assert "Messages you may send NOW" in first[0] and '"kind":"OFFER"' in first[0]
        assert "messages" in first[1]["properties"]
        reply = next(p for p, _s in calls["Compañía de Algodón"] if "OFFER GREMIO clothing postura 28" in p)
        assert "Letters (what other parties offer" in reply and 'they write: "Dejemos de bajar."' in reply
        assert "Casa Aguirre sends you an offer" in reply                      # woken by the letter
        assert e.gremios.gremios["clothing"].members == ["Casa Aguirre", "Compañía de Algodón"]
        assert brain.status()["messages_sent"] == 2
        assert any(o["action"].startswith("OFFER Compañía") for o in brain.mem["Casa Aguirre"].orders)
    finally:
        c.PROVIDER_CALLS.pop("typed", None); agent_actions.PERSISTENT_HOUSES = set()


def test_relations_record_what_passed_between_two_houses_and_the_chronicle_tells_it():
    e, aa, a, b = _clothing_sim()
    aa.PERSISTENT_HOUSES = {a, b, "Obraje de Getsemaní"}          # nobody answers by rule in this test
    try:
        aa.apply_order(e, b, {"verb": "OFFER", "to": a, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 30}}, e.turn)
        aa.apply_order(e, a, {"verb": "REJECT", "ref": 1}, e.turn)
        aa.apply_order(e, b, {"verb": "OFFER", "to": a, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 26}}, e.turn)
        aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 2}, e.turn)
        aa.apply_order(e, a, {"verb": "PETITION", "petition": {"verb": "TAX", "rate": 3}}, e.turn)
        aa.apply_order(e, aa.GOVERNOR, {"verb": "DENY", "house": a}, e.turn)
        aa.apply_order(e, a, {"verb": "PRICE", "good": "clothing", "pct": -30}, e.turn)       # under the floor
        told = []
        for _ in range(4):
            log = e.run_turn()
            told += log["chronicle"]
        pair = log["relations"]["|".join(sorted((a, b)))]
        assert pair["by"][b]["offered_gremio"] == 2 and pair["by"][a]["rejected"] == 1 and pair["by"][a]["accepted"] == 1
        assert pair["guild_turns"] >= 1 and pair["by"][a].get("broke_floor", 0) >= 1
        from c1600.systems import relations
        mine = " ".join(relations.lines_for(log["relations"], b))
        assert a in mine and "you made 2 (it accepted 1, refused 1)" in mine and "floor broken by you 0 times, by it" in mine
        gov = " ".join(relations.lines_for(log["relations"], a))
        assert "petitions: 1 filed; granted 0, in part 0, denied 1" in gov
        text = " ".join(told)
        assert "propone a Casa Aguirre un gremio de ropa" in text and "Queda formado el gremio de ropa" in text
        assert "por debajo de la postura" in text and "El Gobernador deniega la petición de Casa Aguirre" in text
    finally:
        aa.PERSISTENT_HOUSES = set()


@pytest.mark.slow
@pytest.mark.parametrize("start_1586", [False, True])
def test_a_briefing_stays_inside_its_token_budget(start_1586, monkeypatch):
    """Cost guard: what one call sends may not grow unnoticed. Raise the ceiling on purpose, or trim.
    With the 1586 start on, the cast's buildings are razed or damaged and the works lines are longest."""
    monkeypatch.setattr(config, "START_1586_THIRDS", start_1586)
    c = _brain()
    import json as _json; from c1600.orders import agent_actions
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        if "Answer now, for:" in prompt:
            seen.append((re.search(r"Answer now, for: (.*)", prompt).group(1).strip(), len(prompt) // 4,
                         len(_json.dumps(schema or {})) // 4))
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón", "El Gobernador"]
        if start_1586:                    # the worst case: every building of the cast is razed or damaged
            for i, b in enumerate(b for a in e.agents if a.name in cast for b in a.buildings):
                b.condition = ("razed", "damaged")[i % 2]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        for _ in range(24):
            brain.submit(e.run_turn())
        worst = max(seen, key=lambda x: x[1])
        assert worst[1] <= c.BRIEFING_TOKEN_BUDGET, "briefing of {} is ~{} tokens (budget {})".format(worst[0], worst[1], c.BRIEFING_TOKEN_BUDGET)
        assert max(x[2] for x in seen) <= c.SCHEMA_TOKEN_BUDGET
        late = [x[1] for x in seen[-6:]]; early = [x[1] for x in seen[6:12]]
        assert max(late) <= max(early) * 1.25                       # it does not keep growing with the run
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def test_the_chronicle_tells_every_world_event_in_spanish():
    from c1600.sim import chronicle; from c1600.sim import events as ev
    names = set(re.findall(r'name="([^"]+)"', open(ev.__file__, encoding="utf-8").read())) - {"Import Shipment"}
    assert names and names <= set(chronicle.WORLD_ES), sorted(names - set(chronicle.WORLD_ES))
    assert chronicle.entries({"events": [{"name": "Earthquake", "description": "Tremors..."}]}) == [chronicle.WORLD_ES["Earthquake"]]


@pytest.mark.slow
def test_options_table_projects_without_touching_the_real_city():
    import json as _json; from c1600.orders import agent_actions as aa
    def run(project):
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        sig, table = [], []
        for t in range(9):
            log = e.run_turn()
            if project and t in (4, 7):
                table = aa.options(e, "Casa Aguirre")
                aa.options(e, "Compañía de Algodón")
            sig.append(_json.dumps({"m": log["market"], "f": log["flows"]}, sort_keys=True, default=str) + str(round(e.money_stock(), 4)))
        return sig, table, e
    plain, _, _ = run(False)
    projected, table, e = run(True)
    assert plain == projected                                         # the real simulation never notices
    text = "\n".join(table)
    assert "change nothing" in text and "PRICE clothing -10%" in text and "HIRE 4 sastrería" in text and "unsold at end" in text
    assert "...and rivals cut 10% too" in text and "...and rivals raise 10% too" in text
    assert len(e.log) == 9 and aa._DRY is False
    from c1600.sim import ledger
    assert ledger.CURRENT is e.ledger


def test_cast_house_is_shown_its_options_in_the_typed_briefing():
    c = _brain()
    from c1600.orders import agent_actions
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        seen.append(prompt)
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre"}
        brain = c.Cerebro(provider="spy", background=False, cast=["Casa Aguirre"], governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        brain.submit(e.run_turn())
        assert "What the house's books project for the next 3 turns" in seen[0] and "change nothing" in seen[0]
        brain.show_options = False
        for _ in range(3):
            brain.submit(e.run_turn())
        assert "What the house's books project" not in seen[-1]
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def test_lessons_are_checked_against_the_books():
    c = _brain()
    m = c.HouseMemory("X")
    # Hands stand half idle throughout. Every sixth turn the house hires and worth then falls for three
    # turns; three turns later it sets its input level and worth then rises for three.
    worth = 1000.0
    for t in range(1, 22):
        m.observe(t, "clothing", 25.0, 4, 4, 100.0, 20, 500, worth, 5, 24.0, "no cloth", 0)
        if t <= 18:
            if t % 6 == 1:
                m.record_order(t, "HIRE 4 workshop", True, "ok")
            elif t % 6 == 4:
                m.record_order(t, "STOCK cloth 60", True, "ok")
        worth += -50 if t % 6 in (1, 2, 3) else 70
    res = m.test_lesson("IDLE_HANDS", "HIRE")
    assert res["did"] >= 3 and res["did_up"] == 0 and res["other_up"] > 0
    out = m.apply_reflection(21, "LESSON: CUANDO los oficiales quedan ociosos por falta de paño HACER contratar más PORQUE así se trabaja [WHEN=IDLE_HANDS DO=HIRE]\n"
                                 "LESSON: CUANDO los oficiales quedan ociosos por falta de paño HACER subir la reserva de paño PORQUE tras hacerlo subió el caudal [WHEN=IDLE_HANDS DO=STOCK]\n"
                                 "CREED: Hombre de libros y de pocas palabras.")
    assert out["lessons_refused"] == 1 and len(m.lessons) == 1 and m.lessons[0]["do"] == "STOCK"
    assert "[WHEN=" not in m.lessons[0]["text"]
    tab = "\n".join(m.tabs(15))
    assert "the books: in that situation, worth grew more than your usual over the next 3 turns after" in tab
    assert "Refused earlier, the books said otherwise" in m.reflection_prompt(15, "x", "Spanish")
    assert "[WHEN=<situation> DO=<move>]" in m.reflection_prompt(15, "x", "Spanish")
    m.add_lesson(15, "CUANDO llueve HACER nada PORQUE sí, sin prueba ninguna")
    assert "UNTESTED: it carries no test" in "\n".join(m.tabs(15))
    g = c.OfficeMemory("El Gobernador")
    assert "[WHEN=" not in g.reflection_prompt(1, "x", "Spanish")


@pytest.mark.slow
def test_every_house_is_a_family_that_ages_dies_and_is_succeeded():
    a = _run(1700, 24)
    b = _run(1700, 24)
    pa, pb = a.log[-1]["people"], b.log[-1]["people"]
    assert pa["households"] == pb["households"]                              # the people have their own, seeded dice
    assert set(pa["households"]) >= {x.name for x in a.agents} and pa["year"] == 24 // config.TURNS_PER_YEAR
    kinds = [x["kind"] for L in a.log for x in L["people"]["events"]]
    assert "succession" in kinds and "birth" in kinds
    told = " ".join(line for L in a.log for line in L["chronicle"])
    assert "Muere don" in told and ("hereda su hijo" in told or "sobrino" in told or "mayordomo" in told)
    assert all(abs(L["flows"]["unexplained"]) < 1.0 for L in a.log)
    assert all(h["head"] and h["head"]["alive"] for h in pa["households"].values() if not h["steward"])


def test_marriage_by_letter_moves_the_dowry_and_makes_kin_and_can_pass_a_house_to_the_son_in_law():
    e, aa, a, b = _clothing_sim()
    P = e.people
    A, B = P.households[a], P.households[b]
    for h, sex, nm in ((A, "m", "Diego"), (B, "f", "Leonor")):            # a son of age in one house, a daughter in the other
        h["members"] = [p for p in h["members"] if p["role"] != "child"]
        h["members"].append(dict(P._person(sex, 22, h["surname"], "child"), name=nm))
    assert aa.apply_order(e, a, {"verb": "OFFER", "to": b, "terms": {"verb": "MARRY", "son_of": b, "dowry": 100}}, e.turn)["applied"] is False
    before = e.money_stock()
    ga, gb = aa._find_agent(e, a).gold, aa._find_agent(e, b).gold
    r = aa.apply_order(e, a, {"verb": "OFFER", "to": b, "terms": {"verb": "MARRY", "son_of": a, "dowry": 300}}, e.turn)
    assert r["applied"] and "MARRY" in r["text"]
    assert "MARRY" in aa.decision_schema(e, a, ["calculador"])["properties"]["messages"]["items"]["properties"]["terms"]["properties"]["verb"]["enum"]
    assert aa.apply_order(e, b, {"verb": "ACCEPT", "ref": 1}, e.turn)["applied"]
    assert aa._find_agent(e, a).gold == ga + 300 and aa._find_agent(e, b).gold == gb - 300 and abs(e.money_stock() - before) < 1e-6
    assert P.kin[a] == [b] and P.kin[b] == [a] and P.eligible(a, "m") is None
    log = e.run_turn()
    assert any("casa con doña Leonor" in line for line in log["chronicle"])
    assert log["relations"]["|".join(sorted((a, b)))]["kin"] is True
    from c1600.systems import people
    assert "Kin by marriage: " + b in "\n".join(people.household_lines(log["people"], a))
    # Algodón's head dies with no son: the house passes to the son-in-law, of Aguirre's family
    B["members"] = [p for p in B["members"] if not (p["role"] == "child" and p["sex"] == "m")]
    P._succeed(b, e.turn)
    assert B["held_by"] == a and P.head(b)["name"] == "Diego"


def test_a_new_head_brings_his_own_temper_and_inherits_the_lessons():
    c = _brain()
    from c1600.orders import agent_actions
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        seen.append(prompt)
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre"}
        brain = c.Cerebro(provider="spy", background=False, cast=["Casa Aguirre"], governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        brain.submit(e.run_turn())
        assert "Your household (year" in seen[0] and "head of this house" in seen[0]
        m = brain.mem["Casa Aguirre"]
        m.add_lesson(1, "CUANDO sobre género HACER rebaja PORQUE así lo dicen los libros")
        m.set_creed(1, "Hombre de volumen y de riesgo, sin paciencia.")
        H = e.people.households["Casa Aguirre"]
        H["members"] = [p for p in H["members"] if p["role"] != "child"] + [dict(e.people._person("m", 25, H["surname"], "child"), temper="Cautious Merchant")]
        e.people._succeed("Casa Aguirre", e.turn)
        brain.submit(e.run_turn())
        assert m.creed == "" and m.lessons[0]["text"].startswith("(heredada) ")
        assert "the old head has died" in seen[-1] and c.PERSONAS["Cautious Merchant"][:40] in seen[-1]
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


@pytest.mark.slow
def test_residencia_confirms_or_removes_the_governor_on_the_record():
    from c1600.systems import residencia
    a = _run(1700, 13)
    res = a.log[-1]["residencia"]
    assert res["last"] and res["last"]["turn"] == config.RESIDENCIA_EVERY_YEARS * config.TURNS_PER_YEAR and res["term"] == 2
    assert any("Residencia: el gobernador" in line for L in a.log for line in L["chronicle"])
    # A Governor who pays no garrison and lets the chest fill is removed, and another man arrives.
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    from c1600.orders import agent_actions as aa
    e.run_turn()
    assert aa.apply(e, aa.GOVERNOR, "SPEND garrison 0", e.turn)[0]
    first = e.residencia.governor["name"]
    told = []
    for _ in range(12):
        log = e.run_turn()
        told += log["chronicle"]
    last = log["residencia"]["last"]
    assert last["removed"] and "garrison" in last["failed"] and e.residencia.governor["name"] != first
    assert any("es depuesto por" in line for line in told)
    text = "\n".join(residencia.lines(log["residencia"]))
    assert "Your residencia: the Crown audits this term in" in text and "was REMOVED" in text


@pytest.mark.slow
def test_rule_houses_seek_marriages_through_the_same_gates():
    married = 0
    for seed in (1700, 42):
        e = _run(seed, 40)
        married += sum(1 for L in e.log for x in L["people"]["events"] if x["kind"] == "marriage")
        assert all(abs(L["flows"]["unexplained"]) < 1.0 for L in e.log)
    assert married >= 1


def test_the_order_cap_can_be_lowered_for_measuring(monkeypatch):
    """CEREBRO_MAX_ORDERS lowers the cap in the gate and in the brain alike; it can never raise it."""
    from c1600.orders import agent_actions
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "cerebro"))
    from c1600.brain import cerebro_cartagena as c
    assert agent_actions.max_orders() == c._max_orders() == agent_actions.MAX_ORDERS
    monkeypatch.setenv("CEREBRO_MAX_ORDERS", "1")
    assert agent_actions.max_orders() == c._max_orders() == 1
    assert c._orders_phrase() == "One order per answer"
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    got = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HOLD"}, {"verb": "HOLD"}], sim.turn)
    assert got[0]["applied"] and not got[1]["applied"] and got[1]["gate"] == "rate"
    monkeypatch.setenv("CEREBRO_MAX_ORDERS", "9")
    assert agent_actions.max_orders() == c._max_orders() == agent_actions.MAX_ORDERS


def test_the_buildings_table_shows_where_input_is_short_and_hiring_names_each_building():
    from c1600.orders import agent_actions
    sim = SimEngine(seed=1700, verbose=False)
    for _ in range(5):
        sim.run_turn()
    o = agent_actions.orders_open(sim, "Compañía de Algodón", None)
    rows = {r["where"]: r for r in o["buildings"]}
    assert set(rows) == {"farm", "mill", "workshop"}
    w = rows["workshop"]
    assert w["takes"].endswith("cloth") and w["can_make"] is not None and w["enough_for"] is not None
    assert rows["farm"]["can_make"] is None and rows["farm"]["on_hand"] is None
    hire = [l for l in o["help"] if '"verb":"HIRE"' in l]
    assert len(hire) == 3 and all('"where":"{}"'.format(r["name"]) in "".join(hire) for r in rows.values())
    a = next(x for x in sim.agents if x.name == "Compañía de Algodón")
    a.inventory["cloth"] = 0.0                       # no cloth, and the mill made none: the workshop's hands will stand idle
    for b in a.buildings:
        b.production_this_turn = {}
    w = {r["where"]: r for r in agent_actions.orders_open(sim, "Compañía de Algodón", None)["buildings"]}["workshop"]
    assert w["enough_for"] == 0 and w["can_make"] > 0


def test_a_lesson_is_untested_until_tried_three_times_and_the_options_table_counts_followed_cuts():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "cerebro"))
    from c1600.brain import cerebro_cartagena as c
    from c1600.brain.house_memory import HouseMemory
    m = HouseMemory("Casa X")
    m.rows = [{"turn": t, "price": 20.0, "made": 2 if t > 3 else 10, "sold": 2, "stock": 0, "hands": 10, "cash": 100.0,
               "worth": 100.0 + t, "rivals": {"Casa Y": 20.0}} for t in range(1, 9)]
    m.orders = [{"turn": 5, "action": "HIRE 4", "applied": True}]
    s = m.lesson_support({"when": "IDLE_HANDS", "do": "HIRE"})
    assert s.startswith("UNTESTED") and "2 time" in s
    assert m.lesson_support({"text": "x"}).startswith("UNTESTED")
    assert HouseMemory._contradicted({"did": 3, "did_up": 1, "other": 2, "other_up": 2})
    assert not HouseMemory._contradicted({"did": 2, "did_up": 0, "other": 2, "other_up": 2})
    # my cut on turn 4, the rival's on turn 5: one cut, followed once
    for x in m.rows:
        x["price"] = 20.0 if x["turn"] < 4 else 17.0
        x["rivals"] = {"Casa Y": 20.0 if x["turn"] < 5 else 17.0}
    assert m.followed() == {"cut": (1, 1)}
    rows = ["  move                             made   sold  takings  cash change  unsold at end  hands",
            "  PRICE clothing -10%                 6      8      185          -23              0      6",
            "    ...and rivals cut 10% too         6      8      185          -23              0      6"]
    out = c.seen_before(rows, m.followed())
    assert out[0].endswith("rivals did so before") and out[2].endswith("1 of your 1 cuts") and out[1] == rows[1]


def test_no_more_hands_are_hired_where_the_input_does_not_feed_those_already_there():
    from c1600.orders import agent_actions
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    a.inventory["cloth"] = 0.0
    r = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]
    assert not r["applied"] and r["gate"] == "means" and "primero insumo" in r["message"]
    a.inventory["cloth"] = 60.0
    r = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]
    assert r["applied"]
    al = next(x for x in sim.agents if x.name == "Compañía de Algodón")       # a farm takes no input: never gated
    assert agent_actions.apply_orders(sim, al.name, [{"verb": "HIRE", "n": 2, "where": "farm"}], sim.turn)[0]["applied"]


def test_skill_of_the_hands_is_off_by_default_and_when_on_hiring_dilutes_and_work_teaches(monkeypatch):
    sim = SimEngine(seed=1700, verbose=False)
    b = next(x for a in sim.agents for x in a.buildings if getattr(x, "building_type", "") == "workshop")
    assert not config.SKILLS_ENABLED and b.skill_mult() == 1.0 and b.skill_wage_mult() == 1.0
    b.skill_tick(True)
    assert b.skill == config.SKILL_START                      # off: nothing moves
    monkeypatch.setattr(config, "SKILLS_ENABLED", True)
    b.workers, b._skill_hands, b.skill = 10, 10, 3.0
    assert abs(b.skill_mult() - 1.10) < 1e-9 and abs(b.skill_wage_mult() - 1.06) < 1e-9 and b.skill_level() == 3
    monkeypatch.setattr(config, "SKILL_NEW_HAND", 1.0)
    b.workers = 20                                            # ten new hands at level 1: the average falls to 2
    b.skill_tick(False)
    assert abs(b.skill - 2.0) < 1e-9 and b._skill_hands == 20
    b.skill_tick(True)                                        # a turn of work
    assert abs(b.skill - (2.0 + config.SKILL_LEARN["workshop"])) < 1e-9
    b.workers = 5                                             # dismissing changes nothing
    b.skill_tick(False)
    assert abs(b.skill - (2.0 + config.SKILL_LEARN["workshop"])) < 1e-9
    b.skill = 9.0
    b.skill_tick(True)
    assert b.skill == config.SKILL_MAX


def test_no_more_hands_where_those_already_there_stood_idle_these_last_turns():
    from c1600.orders import agent_actions
    sim = SimEngine(seed=1700, verbose=False)
    for _ in range(4):
        sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    b = next(x for x in a.buildings if x.building_type == "workshop")
    a.inventory["cloth"] = 200.0                               # cloth in store now, so the first gate lets it pass
    for tl in sim.log[-3:]:                                     # ...but the books say the hands made nothing for three turns
        me = next(x for x in tl["agents"] if x["name"] == "Casa Aguirre")
        for row in me["buildings"]:
            row["workers"], row["production_this_turn"] = 12, {}
    made, could, turns = agent_actions.hands_used(sim, "Casa Aguirre", b)
    assert made == 0 and could > 0 and turns == 3
    r = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]
    assert not r["applied"] and r["gate"] == "means" and "últimas 3 vueltas" in r["message"]
    for tl in sim.log[-3:]:
        me = next(x for x in tl["agents"] if x["name"] == "Casa Aguirre")
        for row in me["buildings"]:
            row["production_this_turn"] = {"clothing": 99}
    assert agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]["applied"]


def test_the_journal_is_set_aside_when_it_grows_too_large(tmp_path):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "cerebro"))
    from c1600.brain import cerebro_cartagena as c
    j = tmp_path / "cerebro_journal.txt"
    j.write_text("x" * 10, encoding="utf-8")
    assert c.rotate_journal(str(j), max_mb=1) is None and j.exists()          # small: left alone
    made = []
    for i in range(4):
        j.write_text("run {}".format(i) * 100, encoding="utf-8")
        new = c.rotate_journal(str(j), max_mb=0.0001, keep=2)
        assert new and not j.exists()
        os.replace(new, new.replace(".txt", "_{}.txt".format(i)))             # same second: keep the names apart
        made.append(i)
    kept = sorted(p.name for p in tmp_path.iterdir())
    assert len(kept) == 2 and "run 3" in (tmp_path / kept[-1]).read_text(encoding="utf-8")


@pytest.mark.slow
def test_the_briefing_worst_case_with_an_auction_open_and_many_offers_stays_inside_its_budget(monkeypatch):
    """PR #12 note, finding 3: the budget was checked on one sample with no headroom, and
    the open offers in the letters section had no cap. Worst case: the 1586 start with
    every building of the cast razed or damaged, a stretch of the wall cried all run
    (the BID line and its fields), and every turn twelve houses each send every cast
    member an offer with the longest words a letter may carry. Only
    config.BRIEFING_MAX_OPEN_OFFERS of them are listed, so the briefing has a bound."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", -1e9)    # cried at once...
    monkeypatch.setattr(config, "MURALLA_AUCTION_TURNS", 1000)     # ...and open all run
    c = _brain()
    import json as _json; from c1600.orders import agent_actions; from c1600.systems import messages
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        if "Answer now, for:" in prompt:
            seen.append((re.search(r"Answer now, for: (.*)", prompt).group(1).strip(), len(prompt) // 4,
                         len(_json.dumps(schema or {})) // 4, "BID" in prompt, prompt.count(": OFFER ")))
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón", "El Gobernador"]
        pledged = _censos_for_the_bound(monkeypatch, e, cast, sorted((a.name for a in e.agents if a.name not in cast),
                                                                     key=lambda n: (-len(n), n)))
        for i, b in enumerate(b for a in e.agents if a.name in cast for b in a.buildings):
            b.condition = ("razed", "damaged")[i % 2]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        senders = [a.name for a in e.agents if a.name not in cast][:12]
        words = ("Muy señor mío, " + "le ruego considere esta oferta con la prudencia de siempre; " * 6)[:messages.MAX_WORDS]
        for _ in range(16):
            for to in cast:
                for frm in senders:
                    e.messages.post(e.turn, "OFFER", frm, to, {"verb": "SELL", "good": "cut_timber", "qty": 99999, "price": 99999.5}, words)
            for a in [x for x in e.agents if x.name in cast and x.name != "El Gobernador"]:
                a.gold = max(float(a.gold), 5000.0)               # REDIMIR and the remates' BID in the schema (QA 2026-12-17, F5)
            tl = e.run_turn()
            for cz in pledged:
                cz["arrears"] = 0.0
            brain.submit(tl)
        assert e.muralla.auction is not None
        houses = [x for x in seen if x[0] != "El Gobernador"]
        assert any(x[3] for x in houses)                                      # the BID line was in the briefing
        assert max(x[4] for x in seen) == config.BRIEFING_MAX_OPEN_OFFERS     # offers listed: capped
        worst = max(seen, key=lambda x: x[1])
        assert worst[1] <= c.BRIEFING_TOKEN_BUDGET, "briefing of {} is ~{} tokens (budget {})".format(worst[0], worst[1], c.BRIEFING_TOKEN_BUDGET)
        assert max(x[2] for x in seen) <= c.SCHEMA_TOKEN_BUDGET
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def _fill_every_list(tl: dict, cast: list, houses: list, goods: list, words: str) -> None:
    """Every list a briefing reads from the turn log, filled far past its cap with the longest
    names and figures (QA 2026-12-04, finding 4): debts both ways, cases, landings off the
    books, gifts, grants, goods held by the Crown, gremios with every house in them, the
    Cabildo with every house standing and voting, inquiries after the books, a household
    with many children and kin, a petition from every house, answers and words in the letters.
    Texts the engine writes (motions, petitions, terms) are the longest it writes; words are
    messages.MAX_WORDS long."""
    gov = "El Gobernador"
    big, t = 999999.5, int(tl.get("turn", 0))
    many = range(40)
    pol = tl.setdefault("politics", {})
    pol["loans"] = [{"id": 9000 + 2 * i + k, "lender": (houses[i % len(houses)] if k else c), "borrower": (c if k else houses[i % len(houses)]),
                     "balance": big - i, "rate": 0.25, "due": 1, "kind": "loan"}
                    for c in cast for i in many for k in (0, 1)]
    pol["docket"] = [{"kind": "case", "case_kind": ("debt", "denounce")[i % 2], "id": 8000 + i, "house": houses[i % len(houses)],
                      "against": cast[i % len(cast)], "amount": big, "filed": t} for i in many]
    pol["_mine"] = {c: [{"qty": big, "good": goods[i % len(goods)], "turn": t, "cost": big, "status": "found"} for i in many] for c in cast + [gov]}
    pol["gifts"] = [{"from": houses[i % len(houses)], "to": to, "amount": big, "turn": t} for i in many for to in cast + [gov]] + \
                   [{"from": c, "to": houses[i % len(houses)], "amount": big, "turn": t} for i in many for c in cast]
    pol["grants"] = [{"turn": t, "house": c, "what": "industry", "revoked": bool(i % 2)} for i in many for c in cast]
    pol["impounded"] = {h: {g: big for g in goods} for h in houses + cast}
    tl["gremios"] = {"gremios": {g: {"good": g, "floor": big, "members": houses + cast, "since": t,
                                     "breaches": {h: 2 for h in houses + cast}, "fines": {h: big for h in houses + cast},
                                     "motion": {"by": houses[0], "floor": big, "agreed": houses + cast}} for g in goods},
                     "proposals": {}, "events": []}
    # The cast sits (QA 2026-12-08: a seated house reads the council's menu), the last election is told, Honra is shown.
    tl["cabildo"] = {"seats": {h: ("alcalde" if i < 2 else "regidor") for i, h in enumerate(cast + houses[:8 - len(cast)])},
                     "candidates": houses + cast, "ballots": {c: houses[0] for c in cast}, "next_election": t + 4,
                     "last_result": {h: 99 for h in houses + cast}, "term_from": t,
                     "motions": [{"id": 700 + i, "by": houses[i % len(houses)], "text": "proponer a {} para licencia de comercio".format(houses[0]), "status": ("open", "passed")[i % 2],
                                  "votes": {h: bool(j % 2) for j, h in enumerate(houses + cast)}} for i in many],
                     "tasas": {g: {"cap": big, "until": t + 99} for g in goods}}
    intel = tl.setdefault("intel", {})
    intel["watched"] = {c: [{"by": houses[i % len(houses)], "turn": t} for i in many] for c in cast + [gov]}
    tl["people"] = {"year": 99, "events": [], "households": {c: {
        "head": {"name": "Bartolomé Hernández de Villalobos", "age": 99}, "steward": False, "surname": "Hernández de Villalobos y Mendoza",
        "spouse": {"name": "María de la Concepción", "age": 99},
        "children": [{"name": "Juan Nepomuceno de Villalobos", "sex": "m", "age": 99, "married": True} for _ in many],
        "married_out": [{"name": "María de los Dolores", "into": h} for h in houses],
        "kin": houses, "held_by": houses[0],
        "character": {"traits": ["codicioso", "envidioso"], "trait_notes": ["quiere saber lo que otros callan", "gana amigos con la mano abierta"],
                      "want": "ruina", "want_text": "ver caer a {}".format(houses[0]), "rival": houses[0]}} for c in cast}}
    tl["laurels"] = {h: {"mando": 999.5, "honra": 999.5 - i, "sombra": 999.5} for i, h in enumerate(houses + cast)}
    pet = tl.setdefault("petitions", {})
    pet["open"] = {h: {"text": "TARIFF cured_tobacco 150%", "turn": t} for h in houses + cast}       # the longest order text
    # The city's news, past the briefing's cap of 6 with the longest descriptions it keeps (160 characters): the
    # sample drew 1 to 3 (QA 2026-12-17, water F5).
    tl["events"] = [{"name": "Yellow Fever Outbreak", "description": words} for _ in range(8)] + list(tl.get("events") or [])
    mb = tl.setdefault("messages", {})
    mb["recent"] = list(mb.get("recent") or []) + [
        {"id": 6000 + i, "from": c, "to": houses[i % len(houses)], "kind": "OFFER", "terms_text": "SELL cut_timber 99999 a 99999.5 la pieza", "outcome": "rejected", "note": words}
        for i in many for c in cast] + [
        {"id": 7000 + i, "from": houses[i % len(houses)], "to": c, "kind": "SAY", "turn": t, "words": words}
        for i in many for c in cast + [gov]]


def _censos_for_the_bound(monkeypatch, e, cast, houses):
    """The convent's lines at their longest (QA 2026-12-17, F1): every cast building pledged, those razed by the 1586
    start too (pledged, then burned: a state the game reaches), so one house has more censos than a briefing shows; and
    more remates open than a briefing offers, seized from the houses with the longest names. A free building's CENSO
    offer (~57 tokens) weighs what the censo line and REDIMIR it would stand for do (~58), so pledging all is the bound.
    Nothing is seized from the cast and no remate closes in the run. Returns the cast's censos."""
    from c1600.systems import censos
    monkeypatch.setattr(config, "CENSO_ARREARS_TURNS", 1000)
    monkeypatch.setattr(config, "CENSO_REMATE_TURNS", 1000)
    cb = e.censos
    for a in [a for a in e.agents if a.name in cast]:
        for b in a.buildings:
            was = b.condition
            b.condition = "sound" if was == "razed" else was
            if censos.unfit(b) is None:
                assert cb.take(e, a, a.name, b, {"amount": float(int(cb.most_on(b)))}, e.turn, False)[0]
            b.condition = was
    for name in houses:
        if len(cb.open_remates()) > config.CENSO_OFFER_MAX:
            break
        h = next(a for a in e.agents if a.name == name)
        b = next((b for b in getattr(h, "buildings", None) or [] if censos.unfit(b) is None), None)
        if b is not None and isinstance(getattr(h, "licenses", None), set) and \
                cb.take(e, h, name, b, {"amount": float(config.CENSO_MIN)}, e.turn, False)[0]:
            cb._seize(e, cb.on_building(b), h, e.turn, "rezago")
    pledged = [c for c in cb.open_censos() if c["house"] in cast]
    assert len(cb.open_remates()) > config.CENSO_OFFER_MAX and any(
        sum(c["house"] == h for c in pledged) > config.CENSO_BRIEF_MAX for h in cast)
    return pledged


def _fiel_for_the_bound(e, cast, houses, officer=None):
    """The Fiel Ejecutor's lines at their longest (fiel.py): a tasa on every good, high enough not to bind, so every good
    a cast house sells has its OVERCHARGE; one cast house the only regidor (officer; else the first), so it is the officer
    every turn and its INSPECT meets every other long line (QA 2026-12-18, F3: two regidores in turn missed them); and as
    many actas open against each as can be (FIEL_GRACE_TURNS: one a turn, collected after that many), their officer the
    house with the longest name."""
    from c1600.sim.resources import BASE_PRICES as _bp
    from c1600.systems import fiel
    for g in _bp:
        e.cabildo.tasas[g] = round(_bp[g] * 50.0, 2)
        e.cabildo._tasa_until[g] = e.turn + 1000
    e.cabildo.seats = dict({h: o for h, o in e.cabildo.seats.items() if o != "regidor"},
                           **{officer or next(h for h in cast if h != "El Gobernador"): "regidor"})
    fb = fiel.book(e)
    for aid in [k for k, a in fb.actas.items() if a.get("_bound")]:
        fb.actas.pop(aid)
    for h in cast:
        if h == "El Gobernador":
            continue
        for _ in range(int(config.FIEL_GRACE_TURNS)):
            aid, fb.next_id = fb.next_id, fb.next_id + 1
            fb.actas[aid] = {"id": aid, "house": h, "officer": houses[0], "goods": {}, "excess": 9999.5, "fine": 19999.0,
                             "turn": e.turn, "due": e.turn + 1000, "status": "open", "bribe": None, "_bound": True}


def _abasto_for_the_bound(e, holder, houses):
    """The abasto's lines at their longest (abasto.py): the holder makes every staple (a house may found a cistern and
    the meat mill, QA 2026-12-18 loose-ends, F1), holds each contract while it is cried again, so its briefing carries
    the contract line and the bid line of every row, with the longest figures; the lowest bid a rival's. Put in after a
    turn for its briefing and taken out before the next (_abasto_out), so the run itself is not fined or changed."""
    from c1600.systems import abasto
    b = abasto.book(e)
    for g in abasto.table(e):
        lo, hi = abasto.bounds(g)
        b.contracts[g] = {"holder": holder, "price": hi, "since": e.turn, "until": e.turn + 1000, "short_turns": 2,
                          "fines": 99999.5, "behind": 9999.5, "last": {"turn": e.turn, "due": 9999.5, "sold": 9999.5,
                                                                        "behind": 9999.5, "short": 9999.5, "fine": 99999.5}}
        if abasto.dry_mult(g) != 1.0:
            b.contracts[g]["dry_price"] = round(hi * abasto.dry_mult(g), 2)
        b.auctions[g] = {"opened": e.turn, "closes": e.turn + 1000, "floor": lo, "ceiling": hi,
                         "bids": {houses[0]: {"price": round(hi - 0.01, 2), "turn": e.turn, "seq": 1}}, "_bound": True}
        b.contracts[g]["_bound"] = True


def _abasto_out(e):
    from c1600.systems import abasto
    b = abasto.book(e)
    for d in (b.contracts, b.auctions):
        for g in [g for g, x in d.items() if x.get("_bound")]:
            d.pop(g)


@pytest.mark.slow
@pytest.mark.parametrize("found", [False, True])
def test_the_briefing_with_every_list_full_stays_inside_its_budget(monkeypatch, found):
    """QA 2026-12-04, finding 4: the budget's 'bound' was a sample; the debts, the cases and the
    gremio lists had no cap (45 open debts took a briefing to 7,439). Every list a briefing
    reads is now capped in config (BRIEFING_MAX_*). The worst case here fills every one of
    them far past its cap, every turn, on top of the 1586 start with the cast's buildings
    razed or damaged, a stretch of the wall cried all run and twelve houses each sending every
    cast member an offer with the longest words: the briefing and the schema stay in budget.
    found: the cast's houses are also rich and in the Governor's favour, so their briefings carry
    the FOUND lines (QA 2026-12-10, finding 1: 9,022 tokens with three such lines)."""
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    monkeypatch.setattr(config, "MURALLA_TREASURY_FLOOR", -1e9)
    monkeypatch.setattr(config, "MURALLA_AUCTION_TURNS", 1000)
    c = _brain()
    import json as _json; from c1600.orders import agent_actions; from c1600.systems import messages
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
    import agent_eval
    seen = []
    def spy(prompt, model, schema=None):
        if "Answer now, for:" in prompt:
            seen.append((re.search(r"Answer now, for: (.*)", prompt).group(1).strip(), len(prompt) // 4,
                         len(_json.dumps(schema or {})) // 4, prompt))
        return agent_eval.scripted(prompt, model, schema)
    c.PROVIDER_CALLS["spy"] = spy
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        cast = ["Casa Aguirre", "Compañía de Algodón", "El Gobernador"]
        houses = sorted((a.name for a in e.agents if a.name not in cast), key=lambda n: (-len(n), n))
        pledged = _censos_for_the_bound(monkeypatch, e, cast, houses)
        from c1600.systems import abasto as _abasto
        _makes = agent_actions._makes
        monkeypatch.setattr(agent_actions, "_makes", lambda a, g: _makes(a, g) or (getattr(a, "name", None) == "Compañía de Algodón"
                                                                                    and g in _abasto.table(e)))
        for i, b in enumerate(b for a in e.agents if a.name in cast for b in a.buildings):
            b.condition = ("razed", "damaged")[i % 2]
        agent_actions.PERSISTENT_HOUSES = set(cast)
        brain = c.Cerebro(provider="spy", background=False, cast=cast, governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        senders = houses[:12]
        words = ("Muy señor mío, " + "le ruego considere esta oferta con la prudencia de siempre; " * 6)[:messages.MAX_WORDS]
        for _ in range(16):
            for to in cast:
                for frm in senders:
                    e.messages.post(e.turn, "OFFER", frm, to, {"verb": "SELL", "good": "cut_timber", "qty": 99999, "price": 99999.5}, words)
            for a in [x for x in e.agents if found and x.name in cast]:
                a.gold = 60000.0
                e.politics.gift(e.turn, a.name, "El Gobernador", 500.0)
            _abasto_out(e)
            tl = e.run_turn()
            _fill_every_list(tl, [x for x in cast if x != "El Gobernador"], houses, sorted(tl["market"]), words)
            for cz in pledged:                 # turn about: interest unpaid (the long line), or paid (a CENSO offered)
                cz["arrears"] = 9999.5 if e.turn % 2 else 0.0
            _fiel_for_the_bound(e, cast, houses, officer="Compañía de Algodón")   # the longer briefing of the two
            _abasto_for_the_bound(e, "Compañía de Algodón", houses)
            brain.submit(tl)
        worst = max(seen, key=lambda x: x[1])
        assert worst[3].count('"verb":"BRIBE"') == 1 and ", +{} more (".format(int(config.FIEL_GRACE_TURNS) - 1) in worst[3] and '"verb":"OVERCHARGE"' in worst[3]
        assert '"verb":"INSPECT"' in worst[3]
        assert worst[3].count('"verb":"BID"') >= 2 and worst[3].count("Your abasto of") == 2
        assert "...and" in worst[3] and " more" in worst[3]                    # the caps were reached
        for line in ("You hold a seat", "Above all he wants", "Last election", "Remembered:", "(Honra 9"):       # this is the briefing with every line shown
            assert line in worst[3], line
        assert not found or sum('"verb":"FOUND"' in x[3] for x in seen) > 0 and worst[3].count('"verb":"FOUND"') == config.FOUND_OFFER_MAX
        assert "more censo" in worst[3] and (not found or worst[3].count('"verb":"REDIMIR"') == config.CENSO_BRIEF_MAX
                                              and worst[3].count('"obra":"remate-') == config.CENSO_OFFER_MAX)
        assert worst[1] <= c.BRIEFING_TOKEN_BUDGET, "briefing of {} is ~{} tokens (budget {})".format(worst[0], worst[1], c.BRIEFING_TOKEN_BUDGET)
        assert max(x[2] for x in seen) <= c.SCHEMA_TOKEN_BUDGET
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()


def test_each_list_in_a_briefing_shows_its_cap_and_counts_the_rest():
    """QA 2026-12-04, finding 4, the reproduction: 45 open debts owed by Casa Aguirre."""
    from c1600.systems import politics; from c1600.systems import cabildo
    loans = [{"id": i, "lender": "Casa {}".format(i), "borrower": "Casa Aguirre", "balance": 100.0 + i, "rate": 0.05, "due": 999}
             for i in range(45)]
    L = politics.lines_for({"loans": loans}, "Casa Aguirre", 10)
    owe = [l for l in L if l.startswith("  You owe")]
    assert len(owe) == config.BRIEFING_MAX_DEBTS and "144" in owe[0]                 # the largest first
    assert any("...and {} more debts you owe".format(45 - config.BRIEFING_MAX_DEBTS) in l for l in L)
    dock = [{"kind": "case", "id": i, "house": "Casa {}".format(i), "against": "Casa Aguirre", "amount": 50.0, "filed": 1} for i in range(9)]
    L = politics.lines_for({"docket": dock}, "Casa Aguirre", 10)
    assert sum(l.startswith("  Case:") for l in L) == config.BRIEFING_MAX_CASES
    cab = {"candidates": ["Casa {}".format(i) for i in range(30)], "motions": [], "tasas": {}}
    line = cabildo.lines_for(cab, "Casa Aguirre", 10)[1]
    assert line.count("Casa ") == config.BRIEFING_MAX_NAMES and "and {} more".format(30 - config.BRIEFING_MAX_NAMES) in line


def test_buyers_rank_offers_by_price_for_the_quality_when_skills_are_on(monkeypatch):
    from c1600.orders import agent_actions
    from c1600.systems.market import Market
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    w = next(b for b in a.buildings if b.building_type == "workshop")
    by_id = {x.id: x for x in sim.agents}

    class Offer:
        agent_id, resource, is_import = a.id, "clothing", False
    w.skill = 4.0
    assert Market.offer_quality(Offer, by_id) == 2 and Market.quality_factor(2) == 1.0          # off: every good is plain
    monkeypatch.setattr(config, "SKILLS_ENABLED", True)
    assert Market.offer_quality(Offer, by_id) == 4 and abs(Market.quality_factor(4) - 1.2) < 1e-9
    Offer.is_import = True
    assert Market.offer_quality(Offer, by_id) == 2                                              # imports are plain
    help_ = "\\n".join(agent_actions.orders_open(sim, "Casa Aguirre", None)["help"])
    assert "skill  quality" in help_ and "  4.0        4" in help_


def test_the_clearing_fills_the_better_good_first_though_it_asks_more(monkeypatch):
    """Two offers of cloth: the better one asks 15% more, under its 20% premium, so the town buys it first (QA, PR #32, 4)."""
    from c1600.systems.market import Market, OrderEntry
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    plain, fine = [x for x in sim.agents if not x.bankrupt][:2]
    by_id = {plain.id: plain, fine.id: fine}
    from c1600.sim.resources import BASE_PRICES
    good, base = "clothing", BASE_PRICES["clothing"]

    class Town:
        consumer_budget, tax_collected, endowment = 0.0, 0.0, {}

        def deduct_consumer_spend(self, spent):
            pass

    def clear(quality_on):
        m = Market()
        m._demand_ref = {good: base}
        m.sell_orders = [OrderEntry(plain.id, good, 50.0, base), OrderEntry(fine.id, good, 50.0, base * 1.15)]
        monkeypatch.setattr(Market, "offer_quality", staticmethod(
            lambda o, reg: (4 if o.agent_id == fine.id else 2) if quality_on else 2))
        recs = m._fill_consumer_demand({good: 10.0}, by_id, Town(), sim.turn)[0]
        return [r.seller for r in recs if r.resource == good]

    assert clear(False)[0] == plain.name                          # same quality: the cheaper is taken first
    assert clear(True)[0] == fine.name                            # better quality: the dearer is taken first
