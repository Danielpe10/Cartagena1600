"""M0 of docs/agents/AGENT_MEMORY_DESIGN.md: the measures a run's agents are scored by, and the bound on the memory page."""
import os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from c1600.brain import behaviour
from c1600.brain import house_memory
from c1600.brain.house_memory import HouseMemory


def _row(turn, takings=100.0, hands=5, made=5.0):
    return {"turn": turn, "takings": takings, "hands": hands, "made": made}


def _o(turn, action, applied=True):
    return {"turn": turn, "action": action, "applied": applied, "result": "", "outcome": ""}


def test_one_order_refused_again_and_again_is_one_run_whatever_number_it_asks():
    m = {"rows": [_row(t) for t in range(1, 9)], "plans_made": 2, "orders": [
        _o(1, "HIRE 4 workshop", False), _o(2, "PRICE clothing -5%"), _o(2, "HIRE 1 workshop", False),
        _o(3, '{"verb": "HIRE", "n": 2, "where": "workshop", "good": null', False),     # a typed order kept as cut-off JSON
        _o(4, "HIRE 2 mill", False), _o(5, "HIRE 3 workshop"), _o(6, "HIRE 3 workshop", False)]}
    s = behaviour.score(m)
    assert (s["refused_run"], s["refused_what"]) == (3, "HIRE workshop")       # the pass at turn 5 starts the count over
    assert behaviour.order_kind('{"verb": "PRICE", "good": "raw_cotton", "pct": -1') == "PRICE raw_cotton"   # cut off, good kept
    assert s["decisions"] == 6 and s["plans_per_ten"] == 3.3


def test_orders_from_a_house_with_nothing_at_work_are_counted_but_not_its_rebuilding_nor_an_office():
    rows = [_row(1, hands=0, made=0.0), _row(2, hands=0, made=0.0), _row(3)]
    orders = [_o(1, "REBUILD workshop stone"), _o(1, "PRICE clothing -10%"), _o(2, "STOCK cloth 20 max 9"),
              _o(2, "HOLD"), _o(3, "PRICE clothing +5%")]
    assert behaviour.score({"rows": rows, "orders": orders})["idle_orders"] == 2
    assert behaviour.score({"kind": "OfficeMemory", "rows": rows, "orders": orders})["idle_orders"] is None


def test_a_run_of_cuts_ends_when_takings_rise_or_the_price_is_raised():
    rows = [_row(1, 100), _row(2, 90), _row(3, 80), _row(4, 120), _row(5, 110), _row(6, 100), _row(7, 100)]
    orders = [_o(1, "PRICE cane -10%"), _o(2, "PRICE cane -10%"), _o(3, "PRICE cane -10%"),      # takings rose after turn 3
              _o(4, "PRICE cane -10%"), _o(5, "PRICE cane +0%"), _o(5, "PRICE cane -20%"), _o(6, "PRICE cane +10%")]
    assert behaviour.score({"rows": rows, "orders": orders})["cut_run"] == 2
    rise = [_o(1, "PRICE cane -10%"), _o(2, "PRICE cane -10%"), _o(3, "PRICE cane +10%"), _o(5, "PRICE cane -10%"),
            _o(6, "PRICE cane -10%")]
    assert behaviour.score({"rows": rows, "orders": rise})["cut_run"] == 2          # the rise ends the run: two and two, not four
    refused = [_o(1, "PRICE cane -10%"), _o(2, "PRICE cane -10%", False)]
    assert behaviour.score({"rows": rows, "orders": refused})["cut_run"] == 1                        # a refused cut cut nothing
    gap = [_o(1, "PRICE cane -10%"), _o(2, "PRICE cane -10%"), _o(7, "PRICE cane -10%"), _o(9, "PRICE cane -10%")]
    assert behaviour.score({"rows": rows, "orders": gap})["cut_run"] == 2      # no row for the next turn: not judged


