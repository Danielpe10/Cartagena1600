"""The short sounds (static/ambience.js), shared by the isometric page and the 3D view (docs/view/VISTA_PLAN.md, A6
and E): every file a sound names is in static/sfx with its source recorded, every sound has its Spanish name on the
3D view's sound map, and the sounds that belong to the 3D view's moving places never play on a page that gives none."""
import pathlib
import re

import c1600

ROOT = pathlib.Path(c1600.ROOT)
AMB = (ROOT / "static" / "ambience.js").read_text(encoding="utf-8")
PAGE = (ROOT / "static" / "vista3d" / "main.js").read_text(encoding="utf-8")
SOURCES = (ROOT / "static/sfx/SOURCES.md").read_text(encoding="utf-8")
KINDS = dict(re.findall(r"^    (\w+): +\{ files: \[([^\]]*)\]", AMB, re.M))


def test_kinds_are_read():
    assert {"gull", "cry", "creak", "rooster", "donkey", "hammer", "cart"} <= set(KINDS)


def test_every_file_is_there_with_its_source():
    for kind, files in KINDS.items():
        for f in re.findall(r"'([^']+)'", files):
            assert (ROOT / "static" / "sfx" / f"{f}.mp3").is_file(), f"{kind}: static/sfx/{f}.mp3"
            assert f in SOURCES or f.rstrip("_0123456789") in SOURCES, f"{kind}: {f} has no line in static/sfx/SOURCES.md"


def test_every_sound_has_its_spanish_name():
    names = re.search(r"const SOUND_NAME = \{([^}]*)\}", PAGE).group(1)
    for kind in list(KINDS) + ["salute", "drum", "bando"]:
        assert re.search(rf"\b{kind}: '", names), f"the sound map has no name for {kind}"


def test_moving_place_sounds_need_the_page():
    """The isometric page gives no moving places: a sound bound to one must wait for the page's word."""
    places = re.search(r"const PLACES = \[([^\]]*)\]", AMB).group(1)
    for kind in ("hammer", "cart", "dog"):
        line = re.search(rf"^    {kind}: +\{{.*$", AMB, re.M).group(0)
        place = re.search(r"near: '(\w+)'", line).group(1)
        assert f"'{place}'" in places, kind
        assert f"placeOf(m, '{place}')[0] >" in line, f"{kind} plays with no word from the page"


def test_the_mixer():
    assert "Ambience.mix({ sfx:" in PAGE and "mix(m)" in AMB


def test_the_salute_brings_the_music_forward():
    """The fleet's cue (VISTA_PLAN E): the salute asks the music to bring its next song forward, never onto a song."""
    music = (ROOT / "static" / "music.js").read_text(encoding="utf-8")
    cue = re.search(r"^    cue\(inS, minRest\) \{.*?^    \},", music, re.M | re.S)
    assert cue, "static/music.js has no Music.cue"
    body = cue.group(0)
    assert "songStart > now" in body and "songEnd +" in body and "at >= nextSongAt" in body, "the cue must wait for the last song and only bring the next one forward"
    assert re.search(r"kind === 'salute'.*Music\.cue\(", PAGE), "the salute does not ask for the cue"


def test_the_crier_and_the_murmur_have_their_files():
    """The crier's proclamation after his drum, and the market's murmur (VISTA_PLAN E): files there, sources recorded."""
    for name in (re.search(r"const BANDO = '(\w+)'", AMB).group(1), re.search(r"murmurName = '(\w+)'", AMB).group(1)):
        assert (ROOT / "static" / "sfx" / f"{name}.mp3").is_file(), f"static/sfx/{name}.mp3"
        assert f"`{name}.mp3`" in SOURCES, f"{name} has no line in static/sfx/SOURCES.md"


def test_the_murmur_needs_the_page_and_the_day():
    """The isometric page gives no moving places: the murmur stays silent there, and at night."""
    line = re.search(r"^ *const v = any && .*MURMUR.*$", AMB, re.M)
    assert line and "!mood.night" in line.group(0), "the murmur's level must wait for the page's places and the day"
    assert "Object.keys(mood.places).length > 0" in AMB
