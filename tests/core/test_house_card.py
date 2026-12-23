# -*- coding: utf-8 -*-
"""A house's public card (ruling A29 (2); the engine half only, under A31 (1): the single-pass page is frozen and
shows none of it; the agent loop reads the cards from the turn log).

Two parts: the engine writes what the house makes, what its works take and what it holds, which cannot be false and
names no private figure (A32); the house writes one line on what it seeks (SEEK), never checked against the books,
and every line is kept with its turn."""
import os, pickle, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest                                                                 # noqa: E402

from c1600.sim import config                                                  # noqa: E402
from c1600.sim.engine import SimEngine                                        # noqa: E402
from c1600.orders import agent_actions as aa                                  # noqa: E402
from c1600.systems import cards, obras                                        # noqa: E402


@pytest.fixture(autouse=True)
def _clean_orders():
    saved = (dict(aa._overrides), set(aa.PERSISTENT_HOUSES))
    yield
    aa._overrides.clear(); aa._overrides.update(saved[0])
    aa.PERSISTENT_HOUSES = saved[1]


def _city():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    return e


def _house_with(e, n=1):
    """A live house with at least n buildings, one of them a mill or a workshop if there is one."""
    houses = [a for a in e.agents if not a.bankrupt and len(getattr(a, "buildings", None) or []) >= n]
    return next((a for a in houses if any(obras.kind_of(b) in ("mill", "workshop") for b in a.buildings)), houses[0])


# ------------------------------------------------------------------ the engine's part
def test_the_engine_part_is_written_from_the_buildings_and_names_no_private_figure():
    e = _city()
    a = _house_with(e, 2)
    card = cards.engine_part(a)
    assert set(card) == {"makes", "takes", "holds"}, "no cash, no stock, no worth: they are private (A32)"
    assert [(h["kind"], h["name"], h["condition"]) for h in card["holds"]] == \
           [(obras.kind_of(b), obras.place_of(b), obras.condition_of(b)) for b in a.buildings]
    made = {aa._output_good(b) for b in a.buildings if aa._output_good(b)}
    taken = {aa._input_good(b) for b in a.buildings if aa._input_good(b)}
    assert card["makes"] == sorted(made) and card["takes"] == sorted(taken)


def test_a_ruin_is_held_but_makes_and_takes_nothing():
    e = _city()
    a = _house_with(e)
    for b in a.buildings:
        b.condition = "razed"
    card = cards.engine_part(a)
    assert card["makes"] == [] and card["takes"] == []
    assert [h["condition"] for h in card["holds"]] == ["razed"] * len(a.buildings)
    a.buildings[0].condition = "damaged"
    assert cards.engine_part(a)["makes"] == sorted({g for g in [aa._output_good(a.buildings[0])] if g})


def test_every_live_house_has_a_card_in_the_turn_log_and_a_failed_one_none():
    e = _city()
    tl = e.run_turn()
    assert set(tl["cards"]["cards"]) == {a.name for a in e.agents if not a.bankrupt}
    gone = _house_with(e)
    gone.bankrupt = True                          # as the engine marks a ruin, before the turn's log is written
    assert gone.name not in cards.book(e).snapshot(e.agents)["cards"]
    some = next(iter(tl["cards"]["cards"].values()))
    assert some["seeks"] is None and some["seeks_since"] is None, "a house that wrote no line has none"


# ------------------------------------------------------------------ the house's part: SEEK
def test_seek_writes_the_house_line_and_the_card_shows_it_from_that_turn():
    e = _city()
    a = _house_with(e)
    given = e.turn                                # the turn the order is given, as every order is recorded
    ok, msg = aa.apply(e, a.name, "SEEK socios para el lienzo, pago al contado", given)
    assert ok, msg
    assert aa.last_decision["order"] == {"verb": "SEEK", "text": "socios para el lienzo, pago al contado"}
    assert aa.last_decision["gate"] == "passed"
    tl = e.run_turn()
    card = tl["cards"]["cards"][a.name]
    assert (card["seeks"], card["seeks_since"]) == ("socios para el lienzo, pago al contado", given)
    assert tl["cards"]["events"] == [{"turn": given, "house": a.name, "text": card["seeks"]}]
    assert e.run_turn()["cards"]["events"] == [], "a line is an event once, on the turn it is written"
    assert e.log[-1]["cards"]["cards"][a.name]["seeks"] == card["seeks"], "it stands until the next"


def test_the_text_and_json_forms_are_one_order():
    act = aa.parse_action('SEEK "azúcar en grano, cien arrobas"')
    assert act == {"verb": "SEEK", "text": "azúcar en grano, cien arrobas"}
    assert aa.order_from_json({"verb": "SEEK", "text": " azúcar en grano, cien arrobas "}) == (act, "")
    assert aa.parse_action(aa.order_text(act)) == act
    assert aa.parse_action("SEEK") is None
    assert aa.order_from_json({"verb": "SEEK"})[0] is None
    assert aa.order_from_json({"verb": "SEEK", "text": 7})[0] is None