def test_a_hiring_undone_within_two_turns_is_a_reversal_in_the_same_works_only():
    orders = [_o(35, "HIRE 4 mill"), _o(36, "FIRE 4 mill"), _o(36, "HIRE 2 farm"), _o(40, "FIRE 2 farm"),
              _o(41, "HIRE 2 farm", False)]
    assert behaviour.score({"rows": [], "orders": orders})["reversals"] == 1


def test_the_cast_sheet_names_the_worst_figure_against_its_target():
    sheet = behaviour.score_cast({"A": {"orders": [_o(1, "HIRE 1 mill", False)] * 3, "rows": [], "plans_made": 1},
                                  "B": {"orders": [_o(1, "HOLD")], "rows": [], "plans_made": 0}})
    assert sheet["worst"]["refused_run"] == 3 and not sheet["met"]["refused_run"] and sheet["met"]["reversals"]
    md = behaviour.markdown(sheet)
    assert "| A | 1 | 3 (HIRE mill) |" in md and "| Target |" in md


def _full_memory(refused, first=1):
    """A house's memory as long as this test can make it: more kinds of order than are shown, with long names, each
    refused with a reason longer than is shown or passed often enough to fill its line (refused=None: by turns)."""
    m = HouseMemory("Casa X")
    for t in range(first, first + 60):
        m.observe(t, "clothing", 30.0 - t * 0.1, 40.0, 30.0 + t % 7, 900.0 + t, 39, 9000.0 + 10 * t, 12000.0 + 9 * t, 2,
                  25.6, "no cloth", 55.0, {"Obraje de Getsemaní": 25.6, "Compañía de Algodón": 27.1, "Taller Moreau": 24.0},
                  margin=-12.5)
        for a in ("OFFER Compañía de Algodón SELL raw_cotton 40 9.5", "OFFER Obraje de Getsemaní GREMIO clothing 27",
                  "PRICE clothing -15%", "STOCK cloth 40 max 5.5", "HIRE 1 workshop", "DUMP clothing", "FIRE 2 mill", "HOLD"):
            m.record_order(t, a, (t % 2 == 0) if refused is None else not refused, "x" * 200)
        m.close_last_order()
    m.lessons = [{"turn": 10 * i, "text": "CUANDO " + "y" * (house_memory.MAX_LESSON_LEN - 7)} for i in range(house_memory.MAX_LESSONS)]
    m.plan = {"set": 58, "text": "p" * house_memory.MAX_PLAN_LEN, "kept": 2}
    m.creed, m.creed_turn = "c" * house_memory.MAX_CREED_LEN, 50
    return m


def test_the_memory_page_stays_within_its_bound(monkeypatch):
    """Ruling A22 (6) is about the cast's mean page in a run (Daniel, 2026-12-08), which only a run can measure.
    This is the tripwire beside it: the longest pages this test can build stay under the figure written down, so a
    change that lengthens them has to say so.  It is not a cap: kind names are not cut and nothing trims a page."""
    budget = house_memory.MEMORY_PAGE_CHAR_BUDGET
    shapes = lambda: {(r, f): len("\n".join(_full_memory(r, f).tabs(f + 60))) for r in (True, False, None) for f in (1, 91)}
    sizes = shapes()
    assert 0.97 * budget < max(sizes.values()) <= budget, sizes
    assert len(_full_memory(True).orders_tab(61)) == house_memory.ORDERS_SHOWN
    for cap, more in (("ORDERS_SHOWN", 1), ("ORDER_WHY_LEN", 40), ("ORDER_MOVES_SHOWN", 4)):       # every cap is felt
        monkeypatch.setattr(house_memory, cap, getattr(house_memory, cap) + more)
        grown = shapes()
        assert any(grown[k] > sizes[k] for k in sizes) and all(grown[k] >= sizes[k] for k in sizes), cap
        monkeypatch.undo()


# ---------------------------------------------------------------- M1: the orders tab, typed refusals, margin
def _house(turns=12):
    m = HouseMemory("Casa X")
    for t in range(1, turns + 1):
        m.observe(t, "clothing", 30.0, 20.0 + t, 10.0 + t, 100.0 * t, 5 + t, 1000.0, 2000.0, 3, 25.0,
                  "no cloth" if t in (9, 10) else "", 4.0, {}, margin=12.0 - t)
    return m


