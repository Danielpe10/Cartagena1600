"""The agent loop's tools (c1600/brain/loop_tools.py, step L1 of docs/agents/AGENT_LOOP_DESIGN.md; ruling A31), each
tested alone: the read tools answer from the play's books up to the turn the house was woken on; no tool shows another
house's books; check and project go through the hooks and leave the city and the books as they were; a bad call
comes back as an error, never an exception."""
import json
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.brain import books as books_mod
from c1600.brain.loop_tools import Desk
from c1600.orders import agent_actions as aa
from c1600.sim.engine import SimEngine

A = "Casa Aguirre"


@pytest.fixture(scope="module")
def play(_session_logs):
    """Seed 1700, 1600 scenario, 8 turns, its books, and four orders from Casa Aguirre on turns 3, 5 and 6. The
    decision record goes to the session's folder here too: a module's fixture runs before conftest's redirect (QA
    2026-12-21 round 2, C)."""
    aa.PERSISTENT_HOUSES = set()
    record = aa.DECISIONS_FILE
    aa.DECISIONS_FILE = str(_session_logs / "decisions.jsonl")
    before = list(aa.DECISION_LISTENERS)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    b = books_mod.Books(":memory:", e.seed, e.scenario).attach(e)
    given = {3: [{"verb": "PRICE", "good": "clothing", "pct": -5}], 5: [{"verb": "PRICE", "good": "rum", "pct": -5}],
             6: [{"verb": "PRICE", "good": "clothing", "pct": 3}, {"verb": "HIRE", "n": 3, "where": "workshop"}]}
    for _ in range(8):
        tl = e.run_turn()
        b.write_turn(tl, e.market.last_price)
        if e.turn in given:
            aa.apply_orders(e, A, given[e.turn], e.turn)
    hooks = types.SimpleNamespace()
    from c1600.brain import cerebro_cartagena as cb
    aa.wire(hooks, e, cb.GOOD_ES)              # as the live hosts wire them: goods may be named in Spanish (QA round 4, 1)
    aa.DECISIONS_FILE = record
    yield e, b, hooks
    b.close()
    aa.DECISION_LISTENERS[:] = before
    aa.PERSISTENT_HOUSES = set()


def _city(e):
    """What a look must not move: every house's cash and stock, the ledger, the generator, the gates' tables and
    flags, the state version and the decision record (QA round 2, D)."""
    size = os.path.getsize(aa.DECISIONS_FILE) if os.path.exists(aa.DECISIONS_FILE) else 0
    return ([(a.name, round(a.gold, 6), sorted((g, round(q, 6)) for g, q in a.inventory.items())) for a in e.agents],
            json.dumps(e.ledger.__dict__, default=str, sort_keys=True)[:20000], e.rng.getstate(), dict(aa._overrides),
            set(aa.PERSISTENT_HOUSES), aa._DRY, aa._ON_COPY, aa.STATE_VERSION, size)


@pytest.fixture(autouse=True)
def _the_city_stays(play):
    """Every test here leaves the city as it found it, so a flag or a table left set fails the test that left it."""
    before = _city(play[0])
    yield
    assert _city(play[0]) == before
    assert not aa._DRY and not aa._ON_COPY


def _desk(play, turn=None, hooks=True):
    e, b, h = play
    return Desk(A, e.turn if turn is None else turn, b, h.on_preview if hooks else None, h.on_project if hooks else None)


def test_books_gives_the_house_its_own_figures_and_goods_up_to_its_turn(play):
    e, b, _ = play
    got = _desk(play).call("books", {"figures": ["cash", "worth", "sold", "price"], "turns": 4})
    assert got["turns"] == [5, 6, 7, 8]
    want = b.query("SELECT cash, worth FROM house_turn WHERE house = ? AND turn BETWEEN 5 AND 8 ORDER BY turn", (A,))
    assert got["cash"] == [round(c, 2) for c, _ in want] and got["worth"] == [round(w, 2) for _, w in want]
    assert "clothing" in got["goods"] and len(got["goods"]["clothing"]["sold"]) == 4
    assert "hands" not in got and "made" not in got["goods"]["clothing"]          # only what was asked
    early = _desk(play, turn=4).call("books", {"figures": ["cash"], "turns": 20})
    assert early["turns"] == [1, 2, 3, 4], "a house woken at turn 4 reads nothing after it"


