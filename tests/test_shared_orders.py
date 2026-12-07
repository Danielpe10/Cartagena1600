# -*- coding: utf-8 -*-
"""The speakers of a turn with no cast: each is shown the orders open to it, and answers through one schema
in which it can write only those (docs/AGENTS_AND_WORLD.md; run 20261206_225848_s1700_1586: 271 of 599
orders refused, 97 of them HIRE in a building the house did not own, 74 not recognised).

No model is called: the provider is a stand-in that answers from the schema it was sent."""
import contextlib
import io
import itertools
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from c1600.brain import cerebro_cartagena as c
from c1600.orders import agent_actions as aa
from c1600.sim import config
from tools.golden import clean_room

# Refusals that mean "this was never yours to order": the shared schema must make them unwritable.
NOT_YOURS = re.compile(r"la casa no tiene|no tiene talleres|no vende|parte desconocida|casa desconocida|sin licencia|"
                       r"no hay margen|^falta |no se presenta|no hay moción|orden no reconocida|verbo|sólo el Gobernador|"
                       r"no dirige|no hay gremio|ya tiene licencia|no le debe|no debe nada|no es insumo|no usa")
SAMPLE = {"pct": -10, "n": 2, "floor": 3, "amount": 5, "price": 300, "level": 20, "rate": 3}


def _city(turns, start_1586=True, seed=1700, scenario="cartagena_1600"):
    from c1600.sim.engine import SimEngine
    config.START_1586_THIRDS = start_1586
    sim = SimEngine(seed=seed, scenario=scenario) if scenario else SimEngine(seed=seed)
    tl = None
    with contextlib.redirect_stdout(io.StringIO()):
        for _ in range(turns):
            tl = sim.run_turn()
    return sim, tl


@pytest.fixture
def room(monkeypatch):
    monkeypatch.setattr(config, "START_1586_THIRDS", True)
    with clean_room():
        yield


def _orders_of(form):
    """Every order a form lets a speaker write (numbers: one sample each)."""
    p = form["properties"]
    choices = []
    for f in form["required"]:
        if f == "verb":
            continue
        if f == "petition":
            vals = [{"verb": "TAX", "good": None, "rate": 3, "line": None, "amount": None, "auto": None}]
        elif "enum" in p[f]:
            vals = [v for v in p[f]["enum"] if v is not None] or [None]
        else:
            vals = [SAMPLE.get(f)]
        choices.append([(f, v) for v in vals])
    for combo in itertools.product(*choices):
        yield dict([("verb", p["verb"]["enum"][0])] + list(combo))


def _first_answer(schema, pick=None):
    """A stand-in model: for each speaker, the order `pick` chooses among its forms (default: the last one)."""
    out = {}
    for name, entry in schema["properties"].items():
        forms = entry["properties"]["order"]["anyOf"]
        form = (pick or (lambda n, fs: fs[-1]))(name, forms)
        out[name] = {"plan": "vender más", "avoid": "quedar sin caja", "order": next(_orders_of(form)),
                     "mood": "calculador", "say": "Mando lo dicho y quedamos con {1}."}
    return json.dumps(out, ensure_ascii=False)


# ---------------------------------------------------------------------------------------------- the field table

def test_every_house_and_governor_verb_has_its_fields_listed():
    orders = {v for v in aa.VERBS if v not in aa.MESSAGE_VERBS}
    assert orders == set(aa.ORDER_FIELDS), "a verb added to VERBS needs its fields in ORDER_FIELDS (or it is not offered)"


def test_a_field_left_out_of_the_table_never_changes_what_the_order_means():
    """ORDER_FIELDS against order_from_json, the reader: with the listed fields an order is read; a field
    the table leaves out, when added, either changes nothing or makes the order refused (REPAIR with a
    material) -- never a different order."""
    everything = {"good": "cloth", "pct": 5, "n": 2, "where": "farm", "level": 10, "max_price": 5, "floor": 3, "rate": 5,
                  "line": "guards", "amount": 10, "house": "Casa Aguirre", "auto": False,
                  "petition": {"verb": "TAX", "rate": 3}, "material": "stone", "obra": "muralla", "price": 300, "licence": "trade"}
    for verb, fields in aa.ORDER_FIELDS.items():
        assert set(fields) <= set(everything), verb
        least = dict({"verb": verb}, **{f: everything[f] for f in fields})
        act, why = aa.order_from_json(least)
        assert act is not None, "{} with its listed fields is not read: {}".format(verb, why)
        for f in set(everything) - set(fields):
            more, _ = aa.order_from_json(dict(least, **{f: everything[f]}))
            assert more is None or more == act, "{} reads '{}', which ORDER_FIELDS does not list".format(verb, f)
        for f in fields:
            if (verb, f) in aa.ORDER_NEEDS:
                assert aa.order_from_json({k: v for k, v in least.items() if k != f})[0] is None, \
                    "{} is read without '{}', so it is not a field the order needs".format(verb, f)


