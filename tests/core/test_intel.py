"""Tests for intel.py: spying, claims, sold reports, audits, and the rule that lying is never refused."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.systems import intel
from c1600.systems.intel import IntelBook

ALIVE = {"Aguirre", "Algodón", "Obraje", "Cacao"}
BOOKS = {("Obraje", "STOCK", "cloth"): 12.0, ("Obraje", "PRICE", "cloth"): 27.0, ("Obraje", "GOLD", ""): 900.0,
         ("Cacao", "GOLD", ""): 5000.0}


def truth(name, fact, good):
    return BOOKS.get((name, fact, good))


def look(name):
    if name != "Obraje":
        return None
    return {"GOLD": 900.0, "STOCK": {"cloth": 12.0}, "PRICE": {"cloth": 27.0}}


def paid_ok(buyer, seller, amount, turn):
    return True, "ok"


def paid_no(buyer, seller, amount, turn):
    return False, "no tiene {:g} pesos".format(amount)


def test_a_true_claim_and_a_false_claim_are_both_accepted_and_both_checked():
    b = IntelBook()
    c1, g1, _ = b.claim(1, "Aguirre", "Algodón", "Obraje", "STOCK", "cloth", 12, truth, ALIVE)
    c2, g2, _ = b.claim(1, "Aguirre", "Algodón", "Obraje", "STOCK", "cloth", 40, truth, ALIVE)
    assert c1 and c2 and not g1 and not g2          # lying is a legal move
    assert c1["ok"] is True and c2["ok"] is False   # the book knows


def test_the_recipient_is_told_nothing_of_the_verdict_until_news_arrives():
    b = IntelBook()
    b.claim(1, "Aguirre", "Algodón", "Obraje", "STOCK", "cloth", 40, truth, ALIVE)
    snap = b.snapshot()
    assert all(e["kind"] == "CLAIM" and "ok" not in e and "was" not in e for e in snap["events"])
    assert b.reveal(2) == 0 and b.reveal(3) == 0     # INTEL_REVEAL_TURNS = 3 from turn 1
    assert b.reveal(4) == 1
    a = b.snapshot()["events"][0]
    assert a["kind"] == "AUDIT" and a["said"] == 40 and a["was"] == 12 and a["ok"] is False


def test_what_the_books_held_is_the_figure_of_the_turn_it_was_told_not_of_the_turn_it_is_read():
    b = IntelBook()
    b.claim(1, "Aguirre", "Algodón", "Obraje", "STOCK", "cloth", 12, truth, ALIVE)
    BOOKS[("Obraje", "STOCK", "cloth")] = 99.0       # the stock moves on
    try:
        b.reveal(4)
        a = b.snapshot()["audits"][0]
        assert a["was"] == 12.0 and a["ok"] is True
    finally:
        BOOKS[("Obraje", "STOCK", "cloth")] = 12.0


def test_tolerance_is_a_fifth_or_one_unit():
    assert intel.matches(13, 12) and intel.matches(0.5, 0) and not intel.matches(15, 12)
    assert intel.matches(1080, 900) and not intel.matches(1200, 900)


def test_an_unknown_figure_is_never_audited():
    b = IntelBook()
    c, _, _ = b.claim(1, "Aguirre", "Algodón", "Cacao", "STOCK", "cacao", 10, truth, ALIVE)   # no such figure
    assert c["ok"] is None
    b.reveal(9)
    assert b.snapshot()["audits"] == []


def test_the_gates_check_shape_standing_and_rate_but_never_truth():
    b = IntelBook()
    assert b.claim(1, "Aguirre", "Algodón", "Obraje", "HANDS", "", 5, truth, ALIVE)[1] == "shape"
    assert b.claim(1, "Aguirre", "Algodón", "Obraje", "STOCK", "", 5, truth, ALIVE)[1] == "shape"
    assert b.claim(1, "Aguirre", "Algodón", "Obraje", "GOLD", "", -3, truth, ALIVE)[1] == "shape"
    assert b.claim(1, "Aguirre", "Algodón", "Fantasma", "GOLD", "", 3, truth, ALIVE)[1] == "standing"
    assert b.claim(1, "Aguirre", "Obraje", "Obraje", "GOLD", "", 3, truth, ALIVE)[1] == "legality"
    for _ in range(3):
        assert b.claim(2, "Aguirre", "Algodón", "Obraje", "GOLD", "", 900, truth, ALIVE)[0]
    assert b.claim(2, "Aguirre", "Algodón", "Obraje", "GOLD", "", 900, truth, ALIVE)[1] == "rate"
    assert b.claim(3, "Aguirre", "Algodón", "Obraje", "GOLD", "", 900, truth, ALIVE)[0]      # a new turn


def test_a_claim_about_oneself_is_allowed_in_a_letter_but_not_for_sale():
    b = IntelBook()
    assert b.claim(1, "Obraje", "Algodón", "Obraje", "STOCK", "cloth", 500, truth, ALIVE)[0]   # "I have plenty"
    t = {"verb": "INTEL", "about": "Obraje", "fact": "STOCK", "good": "cloth", "value": 12, "price": 20}
    ok, gate, _ = b.sell(1, "Obraje", "Algodón", t, truth, ALIVE, paid_ok)
    assert not ok and gate == "legality"


def test_a_sold_report_is_paid_for_first_and_recorded_only_if_paid():
    b = IntelBook()
    t = {"verb": "INTEL", "about": "Obraje", "fact": "GOLD", "value": 5000, "price": 60}
    ok, gate, _ = b.sell(1, "Aguirre", "Algodón", t, truth, ALIVE, paid_no)
    assert not ok and gate == "means" and b.claims == [] and b.received == {}
    ok, gate, msg = b.sell(1, "Aguirre", "Algodón", t, truth, ALIVE, paid_ok)
    assert ok and len(b.claims) == 1 and b.claims[0]["channel"] == "INTEL" and b.claims[0]["price"] == 60
    assert b.claims[0]["ok"] is False                  # the seller lied about the cash
    assert b.received["Algodón"][0]["audited"] is False


def test_a_report_may_not_be_priced_beyond_the_cap():
    b = IntelBook()
    t = {"verb": "INTEL", "about": "Obraje", "fact": "GOLD", "value": 900, "price": 10_000}
    assert b.sell(1, "Aguirre", "Algodón", t, truth, ALIVE, paid_ok)[1] == "shape"


def test_a_house_that_pays_for_a_lie_is_shown_the_figures_and_the_price():
    b = IntelBook()
    t = {"verb": "INTEL", "about": "Obraje", "fact": "STOCK", "good": "cloth", "value": 40, "price": 50}
    b.sell(1, "Aguirre", "Algodón", t, truth, ALIVE, paid_ok)
    before = intel.lines_for(b.snapshot(), "Algodón")
    assert any("not yet checked" in l for l in before)
    b.reveal(4)
    after = intel.lines_for(b.snapshot(), "Algodón")
    text = "\n".join(after)
    assert "Aguirre told you Obraje held 40 of cloth (you paid 50); the books of that turn said 12." in text
    assert not any(w in text.lower() for w in ("lied", "liar", "false", "trust", "mintió"))     # figures, not verdicts
    assert intel.lines_for(b.snapshot(), "Aguirre") == []                                      # nobody else reads it


def test_spying_gives_true_figures_and_the_roll_does_not_touch_the_simulations_dice():
    import random
    random.seed(5)
    state = random.getstate()
    b = IntelBook(seed=1700)
    rep, gate, _ = b.spy(1, "Aguirre", "Obraje", look, ALIVE)
    assert rep["facts"]["GOLD"] == 900.0 and rep["facts"]["STOCK"] == {"cloth": 12.0}
    assert random.getstate() == state
    b2 = IntelBook(seed=1700)
    b2.spy(1, "Aguirre", "Obraje", look, ALIVE)
    assert b.snapshot()["events"][-1]["detected"] == b2.snapshot()["events"][-1]["detected"]   # deterministic


def test_spying_is_limited_by_turn_by_target_and_by_standing():
    b = IntelBook()
    assert b.spy(1, "Aguirre", "Obraje", look, ALIVE)[0]
    assert b.spy(1, "Aguirre", "Cacao", look, ALIVE)[1] == "rate"          # one inquiry a turn
    assert b.spy(2, "Aguirre", "Obraje", look, ALIVE)[1] == "rate"         # cooldown on the same target
    assert b.spy(4, "Aguirre", "Obraje", look, ALIVE)[0]
    assert b.spy(9, "Aguirre", "Aguirre", look, ALIVE)[1] == "standing"
    assert b.spy(9, "Aguirre", "Nadie", look, ALIVE)[1] == "standing"


def test_about_a_quarter_of_inquiries_are_found_out_over_many_turns():
    found, n = 0, 400
    b = IntelBook(seed=7)
    for t in range(n):
        b.spy(t * 10, "Aguirre", "Obraje", look, ALIVE)
        found += b.snapshot()["events"][-1]["detected"]
    assert 0.15 < found / n < 0.35


def test_only_a_found_inquiry_is_known_to_its_target_and_the_ledger():
    seen = {"kind": "SPY", "turn": 3, "by": "Aguirre", "target": "Obraje", "detected": True}
    hidden = dict(seen, detected=False)
    assert intel.relation_counts(hidden) is None
    assert intel.relation_counts(seen)[:3] == ("Aguirre", "Obraje", "spied_on")
    assert "Se supo que Aguirre" in intel.chronicle_lines([seen])[0]
    assert intel.chronicle_lines([hidden]) == []


def test_the_pair_ledger_counts_matches_and_misses_and_the_chronicle_tells_only_the_misses():
    good = {"kind": "AUDIT", "by": "Aguirre", "to": "Algodón", "about": "Obraje", "fact": "GOLD", "good": "", "said": 900, "was": 900, "ok": True}
    bad = dict(good, said=5000, ok=False)
    assert intel.relation_counts(good)[2] == "told_true" and intel.relation_counts(bad)[2] == "told_false"
    assert intel.chronicle_lines([good]) == []
    assert "5000 contra 900" in intel.chronicle_lines([bad])[0]
    parts = intel.intel_summary({"told_true": 3, "told_false": 2, "spied_on": 1}, {})
    assert parts[0] == "of 5 things it told you that were later checked, 3 matched the books and 2 did not"
    assert parts[1] == "it had your books looked into 1 time(s)"


def test_the_book_is_plain_data_and_stays_small():
    import json
    b = IntelBook()
    for t in range(200):
        b.claim(t, "Aguirre", "Algodón", "Obraje", "GOLD", "", 900, truth, ALIVE)
        b.reveal(t)
        b.snapshot()
    assert len(b.claims) <= 400 and len(b.audits) <= 60 and len(b.received["Algodón"]) <= 8
    json.dumps(b.snapshot())                                                                   # serialisable
