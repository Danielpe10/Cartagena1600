# -*- coding: utf-8 -*-
"""Memory as a run grows long (docs/agents/AGENT_LITERATURE_REVIEW.md §2.5, items 1, 3 and 4).

The dealings tab shows first whoever the house has business with this turn, not only the most recent; and the
turns under "Earlier" fold into longer spans when they are old, where before they fell off the page."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.brain import cerebro_cartagena as cc                              # noqa: E402
from c1600.brain import house_memory as hm                                   # noqa: E402
from c1600.systems import relations                                          # noqa: E402

ME, OLD = "Casa Aguirre", "Taller Moreau"
OTHERS = ["Casa {}".format(i) for i in range(1, 7)]


def _book_with_an_old_breach():
    """Moreau broke the guild's floor against us at turn 12; six other houses have written to us since."""
    b = relations.RelationBook()
    b.absorb({"turn": 11, "gremios": {"gremios": {"clothing": {"members": [ME, OLD]}}, "events": []}})
    b.absorb({"turn": 12, "gremios": {"gremios": {"clothing": {"members": [ME, OLD]}},
                                      "events": [{"kind": "breach", "good": "clothing", "by": OLD}]}})
    for i, other in enumerate(OTHERS):
        b.absorb({"turn": 100 + i, "messages": {"events": [
            {"kind": "OFFER", "from": other, "to": ME, "terms": {"verb": "SELL"}, "terms_text": "SELL 5 cloth"}]}})
    return b.snapshot()


def test_by_recency_alone_the_old_breach_is_off_the_page():
    """What was so before: the four most recent, and nothing of turn 12."""
    page = "\n".join(relations.lines_for(_book_with_an_old_breach(), ME))
    assert OLD not in page and OTHERS[-1] in page


def test_the_breach_of_turn_12_is_on_the_page_when_its_maker_offers_a_guild_at_turn_120():
    """The recall test of §2.5 item 4."""
    rel = _book_with_an_old_breach()
    tl = {"turn": 120, "relations": rel, "messages": {"open": [
        {"id": 9, "turn": 120, "kind": "OFFER", "from": OLD, "to": ME, "terms": {"verb": "GREMIO"}}]}}
    assert relations.in_play(tl, ME) == [OLD]
    lines = cc.relation_lines(tl, ME)
    assert lines[1].startswith("  {}:".format(OLD)), "who awaits our answer comes first"
    assert "floor broken by you 0 times, by it 1" in lines[1] and "Last (turn 12)" in lines[1]
    assert len(lines) == 1 + 4, "the page is no longer than before"
    assert OTHERS[-1] in "\n".join(lines) and OTHERS[0] not in "\n".join(lines), "the most recent fill what room is left"


def test_who_is_in_play_and_in_what_order():
    rel = {"k": {"a": ME, "b": "Casa Kin", "kin": True, "since": 1, "guild_turns": 0, "deals": 0, "by": {}, "events": []}}
    tl = {"relations": rel,
          "messages": {"open": [{"from": ME, "to": "Casa Asked"}, {"from": "Casa Asks", "to": ME}, {"from": "X", "to": "Y"}]},
          "gremios": {"gremios": {"sugar": {"members": [ME, "Casa Fellow"]}, "rum": {"members": ["Casa Elsewhere", "Z"]}}},
          "cabildo": {"next_election": 130, "candidates": ["Casa Stands", ME], "seats": {ME: "regidor"},
                      "motions": [{"by": "Casa Mover", "status": "open"}, {"by": "Casa Done", "status": "passed"}]}}
    assert relations.in_play(tl, ME, ["Casa Rival"]) == ["Casa Asks", "Casa Asked", "Casa Fellow", "Casa Kin", "Casa Rival"]
    assert relations.in_the_public_eye(tl, ME) == ["Casa Stands", "Casa Mover"]
    quiet = dict(tl, cabildo={"next_election": None, "candidates": ["Casa Stands"], "seats": {},
                              "motions": [{"by": "Casa Mover", "status": "open"}]})
    assert relations.in_the_public_eye(quiet, ME) == [], "no election to come and no seat: nobody to judge"
    assert relations.in_play({}, ME) == [] and relations.in_play(None, ME) == [] and relations.in_the_public_eye(None, ME) == []
    ruin = dict(tl, agents=[{"name": "Casa Kin", "bankrupt": True}, {"name": "Casa Stands", "bankrupt": True}, {"name": "Casa Asks"}])
    assert "Casa Kin" not in relations.in_play(ruin, ME) and "Casa Asks" in relations.in_play(ruin, ME), "a ruined house is in nobody's play"
    assert relations.in_the_public_eye(ruin, ME) == ["Casa Mover"]
    again = dict(ruin, agents=ruin["agents"] + [{"name": "Casa Kin", "bankrupt": False}])      # founded anew under the old name
    assert "Casa Kin" in relations.in_play(again, ME), "a name is ruined only when no house of it stands"