def test_orders_answers_how_many_price_cuts_in_one_count(play):
    """The audit's worst question (39% right on the page): the tool gives one count, by what it counts."""
    got = _desk(play).call("orders", {"kind": "PRICE"})
    assert (got["given"], got["passed"], got["refused"]) == (3, 2, 1)
    assert (got["cuts_passed"], got["raises_passed"]) == (1, 1)
    refused = [r for r in got["rows"] if not r["passed"]]
    assert refused[0]["turn"] == 5 and refused[0]["answer"]                         # the reason whole
    late = _desk(play).call("orders", {"kind": "ALL", "since": 6})["rows"]   # the rules play stands it for the Cabildo too
    assert {"PRICE clothing +3%", "HIRE 3 workshop"} <= {r["order"] for r in late} and min(r["turn"] for r in late) == 6
    assert _desk(play, turn=4).call("orders", {"kind": "PRICE"})["given"] == 1


def test_market_shows_the_plaza_and_its_sellers(play):
    e, b, _ = play
    got = _desk(play).call("market", {"good": "clothing", "turns": 3})
    assert got["turns"] == [6, 7, 8] and len(got["price"]) == 3
    assert sum(s["sold"] for s in got["sellers"]) == pytest.approx(sum(got["sold"]), abs=0.05)
    assert "error" in _desk(play).call("market", {"good": "nothing at all"})


def test_house_shows_another_house_as_the_city_sees_it(play):
    d = _desk(play)
    got = d.call("house", {"name": "Compañía de Algodón"})
    assert set(got) <= {"name", "failed", "buildings", "sells_last_5_turns", "asks", "cabildo", "letters_with_you"}
    assert got["buildings"] and all(set(x) == {"kind", "chain", "state"} for x in got["buildings"])
    assert "error" in d.call("house", {"name": A}) and "error" in d.call("house", {"name": "Casa de Nadie"})


def test_no_tool_shows_another_house_its_books(play):
    """Ruling A31 (5): every tool, with every value its schema allows, and no rival's cash or worth in the answer."""
    e, b, _ = play
    d = _desk(play)
    secret = set()
    for house, cash, worth in b.query("SELECT house, cash, worth FROM house_turn WHERE house != ?", (A,)):
        for v in (cash, worth):
            if v and v > 100:                              # to the cent, and to the whole peso (QA round 2, D)
                secret.update(("{:.2f}".format(v).rstrip("0").rstrip("."), "{:.0f}".format(v)))
    seen = []
    for t in d.definitions():
        props = t["input_schema"]["properties"]
        if t["name"] in ("check", "project", "books"):
            continue                                       # their own house only: no argument names another
        key = next(iter(props))
        values = props[key].get("enum") or (props[key].get("items") or {}).get("enum") or []
        for v in values:
            seen.append(json.dumps(d.call(t["name"], {key: v}), ensure_ascii=False))
    text = "\n".join(seen)
    import re                                              # a figure on its own, not the head of another (689 in 689.6)
    leaked = [s for s in secret if re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d.])', text)]
    assert len(seen) > 50 and not leaked


def test_rules_reads_the_verb_table(play):
    got = _desk(play).call("rules", {"verb": "hire"})
    assert got["verb"] == "HIRE" and got["limits"] == aa.VERBS["HIRE"]["limit"]
    assert "error" in _desk(play).call("rules", {"verb": "CONQUER"})


