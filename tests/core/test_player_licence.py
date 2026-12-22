# -*- coding: utf-8 -*-
"""The player's licence (E38, Daniel 2026-12-09 and 2026-12-22): a new building pays the licence fee to the Real Caja
and needs the Governor's favour, as a house's FOUND does, unless it makes a good on the player's archetype's list;
the player wins favour with gifts (SimEngine.player_gift, player_gates.gift)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.houses import player as P                      # noqa: E402
from c1600.houses.player import BUILDING_CATALOGUE, STAGE_KIND  # noqa: E402
from c1600.orders import agent_actions as aa, player_gates  # noqa: E402
from c1600.sim import config                              # noqa: E402
from c1600.sim.engine import SimEngine                    # noqa: E402
from c1600.systems import agua, politics                  # noqa: E402


@pytest.fixture(autouse=True)
def _quiet_record(tmp_path, monkeypatch):
    monkeypatch.setattr(aa, "DECISIONS_FILE", str(tmp_path / "decisions.jsonl"))


def _engine(archetype="comerciante", gold=5000.0):
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", archetype)
    p.gold = gold
    return e, p


def _favour(e, p):
    """Enough gifts for the Governor's favour (one a turn, a quarter of the cash at most)."""
    need = float(politics._cfg("GOV_RULE_FAVOUR_LICENCE"))
    while e.politics.favour(p.name, e.turn) < need:
        e.player_gift(min(p.gold * 0.25, need + 5.0))
        e.run_turn()


def test_the_players_fee_is_a_houses_fee_for_every_building():
    for k in BUILDING_CATALOGUE:
        stage, chain = k.split(":", 1)
        mat = agua.material(chain)
        assert P.licence_fee(stage, mat) == aa.licence_fee(STAGE_KIND[stage], mat) > 0, k
        assert P.building_prices()[k]["fee"] == P.licence_fee(stage, mat)


def test_the_archetypes_own_goods_need_no_licence():
    e, p = _engine("hacendado")
    assert p.licence_due("farm:maize") == 0 and p.licence_due("farm:meat") == 0 and p.licence_due("farm:textiles") == 0
    assert p.licence_due("processor:grain") == P.licence_fee("processor")
    e2, c = _engine("comerciante")
    assert all(c.licence_due(k, agua.material(k.split(":")[1])) > 0 for k in BUILDING_CATALOGUE)


def test_without_favour_no_licence_and_nothing_is_paid():
    e, p = _engine("comerciante")
    gold, caja = p.gold, e.governor.treasury
    with pytest.raises(ValueError, match="favour"):
        p.add_player_building(e, "farm:maize", operating_budget=100)
    assert p.gold == gold and e.governor.treasury == caja and not p.buildings
    ok, gate, msg, _ = player_gates.building(e, p, "farm:maize", 100)
    assert not ok and gate == "legality" and "favor" in msg


def test_with_favour_the_fee_goes_to_the_real_caja_and_the_licence_is_recorded():
    e, p = _engine("comerciante")
    _favour(e, p)
    work, fee = P.new_building_work_cost("farm"), P.licence_fee("farm")
    assert player_gates.building(e, p, "farm:maize", 100)[0]
    gold, caja = p.gold, e.governor.treasury
    pb = p.add_player_building(e, "farm:maize", operating_budget=100)
    assert p.gold == pytest.approx(gold - work - fee - 100)
    assert e.governor.treasury == pytest.approx(caja + fee)
    assert pb.agent.gold == pytest.approx(work + 100)         # the house gets the work and the budget, not the fee
    assert pb.cost_paid == work                               # the licence is not part of the player's worth
    b = e.obras.pending_new(pb.agent)[0]["_building"]
    assert b.licence == {"turn": e.turn, "fee": fee, "house": p.name}
    assert any(g["house"] == p.name and g["what"] == "negocio: Milpa" for g in e.politics.grants)
    for _ in range(8):
        assert abs(e.run_turn()["flows"]["unexplained"]) < 0.01


def test_the_archetypes_own_building_pays_no_fee_and_needs_no_favour():
    e, p = _engine("hacendado")
    gold, caja = p.gold, e.governor.treasury
    p.add_player_building(e, "farm:maize", operating_budget=100)
    assert p.gold == pytest.approx(gold - P.new_building_work_cost("farm") - 100)
    assert e.governor.treasury == caja and not [g for g in e.politics.grants if g["house"] == p.name]
    with pytest.raises(ValueError, match="favour"):            # a mill is not the hacendado's trade
        p.add_player_building(e, "processor:grain", operating_budget=100)


def test_the_means_gate_counts_the_fee():
    e, p = _engine("comerciante")
    _favour(e, p)
    p.gold = P.new_building_work_cost("farm") + 50.0          # the work and the budget, not the licence
    ok, gate, msg, _ = player_gates.building(e, p, "farm:maize", 50)
    assert not ok and gate == "means" and "licencia" in msg
    with pytest.raises(ValueError, match="licence"):
        p.add_player_building(e, "farm:maize", operating_budget=50)


def test_switched_off_the_player_pays_only_the_work(monkeypatch):
    monkeypatch.setattr(config, "PLAYER_LICENCE_ON", False)
    e, p = _engine("comerciante")
    gold, caja = p.gold, e.governor.treasury
    p.add_player_building(e, "farm:maize", operating_budget=100)
    assert p.gold == pytest.approx(gold - P.new_building_work_cost("farm") - 100) and e.governor.treasury == caja


def test_a_gift_buys_favour_through_a_houses_gates():
    e, p = _engine("comerciante", gold=400.0)
    ok, gate, _, _ = player_gates.gift(e, p, 101)                    # over a quarter of 400
    assert not ok and gate == "means"
    assert not player_gates.gift(e, p, 0)[0] and not player_gates.gift(e, p, "x")[0]
    ok, _, _, amount = player_gates.gift(e, p, 100)
    assert ok and amount == 100
    flows = e.run_turn()["flows"]
    assert abs(flows["unexplained"]) < 0.01
    favour = e.player_gift(100)
    assert p.gold == pytest.approx(300.0) and favour == pytest.approx(100.0)
    ok, gate, _, _ = player_gates.gift(e, p, 10)                     # one a turn
    assert not ok and gate == "rate"
    assert abs(e.run_turn()["flows"]["unexplained"]) < 0.01          # the gift is a named flow
    lic = e.player_licence()
    assert lic["on"] and lic["need"] == float(politics._cfg("GOV_RULE_FAVOUR_LICENCE")) and lic["gifts_left"] == 1
    assert lic["favour"] < 100.0                                      # it fades
