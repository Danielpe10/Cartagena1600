"""Cost guard: what one briefing sends may not grow unnoticed, over 24 turns of a running city, from 1600 and from
1586. Moved from tests/agents/test_brain.py on 2026-12-21: the slow budget checks are files of their own, so
pytest-xdist runs them beside the rest of the suite."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
import pytest
from c1600.sim.engine import SimEngine


def _brain():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from c1600.brain import cerebro_cartagena
    return cerebro_cartagena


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
