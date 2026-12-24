"""Undertakings and blockers (step L4 of docs/agents/AGENT_LOOP_DESIGN.md; docs/agents/AGENT_MEMORY_DESIGN.md §5.1-5.2,
ruled A22): a house deciding through the loop opens an undertaking with a figure the books check, an order for it the
gates refuse blocks it, an order of that kind is withheld while the gates would still refuse it, the blocker is put to
the gates again each turn and lifts when they would pass it, the house is woken to say so, and the undertaking closes
when its figure is met. Free: the scripted provider plays fixed tool calls."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.brain import loop_brain as lb
from c1600.brain import loop_providers as lp
from c1600.brain import undertakings as U
from c1600.brain.house_memory import HouseMemory, memory_from_dict
from test_loop_brain import A, DECISION, _turn, city  # noqa: F401  (the fixture)

HIRE = {"verb": "HIRE", "n": 6, "where": "workshop"}
MORE_HANDS = {"aim": "Más oficiales en la sastrería", "figure": "hands", "good": "clothing", "op": "at least",
              "value": 9, "within": 20}


def _aguirre(e):
    return next(x for x in e.agents if x.name == A)


def test_a_hire_refused_for_want_of_cloth_is_withheld_then_ordered_again_when_cloth_arrives(city, monkeypatch):
    """The starving house of the design (L4's test): HIRE refused at its first decision for want of cloth, then
    withheld while the gates would still refuse it, the house woken when they would pass it, the HIRE carried out,
    and the undertaking met when the hands are there."""
    e, b, brain = city
    monkeypatch.setenv("CEREBRO_LOOP", "tools")
    brain.books = b
    first = dict(DECISION, orders=[dict(HIRE, **{"for": 1})], undertake=[MORE_HANDS], close=[])
    again = dict(DECISION, orders=[dict(HIRE, **{"for": 1})], undertake=[], close=[])
    asked = []

    def script(name, turn):
        asked.append(turn)
        return [[(lp.DECIDE, first if len(asked) == 1 else again)]] * 2     # the fix, if any, is answered alike
    brain.loop_script = script
    a = _aguirre(e)
    a.inventory["cloth"] = 0.0
    tl = e.run_turn()
    a.inventory["cloth"] = 0.0                     # nothing to cut: the HIRE meets the input gate
    b.write_turn(tl, e.market.last_price)
    brain.submit(tl)
    m = brain.mem[A]
    u = U.find(m, 1)
    assert u and u["state"] == "blocked" and u["blocker"]["lack"]["what"] == "input", u
    assert "HIRE" in u["blocker"]["text"] and u["blocker"]["since"] == tl["turn"]
    page = lb.page({"name": A}, tl, m, [], tl["turn"])
    assert "BLOCKED since turn {}".format(tl["turn"]) in page and "withheld until the cause clears" in page
    for _ in range(brain.decide_every + 1):        # still no cloth: the check-in's HIRE is withheld, not refused
        tl = e.run_turn()
        a.inventory["cloth"] = 0.0
        b.write_turn(tl, e.market.last_price)
        brain.submit(tl)
    starved = [r for r in brain.recorder.of("looks")][1:]
    assert starved and not any("your last order was refused" in w for r in starved for w in r["why"])
    assert u["state"] == "blocked"
    lifted_at = None
    for _ in range(14):                            # cloth comes in every turn now
        a.inventory["cloth"] = max(float(a.inventory.get("cloth", 0.0)), 60.0)
        tl = _turn(e, b, brain)
        rows = [r for r in brain.recorder.of("looks") if r["turn"] == tl["turn"]]
        if rows and any("blocker lifted" in w for w in rows[-1]["why"]):
            lifted_at = tl["turn"]
            break
    assert lifted_at, ("never lifted", u)
    withheld = [o for o in u["orders"] if o["result"].startswith("withheld")]
    assert withheld and len(withheld) == (len(asked) - 2), u["orders"]     # every decision between the first and the lift
    assert brain.stats.get("loop_withheld", 0) == len(withheld)
    assert u["orders"][-1]["applied"] and u["orders"][-1]["turn"] == lifted_at          # ordered again, and it passed
    assert u["state"] in ("open", "met") and u["blocker"] is None
    while u["state"] == "open" and tl["turn"] < lifted_at + 4:
        tl = _turn(e, b, brain)
    assert u["state"] == "met", u
    assert any(r["events"] for r in brain.recorder.of("undertakings"))


def test_the_fix_names_what_is_wrong_with_the_undertakings_and_nothing_bad_is_opened(city, monkeypatch):
    e, b, brain = city
    monkeypatch.setenv("CEREBRO_LOOP", "tools")
    brain.books = b
    bad = [dict(MORE_HANDS, good=""), dict(MORE_HANDS, figure="luck"), MORE_HANDS, MORE_HANDS, MORE_HANDS]
    brain.loop_script = lambda name, turn: [[(lp.DECIDE, dict(DECISION, undertake=bad, close=[{"number": 7, "why": "x"}]))],
                                            [(lp.DECIDE, dict(DECISION, undertake=[MORE_HANDS], close=[]))]]
    _turn(e, b, brain)
    row = brain.recorder.of("looks")[-1]
    assert "Your undertakings:" in row["fix"]
    assert "hands is the figure of a good: name the good" in row["fix"]
    assert "the figure is one of" in row["fix"] and "close 7: no open undertaking" in row["fix"]
    assert "5 undertakings to open and room for 3" in row["fix"]
    m = brain.mem[A]
    assert [u["id"] for u in m.undertakings] == [1] and m.undertakings[0]["state"] == "open"


def test_an_undertaking_is_met_stale_or_given_up_and_a_fourth_must_replace_one():
    m = HouseMemory(A)
    specs = [dict(MORE_HANDS, within=5), dict(MORE_HANDS, figure="cash", good="", value=5000, within=2),
             dict(MORE_HANDS, figure="stock", good="cloth", op="at least", value=40, within=10)]
    assert U.apply(m, 10, specs, []) == ["opened 1: Más oficiales en la sastrería"] * 1 + [
        "opened 2: Más oficiales en la sastrería", "opened 3: Más oficiales en la sastrería"]
    assert U.problems(m, [MORE_HANDS], [], [], []) and not U.problems(m, [MORE_HANDS], [{"number": 2, "why": "no"}], [4], [])
    f = {"cash": 1200.0, "takings": 0.0, "worth": 3000.0, "goods": {"clothing": {"hands": 9.0}, "cloth": {"stock": 12.0}}}
    news = U.check(m, 11, f, None)
    assert news == ["undertaking 1 met: Más oficiales en la sastrería (hands making clothing now 9)"]
    news = U.check(m, 13, f, None)
    assert news == ["undertaking 2 went stale: Más oficiales en la sastrería (cash at least 5000 by turn 12; it is 1200)"]
    assert U.apply(m, 13, [MORE_HANDS], [{"number": 3, "why": "el paño no llega"}]) == [
        "closed 3: given up", "opened 4: Más oficiales en la sastrería"]
    lines = U.page_lines(m, 13)
    assert lines[0].startswith("Undertakings (at most 3 open; a new one takes number 5")
    assert "  4. Más oficiales en la sastrería -- hands making clothing at least 9, now unknown; opened turn 13, until turn 33." in lines
    assert "  closed: 3. Más oficiales en la sastrería -- given up on turn 13: el paño no llega." in lines
    back = memory_from_dict(m.to_dict())                        # saved and loaded with the memory
    assert back.undertakings == m.undertakings and back.undertakings_made == 4


def test_the_loop_schema_asks_for_the_undertakings_and_each_order_names_the_one_it_serves(city):
    e, b, brain = city
    s = lb.loop_schema(brain.order_help(A)["schema"])          # the house's own, as the brain is handed it
    assert {"undertake", "close"} <= set(s["required"]) and "expect" not in s["properties"]
    item = s["properties"]["orders"]["items"]
    assert "for" in item["properties"] and "for" in item["required"]
    spec = s["properties"]["undertake"]["items"]
    assert spec["additionalProperties"] is False and set(spec["required"]) == set(spec["properties"])
    assert "clothing" in spec["properties"]["good"]["enum"] and "" in spec["properties"]["good"]["enum"]
    d = {"orders": [dict(HIRE, **{"for": 2}), "junk", {"verb": "PRICE", "good": "clothing", "pct": -5}],
         "undertake": [MORE_HANDS], "close": []}
    opens, closes, tags = U.take_apart(d)
    assert opens == [MORE_HANDS] and tags == [2, 0] and "for" not in d["orders"][0] and "undertake" not in d
