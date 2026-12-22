# -*- coding: utf-8 -*-
"""Memorable events, written by the engine, and the guild's book (ruling A29 (3) and (4); the engine half only,
Daniel 2026-12-22, under A31 (1): the single-pass page is frozen and does not show them; the agent loop reads them).

A pair's last events age out; a mark does not. It is typed: who, what, on what subject, first and last turn, how
often. The guild's book keeps what members did after they are gone, and after the guild is."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.systems import gremios, relations                                 # noqa: E402

ME, OLD, THIRD = "Casa Aguirre", "Taller Moreau", "Casa Tercera"


def _guild(turn, events=(), members=(ME, OLD), good="clothing"):
    return {"turn": turn, "gremios": {"gremios": {good: {"members": list(members)}},
                                      "events": [dict(e, good=good) for e in events]}}


def _letters(book, start, n, frm=OLD, to=ME):
    for i in range(n):
        book.absorb({"turn": start + i, "messages": {"events": [
            {"kind": "OFFER", "from": frm, "to": to, "terms": {"verb": "SELL"}, "terms_text": "SELL 5 cloth"}]}})


def _pair(snapshot):
    return next(iter(snapshot.values()))


def test_a_mark_outlives_the_pairs_last_events():
    b = relations.RelationBook()
    b.absorb(_guild(12, [{"kind": "breach", "by": OLD}]))
    _letters(b, 20, relations.KEEP_EVENTS + 4)
    pair = _pair(b.snapshot())
    assert all(e["turn"] >= 20 for e in pair["events"]), "the breach is out of the pair's last events"
    assert pair["marks"] == [{"by": OLD, "what": "broke_floor", "subject": "clothing", "first": 12, "last": 12, "n": 1,
                              "text": "vendió bajo la postura del gremio de clothing"}]


def test_a_deed_done_again_is_one_mark_that_counts_and_dates_it():
    b = relations.RelationBook()
    for t in (12, 30, 41):
        b.absorb(_guild(t, [{"kind": "breach", "by": OLD}]))
    b.absorb(_guild(50, [{"kind": "breach", "by": OLD}], good="rum"))       # another subject: its own mark
    marks = sorted(_pair(b.snapshot())["marks"], key=lambda m: m["subject"])
    assert [(m["subject"], m["first"], m["last"], m["n"]) for m in marks] == [("clothing", 12, 41, 3), ("rum", 50, 50, 1)]


def test_every_memorable_kind_leaves_a_mark_and_no_other_kind_does():
    b = relations.RelationBook()
    for i, what in enumerate(relations.MEMORABLE):
        b._count(OLD, ME, what, 10 + i, "did {}".format(what))
    for what in ("offered_sell", "accepted", "rejected", "wrote", "joined_guild", "petitioned", "told_true", "gave_gift", "lent"):
        b._count(OLD, ME, what, 30, "did {}".format(what))
    marks = _pair(b.snapshot())["marks"]
    assert sorted(m["what"] for m in marks) == sorted(relations.MEMORABLE)
    assert [relations.gravity(w) for w in relations.MEMORABLE] == list(range(len(relations.MEMORABLE)))
    assert relations.gravity("was_expelled") < relations.gravity("defaulted") < relations.gravity("forgave")


def test_marks_stay_bounded_however_long_the_pair_deals():
    b = relations.RelationBook()
    for t in range(1, 400):
        b.absorb(_guild(t, [{"kind": "breach", "by": (OLD, ME)[t % 2]}]))
    assert len(_pair(b.snapshot())["marks"]) == 2


def test_the_page_reads_the_same_with_the_marks_as_without():
    """A31 (1): the single-pass page is frozen. The marks are in the turn log; the dealings line does not read them."""
    b = relations.RelationBook()
    b.absorb(_guild(12, [{"kind": "breach", "by": OLD}, {"kind": "expelled", "by": OLD}]))
    b.absorb({"turn": 14, "people": {"events": [{"kind": "marriage", "house": ME, "other": OLD, "dowry": 500}]}})
    _letters(b, 20, 3)
    snap = b.snapshot()
    bare = {k: {f: v for f, v in p.items() if f != "marks"} for k, p in snap.items()}
    assert _pair(snap)["marks"] and relations.lines_for(snap, ME) == relations.lines_for(bare, ME)
    assert relations.in_play({"turn": 30, "relations": snap}, ME) == relations.in_play({"turn": 30, "relations": bare}, ME)


def test_in_a_real_run_each_marks_count_is_its_pairs_counter():
    """Over a run of the rule city, every mark is of a memorable kind, and for each doer and kind the marks' counts
    (one per subject) add up to the pair's counter of that kind: the marks lose nothing and invent nothing."""
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(40):
        tl = e.run_turn()
    rel, seen = tl["relations"], 0
    for p in rel.values():
        sums = {}
        for m in p.get("marks") or []:
            assert m["what"] in relations.MEMORABLE and m["first"] <= m["last"] <= tl["turn"]
            sums[(m["by"], m["what"])] = sums.get((m["by"], m["what"]), 0) + m["n"]
            seen += 1
        for who, counts in p["by"].items():
            for what, n in counts.items():
                if what in relations.MEMORABLE:
                    assert sums.get((who, what)) == n, (p["a"], p["b"], who, what)
        assert set(sums) <= {(w, k) for w, c in p["by"].items() for k in c}
    assert seen, "the run made no memorable deed: the test checks nothing"


