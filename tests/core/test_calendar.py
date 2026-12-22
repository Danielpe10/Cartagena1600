"""The calendar's events come by the year (docs/core/UNITS_AND_TIME.md, row 5; ruled 2026-12-04).
Before, Holy Week and the fleet were drawn at random each turn: once in six and once in four years."""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from c1600.sim import config
from c1600.sim import events
import golden
from c1600.sim.engine import SimEngine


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
    assert set(seen.get("Spanish Treasure Fleet", [])) <= {3, 7, 11, 15}


def test_a_shorter_year_still_has_its_events(monkeypatch):
    monkeypatch.setattr(config, "TURNS_PER_YEAR", 2)
    rng = random.Random(1)
    got = [e.name for t in range(1, 41) for e in events.calendar_events(t, rng)]
    assert got.count("Holy Week") == 20 and got.count("Spanish Treasure Fleet") > 5