def test_check_and_project_leave_the_city_and_the_books_as_they_were(play):
    e, b, _ = play
    d = _desk(play)
    print_before = aa._fingerprint(e)
    rows_before = b.query("SELECT COUNT(*) FROM orders")[0][0]
    got = d.call("check", {"orders": [{"verb": "PRICE", "good": "clothing", "pct": -5}, {"verb": "PRICE", "good": "rum", "pct": -5}]})
    assert [r["passed"] for r in got["results"]] == [True, False] and got["results"][1]["answer"]
    p = d.call("project", {"orders": [{"verb": "HIRE", "n": 3, "where": "workshop"}, {"verb": "PRICE", "good": "rum", "pct": -5}],
                           "turns": 9})
    assert p["turns"] == 3, "never further than 3 turns"
    assert set(p["change_nothing"]) == {"cash", "worth", "hands", "goods"} and "clothing" in p["with_orders"]["goods"]
    assert p["difference"] == {k: round(p["with_orders"][k] - p["change_nothing"][k], 1) for k in ("cash", "worth")}
    assert [r["order"] for r in p["refused"]] == ["PRICE rum -5%"]
    nothing = d.call("project", {"orders": []})
    assert nothing["difference"] == {"cash": 0.0, "worth": 0.0}
    assert aa._fingerprint(e) == print_before and b.query("SELECT COUNT(*) FROM orders")[0][0] == rows_before
    assert not aa._DRY


def test_a_bad_call_comes_back_as_an_error_and_a_desk_without_hooks_has_no_look_ahead(play):
    d = _desk(play)
    for name, args in (("steal", {}), ("books", {"figures": ["gold"]}), ("books", {"figure": ["cash"]}),
                       ("orders", {"kind": "PILLAGE"}), ("market", "clothing"), ("check", {"orders": []})):
        assert "error" in d.call(name, args)
    bare = _desk(play, hooks=False)
    assert {t["name"] for t in bare.definitions()} == {"books", "orders", "market", "house", "rules", "affairs"}
    assert "error" in bare.call("project", {"orders": []})


def test_the_tools_are_described_in_a_bounded_and_narrowed_schema(play):
    e, b, _ = play
    defs = _desk(play).definitions()
    assert [t["name"] for t in defs] == ["books", "orders", "market", "house", "rules", "affairs", "check", "project"]
    by = {t["name"]: t for t in defs}
    # the same for every house (a provider's cache matches on the prefix, and the tools come first in it): the
    # house's own name is in the list, and `house` answers it with an error
    other = Desk("Obraje de Getsemaní", e.turn, b, lambda *a: [], lambda *a: {}, {"type": "object", "properties": {"x": {}}})
    assert other.definitions() == defs
    # an order in check and project names only its verb in the schema, the same for every house, and leaves its other
    # fields open: the local server builds a grammar from the schema and takes a missing additionalProperties as
    # false, which would let the model send no more than {"verb": ...} (QA, 2026-12-23)
    for name in ("check", "project"):
        item = by[name]["input_schema"]["properties"]["orders"]["items"]
        assert item["required"] == ["verb"] and item.get("additionalProperties") is True, name
    assert A in by["house"]["input_schema"]["properties"]["name"]["enum"] and "error" in _desk(play).call("house", {"name": A})
    assert "clothing" in by["market"]["input_schema"]["properties"]["good"]["enum"]
    size = len(json.dumps(defs, ensure_ascii=False))
    assert size < 9000, "the tool definitions travel with every look: {} characters".format(size)


def test_project_carries_the_orders_out_on_the_copy_and_leaves_the_city_alone(play):
    """A GIFT projects as the pesos it costs (QA 2026-12-21, loop-tools F2: run dry it cost nothing), and the city,
    its ledger, its generator and the gates' tables are as they were (F8)."""
    e, b, _ = play
    before, rows = _city(e), b.query("SELECT COUNT(*) FROM orders")[0][0]
    got = aa.project(e, A, [{"verb": "GIFT", "house": aa.GOVERNOR, "amount": 50}], 3)
    assert [r["order"] for r in got["orders"]] == ["GIFT {} 50".format(aa.GOVERNOR)], got
    assert got["difference"]["cash"] == pytest.approx(-50, abs=15), "the gift's pesos are gone on the copy"
    assert _city(e) == before and b.query("SELECT COUNT(*) FROM orders")[0][0] == rows