# ------------------------------------------------------------------ the guild's book
def _guild_book():
    gb = gremios.GremioBook()
    gb.propose(ME, "clothing", 9.0, 1)
    gb.join(OLD, "clothing", 2)
    gb.join(THIRD, "clothing", 3)
    return gb


def test_the_guilds_book_keeps_what_a_member_did_after_it_is_gone_and_after_the_guild_is():
    gb = _guild_book()
    gb.book_of("clothing").setdefault(OLD, {"breaches": 0, "fines": 0.0})["fines"] += 12.34
    gb._event(5, "clothing", "breach", OLD, "vendió bajo la postura")
    gb.leave(OLD, "clothing", 8)
    snap = gb.snapshot()
    assert snap["books"] == {"clothing": {OLD: {"breaches": 1, "fines": 12.3, "left": 8}}}
    assert OLD not in snap["gremios"]["clothing"]["members"]
    gb.leave(THIRD, "clothing", 9)                               # under two members: dissolved
    snap = gb.snapshot()
    assert "clothing" not in snap["gremios"] and set(snap["books"]["clothing"]) == {OLD, THIRD}


def test_a_world_saved_before_the_book_was_kept_still_runs():
    gb = _guild_book()
    del gb.books
    assert "books" in gb.snapshot() and gb.snapshot()["books"] == {}
    gb.leave(OLD, "clothing", 8)
    assert gb.snapshot()["books"]["clothing"][OLD]["left"] == 8


def test_settling_a_breach_writes_the_fine_in_the_book():
    class Tr:
        resource, seller, quantity, price = "clothing", OLD, 10.0, 5.0

    class House:
        name, gold = OLD, 1000.0

    class Gov:
        treasury = 0.0
    gb = _guild_book()
    gb._breach_now = {("clothing", OLD): True}
    gov = Gov()
    gb.settle([Tr()], [House()], gov, 6)
    e = gb.snapshot()["books"]["clothing"][OLD]
    assert e["breaches"] == 1 and e["fines"] > 0 and e["fines"] == round(gov.treasury, 1)


def test_one_deed_has_one_turn_in_the_book_and_in_the_marks():
    """A LEAVE order's event carries the turn it was given; the log it lands in is the next. The book and the pair's
    mark both give the log's turn (QA 2026-12-22, #184, finding 1)."""
    gb, b = _guild_book(), relations.RelationBook()
    b.absorb({"turn": 5, "gremios": gb.snapshot(5)})                     # the relations book learns the members
    gb.leave(OLD, "clothing", 5)
    snap = gb.snapshot(6)
    b.absorb({"turn": 6, "gremios": snap})
    marks = [m for p in b.snapshot().values() for m in p.get("marks") or [] if m["what"] == "left_guild"]
    assert snap["books"]["clothing"][OLD]["left"] == 6
    assert marks and {(m["by"], m["subject"], m["last"]) for m in marks} == {(OLD, "clothing", 6)}


def test_a_guild_formed_again_inherits_its_book():
    gb = _guild_book()
    gb._event(4, "clothing", "breach", OLD, "vendió bajo la postura")
    gb.leave(OLD, "clothing", 5)
    gb.leave(THIRD, "clothing", 5)                                      # dissolved
    assert "clothing" not in gb.snapshot(6)["gremios"]
    gb.propose(THIRD, "clothing", 9.0, 10)
    gb.join(ME, "clothing", 11)
    gb._event(12, "clothing", "breach", THIRD, "vendió bajo la postura")
    snap = gb.snapshot(12)
    assert "clothing" in snap["gremios"]
    assert snap["books"]["clothing"][OLD] == {"breaches": 1, "fines": 0.0, "left": 6}
    assert snap["books"]["clothing"][THIRD] == {"breaches": 1, "fines": 0.0, "left": 6}


def test_the_turn_logs_hold_copies_that_later_deeds_do_not_rewrite():
    """A snapshot goes into the turn log and the saved run: a deed done later must not change it (QA 2026-12-22,
    #184, finding 3)."""
    b = relations.RelationBook()
    b.absorb(_guild(12, [{"kind": "breach", "by": OLD}]))
    first = b.snapshot()
    b.absorb(_guild(13, [{"kind": "breach", "by": OLD}]))
    assert _pair(first)["marks"][0]["n"] == 1 and _pair(first)["marks"][0]["last"] == 12
    assert _pair(b.snapshot())["marks"][0]["n"] == 2
    gb = _guild_book()
    gb._event(4, "clothing", "breach", OLD, "vendió bajo la postura")
    early = gb.snapshot(4)
    gb.book_of("clothing")[OLD]["fines"] += 50.0
    gb._event(5, "clothing", "breach", OLD, "vendió bajo la postura")
    gb.snapshot(5)
    assert early["books"]["clothing"][OLD] == {"breaches": 1, "fines": 0.0}


def test_a_pair_without_marks_has_no_marks_key():
    b = relations.RelationBook()
    _letters(b, 3, 2)
    assert "marks" not in _pair(b.snapshot())
