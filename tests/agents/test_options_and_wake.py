"""Options table speed-ups (pickled snapshot, shared baseline, worker processes) and the wake gate (TOKEN_ECONOMY.md, T2)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.sim.engine import SimEngine

A, B, C = "Casa Aguirre", "Compañía de Algodón", "Taller Moreau"


@pytest.fixture
def world(tmp_path):
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa.PERSISTENT_HOUSES = set()
    aa._PROJ.update(key=None, blob=None, base=None)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(3):
        e.run_turn()
    yield e, aa
    aa.PERSISTENT_HOUSES = set()


def test_the_snapshot_gives_the_same_table_as_a_deep_copy(world, monkeypatch):
    e, aa = world
    fast = aa.options(e, A)
    aa._PROJ.update(key=None, blob=None, base=None)
    import pickle
    monkeypatch.setattr(pickle, "dumps", lambda *a, **k: (_ for _ in ()).throw(TypeError("no pickling")))
    slow = aa.options(e, A)                                  # falls back to deep copies
    assert fast == slow and len(fast) > 5 and "change nothing" in fast[4]


def test_the_baseline_is_shared_while_the_city_is_unchanged(world, monkeypatch):
    e, aa = world
    turns = {"n": 0}
    real = SimEngine.run_turn
    def counted(self, *a, **k):
        turns["n"] += 1
        return real(self, *a, **k)
    monkeypatch.setattr(SimEngine, "run_turn", counted)
    aa.options(e, B)
    first = turns["n"]                                            # B's table with its own "change nothing" run
    aa._PROJ.update(key=None, blob=None, base=None)
    aa.options(e, A)                                              # (A's table may have fewer rows: a refused HIRE runs nothing)
    turns["n"] = 0
    aa.options(e, B)
    assert turns["n"] == first - aa.OPTIONS_HORIZON              # B reuses the "change nothing" run A made
    aa.PERSISTENT_HOUSES = {A}
    v = aa.STATE_VERSION
    ok, why = aa.apply(e, A, "PRICE clothing -5%", e.turn)
    assert ok, why
    assert aa.STATE_VERSION == v + 1                              # an order changed the city ...
    turns["n"] = 0
    aa.options(e, B)
    assert turns["n"] == first                                    # ... so the baseline is run afresh


def test_a_change_outside_the_gates_gives_a_fresh_table(world):
    """A player route or a host can set an override without an order: the cache must see it (QA, PR #32, 1)."""
    e, aa = world
    before = aa.options(e, A)
    v = aa.STATE_VERSION
    rival = next(b for x in e.agents if x.name != A and not x.bankrupt for b in x.buildings
                 if b.building_type == "workshop" and getattr(b.chain, "finished", None) == "clothing")
    rival.player_price_targets["clothing"] = 1.0                 # what a player route or a host override does
    assert aa.STATE_VERSION == v                                  # no order passed ...
    after = aa.options(e, A)
    aa._PROJ.update(key=None, blob=None, base=None)
    fresh = aa.options(e, A)
    assert after == fresh and after != before                     # ... and still the table is the city's as it is now


def test_an_order_moves_the_state_version_and_a_standing_hold_does_not(world):
    e, aa = world
    aa.PERSISTENT_HOUSES = {A}
    v = aa.STATE_VERSION
    assert aa.apply(e, A, "HOLD", e.turn)[0] and aa.STATE_VERSION == v
    assert aa.apply(e, A, "PRICE clothing -5%", e.turn)[0] and aa.STATE_VERSION == v + 1


@pytest.mark.slow
def test_worker_processes_give_the_same_table(world, monkeypatch):
    e, aa = world
    here = aa.options(e, A)
    aa._PROJ.update(key=None, blob=None, base=None)
    monkeypatch.setenv("CEREBRO_OPTIONS_WORKERS", "2")
    try:
        assert aa.options(e, A) == here
    finally:
        if aa._POOL["pool"] is not None:
            aa._POOL["pool"].shutdown()
            aa._POOL.update(pool=None, n=0)


def test_politics_wakes_a_house_and_the_governor(world):
    e, aa = world
    from c1600.brain import cerebro_cartagena as c
    aa._find_agent(e, A).gold = 5000.0
    aa._find_agent(e, B).gold = 5000.0
    e.politics.lend(e.turn, A, B, 100.0, 0.05, e.turn + 2, "offer", None)
    e.cabildo.seats = {C: "alcalde", A: "regidor"}
    aa.PERSISTENT_HOUSES = {A, B, C}                              # model-driven: the rules do not vote for them
    lo, _hi = aa._price_bounds("cloth")
    aa.apply(e, C, "TASA cloth {}".format(lo + 1), e.turn)
    aa.apply_order(e, A, {"verb": "GIFT", "house": aa.GOVERNOR, "amount": 50}, e.turn)
    tl = e.run_turn()
    news_b = c.politics_news(tl, B)
    assert any("falls due" in x for x in news_b)
    assert any("motion in the Cabildo awaits your vote" in x for x in c.politics_news(tl, A))
    assert any("gift" in x for x in c.politics_news(tl, aa.GOVERNOR))
    quiet = [a.name for a in e.agents if a.name not in (A, B, C) and not a.bankrupt][0]
    assert c.politics_news(tl, quiet) == [] or all("election" in x for x in c.politics_news(tl, quiet))


@pytest.mark.slow
def test_a_debt_falling_due_wakes_a_resting_cast_house(monkeypatch):
    """Only the political news can wake B here: every other reason is switched off once it has an order (QA, PR #32, 3)."""
    from c1600.brain import cerebro_cartagena as c
    from c1600.brain.house_memory import HouseMemory
    from c1600.orders import agent_actions as aa
    real = HouseMemory.wake_reasons
    monkeypatch.setattr(HouseMemory, "wake_reasons",
                        lambda self, turn, every=3: real(self, turn, every) if not self.orders else [])
    calls = []
    def cap(p, m, schema=None):
        calls.append(p)
        return json.dumps({"plan": "x", "avoid": "x", "orders": [{"verb": "HOLD"}], "messages": [], "expect": None,
                           "mood": "calculador", "say": "Espero."})
    monkeypatch.setitem(c.PROVIDER_CALLS, "cap", cap)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    aa.PERSISTENT_HOUSES = {B}
    try:
        b = c.Cerebro(provider="cap", background=False, cast=[B], governor_every=0)
        aa.wire(b, e, c.GOOD_ES)
        b.submit(e.run_turn())
        assert len(calls) == 1                                    # the first turn: no order yet
        aa._find_agent(e, A).gold = 5000.0
        e.politics.lend(e.turn, A, B, 100.0, 0.05, e.turn + 4, "offer", None)
        due = e.turn + 4
        woke = []
        for _ in range(5):
            n = len(calls)
            tl = e.run_turn()
            b.submit(tl)
            if len(calls) > n:
                assert "falls due" in calls[-1] or "have declared for the Cabildo" in calls[-1], tl["turn"]    # nothing else wakes it
                if "falls due" in calls[-1]:
                    woke.append(tl["turn"])
        assert woke and all(t in (due - 1, due) for t in woke), woke                 # the debt wakes it then, and only then
        assert any("falls due" in p for p in calls[1:])
    finally:
        aa.PERSISTENT_HOUSES = set()


@pytest.mark.slow
def test_a_cast_house_rests_until_something_touches_it(monkeypatch):
    from c1600.brain import cerebro_cartagena as c
    from c1600.orders import agent_actions as aa
    calls = []
    def cap(p, m, schema=None):
        calls.append(p)
        return json.dumps({"plan": "x", "avoid": "x", "orders": [{"verb": "HOLD"}], "messages": [], "expect": None,
                           "mood": "calculador", "say": "Espero."})
    monkeypatch.setitem(c.PROVIDER_CALLS, "cap", cap)            # removed again when the test ends
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    aa.PERSISTENT_HOUSES = {A}
    try:
        b = c.Cerebro(provider="cap", background=False, cast=[A], governor_every=0)
        aa.wire(b, e, c.GOOD_ES)
        assert b.decide_every == int(os.environ.get("CEREBRO_DECIDE_EVERY", "8"))
        for _ in range(10):
            b.submit(e.run_turn())
        st = b.stats
        assert st["cast_turns_rested"] >= 3 and st["woken_by_event"] + st["woken_by_checkin"] + 1 == len(calls)
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_cancelling_a_player_contract_gives_a_fresh_table(tmp_path):
    """A contract taken back outside the gates (a host or a tool calling the method): the player's books are in
    the fingerprint (QA, PR #35, 1). The route itself passes player_gates.cancel since 2026-12-07."""
    from c1600.orders import agent_actions as aa
    aa.DECISIONS_FILE = str(tmp_path / "decisions.jsonl")
    aa._PROJ.update(key=None, blob=None, base=None)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", "hacendado")
    seller = aa._find_agent(e, A)
    c = p.add_contract("clothing", seller.id, seller.name, 20, 10.0)
    for _ in range(3):
        e.run_turn()
    before = aa.options(e, A)
    v = aa.STATE_VERSION
    assert p.cancel_contract(c["id"]) and aa.STATE_VERSION == v
    after = aa.options(e, A)
    aa._PROJ.update(key=None, blob=None, base=None)
    assert after == aa.options(e, A) and after != before


def test_the_fingerprint_sees_the_players_orders_routes_and_ships():
    """Walter's trace (2026-12-07): ships, routes, standing orders and live buy orders change outside the gates."""
    from c1600.orders import agent_actions as aa
    from c1600.systems.market import BuyOrder
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", "hacendado")
    e.run_turn()
    f0 = aa._fingerprint(e)
    assert aa._fingerprint(e) == f0                               # nothing changed: the same key
    p.ships.append({"id": 99, "status": "port"})
    f1 = aa._fingerprint(e)
    assert f1 != f0
    p.routes.append({"id": 7, "good": "cloth"})
    f2 = aa._fingerprint(e)
    assert f2 != f1
    e.market.buy_orders.append(BuyOrder(buyer_id=-1, buyer_name="Don Diego", good="cloth", quantity=5.0, max_price=3.0))
    f3 = aa._fingerprint(e)
    assert f3 != f2
    p.set_sell_floor("cloth", 10.0, 4.0)                          # set and taken back by the methods, outside the gates
    assert aa._fingerprint(e) != f3
    p.cancel_sell_floor("cloth")
    assert aa._fingerprint(e) == f3                               # back as it was: the same key
    from c1600.houses.player import StandingBuyOrder
    p._standing_buys.append(StandingBuyOrder("cloth", 5.0, 3.0))  # the standing half of a buy order alone
    assert aa._fingerprint(e) != f3
