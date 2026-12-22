# -*- coding: utf-8 -*-
"""A ruin as a mark, and the Cabildo's and the family's books (ruling A29 (3) and (4); the engine half only, under
A31 (1): the single-pass page is frozen and shows none of them; the agent loop reads them from the turn log).

Each book is one entry per house, written when the turn's log is made and stamped with the log's turn, so a deed has
one turn in every book and in the marks (as the guild's book, QA 2026-12-22, #184, finding 1)."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.sim import config                                                  # noqa: E402
from c1600.systems import cabildo, gremios, people, relations                # noqa: E402

ME, OLD, THIRD = "Casa Aguirre", "Taller Moreau", "Casa Tercera"


# ------------------------------------------------------------------ a ruin
def test_a_ruin_marks_every_pair_the_ruined_house_dealt_in_and_is_the_gravest_mark():
    b = relations.RelationBook()
    b._count(OLD, ME, "wrote", 3)
    b._count(THIRD, OLD, "wrote", 4)
    b._count(ME, THIRD, "wrote", 5)
    b.absorb({"turn": 9, "events": [{"name": "BANKRUPTCY", "house": OLD, "description": "x"}],
              "messages": {"events": [{"kind": "SAY", "from": "Casa Nueva", "to": OLD}]}})   # a pair made the same turn
    snap = b.snapshot()
    marked = {k: [(m["by"], m["what"], m["last"]) for m in p.get("marks") or []] for k, p in snap.items()}
    assert marked == {"|".join(sorted((OLD, ME))): [(OLD, "ruined", 9)], "|".join(sorted((OLD, THIRD))): [(OLD, "ruined", 9)],
                      "|".join(sorted((OLD, "Casa Nueva"))): [(OLD, "ruined", 9)], "|".join(sorted((ME, THIRD))): []}
    assert len(snap) == 4, "a ruin makes no pair of its own"
    assert relations.gravity("ruined") == 0
    b.absorb({"turn": 10, "events": [{"name": "BANKRUPTCY", "description": "an event of an older world, with no house"}]})
    assert b.snapshot() == snap


def test_a_ruin_leaves_the_page_as_it_was():
    """A31 (1): the page is frozen. A ruin is a mark only: not among the pair's last events, which order the tab and
    close its lines (QA 2026-12-22, #187, finding 1)."""
    def book(ruin):
        b = relations.RelationBook()
        for i, (a, o) in enumerate(((OLD, ME), (THIRD, ME), ("Casa Cuarta", ME), ("Casa Quinta", ME), ("Casa Sexta", ME), (OLD, THIRD))):
            b.absorb({"turn": 3 + i, "messages": {"events": [{"kind": "OFFER", "from": a, "to": o, "terms": {"verb": "SELL"},
                                                              "terms_text": "SELL 5 cloth"}]}})
        b.absorb({"turn": 20, "events": [{"name": "BANKRUPTCY", "house": OLD, "description": "x"}] if ruin else []})
        return b.snapshot()
    with_ruin, without = book(True), book(False)
    assert any(m["what"] == "ruined" for p in with_ruin.values() for m in p.get("marks") or [])
    for who in (ME, THIRD, OLD, "Casa Cuarta"):
        assert relations.lines_for(with_ruin, who) == relations.lines_for(without, who)
        assert relations.in_play({"turn": 21, "relations": with_ruin}, who) == relations.in_play({"turn": 21, "relations": without}, who)
    assert all(e["text"] != "quebró" for p in with_ruin.values() for e in p["events"])


def test_a_house_ruined_twice_is_one_mark_counted_twice():
    b = relations.RelationBook()
    b._count(OLD, ME, "wrote", 3)
    for t in (9, 20):
        b.absorb({"turn": t, "events": [{"name": "BANKRUPTCY", "house": OLD, "description": "x"}]})
    (m,) = [m for m in next(iter(b.snapshot().values()))["marks"] if m["what"] == "ruined"]
    assert (m["n"], m["first"], m["last"]) == (2, 9, 20)


def test_a_ruined_member_is_entered_in_the_guilds_book_as_ruined():
    class House:
        def __init__(self, name, bankrupt=False):
            self.name, self.bankrupt = name, bankrupt
    gb = gremios.GremioBook()
    gb.propose(ME, "clothing", 9.0, 1)
    gb.join(OLD, "clothing", 2)
    gb.join(THIRD, "clothing", 3)
    gb.snapshot(3)
    gb.sweep([House(ME), House(OLD, bankrupt=True), House(THIRD)], 7)
    assert gb.snapshot(7)["books"]["clothing"][OLD] == {"breaches": 0, "fines": 0.0, "ruined": 7}


def test_in_a_real_run_a_ruin_marks_the_ruined_houses_pairs_on_its_turn():
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(20):
        tl = e.run_turn()
    dealt = {n for p in tl["relations"].values() for n in (p["a"], p["b"])}
    house = next(a for a in e.agents if a.name in dealt and not getattr(a, "bankrupt", False))
    house.gold = float(config.BANKRUPTCY_THRESHOLD) - 1e6          # far under: a turn's takings cannot lift it back
    tl = e.run_turn()
    assert {"name": "BANKRUPTCY", "house": house.name} == {k: v for k, v in next(
        ev for ev in tl["events"] if ev.get("name") == "BANKRUPTCY").items() if k != "description"}
    mine = [p for p in tl["relations"].values() if house.name in (p["a"], p["b"])]
    assert all(e["text"] != "quebró" for p in mine for e in p["events"]), "a mark only: the page does not see it"
    assert mine and all([(m["by"], m["last"], m["n"]) for m in p["marks"] if m["what"] == "ruined"]
                        == [(house.name, tl["turn"], 1)] for p in mine)


# ------------------------------------------------------------------ the Cabildo's book
def test_the_cabildos_book_counts_what_each_house_did_and_outlives_its_seat():
    cab = cabildo.CabildoBook()
    for h in (ME, OLD, THIRD):
        cab._ev(4, "stood", house=h)
    cab._ev(4, "withdrew", house=THIRD, voided=[])
    cab._ev(5, "elected", seats={ME: "alcalde", OLD: "regidor"}, tally={}, new=[ME, OLD], out=[], voters=[])
    cab.seats = {ME: "alcalde", OLD: "regidor"}
    m = cab.move(6, OLD, "tasa", {}, "una tasa")
    m["votes"][ME] = False
    cab._ev(7, "failed", id=m["id"], by=OLD, text="una tasa", ayes=1, nays=1, votes={OLD: True, ME: False})
    cab.unseat(OLD, 8, "quiebra")
    snap = cab.snapshot(8)
    assert snap["book"] == {
        ME: {"stood": 1, "alcalde": 1, "first_seated": 8, "last_seated": 8, "nay": 1},
        OLD: {"stood": 1, "regidor": 1, "first_seated": 8, "last_seated": 8, "motions_moved": 1, "motions_failed": 1,
              "unseated": 1, "unseated_why": "quiebra"},                  # its own aye on its motion is not counted
        THIRD: {"stood": 1, "withdrew": 1}}
    cab._ev(9, "elected", seats={ME: "alcalde"}, tally={}, new=[], out=[OLD], voters=[])
    snap2 = cab.snapshot(9)
    assert snap2["book"][OLD] == snap["book"][OLD], "out of its seat, its record stays"
    assert snap2["book"][ME]["alcalde"] == 2 and snap2["book"][ME]["first_seated"] == 8 and snap2["book"][ME]["last_seated"] == 9
    assert snap["book"][ME]["alcalde"] == 1, "the earlier turn's log is a copy, not the live book"


def test_a_closed_motion_says_how_each_councillor_voted():
    cab = cabildo.CabildoBook()
    cab.seats = {ME: "alcalde", OLD: "regidor", THIRD: "regidor"}
    m = cab.move(3, ME, "tasa", {}, "una tasa")
    m["votes"].update({OLD: True, "Casa Fuera": False})            # a vote from outside the seats does not count
    cab.tally(4)
    ev = [e for e in cab.snapshot(4)["events"] if e["kind"] == "carried"]
    assert ev and ev[0]["votes"] == {ME: True, OLD: True}
    assert cab.book_of(OLD)["aye"] == 1 and "aye" not in cab.book_of(ME) and "Casa Fuera" not in cab.book


def test_a_world_saved_before_the_cabildos_book_still_runs():
    cab = cabildo.CabildoBook()
    del cab.book
    cab._ev(4, "stood", house=ME)
    assert cab.snapshot(4)["book"] == {ME: {"stood": 1}}


def test_in_a_real_run_the_cabildos_book_agrees_with_the_events():
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=7, verbose=False, scenario="default")
    want = {}
    for _ in range(30):
        tl = e.run_turn()
        for ev in tl["cabildo"]["events"]:
            if ev["kind"] == "elected":
                for h, office in ev["seats"].items():
                    want[(h, "alcalde" if office == "alcalde" else "regidor")] = want.get((h, "alcalde" if office == "alcalde" else "regidor"), 0) + 1
            elif ev["kind"] in ("moved", "carried", "failed", "vetoed", "enacted", "lapsed"):
                want[(ev["by"], "motions_" + ev["kind"])] = want.get((ev["by"], "motions_" + ev["kind"]), 0) + 1
            if ev["kind"] in ("stood", "withdrew"):
                want[(ev["house"], ev["kind"])] = want.get((ev["house"], ev["kind"]), 0) + 1
    book = tl["cabildo"]["book"]
    got = {(h, k): v for h, b in book.items() for k, v in b.items()
           if k in ("alcalde", "regidor", "stood", "withdrew") or k.startswith("motions_")}
    assert got == want and any(k[1] == "motions_moved" for k in got) and any(k[1] == "alcalde" for k in got)


