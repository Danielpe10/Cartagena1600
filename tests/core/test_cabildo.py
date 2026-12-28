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
    assert A in e.cabildo.seats and len(e.cabildo.seats) == len(cabildo.OFFICES)
    tally = next(x for tl in logs for x in tl["cabildo"]["events"] if x["kind"] == "elected")["tally"]
    assert tally[A] >= 6 and sum(tally.values()) <= len([a for a in e.agents if not a.bankrupt])
    # The two most voted are the alcaldes. Casa Aguirre was one of them until E80 S3 (2026-12-21): the seed's draws
    # moved with the roster, and a marriage between Cañaveral de Ríos and Rancho del Norte at turn 4 (Honra to each)
    # drew the rule houses' votes to them (seed 1700: 18 and 14 against its 7; QA).
    top = sorted(tally, key=lambda h: -tally[h])[:2]
    assert tally[top[1]] > max([v for h, v in tally.items() if h not in top] or [0])               # no tie for the second
    assert all(e.cabildo.seats.get(h) == "alcalde" for h in top)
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
    from c1600.sim.resources import BASE_PRICES
    e.log[-1]["market"].update(BASE_PRICES)          # a calm plaza: no councillor's own input is dear, the tax alone is at issue
    e.governor.tax_rate = cabildo._cfg("CABILDO_RULE_TAX_TRIGGER") - 0.01
    aa.cabildo_step(e, 6)
    assert not [m for m in e.cabildo.open_motions() if m["kind"] == "RESOLVE"]         # below the trigger: nobody moves
    e.cabildo.motions.clear()
    e.governor.tax_rate = cabildo._cfg("CABILDO_RULE_TAX_TRIGGER") + 0.01
    aa.cabildo_step(e, 6)
    (m,) = [m for m in e.cabildo.motions.values() if m["kind"] == "RESOLVE"]
    assert m["by"] == rule[2] and m["args"]["ask"]["rate"] == pytest.approx(e.governor.tax_rate - 0.01)


