# -*- coding: utf-8 -*-
"""runs/main.py --play hands over to the game server with its seed, port and scenario (QA 2026-12-05)."""
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)


def test_play_starts_the_game_server_with_the_same_options(monkeypatch):
    called = {}

    def fake_run_module(name, run_name=None, alter_sys=False):
        called.update(name=name, run_name=run_name, argv=list(sys.argv))

    monkeypatch.setattr(runpy, "run_module", fake_run_module)
    monkeypatch.setattr(sys, "argv", ["runs/main.py", "--play", "--seed", "42", "--port", "5099", "--scenario", "cartagena_1600"])
    mod = runpy.run_path(os.path.join(ROOT, "runs", "main.py"), run_name="not_main")
    mod["main"]()
    assert called["name"] == "c1600.server.play_server" and called["run_name"] == "__main__"
    assert called["argv"][1:] == ["--scenario", "cartagena_1600", "--seed", "42", "--port", "5099"]
