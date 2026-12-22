"""CEREBRO_PERSONA=plain: a house is told one neutral character line in place of its archetype's, so a run can
tell what the model does from what its role asks of it (the 100-turn games of 2026-12-16: the houses cut prices
in a clothing price war, and one archetype's line says "undercuts to win custom, accepts thin margins")."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.brain import cerebro_cartagena as c
from c1600.sim.engine import SimEngine

A = "Casa Aguirre"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    yield e
    aa.PERSISTENT_HOUSES = set()


def prompt_for(e, tl):
    brain = c.Cerebro(provider="offline", background=False, cast=[A], governor_every=0)
    city = c.build_city_context(tl)
    speakers = [sp for sp in brain._select_speakers(tl, city) if sp["name"] == A]
    brain._brief_cast(tl, city, speakers)
    return speakers[0], c.build_unified_prompt(city, speakers, brain.memory, lang="Spanish")


def test_unset_a_house_is_told_its_archetypes_line(world, monkeypatch):
    monkeypatch.delenv("CEREBRO_PERSONA", raising=False)
    tl = world.run_turn()
    sp, prompt = prompt_for(world, tl)
    assert sp["archetype"] in c.PERSONAS and c.PERSONAS[sp["archetype"]] in prompt
    assert "Who:        {} -- ".format(sp["archetype"]) in prompt


def test_plain_a_house_is_told_the_neutral_line_and_keeps_its_heads_character(world, monkeypatch):
    monkeypatch.setenv("CEREBRO_PERSONA", "plain")
    tl = world.run_turn()
    sp, prompt = prompt_for(world, tl)
    assert "Who:        {} -- {}".format(c.PLAIN_LABEL, c.DEFAULT_PERSONA) in prompt
    assert all(text not in prompt for text in c.PERSONAS.values())
    assert sp["archetype"] in c.PERSONAS                             # the record still names the engine's archetype
    assert c.character_words(tl, A) in prompt                        # traits and want are the head's own: kept


def test_plain_leaves_the_governor_his_line(monkeypatch):
    monkeypatch.setenv("CEREBRO_PERSONA", "plain")
    assert c.persona_for("Gobernador") == c.PERSONAS["Gobernador"] and c.who_label("Gobernador") == "Gobernador"
    assert c.persona_for("Smuggler") == c.DEFAULT_PERSONA and c.who_label("Smuggler") == c.PLAIN_LABEL


def test_plain_an_heir_and_the_reflection_are_told_the_neutral_line_too(monkeypatch):
    """QA 2026-12-16, finding 1: the succession path and the reflection prompt had no test under plain."""
    monkeypatch.setenv("CEREBRO_PERSONA", "plain")
    monkeypatch.setenv("CEREBRO_REFLECT_EVERY", "2")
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
        agent_actions.PERSISTENT_HOUSES = {A}
        brain = c.Cerebro(provider="spy", background=False, cast=[A], governor_every=0)
        agent_actions.wire(brain, e, c.GOOD_ES)
        brain.submit(e.run_turn())
        H = e.people.households[A]
        H["members"] = [p for p in H["members"] if p["role"] != "child"] + [dict(e.people._person("m", 25, H["surname"], "child"), temper="Smuggler")]
        e.people._succeed(A, e.turn)
        brain.submit(e.run_turn())
        heir = seen[-1]
        assert "the old head has died" in heir and brain._tempers[A] == "Smuggler"
        assert "Who:        {} -- {}".format(c.PLAIN_LABEL, c.DEFAULT_PERSONA) in heir
        for _ in range(4):
            brain.submit(e.run_turn())
        reflections = [p for p in seen if "Character: " in p]
        assert reflections and all("Character: {}".format(c.DEFAULT_PERSONA) in p for p in reflections)
        assert all(text not in p for p in seen for text in c.PERSONAS.values())
    finally:
        c.PROVIDER_CALLS.pop("spy", None); agent_actions.PERSISTENT_HOUSES = set()
