# -*- coding: utf-8 -*-
"""A model Governor's own say on licences (E38: "a model Governor decides"; E83, Daniel 2026-12-22: "Requests on his
docket", "Player too", "Yes, capped"; config.LICENCE_REQUESTS_ON). While a model holds the office, FOUND and the
player's new building file a request that he grants (GRANT <house> request) or refuses (DENY <house> request); one
he leaves unanswered LICENCE_REQUEST_TURNS turns is decided by the rule. His briefing lists the requests and the
houses he may revoke from."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.houses.casa import Casa                        # noqa: E402
from c1600.houses.player import BUILDING_CATALOGUE        # noqa: E402
from c1600.orders import agent_actions as aa, player_gates  # noqa: E402
from c1600.sim import config                              # noqa: E402
from c1600.sim.engine import SimEngine                    # noqa: E402
from c1600.systems import obras, politics as P            # noqa: E402

FOUND = {"verb": "FOUND", "where": "panadería"}


@pytest.fixture(autouse=True)
def _quiet(tmp_path, monkeypatch):
    monkeypatch.setattr(aa, "DECISIONS_FILE", str(tmp_path / "decisions.jsonl"))
    monkeypatch.setattr(aa, "PERSISTENT_HOUSES", set())


def _world(model=True, player=None):
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    p = e.add_player("Don Diego", player) if player else None
    for _ in range(3):
        e.run_turn()
    e.governor_is_agent = model
    return e, p


def _house(e):
    for a in e.agents:
        if isinstance(a, Casa) and not a.bankrupt and a.buildings \
                and all((obras.kind_of(b), getattr(b.chain, "name", None)) != ("workshop", "grain") for b in a.buildings):
            a.gold += 4000.0
            return a
    raise AssertionError("no such house")


def _gov(e, **o):
    return aa.apply_order(e, aa.GOVERNOR, o, e.turn)


def _favour(e, name, pesos=200.0):
    e.politics.gift(e.turn, name, P.GOVERNOR, pesos)


def test_the_switch_and_its_numbers():
    assert config.LICENCE_REQUESTS_ON is True and config.LICENCE_REQUEST_TURNS == 4
    assert config.GOV_BRIEF_REQUESTS == 3 and config.GOV_BRIEF_CAUSES == 3


def test_under_the_rule_governor_found_passes_on_favour_as_before():
    e, _ = _world(model=False)
    a = _house(e)
    _favour(e, a.name)
    r = aa.apply_order(e, a.name, FOUND, e.turn)
    assert r["applied"] and not e.politics.open_requests() and e.obras.pending_new(a)


def test_under_a_model_governor_found_files_a_request_and_pays_nothing():
    e, _ = _world()
    a = _house(e)
    gold, chest, works = a.gold, e.governor.treasury, len(e.obras.works)
    r = aa.apply_order(e, a.name, FOUND, e.turn)                      # no favour: he may still grant it
    assert r["applied"] and "pide al Gobernador" in r["message"], r
    assert (a.gold, e.governor.treasury, len(e.obras.works)) == (gold, chest, works)
    req = e.politics.open_request(a.name)
    assert req["what"]["place"] == "panadería" and req["fee"] > 0 and req["decide_by"] == e.turn + 4
    assert aa.apply_order(e, a.name, FOUND, e.turn)["gate"] == "rate"  # one request at a time


def test_a_request_still_needs_the_means():
    e, _ = _world()
    a = _house(e)
    a.gold = 10.0
    r = aa.apply_order(e, a.name, FOUND, e.turn)
    assert r["gate"] == "means" and not e.politics.open_requests()


def test_the_governor_grants_a_request_and_the_house_founds_then():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req = e.politics.open_request(a.name)
    gold, chest, acts = a.gold, e.governor.treasury, e.politics.acts_left(e.turn)
    r = _gov(e, verb="GRANT", house=a.name, licence="request")
    assert r["applied"], r
    assert req["status"] == "granted" and req["by"] == aa.GOVERNOR
    assert a.gold == gold - req["fee"] and e.governor.treasury == chest + req["fee"]
    assert e.obras.pending_new(a) and e.politics.acts_left(e.turn) == acts - 1
    assert any(g["house"] == a.name and g["what"] == "negocio: panadería" for g in e.politics.grants)
    tl = e.run_turn()
    assert abs(tl["flows"]["unexplained"]) < 1.0


def test_a_grant_to_a_house_that_spent_its_cash_fails_and_moves_nothing():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req = e.politics.open_request(a.name)
    a.gold, chest = 5.0, e.governor.treasury
    r = _gov(e, verb="GRANT", house=a.name, licence="request")
    assert r["applied"] and "no puede fundar" in r["message"]
    assert req["status"] == "failed" and a.gold == 5.0 and e.governor.treasury == chest and not e.obras.pending_new(a)


def test_the_governor_refuses_a_request_and_a_petition_is_denied_apart():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req = e.politics.open_request(a.name)
    assert _gov(e, verb="DENY", house=a.name)["gate"] == "standing"     # no petition: DENY alone answers petitions
    r = _gov(e, verb="DENY", house=a.name, licence="request")
    assert r["applied"] and req["status"] == "refused" and not e.obras.pending_new(a)
    assert _gov(e, verb="GRANT", house=a.name, licence="request")["gate"] == "standing"   # nothing left to answer


def test_the_rate_gate_holds_an_answer():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    e.politics.acts = {e.turn: int(P._cfg("GOV_ACTS_PER_TURN"))}
    assert _gov(e, verb="GRANT", house=a.name, licence="request")["gate"] == "rate"
    assert e.politics.open_request(a.name) is not None


@pytest.mark.parametrize("favoured", [True, False])
def test_unanswered_the_rule_decides_on_favour(favoured):
    e, _ = _world()
    a = _house(e)
    if favoured:                                                      # the favour it asks with (after QA F1)
        _favour(e, a.name)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req = e.politics.open_request(a.name)
    if not favoured:
        _favour(e, a.name)                                            # given after asking: the rule does not count it
    assert aa.licence_requests_step(e, req["decide_by"] - 1) == 0 and req["status"] == "open"
    assert aa.licence_requests_step(e, req["decide_by"]) == 1
    assert req["by"] == "rule" and req["status"] == ("granted" if favoured else "refused")
    assert bool(e.obras.pending_new(a)) is favoured


def test_the_turn_runs_the_rules_answer():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req = e.politics.open_request(a.name)
    for _ in range(config.LICENCE_REQUEST_TURNS + 1):
        e.run_turn()
    assert req["status"] == "refused" and req["by"] == "rule"


def test_back_under_the_rule_every_open_request_is_decided_at_once():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    e.governor_is_agent = False
    assert aa.licence_requests_step(e, e.turn) == 1 and not e.politics.open_requests()


def test_switched_off_found_passes_on_favour_under_a_model_too(monkeypatch):
    monkeypatch.setattr(config, "LICENCE_REQUESTS_ON", False)
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["gate"] == "legality"     # the favour, as before
    _favour(e, a.name)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"] and not e.politics.open_requests()


def test_the_forms():
    assert aa.parse_action("GRANT Casa Aguirre request") == {"verb": "GRANT", "house": "Casa Aguirre", "licence": "request"}
    assert aa.parse_action("DENY Casa Aguirre solicitud") == {"verb": "DENY", "house": "Casa Aguirre", "licence": "request"}
    assert aa.parse_action("DENY Casa Aguirre") == {"verb": "DENY", "house": "Casa Aguirre"}
    assert aa.parse_action("REVOKE Casa Aguirre request") is None
    assert aa.order_from_json({"verb": "GRANT", "house": "X", "licence": "request"})[0]["licence"] == "request"
    assert aa.order_from_json({"verb": "DENY", "house": "X", "licence": "request"})[0] == {"verb": "DENY", "house": "X", "licence": "request"}
    assert aa.order_from_json({"verb": "DENY", "house": "X", "licence": "trade"})[0] == {"verb": "DENY", "house": "X"}
    assert aa.order_text({"verb": "DENY", "house": "X", "licence": "request"}) == "DENY X request"


def test_his_briefing_lists_the_requests_capped_and_the_causes():
    e, _ = _world()
    houses = [a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and a.buildings
              and all((obras.kind_of(b), getattr(b.chain, "name", None)) != ("workshop", "grain") for b in a.buildings)][:5]
    for a in houses:
        a.gold += 4000.0
        assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    c = houses[-1]
    keep, c.gold = c.gold, 0.0
    aa._crown_fine(e, c, 100.0, e.turn)                               # a fine laid long ago, unpaid: a cause
    c.gold, loan = keep, e.politics.owed_by(c.name, P.CROWN)[-1]
    loan["due"] = e.turn - config.REVOKE_DEBT_TURNS
    o = aa.orders_open(e, aa.GOVERNOR)
    text = "\n".join(o["help"])
    grants = [ln for ln in text.splitlines() if '"licence":"request"' in ln and '"GRANT"' in ln]
    assert len(grants) == config.GOV_BRIEF_REQUESTS and "2 more licence requests wait" in text, text
    assert any('"REVOKE"' in ln and c.name in ln and "owes the Crown 100" in ln for ln in text.splitlines()), text
    assert set(h.name for h in houses[:3]) <= set(o["houses"]) and c.name in o["houses"]
    import json
    assert '"request"' in json.dumps(aa.decision_schema(e, aa.GOVERNOR, ["calm"]))


def test_a_pending_request_takes_the_place_of_the_found_lines():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    o = aa.orders_open(e, a.name)
    text = "\n".join(o["help"])
    assert "Your licence request for the panadería is before the Governor" in text and '"FOUND"' not in text


def test_a_book_saved_before_has_no_requests():
    e, _ = _world()
    e.politics.__dict__.pop("licence_requests", None)
    assert e.politics.open_requests() == [] and e.politics.open_request("X") is None


# ---------------------------------------------------------------- the player too (Daniel: "Player too")
def _player_key(p):
    return next(k for k in sorted(BUILDING_CATALOGUE) if p.licence_due(k) > 0 and not k.startswith("farm:water"))


def test_the_players_building_waits_for_the_governor_and_is_built_on_his_grant():
    e, p = _world(player="comerciante")
    p.gold = 6000.0
    k = _player_key(p)
    assert e.player_licence_asks(k)
    ok, gate, msg, budget = player_gates.building(e, p, k, 200)
    assert ok and "pide al Gobernador" in msg, msg                     # no favour asked: he decides
    with pytest.raises(ValueError):
        p.add_player_building(e, k, operating_budget=budget)          # not around the request
    req = e.player_request_licence(k, budget)
    assert e.player_licence()["request"]["id"] == req["id"] and e.player_licence()["by_request"]
    assert player_gates.building(e, p, k, 200)[1] == "rate"
    gold, chest, n = p.gold, e.governor.treasury, len(p.buildings)
    assert _gov(e, verb="GRANT", house=p.name, licence="request")["applied"]
    assert req["status"] == "granted" and len(p.buildings) == n + 1
    assert e.governor.treasury == chest + req["fee"] and p.gold < gold - req["fee"]
    assert e.player_licence()["answered"][-1]["status"] == "granted"
    assert abs(e.run_turn()["flows"]["unexplained"]) < 1.0


def test_the_players_own_trade_needs_no_request():
    e, p = _world(player="hacendado")
    own = next(k for k in sorted(BUILDING_CATALOGUE) if p.licence_due(k) == 0)
    assert not e.player_licence_asks(own)


def test_under_the_rule_governor_the_player_builds_at_once():
    e, p = _world(model=False, player="comerciante")
    assert not e.player_licence_asks(_player_key(p)) and not e.player_licence()["by_request"]


# ---------------------------------------------------------------- QA 2026-12-22 (the Governor's say): F1, F2, F3

def test_unanswered_the_rule_reads_the_favour_the_house_stood_at_when_it_asked():
    e, _ = _world()
    a = _house(e)
    need = float(P._cfg("GOV_RULE_FAVOUR_LICENCE"))
    _favour(e, a.name, need + 1)                                      # just enough, as the rule houses give
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req = e.politics.open_request(a.name)
    assert req["favour"] >= need and e.politics.favour(a.name, req["decide_by"]) < need     # it fades while it waits
    aa.licence_requests_step(e, req["decide_by"])
    assert req["status"] == "granted" and req["by"] == "rule"


def test_a_rule_house_with_a_request_waiting_neither_gives_nor_asks_again(monkeypatch):
    e, _ = _world()
    monkeypatch.setattr(config, "RULE_FOUND_ON", True)
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    gifts = len(e.politics.gifts)
    monkeypatch.setattr(aa, "_found", lambda *x, **k: (_ for _ in ()).throw(AssertionError("asked again")))
    for t in range(e.turn, e.turn + 3):
        aa.rule_house_founds(e, t)
    assert not [g for g in e.politics.gifts[gifts:] if g["from"] == a.name]


def test_with_a_model_governor_a_house_without_favour_sees_found_and_no_favour_line():
    e, _ = _world()
    a = _house(e)
    text = "\n".join(aa.orders_open(e, a.name)["help"])
    assert "needs the Governor's favour" not in text and '"FOUND"' in text
    e.governor_is_agent = False
    assert "needs the Governor's favour" in "\n".join(aa.orders_open(e, a.name)["help"])


def test_his_briefing_names_at_most_three_houses_with_a_cause():
    e, _ = _world()
    for c in [a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and a.buildings][:5]:
        aa._convict(e, c, [{"good": "cloth", "qty": 0, "cost": 1.0, "status": "hidden"}], e.turn)
    text = "\n".join(aa.orders_open(e, aa.GOVERNOR)["help"])
    lines = [ln for ln in text.splitlines() if "convicted of contraband" in ln]
    assert len(lines) == config.GOV_BRIEF_CAUSES, text


def test_a_grant_passes_the_one_new_building_gate_again(monkeypatch):
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req, gold = e.politics.open_request(a.name), a.gold
    monkeypatch.setattr(config, "FOUND_MAX_OPEN", 0)                  # as if another new building were under way
    assert _gov(e, verb="GRANT", house=a.name, licence="request")["applied"]
    assert req["status"] == "failed" and a.gold == gold and not e.obras.pending_new(a)


def test_a_grant_to_a_broken_house_fails():
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    req, gold, chest = e.politics.open_request(a.name), a.gold, e.governor.treasury
    a.bankrupt = True
    assert _gov(e, verb="GRANT", house=a.name, licence="request")["applied"]
    assert req["status"] == "failed" and "ya no está" in req["note"] and a.gold == gold and e.governor.treasury == chest


def test_deny_answers_the_house_it_names_and_no_other():
    e, _ = _world()
    houses = [a for a in e.agents if isinstance(a, Casa) and not a.bankrupt and a.buildings
              and all((obras.kind_of(b), getattr(b.chain, "name", None)) != ("workshop", "grain") for b in a.buildings)][:2]
    for a in houses:
        a.gold += 4000.0
        assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    assert _gov(e, verb="DENY", house=houses[1].name, licence="request")["applied"]
    assert e.politics.open_request(houses[0].name)["status"] == "open" and e.politics.open_request(houses[1].name) is None


def test_switched_off_the_governor_cannot_answer_a_request(monkeypatch):
    e, _ = _world()
    a = _house(e)
    assert aa.apply_order(e, a.name, FOUND, e.turn)["applied"]
    monkeypatch.setattr(config, "LICENCE_REQUESTS_ON", False)
    for v in ("GRANT", "DENY"):
        assert _gov(e, verb=v, house=a.name, licence="request")["gate"] == "legality"


def test_a_favoured_player_still_cannot_build_around_the_request():
    e, p = _world(player="comerciante")
    p.gold = 6000.0
    _favour(e, p.name, 500.0)                                         # the favour gate alone would let it pass
    with pytest.raises(ValueError, match="model Governor decides"):
        p.add_player_building(e, _player_key(p), operating_budget=100)
    e.player_request_licence(_player_key(p), 100)
    with pytest.raises(ValueError, match="one at a time"):
        e.player_request_licence(_player_key(p), 100)