def test_the_council_moves_a_cap_on_dear_casabe_and_renews_it_while_it_binds(world):
    """Ruling A27 (run review of 2026-12-08): the one baker held bread at its ceiling for twenty turns and no
    councillor moved a tasa, because a rule councillor moved one only on his own input. The brake follows the
    poor's loaf to casabe since E80, S3 (Daniel, 2026-12-21: "Casabe"); bread before."""
    from c1600.sim.resources import BASE_PRICES
    e, aa = world
    baker, others = "Casabería de Getsemaní", ["Rancho del Norte", "Tejar de Turbaco"]
    e.cabildo.seats = {h: cabildo.OFFICES[i] for i, h in enumerate([baker] + others)}
    base, at, brake = BASE_PRICES["casabe"], cabildo._cfg("CABILDO_ABASTO_AT"), cabildo._cfg("CABILDO_ABASTO_TRIGGER")
    assert at < brake
    casabe = lambda: [m for m in e.cabildo.motions.values() if m["kind"] == "TASA" and m["args"]["good"] == "casabe"]

    e.log[-1]["market"]["casabe"] = base * (at + brake) / 2          # dear, not past the brake: nobody moves
    e.log[-1]["market"]["cloth"] = BASE_PRICES["cloth"] * 2.0       # cloth is the trades' business, not the abasto's
    aa.cabildo_step(e, e.turn)
    assert not casabe() and not any(m["args"].get("good") == "cloth" and m["by"] in others for m in e.cabildo.motions.values())

    # a cast councillor's own failed motion on casabe does not stay the council (QA, 2026-12-13)
    aa.PERSISTENT_HOUSES = {A}
    e.cabildo.motions[990] = {"id": 990, "by": A, "kind": "TASA", "args": {"good": "casabe", "amount": base}, "filed": e.turn,
                              "status": "failed", "votes": {}}
    e.log[-1]["market"]["casabe"] = base * brake * 1.1
    aa.cabildo_step(e, e.turn)
    del e.cabildo.motions[990]
    aa.PERSISTENT_HOUSES = set()
    (m,) = casabe()
    assert m["by"] in others and m["args"]["amount"] == round(base * at, 2)      # never the baker himself
    assert m["votes"].get(baker) is not True

    # in force and binding, three turns from its end: moved again; not when the plaza sells under the cap
    for x in list(e.cabildo.motions.values()):
        x["status"] = "enacted"
    e.cabildo.set_tasa("casabe", round(base * at, 2), e.turn)
    e.log[-1]["market"]["casabe"] = base * at
    for x in e.cabildo.motions.values():
        x["filed"] = e.turn - cabildo._cfg("CABILDO_TERM")           # the first motion is a term old
    aa.cabildo_step(e, e.turn)
    assert len(casabe()) == 1                                         # eight turns left: nothing to renew
    # a cap in force is lowered or left to lapse, never raised: not at the gate, and not if carried beside the council's
    aa.PERSISTENT_HOUSES = {baker}
    ok, msg = aa.apply(e, baker, "TASA casabe {:.2f}".format(aa._price_bounds("casabe")[1] - 0.01), e.turn)
    assert not ok and "no se sube" in msg
    sham = {"id": 992, "by": baker, "kind": "TASA", "args": {"good": "casabe", "amount": aa._price_bounds("casabe")[1] - 0.01}, "text": "x"}
    until = e.cabildo._tasa_until["casabe"]
    assert "sin efecto" in aa._enact(e, sham, e.turn + 1)
    assert e.cabildo.tasas["casabe"] == round(base * at, 2) and e.cabildo._tasa_until["casabe"] == until
    aa.PERSISTENT_HOUSES = set()
    # while the cap binds a councillor with no stake keeps it, and does not agree to a higher one that would lift it
    assert aa._abasto(e, "casabe", round(base * at, 2)) and aa._abasto(e, "casabe", base)
    assert not aa._abasto(e, "casabe", aa._price_bounds("casabe")[1])
    lift = {"kind": "TASA", "by": A, "args": {"good": "casabe", "amount": aa._price_bounds("casabe")[1]}}
    assert not any(aa._rule_aye(e, h, lift, e.turn) for h in others)
    e.cabildo._tasa_until["casabe"] = e.turn + 2
    for L in e.log[-int(cabildo._cfg("CABILDO_TERM")):]:              # the cap binds no more over the whole term,
        L["market"]["casabe"] = base * 0.9                               # which _peak_price reads, not one turn's quote
    assert not aa._abasto(e, "casabe", round(base * at, 2))
    aa.cabildo_step(e, e.turn)
    assert len(casabe()) == 1                                         # the cap no longer binds: let it lapse
    e.log[-2]["market"]["casabe"] = base * at                         # judged over the term, not by one turn's dip
    assert aa._abasto(e, "casabe", round(base * at, 2))
    aa.cabildo_step(e, e.turn)
    assert len(casabe()) == 2 and casabe()[-1]["status"] == "open" and casabe()[-1]["args"]["amount"] == round(base * at, 2)
    aa._enact(e, casabe()[-1], e.turn)                                # carried again at the same price: the term runs anew
    assert e.cabildo.tasas["casabe"] == round(base * at, 2) and e.cabildo._tasa_until["casabe"] == e.turn + cabildo._cfg("CABILDO_TASA_TURNS")
    # a cap a cent under the council's is still the council's to renew, as held; it is not left to lapse (QA, fourth pass)
    for x in casabe():
        x["status"], x["filed"] = "enacted", e.turn - cabildo._cfg("CABILDO_TERM")
    e.cabildo.set_tasa("casabe", round(base * at, 2) - 0.01, e.turn)
    e.cabildo._tasa_until["casabe"] = e.turn + 2
    aa.cabildo_step(e, e.turn)
    assert len(casabe()) == 3 and casabe()[-1]["args"]["amount"] == round(base * at - 0.01, 2)
    del e.cabildo.motions[casabe()[-1]["id"]]

    # The council keeps its own cap and no other (QA, 2026-12-14). A cap at the ceiling is no brake: with casabe past
    # the trigger the council moves its own. A cap under its own is left to its mover. A motion that fell with its
    # mover's seat does not count as tried, and a cast councillor's open motion does not make the council wait.
    hi = aa._price_bounds("casabe")[1]
    for x in e.cabildo.motions.values():
        x["status"], x["filed"] = "lapsed", e.turn
    aa.PERSISTENT_HOUSES = {A}
    e.cabildo.motions[991] = {"id": 991, "by": A, "kind": "BREAK", "args": {"good": "cloth"}, "filed": e.turn, "status": "open",
                              "votes": {h: False for h in e.cabildo.seats}, "text": "x"}
    e.cabildo.set_tasa("casabe", hi, e.turn)
    e.cabildo._tasa_until["casabe"] = e.turn + 2
    for l in e.log[-4:]:
        l["market"]["casabe"] = hi
    assert not aa._abasto(e, "casabe", hi) and aa._abasto(e, "casabe", round(base * at, 2))
    for l in e.log[-4:]:
        l["market"]["casabe"] = base * brake * 1.1                    # dear, though far under the sham cap: a lower cap is agreed
    assert aa._abasto(e, "casabe", round(base * at, 2))
    del e.cabildo.tasas["casabe"]                                     # no cap held: only a cap under the plaza's price
    assert aa._abasto(e, "casabe", base * brake) and not aa._abasto(e, "casabe", base * brake * 1.2)
    e.cabildo.tasas["casabe"] = hi
    aa.cabildo_step(e, e.turn)
    assert len(casabe()) == 3 and casabe()[-1]["args"]["amount"] == round(base * at, 2) and casabe()[-1]["by"] in others
    for x in casabe():
        x["status"], x["filed"] = "enacted", e.turn - cabildo._cfg("CABILDO_TERM")
    e.cabildo.set_tasa("casabe", base, e.turn)
    e.cabildo._tasa_until["casabe"] = e.turn + 2
    aa.cabildo_step(e, e.turn)
    assert len(casabe()) == 3
    del e.cabildo.motions[991]
    aa.PERSISTENT_HOUSES = set()


