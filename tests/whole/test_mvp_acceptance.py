# -*- coding: utf-8 -*-
"""The MVP's acceptance boxes that code can check (MVP plan, 2026-12-05).

The MVP is a private, stream-ready demo: 100 turns of 1586 Cartagena with model-run houses,
the Governor and the Cabildo, on the isometric map. Each test here is one box, or the part of a
box a machine can tick. The boxes that need eyes (the map, the art, the capture) or a live model
(the cost ceiling, O14) are not here: they are ticked by Daniel and the QA agent.

  box 1  a 100-turn run finishes on 3 seeds                      test_100_turns_on_three_seeds
  box 2  unexplained money under 1.0 PoE every turn (E9)        (same test)
  box 3  two model-run houses; every order through the gates    test_two_model_houses_give_orders_only_through_the_gates
  box 4  the Governor spends his chest; the Cabildo elects;
         a guild's floor price holds in a full run              test_governor_spends_and_the_cabildo_elects,
                                                                 test_a_guild_floor_holds_through_a_long_run
  box 5  the run's cost is measured                              test_the_run_reports_its_cost
  box 6  the stream page and its data answer                    test_the_stream_page_and_its_data_answer
"""
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.orders import agent_actions                    # noqa: E402
from c1600.sim.engine import SimEngine            # noqa: E402

SCENARIO = "cartagena_1600"
SEEDS = (1700, 42, 7)
TURNS = 100
UNEXPLAINED_LIMIT = 1.0                 # ruling E9


@pytest.fixture(autouse=True)
def _quiet_record(tmp_path, monkeypatch):
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", str(tmp_path / "decisions.jsonl"))


@pytest.fixture(scope="module")
def played():
    """The rule city after TURNS turns: one run for each seed, kept for this file's tests, which only read it
    (its turn logs are in `e.log`). Two tests asked for the same hundred turns of seed 1700."""
    runs = {}

    def get(seed):
        if seed not in runs:
            e = SimEngine(seed=seed, verbose=False, scenario=SCENARIO)
            for _ in range(TURNS):
                e.run_turn()
            runs[seed] = e
        return runs[seed]
    return get


@pytest.mark.parametrize("seed", SEEDS)
def test_100_turns_on_three_seeds(seed, played):
    e = played(seed)
    assert len(e.log) == TURNS
    worst = max(abs(float((log.get("flows") or {}).get("unexplained", 0.0) or 0.0)) for log in e.log)
    assert e.turn >= TURNS
    assert worst < UNEXPLAINED_LIMIT, "seed {}: {:.2f} PoE moved without a name in one turn".format(seed, worst)


def test_governor_spends_and_the_cabildo_elects(played):
    spent, received, results = 0.0, 0.0, 0
    for log in played(SEEDS[0]).log:
        g = log["governor"]
        spent += sum(float(g.get(k, 0) or 0) for k in g if k.endswith("_spend"))
        received += float(g.get("situado_received", 0) or 0)
        results += 1 if (log.get("cabildo") or {}).get("last_result") else 0
    assert spent > 0 and spent >= 0.5 * received, "the Governor holds his chest: spent {:.0f} of {:.0f}".format(spent, received)
    cab = log["cabildo"]
    assert cab["seats"] and cab["last_result"] and results > 0
    assert cab["next_election"] > cab["term_from"]


def test_a_guild_floor_holds_through_a_long_run():
    from tests.core.test_sim import _clothing_sim
    e, aa, a, b = _clothing_sim()
    assert aa.apply(e, a, "GREMIO clothing 24", e.turn)[0]
    assert aa.apply(e, b, "JOIN clothing", e.turn)[0]
    for _ in range(40):
        log = e.run_turn()
        for tr in log["trades"]:
            if tr["resource"] == "clothing" and tr["buyer"] == "TOWN" and tr["seller"] in (a, b):
                assert tr["price"] >= 24 * 0.995
        assert abs(log["flows"]["unexplained"]) < UNEXPLAINED_LIMIT
    assert "clothing" in log["gremios"]["gremios"]


