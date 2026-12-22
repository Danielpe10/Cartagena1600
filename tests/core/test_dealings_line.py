# -*- coding: utf-8 -*-
"""One "Who you deal with" line has a bound (QA 2026-12-22, PR 92 round 4, finding 1): its counts fit in
config.BRIEFING_DEALINGS_COUNTS_CHARS, the kinds past them are named, not counted, and the last event fits in
config.BRIEFING_DEALINGS_LAST_CHARS. A line of the size live play writes is not touched."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.sim import config                 # noqa: E402
from c1600.systems import relations          # noqa: E402

ME, GOV = "Casa Aguirre", relations.GOVERNOR
COUNTED = ("offered_sell", "offered_marry", "accepted", "rejected", "told_true", "told_false", "spied_on", "broke_floor",
           "left_guild", "was_expelled", "petitioned", "granted", "granted_in_part", "denied", "gave_gift", "lent", "repaid",
           "defaulted", "forgave", "demanded", "denounced", "accused_falsely", "voted_for")
LONG = "dejó sin respuesta la oferta (MARRY hijo de Compañía de Algodón con hija de la otra casa, dote 99999) " * 3


def _pair(other, by, text="aceptó la oferta (SELL cut_timber 3 a 4 la pieza)", **kw):
    a, b = sorted((ME, other))
    p = {"a": a, "b": b, "since": 0, "guild_turns": 0, "deals": 0, "kin": False, "by": by,
         "events": [{"turn": 9, "by": other, "text": text}]}
    p.update(kw)
    return {"|".join((a, b)): p}


def _parts(line):
    """The counts and the event of one line: '  Other: <counts>. Last (turn N): <who> <event>'."""
    body, _, tail = line.partition(" Last (turn ")
    return body.split(": ", 1)[1], tail


def test_a_line_of_live_size_reads_as_before():
    # Like the longest live line of the bake-offs of 14 December (324 characters of counts): eight kinds, all counted.
    by = {ME: {"offered_sell": 2, "accepted": 2, "voted_for": 1}, "Minas del Chocó": {"offered_sell": 2, "accepted": 1, "told_true": 1, "voted_for": 2}}
    line = relations.lines_for(_pair("Minas del Chocó", by, deals=1, guild_turns=26, kin=True), ME)[1]
    counts, tail = _parts(line)
    assert "also:" not in counts and len(counts) <= config.BRIEFING_DEALINGS_COUNTS_CHARS
    assert counts.startswith("offers: you made 2 (it accepted 1, refused 0); it made 2 (you accepted 2, refused 0); KIN by marriage")
    assert counts.endswith("Cabildo votes for the other: you 1, it 2.")
    assert tail.endswith("aceptó la oferta (SELL cut_timber 3 a 4 la pieza).")


def test_a_full_line_keeps_its_first_counts_and_names_the_rest():
    full = {k: 99999 for k in COUNTED}
    lines = relations.lines_for(_pair(GOV, {ME: dict(full), GOV: dict(full)}, text=LONG, deals=99999, guild_turns=99999, kin=True), ME)
    counts, tail = _parts(lines[1])
    assert len(counts) <= config.BRIEFING_DEALINGS_COUNTS_CHARS + 1          # the line's own full stop
    assert counts.startswith("offers: you made 199998 (it accepted 99999, refused 99999); it made 199998")
    assert "; also: " in counts and " more." in counts                       # the kinds past the room, by name and a number
    shown, _, named = counts.partition("; also: ")
    assert "offers" not in named and "Cabildo votes" not in shown
    event = tail.split(": ", 1)[1]
    assert event.endswith("...") and len(event) <= len(GOV) + 1 + config.BRIEFING_DEALINGS_LAST_CHARS


def test_every_kind_is_either_counted_or_named_in_order(monkeypatch):
    monkeypatch.setattr(config, "BRIEFING_DEALINGS_COUNTS_CHARS", 200)
    parts = [("kind {}".format(i), "count number {} of the line".format(i)) for i in range(30)]
    out = relations._counts(parts)
    assert len(out) <= 200
    shown, _, named = out.partition("; also: ")
    texts = shown.split("; ")
    assert texts == [t for _k, t in parts[:len(texts)]]                     # counted: the first, in order
    names, _, more = named.partition(" and ")
    names = names.split(", ")
    assert names == [k for k, _t in parts[len(texts):len(texts) + len(names)]]  # named: the next, in order
    assert len(texts) + len(names) + int(more.split()[0]) == 30              # the rest a number: none lost


def test_the_rooms_are_set_in_config_and_a_small_room_still_says_what_is_left(monkeypatch):
    monkeypatch.setattr(config, "BRIEFING_DEALINGS_COUNTS_CHARS", 40)
    monkeypatch.setattr(config, "BRIEFING_DEALINGS_LAST_CHARS", 20)
    full = {k: 3 for k in COUNTED}
    counts, tail = _parts(relations.lines_for(_pair(GOV, {ME: dict(full), GOV: dict(full)}, text=LONG, kin=True), ME)[1])
    assert len(counts) <= 41 and "more" in counts
    assert len(tail.split(": ", 1)[1]) <= len(GOV) + 1 + 20