def test_a_cap_on_casabe_under_the_councils_own_is_moved_only_past_the_trigger(world):
    """Daniel, 2026-12-14: one councillor who refiled a cap at bread's usual price held it there for a whole run.
    On casabe since E80, S3."""
    from c1600.sim.resources import BASE_PRICES
    e, aa = world
    _seat(e, aa, [A, B, C])
    base, at, brake, binds = (BASE_PRICES["casabe"],) + tuple(cabildo._cfg(k) for k in ("CABILDO_ABASTO_AT", "CABILDO_ABASTO_TRIGGER", "CABILDO_ABASTO_BINDS"))
    e.log[-1]["market"]["casabe"] = base * (at + brake) / 2                   # dear, not past the trigger
    ok, msg = aa.apply(e, A, "TASA casabe {:.2f}".format(base), e.turn)
    assert not ok and "{:.2f}".format(base * brake) in msg and aa.last_decision["gate"] == "rate"
    assert not aa.apply(e, A, "TASA casabe {:.2f}".format(base * at * binds - 0.1), e.turn)[0]    # ten cents under the council's range
    e.log[-1]["market"]["casabe"] = base * brake                              # at the trigger is not past it
    assert not aa.apply(e, A, "TASA casabe {:.2f}".format(base), e.turn)[0]
    e.log[-2]["market"]["casabe"], e.log[-1]["market"]["casabe"] = base * brake * 1.5, base * (at + brake) / 2
    assert not aa.apply(e, A, "TASA casabe {:.2f}".format(base), e.turn)[0]   # today's quote, not the term's dearest
    assert aa.apply(e, A, "TASA casabe {:.2f}".format(base * at * binds), e.turn)[0]      # the council's own range is open
    e.log[-1]["market"]["casabe"] = base * brake * 1.1                        # past it: a lower cap may be moved
    assert aa.apply(e, B, "TASA casabe {:.2f}".format(base), e.turn)[0]
    e.log[-1]["market"]["cloth"] = BASE_PRICES["cloth"]                      # no such rule for a good the council does not brake
    assert aa.apply(e, C, "TASA cloth {:.2f}".format(BASE_PRICES["cloth"] * 0.9), e.turn)[0]


