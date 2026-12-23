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
    assert "also, not counted:" not in counts and len(counts) <= config.BRIEFING_DEALINGS_COUNTS_CHARS
    assert counts.startswith("offers: you made 2 (it accepted 1, refused 0); it made 2 (you accepted 2, refused 0); KIN by marriage")
    assert counts.endswith("Cabildo votes for the other: you 1, it 2.")
    assert tail.endswith("aceptó la oferta (SELL cut_timber 3 a 4 la pieza).")


def test_a_full_line_keeps_its_first_counts_and_names_the_rest():
    full = {k: 99999 for k in COUNTED}
    lines = relations.lines_for(_pair(GOV, {ME: dict(full), GOV: dict(full)}, text=LONG, deals=99999, guild_turns=99999, kin=True), ME)
    counts, tail = _parts(lines[1])
    assert len(counts) <= config.BRIEFING_DEALINGS_COUNTS_CHARS + 1          # the line's own full stop
    assert counts.startswith("offers: you made 199998 (it accepted 99999, refused 99999); it made 199998")
    assert "; also, not counted: " in counts and " more." in counts                       # the kinds past the room, by name and a number
    shown, _, named = counts.partition("; also, not counted: ")
    assert "offers" not in named and "Cabildo votes" not in shown
    event = tail.split(": ", 1)[1]
    assert event.endswith("...") and len(event) <= len(GOV) + 1 + config.BRIEFING_DEALINGS_LAST_CHARS


def test_loans_repayments_and_defaults_are_counted_however_full_the_line():
    # They come right after the offers, so a line with every kind at its largest still counts them (Daniel, 2026-12-22:
    # loans and defaults, then debts repaid).
    full = {k: 99999 for k in COUNTED}
    for other in (GOV, "Minas del Chocó"):
        line = relations.lines_for(_pair(other, {ME: dict(full), other: dict(full)}, text=LONG, deals=99999,
                                         guild_turns=99999, kin=True), ME)[1]
        shown, _, named = _parts(line)[0].partition("; also, not counted: ")
        texts = shown.split("; ")
        offers = 2 if texts[1].startswith("it made") else 1                  # "offers: you made ...; it made ..."
        assert texts[offers:offers + 3] == ["loans made: you 99999, it 99999", "debts repaid: you 99999, it 99999",
                                            "defaults: you 99999, it 99999"], texts
        assert "loans" not in named and "repaid" not in named and "defaults" not in named
    only = relations.lines_for(_pair("Minas del Chocó", {ME: {"lent": 2, "gave_gift": 2},
                                                         "Minas del Chocó": {"repaid": 1, "defaulted": 1}}), ME)[1]
    assert _parts(only)[0] == "loans made: you 2, it 0; debts repaid: you 0, it 1; defaults: you 0, it 1; gifts: you 2, it 0."


def test_every_kind_is_either_counted_or_named_in_order(monkeypatch):
    monkeypatch.setattr(config, "BRIEFING_DEALINGS_COUNTS_CHARS", 200)
    parts = [("kind {}".format(i), "count number {} of the line".format(i)) for i in range(30)]
    out = relations._counts(parts)
    assert len(out) <= 200
    shown, _, named = out.partition("; also, not counted: ")
    texts = shown.split("; ")
    assert texts == [t for _k, t in parts[:len(texts)]]                     # counted: the first, in order
    if named[:1].isdigit():                                                  # "24 more kinds": no room for a name
        names, more = [], named
    else:
        names, _, more = named.partition(" and ")
        names = names.split(", ")
    assert names == [k for k, _t in parts[len(texts):len(texts) + len(names)]]  # named: the next, in order
    assert len(texts) + len(names) + int((more or "0").split()[0]) == 30     # the rest a number: none lost


