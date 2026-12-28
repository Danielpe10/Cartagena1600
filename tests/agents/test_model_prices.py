# -*- coding: utf-8 -*-
"""The spend ledger's prices follow the model (c1600/brain/cerebro_cartagena.py, MODEL_PRICES).

Until 2026-12-28 every model that is not local was counted at grok-4.20's list prices unless the three
CEREBRO_PRICE_* variables were set: a live run on Haiku 5.5 read about twelve times its cost, and would have
stopped at its ceiling that much early (the live runs of 2026-12-27 set them by hand).
"""
import pytest

from c1600.brain import cerebro_cartagena as c

PRICE_VARS = ("CEREBRO_PRICE_IN", "CEREBRO_PRICE_CACHED", "CEREBRO_PRICE_OUT", "CEREBRO_PRICE_WRITE", "CEREBRO_MODEL")


@pytest.fixture
def no_price_vars(monkeypatch):
    for k in PRICE_VARS:
        monkeypatch.delenv(k, raising=False)
    return monkeypatch


def test_a_known_model_is_counted_at_its_own_prices(no_price_vars):
    no_price_vars.setenv("CEREBRO_MODEL", "claude-haiku-5-5")
    b = c.Cerebro(provider="anthropic", background=False, cast=[])
    assert (b.price_in, b.price_cached, b.price_out) == (0.10, 0.01, 0.50)
    assert b.price_write == pytest.approx(c.CACHE_WRITE_FACTOR * 0.10)


def test_the_default_anthropic_model_has_prices_of_its_own(no_price_vars):
    b = c.Cerebro(provider="anthropic", background=False, cast=[])
    assert b.model == c.DEFAULT_MODELS["anthropic"]
    assert (b.price_in, b.price_cached, b.price_out) == c.list_prices("anthropic", b.model) != c.DEFAULT_PRICES


def test_an_unknown_model_keeps_the_old_default_and_a_local_one_is_free(no_price_vars):
    assert c.list_prices("xai", "grok-4.20-0309-non-reasoning") == c.DEFAULT_PRICES == (1.25, 0.20, 2.50)
    assert c.list_prices("anthropic", "claude-opus-5") == c.DEFAULT_PRICES      # not opus-5-5: no price of its own here
    assert c.list_prices("local", "claude-haiku-5-5") == (0.0, 0.0, 0.0)
    b = c.Cerebro(provider="xai", background=False, cast=[])
    assert (b.price_in, b.price_cached, b.price_out) == c.DEFAULT_PRICES


def test_the_three_variables_still_win(no_price_vars):
    no_price_vars.setenv("CEREBRO_MODEL", "claude-haiku-5-5")
    no_price_vars.setenv("CEREBRO_PRICE_IN", "3")
    no_price_vars.setenv("CEREBRO_PRICE_OUT", "9")
    b = c.Cerebro(provider="anthropic", background=False, cast=[])
    assert (b.price_in, b.price_cached, b.price_out) == (3.0, 0.01, 9.0)


def test_the_table_agrees_with_the_bake_off_contestants():
    import json, os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools", "bake_off_contestants.json")
    with open(path, encoding="utf-8") as f:
        book = json.load(f)
    for k in book["contestants"]:
        if k["provider"] == "anthropic":
            assert c.list_prices("anthropic", k["model"]) == tuple(k["prices"]), k["name"]
