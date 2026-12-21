"""Needs, step N5 (NEEDS_DESIGN.md §5): a cast house's briefing names, for each good it sells, the town's needs the
good meets and the share of each class's need met this turn, from the turn log. Nothing with the needs off."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.sim import config
from c1600.brain import cerebro_cartagena as c

MET = {"poor": {"basic_food": 0.58, "simple_clothing": 0.13, "drink": 0.9},
       "middle": {"basic_food": 0.74, "good_food": 0.81, "simple_clothing": 0.11},
       "high": {"basic_food": 0.63, "good_food": 0.6}}


def _tl(met=MET):
    return {"town": {"needs_met": met} if met is not None else {}}


def test_a_good_names_its_needs_and_each_class_share_met():
    line = c.needs_line("bread", _tl())
    assert line.startswith("Usual need met: bread: ")
    assert "basic food poor 58% middle 74% high 63%" in line
    assert "good food middle 81% high 60%" in line                     # the poor have no good-food need
    assert line.index("basic food") < line.index("good food")          # the needs' order: basic first


def test_a_good_of_one_need_names_only_the_classes_that_have_it():
    line = c.needs_line("cloth", _tl())
    assert line == "Usual need met: cloth: simple clothing poor 13% middle 11%"


def test_at_most_the_capped_number_of_needs(monkeypatch):
    monkeypatch.setattr(config, "BRIEFING_MAX_NEEDS", 1)
    line = c.needs_line("bread", _tl())
    assert "basic food" in line and "good food" not in line


def test_nothing_with_the_needs_off_or_for_a_good_no_one_needs():
    assert c.needs_line("bread", _tl(None)) is None
    assert c.needs_line("iron", _tl()) is None


def test_the_line_follows_the_houses_output_in_its_economics():
    agent = {"name": "Panadería", "inventory": {"bread": 3}, "sold_last_turn": {"bread": 5},
             "buildings": [{"building_type": "workshop", "chain": "grain", "workers": 2,
                            "ask_prices": {"grain": 1.0, "flour": 3.0, "bread": 14.0},
                            "production_this_turn": {"bread": 8}}]}
    tl = dict(_tl(), market={}, agents=[agent])
    lines, _roles = c._economics(agent, tl)
    out = next(i for i, l in enumerate(lines) if l.startswith("Output:"))
    assert lines[out + 1].startswith("Usual need met: bread: basic food")
    lines_off, _ = c._economics(agent, dict(tl, town={}))
    assert not any(l.startswith("Usual need met:") for l in lines_off)


def test_one_line_a_good_and_at_most_the_capped_lines_a_briefing(monkeypatch):
    """QA F1: nothing caps a house's buildings, so the Need lines are capped per briefing, one a good."""
    def shop(out, chain):                                              # a workshop's output is its chain's third good
        return {"building_type": "workshop", "chain": chain, "workers": 2,
                "ask_prices": {"raw_" + out: 1.0, "mid_" + out: 3.0, out: 10.0}, "production_this_turn": {out: 4}}
    agent = {"name": "Casa", "inventory": {}, "sold_last_turn": {},
             "buildings": [shop("bread", "grain"), shop("bread", "grain"), shop("cloth", "cotton")]}
    met = dict(MET, middle=dict(MET["middle"], drink=0.5))
    tl = {"town": {"needs_met": met}, "market": {}, "agents": [agent]}
    told = [l for l in c._economics(agent, tl)[0] if l.startswith("Usual need met:")]
    assert [l.split(":")[1].strip() for l in told] == ["bread", "cloth"]
    monkeypatch.setattr(config, "BRIEFING_MAX_NEED_LINES", 1)
    told = [l for l in c._economics(agent, tl)[0] if l.startswith("Usual need met:")]
    assert len(told) == 1 and "bread" in told[0]
