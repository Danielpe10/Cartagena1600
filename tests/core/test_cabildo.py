"""The Cabildo: elections, motions, the Governor's veto, tasas, loss of seats (cabildo.py; POLITICS_DESIGN.md, P3)."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.systems import cabildo
from c1600.sim.engine import SimEngine

A, B, C = "Casa Aguirre", "Compañía de Algodón", "Taller Moreau"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    e.cabildo.candidates = [h for h in e.cabildo.candidates if h not in (A, B, C)]   # the three the tests play have not declared
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def _seat(e, aa, houses):
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate(houses)}
    aa.PERSISTENT_HOUSES = set(houses)            # they vote only when told to


def test_an_election_one_vote_per_house_the_most_voted_are_alcaldes(world):
    e, aa = world
    assert e.cabildo.next_election(e.turn) == 5
    aa.PERSISTENT_HOUSES = {A, B, C}
    assert aa.apply(e, A, "STAND", e.turn)[0] and aa.apply(e, A, "STAND", e.turn)[0] is False      # once
    assert aa.apply(e, B, "VOTE " + C, e.turn)[0] is False                                            # C does not stand
    assert aa.apply(e, B, "VOTE " + A, e.turn)[0] and aa.apply(e, C, "VOTE " + A, e.turn)[0]
    assert aa.apply(e, B, "VOTE " + A, e.turn)[0] is False                                            # one vote
    for h in sorted(a.name for a in e.agents if a.name not in (A, B, C))[:4]:                         # four more for A: beyond any tie
        e.cabildo.vote(h, A)
        aa.PERSISTENT_HOUSES.add(h)
    logs = [e.run_turn() for _ in range(2)]                                                             # turn 5: election
    assert e.cabildo.seats.get(A) == "alcalde" and len(e.cabildo.seats) == len(cabildo.OFFICES)
    tally = next(x for tl in logs for x in tl["cabildo"]["events"] if x["kind"] == "elected")["tally"]
    assert tally[A] >= 6 and sum(tally.values()) <= len([a for a in e.agents if not a.bankrupt])
    assert any("Elecciones del Cabildo" in c for tl in logs for c in tl["chronicle"])
    assert all(abs(tl["flows"]["unexplained"]) < 1.0 for tl in logs)


def test_only_a_councillor_moves_and_the_gates_hold(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    good = "cloth"
    lo, hi = aa._price_bounds(good)
    assert aa.apply_order(e, "Minas del Chocó", {"verb": "TASA", "good": good, "amount": lo + 1}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, A, {"verb": "TASA", "good": good, "amount": hi * 2}, e.turn)["gate"] == "rate"
    assert aa.apply_order(e, A, {"verb": "TASA", "good": good, "amount": lo + 1}, e.turn)["applied"]
    assert aa.apply_order(e, A, {"verb": "BREAK", "good": good}, e.turn)["gate"] in ("rate", "standing")
    m = e.cabildo.open_motions()[0]
    assert m["votes"] == {A: True}
    assert aa.apply_order(e, "Minas del Chocó", {"verb": "AYE", "n": m["id"]}, e.turn)["gate"] == "standing"
    assert aa.parse_action("TASA cloth 9") == {"verb": "TASA", "good": "cloth", "amount": 9.0}


def test_a_carried_tasa_waits_for_the_governor_then_caps_the_plaza(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    good = "cloth"
    lo, _hi = aa._price_bounds(good)
    cap = round(lo * 1.05, 2)
    aa.apply(e, A, "TASA {} {}".format(good, cap), e.turn)
    mid = e.cabildo.open_motions()[0]["id"]
    aa.apply(e, B, "AYE {}".format(mid), e.turn)
    e.cabildo.tally(e.turn)
    assert e.cabildo.motions[mid]["status"] == "passed" and not e.cabildo.tasas
    assert "VETO" in aa.orders_open(e, aa.GOVERNOR)["verbs"]
    e.run_turn()                                                         # next turn: in force
    assert e.cabildo.motions[mid]["status"] == "enacted" and e.cabildo.tasas[good] == cap
    tl = e.run_turn()
    sold = [t for t in tl["trades"] if t["resource"] == good]
    assert sold and all(t["price"] <= cap + 1e-6 for t in sold)
    assert abs(tl["flows"]["unexplained"]) < 1.0


def test_the_governor_may_veto_and_a_rule_governor_shields_his_favourites(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    lo, _hi = aa._price_bounds("cloth")
    aa.apply(e, A, "TASA cloth {}".format(lo + 1), e.turn)
    mid = e.cabildo.open_motions()[0]["id"]
    aa.apply(e, B, "AYE {}".format(mid), e.turn)
    e.cabildo.tally(e.turn)
    assert aa.apply(e, aa.GOVERNOR, "VETO {}".format(mid), e.turn)[0]
    assert e.cabildo.motions[mid]["status"] == "vetoed"
    assert aa.apply(e, A, "VETO {}".format(mid), e.turn)[0] is False                   # only the Governor
    maker = aa._makers(e, "cloth")[0]
    maker.gold = 5000.0
    aa.apply_order(e, maker.name, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 100}, e.turn)
    aa.apply(e, A, "TASA cloth {}".format(lo + 1), e.turn + 1)
    m2 = e.cabildo.open_motions()[0]
    aa.apply(e, B, "AYE {}".format(m2["id"]), e.turn + 1)
    e.cabildo.tally(e.turn + 1)
    aa.cabildo_step(e, e.turn + 2)
    assert m2["status"] == "vetoed" and "cloth" not in e.cabildo.tasas


def test_breaking_a_guild_and_nominating_a_house_for_a_licence(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    makers = [m.name for m in aa._makers(e, "cloth")][:2]
    e.gremios.propose(makers[0], "cloth", 10.0, e.turn)
    e.gremios.join(makers[1], "cloth", e.turn)
    assert "cloth" in e.gremios.gremios
    target = next(a for a in e.agents if not a.bankrupt and isinstance(getattr(a, "licenses", None), set)
                  and "trade" not in a.licenses and a.name not in (A, B, C))
    assert aa.apply(e, A, "BREAK cloth", e.turn)[0]
    assert aa.apply(e, B, "NOMINATE " + target.name, e.turn)[0]
    for m in e.cabildo.open_motions():
        for h in (A, B, C):
            if h not in m["votes"]:
                aa.apply(e, h, "AYE {}".format(m["id"]), e.turn)
    e.cabildo.tally(e.turn)
    aa.cabildo_step(e, e.turn + 1)
    assert "cloth" not in e.gremios.gremios and "trade" in target.licenses


def test_a_councillor_loses_the_seat_when_fined_or_broken(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    assert aa.apply_order(e, aa.GOVERNOR, {"verb": "FINE", "house": A, "amount": 10}, e.turn)["applied"]
    aa._find_agent(e, B).bankrupt = True
    tl = e.run_turn()
    assert A not in e.cabildo.seats and B not in e.cabildo.seats and C in e.cabildo.seats
    assert any("pierde su asiento" in c for c in tl["chronicle"])


def test_a_dry_run_leaves_no_trace(world):
    e, aa = world
    _seat(e, aa, [A, B, C])
    lo, _hi = aa._price_bounds("cloth")
    res = aa.preview(e, A, [{"verb": "STAND"}, {"verb": "TASA", "good": "cloth", "amount": lo + 1}], e.turn)
    assert all(r["applied"] for r in res)
    assert A not in e.cabildo.candidates and not e.cabildo.motions and e.market.tasas is e.cabildo.tasas


def test_the_prompt_offers_the_council_to_those_who_may_use_it(world):
    e, aa = world
    assert "STAND" in aa.orders_open(e, A)["verbs"] and "TASA" not in aa.orders_open(e, A)["verbs"]
    _seat(e, aa, [A, B, C])
    assert {"TASA", "NOMINATE"} <= set(aa.orders_open(e, A)["verbs"])
    aa.apply(e, A, "STAND", e.turn)
    assert "VOTE" in aa.orders_open(e, B)["verbs"]
    tab = "\n".join(cabildo.lines_for(e.cabildo.snapshot(e.turn), A, e.turn))
    assert "You hold a seat" in tab and A in tab and "You may STAND" not in tab


# ---- candidates ahead of the vote, votes by record and trade, motions across an election (2026-12-08) ----

CAST = ["Cañaveral de Ríos", "Taller Moreau", "Casa Aguirre", "Obraje de Getsemaní", "Panadería La Hogaza",
        "Compañía de Algodón", "Aserradero del Río"]          # the live cast of 2026-12-07 and 12-08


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


def test_every_seat_is_filled_with_the_live_cast_silent_and_no_house_sweeps_the_vote(tmp_path):
    """Live run 2026-12-08: the council shrank from 8 seats to 6 and one house took 28-31 of the votes each year."""
    from c1600.orders import agent_actions as aa
    try:
        e = _fresh(aa, tmp_path, cast=CAST)
        results = []
        for _ in range(13):                                              # elections on turns 5, 9 and 13
            results += [x for x in e.run_turn()["cabildo"]["events"] if x["kind"] == "elected"]
        assert len(results) == 3
        for r in results:
            assert len(r["seats"]) == len(cabildo.OFFICES)
            assert not set(r["seats"]) & set(CAST)                       # a cast house that gave no order holds no seat
        for r in results[1:]:                                            # at the first, one house alone may have a name yet
            votes = sum(r["tally"].values())
            assert max(r["tally"].values()) * 2 < votes                  # nobody holds half the votes cast
            assert sum(1 for v in r["tally"].values() if v >= 3) >= 3    # a contest: several candidates with a following
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_a_rule_house_with_no_leaning_does_not_vote_and_a_gift_or_a_shared_trade_wins_one(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {A}
    voter = next(a for a in e.agents if not a.bankrupt and aa._npc_buildings(a) and a.name != A
                 and aa._interest(e, a.name, A) == 0 and aa._score(e, a.name, A, e.turn) == 0)
    def voters(turn):
        e.cabildo.candidates, e.cabildo.events = [A], []
        aa.cabildo_step(e, turn)
        return {x["voter"] for x in e.cabildo.events if x["kind"] == "ballot"}
    assert voter.name not in voters(5)                                   # no record, no shared trade: no vote
    aa._find_agent(e, A).gold = 5000.0
    assert aa.apply_order(e, A, {"verb": "GIFT", "house": voter.name, "amount": 60}, 6)["applied"]
    assert voter.name in voters(9)                                       # the gift is on the record, and the record votes
    rival = aa._makers(e, "clothing")
    assert aa._interest(e, rival[0].name, rival[1].name) > 0             # two makers of one good defend its price together
    weaver = next(a for a in e.agents if aa._makes(a, "cloth") and not aa._makes(a, "clothing"))
    tailor = next(a for a in e.agents if aa._uses(a, "cloth") and not aa._makes(a, "cloth"))
    assert aa._interest(e, weaver.name, tailor.name) < 0                 # the buyer would cap what the seller makes


def test_a_motion_outlives_an_election_when_its_mover_keeps_the_seat_and_its_fall_is_told(world):
    """Live run 2026-12-08: five of seven motions were moved on the eve of an election and vanished without a line."""
    e, aa = world
    from c1600.sim import chronicle
    _seat(e, aa, [A, B, C])
    lo, _hi = aa._price_bounds("cloth")
    assert aa.apply(e, A, "TASA cloth {}".format(lo + 1), 4)[0] and aa.apply(e, B, "NOMINATE Minas del Chocó", 4)[0]
    kept, fell = sorted(e.cabildo.motions)
    e.cabildo.candidates = [A, C]
    e.cabildo.ballots = {A: A, C: C}
    e.cabildo.events = []
    e.cabildo.elect(5, aa._alive_names(e), {})
    assert e.cabildo.motions[kept]["status"] == "open" and e.cabildo.motions[fell]["status"] == "lapsed"
    lapsed = [x for x in e.cabildo.events if x["kind"] == "lapsed"]
    assert [x["by"] for x in lapsed] == [B]
    assert any("decae la moción de " + B in line for line in cabildo.chronicle_lines(lapsed))
    assert aa.apply(e, C, "AYE {}".format(kept), 5)[0]                   # the new council votes on it
    assert [m["id"] for m in e.cabildo.tally(5)] == [kept]


def test_a_cap_on_a_dear_staple_carries_with_councillors_who_have_no_stake(world):
    e, aa = world
    good = "fresh_fish"
    base = aa.BASE_PRICES[good]
    neutral = [a.name for a in e.agents if not a.bankrupt and aa._npc_buildings(a) and not aa._makes(a, good) and not aa._uses(a, good)][:3]
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate(neutral)}
    aa.PERSISTENT_HOUSES = set()
    m = e.cabildo.move(e.turn, neutral[0], "TASA", {"good": good, "amount": round(base * 1.1, 2)}, "tasa")
    price = aa._market_price(e, good)
    assert aa._rule_aye(e, neutral[1], m, e.turn) is (price > base * cabildo._cfg("CABILDO_RULE_TASA_TRIGGER"))
    real = aa._market_price
    try:
        aa._market_price = lambda sim, g: base * 2.0                    # the plaza sells it at twice its usual price
        assert aa._rule_aye(e, neutral[1], m, e.turn)
        m["args"]["amount"] = round(base * 0.8, 2)                       # a cap under the usual price is not the abasto
        assert not aa._rule_aye(e, neutral[1], m, e.turn)
        m["args"] = {"good": "fine_linen", "amount": aa.BASE_PRICES.get("fine_linen", 1.0) * 1.1}
        assert not aa._rule_aye(e, neutral[1], m, e.turn)               # not on the poor's table
    finally:
        aa._market_price = real


# ---- Honra weighs in votes and on motions; the city's petition to the Governor (2026-12-08) ----

def test_honra_wins_votes_and_ayes_and_dishonour_loses_them(world, monkeypatch):
    e, aa = world
    monkeypatch.setitem(cabildo.DEFAULTS, "CABILDO_RULE_STAND_TOP", 0)      # two candidates only: no rule house declares
    aa.PERSISTENT_HOUSES = {A, B}
    e.cabildo.candidates = [A, B]
    plain = [a.name for a in e.agents if aa._rule_house(e, a.name) and aa._npc_buildings(a)
             and all(aa._score(e, a.name, c, e.turn) + aa._interest(e, a.name, c) == 0 for c in (A, B))]
    assert len(plain) >= 5

    def votes(turn):
        e.cabildo.candidates, e.cabildo.events = [A, B], []
        aa.cabildo_step(e, turn)
        got = {c: 0 for c in (A, B)}
        for x in e.cabildo.events:
            if x["kind"] == "ballot" and x["voter"] in plain:
                got[x["candidate"]] += 1
        return got
    e.laurels.deeds[A].clear()
    e.laurels.deeds[B].clear()
    assert votes(5) == {A: 0, B: 0}                                      # no name, no tie: nobody's vote
    e.laurels.deeds[A]["marriage"] = 1                                    # Honra 20
    assert aa._honra(e, A) == 2.0 and votes(9) == {A: len(plain), B: 0}  # the one honoured house has them all
    e.laurels.deeds[B]["marriage"] = 1
    both = votes(13)
    assert both[A] >= 1 and both[B] >= 1 and both[A] + both[B] == len(plain)      # two names: the votes divide
    e.laurels.deeds[B].clear()
    e.laurels.deeds[B]["broke_floor"] = 3                                 # Honra -30
    assert aa._honra(e, B) == -cabildo._cfg("CABILDO_RULE_HONRA_MAX")
    kin = plain[0]
    e.relations._pair(kin, B, e.turn)["kin"] = True                        # +5 for kin, -3 for the dishonour: still his man
    assert aa._score(e, kin, B, e.turn) + min(0.0, aa._honra(e, B)) > 0
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate([A, B, plain[1], plain[2]])}
    m = e.cabildo.move(e.turn, A, "NOMINATE", {"house": "Minas del Chocó"}, "x")
    m2 = e.cabildo.move(e.turn, B, "NOMINATE", {"house": "Minas del Chocó"}, "y")
    assert aa._rule_aye(e, plain[1], m, e.turn) and not aa._rule_aye(e, plain[1], m2, e.turn)      # the mover's name carries it, or sinks it
    tab = " ".join(cabildo.lines_for({"candidates": [A, B], "seats": {}, "motions": [dict(m, votes={})]}, kin, e.turn,
                                     {A: {"honra": 20.0}, B: {"honra": -30.0}}))
    assert "{} (Honra 20)".format(A) in tab and "{} (Honra -30)".format(B) in tab


def test_the_city_asks_the_governor_through_its_cabildo_and_a_rule_governor_grants_it_for_a_term(world):
    e, aa = world
    from c1600.sim import config
    _seat(e, aa, [A, B, C])
    rate = float(e.governor.tax_rate)
    want = round((rate - config.GOV_ORDER_TAX_STEP) * 100, 4)
    assert "RESOLVE" in aa.orders_open(e, A)["verbs"] and "RESOLVE" not in aa.orders_open(e, "Minas del Chocó")["verbs"]
    assert aa.apply_order(e, "Minas del Chocó", {"verb": "RESOLVE", "petition": {"verb": "TAX", "rate": want}}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, A, {"verb": "RESOLVE", "petition": {"verb": "TAX", "rate": rate * 100}}, e.turn)["gate"] == "rate"    # already so
    r = aa.apply_order(e, A, {"verb": "RESOLVE", "petition": {"verb": "TAX", "rate": want}}, e.turn)
    assert r["applied"] and aa.parse_action("RESOLVE TAX {:g}%".format(want))["ask"]["verb"] == "TAX"
    assert aa.apply_order(e, B, {"verb": "RESOLVE", "petition": {"verb": "TAX", "rate": want - 1}}, e.turn)["gate"] == "rate"      # one at a time
    mid = e.cabildo.open_motions()[0]["id"]
    rule = [a.name for a in e.agents if aa._rule_house(e, a.name) and aa._npc_buildings(a)]
    courtiers = [h for h in rule if aa._want(e, h)[0] == "favor"]
    assert all(aa._rule_aye(e, h, e.cabildo.motions[mid], e.turn) for h in rule if h not in courtiers)   # every house pays the alcabala
    assert not any(aa._rule_aye(e, h, e.cabildo.motions[mid], e.turn) for h in courtiers)                 # but not against the Governor's purse
    assert aa.apply(e, B, "AYE {}".format(mid), e.turn)[0]
    e.cabildo.tally(e.turn)
    assert e.cabildo.motions[mid]["status"] == "passed" and "VETO" in aa.orders_open(e, aa.GOVERNOR)["verbs"]
    e.governor.treasury = 50000.0                                                       # a chest that can bear it
    t0 = e.turn
    logs = [e.run_turn()]                                                               # in force: filed, heard first, granted
    assert e.cabildo.motions[mid]["status"] == "enacted"
    told = [x for x in logs[0]["petitions"]["events"] if x["house"] == aa.CABILDO]
    while not any(x["kind"] == "granted" for x in told) and e.turn < t0 + 4:
        logs.append(e.run_turn())
        told += [x for x in logs[-1]["petitions"]["events"] if x["house"] == aa.CABILDO]
    assert [x["kind"] for x in told] == ["filed", "granted"]
    assert e.directives.tax_rate_override == pytest.approx(want / 100)
    assert any("la ciudad pide al Gobernador" in c for tl in logs for c in tl["chronicle"])
    granted_at = e.turn
    while e.turn < granted_at + cabildo._cfg("CABILDO_ASK_TURNS") + 1:
        if e.turn < granted_at + cabildo._cfg("CABILDO_ASK_TURNS") - 2:
            assert e.directives.tax_rate_override == pytest.approx(want / 100)          # the grant holds through its term
        logs.append(e.run_turn())
    assert e.directives.tax_rate_override is None                                       # the term is over: his rule again
    assert any("vuelve a su regla" in c for tl in logs for c in tl["chronicle"])
    assert all(abs(tl["flows"]["unexplained"]) < 1.0 for tl in logs)


def test_a_rule_governor_with_a_thin_chest_lets_the_citys_costly_petition_lie(world):
    e, aa = world
    p = {"verb": "TAX", "want": 0.03, "base": 0.05}
    e.governor.treasury = 0.0
    assert not aa._rule_grants_city(e, p)
    assert aa._rule_grants_city(e, {"verb": "TAX", "want": 0.06, "base": 0.05})          # more for his chest: granted
    e.governor.treasury = 1e6
    assert aa._rule_grants_city(e, p)


# ---- after QA's review of 2026-12-08: the term holds, ends only its own order, and the city is heard first ----

def test_the_city_is_heard_before_the_house_the_governor_likes_best(world):
    e, aa = world
    rich = "Minas del Chocó"
    e.politics.gift(e.turn, rich, aa.GOVERNOR, 500.0)
    e.petitions.file(rich, "TAX", "", 0.03, 0.05, "TAX 3%", e.turn)
    e.petitions.file(aa.CABILDO, "TAX", "", 0.04, 0.05, "TAX 4%", e.turn)
    order = [it["house"] for it in e.politics.docket(e.turn, e.petitions.open)]
    assert order[:2] == [aa.CABILDO, rich]


def test_the_end_of_a_grant_undoes_its_own_order_and_no_later_one_and_answers_nobody(world):
    e, aa = world
    house, term = "Minas del Chocó", cabildo._cfg("CABILDO_ASK_TURNS")
    e.directives.tax_rate_override = 0.04
    e.cabildo.granted("TAX", "", e.turn, 0.04)
    assert aa.city_grants_step(e, e.turn + term - 1) == 0 and e.directives.tax_rate_override == 0.04     # the term holds
    e.directives.tax_rate_override = 0.06                              # a later order of the Governor's
    e.petitions.file(house, "TAX", "", 0.03, 0.06, "TAX 3%", e.turn)
    e.cabildo.events = []
    assert aa.city_grants_step(e, e.turn + term) == 0
    assert e.directives.tax_rate_override == 0.06 and house in e.petitions.open
    assert [x["lifted"] for x in e.cabildo.events if x["kind"] == "grant_ended"] == [False]
    assert not any("vuelve a su regla" in c for c in cabildo.chronicle_lines(e.cabildo.events))
    e.cabildo.granted("TAX", "", e.turn, 0.06)                         # the grant still in force when its term ends
    assert aa.city_grants_step(e, e.turn + term) == 1
    assert e.directives.tax_rate_override is None and house in e.petitions.open      # his rule again; the house still waits
    # A tariff granted to the city has no term: there is no rule to return it to.
    e.petitions.file(aa.CABILDO, "TARIFF", "cloth", 0.1, 0.05, "TARIFF cloth 10%", e.turn)
    aa.rule_governor(e, e.turn)
    assert aa.CABILDO not in e.petitions.open and not e.cabildo._granted


def test_by_rule_the_most_honoured_councillor_moves_a_cut_when_the_alcabala_is_high(world):
    e, aa = world
    works = [a.name for a in e.agents if aa._rule_house(e, a.name) and aa._npc_buildings(a)]
    courtier = next(h for h in works if aa._want(e, h)[0] == "favor")
    rule = sorted(h for h in works if aa._want(e, h)[0] != "favor")[:4]
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate(rule + [courtier])}
    e.laurels.deeds[rule[2]]["marriage"] = 1                           # not the first by name: his Honra makes him the mover
    e.laurels.deeds[courtier]["marriage"] = 2                          # more honoured still, but he courts the Governor
    e.governor.tax_rate = cabildo._cfg("CABILDO_RULE_TAX_TRIGGER") - 0.01
    aa.cabildo_step(e, 6)
    assert not [m for m in e.cabildo.open_motions() if m["kind"] == "RESOLVE"]         # below the trigger: nobody moves
    e.cabildo.motions.clear()
    e.governor.tax_rate = cabildo._cfg("CABILDO_RULE_TAX_TRIGGER") + 0.01
    aa.cabildo_step(e, 6)
    (m,) = [m for m in e.cabildo.motions.values() if m["kind"] == "RESOLVE"]
    assert m["by"] == rule[2] and m["args"]["ask"]["rate"] == pytest.approx(e.governor.tax_rate - 0.01)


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


def test_the_council_moves_a_cap_on_dear_bread_and_renews_it_while_it_binds(world):
    """Ruling A27 (run review of 2026-12-08): the one baker held bread at its ceiling for twenty turns and no
    councillor moved a tasa, because a rule councillor moved one only on his own input."""
    from c1600.sim.resources import BASE_PRICES
    e, aa = world
    baker, others = "Panadería La Hogaza", ["Rancho del Norte", "Tejar de Turbaco"]
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate([baker] + others)}
    base, at, brake = BASE_PRICES["bread"], cabildo._cfg("CABILDO_ABASTO_AT"), cabildo._cfg("CABILDO_ABASTO_TRIGGER")
    assert at < brake
    bread = lambda: [m for m in e.cabildo.motions.values() if m["kind"] == "TASA" and m["args"]["good"] == "bread"]

    e.log[-1]["market"]["bread"] = base * (at + brake) / 2          # dear, not past the brake: nobody moves
    e.log[-1]["market"]["cloth"] = BASE_PRICES["cloth"] * 2.0       # cloth is the trades' business, not the abasto's
    aa.cabildo_step(e, e.turn)
    assert not bread() and not any(m["args"].get("good") == "cloth" and m["by"] in others for m in e.cabildo.motions.values())

    # a cast councillor's own failed motion on bread does not stay the council (QA, 2026-12-13)
    aa.PERSISTENT_HOUSES = {A}
    e.cabildo.motions[990] = {"id": 990, "by": A, "kind": "TASA", "args": {"good": "bread", "amount": base}, "filed": e.turn,
                              "status": "failed", "votes": {}}
    e.log[-1]["market"]["bread"] = base * brake * 1.1
    aa.cabildo_step(e, e.turn)
    del e.cabildo.motions[990]
    aa.PERSISTENT_HOUSES = set()
    (m,) = bread()
    assert m["by"] in others and m["args"]["amount"] == round(base * at, 2)      # never the baker himself
    assert m["votes"].get(baker) is not True

    # in force and binding, three turns from its end: moved again; not when the plaza sells under the cap
    for x in list(e.cabildo.motions.values()):
        x["status"] = "enacted"
    e.cabildo.set_tasa("bread", round(base * at, 2), e.turn)
    e.log[-1]["market"]["bread"] = base * at
    for x in e.cabildo.motions.values():
        x["filed"] = e.turn - cabildo._cfg("CABILDO_TERM")           # the first motion is a term old
    aa.cabildo_step(e, e.turn)
    assert len(bread()) == 1                                         # eight turns left: nothing to renew
    # a cap in force is lowered or left to lapse, never raised: not at the gate, and not if carried beside the council's
    aa.PERSISTENT_HOUSES = {baker}
    ok, msg = aa.apply(e, baker, "TASA bread {:.2f}".format(aa._price_bounds("bread")[1] - 0.01), e.turn)
    assert not ok and "no se sube" in msg
    sham = {"id": 992, "by": baker, "kind": "TASA", "args": {"good": "bread", "amount": 48.99}, "text": "x"}
    until = e.cabildo._tasa_until["bread"]
    assert "sin efecto" in aa._enact(e, sham, e.turn + 1)
    assert e.cabildo.tasas["bread"] == round(base * at, 2) and e.cabildo._tasa_until["bread"] == until
    aa.PERSISTENT_HOUSES = set()
    # while the cap binds a councillor with no stake keeps it, and does not agree to a higher one that would lift it
    assert aa._abasto(e, "bread", round(base * at, 2)) and aa._abasto(e, "bread", base)
    assert not aa._abasto(e, "bread", aa._price_bounds("bread")[1])
    lift = {"kind": "TASA", "by": A, "args": {"good": "bread", "amount": aa._price_bounds("bread")[1]}}
    assert not any(aa._rule_aye(e, h, lift, e.turn) for h in others)
    e.cabildo._tasa_until["bread"] = e.turn + 2
    for L in e.log[-int(cabildo._cfg("CABILDO_TERM")):]:              # the cap binds no more over the whole term,
        L["market"]["bread"] = base * 0.9                               # which _peak_price reads, not one turn's quote
    assert not aa._abasto(e, "bread", round(base * at, 2))
    aa.cabildo_step(e, e.turn)
    assert len(bread()) == 1                                         # the cap no longer binds: let it lapse
    e.log[-2]["market"]["bread"] = base * at                         # judged over the term, not by one turn's dip
    assert aa._abasto(e, "bread", round(base * at, 2))
    aa.cabildo_step(e, e.turn)
    assert len(bread()) == 2 and bread()[-1]["status"] == "open" and bread()[-1]["args"]["amount"] == round(base * at, 2)
    aa._enact(e, bread()[-1], e.turn)                                # carried again at the same price: the term runs anew
    assert e.cabildo.tasas["bread"] == round(base * at, 2) and e.cabildo._tasa_until["bread"] == e.turn + cabildo._cfg("CABILDO_TASA_TURNS")
    # a cap a cent under the council's is still the council's to renew, as held; it is not left to lapse (QA, fourth pass)
    for x in bread():
        x["status"], x["filed"] = "enacted", e.turn - cabildo._cfg("CABILDO_TERM")
    e.cabildo.set_tasa("bread", round(base * at, 2) - 0.01, e.turn)
    e.cabildo._tasa_until["bread"] = e.turn + 2
    aa.cabildo_step(e, e.turn)
    assert len(bread()) == 3 and bread()[-1]["args"]["amount"] == round(base * at - 0.01, 2)
    del e.cabildo.motions[bread()[-1]["id"]]

    # The council keeps its own cap and no other (QA, 2026-12-14). A cap at the ceiling is no brake: with bread past
    # the trigger the council moves its own. A cap under its own is left to its mover. A motion that fell with its
    # mover's seat does not count as tried, and a cast councillor's open motion does not make the council wait.
    hi = aa._price_bounds("bread")[1]
    for x in e.cabildo.motions.values():
        x["status"], x["filed"] = "lapsed", e.turn
    aa.PERSISTENT_HOUSES = {A}
    e.cabildo.motions[991] = {"id": 991, "by": A, "kind": "BREAK", "args": {"good": "cloth"}, "filed": e.turn, "status": "open",
                              "votes": {h: False for h in e.cabildo.seats}, "text": "x"}
    e.cabildo.set_tasa("bread", hi, e.turn)
    e.cabildo._tasa_until["bread"] = e.turn + 2
    for l in e.log[-4:]:
        l["market"]["bread"] = hi
    assert not aa._abasto(e, "bread", hi) and aa._abasto(e, "bread", round(base * at, 2))
    for l in e.log[-4:]:
        l["market"]["bread"] = base * brake * 1.1                    # dear, though far under the sham cap: a lower cap is agreed
    assert aa._abasto(e, "bread", round(base * at, 2))
    del e.cabildo.tasas["bread"]                                     # no cap held: only a cap under the plaza's price
    assert aa._abasto(e, "bread", base * brake) and not aa._abasto(e, "bread", base * brake * 1.2)
    e.cabildo.tasas["bread"] = hi
    aa.cabildo_step(e, e.turn)
    assert len(bread()) == 3 and bread()[-1]["args"]["amount"] == round(base * at, 2) and bread()[-1]["by"] in others
    for x in bread():
        x["status"], x["filed"] = "enacted", e.turn - cabildo._cfg("CABILDO_TERM")
    e.cabildo.set_tasa("bread", base, e.turn)
    e.cabildo._tasa_until["bread"] = e.turn + 2
    aa.cabildo_step(e, e.turn)
    assert len(bread()) == 3
    del e.cabildo.motions[991]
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


def test_a_cap_on_bread_under_the_councils_own_is_moved_only_past_the_trigger(world):
    """Daniel, 2026-12-14: one councillor who refiled a cap at bread's usual price held it there for a whole run."""
    from c1600.sim.resources import BASE_PRICES
    e, aa = world
    _seat(e, aa, [A, B, C])
    base, at, brake, binds = (BASE_PRICES["bread"],) + tuple(cabildo._cfg(k) for k in ("CABILDO_ABASTO_AT", "CABILDO_ABASTO_TRIGGER", "CABILDO_ABASTO_BINDS"))
    e.log[-1]["market"]["bread"] = base * (at + brake) / 2                   # dear, not past the trigger
    ok, msg = aa.apply(e, A, "TASA bread {:.2f}".format(base), e.turn)
    assert not ok and "{:.2f}".format(base * brake) in msg and aa.last_decision["gate"] == "rate"
    assert not aa.apply(e, A, "TASA bread {:.2f}".format(base * at * binds - 0.1), e.turn)[0]    # ten cents under the council's range
    e.log[-1]["market"]["bread"] = base * brake                              # at the trigger is not past it
    assert not aa.apply(e, A, "TASA bread {:.2f}".format(base), e.turn)[0]
    e.log[-2]["market"]["bread"], e.log[-1]["market"]["bread"] = base * brake * 1.5, base * (at + brake) / 2
    assert not aa.apply(e, A, "TASA bread {:.2f}".format(base), e.turn)[0]   # today's quote, not the term's dearest
    assert aa.apply(e, A, "TASA bread {:.2f}".format(base * at * binds), e.turn)[0]      # the council's own range is open
    e.log[-1]["market"]["bread"] = base * brake * 1.1                        # past it: a lower cap may be moved
    assert aa.apply(e, B, "TASA bread {:.2f}".format(base), e.turn)[0]
    e.log[-1]["market"]["cloth"] = BASE_PRICES["cloth"]                      # no such rule for a good the council does not brake
    assert aa.apply(e, C, "TASA cloth {:.2f}".format(BASE_PRICES["cloth"] * 0.9), e.turn)[0]