def test_a_candidacy_lasts_until_withdrawn(world):
    """Ruling A31 (Daniel, 2026-12-21): a candidacy lasts until withdrawn. A house played by a model or a person
    stands once; at every canvass after an election it stands again, until it orders WITHDRAW. A rule house decides
    again at each canvass, as before (its STAND does not last)."""
    e, aa = world
    aa.PERSISTENT_HOUSES = {A}
    book = e.cabildo
    ok, msg = aa.apply(e, A, "STAND", e.turn)
    assert ok and "hasta que la retire" in msg and book.stands_lasting(A)
    assert aa.apply(e, A, "STAND", e.turn)[0] is False                         # once: it lasts
    assert aa.apply(e, B, "STAND", e.turn)[0] and not book.stands_lasting(B)    # a rule house: not kept
    first, term = book.next_election(e.turn), int(cabildo._cfg("CABILDO_TERM"))
    while e.turn < first:
        e.run_turn()
    assert A not in book.candidates and book.stands_lasting(A)                 # the election emptied the field
    second = book.next_election(e.turn + 1)
    canvass = second - int(cabildo._cfg("CABILDO_CANVASS_TURNS"))
    while e.turn < canvass:
        tl = e.run_turn()
    assert A in book.candidates and A in tl["cabildo"]["candidates"]          # declared again, no order given
    assert A in tl["cabildo"]["lasting"]
    assert '"verb":"WITHDRAW"' in "\n".join(aa.orders_open(e, A)["help"])
    assert not any('"verb":"STAND"' in x for x in aa.orders_open(e, A)["help"])
    voter = next(a.name for a in e.agents if a.name not in (A, B) and a.name not in book.ballots)
    book.vote(voter, A)
    ok, msg = aa.apply(e, A, "WITHDRAW", e.turn)
    assert ok and A not in book.candidates and not book.stands_lasting(A)
    assert voter not in book.ballots                                           # a vote for it is void: cast again
    assert aa.apply(e, A, "WITHDRAW", e.turn)[0] is False                      # nothing to withdraw
    while e.turn < second + term - int(cabildo._cfg("CABILDO_CANVASS_TURNS")):
        e.run_turn()
    assert A not in book.candidates                                            # withdrawn: not declared again


def test_the_cabildo_tab_says_a_candidacy_lasts():
    cab = {"next_election": 9, "candidates": ["Casa X"], "lasting": ["Casa Y"]}
    line = lambda who: next(x for x in cabildo.lines_for(cab, who, 6) if "Election turn" in x)
    assert "You stand (until you WITHDRAW)." in line("Casa X")
    assert "Your candidacy lasts: you stand again when the names come out" in line("Casa Y")
    assert "You may STAND (it lasts until you WITHDRAW)." in line("Casa Z")


def test_a_lasting_candidacy_between_elections_withdraws_and_is_told(world):
    """QA 2026-12-21 (candidacy), F1 and F3: between two elections a lasting house is no candidate, yet it may not
    STAND again and it may WITHDRAW; the menu says so; the order parsers take WITHDRAW; the chronicle tells it."""
    e, aa = world
    aa.PERSISTENT_HOUSES = {A}
    book = e.cabildo
    assert aa.apply(e, A, "STAND", e.turn)[0]
    while e.turn < book.next_election(e.turn):                                 # through the election: the field is empty
        e.run_turn()
    assert A not in book.candidates and book.stands_lasting(A)
    ok, msg = aa.apply(e, A, "STAND", e.turn)
    assert not ok and "hasta que la retire" in msg                             # lasting counts, not only the field
    menu = "\n".join(aa.orders_open(e, A)["help"])
    assert '"verb":"WITHDRAW"' in menu and '"verb":"STAND"' not in menu
    act, why = aa.order_from_json({"verb": "WITHDRAW"})
    assert act and act["verb"] == "WITHDRAW", why
    assert aa.apply(e, A, "WITHDRAW", e.turn)[0] and not book.stands_lasting(A)
    ev = [x for x in book.events if x.get("kind") == "withdrew"]
    assert ev and ev[-1]["house"] == A and ev[-1]["voided"] == []
    assert "{} retira su candidatura al Cabildo.".format(A) in cabildo.chronicle_lines(ev)
    menu = "\n".join(aa.orders_open(e, A)["help"])
    assert '"verb":"STAND"' in menu and '"verb":"WITHDRAW"' not in menu


