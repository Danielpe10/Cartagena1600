"""The offline brain's Spanish lines (c16-qa, 2026-12-19, pull request 115: the reworded line had no test)."""
import inspect

from c1600.brain import cerebro_cartagena


def test_offline_voice_says_no_tanto_before_a_good():
    src = inspect.getsource(cerebro_cartagena.offline_thought)
    assert "se cansan de tanto" not in src   # "de tanto hoja de tabaco" (studio QA, 2026-12-17)