def test_a_side_that_made_no_offer_is_not_spelt_out():
    line = relations.lines_for(_book_with_an_old_breach(), ME)[1]
    assert "offers: it made 1 (you accepted 0, refused 0)" in line and "you made 0" not in line


def test_when_both_sides_made_offers_both_are_spelt_out():                         # QA 2026-12-17, finding 2
    b = relations.RelationBook()
    for turn, (frm, to) in enumerate([(ME, OLD), (OLD, ME), (OLD, ME)], start=1):
        b.absorb({"turn": turn, "messages": {"events": [
            {"kind": "OFFER", "from": frm, "to": to, "terms": {"verb": "SELL"}, "terms_text": "SELL 5 cloth"}]}})
    line = relations.lines_for(b.snapshot(), ME)[1]
    assert "offers: you made 1 (it accepted 0, refused 0); it made 2 (you accepted 0, refused 0)" in line


def test_a_dozen_candidates_take_one_line_and_the_recent_keep_the_rest():
    """QA 2026-12-16, finding 3: in a live run of 155 turns every name brought forward was a candidate's."""
    b = relations.RelationBook()
    houses = ["Casa {}".format(i) for i in range(1, 13)]
    for i, other in enumerate(houses):
        b.absorb({"turn": 1 + i, "messages": {"events": [
            {"kind": "OFFER", "from": other, "to": ME, "terms": {"verb": "SELL"}, "terms_text": "SELL"}]}})
    tl = {"relations": b.snapshot(), "cabildo": {"next_election": 20, "candidates": houses[:8], "seats": {}}}
    got = [l.split(":")[0].strip() for l in cc.relation_lines(tl, ME)[1:]]
    assert got == ["Casa 8", "Casa 12", "Casa 11", "Casa 10"], "the candidate last dealt with, then the most recent"
    from c1600.sim import config
    assert config.BRIEFING_DEALINGS_PUBLIC == 1


def test_the_cheapest_rival_is_the_one_put_first():
    b = relations.RelationBook()
    for i, other in enumerate(["Casa Dear", "Casa Cheap"] + OTHERS):
        b.absorb({"turn": 1 + i, "messages": {"events": [
            {"kind": "OFFER", "from": other, "to": ME, "terms": {"verb": "SELL"}, "terms_text": "SELL"}]}})
    lines = cc.relation_lines({"relations": b.snapshot()}, ME, {"Casa Dear": 9.0, "Casa Cheap": 4.0})
    assert lines[1].startswith("  Casa Cheap:") and "Casa Dear" not in "\n".join(lines)


def test_with_nobody_in_play_the_tab_is_as_it_was():
    rel = _book_with_an_old_breach()
    assert cc.relation_lines({"relations": rel}, ME) == relations.lines_for(rel, ME)
    assert relations.lines_for(rel, ME, first=[]) == relations.lines_for(rel, ME)
    assert relations.lines_for(rel, ME, first=["a house never dealt with"]) == relations.lines_for(rel, ME)


# ---------------------------------------------------------------- folding

def _house(turns):
    m = hm.HouseMemory(ME)
    for t in range(1, turns + 1):
        m.observe(t, "clothing", 10.0 + t, 5, 5, 50.0, 3, 100.0 + t, 1000.0 + t, 2, None)
    return m


def _covered(lines):
    out = []
    for line in lines:
        a, b = line.split(":")[0].replace("Turns ", "").split("-")
        out.append((int(a), int(b)))
    return out


def test_a_short_run_reads_as_before():
    spans = _covered(_house(70).chapters())                                  # 60 turns older than the trend: six chapters
    assert spans == [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50), (51, 60)]
    assert _house(8).chapters() == []


def test_no_turn_falls_off_the_page_and_the_page_does_not_grow():
    for turns in (71, 80, 95, 120, 200, 300, 1000):
        spans = _covered(_house(turns).chapters())
        assert len(spans) <= hm.MAX_CHAPTERS, turns
        assert spans[0][0] == 1 and spans[-1][1] == turns - hm.TREND_ROWS, (turns, spans)
        assert all(b + 1 == a2 for (_a, b), (a2, _b2) in zip(spans, spans[1:])), (turns, spans)   # no gap, no overlap
        assert [b - a + 1 for a, b in spans[-(hm.MAX_CHAPTERS - 2):]] == [hm.CHAPTER_SIZE] * (hm.MAX_CHAPTERS - 3) + [
            (turns - hm.TREND_ROWS - 1) % hm.CHAPTER_SIZE + 1], "the newest spans are still chapters of ten"


