"""The seat's living town (c1600/server/seat_town.py): the head it shows of each house is the one the game drew
(c1600/systems/character.py). Here since 2026-12-23, when the seat's modules moved from tools/ into the server:
before that it was a test of tests/core, which may not import the view."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

pytest.importorskip("flask")
from c1600.server import seat_town            # noqa: E402
from c1600.sim.engine import SimEngine        # noqa: E402
from c1600.systems import character           # noqa: E402

A, B = "Casa Aguirre", "Compañía de Algodón"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def test_the_seat_shows_the_same_man_the_game_drew(world):
    e, aa = world
    tl = e.run_turn()
    town = seat_town.Town(e, aa, A, 1700)
    for n in (B, "Minas del Chocó"):
        assert town.character(n, tl) == tl["people"]["households"][n]["character"]
    assert seat_town.TRAITS is not None and set(seat_town.WANTS) == set(character.WANTS)
