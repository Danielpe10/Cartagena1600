"""The street trades in the 3D view (docs/view/VISTA_PLAN.md, E): their data in studio/voxels.json and the page that
draws them agree, they come from an approved concept picture (plan gate 1), and Daniel's fixes to it hold."""
import json
import pathlib
import re

import c1600

ROOT = pathlib.Path(c1600.ROOT)
VOX = json.loads((ROOT / "studio" / "voxels.json").read_text(encoding="utf-8"))
PAGE = (ROOT / "static" / "vista3d" / "main.js").read_text(encoding="utf-8")
LOOKS = ("vendedora_ocre", "vendedora_salvia", "vendedor", "panero", "pregonero", "tambor", "carretero", "pescador",
         "pescadero", "casabera")
CARRIES = ("rod", "paper", "drum", "goad", "net", "fishboard", "flatbasket")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _colours(node):
    if isinstance(node, str):
        if node.startswith("#"):
            yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _colours(v)
    elif isinstance(node, list):
        for v in node:
            yield from _colours(v)


def test_from_an_approved_picture():
    c = VOX["concept_trades"]
    assert c.get("approved"), "the trades are built from concept_trades, which must be approved"
    assert c.get("approved_for"), "Daniel's fixes to the picture are written down"


def test_every_look_is_a_person_and_every_carry_is_drawn():
    P = VOX["people"]
    for look in LOOKS:
        assert look in P, look
        like = P[look].get("like")
        assert like is None or like in P, f"{look} is like {like}, which is no look"
    for carry in CARRIES:
        assert f"K === '{carry}'" in PAGE, f"makeFigure never draws the carry {carry}"
    for kind in {k for ks in VOX["trades"]["stalls"].values() for k in ks}:
        assert kind in P, f"a stall is kept by {kind}, which is no look"


def test_the_fruit_seller_is_a_woman_in_the_line_ups_colours():
    """Daniel's fix: the fruit seller a woman, in the women's colours of the people line-up."""
    P = VOX["people"]
    for kind in VOX["trades"]["stalls"]["fruta"]:
        assert P[kind].get("like", "").startswith("mujer_"), kind


def test_the_net_is_a_cone_not_a_cage():
    """Daniel's fix: a draped throwing net, a cone of mesh, not a cage of rings and ribs."""
    net = PAGE[PAGE.index("K === 'net'"):PAGE.index("K === 'fishboard'")]
    assert "ring" not in net.lower() and "rib" not in net.lower()


def test_colours_are_colours():
    bad = [c for c in _colours(VOX["trades"]) if not HEX.match(c)]
    bad += [c for look in LOOKS for c in _colours(VOX["people"][look]) if not HEX.match(c)]
    assert not bad, bad


def test_the_crier_walks_between_landmarks():
    stops = VOX["trades"]["crier"]["stops"]
    assert len(stops) >= 2
    assert all(isinstance(s, str) for s in stops)


def test_they_can_be_switched_off():
    assert "Q.get('trades') !== '0'" in PAGE