def test_a_lasting_candidacy_ends_with_death_with_the_cast_and_with_standing(world):
    """QA 2026-12-21 (candidacy), F1 and F4, and A31 (7) "or loses its standing": redeclare keeps only live houses not
    played by the rules; the events that cost a seat end a lasting candidacy, the election under way is kept."""
    e, aa = world
    book = e.cabildo
    book.lasting = [A, B, C]
    book.redeclare(e.turn, {A, C})                                             # B: dead, or played by the rules now
    assert book.lasting == [A, C] and A in book.candidates and B not in book.candidates
    aa.PERSISTENT_HOUSES = {A}                                                 # C has left the cast: the canvass drops it
    book.lasting, book.candidates = [A, C], []
    canvass = book.next_election(e.turn + 1) - int(cabildo._cfg("CABILDO_CANVASS_TURNS"))
    if canvass <= e.turn:                                                      # this canvass is done: the next one
        canvass += int(cabildo._cfg("CABILDO_TERM"))
    while e.turn < canvass:
        e.run_turn()
    assert book.stands_lasting(A) and not book.stands_lasting(C)
    assert A in book.candidates
    turn = e.turn
    book.absorb({"turn": turn, "politics": {"events": [{"kind": "fined", "borrower": A}]}})
    assert not book.stands_lasting(A) and A in book.candidates                 # standing lost; this election kept
    ended = [x for x in book.events if x.get("kind") == "lasting_ended"]
    assert ended and ended[-1]["house"] == A and "multado" in ended[-1]["why"]
    for kind, key in (("seized", "house"), ("convicted", "house"), ("caught", "house")):
        book.lasting = [A]
        book.absorb({"turn": turn, "politics": {"events": [{"kind": kind, key: A, "to": "Casa X"}]}})
        assert not book.stands_lasting(A), kind
    book.lasting = [A]
    book.absorb({"turn": turn, "gremios": {"events": [{"kind": "expelled", "by": A}]}})
    assert not book.stands_lasting(A)
    book.lasting = [A]
    book.sweep(turn, alive=set())
    assert not book.stands_lasting(A)



def test_a_vote_is_not_offered_for_the_candidate_the_house_already_voted_for(world):
    """Daniel's play (2026-12): VOTE was offered again after the house had voted, and the order was then refused
    ("ya votó por X"). The list of orders open and the order's check read one rule (`_may_vote_for`)."""
    e, aa = world
    e.cabildo.candidates, e.cabildo.ballots = [], {}
    aa.PERSISTENT_HOUSES = {A, B, C}
    assert aa.apply(e, A, "STAND", e.turn)[0]
    line = lambda: next((l for l in aa.orders_open(e, B)["help"] if '"verb":"VOTE"' in l), None)
    assert line().endswith("candidates: " + A) and "you voted" not in line()
    assert aa.apply(e, B, "VOTE " + A, e.turn)[0]
    assert "VOTE" not in aa.orders_open(e, B)["verbs"] and line() is None        # the only candidate has its vote
    ok, msg = aa.apply(e, B, "VOTE " + A, e.turn)
    assert not ok and "ya votó por " + A in msg
    assert aa.apply(e, C, "STAND", e.turn)[0]                                    # a second candidate: the vote may move
    assert "VOTE" in aa.orders_open(e, B)["verbs"]
    assert line().endswith("candidates: " + C) and "you voted for {}, a new vote moves it".format(A) in line()
    for cand in e.cabildo.candidates:                                            # what is offered is what is taken
        assert (cand in line().split("candidates: ")[1].split(", ")) == (cand in aa._may_vote_for(e.cabildo, B))
    assert aa.apply(e, B, "VOTE " + C, e.turn)[0] and e.cabildo.ballots[B] == C
    assert line().endswith("candidates: " + A)
    mine = next(l for l in aa.orders_open(e, C)["help"] if '"verb":"VOTE"' in l)  # a house that stands is shown its own name
    assert '"house":"{}"'.format(C) in mine


