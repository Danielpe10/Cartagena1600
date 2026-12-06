# -*- coding: utf-8 -*-
"""Shared test setup: no test writes to the live logs (QA 2026-12-05, land-1586 finding 4).

Every test starts with the decision record (agent_actions.DECISIONS_FILE) and the brain's journal
(cerebro_cartagena.JOURNAL_FILE) pointed at a folder of the test session. A test that sets them
itself still may; monkeypatch puts the session's paths back after it.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "cerebro")):
    if p not in sys.path:
        sys.path.insert(0, p)


@pytest.fixture(scope="session")
def _session_logs(tmp_path_factory):
    return tmp_path_factory.mktemp("logs")


@pytest.fixture(autouse=True)
def _logs_out_of_the_tree(_session_logs, monkeypatch):
    from c1600.orders import agent_actions
    monkeypatch.setattr(agent_actions, "DECISIONS_FILE", str(_session_logs / "decisions.jsonl"))
    try:
        from c1600.brain import cerebro_cartagena
        monkeypatch.setattr(cerebro_cartagena, "JOURNAL_FILE", str(_session_logs / "cerebro_journal.txt"))
    except ImportError:
        pass
