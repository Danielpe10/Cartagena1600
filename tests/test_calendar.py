"""The calendar's events come by the year (docs/UNITS_AND_TIME.md, row 5; ruled 2026-12-04).
Before, Holy Week and the fleet were drawn at random each turn: once in six and once in four years."""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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


def test_the_briefing_tells_the_year_ahead():
    line = events.calendar_outlook(1)[0]            # written after turn 1: season 2 is next turn
    assert "season 1 of 4" in line and "Holy Week next turn" in line and "in 2 turns" in line
    assert "Holy Week was this turn" in events.calendar_outlook(2)[0]
    assert "two years in three, was this turn" in events.calendar_outlook(3)[0]

    sys.path.insert(0, os.path.join(ROOT, "cerebro"))
    from c1600.brain import cerebro_cartagena as c
    with golden.clean_room():
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        brain = c.Cerebro(provider="offline", background=False, governor_every=0)
        tl = e.run_turn()
        city = c.build_city_context(tl)
        prompt = c.build_unified_prompt(city, brain._select_speakers(tl, city), brain.memory, brain.lang)
    assert line in prompt


def test_a_shorter_year_still_has_its_events(monkeypatch):
    monkeypatch.setattr(config, "TURNS_PER_YEAR", 2)
    rng = random.Random(1)
    got = [e.name for t in range(1, 41) for e in events.calendar_events(t, rng)]
    assert got.count("Holy Week") == 20 and got.count("Spanish Treasure Fleet") > 5


def test_a_calendar_event_wakes_a_house_the_first_time_only():
    """Ruled 2026-12-04. The same fall in sales wakes the house in its first Holy Week and not in
    its second; idle hands still wake it, and so does a fall on a turn no event explains."""
    sys.path.insert(0, os.path.join(ROOT, "cerebro"))
    from c1600.brain.house_memory import HouseMemory
    shadow = {events.HOLY_WEEK.name: events.CALENDAR_SHADOW[events.HOLY_WEEK.name]}

    def house(holy_weeks_before):
        m = HouseMemory("Casa X")
        for t in range(1, 6):
            m.observe(t, "cloth", 10.0, 10, 10, 100.0, 4, 500.0, 900.0, 1, 10.0)
        m.record_order(5, "HOLD", True, "ok")
        for _ in range(holy_weeks_before):
            m.note_calendar(1, shadow)
        m.observe(6, "cloth", 10.0, 3, 3, 30.0, 4, 420.0, 900.0, 1, 10.0)       # the quiet week
        m.note_calendar(6, shadow)
        return m

    first, second = house(0), house(1)
    assert any("sales fell" in w for w in first.wake_reasons(6)), "its first Holy Week wakes it"
    assert second.wake_reasons(6) == [], "it knew this one was coming"
    assert second.wake_reasons(7) == [] and 8 not in second.calendar_quiet
    second.rows[-1]["note"] = "no cloth"
    assert any("hands idle" in w for w in second.wake_reasons(6)), "idle hands wake it whatever the week"
    assert any("turns since" in w for w in second.wake_reasons(9)), "the cadence still runs"


def test_an_event_before_the_house_has_books_does_not_count_as_lived():
    """Review of PR 13: Holy Week falls on turn 2, when a house has two turns of books and a fall is
    judged against three. Counted as lived, it made every later Holy Week quiet without one wake."""
    sys.path.insert(0, os.path.join(ROOT, "cerebro"))
    from c1600.brain.house_memory import HouseMemory
    shadow = {events.HOLY_WEEK.name: events.CALENDAR_SHADOW[events.HOLY_WEEK.name]}
    m = HouseMemory("Casa X")
    for t in (1, 2):
        m.observe(t, "cloth", 10.0, 10, 10, 100.0, 4, 500.0, 900.0, 1, 10.0)
    m.note_calendar(2, shadow)
    assert m.calendar_seen == {} and m.calendar_quiet == []
    for t in range(3, 7):
        m.observe(t, "cloth", 10.0, 10, 10, 100.0, 4, 500.0, 900.0, 1, 10.0)
    m.note_calendar(6, shadow)
    assert m.calendar_seen == {events.HOLY_WEEK.name: 1} and m.calendar_quiet == [], "turn 6 is its first"
    m.note_calendar(10, shadow)
    assert m.calendar_quiet == [10, 11]
    saved = m.to_dict()
    assert saved["calendar_seen"] == {events.HOLY_WEEK.name: 2} and saved["calendar_quiet"] == [10, 11]