def test_the_cabildos_lines_name_a_good_by_its_name_and_one_house_in_the_singular(world):
    """Daniel's play (2026-12): "tasa de fresh fish a 2.75 la pieza", "se embarga a X 20 de raw_cotton" and
    "entran de regidores X" for one house. Only the good's name and the number changed: the words did not."""
    from c1600.sim import chronicle
    from c1600.systems import politics
    e, aa = world
    _seat(e, aa, [A, B, C])
    assert aa.apply(e, A, "TASA fresh_fish 2.75", e.turn)[0]                 # a house with no words of its own for the goods
    m = e.cabildo.open_motions()[0]
    assert m["text"] == "tasa de pescado fresco a 2.75 la pieza"
    assert aa._enact(e, m, e.turn) == m["text"] and e.cabildo.tasas["fresh_fish"] == 2.75
    assert aa._enact(e, {"kind": "TASA", "args": {"good": "fresh_fish", "amount": 2.5}}, e.turn) == "tasa de pescado fresco a 2.5 la pieza"
    assert aa._motion_good("fresh_fish", lambda g: "pescado") == "pescado"   # the mover's own word, where it has one
    # a dearer cap than the one in force, a guild broken and one already gone, a cap lapsed: the name too (QA's re-check)
    assert aa._enact(e, {"kind": "TASA", "args": {"good": "fresh_fish", "amount": 9.0}}, e.turn).startswith("sin efecto: rige una tasa más baja de pescado fresco (")
    assert aa._enact(e, {"kind": "BREAK", "by": A, "args": {"good": "fresh_fish"}}, e.turn) == "el gremio de pescado fresco ya no existía"
    assert cabildo.chronicle_lines([{"kind": "tasa_lapsed", "good": "fresh_fish"}]) == ["Vence la tasa del Cabildo sobre pescado fresco."]
    assert aa._motion_good("cut_timber") == "cut timber" == chronicle._g("cut_timber")   # no name in the chronicle's table
    # the seizure for the Crown
    ev = [{"kind": "seized", "house": A, "to": politics.CROWN, "cash": 0, "goods": {"raw_cotton": 20.0}}]
    assert politics.chronicle_lines(ev) == ["Por orden del Gobernador se embarga a {} 20 de algodón.".format(A)]
    ev[0].update(cash=50.0, goods={"raw_cotton": 20.0, "bread": 3.0})
    assert politics.chronicle_lines(ev) == ["Por orden del Gobernador se embarga a {} 50 pesos y 20 de algodón, 3 de pan.".format(A)]
    # the election: singular for one house, plural for more, as before
    line = lambda seats, new: cabildo.chronicle_lines([{"kind": "elected", "seats": seats, "new": new}])[0]
    assert line({A: "alcalde", B: "alcalde", C: "regidor"}, [A, B, C]) == \
        "Elecciones del Cabildo: resultan alcaldes {} y {}; entra de regidor {}.".format(A, B, C)
    assert line({A: "alcalde", B: "regidor", C: "regidor"}, [A, B, C]) == \
        "Elecciones del Cabildo: resulta alcalde {}; entran de regidores {}, {}.".format(A, B, C)
    assert line({A: "alcalde", B: "alcalde"}, [A, B]) == "Elecciones del Cabildo: resultan alcaldes {} y {}.".format(A, B)
    assert line({}, []) == "Elecciones del Cabildo: resultan alcaldes nadie."
