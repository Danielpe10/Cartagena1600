# -*- coding: utf-8 -*-
"""Phase 1 of docs/project/STRUCTURE.md: the game is one package, c1600. These checks keep it one."""
import importlib
import os
import pickle
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.sim import worldstate                      # noqa: E402

OLD_TOP = sorted(set(worldstate._OLD_MODULES) | set(worldstate._OLD_PACKAGES))


def test_no_module_of_the_game_is_left_at_its_old_name():
    """Two copies of a module (say `config` and `c1600.sim.config`) would hold two copies of its state."""
    for name in OLD_TOP:
        if name == "play_server":            # the root's play_server.py only runs c1600/server/play_server.py
            continue
        assert not os.path.exists(os.path.join(ROOT, name + ".py")), name
        folder = os.path.join(ROOT, name)
        # a working copy that ran Python before the move keeps agents/, buildings/, cerebro/ holding only
        # __pycache__ (git does not remove untracked files): that is not a module (QA 2026-12-05, finding 1)
        left = [f for f in os.listdir(folder) if f != "__pycache__"] if os.path.isdir(folder) else []
        assert not left, (name, left)


def test_a_run_imports_nothing_by_an_old_name():
    from c1600.sim.engine import SimEngine
    from c1600.server import play_server  # noqa: F401  (the server imports nearly everything)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.add_player("Don Diego", "hacendado")
    for _ in range(3):
        e.run_turn()
    assert not [m for m in OLD_TOP if m in sys.modules], [m for m in OLD_TOP if m in sys.modules]


def test_every_package_imports():
    for pkg in ("sim", "systems", "houses", "buildings", "orders", "brain", "map", "server"):
        importlib.import_module("c1600." + pkg)


def test_a_save_written_before_the_move_names_classes_that_still_load():
    for old, new in (("engine", "c1600.sim.engine"), ("agents.casa", "c1600.houses.casa"),
                     ("buildings.farm", "c1600.buildings.farm"), ("player", "c1600.houses.player"),
                     ("market", "c1600.systems.market"), ("cerebro.house_memory", "c1600.brain.house_memory"),
                     ("collections", "collections")):
        assert worldstate.new_module_name(old) == new
    # a pickle that names agents.casa.Casa, as one written before the move does
    from c1600.houses.casa import Casa
    raw = pickle.dumps(Casa, protocol=2).replace(b"c1600.houses.casa", b"agents.casa")
    assert b"agents.casa" in raw
    import io
    assert worldstate._Unpickler(io.BytesIO(raw)).load() is Casa


def test_the_server_serves_every_file_the_stream_view_asks_for():
    pytest.importorskip("flask")
    from c1600.server import play_server
    page = open(os.path.join(ROOT, "static", "spectate.html"), encoding="utf-8").read()
    wanted = sorted(set(re.findall(r'["\'](/static/[A-Za-z0-9_./-]+\.(?:js|png|json|css|mp3|ogg|wav))["\']', page)))
    assert wanted, "the stream view asks for no static file?"
    c = play_server.app.test_client()
    for url in wanted:
        if os.path.exists(os.path.join(ROOT, url.lstrip("/"))):
            assert c.get(url).status_code == 200, url