def test_a_refusal_is_one_line_with_its_reason_whole_however_often_it_was_asked():
    m = _house()
    why = "workshop: sus 39 brazos pueden hacer 26 y el insumo (cloth) alcanza para 12; primero insumo, después brazos"
    for t, n in ((8, 4), (10, 1), (12, 1)):
        m.record_order(t, "HIRE {} workshop".format(n), False, why, "means",
                       {"what": "input", "good": "cloth", "need_for": 26, "have_for": 12, "where": "workshop"})
    tab = m.orders_tab(12)
    assert tab == ["  HIRE workshop: REFUSED 3 times running, T8 to T12. Why: " + why]
    assert m.orders[-1]["gate"] == "means" and m.orders[-1]["lack"]["good"] == "cloth"
    assert HouseMemory.from_dict(m.to_dict()).orders[-1]["lack"] == m.orders[-1]["lack"]      # it is saved with the rest


def test_each_kind_of_order_is_judged_by_what_it_is_for():
    m = _house()
    m.record_order(6, "PRICE clothing -10%", True, "ok")
    m.record_order(8, "PRICE clothing -15%", True, "ok")
    m.record_order(8, "STOCK cloth 40 max 5.5", True, "ok")
    m.record_order(9, "STOCK cloth auto max 9", True, "ok")
    m.record_order(9, "HIRE 4 workshop", False, "no")
    m.record_order(10, "HIRE 4 workshop", True, "ok")
    m.record_order(11, "HOLD", True, "mantiene sus órdenes")
    tab = m.orders_tab(12)
    hold, hire, stock, price = tab                             # newest first
    assert hold == "  HOLD: 1 time, T11."
    assert hire.startswith("  HIRE workshop: T10 4 (1 refused before). Since T10 (2 turns): the whole house's hands 15 -> 17; of clothing, made ")
    assert stock.startswith("  STOCK cloth: T8 40 max 5.5, T9 auto max 9. Since T8 (4 turns): the works stood without input on 2 of 4 turns.")
    assert price.startswith("  PRICE clothing: T6 -10%, T8 -15%. Since T6 (6 turns): takings 950 a turn (before 500), sold ")
    assert price.endswith("margin per piece +6.0 -> +0.0.")
    m.record_order(12, "HIRE 2 workshop", False, "no hay insumo")
    assert m.orders_tab(12)[0] == "  HIRE workshop: REFUSED, T12. Why: no hay insumo"       # a refusal after a pass is the news
    m.record_order(9, "PRICE raw_cotton -10%", True, "ok")
    m.orders.sort(key=lambda o: o["turn"])
    assert "  PRICE raw_cotton: T9 -10%." in m.orders_tab(12)      # the rows are the main good's: no figures for another
    m.record_order(11, "JOIN clothing", True, "ok")
    m.orders[-1]["outcome"] = "then: sold 18 for 549 PoE (before 174), cash +292, hands 16 -> 16"
    assert "  JOIN clothing: T11 given. After T11: sold 18 for 549 PoE (before 174), cash +292, hands 16 -> 16." in m.orders_tab(12)
    m.record_order(10, "PRICE clothing +5%", True, "ok")
    m.orders.sort(key=lambda o: o["turn"])
    assert "  PRICE clothing: T6 -10%, T8 -15%, T10 +5%. Since T10 (2 turns): " in "\n".join(m.orders_tab(12))   # the rise alone


def test_an_office_sees_what_followed_its_order():
    from c1600.brain.house_memory import OfficeMemory
    g = OfficeMemory("Gobernador")
    for t in (1, 2, 3):
        g.rows.append({"turn": t, "revenue": 100.0 * t, "treasury": 1000.0 + 50 * t, "happy": 0.70 + 0.01 * t})
        g.close_last_order()                                   # as the brain does: the books first, then the order
        if t == 2:
            g.record_order(2, "SPEND guards 40", True, "ok")
            g.record_order(2, "TAX 5", True, "ok")
    assert sorted(g.orders_tab(3)) == ["  SPEND guards: T2 40.",       # the city's turn is shown once, not under each order
                                       "  TAX: T2 5. After T2: tax takings 300 (before 200), treasury +50, contentment 0.72 -> 0.73."]