def test_one_line_a_turn_and_never_an_empty_one():
    e = _city()
    a = _house_with(e)
    assert aa.apply(e, a.name, "SEEK primero", e.turn)[0]
    ok, _ = aa.apply(e, a.name, "SEEK segundo", e.turn)
    assert not ok and aa.last_decision["gate"] == "rate"
    res = aa.apply_orders(e, a.name, [{"verb": "SEEK", "text": "   "}], e.turn + 1)
    assert not res[0]["applied"] and res[0]["gate"] == "shape"
    ok, why, gate = cards.book(e).write(a.name, "\x00 \n ", e.turn + 1)
    assert (ok, gate) == (False, "shape")
    assert cards.book(e).seeks(a.name)["text"] == "primero"


def test_the_line_is_cleaned_as_a_letter_and_cut_to_its_length():
    e = _city()
    a = _house_with(e)
    long = 'busco "socios"\n\ny    crédito ' + "x" * 400
    assert aa.apply_orders(e, a.name, [{"verb": "SEEK", "text": long}], e.turn)[0]["applied"]
    line = cards.book(e).seeks(a.name)["text"]
    assert len(line) <= config.CARD_SEEK_MAX_CHARS
    assert line.startswith("busco 'socios' y crédito x") and "\n" not in line and '"' not in line


def test_a_line_is_never_checked_against_the_books():
    """Lying is a legal move (INTEL_AND_LIES.md): a line about a good the house neither makes nor uses passes."""
    e = _city()
    a = _house_with(e)
    ok, _ = aa.apply(e, a.name, "SEEK vendo plata del Potosí, mil marcos, a precio de amigo", e.turn)
    assert ok


def test_the_governor_and_a_failed_house_write_no_line():
    e = _city()
    assert not aa.apply(e, aa.GOVERNOR, "SEEK paz", e.turn)[0]
    a = _house_with(e)
    a.bankrupt = True
    assert not aa.apply(e, a.name, "SEEK crédito", e.turn)[0]
    assert cards.book(e).lines == {}


def test_every_line_is_kept_with_its_turn_up_to_the_book_cap():
    b = cards.CardBook()
    for t in range(config.BOOK_MAX_ENTRIES + 5):
        assert b.write("Casa Aguirre", "línea {}".format(t), t)[0]
    kept = b.lines_of("Casa Aguirre")
    assert len(kept) == config.BOOK_MAX_ENTRIES
    assert kept[-1] == {"turn": config.BOOK_MAX_ENTRIES + 4, "text": "línea {}".format(config.BOOK_MAX_ENTRIES + 4)}
    assert b.seeks("Casa Aguirre") == kept[-1]
    kept[-1]["text"] = "changed"
    assert b.seeks("Casa Aguirre")["text"] != "changed", "lines_of and seeks give copies"


def test_the_snapshot_gives_copies():
    e = _city()
    a = _house_with(e)
    aa.apply(e, a.name, "SEEK crédito", e.turn)
    tl = e.run_turn()
    tl["cards"]["cards"][a.name]["holds"].clear()
    tl["cards"]["events"][0]["text"] = "changed"
    assert cards.book(e).seeks(a.name)["text"] == "crédito"
    assert cards.engine_part(a)["holds"]


def test_a_preview_writes_no_line():
    e = _city()
    a = _house_with(e)
    seen = aa.preview(e, a.name, [{"verb": "SEEK", "text": "crédito"}], e.turn)
    assert seen[0]["applied"]
    assert cards.book(e).lines == {} and cards.book(e).events == []


def test_a_world_saved_before_the_cards_gets_an_empty_book_and_the_book_is_saved():
    e = _city()
    a = _house_with(e)
    aa.apply(e, a.name, "SEEK crédito", e.turn)
    again = pickle.loads(pickle.dumps(e.cards))
    assert again.lines == e.cards.lines
    del e.cards                                   # as a world pickled before this change
    tl = e.run_turn()
    assert a.name in tl["cards"]["cards"] and tl["cards"]["cards"][a.name]["seeks"] is None


# ------------------------------------------------------------------ the page is unchanged
def test_seek_is_not_on_the_single_pass_page():
    """A31 (1): the page is frozen. SEEK is in the verb table (so the ontology and the parser know it) but not in a
    house's grammar nor among the orders open to it, from which the JSON schema is built; the loop offers it."""
    from c1600.brain import cerebro_cartagena as c
    words = lambda s: set(re.findall(r"\b([A-Z]{3,12})\b", s))
    assert "SEEK" in aa.VERBS and "SEEK" in words(c.action_grammar())
    assert "SEEK" not in words(c.action_grammar("house")) and "SEEK" not in words(c.action_grammar("governor"))
    e = _city()
    for a in e.agents[:10]:
        assert "SEEK" not in aa.orders_open(e, a.name)["verbs"]


def test_the_rule_houses_write_no_line():
    e = _city()
    for _ in range(4):
        tl = e.run_turn()
        assert tl["cards"]["events"] == []
    assert cards.book(e).lines == {}

