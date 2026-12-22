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


def test_the_vote_form_names_every_candidate():
    # Kept in full (QA 2026-12-21, F2): a house votes on its ties to a candidate, and the Cabildo line names six.
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    me, *others = sorted(a.name for a in e.agents)
    e.cabildo.candidates = others[:12]
    assert len(e.cabildo.candidates) > config.BRIEFING_MAX_NAMES
    vote = next(x for x in aa.orders_open(e, me)["help"] if '"verb":"VOTE"' in x)
    assert "candidates: " + ", ".join(others[:12]) in vote


def test_the_answer_form_carries_the_offers_terms():
    # The letters are the turn's snapshot; an offer posted since (a house earlier in the round, the player) is only
    # in the live book, so its form must carry the terms (QA 2026-12-21, F1).
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    a, b = sorted(x.name for x in e.agents)[:2]
    m = e.messages.post(e.turn, "OFFER", a, b, {"verb": "LOAN", "amount": 50, "rate": 5, "turns": 6})
    form = next(x for x in aa.messages_open(e, b)["help"] if '"ref":{}}}'.format(m["id"]) in x)
    assert form.endswith("answers #{} from {}: {}".format(m["id"], a, m["terms_text"])) and m["terms_text"]


def test_the_guild_cap_lives_in_config():
    assert config.BRIEFING_MAX_GREMIO_NAMES == 3 and not hasattr(c, "_GREMIO_NAMES")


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


def test_an_offer_that_wakes_a_house_is_named_by_its_number_where_the_letters_carry_it():
    offer = {"kind": "OFFER", "to": "Casa B", "from": "Casa A", "id": 41, "terms_text": "SELL cloth 5 a 9.5 la pieza"}
    tl = {"messages": {"events": [offer], "open": [dict(offer)]}}
    assert c.inbox_news(tl, "Casa B") == ["Casa A sends you an offer (#41)"]
    # Past the letters' cap (only the newest are shown), the wake line keeps its terms (QA 2026-12-21, round 2, F1).
    newer = [dict(offer, id=50 + i) for i in range(config.BRIEFING_MAX_OPEN_OFFERS)]
    tl = {"messages": {"events": [offer], "open": [dict(offer)] + newer}}
    assert c.inbox_news(tl, "Casa B") == ["Casa A sends you an offer (#41): SELL cloth 5 a 9.5 la pieza"]