def test_the_brain_hands_memory_the_gate_the_lack_and_the_margin(monkeypatch):
    import json
    from c1600.brain import cerebro_cartagena as c
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    monkeypatch.setattr(aa, "DECISIONS_FILE", os.devnull)
    monkeypatch.setattr(aa, "PERSISTENT_HOUSES", {"Casa Aguirre"})
    monkeypatch.setitem(c.PROVIDER_CALLS, "cap", lambda p, m, schema=None: json.dumps(
        {"plan": "x", "avoid": "x", "orders": [{"verb": "HIRE", "n": 4, "where": "workshop"}], "messages": [],
         "expect": None, "mood": "calculador", "say": "Más oficiales."}))
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    b = c.Cerebro(provider="cap", background=False, cast=["Casa Aguirre"], governor_every=0)
    b.decide_every = 1
    aa.wire(b, e, c.GOOD_ES)
    for _ in range(3):
        e.run_turn()
    a = aa._find_agent(e, "Casa Aguirre")
    for _ in range(2):
        a.inventory["cloth"] = 0.0
        tl = e.run_turn()
        a.inventory["cloth"] = 0.0
        b.submit(tl)
    m = b.mem["Casa Aguirre"]
    last = m.orders[-1]
    assert not last["applied"] and last["gate"] == "means" and last["lack"]["where"] == "workshop", last
    assert m.rows[-1]["margin"] is not None
    st = b.status()
    assert st["memory_pages"] == 2 and st["memory_chars"] > 2 * 300
    assert "_lack" not in json.dumps(aa.last_decision)               # the gate's note stays out of the decisions record


def test_a_recorded_run_is_scored_from_its_memory_file(tmp_path):
    import json, subprocess
    (tmp_path / "memory.json").write_text(json.dumps({"houses": {"Casa X": {
        "orders": [_o(1, "HIRE 1 mill", False)] * 3, "rows": [_row(1)], "plans_made": 1}}}), encoding="utf-8")
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = subprocess.run([sys.executable, os.path.join(root, "tools", "agent_eval.py"), "--score-run", str(tmp_path)],
                         capture_output=True, text=True, encoding="utf-8", cwd=root, env=dict(os.environ, PYTHONUTF8="1"))
    assert out.returncode == 0 and "| Casa X | 1 | 3 (HIRE mill) |" in out.stdout, out.stdout + out.stderr


def test_an_order_long_past_is_no_longer_what_the_house_is_doing():
    m = _house(30)
    m.record_order(3, "PRICE clothing -10%", True, "ok")
    assert m.orders_tab(30) == [] and "Your orders of late" not in "\n".join(m.tabs(30))


def test_the_trend_shows_margin_per_piece():
    t = _house().trend_table()
    assert "margin" in t[0] and "+0.0" in t[-1] and "+7.0" in t[3]            # ten rows: turns 3 to 12
    old = HouseMemory("Casa Y")
    old.observe(1, "cloth", 8.0, 5.0, 5.0, 40.0, 3, 100.0, 200.0, 9, None)
    assert old.trend_table()[1].split()[2] == "-"                                # a memory saved before margin was kept


def test_the_hiring_gate_says_what_it_found_wanting():
    from c1600.orders import agent_actions
    from c1600.sim.engine import SimEngine
    agent_actions.DECISIONS_FILE = os.devnull
    sim = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(4):
        sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    a.inventory["cloth"] = 0.0
    r = agent_actions.apply_order(sim, a.name, {"verb": "HIRE", "n": 4, "where": "workshop"}, sim.turn)
    assert not r["applied"] and r["gate"] == "means" and r["lack"]["what"] in ("input", "use") and r["lack"]["where"] == "workshop"
    ok = agent_actions.apply_order(sim, a.name, {"verb": "HOLD"}, sim.turn)
    assert ok["applied"] and "lack" not in ok


