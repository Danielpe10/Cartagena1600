# -*- coding: utf-8 -*-
"""A house's public card (ruling A29 (2); the engine half only, under A31 (1): the single-pass page is frozen and
shows none of it; the agent loop reads the cards from the turn log).

Two parts: the engine writes what the house makes, what its works take and what it holds, which cannot be false and
names no private figure (A32); the house writes one line on what it seeks (SEEK), never checked against the books:
each line is an event in the turn log once, stamped with that log's turn, and the book keeps each house's latest
BOOK_MAX_ENTRIES."""
import os, pickle, sys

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
    assert all(set(h) == {"kind", "name", "good", "condition", "material"} for h in card["holds"]), "nor in a holding"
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
    numbers = []
    def walk(x):
        if isinstance(x, dict):
            [walk(v) for k, v in x.items() if k not in ("seeks_since", "turn")]
        elif isinstance(x, list):
            [walk(v) for v in x]
        elif isinstance(x, (int, float)) and not isinstance(x, bool):
            numbers.append(x)
    assert all(set(c) == {"makes", "takes", "holds", "seeks", "seeks_since"} for c in tl["cards"]["cards"].values()), \
        "each card has exactly its fields (QA round 2, N3)"
    walk(tl["cards"]["cards"])
    assert numbers == [], "a card carries no figure: nothing to read a cash or a stock from (A32)"
    assert set(tl["cards"]["cards"]) == {a.name for a in e.agents if not a.bankrupt}
    gone = _house_with(e)
    gone.bankrupt = True                          # as the engine marks a ruin, before the turn's log is written
    assert gone.name not in cards.book(e).snapshot(e.agents, e.turn)["cards"]
    some = next(iter(tl["cards"]["cards"].values()))
    assert some["seeks"] is None and some["seeks_since"] is None, "a house that wrote no line has none"


# ------------------------------------------------------------------ the house's part: SEEK
def test_seek_writes_the_house_line_and_the_card_shows_it_from_that_turn():
    e = _city()
    a = _house_with(e)
    given = e.turn                                # the decision record keeps the turn the order is given
    ok, msg = aa.apply(e, a.name, "SEEK socios para el lienzo, pago al contado", given)
    assert ok, msg
    assert aa.last_decision["turn"] == given
    assert cards.book(e).seeks(a.name) == {"turn": None, "text": "socios para el lienzo, pago al contado"}
    assert aa.last_decision["order"] == {"verb": "SEEK", "text": "socios para el lienzo, pago al contado"}
    assert aa.last_decision["gate"] == "passed"
    tl = e.run_turn()
    card = tl["cards"]["cards"][a.name]
    # stamped with the log it first appears in, as the guild's, the Cabildo's and the family's books (F9)
    assert (card["seeks"], card["seeks_since"]) == ("socios para el lienzo, pago al contado", tl["turn"])
    assert tl["cards"]["events"] == [{"turn": tl["turn"], "house": a.name, "text": card["seeks"]}]
    assert cards.book(e).lines_of(a.name) == [{"turn": tl["turn"], "given": given, "text": card["seeks"]}]
    assert e.run_turn()["cards"]["events"] == [], "a line is an event once, on the turn it is written"
    assert e.log[-1]["cards"]["cards"][a.name]["seeks"] == card["seeks"], "it stands until the next"


def test_the_text_and_json_forms_are_one_order():
    act = aa.parse_action('SEEK azúcar en grano, cien arrobas')
    assert act == {"verb": "SEEK", "text": "azúcar en grano, cien arrobas"}
    assert aa.order_from_json({"verb": "SEEK", "text": " azúcar en grano, cien arrobas "}) == (act, "")
    wrapped = aa.parse_action('SEEK "azúcar en grano, cien arrobas"')["text"]
    assert cards.clean_line(wrapped) == act["text"], "quotes that wrap the whole line come off when it is kept"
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


def test_control_and_format_characters_never_reach_a_card():
    e = _city()
    a = _house_with(e)
    res = aa.apply_orders(e, a.name, [{"verb": "SEEK", "text": "\x01\x02\x03\u202e"}], e.turn)
    assert not res[0]["applied"] and res[0]["gate"] == "shape", "a line of control characters is no line"
    assert aa.apply_orders(e, a.name, [{"verb": "SEEK", "text": "\x1bcrédito\u202e barato\u200b"}], e.turn)[0]["applied"]
    assert cards.book(e).seeks(a.name)["text"] == "crédito barato"
    assert cards.clean_line('"crédito"') == cards.clean_line("crédito") == cards.clean_line(aa.parse_action('SEEK "crédito"')["text"])