def test_old_turns_fold_into_an_era_and_then_into_all_that_came_before():
    assert _covered(_house(120).chapters()) == [(1, 50), (51, 70), (71, 80), (81, 90), (91, 100), (101, 110)]
    assert _covered(_house(300).chapters()) == [(1, 200), (201, 250), (251, 260), (261, 270), (271, 280), (281, 290)]
    assert _covered(_house(80).chapters()) == [(1, 30), (31, 40), (41, 50), (51, 60), (61, 70)], "one fold line while the past is one era"


def test_a_span_in_which_the_house_changed_its_good_names_both():                 # QA 2026-12-16, finding 6
    m = _house(120)
    for r in m.rows[40:]:
        r["good"] = "rum"
    first, second = m.chapters()[:2]
    assert "price 11.0 (clothing) -> 60.0 (rum)" in first
    assert "price 61.0 -> 80.0" in second and "(rum)" not in second, "one good: as before"


def _spied_briefing(monkeypatch, governor):
    """One turn of the real city, briefed for a cast house or for the Governor; what relation_lines was asked."""
    from c1600.sim.engine import SimEngine
    asked = []
    real = cc.relation_lines
    monkeypatch.setattr(cc, "relation_lines", lambda tl, name, *a, **k: asked.append((name, a, k)) or real(tl, name, *a, **k))
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    brain = cc.Cerebro(provider="offline", background=False, cast=["Casa Aguirre", cc.GOVERNOR], governor_every=1)
    tl = e.run_turn()
    brain.submit(tl)
    city = cc.build_city_context(tl)
    if governor:
        brain._brief_governor(tl, city, {"name": cc.GOVERNOR, "_governor": True})
    else:
        brain._brief_cast(tl, city, [s for s in brain._select_speakers(tl, city) if s["name"] == "Casa Aguirre"]
                          or [{"name": "Casa Aguirre"}])
    return asked, brain


def test_a_cast_house_is_briefed_with_its_rivals_and_the_governor_by_recency(monkeypatch):
    """QA 2026-12-16, findings 1 and 2: the two links from the briefing to the tab."""
    asked, brain = _spied_briefing(monkeypatch, governor=False)
    name, args, kw = [a for a in asked if a[0] == "Casa Aguirre"][-1]            # the brain briefs on submit too
    rivals = args[0] if args else kw.get("rivals")
    assert rivals and rivals == brain.mem["Casa Aguirre"].rows[-1]["rivals"], "the house's rivals, name -> price, reach the tab"
    assert not kw.get("by_recency")
    asked, _ = _spied_briefing(monkeypatch, governor=True)
    calls = [a for a in asked if a[0] == cc.GOVERNOR]
    assert calls and all(kw.get("by_recency") is True for _n, _a, kw in calls)
    name, args, kw = calls[-1]
    assert kw.get("by_recency") is True


def test_the_governors_tab_is_by_recency_whoever_writes_or_stands():
    b = relations.RelationBook()
    for i in range(1, 7):
        b.absorb({"turn": i, "petitions": {"events": [{"kind": "filed", "house": "Casa {}".format(i), "text": "x"}]}})
    tl = {"relations": b.snapshot(), "cabildo": {"next_election": 9, "candidates": ["Casa 1"], "seats": {}},
          "messages": {"open": [{"from": "Casa 2", "to": relations.GOVERNOR}]}}
    got = [l.split(":")[0].strip() for l in cc.relation_lines(tl, relations.GOVERNOR, by_recency=True)[1:]]
    assert got == ["Casa 6", "Casa 5", "Casa 4", "Casa 3"]


def test_a_folded_line_counts_the_orders_of_its_whole_span():
    m = _house(120)
    for t in (3, 27, 44):
        m.record_order(t, "PRICE clothing -5", True, "done")
    m.record_order(60, "HIRE 2", True, "done")
    first, second = m.chapters()[:2]
    assert first.startswith("Turns 1-50:") and "Orders: 3 PRICE." in first
    assert second.startswith("Turns 51-70:") and "Orders: 1 HIRE." in second
    assert "price 11.0 -> 60.0" in first, "a span opens at its first turn's figure and closes at its last"


def test_the_governors_page_folds_the_same_way():
    g = hm.OfficeMemory("El Gobernador")
    for t in range(1, 131):
        g.rows.append({"turn": t, "tax": 0.1, "treasury": 1000.0 + t, "happy": 0.5, "bankrupt": 0, "idle": 0})
    spans = _covered(g.chapters())
    assert len(spans) == hm.MAX_CHAPTERS and spans[0] == (1, 50) and spans[-1] == (111, 120)
