# -*- coding: utf-8 -*-
"""Memorable events, written by the engine, and the guild's book (docs/AGENT_LITERATURE_REVIEW.md §2.5 item 2
and §2.4; ruling A29).

A pair's last events age out; a mark does not. It is typed: who, what, on what subject, when, how often. It closes
the pair's line when it is a harm, it brings its maker onto the page when its subject comes up, and the gravest of
a span of turns is carried by that span's line under "Earlier". The guild's book keeps what members did after
they are gone, and only members read it."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from c1600.brain import cerebro_cartagena as cc                              # noqa: E402
from c1600.brain import house_memory as hm                                   # noqa: E402
from c1600.systems import gremios, relations                                 # noqa: E402

ME, OLD, THIRD = "Casa Aguirre", "Taller Moreau", "Casa Tercera"


def _guild(turn, events=(), members=(ME, OLD), good="clothing"):
    return {"turn": turn, "gremios": {"gremios": {good: {"members": list(members)}},
                                      "events": [dict(e, good=good) for e in events]}}


def _letters(book, start, n, frm=OLD, to=ME):
    for i in range(n):
        book.absorb({"turn": start + i, "messages": {"events": [
            {"kind": "OFFER", "from": frm, "to": to, "terms": {"verb": "SELL"}, "terms_text": "SELL 5 cloth"}]}})


def _line(snapshot, other=OLD):
    return next(x for x in relations.lines_for(snapshot, ME) if x.startswith("  {}:".format(other)))


def test_a_harm_closes_the_line_long_after_the_pairs_last_events_have_dropped_it():
    b = relations.RelationBook()
    b.absorb(_guild(12, [{"kind": "breach", "by": OLD}]))
    _letters(b, 20, relations.KEEP_EVENTS + 4)
    snap = b.snapshot()
    pair = next(iter(snap.values()))
    assert all(e["turn"] >= 20 for e in pair["events"]), "the breach is out of the pair's last events"
    assert pair["marks"] == [{"by": OLD, "what": "broke_floor", "subject": "clothing", "first": 12, "last": 12, "n": 1,
                              "text": "vendió bajo la postura del gremio de clothing"}]
    line = _line(snap)
    assert line.endswith(" Of note (turn 12): {} vendió bajo la postura del gremio de clothing.".format(OLD))
    assert "Last (turn" not in line, "the mark takes the place of the latest event: the line is no longer"


def test_a_deed_done_again_is_one_mark_that_counts_and_dates_it():
    b = relations.RelationBook()
    for t in (12, 30, 41):
        b.absorb(_guild(t, [{"kind": "breach", "by": OLD}]))
    marks = next(iter(b.snapshot().values()))["marks"]
    assert len(marks) == 1 and (marks[0]["first"], marks[0]["last"], marks[0]["n"]) == (12, 41, 3)
    assert "Of note (turns 12-41, 3 times): {} vendió".format(OLD) in _line(b.snapshot())


def test_the_gravest_harm_is_the_one_shown_and_a_kindness_does_not_displace_the_latest_event():
    b = relations.RelationBook()
    b.absorb(_guild(12, [{"kind": "breach", "by": OLD}]))
    b.absorb(_guild(13, [{"kind": "expelled", "by": OLD}]))
    b.absorb(_guild(14, [{"kind": "breach", "by": ME}], members=(ME, OLD)))
    assert "Of note (turn 13): {} fue expulsado".format(OLD) in _line(b.snapshot())
    k = relations.RelationBook()
    k.absorb({"turn": 5, "people": {"events": [{"kind": "marriage", "house": ME, "other": OLD, "dowry": 500}]}})
    _letters(k, 9, 1)
    assert [m["what"] for m in next(iter(k.snapshot().values()))["marks"]] == ["married_into"]
    assert "Last (turn 9)" in _line(k.snapshot()) and "Of note" not in _line(k.snapshot())


def test_marks_stay_bounded_however_long_the_pair_deals():
    b = relations.RelationBook()
    for t in range(1, 400):
        b.absorb(_guild(t, [{"kind": "breach", "by": (OLD, ME)[t % 2]}]))
    assert len(next(iter(b.snapshot().values()))["marks"]) == 2


def test_who_marked_a_trade_is_on_the_page_when_a_guild_of_that_trade_is_on_the_table():
    """The subject comes up: a third house proposes a guild of clothing. Moreau, who broke that floor at turn 12
    and has written nothing since, comes before the merely recent."""
    b = relations.RelationBook()
    b.absorb(_guild(12, [{"kind": "breach", "by": OLD}]))
    for i in range(6):
        _letters(b, 100 + i, 1, frm="Casa {}".format(i))
    rel = b.snapshot()
    quiet = {"turn": 120, "relations": rel}
    assert relations.in_play(quiet, ME) == [] and OLD not in "\n".join(cc.relation_lines(quiet, ME))
    proposed = dict(quiet, gremios={"gremios": {}, "proposals": {"clothing": {"by": THIRD, "floor": 9.0, "turn": 119}}})
    assert relations.in_play(proposed, ME) == [OLD]
    assert cc.relation_lines(proposed, ME)[1].startswith("  {}:".format(OLD))
    other_trade = dict(quiet, gremios={"gremios": {}, "proposals": {"rum": {"by": THIRD, "floor": 9.0, "turn": 119}}})
    assert relations.in_play(other_trade, ME) == []
    by_letter = dict(quiet, messages={"open": [{"from": THIRD, "to": ME, "terms": {"verb": "GREMIO", "good": "clothing"}}]})
    assert relations.in_play(by_letter, ME) == [THIRD, OLD], "who awaits the answer first, then who marked the trade"
    ruined = dict(proposed, agents=[{"name": OLD, "bankrupt": True}])
    assert relations.in_play(ruined, ME) == []


def test_deeds_of_the_turn_come_gravest_first_and_name_the_other_party():
    b = relations.RelationBook()
    b.absorb({"turn": 7, "people": {"events": [{"kind": "marriage", "house": ME, "other": THIRD, "dowry": 500}]},
              "gremios": {"gremios": {"clothing": {"members": [ME, OLD]}},
                          "events": [{"kind": "breach", "good": "clothing", "by": OLD}]}})
    tl = {"turn": 7, "relations": b.snapshot()}
    got = relations.deeds_at(tl, ME)
    assert [(d["what"], d["by"], d["other"]) for d in got] == [("broke_floor", OLD, OLD), ("married_into", ME, THIRD)]
    assert relations.deeds_at(dict(tl, turn=8), ME) == [] and relations.deeds_at(tl, "Nobody") == []


def _memory(turns):
    m = hm.HouseMemory(ME)
    for t in range(1, turns + 1):
        m.observe(t, "clothing", 10.0, 5, 5, 50.0, 4, 100.0, 1000.0 + t, 3, 9.0)
    return m


def test_the_line_of_a_span_carries_its_gravest_deed_and_one_deed_is_kept_for_ten_turns():
    m = _memory(40)
    m.remember(12, 8, "you emparentó por matrimonio (dote 500) (Casa Tercera)")
    m.remember(14, 1, "Taller Moreau vendió bajo la postura del gremio de clothing")
    m.remember(16, 5, "Casa Tercera no pudo cumplir la oferta (SELL 5 cloth)")
    assert [(d["turn"], d["gravity"]) for d in m.deeds] == [(14, 1)], "the gravest of the ten turns is the one kept"
    ch = m.chapters()
    assert ch[1].startswith("Turns 11-20:") and ch[1].endswith(" Of note (turn 14): Taller Moreau vendió bajo la postura del gremio de clothing.")
    assert "Of note" not in ch[0] and "Of note" not in ch[2]
    back = hm.memory_from_dict(m.to_dict())
    assert back.deeds == m.deeds and back.chapters() == ch
    assert hm.memory_from_dict({k: v for k, v in m.to_dict().items() if k != "deeds"}).deeds == [], "an older file loads"


def test_a_folded_span_carries_the_gravest_deed_of_all_its_turns():
    m = _memory(300)
    m.remember(14, 4, "Casa Tercera lo denunció por contrabando")
    m.remember(150, 1, "Taller Moreau vendió bajo la postura del gremio de clothing")
    m.remember(170, 6, "Casa Tercera told false")
    first = m.chapters()[0]
    assert first.startswith("Turns 1-200:") and "Of note (turn 150): Taller Moreau" in first and first.count("Of note") == 1
    assert len(m.deeds) == 3 and len(m.chapters()) == hm.MAX_CHAPTERS


def test_the_brain_files_the_turns_gravest_deed_on_the_house_page(monkeypatch):
    """The link from the turn log to the page, through the brain's own briefing code."""
    filed = []
    monkeypatch.setattr(hm.HouseMemory, "remember", lambda self, turn, gravity, text: filed.append((self.name, turn, gravity, text)))
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    cast = [a.name for a in e.agents if not getattr(a, "bankrupt", False)][:2]
    brain = cc.Cerebro(provider="offline", background=False, cast=cast, governor_every=0)
    tl = e.run_turn()
    key = "|".join(sorted(cast))
    tl["relations"] = {key: {"a": sorted(cast)[0], "b": sorted(cast)[1], "since": 1, "guild_turns": 0, "deals": 0, "kin": False,
                             "by": {}, "events": [], "marks": [
        {"by": cast[1], "what": "defaulted", "subject": "", "first": tl["turn"], "last": tl["turn"], "n": 1, "text": "quebró debiendo 500"},
        {"by": cast[0], "what": "forgave", "subject": "", "first": tl["turn"], "last": tl["turn"], "n": 1, "text": "perdonó 500"}]}}
    brain.submit(tl)
    g = relations.gravity("defaulted")
    assert (cast[0], tl["turn"], g, "{} quebró debiendo 500".format(cast[1])) in filed
    assert (cast[1], tl["turn"], g, "you quebró debiendo 500 ({})".format(cast[0])) in filed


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


def test_only_members_read_the_guilds_book():
    gb = _guild_book()
    gb._event(5, "clothing", "breach", OLD, "vendió bajo la postura")
    gb.gremios["clothing"].breaches[OLD] = 1
    gb.leave(OLD, "clothing", 8)
    tl = {"gremios": gb.snapshot()}
    member = "\n".join(cc.gremio_lines(tl, ME, "clothing", [OLD, THIRD]))
    assert "The guild's book, breaches (members only): {} 1 (fined 0 PoE, left turn 8).".format(OLD) in member
    assert "Breaches so far" not in member
    outsider = "\n".join(cc.gremio_lines(tl, OLD, "clothing", [ME, THIRD]))
    assert "guild's book" not in outsider and "left turn" not in outsider
    assert "Breaches so far: {} 1 (fined 0 PoE).".format(OLD) in outsider, "what the plaza knows is as before"
