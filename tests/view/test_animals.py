"""The city's animals in the 3D view (docs/view/VISTA_PLAN.md, E): their data in studio/voxels.json and the page
that draws them agree, and they come from an approved concept picture (plan gate 1)."""
import json
import pathlib
import re

import c1600

ROOT = pathlib.Path(c1600.ROOT)
VOX = json.loads((ROOT / "studio" / "voxels.json").read_text(encoding="utf-8"))
PAGE = (ROOT / "static" / "vista3d" / "main.js").read_text(encoding="utf-8")
KINDS = ("dog", "chicken", "pig", "donkey", "gull", "pelican", "zopilote", "guala")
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
    c = VOX["concept_animals"]
    assert c.get("approved"), "the animals are built from concept_animals, which must be approved"


def test_every_kind_has_its_data_and_its_builder():
    A = VOX["animals"]
    for kind in KINDS:
        assert kind in A, kind
        assert f"A.{kind}" in PAGE or f"VOX.animals.{kind}" in PAGE, f"the page never reads animals.{kind}"
    for builder in ("makeDog", "makeHen", "makeChick", "makePig", "makeDonkey", "makeGull", "makePelican",
                    "makeZopilote", "makeGuala"):
        assert f"function {builder}(" in PAGE, builder


def test_colours_are_colours():
    bad = [c for c in _colours(VOX["animals"]) if not HEX.match(c)]
    assert not bad, bad


def test_sizes_follow_the_person():
    """Daniel's fix: sizes from the 0.9-tile person, not the picture. A pelican's span about two people's width
    (a person is about 0.4 across), the gull's well under it."""
    A = VOX["animals"]
    assert 1.2 <= A["pelican"]["span"] <= 2.0
    assert A["gull"]["span"] < A["pelican"]["span"]
    assert A["guala"]["height"][0] > A["gull"]["height"][1], "the gualas soar above the gulls"


def test_they_can_be_switched_off():
    assert "Q.get('animals') !== '0'" in PAGE
