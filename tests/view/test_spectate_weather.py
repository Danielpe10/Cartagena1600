"""The stream view's weather (FX plan stage 4): spectate._weather gives each turn its season and squalls, from the
seed and the turn alone, with the odds the config gives each season."""
import pytest

pytest.importorskip("flask")
from c1600.server import spectate          # noqa: E402
from c1600.sim import config               # noqa: E402


def test_the_same_turn_always_has_the_same_sky():
    assert spectate._weather(7, 1700) == spectate._weather(7, 1700)
    skies = {str(spectate._weather(t, 1700)["rain"]) for t in range(1, 200)}
    assert len(skies) > 10                                   # and the turns differ


def test_the_season_follows_the_calendar():
    for t in range(1, 13):
        assert spectate._weather(t, 1)["season"] == (t - 1) % config.TURNS_PER_YEAR + 1
    assert spectate._weather(0, 1) == {"season": 1, "rain": []}   # before the first turn: no sky drawn yet


def test_squalls_come_with_the_wet_season():
    n = 2000
    wet = {s: 0 for s in range(1, config.TURNS_PER_YEAR + 1)}
    for t in range(1, n * config.TURNS_PER_YEAR + 1):
        w = spectate._weather(t, 42)
        wet[w["season"]] += bool(w["rain"])
        for a, b, k in w["rain"]:
            assert 0 < a < b <= 0.98 and 0.5 <= k <= 1.0
    for s, odds in enumerate(config.RAIN_ODDS_BY_SEASON, start=1):
        assert abs(wet[s] / n - odds) < 0.04, (s, wet[s] / n, odds)
