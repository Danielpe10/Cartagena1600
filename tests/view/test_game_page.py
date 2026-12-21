# -*- coding: utf-8 -*-
"""The game page (static/game.html, game.css, game.js) is served as it is, and what it needs from config comes
from /api/game/page-values (docs/project/PARTITION_PLAN.md, phase 5, 2026-12-21)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

pytest.importorskip("flask")

from c1600.server import play_server                   # noqa: E402
from c1600.sim import config as cfg                    # noqa: E402

KEYS = {"fob_prices", "chain_groups", "good_names", "markup", "alcabala_defaults", "alcabala_goods",
        "building_catalogue"}


@pytest.fixture(scope="module")
def client():
    return play_server.app.test_client()


def test_the_page_is_the_file_as_it_is(client):
    r = client.get("/")
    assert r.status_code == 200 and r.mimetype == "text/html"
    page = r.get_data(as_text=True)
    with open(os.path.join(ROOT, "static", "game.html"), encoding="utf-8") as f:
        assert page.replace("\r\n", "\n") == f.read()
    assert "@@" not in page                                              # nothing is filled in by the server
    assert page.count("<!--fill:tariff-rows-->") == 2 and page.count("<!--fill:alcabala-rows-->") == 2
    assert '<script src="/static/game.js"></script>' in page


def test_the_values_come_from_config(client):
    from c1600.houses.player import building_prices
    r = client.get("/api/game/page-values")
    assert r.status_code == 200 and r.mimetype == "application/json"
    v = r.get_json()
    assert set(v) == KEYS
    assert v["fob_prices"] == cfg.FOB_PRICES
    assert v["markup"] == cfg.IMPORT_MARKUP_FACTOR
    assert v["building_catalogue"] == building_prices()                  # what the engine charges (test_obras)
    assert v["alcabala_defaults"] == {k: round(x * 100, 1) for k, x in cfg.PRODUCT_ALCABALA.items()}
    in_a_chain = {g for _, goods in v["chain_groups"] for g in goods}
    assert v["alcabala_goods"] and set(v["alcabala_goods"]) <= in_a_chain   # a slider no chain shows is lost
    assert in_a_chain <= set(v["good_names"]) | set(cfg.FOB_PRICES)


def test_the_script_reads_every_value_the_route_gives():
    with open(os.path.join(ROOT, "static", "game.js"), encoding="utf-8") as f:
        js = f.read()
    assert "fetch('/api/game/page-values')" in js
    for key in KEYS:
        assert "v.%s" % key in js, key