# ---------------------------------------------------------------------------------------------- the schema

def test_each_speaker_can_write_only_orders_on_what_is_its_own(room):
    """Every order the shared schema lets any house write, over 30 turns of the 1586 city, goes through the
    gates without a refusal that says 'not yours': no building, good, house or motion it does not have."""
    from c1600.sim.engine import SimEngine
    sim = SimEngine(seed=1700, scenario="cartagena_1600")
    seen, verbs = 0, set()
    for t in range(30):
        with contextlib.redirect_stdout(io.StringIO()):
            sim.run_turn()
        if t % 5:
            continue
        names = [a.name for a in sim.agents]
        h = aa.shared_help(sim, names, list(c.MOODS), c.GOOD_ES)
        assert set(h["schema"]["required"]) == set(names) == set(h["help"])
        for name in names:
            entry = h["schema"]["properties"][name]
            assert entry["required"] == ["plan", "avoid", "order", "mood", "say"]
            for form in entry["properties"]["order"]["anyOf"]:
                assert form["additionalProperties"] is False and set(form["required"]) == set(form["properties"])
                verb = form["properties"]["verb"]["enum"][0]
                for f, spec in form["properties"].items():
                    if (verb, f) in aa.ORDER_NEEDS or (verb == "STOCK" and f in ("good", "level", "auto")):
                        assert "null" not in json.dumps(spec.get("type")) and None not in spec.get("enum", []), \
                            "{} may leave '{}' null, and the reader would refuse it".format(verb, f)
                first = next(_orders_of(form))
                for f, spec in form["properties"].items():      # against the reader itself, not the table:
                    if f != "verb" and ("null" in json.dumps(spec.get("type")) or None in spec.get("enum", [])):
                        act, why = aa.order_from_json(dict(first, **{f: None}))
                        assert act is not None, "{} may leave '{}' null and the reader refuses it: {}".format(verb, f, why)
                for order in _orders_of(form):
                    r = aa.preview(sim, name, [order], sim.turn, c.GOOD_ES)[0]
                    seen += 1
                    verbs.add(order["verb"])
                    assert r["applied"] or not NOT_YOURS.search(r["message"]), \
                        "{} was let to write {} and was told: {}".format(name, order, r["message"])
    assert seen > 2000 and {"PRICE", "HIRE", "FIRE", "DUMP", "GIFT", "PETITION", "STAND", "HOLD"} <= verbs


def test_a_house_is_offered_no_building_it_does_not_own_and_a_ship_merchant_none_at_all(room):
    sim, _ = _city(6)
    names = [a.name for a in sim.agents]
    h = aa.shared_help(sim, names, list(c.MOODS), c.GOOD_ES)        # ship merchants have no buildings: no crash
    for a in sim.agents:
        own = {str(getattr(b, "building_type", "")) for b in aa._npc_buildings(a)}
        forms = h["schema"]["properties"][a.name]["properties"]["order"]["anyOf"]
        for form in forms:
            verb = form["properties"]["verb"]["enum"][0]
            if verb in ("HIRE", "FIRE"):
                assert form["properties"]["where"]["type"] == "string", "where is never null: the building is named"
                assert set(form["properties"]["where"]["enum"]) <= own, a.name
            if verb in ("PRICE", "DUMP"):
                assert set(form["properties"]["good"]["enum"]) <= {g for g in (aa._output_good(b) for b in aa._npc_buildings(a)) if g}
        if not own & {"farm", "mill", "workshop"}:
            assert not {f["properties"]["verb"]["enum"][0] for f in forms} & {"HIRE", "FIRE", "PRICE", "DUMP", "STOCK"}, a.name