def test_project_keeps_the_options_table_true(play):
    """A project leaves options() reading what it reads alone (F1); project keeps its own "change nothing" runs, so
    neither a full nor a shorter look throws away or replaces the options table's state (F7)."""
    e, _, _ = play
    aa._PROJ.update(key=None, blob=None, base=None, live={})
    alone = aa.options(e, A)
    key, base = aa._PROJ["key"], aa._PROJ["base"]
    aa.project(e, A, [], aa.OPTIONS_HORIZON)
    aa.project(e, A, [], 1)
    assert aa._PROJ["key"] == key and aa._PROJ["base"] is base, "the options' state is kept"
    assert set(aa._PROJ["live"]) == {aa.OPTIONS_HORIZON, 1}
    assert aa.options(e, A) == alone


def test_the_desk_never_raises(play, monkeypatch):
    d = _desk(play)
    assert "error" in d.call(["books"], {}) and "error" in d.call({"a": 1}, {})
    bad = d.call("project", {"orders": [{"verb": "PRICE", "good": ["clothing"], "pct": -5}]})
    assert bad["refused"] and bad["refused"][0]["why"], "a list for a good is refused with its reason, not raised"
    assert "error" in d.call("project", {"orders": [], "turns": "three"})
    assert "error" in d.call("project", {"orders": [], "turns": 0}) and "error" in d.call("project", {"orders": [], "turns": -2})
    assert "error" in d.call("project", {"orders": [], "rivals_follow": "no"})
    monkeypatch.setattr(Desk, "read_books", lambda self, **k: 1 / 0)
    assert "error" in d.call("books", {"figures": ["cash"]})


def test_project_carries_the_turns_out_so_an_answer_lands(play, monkeypatch):
    """On the copy the turns after the orders are carried out too: Obraje de Getsemaní accepts Casa Aguirre's offer of
    cloth there, and the projection moves (QA round 2, A: run dry, the offer was never answered and the difference was
    0)."""
    e, _, _ = play
    made = []
    clone = aa._clone
    monkeypatch.setattr(aa, "_clone", lambda sim, h: made.append(clone(sim, h)) or made[-1])
    # at the market's own price, so the answer does not hang on where cloth trades (main's E80/E81 moved it under 8.67)
    price = round(float(e.market.last_price["cloth"]), 2)
    offer = {"verb": "OFFER", "to": "Obraje de Getsemaní", "terms": {"verb": "SELL", "good": "cloth", "qty": 2, "price": price}}
    got = aa.project(e, A, [offer], 3)
    assert got["orders"] and got["difference"]["cash"] != 0, got
    mine = [m for m in made[-1].messages.log if m.get("from") == A and m.get("kind") == "OFFER"]
    assert mine and mine[-1].get("outcome") == "accepted"
    assert not any(m.get("from") == A and m.get("kind") == "OFFER" and m.get("turn") == e.turn for m in e.messages.log)


def test_change_nothing_is_played_as_the_orders_are(play, _session_logs):
    """Changing nothing projects to nothing for every house, in this city and in a later one: the "change nothing"
    run is played as the orders' run is, and kept for its own city only (QA round 3, finding 2)."""
    from c1600.sim import ledger as _ledger
    e = play[0]

    def all_zero(city):
        for a in city.agents:
            got = aa.project(city, a.name, [], 3)
            if "error" not in got:
                assert got["difference"] == {"cash": 0.0, "worth": 0.0}, (a.name, got["difference"])

    all_zero(e)
    kept = (aa.DECISIONS_FILE, aa.STATE_VERSION, _ledger.CURRENT)     # the later city's own turns are not this play's
    aa.DECISIONS_FILE = str(_session_logs / "later_city.jsonl")
    later = aa._clone(e, aa.OPTIONS_HORIZON)
    try:
        later.verbose = False
        later.run_turn(); later.run_turn()
        all_zero(later)
    finally:
        aa.DECISIONS_FILE, aa.STATE_VERSION = kept[0], kept[1]
        _ledger.use(kept[2])
        e._use_counters()


