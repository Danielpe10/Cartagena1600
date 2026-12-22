"""The old demand tables retired (needs step N6, the rest; Daniel, 2026-12-21: "remove it", "a small table of
their own"). The needs are the town's demand. What the old tables still did with the needs on moved to three
small tables in config (docs/archive/reviews/2026-12/2026-12-21_c16-tracer_old-demand-tables.md):
  * NEEDS_OTHER: the goods none of a class's needs lists (the high class's cloth; dyes and quina from 1780);
  * NEEDS_FILL_ORDER: the order the market fills the goods in, the staples first;
  * OFFER_ELASTICITY: how much less the town buys at a dearer offer (once each good's DEMAND_ELASTICITY_<GOOD>).
A pure move: every turn log of the 1586 and 1600 starts was the same (tools/turn_fingerprint.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from c1600.sim import config
from c1600.sim.engine import SimEngine
from c1600.systems import needs


def _city(**kw):
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600", **kw)
    e.run_turn()
    return e


def test_the_old_tables_and_the_switch_are_gone():
    for name in ("NEEDS_DEMAND", "SUBSTITUTES", "SUBST_DEPTH", "SUBST_AFTER_ALL", "STRATA_DIRECT_DEMAND",
                 "ERA_STANDIN_DEMAND", "DEMAND_ELASTICITY", "STRATA_GOODS", "DEMAND_ELASTICITY_BREAD"):
        assert not hasattr(config, name), name


def test_the_high_class_s_cloth_comes_from_its_own_table(monkeypatch):
    """No need of the high class lists cloth (it has no simple clothing): its part comes from NEEDS_OTHER."""
    assert "cloth" not in {g for n in needs.needs_of("high") for g in needs.goods_of(n)}
    e = _city()
    assert e.town._class_frac["cloth"]["high"] > 0
    monkeypatch.setattr(config, "NEEDS_OTHER", {})
    e = _city()
    assert e.town._class_frac.get("cloth", {}).get("high", 0.0) == 0.0     # without the table, nobody of the high asks


def test_a_class_whose_need_lists_the_good_asks_it_by_its_need(monkeypatch):
    """The poor's cloth is their simple clothing's: the table adds nothing to it."""
    e = _city()
    with_table = e.town.needs_parts["poor"]["simple_clothing"].get("cloth", 0.0)
    monkeypatch.setattr(config, "NEEDS_OTHER", {})
    e = _city()
    assert e.town.needs_parts["poor"]["simple_clothing"].get("cloth", 0.0) == pytest.approx(with_table)


def test_a_full_purse_raises_the_quina():
    """Quina's boost (once STRATA_GOODS): the high class's savings, as a share of its cap, times 0.40."""
    e = SimEngine(seed=1700, verbose=False)                          # the blended roster: quina is in its goods
    e.town.strata_gold["high"] = 0.0
    low = e.town.consumer_demand(market=e.market)["quina_extract"]
    e.town.strata_gold["high"] = 10 * config.STRATA_SAVINGS_CAP_HIGH
    high = e.town.consumer_demand(market=e.market)["quina_extract"]
    assert high == pytest.approx(low * 1.40, rel=0.02)


def test_the_goods_come_in_the_fill_order():
    e = _city()
    asked = list(e.town._last_demand)
    first = [g for g in config.NEEDS_FILL_ORDER if g in asked]
    assert asked[:len(first)] == first                                # the staples first
    assert asked.index("bread") < asked.index("cloth") < asked.index("chocolate")


def test_the_stand_ins_follow_the_era_as_the_old_table_did():
    """QA round 1, RED: the old table put molasses, then cured tobacco, after its list in an era without rum
    and cigars (1600), and by name (cured tobacco first) in an era that has them; a fixed order moved the
    default roster after 20 to 100 turns. NEEDS_FILL_STANDINS keeps the old order (Daniel: "keep the old order")."""
    e = _city()                                                       # 1600: no rum, no cigars
    asked = list(e.town._last_demand)
    assert asked.index("molasses") < asked.index("cured_tobacco")
    blended = SimEngine(seed=1700, verbose=False)                     # every good of every era
    blended.run_turn()
    asked = list(blended.town._last_demand)
    assert asked.index("cured_tobacco") < asked.index("molasses")    # after the list, by name
    assert asked.index("quina_extract") < asked.index("cured_tobacco")


def test_the_market_reads_the_offer_elasticity(monkeypatch):
    """A dearer offer sells less of a good as OFFER_ELASTICITY says: a flat curve buys more cured meat than a steep one.
    It named bread until E80 (2026-12-21), when bread became the middle's and the high's only and stopped showing
    the curve in eight turns (seed 1700: 99.5 bought at 0 against 101.2 at -8; on main, 123 against 85)."""
    def bought(e_):
        monkeypatch.setitem(config.OFFER_ELASTICITY, "cured_meat", e_)
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        got = 0.0
        for _ in range(8):
            got += sum(t["qty"] for t in e.run_turn()["trades"] if t["resource"] == "cured_meat" and t["buyer"] == "TOWN")
        return got
    assert bought(0.0) > bought(-8.0)


class _Prices:
    def __init__(self, **own): self.own = own
    def get_price(self, g):
        from c1600.sim.resources import BASE_PRICES
        return BASE_PRICES[g] * self.own.get(g, 1.0)


@pytest.mark.parametrize("scenario,cls,good,price,want", [
    ("cartagena_1600", "high", "cloth", 1.0, 0.768869419464007),
    ("cartagena_1600", "high", "cloth", 2.0, 0.44165911034996985),
    ("default", "middle", "indigo_dye", 1.0, 3.0),
    ("default", "middle", "indigo_dye", 2.0, 2.12),
    ("default", "high", "quina_extract", 1.0, 4.0),
    ("default", "high", "quina_extract", 2.0, 3.48),
])
def test_the_goods_no_need_lists_are_asked_as_on_main(scenario, cls, good, price, want):
    """QA round 2, R2-1: the figures of NEEDS_OTHER pinned to what main (aab6615, the old table) asked, seed 1700,
    empty purses, all prices at base but the good's (at base and at twice it)."""
    e = SimEngine(seed=1700, verbose=False, scenario=scenario)
    for c in e.town.strata_gold:
        e.town.strata_gold[c] = 0.0
    d = e.town.consumer_demand(market=_Prices(**{good: price}))
    assert e.town.class_parts(d)[cls].get(good, 0.0) == pytest.approx(want, rel=1e-9)