# Each count a pair can hold, alone, and the part it makes: its kind (the name used when the line has no room to
# count it) must say the same as its text (QA 2026-12-22, #176, findings 1 and 2).
ONE = [
    ({"by_me": {"offered_sell": 1}}, "offers", "offers: you made 1 (it accepted 0, refused 0)"),
    ({"kin": True}, "kin", "KIN by marriage"),
    ({"by_them": {"told_true": 1}}, "its word checked", "of 1 things it told you that were later checked, 1 matched the books and 0 did not"),
    ({"by_them": {"spied_on": 1}}, "its spying", "it had your books looked into 1 time(s)"),
    ({"by_me": {"spied_on": 1}}, "your spying", "you were found looking into its books 1 time(s)"),
    ({"deals": 1}, "sales", "1 sale(s) done between you"),
    ({"guild_turns": 1}, "a guild", "1 turns in a guild together; floor broken by you 0 times, by it 0"),
    ({"by_me": {"left_guild": 1}}, "you left a guild", "you left the guild 1 time(s)"),
    ({"by_them": {"left_guild": 1}}, "it left a guild", "it left the guild 1 time(s)"),
    ({"by_me": {"was_expelled": 1}}, "you were expelled", "you were expelled"),
    ({"by_them": {"was_expelled": 1}}, "it was expelled", "it was expelled"),
    ({"by_me": {"petitioned": 1}, "other": GOV}, "petitions", "petitions: 1 filed; granted 0, in part 0, denied 0"),
    ({"by_me": {"gave_gift": 1}}, "gifts", "gifts: you 1, it 0"),
    ({"by_me": {"lent": 1}}, "loans made", "loans made: you 1, it 0"),
    ({"by_me": {"repaid": 1}}, "debts repaid", "debts repaid: you 1, it 0"),
    ({"by_me": {"defaulted": 1}}, "defaults", "defaults: you 1, it 0"),
    ({"by_me": {"forgave": 1}}, "debts forgiven", "debts forgiven: you 1, it 0"),
    ({"by_me": {"demanded": 1}}, "debts demanded before the Governor", "debts demanded before the Governor: you 1, it 0"),
    ({"by_me": {"denounced": 1}}, "denunciations", "denunciations: you 1, it 0"),
    ({"by_me": {"accused_falsely": 1}}, "false denunciations", "false denunciations: you 1, it 0"),
    ({"by_me": {"voted_for": 1}}, "Cabildo votes for the other", "Cabildo votes for the other: you 1, it 0"),
]


def test_each_count_is_named_by_the_kind_it_is():
    for spec, kind, text in ONE:
        other = spec.get("other", "Minas del Chocó")
        p = {"a": ME, "b": other, "since": 0, "guild_turns": spec.get("guild_turns", 0), "deals": spec.get("deals", 0),
             "kin": spec.get("kin", False), "by": {ME: dict(spec.get("by_me", {})), other: dict(spec.get("by_them", {}))}, "events": []}
        assert relations._pair_parts(p, ME, other) == [(kind, text)], spec


def test_the_names_of_what_is_not_counted_read_plainly():
    assert relations._named(["a guild", "you were expelled", "gifts"], 200) == "also, not counted: a guild, you were expelled, gifts"
    assert relations._named(["a guild", "you were expelled", "gifts"], 40) == "also, not counted: a guild and 2 more"
    long = ["debts demanded before the Governor", "false denunciations"]
    assert relations._named(long[:1], 30) == "also, not counted: 1 more kind"           # a name longer than the number
    assert relations._named(long, 31) == "also, not counted: 2 more kinds"
    assert relations._named(long[:1], 29) == ""


def test_the_rooms_are_set_in_config_and_a_small_room_still_says_what_is_left(monkeypatch):
    monkeypatch.setattr(config, "BRIEFING_DEALINGS_COUNTS_CHARS", 40)
    monkeypatch.setattr(config, "BRIEFING_DEALINGS_LAST_CHARS", 20)
    full = {k: 3 for k in COUNTED}
    counts, tail = _parts(relations.lines_for(_pair(GOV, {ME: dict(full), GOV: dict(full)}, text=LONG, kin=True), ME)[1])
    assert len(counts) <= 41 and "more" in counts
    assert len(tail.split(": ", 1)[1]) <= len(GOV) + 1 + 20