def test_a_price_on_the_plazas_bound_is_refused_by_name_and_the_memory_says_so(monkeypatch):
    """Ruling A27, third item (run review of 2026-12-08): three clothiers stood at the floor of 12.0 for ten turns,
    their cuts answered "baja ropa: 12.00 -> 12.00", and their lessons went on saying "cut the price"."""
    from c1600.brain.house_memory import HouseMemory
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    from c1600.sim.resources import price_bounds
    monkeypatch.setattr(aa, "DECISIONS_FILE", os.devnull)
    monkeypatch.setattr(aa, "PERSISTENT_HOUSES", {"Casa Aguirre"})
    lo, hi = price_bounds("clothing")
    assert (lo, hi) == aa._price_bounds("clothing") and lo < hi
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    from c1600.sim.resources import BASE_PRICES
    for g in BASE_PRICES:                        # the market keeps its own table of the bounds: the two agree
        glo, ghi = price_bounds(g)
        assert (e.market._clamp_price(g, 0.0), e.market._clamp_price(g, 1e9)) == pytest.approx((glo, ghi)), g
    a = aa._find_agent(e, "Casa Aguirre")
    b = next(x for x in a.buildings if aa._output_good(x) == "clothing")

    b.player_price_targets["clothing"] = round(lo * 1.04, 2)           # a cut that still moves the price passes
    ok, msg = aa.apply(e, "Casa Aguirre", "PRICE clothing -10%", e.turn)
    assert ok and b.player_price_targets["clothing"] == round(lo, 2)
    ok, msg = aa.apply(e, "Casa Aguirre", "PRICE clothing -10%", e.turn)       # at the floor: refused, the floor named
    assert not ok and "{:.2f}".format(lo) in msg and "no puede bajar" in msg
    assert aa.last_decision["gate"] == "rate" and b.player_price_targets["clothing"] == round(lo, 2)
    assert not aa.apply(e, "Casa Aguirre", "PRICE clothing -0.4%", e.turn)[0]  # however small the cut
    assert aa.apply(e, "Casa Aguirre", "PRICE clothing +10%", e.turn)[0]       # the way up is open
    b.player_price_targets["clothing"] = round(hi, 2)
    ok, msg = aa.apply(e, "Casa Aguirre", "PRICE clothing +10%", e.turn)
    assert not ok and "no puede subir" in msg

    m = HouseMemory("Casa Aguirre")
    for t in range(1, 7):
        m.observe(t, "clothing", lo, 10.0, 2.0, 24.0, 8, 900.0, 1200.0, 5, lo, stock=10.0 * t)
    assert m.price_bound() == ("floor", lo, "clothing")
    assert m.findings()[0].startswith("Your price of clothing is at the lowest the plaza allows ({:.1f})".format(lo))
    # the refusal at the bound is no reason to ask the house again the next turn; another refusal is (QA, 2026-12-13)
    m.record_order(6, "PRICE clothing -10%", False, "no puede bajar más", "rate", aa.last_decision.get("lack") or {"what": "price_bound"})
    assert "your last order was refused" not in m.wake_reasons(7, 99)
    m.record_order(6, "HIRE 3", False, "no", "rate", {"what": "sales"})
    assert "your last order was refused" in m.wake_reasons(7, 99)
    m.orders.pop()
    assert m.lesson_support({"when": "GLUT", "do": "CUT_PRICE"}).startswith("CANNOT BE DONE NOW")
    assert not m.lesson_support({"when": "GLUT", "do": "FIRE"}).startswith("CANNOT")
    m.observe(7, "clothing", lo * 1.5, 10.0, 2.0, 24.0, 8, 900.0, 1200.0, 5, lo)
    assert m.price_bound() is None and "plaza allows" not in " ".join(m.findings())
    assert not m.lesson_support({"when": "GLUT", "do": "CUT_PRICE"}).startswith("CANNOT")
