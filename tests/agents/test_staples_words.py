# -*- coding: utf-8 -*-
"""E80, S4: what the brain is told about the staples (docs/core/STAPLES_DESIGN.md §10)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."))

from c1600.brain import cerebro_cartagena as cc


def test_the_brain_calls_wheat_trigo():
    assert cc.GOOD_ES["grain"] == "trigo"
    assert cc.GOOD_ES["maize"] == "maíz" and cc.GOOD_ES["casabe"] == "casabe"


def test_the_brain_is_told_the_poor_eat_maize_and_casabe_and_wheat_comes_by_sea():
    text = cc.WORLD_KNOWLEDGE
    assert "Maize, casabe and fish are what the poor buy first" in text      # meat is about 1% of the poor's food
    assert "Bread, fish and meat are what the poor buy first" not in text
    assert "wheat (grain, by sea) -> flour -> bread" in text and "yuca -> casabe" in text   # grain is wheat (QA)