def test_house_hides_an_answer_given_after_the_desk_s_turn(play):
    """A letter answered after the house's turn shows no outcome yet (F4; QA round 2, D: no test caught it)."""
    e, b, _ = play
    other = "Compañía de Algodón"
    b.db.execute("INSERT INTO letters VALUES (?,?,?,?,?,?,?,?,?)", (99001, e.turn - 1, "OFFER", other, A, "{}", "", "accepted", e.turn + 1))
    b.db.execute("INSERT INTO letters VALUES (?,?,?,?,?,?,?,?,?)", (99002, e.turn - 1, "OFFER", other, A, "{}", "", "rejected", e.turn))
    try:
        seen = {(x["turn"], x["outcome"]) for x in _desk(play).call("house", {"name": other})["letters_with_you"]}
        assert (e.turn - 1, "") in seen and (e.turn - 1, "rejected") in seen and (e.turn - 1, "accepted") not in seen
    finally:
        b.db.execute("DELETE FROM letters WHERE id IN (99001, 99002)")


def test_an_order_that_reaches_another_house_costs_a_look(play):
    """Each order in check or project that reaches another house is a probe and costs a look; a call that would go
    past the looks left is refused whole and spends nothing (ruling A32: QA round 3's search for a rival's cash or
    stock is bounded by the decision's looks)."""
    d = _desk(play)
    rival = "Obraje de Getsemaní"
    borrow = lambda n: {"verb": "OFFER", "to": rival, "terms": {"verb": "BORROW", "amount": n, "rate": 5, "turns": 3}}
    assert d.probes_in([borrow(100), {"verb": "PRICE", "good": "clothing", "pct": -5}]) == 1
    assert d.probes_in([{"verb": "GIFT", "house": "el gobernador", "amount": 50}]) == 0     # an office, not a house
    assert d.probes_in([{"verb": "GIFT", "house": "obraje de getsemani", "amount": 50}]) == 1  # however it is spelt
    assert d.probes_in([{"verb": "ACCEPT", "ref": 7}, {"verb": "SPY", "to": rival}, {"verb": "VOTE", "house": A}]) == 2
    assert d.probes_in([{"verb": "OFFER"}]) == 0                                              # it names nobody
    spanish = {"verb": "OFFER", "to": "Hacienda San Marcos", "terms": {"verb": "BUY", "good": "algodón", "qty": 5, "price": 2}}
    assert d.probes_in([spanish]) == 1                    # a good the plain parse does not take is still a probe (QA r4, 1)
    own = Desk("Compañía de Algodón", d.turn, d.books)
    assert own.probes_in([{"verb": "VOTE", "house": "compania  de  algodon"}, {"kind": "SAY", "to": "Gobernador"}]) == 0
    both = [{"verb": "GIFT", "to": "El Gobernador", "house": rival, "amount": 100},            # the gates act on `house`
            {"verb": "DENOUNCE", "to": A, "house": rival},
            {"verb": "OFFER", "to": "El Gobernador", "terms": {"verb": "MARRY", "son_of": rival, "dowry": 10}}]
    assert d.probes_in(both) == 3, "any field naming a rival makes a probe (QA round 5, 1)"
    assert d.probes_in([{"verb": "GIFT", "house": "Casa  aguirre", "amount": 5}]) == 0        # its own name, spaced
    assert d.probes_in([{"verb": "SAY", "to": "El Gobernador", "claims": [{"about": rival, "fact": "GOLD"}]}]) == 1  # in a list
    new = {"verb": "GIFT", "house": "Casa Fundada Ayer", "amount": 5}       # a house the books do not know yet
    assert d.probes_in([new]) == 1, "a party the books do not know still costs a look: the count fails closed (round 6)"
    wed = {"verb": "OFFER", "to": "El Gobernador", "terms": {"verb": "MARRY", "son_of": "Casa Fundada Ayer", "dowry": 5}}
    assert d.probes_in([wed]) == 1, "son_of is a party's field too (QA round 7)"
    empty = Desk(A, d.turn, books_mod.Books(":memory:", 1, "x"))
    assert empty.probes_in([borrow(800), {"verb": "GIFT", "house": "El Gobernador", "amount": 5}]) == 1
    d.probe_room = 1
    assert "error" in d.call("check", {"orders": [borrow(800), spanish]}) and d.probe_room == 1   # refused: nothing spent
    d.probe_room, d.probes = 4, 0
    d.probe_room = 4
    for n in (800, 400, 200, 100):                     # QA's search: halve the loan until the gate says yes
        got = d.call("check", {"orders": [borrow(n)]})
        assert "results" in got and got["looks_spent_on_other_houses"] == 1
    assert d.probe_room == 0 and d.probes == 4
    refused = d.call("check", {"orders": [borrow(50)]})
    assert "error" in refused and "look" in refused["error"]
    assert "error" in d.call("project", {"orders": [borrow(50)], "turns": 1})
    assert "results" in d.call("check", {"orders": [{"verb": "PRICE", "good": "clothing", "pct": -5}]})   # its own side is free
    assert d.probes == 4
    unbounded = _desk(play)                            # a host without the loop sets no room: nothing is refused
    assert "results" in unbounded.call("check", {"orders": [borrow(50)] * 3}) and unbounded.probes == 3