def test_the_governor_who_only_speaks_is_given_hold_and_nothing_else(room):
    sim, _ = _city(3)
    h = aa.shared_help(sim, [aa.GOVERNOR, sim.agents[0].name], list(c.MOODS), c.GOOD_ES, speak_only=(aa.GOVERNOR,))
    forms = h["schema"]["properties"][aa.GOVERNOR]["properties"]["order"]["anyOf"]
    assert [f["properties"]["verb"]["enum"] for f in forms] == [["HOLD"]] and h["help"][aa.GOVERNOR] == [aa.SPEAK_ONLY_HELP]


def test_a_failed_house_may_only_hold(room):
    sim, _ = _city(3)
    sim.agents[0].bankrupt = True
    h = aa.shared_help(sim, [sim.agents[0].name], list(c.MOODS), c.GOOD_ES)
    forms = h["schema"]["properties"][sim.agents[0].name]["properties"]["order"]["anyOf"]
    assert [f["properties"]["verb"]["enum"] for f in forms] == [["HOLD"]] and h["help"][sim.agents[0].name]


def test_the_cast_schema_is_unchanged_in_shape(room):
    """decision_schema stays flat (no anyOf): the providers that enforce it were measured on that form."""
    sim, _ = _city(3)
    s = aa.decision_schema(sim, sim.agents[0].name, list(c.MOODS), c.GOOD_ES)
    order = s["properties"]["orders"]["items"]
    assert "anyOf" not in json.dumps(s) and order["required"][:5] == ["verb", "good", "pct", "n", "where"]


# ---------------------------------------------------------------------------------------------- the answer

def test_the_shared_answer_is_read_speaker_by_speaker():
    raw = json.dumps({"Casa Aguirre": {"plan": "p", "avoid": "a", "order": {"verb": "HOLD"}, "mood": "FURIOSO", "say": "digo"},
                      "compañía de algodón": {"plan": "", "avoid": "", "order": {"verb": "PRICE", "good": "cloth", "pct": -5},
                                              "mood": "?", "say": "bajo"},
                      "Otra": {"order": {"verb": "HOLD"}, "say": "x"},
                      "Molino del Río": {"plan": "", "order": "HOLD", "say": "sin orden"}})
    got = c.parse_json_shared("ruido " + raw + " más", ["Casa Aguirre", "Compañía de Algodón", "Molino del Río"])
    assert set(got) == {"Casa Aguirre", "Compañía de Algodón"}, "an unknown name and an entry with no order object are left out"
    assert got["Casa Aguirre"]["orders"] == [{"verb": "HOLD"}] and got["Casa Aguirre"]["mood"] == "furioso"
    assert got["Compañía de Algodón"]["mood"] == "calculador" and got["Compañía de Algodón"]["voice"] == "bajo"
    assert c.parse_json_shared("no es json", ["Casa Aguirre"]) == {} and c.parse_json_shared("[1]", ["Casa Aguirre"]) == {}


def test_two_speakers_whose_names_differ_only_in_marks_are_never_swapped():
    names = ["Casa Aguirre", "Casa-Aguirre"]
    raw = json.dumps({"Casa Aguirre": {"order": {"verb": "PRICE", "good": "cloth", "pct": -5}, "say": "uno"},
                      "Casa-Aguirre": {"order": {"verb": "HOLD"}, "say": "dos"}})
    got = c.parse_json_shared(raw, names)
    assert got["Casa Aguirre"]["orders"][0]["verb"] == "PRICE" and got["Casa-Aguirre"]["orders"][0]["verb"] == "HOLD"
    loose = c.parse_json_shared(json.dumps({"casa aguirre": {"order": {"verb": "HOLD"}, "say": "x"}}), names)
    assert loose == {}, "a key that could be either speaker is given to neither"
    assert set(c.parse_json_shared(json.dumps({"casa aguirre": {"order": {"verb": "HOLD"}, "say": "x"}}), ["Casa Aguirre"])) == {"Casa Aguirre"}


def test_the_answer_is_read_past_a_brace_in_the_prose_and_a_list_of_orders_gives_its_first():
    raw = 'Aquí va {la respuesta}: ' + json.dumps({"Casa Aguirre": {"order": [{"verb": "HOLD"}, {"verb": "DUMP", "good": "cloth"}], "say": ""}})
    got = c.parse_json_shared(raw, ["Casa Aguirre"])
    assert got["Casa Aguirre"]["orders"] == [{"verb": "HOLD"}] and got["Casa Aguirre"]["voice"] == ""


