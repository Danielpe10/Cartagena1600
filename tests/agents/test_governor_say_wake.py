"""A model Governor's say on licences (E83) as the brain meets it: a request wakes him; a refusal wakes the house."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.brain import cerebro_cartagena as brain
from c1600.systems import politics

A = "Casa Aguirre"


def _tl(*events):
    return {"turn": 9, "politics": {"events": list(events), "docket": [], "loans": []}, "cabildo": {}}


def test_a_licence_request_wakes_the_governor():
    tl = _tl({"kind": "licence_asked", "house": A, "id": 1, "text": "fundar una panadería", "turn": 9})
    assert "a house asks you for a new business's licence" in brain.politics_news(tl, politics.GOVERNOR)
    assert not brain.politics_news(_tl(), politics.GOVERNOR)


def test_a_refusal_or_a_failed_grant_wakes_the_house_and_no_other():
    tl = _tl({"kind": "licence_refused", "house": A, "turn": 9}, {"kind": "licence_failed", "house": "Otra", "turn": 9})
    assert brain.politics_news(tl, A) == ["your licence request was refused"]
    assert brain.politics_news(tl, "Otra") == ["your licence was granted, but the founding failed"]