def test_a_quote_inside_the_line_is_kept():
    """Only a pair that wraps the whole line comes off (QA round 2, N1)."""
    assert cards.clean_line("busco 'socios'") == "busco 'socios'"
    assert cards.clean_line('"crédito" barato') == "'crédito' barato"
    assert cards.clean_line("'busco 'socios''") == "busco 'socios'"
    assert cards.clean_line("'") == "'" and cards.clean_line("''") == ""
    e = _city()
    a = _house_with(e)
    assert aa.apply(e, a.name, "SEEK busco 'socios'", e.turn)[0]
    assert cards.book(e).seeks(a.name)["text"] == "busco 'socios'"


def test_a_lone_surrogate_never_reaches_a_card_or_the_log():
    """A lone surrogate is valid JSON but cannot be written as UTF-8: on a card it would break every later turn
    log (QA round 2, N2)."""
    import json
    e = _city()
    a = _house_with(e)
    res = aa.apply_orders(e, a.name, [{"verb": "SEEK", "text": "crédito\ud800 barato\ue000"}], e.turn)
    assert res[0]["applied"]
    assert cards.book(e).seeks(a.name)["text"] == "crédito barato"
    assert not aa.apply_orders(e, a.name, [{"verb": "SEEK", "text": "\ud800"}], e.turn + 1)[0]["applied"]
    json.dumps(e.run_turn()["cards"], ensure_ascii=False).encode("utf-8")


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
    last = config.BOOK_MAX_ENTRIES + 4
    assert kept[-1] == {"turn": None, "given": last, "text": "línea {}".format(last)}, "not yet in a log"
    snap = b.snapshot([], last + 1)
    assert len(snap["events"]) == config.BOOK_MAX_ENTRIES + 5, "every line is an event once, even those past the cap"
    kept = b.lines_of("Casa Aguirre")
    assert kept[-1]["turn"] == last + 1 and b.seeks("Casa Aguirre") == {"turn": last + 1, "text": kept[-1]["text"]}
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


def test_a_save_and_load_keep_the_lines_and_the_line_not_yet_in_a_log():
    from c1600.sim import worldstate
    e = _city()
    a = _house_with(e)
    aa.apply(e, a.name, "SEEK crédito", e.turn)
    e.run_turn()
    aa.apply(e, a.name, "SEEK socios", e.turn)                   # given, not yet in a log
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "logs",
                        "_test_house_card.sav")                   # logs/ is git-ignored; no temp folder on this machine
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        worldstate.save(e, path)
        back = worldstate.load(path)
    finally:
        if os.path.exists(path):
            os.remove(path)
    assert back.cards.lines == e.cards.lines
    tl = back.run_turn()
    assert tl["cards"]["events"] == [{"turn": tl["turn"], "house": a.name, "text": "socios"}]
    assert tl["cards"]["cards"][a.name]["seeks"] == "socios"


def test_a_preview_of_a_world_saved_before_the_cards_writes_no_line():
    e = _city()
    a = _house_with(e)
    del e.cards
    assert aa.preview(e, a.name, [{"verb": "SEEK", "text": "crédito"}], e.turn)[0]["applied"]
    assert e.run_turn()["cards"]["cards"][a.name]["seeks"] is None


def test_the_rule_houses_write_no_line():
    e = _city()
    for _ in range(4):
        tl = e.run_turn()
        assert tl["cards"]["events"] == []
    assert cards.book(e).lines == {}



def test_a_line_written_on_a_copy_of_the_city_stays_on_the_copy():
    """The loop's look-ahead carries orders out on a copy (agent_actions._clone, a pickle of the city): a SEEK there
    is the copy's, never the city's (the agent-loop session, 2026-12-23)."""
    e = _city()
    a = _house_with(e)
    twin = aa._clone(e, aa.OPTIONS_HORIZON)
    assert aa._apply_act(twin, a.name, "SEEK crédito", {"verb": "SEEK", "text": "crédito"}, twin.turn)[0]
    assert cards.book(twin).seeks(a.name)["text"] == "crédito"
    assert cards.book(e).lines == {} and e.run_turn()["cards"]["cards"][a.name]["seeks"] is None
