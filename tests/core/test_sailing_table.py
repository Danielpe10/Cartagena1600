"""One sailing table for the merchant houses and the player's ships (docs/core/UNITS_AND_TIME.md, row 4).
Before, Havana was 4 turns one way for a merchant house and 4 there and back for the player."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.sim import config
from c1600.systems import world


def test_merchant_routes_from_cartagena_use_the_table():
    for key, route in world.TRADE_ROUTES.items():
        ends = {route.origin, route.destination}
        if "cartagena" in ends:
            other = (ends - {"cartagena"}).pop()
            assert route.travel_turns == config.SAILING_TURNS[other], key


def test_a_players_voyage_is_there_and_back():
    for port, spec in config.EXPORT_PORTS.items():
        assert spec["transit_turns"] == 2 * config.SAILING_TURNS[port], port


def test_the_game_pages_copy_of_the_ports_agrees():
    src = open(os.path.join(ROOT, "static/game.js"), encoding="utf-8").read()        # the game page's script, since 2026-12-21
    block = src[src.index("const EXPORT_PORTS_JS"):]
    block = block[:block.index("\n};")]
    found = {m.group(1): (int(m.group(2)), float(m.group(3)))
             for m in re.finditer(r"(\w+):\s*\{transit:\s*(\d+),\s*mult:\s*([\d.]+)\}", block)}
    assert found == {p: (s["transit_turns"], s["price_mult"]) for p, s in config.EXPORT_PORTS.items()}
