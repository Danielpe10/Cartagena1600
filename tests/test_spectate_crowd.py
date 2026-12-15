"""The stream view's crowds follow the city (FX plan stage 2): spectate._crowd reads the market's pull, the
fleets come home and the contentment from the turn logs alone."""
import pytest

pytest.importorskip("flask")
from c1600.server import spectate          # noqa: E402
from c1600.sim import config               # noqa: E402


def _tl(turn, value, fleets=(), happiness=0.7):
    return {"turn": turn, "trades": [{"qty": value, "price": 1.0}], "town": {"happiness": happiness},
            "fleets": [{"id": i, "destination": d} for i, d in fleets]}


def test_the_market_reads_this_turn_against_the_usual():
    log = [_tl(t, 1000) for t in range(1, config.CROWD_TRADE_MEMORY + 1)]
    usual = _tl(len(log) + 1, 1000)
    assert spectate._crowd(usual, log + [usual])["market"] == 0.5
    busy = _tl(len(log) + 1, 3000)
    assert spectate._crowd(busy, log + [busy])["market"] == 1.0
    quiet = _tl(len(log) + 1, 250)
    assert spectate._crowd(quiet, log + [quiet])["market"] == 0.125


def test_a_second_look_at_the_same_turn_gives_the_same_answer():
    log = [_tl(1, 1000), _tl(2, 2000, fleets=[("a", "cartagena")]), _tl(3, 4000)]
    once = spectate._crowd(log[-1], log)
    assert spectate._crowd(log[-1], log) == once
    assert spectate._crowd(log[1], log[:2]) == spectate._crowd(log[1], log)   # later turns in the log are not read


def test_fleets_bound_here_that_left_the_log_have_come_home():
    before = _tl(1, 1000, fleets=[("a", "cartagena"), ("b", "cartagena"), ("c", "sevilla"), ("d", "cartagena")])
    now = _tl(2, 1000, fleets=[("d", "cartagena"), ("e", "cartagena")])
    c = spectate._crowd(now, [before, now])
    assert c["fleets_home"] == 2                                     # a and b; c sailed elsewhere, d still at sea
    assert c["wharf"] == round(2 / config.CROWD_FLEETS_FULL, 3)
    first = spectate._crowd(before, [before])                       # no turn before: nothing has come in
    assert first["fleets_home"] == 0 and first["market"] == 0.5


def test_contentment_is_the_towns():
    tl = _tl(1, 1000, happiness=0.4123)
    assert spectate._crowd(tl, [tl])["content"] == 0.412
