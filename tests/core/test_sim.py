"""The simulation's own safety net: determinism, the turn log, money and goods conserved, eras, guilds, letters,
families, hiring. Cut from tests/whole/test_sim.py on 2026-12-21 (docs/project/PARTITION_PLAN.md, phase 1b)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from c1600.sim import config
import pytest
from c1600.sim.engine import SimEngine


TURN_LOG_KEYS = {"turn", "events", "agent_actions", "trades", "market", "town",
                 "governor", "agents", "world", "fleets"}
AGENT_KEYS = {"archetype", "agent_type", "gold", "true_cash_flow", "inventory",
              "sold_last_turn", "stm", "buildings"}


def _run(seed, turns):
    e = SimEngine(seed=seed, verbose=False)
    for _ in range(turns):
        e.run_turn()
    return e


def _fingerprint(e):
    return (round(sum(a.gold for a in e.agents), 4), round(e.governor.treasury, 4),
            sum(a.bankrupt for a in e.agents),
            tuple(round(p, 4) for p in e.log[-1]["market"].values()))


@pytest.mark.slow
def test_same_seed_same_run():
    assert _fingerprint(_run(1700, 30)) == _fingerprint(_run(1700, 30))


@pytest.mark.parametrize("seed", [1700, 1701, 1702])
@pytest.mark.slow
def test_smoke_60_turns(seed):
    e = _run(seed, 60)
    assert len(e.log) == 60


def test_turn_log_contract():
    log = _run(1700, 3).log[-1]
    assert TURN_LOG_KEYS <= set(log)
    assert all(isinstance(v, float) for v in log["market"].values())
    casa = next(a for a in log["agents"] if a.get("buildings"))
    assert AGENT_KEYS <= set(casa)


@pytest.mark.slow
def test_market_clearing_does_not_conjure_goods():
    """Units held by houses plus the town reserve may only fall during clearing
    (households consume). Before Dec 2026 merchants received export cargo that
    no seller gave up."""
    e = SimEngine(seed=1700, verbose=False)
    real_clear = e.market.clear
    worst = [0.0]

    def units():
        return (sum(q for a in e.agents for q in a.inventory.values())
                + sum(e.town.endowment.values()))

    def clear(*args, **kw):
        before = units()
        out = real_clear(*args, **kw)
        worst[0] = max(worst[0], units() - before)
        return out

    e.market.clear = clear
    for _ in range(20):
        e.run_turn()
    assert worst[0] < 0.5


def test_buildings_report_production():
    e = _run(1700, 5)
    made = [b["production_this_turn"] for a in e.log[-1]["agents"] for b in a.get("buildings", [])]
    assert any(made), "every building snapshot has empty production_this_turn"


@pytest.mark.slow
def test_money_only_moves_through_named_flows():
    """Open economy: the money stock changes only by named outside flows.
    A few PoE of rounding per turn is tolerated; a new unnamed sink is not."""
    e = _run(1700, 60)
    worst = max(abs(log["flows"]["unexplained"]) for log in e.log)
    total = sum(abs(log["flows"]["unexplained"]) for log in e.log)
    assert worst < 1 and total < 5, (worst, total)


def test_no_savings_skim():
    e = _run(1700, 10)
    assert not any(ev["name"] == "STRATA_REINVEST" for log in e.log for ev in log["events"])


def test_every_good_has_an_era():
    from c1600.sim import resources as r
    assert set(r.RESOURCES) <= set(r.GOOD_ERA_FROM)
    assert set(r.GOOD_ERA_FROM.values()) <= set(r.ERAS)
    assert len(r.goods_in_era(None)) == len(r.RESOURCES)
    assert "rum" not in r.goods_in_era(1600) and "rum" in r.goods_in_era(1650)
    houses = _run(1700, 1).log[-1]["agents"]
    assert all(a["era_from"] in r.ERAS for a in houses if a["agent_type"] == "casa")


@pytest.mark.slow
def test_1600_scenario_has_no_later_content():
    from c1600.sim import resources as r
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(30):
        e.run_turn()
    later = set(r.RESOURCES) - set(r.goods_in_era(1600))
    log = e.log[-1]
    assert all(a["era_from"] <= 1600 for a in log["agents"] if a["agent_type"] == "casa")
    traded = {t["resource"] for L in e.log for t in L["trades"]}
    assert not (traded & later), traded & later
    assert max(abs(L["flows"]["unexplained"]) for L in e.log) < 10


def test_blended_scenario_keeps_every_house():
    # 59 roster houses (engine._DEFAULT_ROSTER, all spawned; 57 before casabe, E80 S3) + 2 bodegas + 5 merchants
    # + 2 cisterns (agua.ROSTER)
    assert len(SimEngine(seed=1700, verbose=False).agents) == 68


def test_1600_households_buy_molasses_and_cured_tobacco(monkeypatch):
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    assert e.town._last_demand.get("molasses", 0) > 0 and e.town._last_demand.get("cured_tobacco", 0) > 0
    blended = SimEngine(seed=1700, verbose=False)
    blended.run_turn()
    assert blended.town._last_demand.get("molasses", 0) > 0          # with the needs, molasses meets drink in every era (N6)


def test_crown_buys_gold_in_1600():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(15):
        e.run_turn()
    bought = [t for L in e.log for t in L["trades"] if t["buyer"] == "CORONA"]
    assert bought and {t["resource"] for t in bought} <= {"gold_bar", "gold_dust"}    # dust since E65 (a mine's, unsold)
    assert "gold_bar" in {t["resource"] for t in bought}
    assert any("gold bought by the Crown" in k for L in e.log for k in L["flows"]["outside"])


def _clothing_sim():
    from c1600.orders import agent_actions
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(4):
        e.run_turn()
    e.messages = type(e.messages)()          # a clean letter book: rule houses may already have written (marriages)
    return e, agent_actions, "Casa Aguirre", "Compañía de Algodón"


def test_gremio_forms_holds_the_floor_and_shares_the_market():
    e, aa, a, b = _clothing_sim()
    assert aa.apply(e, "Molino del Río", "GREMIO clothing 24", e.turn)[0] is False      # standing: not a maker
    assert aa.apply(e, a, "JOIN clothing", e.turn)[0] is False                           # nothing proposed yet
    assert aa.apply(e, a, "GREMIO clothing 24", e.turn)[0]
    assert aa.apply(e, a, "JOIN clothing", e.turn)[0] is False                           # cannot accept one's own
    assert aa.apply(e, b, "JOIN ropa", e.turn, {"clothing": "ropa"})[0]
    assert e.gremios.gremios["clothing"].members == [a, b]
    sold = {}
    for _ in range(6):
        for ag in e.agents:                     # both members ask the floor, as a member keeping it does
            if ag.name in (a, b):
                for bld in ag.buildings:
                    if "clothing" in getattr(bld, "ask_prices", {}):
                        bld.player_price_targets["clothing"] = 24.0
        log = e.run_turn()
        sold = {}
        for tr in log["trades"]:
            if tr["resource"] == "clothing" and tr["buyer"] == "TOWN" and tr["seller"] in (a, b):
                assert tr["price"] >= 24 * 0.995                                         # the floor holds
                sold[tr["seller"]] = sold.get(tr["seller"], 0.0) + tr["qty"]
        assert abs(log["flows"]["unexplained"]) < 1.0
    assert len(sold) == 2 and min(sold.values()) > 0.3 * max(sold.values())              # both sell: shared, not cheapest-first
    assert log["gremios"]["gremios"]["clothing"]["floor"] == 24.0
    assert aa.apply(e, b, "LEAVE clothing", e.turn)[0] and "clothing" not in e.gremios.gremios


def test_gremio_breach_is_fined_then_expelled_and_money_is_conserved():
    e, aa, a, b = _clothing_sim()
    aa.PERSISTENT_HOUSES = {a, b}
    try:
        aa.apply(e, a, "GREMIO clothing 24", e.turn)
        aa.apply(e, b, "JOIN clothing", e.turn)
        ok, msg = aa.apply(e, b, "PRICE clothing -20%", e.turn)
        assert ok and "infracción" in msg
        treasury_events = []
        for _ in range(8):
            log = e.run_turn()
            treasury_events += [x for x in log["gremios"]["events"] if x["kind"] in ("breach", "expelled", "dissolved")]
            assert abs(log["flows"]["unexplained"]) < 1.0
        kinds = [x["kind"] for x in treasury_events]
        assert kinds.count("breach") == config.GREMIO_MAX_BREACHES and "expelled" in kinds and "dissolved" in kinds
        assert aa.apply(e, a, "GREMIO clothing 24", e.turn)[0]
        assert aa.apply(e, b, "JOIN clothing", e.turn)[0] is False                       # barred
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_governor_orders_and_petitions_pass_the_same_gates():
    e, aa, a, b = _clothing_sim()
    gov = aa.GOVERNOR
    assert aa.apply(e, a, "TAX 3%", e.turn) == (False, "sólo el Gobernador puede ordenar eso")
    assert aa.apply(e, gov, "PRICE clothing -10%", e.turn)[0] is False and aa.last_decision["gate"] == "standing"
    assert aa.apply(e, a, "PETITION TARIFF clothing 60%", e.turn)[0]
    assert aa.apply(e, a, "PETITION TAX 3%", e.turn)[0] is False and aa.last_decision["gate"] == "rate"
    assert aa.apply(e, b, "PETITION TAX 2%", e.turn)[0]
    ok, msg = aa.apply(e, gov, "TARIFF clothing 60%", e.turn)                 # 25% -> 40%: one step
    assert ok and e.directives.trade_policy.import_tariff("clothing") == 0.40 and "granted in part" in msg
    assert aa.last_decision["house"] == gov and aa.last_decision["passed"]    # same decision record
    assert aa.apply(e, gov, "DENY " + b, e.turn)[0] and not e.petitions.open
    before = e.governor.tax_rate
    assert aa.apply(e, gov, "TAX 9%", e.turn)[0] and abs(e.directives.tax_rate_override - (before + 0.01)) < 1e-9
    e.governor.treasury = 500.0
    assert aa.apply(e, gov, "SPEND guardias 45", e.turn)[0]
    assert aa.apply(e, gov, "SPEND patrullas 900", e.turn)[0] and e.directives.spending_orders["patrols"] == 120.0   # rate
    e.governor.treasury = 100.0
    assert aa.apply(e, gov, "SPEND escolta 100", e.turn)[0] is False and aa.last_decision["gate"] == "means"
    assert aa.apply(e, gov, "SPEND patrullas auto", e.turn)[0] and "patrols" not in e.directives.spending_orders
    e.governor.treasury = 5000.0
    assert aa.apply(e, gov, "SPEND guarnición 300", e.turn)[0]
    log = e.run_turn(); log = e.run_turn()
    assert log["governor"]["situado_received"] == 600.0 and log["governor"]["garrison_spend"] == 300.0
    assert log["flows"]["outside"]["CORONA:situado"] == 600.0
    assert abs(log["governor"]["tax_rate"] - (before + 0.01)) < 1e-9 and log["governor"]["guards_spend"] == 45.0
    assert [p["outcome"] for p in log["petitions"]["closed"]] == ["granted in part", "denied"]
    assert abs(log["flows"]["unexplained"]) < 1.0
    assert aa.apply(e, gov, "TAX auto", e.turn)[0] and e.directives.tax_rate_override is None


def test_buyers_judge_each_offer_by_its_own_price():
    """A seller far above the rest is not simply handed what the cheap ones could not supply."""
    def sold_by_dear(flag):
        old = config.DEMAND_AT_OFFER_PRICE
        config.DEMAND_AT_OFFER_PRICE = flag
        try:
            e, aa, a, b = _clothing_sim()
            for ag in e.agents:
                if ag.name == a:
                    for bld in ag.buildings:
                        if "clothing" in getattr(bld, "ask_prices", {}):
                            bld.player_price_targets["clothing"] = 110.0
            total = 0.0
            for _ in range(6):
                log = e.run_turn()
                total += sum(tr["qty"] for tr in log["trades"]
                             if tr["resource"] == "clothing" and tr["buyer"] == "TOWN" and tr["seller"] == a)
                assert abs(log["flows"]["unexplained"]) < 1.0
            return total
        finally:
            config.DEMAND_AT_OFFER_PRICE = old
    assert config.DEMAND_AT_OFFER_PRICE is True
    assert sold_by_dear(True) < 0.6 * sold_by_dear(False)


def test_typed_orders_narrowed_schema_preview_and_gates():
    e, aa, a, b = _clothing_sim()
    op = aa.orders_open(e, a)
    assert "PRICE" in op["verbs"] and "TAX" not in op["verbs"] and "clothing" in op["goods"] and "rum" not in op["goods"]
    assert "JOIN" not in op["verbs"]                                         # nothing on the table to join
    gov = aa.orders_open(e, aa.GOVERNOR)
    assert {"TAX", "TARIFF", "SPEND"} <= set(gov["verbs"]) and "PRICE" not in gov["verbs"] and "DENY" not in gov["verbs"]
    sch = aa.decision_schema(e, a, ["calculador"])
    assert sch["properties"]["orders"]["items"]["properties"]["verb"]["enum"] == op["verbs"]
    orders = [{"verb": "HIRE", "n": 4, "where": "workshop"}, {"verb": "PRICE", "good": "clothing", "pct": -10},
              {"verb": "PRICE", "good": "rum", "pct": 5}]
    before = dict(aa.last_decision)
    next(x for x in e.agents if x.name == a).inventory["cloth"] = 200.0     # cloth on hand and hands busy: the hire gates pass
    for tl in e.log[-config.AGENT_HIRE_USE_TURNS:]:
        for row in next(x for x in tl["agents"] if x["name"] == a)["buildings"]:
            row["production_this_turn"] = {"clothing": 99}
    seen = aa.preview(e, a, orders, e.turn)
    assert [r["applied"] for r in seen] == [True, True, False] and seen[1]["effect"].endswith("pesos")
    house = next(x for x in e.agents if x.name == a)
    assert all(not bld.player_price_targets and bld.player_worker_target is None for bld in house.buildings)   # undone
    assert aa.last_decision == before                                        # and nothing recorded
    done = aa.apply_orders(e, a, orders + [{"verb": "HOLD"}], e.turn)
    assert [r["applied"] for r in done] == [True, True, False, False] and done[3]["gate"] == "rate"
    assert done[0]["text"] == "HIRE 4 sastrería" and "oficiales" in done[0]["effect"]
    aa.apply_orders(e, a, [{"verb": "GREMIO", "good": "clothing", "floor": 30}], e.turn)
    assert "JOIN" in aa.orders_open(e, b)["verbs"] and "JOIN" not in aa.orders_open(e, a)["verbs"]
    aa.apply_orders(e, a, [{"verb": "PETITION", "petition": {"verb": "TARIFF", "good": "clothing", "rate": 40}}], e.turn)
    assert "DENY" in aa.orders_open(e, aa.GOVERNOR)["verbs"] and "PETITION" not in aa.orders_open(e, a)["verbs"]


def test_messages_offer_accept_deal_and_gremio_conserve_money():
    e, aa, a, b = _clothing_sim()
    A, B = aa._find_agent(e, a), aa._find_agent(e, b)
    B.inventory["cloth"] = 30.0
    before = e.money_stock()
    r = aa.apply_order(e, b, {"verb": "OFFER", "to": "casa aguirre", "terms": {"verb": "SELL", "good": "cloth", "qty": 20, "price": 7},
                              "words": "Paño de mi molino."}, e.turn)
    assert r["applied"] and r["text"] == "OFFER Casa Aguirre: SELL cloth 20 a 7 la pieza"
    assert aa.apply_order(e, b, {"verb": "OFFER", "to": a, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 28}}, e.turn)["applied"]
    assert aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 99}, e.turn)["gate"] == "standing"
    assert aa.apply_order(e, b, {"verb": "ACCEPT", "ref": 1}, e.turn)["applied"] is False        # not addressed to it
    cloth_a = float(A.inventory.get("cloth", 0.0))
    assert aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 1}, e.turn)["applied"]
    assert A.inventory["cloth"] == cloth_a + 20 and B.inventory["cloth"] == 10
    assert abs(e.money_stock() - before) < 1e-6                                                   # a transfer, not a mint
    assert aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 2}, e.turn)["applied"]
    assert e.gremios.gremios["clothing"].members == [b, a] and e.gremios.gremios["clothing"].floor == 28
    assert aa.apply_order(e, a, {"verb": "OFFER", "to": aa.GOVERNOR, "terms": {"verb": "BUY", "good": "cloth", "qty": 5, "price": 9}},
                          e.turn)["applied"] is False
    sent = [aa.apply_order(e, a, {"verb": "SAY", "to": b, "words": "Palabra {}.".format(i)}, e.turn)["applied"] for i in range(4)]
    assert sent.count(True) == config.MSG_MAX_PER_TURN and sent[-1] is False            # a cap on messages a turn
    log = e.run_turn()
    assert abs(log["flows"]["unexplained"]) < 1.0 and any(m["kind"] == "SAY" for m in log["messages"]["recent"])


def test_rule_houses_answer_offers_and_offers_lapse():
    e, aa, a, b = _clothing_sim()
    r = aa.apply_order(e, a, {"verb": "OFFER", "to": "Taller Moreau", "terms": {"verb": "BUY", "good": "cloth", "qty": 1, "price": 30}}, e.turn)
    assert r["applied"]
    seller = aa._find_agent(e, "Taller Moreau")
    seller.inventory["cloth"] = 5.0
    log = e.run_turn()
    out = [x for x in log["messages"]["events"] if x.get("kind") == "OUTCOME"]
    assert out and out[0]["outcome"] == "accepted"                    # a generous price, stock in store: the rule says yes
    aa.PERSISTENT_HOUSES = {b}
    try:
        assert aa.apply_order(e, a, {"verb": "OFFER", "to": b, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 30}}, e.turn)["applied"]
        for _ in range(config.MSG_OFFER_TTL + 1):
            log = e.run_turn()
        # a cast house that never answers: it lapses (the offer made here; a rule house may write it a letter of its own
        # meanwhile, which the seed's draws decide)
        assert not [m for m in e.messages.open.values() if m["from"] == a and m["to"] == b]
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_relations_record_what_passed_between_two_houses_and_the_chronicle_tells_it(monkeypatch):
    for _s in ("RULE_GREMIO_ON", "RULE_BORROW_ON", "RULE_SMUGGLE_ON", "RULE_DENOUNCE_ON", "RULE_PETITION_ON"):
        monkeypatch.setattr(config, _s, False)        # only the moves this test makes (the rule houses' openings: tests/core/test_rule_openers.py)
    e, aa, a, b = _clothing_sim()
    aa.PERSISTENT_HOUSES = {a, b, "Obraje de Getsemaní"}          # nobody answers by rule in this test
    try:
        aa.apply_order(e, b, {"verb": "OFFER", "to": a, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 30}}, e.turn)
        aa.apply_order(e, a, {"verb": "REJECT", "ref": 1}, e.turn)
        aa.apply_order(e, b, {"verb": "OFFER", "to": a, "terms": {"verb": "GREMIO", "good": "clothing", "floor": 26}}, e.turn)
        aa.apply_order(e, a, {"verb": "ACCEPT", "ref": 2}, e.turn)
        aa.apply_order(e, a, {"verb": "PETITION", "petition": {"verb": "TAX", "rate": 3}}, e.turn)
        aa.apply_order(e, aa.GOVERNOR, {"verb": "DENY", "house": a}, e.turn)
        aa.apply_order(e, a, {"verb": "PRICE", "good": "clothing", "pct": -30}, e.turn)       # under the floor
        told = []
        for _ in range(4):
            log = e.run_turn()
            told += log["chronicle"]
        pair = log["relations"]["|".join(sorted((a, b)))]
        assert pair["by"][b]["offered_gremio"] == 2 and pair["by"][a]["rejected"] == 1 and pair["by"][a]["accepted"] == 1
        assert pair["guild_turns"] >= 1 and pair["by"][a].get("broke_floor", 0) >= 1
        from c1600.systems import relations
        mine = " ".join(relations.lines_for(log["relations"], b))
        assert a in mine and "you made 2 (it accepted 1, refused 1)" in mine and "floor broken by you 0 times, by it" in mine
        gov = " ".join(relations.lines_for(log["relations"], a))
        assert "petitions: 1 filed; granted 0, in part 0, denied 1" in gov
        text = " ".join(told)
        assert "propone a Casa Aguirre un gremio de ropa" in text and "Queda formado el gremio de ropa" in text
        assert "por debajo de la postura" in text and "El Gobernador deniega la petición de Casa Aguirre" in text
    finally:
        aa.PERSISTENT_HOUSES = set()


def test_the_chronicle_tells_every_world_event_in_spanish():
    from c1600.sim import chronicle; from c1600.sim import events as ev
    names = set(re.findall(r'name="([^"]+)"', open(ev.__file__, encoding="utf-8").read())) - {"Import Shipment"}
    assert names and names <= set(chronicle.WORLD_ES), sorted(names - set(chronicle.WORLD_ES))
    assert chronicle.entries({"events": [{"name": "Earthquake", "description": "Tremors..."}]}) == [chronicle.WORLD_ES["Earthquake"]]


@pytest.mark.slow
def test_options_table_projects_without_touching_the_real_city():
    import json as _json; from c1600.orders import agent_actions as aa
    def run(project):
        e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
        sig, table = [], []
        for t in range(9):
            log = e.run_turn()
            if project and t in (4, 7):
                table = aa.options(e, "Casa Aguirre")
                aa.options(e, "Compañía de Algodón")
            sig.append(_json.dumps({"m": log["market"], "f": log["flows"]}, sort_keys=True, default=str) + str(round(e.money_stock(), 4)))
        return sig, table, e
    plain, _, _ = run(False)
    projected, table, e = run(True)
    assert plain == projected                                         # the real simulation never notices
    text = "\n".join(table)
    assert "change nothing" in text and "PRICE clothing -10%" in text and "HIRE 4 sastrería" in text and "unsold at end" in text
    assert "...and rivals cut 10% too" in text and "...and rivals raise 10% too" in text
    assert len(e.log) == 9 and aa._DRY is False
    from c1600.sim import ledger
    assert ledger.CURRENT is e.ledger


@pytest.mark.slow
def test_every_house_is_a_family_that_ages_dies_and_is_succeeded():
    a = _run(1700, 24)
    b = _run(1700, 24)
    pa, pb = a.log[-1]["people"], b.log[-1]["people"]
    assert pa["households"] == pb["households"]                              # the people have their own, seeded dice
    assert set(pa["households"]) >= {x.name for x in a.agents} and pa["year"] == 24 // config.TURNS_PER_YEAR
    kinds = [x["kind"] for L in a.log for x in L["people"]["events"]]
    assert "succession" in kinds and "birth" in kinds
    told = " ".join(line for L in a.log for line in L["chronicle"])
    assert "Muere don" in told and ("hereda su hijo" in told or "sobrino" in told or "mayordomo" in told)
    assert all(abs(L["flows"]["unexplained"]) < 1.0 for L in a.log)
    assert all(h["head"] and h["head"]["alive"] for h in pa["households"].values() if not h["steward"])


def test_marriage_by_letter_moves_the_dowry_and_makes_kin_and_can_pass_a_house_to_the_son_in_law():
    e, aa, a, b = _clothing_sim()
    P = e.people
    A, B = P.households[a], P.households[b]
    for h, sex, nm in ((A, "m", "Diego"), (B, "f", "Leonor")):            # a son of age in one house, a daughter in the other
        h["members"] = [p for p in h["members"] if p["role"] != "child"]
        h["members"].append(dict(P._person(sex, 22, h["surname"], "child"), name=nm))
    assert aa.apply_order(e, a, {"verb": "OFFER", "to": b, "terms": {"verb": "MARRY", "son_of": b, "dowry": 100}}, e.turn)["applied"] is False
    before = e.money_stock()
    ga, gb = aa._find_agent(e, a).gold, aa._find_agent(e, b).gold
    r = aa.apply_order(e, a, {"verb": "OFFER", "to": b, "terms": {"verb": "MARRY", "son_of": a, "dowry": 300}}, e.turn)
    assert r["applied"] and "MARRY" in r["text"]
    assert "MARRY" in aa.decision_schema(e, a, ["calculador"])["properties"]["messages"]["items"]["properties"]["terms"]["properties"]["verb"]["enum"]
    assert aa.apply_order(e, b, {"verb": "ACCEPT", "ref": 1}, e.turn)["applied"]
    assert aa._find_agent(e, a).gold == ga + 300 and aa._find_agent(e, b).gold == gb - 300 and abs(e.money_stock() - before) < 1e-6
    assert P.kin[a] == [b] and P.kin[b] == [a] and P.eligible(a, "m") is None
    log = e.run_turn()
    assert any("casa con doña Leonor" in line for line in log["chronicle"])
    assert log["relations"]["|".join(sorted((a, b)))]["kin"] is True
    from c1600.systems import people
    assert "Kin by marriage: " + b in "\n".join(people.household_lines(log["people"], a))
    # Algodón's head dies with no son: the house passes to the son-in-law, of Aguirre's family
    B["members"] = [p for p in B["members"] if not (p["role"] == "child" and p["sex"] == "m")]
    P._succeed(b, e.turn)
    assert B["held_by"] == a and P.head(b)["name"] == "Diego"


@pytest.mark.slow
def test_residencia_confirms_or_removes_the_governor_on_the_record():
    from c1600.systems import residencia
    a = _run(1700, 13)
    res = a.log[-1]["residencia"]
    assert res["last"] and res["last"]["turn"] == config.RESIDENCIA_EVERY_YEARS * config.TURNS_PER_YEAR and res["term"] == 2
    assert any("Residencia: el gobernador" in line for L in a.log for line in L["chronicle"])
    # A Governor who pays no garrison and lets the chest fill is removed, and another man arrives.
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    from c1600.orders import agent_actions as aa
    e.run_turn()
    assert aa.apply(e, aa.GOVERNOR, "SPEND garrison 0", e.turn)[0]
    first = e.residencia.governor["name"]
    told = []
    for _ in range(12):
        log = e.run_turn()
        told += log["chronicle"]
    last = log["residencia"]["last"]
    assert last["removed"] and "garrison" in last["failed"] and e.residencia.governor["name"] != first
    assert any("es depuesto por" in line for line in told)
    text = "\n".join(residencia.lines(log["residencia"]))
    assert "Your residencia: the Crown audits this term in" in text and "was REMOVED" in text


@pytest.mark.slow
def test_rule_houses_seek_marriages_through_the_same_gates():
    married = 0
    for seed in (1700, 42):
        e = _run(seed, 40)
        married += sum(1 for L in e.log for x in L["people"]["events"] if x["kind"] == "marriage")
        assert all(abs(L["flows"]["unexplained"]) < 1.0 for L in e.log)
    assert married >= 1


def test_the_buildings_table_shows_where_input_is_short_and_hiring_names_each_building():
    from c1600.orders import agent_actions
    sim = SimEngine(seed=1700, verbose=False)
    for _ in range(5):
        sim.run_turn()
    o = agent_actions.orders_open(sim, "Compañía de Algodón", None)
    rows = {r["where"]: r for r in o["buildings"]}
    assert set(rows) == {"farm", "mill", "workshop"}
    w = rows["workshop"]
    assert w["takes"].endswith("cloth") and w["can_make"] is not None and w["enough_for"] is not None
    assert rows["farm"]["can_make"] is None and rows["farm"]["on_hand"] is None
    hire = [l for l in o["help"] if '"verb":"HIRE"' in l]
    assert len(hire) == 3 and all('"where":"{}"'.format(r["name"]) in "".join(hire) for r in rows.values())
    a = next(x for x in sim.agents if x.name == "Compañía de Algodón")
    a.inventory["cloth"] = 0.0                       # no cloth, and the mill made none: the workshop's hands will stand idle
    for b in a.buildings:
        b.production_this_turn = {}
    w = {r["where"]: r for r in agent_actions.orders_open(sim, "Compañía de Algodón", None)["buildings"]}["workshop"]
    assert w["enough_for"] == 0 and w["can_make"] > 0


def test_no_more_hands_are_hired_where_the_input_does_not_feed_those_already_there():
    from c1600.orders import agent_actions
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    a.inventory["cloth"] = 0.0
    r = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]
    assert not r["applied"] and r["gate"] == "means" and "primero insumo" in r["message"]
    a.inventory["cloth"] = 60.0
    r = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]
    assert r["applied"]
    al = next(x for x in sim.agents if x.name == "Compañía de Algodón")       # a farm takes no input: never gated
    assert agent_actions.apply_orders(sim, al.name, [{"verb": "HIRE", "n": 2, "where": "farm"}], sim.turn)[0]["applied"]


def test_skill_of_the_hands_is_off_by_default_and_when_on_hiring_dilutes_and_work_teaches(monkeypatch):
    sim = SimEngine(seed=1700, verbose=False)
    b = next(x for a in sim.agents for x in a.buildings if getattr(x, "building_type", "") == "workshop")
    assert not config.SKILLS_ENABLED and b.skill_mult() == 1.0 and b.skill_wage_mult() == 1.0
    b.skill_tick(True)
    assert b.skill == config.SKILL_START                      # off: nothing moves
    monkeypatch.setattr(config, "SKILLS_ENABLED", True)
    b.workers, b._skill_hands, b.skill = 10, 10, 3.0
    assert abs(b.skill_mult() - 1.10) < 1e-9 and abs(b.skill_wage_mult() - 1.06) < 1e-9 and b.skill_level() == 3
    monkeypatch.setattr(config, "SKILL_NEW_HAND", 1.0)
    b.workers = 20                                            # ten new hands at level 1: the average falls to 2
    b.skill_tick(False)
    assert abs(b.skill - 2.0) < 1e-9 and b._skill_hands == 20
    b.skill_tick(True)                                        # a turn of work
    assert abs(b.skill - (2.0 + config.SKILL_LEARN["workshop"])) < 1e-9
    b.workers = 5                                             # dismissing changes nothing
    b.skill_tick(False)
    assert abs(b.skill - (2.0 + config.SKILL_LEARN["workshop"])) < 1e-9
    b.skill = 9.0
    b.skill_tick(True)
    assert b.skill == config.SKILL_MAX


def test_no_more_hands_where_those_already_there_stood_idle_these_last_turns():
    from c1600.orders import agent_actions
    sim = SimEngine(seed=1700, verbose=False)
    for _ in range(4):
        sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    b = next(x for x in a.buildings if x.building_type == "workshop")
    a.inventory["cloth"] = 200.0                               # cloth in store now, so the first gate lets it pass
    for tl in sim.log[-3:]:                                     # ...but the books say the hands made nothing for three turns
        me = next(x for x in tl["agents"] if x["name"] == "Casa Aguirre")
        for row in me["buildings"]:
            row["workers"], row["production_this_turn"] = 12, {}
    made, could, turns = agent_actions.hands_used(sim, "Casa Aguirre", b)
    assert made == 0 and could > 0 and turns == 3
    r = agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]
    assert not r["applied"] and r["gate"] == "means" and "últimas 3 vueltas" in r["message"]
    for tl in sim.log[-3:]:
        me = next(x for x in tl["agents"] if x["name"] == "Casa Aguirre")
        for row in me["buildings"]:
            row["production_this_turn"] = {"clothing": 99}
    assert agent_actions.apply_orders(sim, "Casa Aguirre", [{"verb": "HIRE", "n": 4, "where": "workshop"}], sim.turn)[0]["applied"]


def test_each_list_in_a_briefing_shows_its_cap_and_counts_the_rest():
    """QA 2026-12-04, finding 4, the reproduction: 45 open debts owed by Casa Aguirre."""
    from c1600.systems import politics; from c1600.systems import cabildo
    loans = [{"id": i, "lender": "Casa {}".format(i), "borrower": "Casa Aguirre", "balance": 100.0 + i, "rate": 0.05, "due": 999}
             for i in range(45)]
    L = politics.lines_for({"loans": loans}, "Casa Aguirre", 10)
    owe = [l for l in L if l.startswith("  You owe")]
    assert len(owe) == config.BRIEFING_MAX_DEBTS and "144" in owe[0]                 # the largest first
    assert any("...and {} more debts you owe".format(45 - config.BRIEFING_MAX_DEBTS) in l for l in L)
    dock = [{"kind": "case", "id": i, "house": "Casa {}".format(i), "against": "Casa Aguirre", "amount": 50.0, "filed": 1} for i in range(9)]
    L = politics.lines_for({"docket": dock}, "Casa Aguirre", 10)
    assert sum(l.startswith("  Case:") for l in L) == config.BRIEFING_MAX_CASES
    cab = {"candidates": ["Casa {}".format(i) for i in range(30)], "motions": [], "tasas": {}}
    line = cabildo.lines_for(cab, "Casa Aguirre", 10)[1]
    assert line.count("Casa ") == config.BRIEFING_MAX_NAMES and "and {} more".format(30 - config.BRIEFING_MAX_NAMES) in line


def test_buyers_rank_offers_by_price_for_the_quality_when_skills_are_on(monkeypatch):
    from c1600.orders import agent_actions
    from c1600.systems.market import Market
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    a = next(x for x in sim.agents if x.name == "Casa Aguirre")
    w = next(b for b in a.buildings if b.building_type == "workshop")
    by_id = {x.id: x for x in sim.agents}

    class Offer:
        agent_id, resource, is_import = a.id, "clothing", False
    w.skill = 4.0
    assert Market.offer_quality(Offer, by_id) == 2 and Market.quality_factor(2) == 1.0          # off: every good is plain
    monkeypatch.setattr(config, "SKILLS_ENABLED", True)
    assert Market.offer_quality(Offer, by_id) == 4 and abs(Market.quality_factor(4) - 1.2) < 1e-9
    Offer.is_import = True
    assert Market.offer_quality(Offer, by_id) == 2                                              # imports are plain
    help_ = "\\n".join(agent_actions.orders_open(sim, "Casa Aguirre", None)["help"])
    assert "skill  quality" in help_ and "  4.0        4" in help_


def test_the_clearing_fills_the_better_good_first_though_it_asks_more(monkeypatch):
    """Two offers of cloth: the better one asks 15% more, under its 20% premium, so the town buys it first (QA, PR #32, 4)."""
    from c1600.systems.market import Market, OrderEntry
    sim = SimEngine(seed=1700, verbose=False)
    sim.run_turn()
    plain, fine = [x for x in sim.agents if not x.bankrupt][:2]
    by_id = {plain.id: plain, fine.id: fine}
    from c1600.sim.resources import BASE_PRICES
    good, base = "clothing", BASE_PRICES["clothing"]

    class Town:
        consumer_budget, tax_collected, endowment = 0.0, 0.0, {}

        def deduct_consumer_spend(self, spent):
            pass

    def clear(quality_on):
        m = Market()
        m._demand_ref = {good: base}
        m.sell_orders = [OrderEntry(plain.id, good, 50.0, base), OrderEntry(fine.id, good, 50.0, base * 1.15)]
        monkeypatch.setattr(Market, "offer_quality", staticmethod(
            lambda o, reg: (4 if o.agent_id == fine.id else 2) if quality_on else 2))
        recs = m._fill_consumer_demand({good: 10.0}, by_id, Town(), sim.turn)[0]
        return [r.seller for r in recs if r.resource == good]

    assert clear(False)[0] == plain.name                          # same quality: the cheaper is taken first
    assert clear(True)[0] == fine.name                            # better quality: the dearer is taken first