def test_each_building_keeps_its_own_materials_and_a_stock_order_has_a_level_or_the_house_rule():
    """The forms, from a hand-made list of open orders: what one building may be rebuilt in is not offered for
    another; goods of one verb are gathered into one form; STOCK is a level to keep or the house rule, never neither."""
    o = {"verbs": ["HOLD", "PRICE", "REBUILD", "STOCK"], "goods": ["cloth", "clothing", "raw_cotton"], "where": ["farm", "mill"],
         "lines": [], "houses": [], "materials": ["thatch", "timber", "stone"],
         "targets": {"PRICE": [{"good": ["cloth"]}, {"good": ["clothing"]}],
                     "REBUILD": [{"where": ["mill"], "material": ["stone"]}, {"where": ["farm"], "material": ["thatch", "timber"]}],
                     "STOCK": [{"good": ["raw_cotton"]}]}}
    forms = aa._order_forms("Casa Aguirre", o, {"type": "null"})
    by = lambda v: [f["properties"] for f in forms if f["properties"]["verb"]["enum"] == [v]]
    assert [p["good"]["enum"] for p in by("PRICE")] == [["cloth", "clothing"]]
    assert sorted((p["where"]["enum"], p["material"]["enum"]) for p in by("REBUILD")) == [(["farm"], ["thatch", "timber"]), (["mill"], ["stone"])]
    stock = by("STOCK")
    assert len(stock) == 2 and stock[0]["level"] == {"type": "number"} and "auto" not in stock[0]
    assert stock[1]["auto"] == {"type": "boolean", "enum": [True]} and "level" not in stock[1]
    for order in ({"verb": "STOCK", "good": "raw_cotton", "level": 20, "max_price": None}, {"verb": "STOCK", "good": "raw_cotton", "auto": True}):
        assert aa.order_from_json(order)[0] is not None


def test_a_schema_says_how_many_speakers_it_asks_for():
    assert c.shared_speakers(None) == 0 and c.shared_speakers({"properties": {"say": {}, "orders": {}}}) == 0
    assert c.shared_speakers({"properties": {"A": {}, "B": {}, "C": {}}}) == 3


# ---------------------------------------------------------------------------------------------- the brain, end to end

def _brain(monkeypatch, sim, answer, fmt=None):
    sent = []

    def fake(prompt, model, schema=None):
        sent.append((prompt, schema))
        return answer(prompt, schema)
    monkeypatch.setitem(c.PROVIDER_CALLS, "fake", fake)
    for k in ("CEREBRO_CAST", "CEREBRO_ACTIONS", "CEREBRO_SPEAKERS", "CEREBRO_MAX_ORDERS", "CEREBRO_OPTIONS"):
        monkeypatch.delenv(k, raising=False)
    if fmt:
        monkeypatch.setenv("CEREBRO_FORMAT", fmt)
    else:
        monkeypatch.delenv("CEREBRO_FORMAT", raising=False)
    b = c.Cerebro(provider="fake", background=False, cast=[])
    aa.wire(b, sim, c.GOOD_ES)
    return b, sent


def test_with_no_cast_every_speaker_gets_its_own_orders_and_they_are_carried_out(room, monkeypatch):
    sim, tl = _city(8)
    b, sent = _brain(monkeypatch, sim, lambda prompt, schema: _first_answer(schema, lambda n, fs: next(
        (f for f in fs if f["properties"]["verb"]["enum"][0] == "PRICE"), fs[0])))
    b.submit(tl)
    prompt, schema = sent[0]
    names = list(schema["properties"])
    assert len(sent) == 1 and len(names) == b.speakers_per_turn, "one call for the turn's speakers"
    for n in names:
        assert "Orders open to {} NOW".format(n) in prompt
    assert "ACTION: [exactly one order" not in prompt and '"order": exactly ONE order' in prompt
    assert "GREMIO <good> <floor price>" not in prompt, "the whole verb table is no longer handed to every speaker"
    thoughts = b.thoughts_since(0)
    assert [t["name"] for t in thoughts] == names and all(t["source"] == "fake" for t in thoughts)
    priced = [t for t in thoughts if t["action"].startswith("PRICE")]
    assert priced and all(t["action_applied"] for t in priced), [(t["action"], t["action_result"]) for t in thoughts]
    assert all("{1}" not in t["voice"] and "pesos" in t["voice"] for t in priced), "the slot is filled with the price set"
    st = b.status()
    assert st["typed_orders"] and st["answers_json"] == 1 and st["actions_rejected"] == 0 and st["actions_applied"] >= len(priced)
    # an uncast house's order lapses like any other of its orders: it is not made a standing one
    assert not aa.PERSISTENT_HOUSES


