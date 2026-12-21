"""The Cabildo as the brain meets it: what a cast house is told, which votes cost a call (moved from
tests/core/test_cabildo.py: these ask the brain)."""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.systems import cabildo
from c1600.sim.engine import SimEngine
A, B, C = "Casa Aguirre", "Compañía de Algodón", "Taller Moreau"


def _fresh(aa, tmp_path, cast=()):
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set(cast)
    return SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")


def test_candidates_declare_before_the_vote_and_a_cast_house_is_told_and_may_vote(tmp_path):
    from c1600.orders import agent_actions as aa
    from c1600.brain import cerebro_cartagena as brain
    try:
        e = _fresh(aa, tmp_path, cast=[A])
        canvass = cabildo._cfg("CABILDO_CANVASS_TURNS")
        first = cabildo._cfg("CABILDO_FIRST_ELECTION")
        logs = [e.run_turn() for _ in range(first - 1)]
        before, opened = logs[first - canvass - 2], logs[first - canvass - 1]
        assert not before["cabildo"]["candidates"] and "VOTE" not in brain.politics_news(before, A).__str__()
        cands = opened["cabildo"]["candidates"]
        assert len(cands) > len(cabildo.OFFICES)                      # more names than seats: a contest
        assert any("candidates have declared" in w for w in brain.politics_news(opened, A))
        assert any("Se presentan a la elección del Cabildo" in c for c in opened["chronicle"])
        assert "VOTE" in aa.orders_open(e, A)["verbs"] and "the election is turn {}".format(first) in " ".join(brain.politics_news(opened, A))
        assert aa.apply(e, A, "VOTE " + cands[0], e.turn)[0]
        assert not brain.politics_news(logs[-1], A) or "declared" not in " ".join(brain.politics_news(logs[-1], A))   # asked once
        tl = e.run_turn()
        won = next(x for x in tl["cabildo"]["events"] if x["kind"] == "elected")
        assert won["tally"][cands[0]] >= 1 and A not in won["seats"]
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_an_election_or_a_gift_alone_buys_no_decision_and_a_vote_stands(tmp_path):
    """Run review of 2026-12-08, section 6, item 2: 90 of 498 model decisions were asked for by an election or a
    gift and nothing else. The news rides with the next decision; on the eve the last vote stands if its man does."""
    from c1600.orders import agent_actions as aa
    from c1600.brain import cerebro_cartagena as brain
    from c1600.brain.house_memory import HouseMemory
    try:
        e = _fresh(aa, tmp_path, cast=[A])
        b = brain.Cerebro(provider="offline", background=False, cast=[A], governor_every=0)
        aa.wire(b, e, brain.GOOD_ES)
        canvass, first, term = (cabildo._cfg(k) for k in ("CABILDO_CANVASS_TURNS", "CABILDO_FIRST_ELECTION", "CABILDO_TERM"))
        logs = [e.run_turn() for _ in range(first - canvass)]
        opened = logs[-1]
        m = HouseMemory(A)
        m.record_order(1, "HOLD", True, "")
        sp = lambda tl: {"name": A, "_gremio_news": brain.politics_news(tl, A)}
        assert any(w.startswith(brain.ELECTION_NEWS) for w in sp(opened)["_gremio_news"])
        note = brain.election_notice(opened, A)
        assert note and note["election"] == first and not note["eve"]

        # the names are out. A house whose man does not stand is asked now, with a turn to spare, as one that never voted.
        voted = HouseMemory(A)
        voted.record_order(1, "VOTE Nadie de Aquí", True, "vota")
        assert len(b._news_that_wakes(sp(opened), voted, opened, [])) == 1
        b._election_told.clear()
        assert [w[:len(brain.ELECTION_NEWS)] for w in b._news_that_wakes(sp(opened), m, opened, [])] == [brain.ELECTION_NEWS]
        eve = e.run_turn()
        assert brain.election_notice(eve, A)["eve"]
        assert b._news_that_wakes(sp(eve), m, eve, []) == []                       # told: not asked again on the eve
        # woken for another reason: the election rides with it, once
        b._election_told.clear()
        told = b._news_that_wakes(sp(eve), m, eve, ["sales fell to 0 from about 3"])
        assert told[0].startswith("sales fell") and told[-1].startswith(brain.ELECTION_NEWS)
        assert b._news_that_wakes(sp(eve), m, eve, ["sales fell to 0 from about 3"]) == ["sales fell to 0 from about 3"]
        # its man does not stand and it was not asked before: asked on the eve. Told of one early name before the canvass opened is not told.
        b._election_told.clear()
        assert len(b._news_that_wakes(sp(eve), voted, eve, [])) == 1
        b._election_told[A] = {"election": first, "turn": first - canvass - 1, "candidates": [B]}
        assert len(b._news_that_wakes(sp(eve), m, eve, [])) == 1
        assert A not in e.cabildo.ballots and b.stats.get("votes_standing", 0) == 0

        # next election: the vote it gave last time stands, cast through the gates with no call
        while e.turn < first + term - 1:
            eve2 = e.run_turn()
        note = brain.election_notice(eve2, A)
        assert note and note["eve"] and note["election"] == first + term
        man = note["candidates"][0]
        m.record_order(first - 1, "VOTE " + man, True, "vota")
        calls = b.stats["calls"]
        b._election_told.clear()
        assert b._news_that_wakes(sp(eve2), m, eve2, []) == []
        assert e.cabildo.ballots.get(A) == man and b.stats["votes_standing"] == 1 and b.stats["calls"] == calls
        assert m.orders[-1]["action"] == "VOTE " + man and m.orders[-1]["applied"] and "mantenido" in m.orders[-1]["result"]
        # the vote the brain kept is on the page and is not the house's last order: the check-in still counts from its own
        assert m.orders[-1]["standing"] and m._own_last()["turn"] == first - 1
        assert any("turns since your last order" in w for w in m.wake_reasons(e.turn, term))

        # his man does not stand this time: the house is asked
        e.cabildo.ballots.pop(A)
        assert b._news_that_wakes(sp(eve2), m, eve2, []) == []            # the standing vote is cast once an election
        assert A not in e.cabildo.ballots and b.stats["votes_standing"] == 1
        b._election_told.clear()
        b._election_stood.clear()
        m.record_order(e.turn, "VOTE Nadie de Aquí", True, "vota")
        assert len(b._news_that_wakes(sp(eve2), m, eve2, [])) == 1

        # the Governor's gift rides to his next decision and is told once
        gov = HouseMemory(brain.GOVERNOR)
        gov.record_order(1, "HOLD", True, "")
        gift = {"turn": 9, "cabildo": {}, "politics": {"events": [{"kind": "gift", "frm": A, "to": brain.GOVERNOR, "amount": 30.0}]}}
        gsp = {"name": brain.GOVERNOR, "_gremio_news": brain.politics_news(gift, brain.GOVERNOR)}
        assert gsp["_gremio_news"] == [brain.GIFT_NEWS]
        assert b._news_that_wakes(gsp, gov, gift, []) == []
        quiet = {"turn": 10, "cabildo": {}, "politics": {}}
        assert b._news_that_wakes({"name": brain.GOVERNOR}, gov, quiet, ["the treasury fell 90 PoE in one turn"]) == [
            "the treasury fell 90 PoE in one turn", brain.GIFT_NEWS]
        assert b._news_that_wakes({"name": brain.GOVERNOR}, gov, quiet, ["x"]) == ["x"]
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_through_the_brain_two_elections_cost_one_call_and_both_votes_count(tmp_path, monkeypatch):
    """The same, through Cerebro.submit with a scripted model (QA 2026-12-13, finding 3): a house that votes at
    one election is asked nothing at the next, and its vote is in the urn both times."""
    import json
    from c1600.orders import agent_actions as aa
    from c1600.brain import cerebro_cartagena as brain
    asked = []

    def model(prompt, m, schema=None):
        why = re.search(r"You are being asked now because: (.*)", prompt)
        asked.append(why.group(1) if why else "")
        stands = re.search(r"standing: ([^.;]+)", prompt)
        man = stands.group(1).split(",")[0].split(" (")[0].strip() if stands else None
        orders = [{"verb": "VOTE", "house": pick[0]}] if (pick or man) and brain.ELECTION_NEWS in asked[-1] else []
        return json.dumps({"plan": "x", "avoid": "x", "orders": orders, "messages": [], "expect": None,
                           "mood": "calculador", "say": "Voto."})
    try:
        monkeypatch.setitem(brain.PROVIDER_CALLS, "cap", model)
        monkeypatch.setenv("CEREBRO_ACTIONS", "1")
        from c1600.brain.house_memory import HouseMemory
        # the books give the house no other reason to be asked: what is left is the election alone
        monkeypatch.setattr(HouseMemory, "wake_reasons", lambda self, turn, every=3: [] if self._own_last() else ["you have given no order yet"])
        e = _fresh(aa, tmp_path, cast=[A])
        b = brain.Cerebro(provider="cap", background=False, cast=[A], governor_every=0)
        b.decide_every, b.reflect_every, b.actions_enabled = 99, 0, True
        aa.wire(b, e, brain.GOOD_ES)
        first, term = cabildo._cfg("CABILDO_FIRST_ELECTION"), cabildo._cfg("CABILDO_TERM")
        pick, urn = [], {}
        while e.turn < first + term:
            tl = e.run_turn()
            for ev in tl["cabildo"]["events"]:
                if ev["kind"] == "elected":
                    urn[tl["turn"]] = dict(ev["tally"])
            if tl["cabildo"]["candidates"] and not pick:
                # a rule house that stands now; the richest stand again a year on
                pick.append(sorted(c for c in tl["cabildo"]["candidates"] if c != A)[0])
            before = dict(e.cabildo.ballots)
            b.submit(tl)
            if e.turn == first - 1 or e.turn == first + term - 1:
                assert e.cabildo.ballots.get(A) == pick[0], (e.turn, before, asked)      # in the urn on each eve
        assert pick[0] in urn[first] and pick[0] in urn[first + term]
        alone = [w for w in asked if w.startswith(brain.ELECTION_NEWS)]
        assert len(alone) <= 1, asked                       # asked for the first election at most; never for the second
        assert b.stats["votes_standing"] == 1
        assert sum(1 for o in b.mem[A].orders if o.get("standing")) == 1
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_a_cap_carried_again_at_the_same_price_asks_the_governor_for_no_decision():
    from c1600.brain import cerebro_cartagena as brain
    m = {"id": 3, "kind": "TASA", "status": "passed", "args": {"good": "bread", "amount": 18.2}}
    tl = lambda tasas, mo: {"turn": 9, "politics": {}, "cabildo": {"motions": [mo], "tasas": tasas}}
    woke = lambda t: any("carried a motion" in w for w in brain.politics_news(t, brain.GOVERNOR))
    assert woke(tl({}, m))                                                    # a new cap: his to veto or let stand
    assert not woke(tl({"bread": {"cap": 18.2, "until": 11}}, m))             # the same cap again
    assert woke(tl({"bread": {"cap": 18.2, "until": 11}}, dict(m, args={"good": "bread", "amount": 49.0})))
    assert woke(tl({"bread": {"cap": 18.2, "until": 11}}, dict(m, kind="BREAK")))
