"""The ontology is current and names every book and log key a run has; the brain reaches the simulation only through
its orders. Cut from tests/whole/test_sim.py on 2026-12-21 (docs/project/PARTITION_PLAN.md, phase 1b)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
import pytest
from c1600.sim.engine import SimEngine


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
