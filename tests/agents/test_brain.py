"""The brain against a running city: the cast, the briefing and its budget, orders through the gates, memory, lessons.
Cut from tests/whole/test_sim.py on 2026-12-21 (docs/project/PARTITION_PLAN.md, phase 1b)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
import pytest
from c1600.sim.engine import SimEngine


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
def test_house_memory_tabs_reach_the_prompt(monkeypatch):
    from c1600.sim import config
    monkeypatch.setattr(config, "MORTALITY_BY_AGE", [(200, 0.0)])   # a new head's blank plan is the world's doing, not the memory's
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


def _abasto_out(e):
    from c1600.systems import abasto
    b = abasto.book(e)
    for d in (b.contracts, b.auctions):
        for g in [g for g, x in d.items() if x.get("_bound")]:
            d.pop(g)


def test_an_agents_briefing_shows_its_stock_in_the_bodegas():
    from c1600.brain import cerebro_cartagena as cc     # what it keeps in the bodegas (E68)
    agent = {"name": "Vega", "gold": 1000.0, "inventory": {"tobacco_leaf": 10.0}, "stored": {"tobacco_leaf": 700.0},
             "buildings": [], "sold_last_turn": {}}
    sp = cc.build_agent_context(agent, {"agent_actions": {}, "market": {}})
    assert "700 tobacco_leaf" in sp["inventory"] and "bodegas" in sp["inventory"]


def test_a_house_of_several_buildings_is_told_the_room_of_them_all():
    """A casa's worker_cap is its largest building's room alone; the briefing told a 73-hand Compañía de Algodón it was
    "nearly at the limit of 40" while its three buildings had room for 120 (2026-12-23). Its room is theirs together."""
    import os
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    from c1600.brain import cerebro_cartagena as cb
    saved = aa.DECISIONS_FILE, aa.PERSISTENT_HOUSES
    aa.DECISIONS_FILE, aa.PERSISTENT_HOUSES = os.devnull, set()
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        e.run_turn()
        casa = aa._find_agent(e, "Compañía de Algodón").snapshot()
        rooms = [b["capacity_top"] for b in casa["buildings"]]
        assert len(rooms) == 3 and casa["worker_cap"] == max(rooms) < sum(rooms)
        line = cb.build_agent_context(casa, {})["workers"]
        assert "room to hire {} more".format(sum(rooms) - casa["workers"]) in line
        one = aa._find_agent(e, "Casa Aguirre").snapshot()      # one building: as before
        assert "room to hire {} more".format(one["worker_cap"] - one["workers"]) in cb.build_agent_context(one, {})["workers"]
    finally:
        aa.DECISIONS_FILE, aa.PERSISTENT_HOUSES = saved


def _chain_house(farm_hands=22, land=5, farm_made=5.0, sold=None):
    """A three-building textile house as the turn log gives it: an algodonal of `land` fields with `farm_hands`."""
    asks = {"raw_cotton": 2.0, "cloth": 7.0, "clothing": 20.0}
    def b(kind, hands, room, made, **kw):
        return dict(building_type=kind, chain="textiles", workers=hands, capacity_top=room, ask_prices=dict(asks),
                    production_this_turn=made, **kw)
    return {"name": "Compañía de Algodón", "gold": 2000, "workers": farm_hands + 18 + 13, "worker_cap": 40,
            "inventory": {"cloth": 10, "raw_cotton": 9}, "sold_last_turn": sold or {"cloth": 24, "clothing": 8},
            "buildings": [b("farm", farm_hands, 22, {"raw_cotton": farm_made}, land=land, rainfall=1.0),
                          b("mill", 18, 36, {"cloth": 12}), b("workshop", 13, 40, {"clothing": 8})]}


def test_a_house_whose_works_feed_each_other_is_told_where_a_hand_earns_most_and_whether_to_make_or_buy():
    """The 100-turn Haiku sitting (2026-12-23): the loop's Compañía de Algodón filled its algodonal (22 hands on 5
    fields) and left its sastrería half empty, selling cloth to its rival. Its page now ranks the stages by what a
    hand earned, says the hands its land cannot work, that growing cotton costs more than buying it, and what the
    cloth it sold would have earned as clothing."""
    from c1600.brain import cerebro_cartagena as cb
    tl = {"market": {"raw_cotton": {"price": 2.0}, "cloth": {"price": 7.0}, "clothing": {"price": 20.0}}}
    lines = cb.build_agent_context(_chain_house(), tl)["_chain"]
    text = "\n".join(lines)
    assert lines[0].startswith("Chain:") and "algodonal -> telar -> sastrería" in lines[0]
    rows = [l.split()[0] for l in lines[1:4]]
    assert rows == ["sastrería", "telar", "algodonal"], text            # the best-paid hand first
    assert "its 5 fields work 5 hands: the 17 past them grow nothing" in text
    cotton = next(l for l in lines if l.startswith("Make or buy: raw_cotton"))
    assert "BUYING IS CHEAPER" in cotton and "your sastrería" in cotton, cotton
    assert "making it pays" in next(l for l in lines if l.startswith("Make or buy: cloth"))
    sold = next(l for l in lines if l.startswith("Sold away:"))
    assert "24 cloth" in sold and "sastrería" in sold and "room for 27 more hands" in sold, sold
    # a farm that pays is told so; nothing sold away, nothing said of it
    lines = cb.build_agent_context(_chain_house(farm_hands=5, farm_made=10.0, sold={"clothing": 8}), tl)["_chain"]
    assert "making it pays" in next(l for l in lines if l.startswith("Make or buy: raw_cotton"))
    assert not any(l.startswith("Sold away:") for l in lines) and "grow nothing" not in "\n".join(lines)


def test_the_chain_is_on_the_loop_page_of_a_house_of_several_works_only():
    """Casa Aguirre's one sastrería has no chain; the single pass's briefing does not carry it (its budget is spent)."""
    import os
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    from c1600.brain import cerebro_cartagena as cb
    from c1600.brain import loop_brain as lb
    saved = aa.DECISIONS_FILE, aa.PERSISTENT_HOUSES
    aa.DECISIONS_FILE, aa.PERSISTENT_HOUSES = os.devnull, set()
    try:
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        tl = e.run_turn()
        alg = next(a for a in tl["agents"] if a["name"] == "Compañía de Algodón")
        one = next(a for a in tl["agents"] if a["name"] == "Casa Aguirre")
        sp, sp1 = cb.build_agent_context(alg, tl), cb.build_agent_context(one, tl)
        assert sp["_chain"] and sp1["_chain"] == []
        page = lb.page(dict(sp, _orders_help=[]), tl, None, [], tl["turn"])
        assert "Chain:" in page and "Make or buy:" in page
        assert "Chain:" not in "\n".join(sp["economics"])               # not in the single pass's lines
    finally:
        aa.DECISIONS_FILE, aa.PERSISTENT_HOUSES = saved