def test_a_refused_deal_does_not_tell_the_other_house_s_stock(play):
    """A deal refused for want of goods says it was not enough, not how much the seller has (A32: a rival's stock is
    private, as its cash is; round 2's "Hacienda San Marcos sólo tiene 121 de raw cotton")."""
    e = play[0]
    seller, good, have = next((a, g, q) for a in e.agents if a.name != A
                              for b in aa._npc_buildings(a) for g in [aa._output_good(b)]
                              if g and (a.inventory.get(g) or 0) >= 2 for q in [a.inventory[g]])
    qty = round(have) + 1000
    offer = {"from": seller.name, "to": A, "terms": {"verb": "SELL", "good": good, "qty": qty, "price": float(e.market.last_price[good])}}
    ok, why = aa._execute_terms(e, offer, e.turn, lambda g: g.replace("_", " "))
    assert not ok and str(qty) in why, why
    assert "{:.0f}".format(have) not in why.replace(str(qty), ""), why


def test_a_check_or_projection_that_fails_spends_no_look(play):
    """A hook that raises asked nothing of anyone: the probe is given back (QA round 4, 3; round 5, 2)."""
    d = Desk(A, play[0].turn, play[1], lambda *a: 1 / 0, lambda *a: 1 / 0)
    d.probe_room = 2
    gift = {"verb": "GIFT", "house": "Obraje de Getsemaní", "amount": 5}
    for tool in ("check", "project"):
        got = d.call(tool, {"orders": [gift]})
        assert "error" in got and d.probe_room == 2 and d.probes == 0, tool


def test_the_affairs_tool_reads_the_lines_the_host_wrote_one_subject_at_a_time(play):
    e, b, _ = play
    d = Desk(A, e.turn, b, affairs={"intel": ["  You asked after the Obraje: its price is 9."], "petitions": []})
    assert d.call("affairs", {"subject": "intel"}) == {"subject": "intel", "lines": ["  You asked after the Obraje: its price is 9."]}
    assert d.call("affairs", {"subject": "petitions"})["note"] and d.call("affairs", {"subject": "household"})["lines"] == []
    assert "error" in d.call("affairs", {"subject": "gossip"})
    many = Desk(A, e.turn, b, affairs={"relations": ["line {}".format(i) for i in range(50)]}).call("affairs", {"subject": "relations"})
    assert len(many["lines"]) == 30 and many["more_not_shown"] == 20
