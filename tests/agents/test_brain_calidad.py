"""A probanza offered to a house through the brain (moved from tests/core/test_calidad.py: it asks the brain)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pytest
from c1600.sim.engine import SimEngine
A, B = "Casa Aguirre", "Compañía de Algodón"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(2):
        e.run_turn()
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def _set(e, house, linaje, fama="limpio", secreto=False):
    h = e.people.households[house]
    for p in h["members"]:
        p["linaje"] = linaje
    h["fama"], h["secreto"], h["probanza"] = fama, secreto, None


def test_probanza_is_offered_to_a_house_that_may_give_it(world):
    from c1600.brain import cerebro_cartagena as brain
    e, aa = world
    _set(e, A, "viejo", "se murmura")
    aa._find_agent(e, A).gold = 1000.0
    assert "PROBANZA" in aa.orders_open(e, A)["verbs"]
    schema = aa.decision_schema(e, A, list(brain.MOODS))
    assert "PROBANZA" in str(schema)