# ------------------------------------------------------------------ the family's book
def test_the_familys_book_keeps_its_marriages_heads_and_probanzas_and_counts_the_rest(monkeypatch):
    monkeypatch.setattr(config, "BOOK_MAX_ENTRIES", 2)
    pb = people.PeopleBook(seed=1)
    pb._event(3, "marriage", ME, "boda", other=OLD, dowry=500.0)
    for t in (4, 5, 6):
        pb._event(t, "succession", ME, "muere don X; hereda {}".format(t))
    pb._event(4, "birth", ME, "nace")
    pb._event(4, "birth", ME, "nace")
    pb._event(5, "death", ME, "muere")
    pb._event(5, "probanza_start", OLD, "manda hacer probanza")
    snap = pb.snapshot(6)
    assert snap["books"][ME] == {"marriages": [{"turn": 6, "with": OLD, "dowry": 500.0, "side": "took"}],
                                 "successions": [{"turn": 6, "text": "muere don X; hereda 5"}, {"turn": 6, "text": "muere don X; hereda 6"}],
                                 "births": 2, "deaths": 1}
    assert snap["books"][OLD] == {"marriages": [{"turn": 6, "with": ME, "dowry": 500.0, "side": "gave"}],
                                  "probanzas": [{"turn": 6, "kind": "probanza_start", "text": "manda hacer probanza"}]}
    pb._event(7, "birth", ME, "nace")
    assert pb.snapshot(7)["books"][ME]["births"] == 3 and snap["books"][ME]["births"] == 2, "the earlier log is a copy"
    snap["books"][ME]["marriages"][0]["dowry"] = 0.0
    assert pb.book_of(ME)["marriages"][0]["dowry"] == 500.0, "and so are its rows"


def test_a_world_saved_before_the_familys_book_still_runs():
    pb = people.PeopleBook(seed=1)
    del pb.book
    pb._event(3, "birth", ME, "nace")
    assert pb.snapshot(3)["books"] == {ME: {"births": 1}}


def test_in_a_real_run_the_familys_book_agrees_with_the_events():
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    marriages, births = {}, {}
    for _ in range(30):
        tl = e.run_turn()
        for ev in tl["people"]["events"]:
            if ev["kind"] == "marriage":
                for h, other, side in ((ev["house"], ev["other"], "took"), (ev["other"], ev["house"], "gave")):
                    marriages.setdefault(h, []).append({"turn": tl["turn"], "with": other, "dowry": ev["dowry"], "side": side})
            elif ev["kind"] == "birth":
                births[ev["house"]] = births.get(ev["house"], 0) + 1
    books, keep = tl["people"]["books"], int(config.BOOK_MAX_ENTRIES)
    assert marriages and {h: b["marriages"] for h, b in books.items() if "marriages" in b} == {h: m[-keep:] for h, m in marriages.items()}
    assert {h: b["births"] for h, b in books.items() if "births" in b} == births