def test_the_governor_speaks_with_no_cast_and_orders_nothing(room, monkeypatch):
    sim, tl = _city(8)                         # turn 8: the Governor's turn to speak (every fourth)
    b, sent = _brain(monkeypatch, sim, lambda prompt, schema: _first_answer(schema))
    b.submit(tl)
    assert aa.GOVERNOR in sent[0][1]["properties"]
    forms = sent[0][1]["properties"][aa.GOVERNOR]["properties"]["order"]["anyOf"]
    assert [f["properties"]["verb"]["enum"] for f in forms] == [["HOLD"]], "the brain asks him to speak only"
    assert 'alcabala now' not in sent[0][0] and '"verb":"SEIZE"' not in sent[0][0] and aa.SPEAK_ONLY_HELP in sent[0][0], "and shows him no order of his office"
    gov = next(t for t in b.thoughts_since(0) if t["name"] == aa.GOVERNOR)
    assert gov["action"] == "HOLD" and not gov["action_applied"] and "{1}" not in gov["voice"]
    assert not getattr(sim, "governor_is_agent", False), "the Hacienda's rule still governs"


def test_a_speaker_the_model_left_out_falls_back_to_the_stand_in(room, monkeypatch):
    sim, tl = _city(5)

    def partial(prompt, schema):
        d = json.loads(_first_answer(schema))
        d.pop(next(iter(d)))
        return json.dumps(d, ensure_ascii=False)
    b, sent = _brain(monkeypatch, sim, partial)
    b.submit(tl)
    thoughts = b.thoughts_since(0)
    assert [t["source"] for t in thoughts].count("offline") == 1 and len(thoughts) == len(sent[0][1]["properties"])
    assert b.status()["speakers_missing"] == 1
    left_out = next(t for t in thoughts if t["source"] == "offline")
    assert left_out["action"] == "HOLD" and not left_out["action_applied"] and left_out["voice"], \
        "the stand-in speaks for it and orders nothing: its text order was never among the orders shown"
    assert left_out["name"] not in {d["house"] for d in _decisions()}, "nothing went through the gates in its name"


def _decisions():
    try:
        with open(aa.DECISIONS_FILE, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]
    except OSError:
        return []


def test_an_entry_with_an_order_and_no_speech_keeps_its_order(room, monkeypatch):
    sim, tl = _city(5)

    def mute(prompt, schema):
        d = json.loads(_first_answer(schema, lambda n, fs: next(
            (f for f in fs if f["properties"]["verb"]["enum"][0] == "PRICE"), fs[0])))
        for e in d.values():
            e["say"] = ""
        return json.dumps(d, ensure_ascii=False)
    b, sent = _brain(monkeypatch, sim, mute)
    b.submit(tl)
    thoughts = b.thoughts_since(0)
    assert all(t["source"] == "fake" and t["voice"] for t in thoughts), "the model's order stands; the stand-in lends a line"
    assert any(t["action"].startswith("PRICE") and t["action_applied"] for t in thoughts)
    assert "speakers_missing" not in b.status() and b.status()["answers_json"] == 1


def test_the_text_format_can_still_be_forced(room, monkeypatch):
    sim, tl = _city(5)
    b, sent = _brain(monkeypatch, sim, lambda prompt, schema=None: "", fmt="text")
    b.submit(tl)
    prompt, schema = sent[0]
    assert schema is None and "ACTION: [exactly one order" in prompt and "Orders open to" not in prompt


