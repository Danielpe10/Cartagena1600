"""What a model-played house is told of its want and the four ledgers (moved from tests/core/test_laurels_and_wants.py:
it asks the brain)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import pytest
from c1600.sim.engine import SimEngine
A, B = "Casa Aguirre", "Compañía de Algodón"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def test_a_model_house_is_told_its_want_its_ledgers_and_a_goal_that_is_not_wealth_alone(world):
    e, aa = world
    from c1600.brain import cerebro_cartagena as c
    for _ in range(6):
        tl = e.run_turn()
    who = c.character_words(tl, A)
    ch = tl["people"]["households"][A]["character"]
    assert ch["want_text"] in who and ch["traits"][0] in who and "A want may be worth some pesos" in who
    tl["laurels"][A] = {"mando": 4.0, "honra": 2.0, "sombra": 5.0}
    tl["laurels"][B] = {"mando": 99.0, "honra": 0.0, "sombra": 77.0}
    line = c.laurel_line(tl, A)
    assert "Mando 4" in line and "first {} 99".format(B) in line and "Sombra 5 (known to you alone)" in line
    assert "77" not in line                                      # another house's Sombra is never shown
    brain = c.Cerebro(provider="offline", background=False, cast=[A], governor_every=0)
    city = c.build_city_context(tl)
    speakers = [sp for sp in brain._select_speakers(tl, city) if sp["name"] == A]
    brain._brief_cast(tl, city, speakers)
    assert ch["want_text"] in speakers[0]["persona"] and speakers[0]["_laurels"] == line
    prompt = c.build_unified_prompt(city, speakers, brain.memory, lang="Spanish") if hasattr(c, "build_unified_prompt") else ""
    if prompt:
        assert "Remembered: " in prompt and "as rich as you can" not in prompt and "four ledgers" in prompt
