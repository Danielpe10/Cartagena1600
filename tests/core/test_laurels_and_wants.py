"""Every house has a head with a want and is counted in the four ledgers (character.py, laurels.py;
GAME_CONCEPT.md sections 5, 14, 15 and 17). Before 2026-12-08 both lived only in the human seat's tools, and
the brain told every model-played house that its worth alone counted."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))

import pytest

from c1600.sim.engine import SimEngine
from c1600.systems import cabildo, character, laurels

A, B = "Casa Aguirre", "Compañía de Algodón"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def test_every_head_has_two_traits_and_a_want_that_stay_his_and_an_heir_has_his_own(world):
    e, aa = world
    tl = e.run_turn()
    hh = tl["people"]["households"]
    live = [a.name for a in e.agents if not a.bankrupt and a.name in hh]
    assert live and all(hh[n]["character"] for n in live)
    for n in live:
        c = hh[n]["character"]
        assert len(c["traits"]) == 2 and c["traits"][0] != c["traits"][1] and c["want"] in character.WANTS
        assert (c["traits"][0], c["traits"][1]) not in character.OPPOSED and (c["traits"][1], c["traits"][0]) not in character.OPPOSED
        assert (c["want"] == "ruina") == bool(c["rival"]) and c["rival"] != n
    assert len({hh[n]["character"]["want"] for n in live}) >= 4                 # a town of different men
    first = {n: dict(hh[n]["character"]) for n in live}
    assert aa.characters_step(e, e.turn) == 0                                   # drawn once
    tl = e.run_turn()
    assert all(tl["people"]["households"][n]["character"] == first[n] for n in live if n in tl["people"]["households"])
    e.people.households[A]["successions"] += 1                                   # an heir: another person
    assert aa.characters_step(e, e.turn) == 1
    assert e.people.characters[A]["key"] != first[A]["key"]
    other = SimEngine(seed=7, verbose=False, scenario="cartagena_1600")
    t2 = other.run_turn()["people"]["households"]
    assert any(t2[n]["character"]["want"] != first[n]["want"] for n in live if n in t2)     # the seed makes the men


def test_the_seat_shows_the_same_man_the_game_drew(world):
    e, aa = world
    import seat_town
    tl = e.run_turn()
    town = seat_town.Town(e, aa, A, 1700)
    for n in (B, "Minas del Chocó"):
        assert town.character(n, tl) == tl["people"]["households"][n]["character"]
    assert seat_town.TRAITS is not None and set(seat_town.WANTS) == set(character.WANTS)


def test_a_head_who_wants_an_office_stands_though_his_house_is_poor_and_a_foe_is_not_voted_for(world):
    e, aa = world
    for _ in range(2):
        e.run_turn()
    rule = sorted([a for a in e.agents if aa._npc_buildings(a) and aa._rule_house(e, a.name)], key=lambda a: -float(a.gold))
    poorest = rule[-1]
    e.people.characters[poorest.name]["want"] = "oficio"
    wanters = [a.name for a in rule if aa._want(e, a.name)[0] == "oficio"]
    assert len(wanters) <= cabildo._cfg("CABILDO_RULE_STAND_TOP")
    e.run_turn()                                                                  # turn 3: the names come out
    assert set(wanters) <= set(e.cabildo.candidates) and poorest.name in e.cabildo.candidates
    assert len(e.cabildo.candidates) == cabildo._cfg("CABILDO_RULE_STAND_TOP")
    cand = e.cabildo.candidates[0]
    voter = next(a.name for a in rule if a.name not in e.cabildo.candidates and aa._interest(e, a.name, cand) > 0
                 and aa._score(e, a.name, cand, e.turn) + aa._interest(e, a.name, cand) < cabildo._cfg("CABILDO_RULE_FOE"))
    e.people.characters[voter].update(want="ruina", rival=cand)
    e.cabildo.candidates, e.cabildo.events = [cand], []
    aa.cabildo_step(e, 5)
    assert voter not in {x["voter"] for x in e.cabildo.events if x["kind"] == "ballot"}


def test_the_engine_counts_the_ledgers_for_every_house_and_a_vote_is_one_deed_an_election(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {A, B}
    logs = [e.run_turn() for _ in range(3)]
    assert set(logs[-1]["laurels"]) == {a.name for a in e.agents if not a.bankrupt}
    assert all(set(v) == {"mando", "honra", "sombra"} for v in logs[-1]["laurels"].values())
    cand, other = e.cabildo.candidates[0], e.cabildo.candidates[1]
    assert aa.apply(e, A, "VOTE " + other, e.turn)[0] and aa.apply(e, A, "VOTE " + cand, e.turn)[0]     # the vote moved: still one deed
    assert aa.apply_order(e, A, {"verb": "GIFT", "house": B, "amount": 10}, e.turn)["applied"]
    logs += [e.run_turn() for _ in range(2)]                                      # turn 5: the election
    won = next(x for tl in logs for x in tl["cabildo"]["events"] if x["kind"] == "elected")
    assert A in won["voters"] and B not in won["voters"]
    d = e.laurels.deeds
    assert d[A]["vote_cast"] == 1 and d[A]["gift_house"] == 1 and d[B]["vote_cast"] == 0
    assert all(d[h]["election_won"] == 1 for h in won["seats"])
    pts = logs[-1]["laurels"]
    assert pts[A]["honra"] == laurels.POINTS["vote_cast"][1] + laurels.POINTS["gift_house"][1] and pts[B]["honra"] == 0
    seated = next(iter(won["seats"]))
    office = "alcalde_turn" if won["seats"][seated] == "alcalde" else "regidor_turn"
    assert pts[seated]["mando"] >= laurels.POINTS["election_won"][1] + laurels.POINTS[office][1]
    again = laurels.Ledgers.from_dict(e.laurels.to_dict())                         # kept with a save
    assert again.points([A, seated]) == e.laurels.points([A, seated])


def test_a_councillor_who_votes_on_a_motion_is_counted_once_when_it_closes(world):
    e, aa = world
    for _ in range(5):
        e.run_turn()
    seats = sorted(e.cabildo.seats)
    aa.PERSISTENT_HOUSES = set(seats)
    e.cabildo.motions.clear()        # the council's own business of these turns (a cap on a dear staple, since A27) is not this test's
    lo, _hi = aa._price_bounds("cloth")
    assert aa.apply(e, seats[0], "TASA cloth {}".format(lo + 1), e.turn)[0]
    mid = e.cabildo.open_motions()[0]["id"]
    for h in seats[1:6]:
        assert aa.apply(e, h, "NAY {}".format(mid), e.turn)[0]
    before = {h: e.laurels.deeds[h]["motion_voted"] for h in seats}
    e.run_turn()
    e.run_turn()
    assert e.cabildo.motions[mid]["status"] == "failed"
    after = {h: e.laurels.deeds[h]["motion_voted"] for h in seats}
    assert [after[h] - before[h] for h in seats] == [0, 1, 1, 1, 1, 1, 0, 0]       # the mover's own aye is not a deed


def test_a_model_house_is_told_its_want_its_ledgers_and_a_goal_that_is_not_wealth_alone(world):
    e, aa = world
    from c1600.brain import cerebro_cartagena as c
    for _ in range(6):
        tl = e.run_turn()
    who = c.character_words(tl, A)
    ch = tl["people"]["households"][A]["character"]
    assert ch["want_text"] in who and ch["traits"][0] in who and "A want may be worth some pesos" in who
    tl["laurels"][A] = {"mando": 4.0, "honra": 2.0, "sombra": 5.0}
    tl["laurels"][B] = {"mando": 99.0, "honra": 0.0, "sombra": 77.0}
    line = c.laurel_line(tl, A)
    assert "Mando 4" in line and "first {} 99".format(B) in line and "Sombra 5 (known to you alone)" in line
    assert "77" not in line                                      # another house's Sombra is never shown
    brain = c.Cerebro(provider="offline", background=False, cast=[A], governor_every=0)
    city = c.build_city_context(tl)
    speakers = [sp for sp in brain._select_speakers(tl, city) if sp["name"] == A]
    brain._brief_cast(tl, city, speakers)
    assert ch["want_text"] in speakers[0]["persona"] and speakers[0]["_laurels"] == line
    prompt = c.build_unified_prompt(city, speakers, brain.memory, lang="Spanish") if hasattr(c, "build_unified_prompt") else ""
    if prompt:
        assert "Remembered: " in prompt and "as rich as you can" not in prompt and "four ledgers" in prompt


def test_a_rule_house_weighs_the_offerers_name_when_it_answers_an_offer(world, monkeypatch):
    """Daniel, 2026-12-08: Honra counts outside the Cabildo too. The same bid is refused from a house with no name,
    taken from an honoured one; a bid good enough from anyone is refused from a dishonoured one."""
    from c1600.sim import config
    e, aa = world
    aa.PERSISTENT_HOUSES = {A}
    monkeypatch.setattr(config, "MSG_MAX_PER_TURN", 10)
    e.run_turn()
    seller, good, ask = next(
        (a, g, min(b.ask_prices.get(g, 0.0) for b in a.buildings if aa._output_good(b) == g))
        for a in e.agents if aa._rule_house(e, a.name) and aa._npc_buildings(a)
        for g in [aa._main_good(a)[0]] if g and float(a.inventory.get(g, 0.0) or 0.0) >= 1
        and min(b.ask_prices.get(g, 0.0) for b in a.buildings if aa._output_good(b) == g) > 0)
    floor = ask * config.MSG_RULE_SELL_MIN
    aa._find_agent(e, A).gold = 50000.0

    def answer(price, deeds):
        e.laurels.deeds[A].clear()
        e.laurels.deeds[A].update(deeds)
        e.messages.events = []
        r = aa.apply_order(e, A, {"verb": "OFFER", "to": seller.name,
                                  "terms": {"verb": "BUY", "good": good, "qty": 1, "price": round(price, 4)}}, e.turn)
        assert r["applied"], r
        aa.rule_house_answers(e, e.turn)
        return [x["outcome"] for x in e.messages.events if x["kind"] == "OUTCOME"][-1]
    assert answer(floor * 0.93, {}) == "rejected"
    assert answer(floor * 0.93, {"marriage": 1}) == "accepted"             # Honra 20: two points, ten per cent easier
    assert answer(floor * 1.05, {}) == "accepted"
    assert answer(floor * 1.05, {"broke_floor": 3}) == "rejected"          # Honra -30: he must better it by 15 per cent