def test_a_shared_briefing_stays_inside_the_briefing_budget(room):
    """Four speakers and their open orders in one prompt: measured over 40 turns of the 1586 city, the four
    longest lists of each turn together."""
    from c1600.sim.engine import SimEngine
    sim = SimEngine(seed=1700, scenario="cartagena_1600")
    b = c.Cerebro(provider="offline", background=False, cast=[])
    worst = 0
    for t in range(40):
        with contextlib.redirect_stdout(io.StringIO()):
            tl = sim.run_turn()
        if t % 4:
            continue
        city = c.build_city_context(tl)
        names = [a.name for a in sim.agents if not a.bankrupt]
        h = aa.shared_help(sim, names, list(c.MOODS), c.GOOD_ES)
        fat = sorted(names, key=lambda n: -len("\n".join(h["help"][n])))[:4]
        sp = [c.build_agent_context(a, tl) for a in tl["agents"] if a["name"] in fat]
        for x in sp:
            x["_orders_help"] = h["help"][x["name"]]
        worst = max(worst, len(c.build_unified_prompt(city, sp, {}, "Spanish", "json")) // 4)
    assert 3000 < worst < c.BRIEFING_TOKEN_BUDGET, worst


@pytest.mark.parametrize("scenario,start_1586", [("cartagena_1600", True), (None, False)])
def test_with_every_list_full_the_shared_briefing_and_its_schema_stay_inside_their_bounds(room, monkeypatch, scenario, start_1586):
    """A bound, not a sample (A18; QA 2026-12-04 finding 4, QA 2026-12-07 finding 1 and the re-check's finding 1):
    the four seated houses with the most buildings, each owing 40 houses and owed by 40 (all overdue), 20 motions
    open in the Cabildo, and every house of the city standing for it. On the 1586 city, and on the default
    roster with the 1600 start (the server's own default). The lists that can grow are capped in config, so 40
    loans, 20 motions and a city of candidates weigh what 3, 3 and 6 do."""
    monkeypatch.setattr(config, "START_1586_THIRDS", start_1586)
    sim, tl = _city(10, start_1586, scenario=scenario)
    makers = [a for a in sim.agents if not a.bankrupt and len(aa._npc_buildings(a)) >= 1 and aa._output_good(aa._npc_buildings(a)[0])]
    four = sorted(makers, key=lambda a: -len(aa._npc_buildings(a)))[:4]
    others = [a.name for a in sim.agents if a not in four][:40]
    book, cab = aa._sim_politics(sim), sim.cabildo

    def fill(loans, motions, standing=6):
        for h in [a.name for a in sim.agents][:standing]:
            cab.stand(h, sim.turn)
        for a in four:
            a.gold = 5000.0
            cab.seats[a.name] = "regidor"
            for i, o in enumerate(others[:loans]):
                book.lend(sim.turn - 20, o, a.name, 100.0 + i, 0.02, sim.turn - 5, "loan")
                book.lend(sim.turn - 20, a.name, o, 100.0 + i, 0.02, sim.turn - 5, "loan")
        for i in range(motions):
            cab.move(sim.turn, others[i % len(others)], "TASA", {"good": "bread", "amount": 9.0}, "tasa de pan a 9 la pieza, moción larga número {}".format(i))

    def weigh():
        names = [a.name for a in four]
        h = aa.shared_help(sim, names, list(c.MOODS), c.GOOD_ES)
        sp = [c.build_agent_context(a, tl) for a in tl["agents"] if a["name"] in names]
        for x in sp:
            x["_orders_help"] = h["help"][x["name"]]
        prompt = c.build_unified_prompt(c.build_city_context(tl), sp, {}, "Spanish", "json")
        return len(prompt) // 4, len(json.dumps(h["schema"], ensure_ascii=False)) // 4, h

    fill(3, 3)
    p3, s3, _ = weigh()
    fill(40, 20, standing=len(sim.agents))
    p40, s40, h = weigh()
    assert p40 < c.SHARED_BRIEFING_TOKEN_BUDGET, p40
    assert s40 < 4 * c.SHARED_SCHEMA_TOKENS_PER_SPEAKER, s40
    assert p40 - p3 < 150 and s40 - s3 < 150, "past the caps a longer list adds nothing: {} -> {}, {} -> {}".format(p3, p40, s3, s40)
    for name in h["help"]:
        forms = h["schema"]["properties"][name]["properties"]["order"]["anyOf"]
        verbs = [f["properties"]["verb"]["enum"][0] for f in forms]
        assert {"REPAY", "FORGIVE", "DEMAND", "AYE", "NAY"} <= set(verbs), "the full lists are there, capped"
        assert max(len(json.dumps(e, ensure_ascii=False)) // 4 for e in h["schema"]["properties"].values()) < c.SHARED_SCHEMA_TOKENS_PER_SPEAKER
        for f in forms:
            if f["properties"]["verb"]["enum"][0] in ("VOTE", "NOMINATE"):
                assert len(f["properties"]["house"]["enum"]) <= config.BRIEFING_MAX_NAMES
            if f["properties"]["verb"]["enum"][0] in ("REPAY", "FORGIVE", "DEMAND"):
                assert len(f["properties"]["house"]["enum"]) <= config.BRIEFING_MAX_DEBTS
            if f["properties"]["verb"]["enum"][0] in ("AYE", "NAY"):
                assert len(f["properties"]["n"]["enum"]) <= config.BRIEFING_MAX_RECORDS


# ---------------------------------------------------------------------------------------------- the wiring

def test_wire_takes_a_way_to_get_the_simulation_and_holds_the_hosts_lock(room):
    sim, _ = _city(3)
    held = []

    class Lock:
        def __enter__(self):
            held.append(True)

        def __exit__(self, *a):
            held.append(False)
    now = {"sim": None}
    b = c.Cerebro(provider="offline", background=False, cast=[])
    aa.wire(b, lambda: now["sim"], c.GOOD_ES, lock=Lock())
    assert b.on_action("Casa Aguirre", "HOLD", 1) == (False, "sin simulación"), "no simulation yet: refused, not raised"
    with pytest.raises(RuntimeError):
        b.shared_help(["Casa Aguirre"])
    now["sim"] = sim
    name = sim.agents[0].name
    assert b.on_action(name, "HOLD", sim.turn)[0] is True and held == [True, False]
    from unittest import mock
    b2 = c.Cerebro(provider="offline", background=False, cast=[])
    aa.wire(b2, mock.Mock(return_value=None, agents=sim.agents, turn=sim.turn, seed=None, scenario=None), c.GOOD_ES)     # a double that can be called is still the simulation
    assert b2.on_action("nadie", "HOLD", 1) == (False, "no dirige una casa")
    for call in (lambda: b.shared_help([name]), lambda: b.order_help(name), lambda: b.on_orders(name, [{"verb": "HOLD"}], sim.turn),
                 lambda: b.on_preview(name, [{"verb": "HOLD"}], sim.turn)):
        before = len(held)
        call()
        assert held[before:] == [True, False], "each way in takes the lock once and gives it back"


def test_the_server_gives_its_brain_every_way_in(monkeypatch):
    from c1600.server import spectate
    monkeypatch.setattr(spectate, "_brain", None)
    monkeypatch.setenv("CEREBRO_PROVIDER", "offline")
    for k in ("CEREBRO_FORMAT", "CEREBRO_CAST"):
        monkeypatch.delenv(k, raising=False)
    b = spectate.brain()
    assert all(callable(getattr(b, k)) for k in ("on_action", "on_orders", "on_preview", "on_messages", "order_help", "shared_help"))
    assert b.status()["typed_orders"]


def test_the_local_provider_leaves_room_for_every_speakers_entry(monkeypatch):
    seen = []
    monkeypatch.setattr(c, "_http_json", lambda url, head, body=None: seen.append(body) or {
        "choices": [{"message": {"content": "{}"}}], "usage": {}})
    monkeypatch.delenv("CEREBRO_LOCAL_MAX_TOKENS", raising=False)
    c._schema_refused.pop("local", None)
    c.call_local("p", "", {"properties": {"say": {}}})
    c.call_local("p", "", {"properties": {n: {} for n in "ABCD"}})
    assert seen[0]["max_tokens"] == c.LOCAL_MAX_TOKENS >= 1400, "a cast decision ran to 690 tokens and was cut at 700"
    monkeypatch.setenv("CEREBRO_LOCAL_MAX_TOKENS", "700")
    c.call_local("p", "", {"properties": {n: {} for n in "ABCD"}})
    assert seen[2]["max_tokens"] == 4 * c.SHARED_TOKENS_PER_SPEAKER > 700, "a shared answer keeps room for every entry"


# ---------------------------------------------------------------------------------------------- examples are not answers

def test_a_shared_briefing_shows_blanks_where_the_speaker_must_choose_a_number(room):
    """Run 20261207_002051_s1700_1586: 123 of the last 202 PRICE orders were the example's own -10%."""
    sim, _ = _city(9)
    names = [a.name for a in sim.agents]
    h = aa.shared_help(sim, names, list(c.MOODS), c.GOOD_ES)
    text = "\n".join(l for n in names for l in h["help"][n])
    assert '"pct":<your % change>' in text and '"n":<how many>' in text and '"level":<units to keep>' in text
    assert not re.search(r'"verb":"(PRICE|HIRE|FIRE|GIFT|SMUGGLE)"[^}]*"(pct|n|amount)":-?\d', text), "no sample number to copy"
    stock = [l for l in text.split("\n") if l.lstrip().startswith('{"verb":"STOCK"') and '"auto":true' not in l.split("}")[0]]
    assert len({l.split('"good":"')[1].split('"')[0] for l in stock}) >= 8 and max(len(l.split("}")[0]) for l in stock) > 62, \
        "long-named goods are among them (their example runs past the note's column)"
    for l in stock:
        assert '"level":<units to keep>' in l and not re.search(r'"(level|max_price)":-?\d', l.split("}")[0]), l
    for l in text.split("\n"):                          # every example line of every verb that has a blank
        if l.lstrip().startswith('{"verb":"'):
            m = aa._EXAMPLE.match(l)
            assert m, "an example line the briefing does not know for one: " + l
            for f in aa._BLANKS.get(m.group(3), ()):
                assert not re.search(r'"%s":-?\d' % f, m.group(2)), l
    assert "now " in text and "at most " in text, "the facts beside each example are kept"
    cast_view = "\n".join(aa.orders_open(sim, names[0], c.GOOD_ES)["help"])
    assert "<your % change>" not in cast_view, "the cast's own briefing is as it was"


def test_stock_and_a_motion_turn_as_blocks(room):
    """QA 2026-12-07 (re-check) findings 2 and 4: STOCK leads the list on some turn like any other verb, and a
    motion's NAY is never parted from the AYE line that carries the motion's text."""
    sim, _ = _city(10)
    cab = sim.cabildo
    name = next(a.name for a in sim.agents if not a.bankrupt and '"verb":"STOCK"' in "\n".join(aa.orders_open(sim, a.name, c.GOOD_ES)["help"]))
    cab.seats[name] = "regidor"
    other = next(a.name for a in sim.agents if a.name != name)
    for i in range(2):
        cab.move(sim.turn, other, "TASA", {"good": "bread", "amount": 9.0}, "tasa de pan, moción {}".format(i))
    plain = [aa._blank_example(l) for l in aa.orders_open(sim, name, c.GOOD_ES)["help"]]
    assert any('"verb":"NAY"' in l for l in plain)
    firsts = set()
    for by in range(len(plain)):
        turned = aa._turned(plain, by)
        assert sorted(turned) == sorted(plain)
        firsts.add(next(l for l in turned if l.lstrip().startswith('{"verb"')).split('"')[3])
        for i, l in enumerate(turned):
            if '"verb":"NAY"' in l:
                assert '"verb":"AYE"' in turned[i - 1] and turned[i - 1].split('}')[0].split('"n":')[1] == l.split('}')[0].split('"n":')[1], turned[i - 1:i + 1]
    assert "STOCK" in firsts and "NAY" not in firsts and "HOLD" not in firsts, firsts


def test_the_list_starts_elsewhere_each_turn_and_loses_nothing(room):
    sim, _ = _city(9)
    name = next(a.name for a in sim.agents if len(aa._npc_buildings(a)) >= 2)
    plain = [aa._blank_example(l) for l in aa.orders_open(sim, name, c.GOOD_ES)["help"]]
    firsts = set()
    for by in range(6):
        turned = aa._turned(plain, by)
        assert sorted(turned) == sorted(plain), "the same lines, in another order"
        assert turned[-1].lstrip().startswith('{"verb":"HOLD"}')
        i = next(i for i, l in enumerate(turned) if '"verb":"HIRE"' in l)
        assert "building   hands  room" in turned[i - 2] or "building   hands  room" in "\n".join(turned[max(0, i - 6):i]), \
            "the buildings table stays above the HIRE lines it explains"
        firsts.add(next(l for l in turned if l.lstrip().startswith('{"verb"')).split('"')[3])
    assert len(firsts) >= 3, firsts
    a = aa.shared_help(sim, [name], list(c.MOODS), c.GOOD_ES)
    with contextlib.redirect_stdout(io.StringIO()):
        sim.run_turn()
    b = aa.shared_help(sim, [name], list(c.MOODS), c.GOOD_ES)
    first_form = lambda h: h["schema"]["properties"][name]["properties"]["order"]["anyOf"][0]["properties"]["verb"]["enum"][0]
    last_form = lambda h: h["schema"]["properties"][name]["properties"]["order"]["anyOf"][-1]["properties"]["verb"]["enum"][0]
    assert first_form(a) != first_form(b) and last_form(a) == last_form(b) == "HOLD"
