"""The calendar's events come by the year (docs/UNITS_AND_TIME.md, row 5; ruled 2026-12-04).
Before, Holy Week and the fleet were drawn at random each turn: once in six and once in four years."""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import config
import events
import golden
from engine import SimEngine


def test_seasons_count_from_turn_one():
    year = config.TURNS_PER_YEAR
    assert [events.season_of(t) for t in range(1, 2 * year + 1)] == list(range(1, year + 1)) * 2


def test_holy_week_and_the_fleet_are_no_longer_in_the_dice():
    names = [e.name for _, e in events.EVENT_TABLE]
    assert "Holy Week" not in names and "Spanish Treasure Fleet" not in names
    assert abs(sum(w for w, _ in events.EVENT_TABLE) - 0.96) < 1e-9          # the others keep their odds


def test_holy_week_every_year_and_the_fleet_about_two_years_in_three():
    rng, years = random.Random(1), 300
    holy = fleet = 0
    for t in range(1, years * config.TURNS_PER_YEAR + 1):
        got = [e.name for e in events.calendar_events(t, rng)]
        if "Holy Week" in got:
            holy += 1
            assert events.season_of(t) == config.CALENDAR_HOLY_WEEK_SEASON
        if "Spanish Treasure Fleet" in got:
            fleet += 1
            assert events.season_of(t) == config.CALENDAR_FLEET_SEASON
    assert holy == years and abs(fleet / years - config.CALENDAR_FLEET_ODDS) < 0.08


def test_the_city_keeps_the_calendar():
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        seen = {}
        for _ in range(16):
            tl = e.run_turn()
            for ev in tl["events"]:
                if ev["name"] in ("Holy Week", "Spanish Treasure Fleet"):
                    seen.setdefault(ev["name"], []).append(tl["turn"])
    assert seen["Holy Week"] == [2, 6, 10, 14]
    assert set(seen.get("Spanish Treasure Fleet", [])) <= {4, 8, 12, 16}


def test_the_briefing_tells_the_year_ahead():
    line = events.calendar_outlook(1)[0]            # written after turn 1: season 2 is next turn
    assert "season 1 of 4" in line and "Holy Week next turn" in line and "in 3 turns" in line
    assert "Holy Week in 4 turns" in events.calendar_outlook(2)[0]