def _two_house_brain(provider, cast, sim, **kw):
    from c1600.brain import cerebro_cartagena as c
    brain = c.Cerebro(provider=provider, background=False, cast=list(cast), governor_every=0, budget_usd=5.0, **kw)
    brain.decide_every = 1
    agent_actions.wire(brain, sim, c.GOOD_ES)
    return brain


def _typed(prompt, model, schema=None):
    """A scripted model: each cast house lowers the price of the first good it makes, or holds."""
    goods = re.findall(r'"good"\s*:\s*"([a-z_]+)"', prompt)
    orders = [{"verb": "PRICE", "good": goods[0], "pct": -5}] if goods else []
    return json.dumps({"plan": "Vender más HASTA QUE sobren existencias", "avoid": "x", "orders": orders,
                       "expect": None, "mood": "calculador", "say": "Bajo un poco y veremos."}, ensure_ascii=False)


@pytest.mark.slow
def test_two_model_houses_give_orders_only_through_the_gates(tmp_path, monkeypatch):
    from c1600.brain import cerebro_cartagena as c
    monkeypatch.setattr(c, "JOURNAL_FILE", str(tmp_path / "journal.txt"))
    record = []
    real = agent_actions._decide
    monkeypatch.setattr(agent_actions, "_decide", lambda *a, **k: (record.append(a[1]), real(*a, **k))[1])
    e = SimEngine(seed=SEEDS[0], verbose=False, scenario=SCENARIO)
    cast = ("Casa Aguirre", "Taller Moreau")
    c.PROVIDER_CALLS["typed"] = _typed
    agent_actions.PERSISTENT_HOUSES = set(cast)
    try:
        brain = _two_house_brain("typed", cast, e)
        for _ in range(12):
            brain.submit(e.run_turn())
    finally:
        c.PROVIDER_CALLS.pop("typed", None)
        agent_actions.PERSISTENT_HOUSES = set()
    model = [t for t in brain.thoughts if t["source"] == "typed"]
    assert {t["name"] for t in model} == set(cast), "both houses are run by the model"
    applied = [t for t in model if t.get("action_applied")]
    assert applied, "the model's orders reach the world"
    assert set(cast) <= set(record), "every house's orders pass the gates and are recorded"


def test_the_run_reports_its_cost(tmp_path, monkeypatch):
    from c1600.brain import cerebro_cartagena as c
    monkeypatch.setattr(c, "JOURNAL_FILE", str(tmp_path / "journal.txt"))
    e = SimEngine(seed=SEEDS[0], verbose=False, scenario=SCENARIO)
    c.PROVIDER_CALLS["typed"] = _typed
    agent_actions.PERSISTENT_HOUSES = {"Casa Aguirre", "Taller Moreau"}
    try:
        brain = _two_house_brain("typed", ("Casa Aguirre", "Taller Moreau"), e)
        for _ in range(8):
            brain.submit(e.run_turn())
    finally:
        c.PROVIDER_CALLS.pop("typed", None)
        agent_actions.PERSISTENT_HOUSES = set()
    r = brain.run_report(turns=8)
    assert r["decisions"] > 0 and r["cost_per_decision_usd"] is not None and r["cost_per_100_turns_usd"] is not None
    assert "| Cost per 100 live turns at this rate, USD |" in c.format_run_report(r)


def test_the_stream_page_and_its_data_answer():
    pytest.importorskip("flask")
    from c1600.server import play_server
    was = play_server._sim
    play_server._sim = SimEngine(seed=SEEDS[0], verbose=False, scenario=SCENARIO)
    try:
        cl = play_server.app.test_client()
        page = cl.get("/spectate")
        assert page.status_code == 200
        assert cl.get("/vista3d").status_code == 200                 # the 3D view (docs/view/VISTA_3D_PLAN.md)
        for url in ("/api/spectate/map", "/api/spectate/state", "/api/spectate/voxels"):
            r = cl.get(url)
            assert r.status_code == 200 and r.get_json(), url
        assert cl.post("/api/spectate/step").status_code in (200, 204)
    finally:
        play_server._sim = was
