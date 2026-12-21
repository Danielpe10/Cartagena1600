"""The briefing budget's review of 2026-12-21 (ruling A30): what each trim keeps, so a later change cannot undo one
without a test saying so. What was taken out is in the pull request and tools/agent_briefings.py measures it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.brain import cerebro_cartagena as c
from c1600.sim import config
from c1600.systems import cabildo, politics


def test_the_world_text_no_longer_says_a_house_cannot_build_or_borrow():
    # False since REBUILD, FOUND, BID and LOAN (definitions note 2026-12-04); the orders list says what a house can do.
    assert "cannot yet build" not in c.WORLD_KNOWLEDGE and "WHAT A HOUSE CAN ACTUALLY DO" not in c.WORLD_KNOWLEDGE


def test_a_motion_shows_its_votes_counted_and_the_houses_own():
    houses = ["Casa {}".format(i) for i in range(20)]
    cab = {"motions": [{"id": 7, "by": houses[0], "text": "proponer a Casa 1 para licencia de comercio", "status": "open",
                        "votes": {h: i % 3 != 0 for i, h in enumerate(houses)}}]}
    line = next(x for x in cabildo.lines_for(cab, houses[3], 10) if "Motion #7" in x)
    assert "aye 13, nay 7; you voted nay." in line
    assert houses[5] not in line                                   # no voter's name: counted, not listed
    line = next(x for x in cabildo.lines_for(cab, "Casa sin voto", 10) if "Motion #7" in x)
    assert line.endswith("aye 13, nay 7.")


def test_the_candidates_shown_are_the_likeliest_and_the_rest_are_counted():
    cands = ["Casa {}".format(i) for i in range(10)]
    laurels = {h: {"honra": float(i)} for i, h in enumerate(cands)}
    line = next(x for x in cabildo.lines_for({"candidates": cands, "next_election": 12}, "Otra", 10, laurels)
                if "Election turn" in x)
    shown = line.split("standing: ")[1]
    assert shown.startswith("Casa 9 (Honra 9), Casa 8 (Honra 8)")
    assert "and {} more".format(len(cands) - config.BRIEFING_MAX_NAMES) in shown and "Casa 0 " not in shown


def test_a_debts_rate_is_explained_once_in_the_heading():
    pol = {"loans": [{"id": 9000 + i, "lender": "Casa A", "borrower": "Casa B", "balance": 100.0 + i, "rate": 0.05,
                      "due": 3, "kind": "loan"} for i in range(3)]}
    L = politics.lines_for(pol, "Casa B", 10)
    assert "interest is a share a turn of the principal still owed" in L[0]
    assert all("5% a turn; OVERDUE since turn 3)." in x for x in L[1:4])
    assert sum("principal" in x for x in L) == 1


def test_the_guilds_lists_name_three_and_count_the_rest():
    members = ["Casa {}".format(i) for i in range(9)]
    tl = {"gremios": {"gremios": {"cloth": {"good": "cloth", "floor": 9.5, "members": members, "since": 3,
                                             "breaches": {h: 1 for h in members}, "fines": {h: 5.0 for h in members},
                                             "motion": {"by": members[0], "floor": 11.0, "agreed": members}}}}}
    L = c.gremio_lines(tl, members[0], "cloth", members[1:])
    text = "\n".join(L)
    assert "Members: Casa 0, Casa 1, Casa 2 and 6 more." in text
    assert "Agreed so far: Casa 0, Casa 1, Casa 2 and 6 more." in text
    assert text.count("(fined 5 PoE)") == 3 and "and 6 more." in next(x for x in L if "Breaches" in x)


def test_an_offer_that_wakes_a_house_is_named_by_its_number():
    tl = {"messages": {"events": [{"kind": "OFFER", "to": "Casa B", "from": "Casa A", "id": 41,
                                    "terms_text": "SELL cloth 5 a 9.5 la pieza"}]}}
    assert c.inbox_news(tl, "Casa B") == ["Casa A sends you an offer (#41)"]
