# -*- coding: utf-8 -*-
"""A house's public card is not on the single-pass page (A31 (1): it is frozen). The card itself is tested in
tests/core/test_house_card.py; this test reads the brain's grammar, so it lives with the agents (QA 2026-12-23, #196, F2)."""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.sim.engine import SimEngine                                        # noqa: E402
from c1600.orders import agent_actions as aa                                  # noqa: E402


def _city():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    return e


def test_seek_is_not_on_the_single_pass_page():
    """A31 (1): the page is frozen. SEEK is in the verb table (so the ontology and the parser know it) but not in a
    house's grammar nor among the orders open to it, from which the JSON schema is built; the loop offers it."""
    from c1600.brain import cerebro_cartagena as c
    words = lambda s: set(re.findall(r"\b([A-Z]{3,12})\b", s))
    assert "SEEK" in aa.VERBS and "SEEK" in words(c.action_grammar())
    assert "SEEK" not in words(c.action_grammar("house")) and "SEEK" not in words(c.action_grammar("governor"))
    e = _city()
    for a in e.agents[:10]:
        assert "SEEK" not in aa.orders_open(e, a.name)["verbs"]
