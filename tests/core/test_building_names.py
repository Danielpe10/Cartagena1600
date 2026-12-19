"""A building is called by its own name (telar, trapiche, sastrería), not by its stage (mill, workshop): what a house
reads in its briefing, what the gates answer, and what it may write in an order (Daniel, 2026-12-08, "A with B")."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.orders import agent_actions as aa
from c1600.sim import resources
from c1600.sim.engine import SimEngine
from c1600.systems import obras


@pytest.fixture()
def sim(monkeypatch):
    monkeypatch.setattr(aa, "DECISIONS_FILE", os.devnull)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for _ in range(4):
        e.run_turn()
    return e


def test_every_stage_a_chain_has_carries_a_name_and_a_name_means_one_stage():
    stages = {"farm": "raw", "mill": "intermediate", "workshop": "finished"}
    for c in resources.CHAINS:
        for stage, key in stages.items():
            if getattr(c, key, None) and not (stage == "workshop" and c.finished == c.intermediate) \
                    and not (stage == "mill" and c.intermediate == c.raw):                           # two- and one-stage chains
                assert resources.place_es(stage, c.name), (stage, c.name)
    by_name = {}
    for (stage, _chain), (name, _fem) in resources.PLACE_ES.items():
        assert by_name.setdefault(name, stage) == stage, name          # barrero is a farm in two chains: one stage
        assert name == name.lower() and aa._place_word(name) == (stage, name)
    assert aa._place_word("workshop") == ("workshop", None) and aa._place_word("nave") is None
    assert aa.parse_action("HIRE 3 obraje de añil")["place"] == "obraje de añil"       # the longest name wins
    assert aa.parse_action("HIRE 3 obraje") == {"verb": "HIRE", "n": 3, "where": "workshop"}
    assert aa.parse_action("REBUILD molino de harina cal y canto") == {
        "verb": "REBUILD", "material": "stone", "where": "mill", "place": "molino de harina"}


def test_the_briefing_names_each_building_and_offers_orders_by_that_name(sim):
    o = aa.orders_open(sim, "Compañía de Algodón")
    assert [r["name"] for r in o["buildings"]] == ["algodonal", "telar", "sastrería"]
    assert [r["where"] for r in o["buildings"]] == ["farm", "mill", "workshop"]          # the stage is still the key
    text = "\n".join(o["help"])
    assert '"where":"telar"' in text and '"where":"mill"' not in text and "telar timber" in text
    assert {"algodonal", "telar", "sastrería", "farm", "mill", "workshop"} <= set(o["where"])   # both may be written


def test_an_order_by_name_or_by_stage_is_one_order_and_is_answered_by_name(sim):
    name = "Compañía de Algodón"
    a = aa._find_agent(sim, name)
    a.inventory["raw_cotton"] = 500.0
    by_name = aa.apply_order(sim, name, {"verb": "FIRE", "n": 1, "where": "Algodonal"}, sim.turn)
    by_stage = aa.apply_order(sim, name, {"verb": "FIRE", "n": 1, "where": "farm"}, sim.turn)
    assert by_name["applied"] and by_stage["applied"]
    assert by_name["text"] == by_stage["text"] == "FIRE 1 algodonal"            # one kind of order in the memory
    assert "en el algodonal" in by_stage["message"] and "farm" not in by_stage["message"]
    ok, msg = aa.apply(sim, name, "HIRE 2 telar", sim.turn)
    assert ok and "en el telar" in msg, msg
    a.workshops[0].workers = 6
    assert "en la sastrería" in aa.apply(sim, name, "FIRE 2 sastreria", sim.turn)[1]      # gender agreed; no accent needed
    aa.apply(sim, name, "HIRE 2 telar", sim.turn)
    assert aa.last_decision["order"]["where"] == "mill" and aa.last_decision["order"]["place"] == "telar"


def test_a_name_picks_the_building_among_two_of_one_stage(sim):
    a = aa._find_agent(sim, "Compañía de Algodón")
    other = copy.copy(a.workshops[0])
    other.chain = resources.IRON_CHAIN                                          # a second workshop: a herrería
    other.workers, other.player_worker_target = 6, None
    a.workshops[0].workers = 12                                                 # the sastrería has more hands: an
    a.buildings.append(other)                                                   # unnamed FIRE would take them there
    assert obras.place_of(other) == "herrería"
    r = aa.apply_order(sim, a.name, {"verb": "FIRE", "n": 2, "where": "herreria"}, sim.turn)
    assert r["applied"] and other.player_worker_target == 4 and a.workshops[0].player_worker_target is None, r
    # ...and it is judged on its own books: a works that is not in the turns looked at is not refused for another's idle hands
    other.workers = 0
    a.inventory["iron"] = a.inventory.get("iron", 0.0) + 500.0
    assert aa.hands_used(sim, a.name, other) is None and aa.hands_used(sim, a.name, a.workshops[0]) is not None
    a.inventory["iron"], a.inventory["cloth"] = 0.0, 500.0                      # iron for none, cloth for all
    no = aa.preview(sim, a.name, [{"verb": "HIRE", "n": 4, "where": "herrería"}], sim.turn)[0]
    assert not no["applied"] and no["message"].startswith("herrería: un lote pide"), no      # its own row, not the sastrería's
    del a.buildings[a.buildings.index(a.workshops[0])]                          # the other works gone: still its own turns
    assert aa.hands_used(sim, a.name, other) is None
    # a name the house does not have goes, as a stage word does, to the only works it could mean, and the answer says which
    lone = aa.apply_order(sim, "Casa Aguirre", {"verb": "FIRE", "n": 1, "where": "cantera"}, sim.turn)
    assert lone["applied"] and lone["text"] == "FIRE 1 sastrería" and "en la sastrería" in lone["message"], lone
    # a word that names no building at all is refused, not taken as "anywhere"
    bad = aa.apply_order(sim, "Casa Aguirre", {"verb": "FIRE", "n": 1, "where": "nave"}, sim.turn)
    assert not bad["applied"] and bad["gate"] == "shape" and "no conozco el edificio" in bad["message"], bad
    # ...in words as well: a misspelt name is not an order to cut hands somewhere else
    assert aa.parse_action("FIRE 2 sastreira") is None and aa.parse_action("HIRE 3 nave") is None
    assert aa.parse_action("FIRE 2 oficiales") == {"verb": "FIRE", "n": 2} and aa.parse_action("HIRE 3") == {"verb": "HIRE", "n": 3}
    assert aa.parse_action("FIRE 2 telares")["place"] == "telar" and aa.parse_action("HIRE 2 brazos en el telar")["place"] == "telar"
    assert aa._place_word("el telar") == ("mill", "telar") and aa._place_word("Las Sastrerías") == ("workshop", "sastrería")


def test_one_stage_under_two_names_is_still_one_kind_of_works(sim):
    """QA 2026-12-08: a house with two mills of different chains was refused "FIRE 1 workshop", which main applied."""
    a = next(x for x in sim.agents if not x.bankrupt and x.mills and not x.farms and not x.workshops)
    second = copy.copy(a.mills[0])
    second.chain = next(c for c in resources.CHAINS if c.name != a.mills[0].chain.name and resources.place_es("mill", c.name))
    a.buildings.append(second)
    for m in a.mills:
        m.workers, m.player_worker_target = max(int(m.workers), 2 * aa._crew(m)), None
    assert obras.place_of(second) != obras.place_of(a.mills[0])
    ok, msg = aa.apply(sim, a.name, "FIRE 1 workshop", sim.turn)
    assert ok, msg


def test_a_text_order_reads_the_same_whatever_the_hash_seed():
    import subprocess
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    code = ("import sys; sys.path.insert(0, '.'); from c1600.orders import agent_actions as aa; "
            "print([aa.parse_action(t).get('place') or aa.parse_action(t)['where'] for t in "
            "('HIRE 3 farm mill', 'HIRE 3 telar o tejar', 'HIRE 3 vega y mina', 'HIRE 2 obraje de anil')])")
    seen = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", cwd=root,
                           env=dict(os.environ, PYTHONHASHSEED=str(seed), PYTHONUTF8="1")).stdout.strip() for seed in (0, 1, 7, 42)}
    assert seen == {"['farm', 'tejar', 'mina', 'obraje de añil']"}, seen


def test_a_reversal_is_counted_in_the_works_named_by_its_whole_name():
    from c1600.brain import behaviour
    o = lambda t, a: {"turn": t, "action": a, "applied": True}
    two = {"rows": [], "orders": [o(1, "HIRE 4 molino de harina"), o(2, "FIRE 2 molino de cacao")]}
    one = {"rows": [], "orders": [o(1, "HIRE 4 molino de harina"), o(2, "FIRE 2 molino de harina")]}
    assert behaviour.score(two)["reversals"] == 0 and behaviour.score(one)["reversals"] == 1
    bare = {"rows": [], "orders": [o(1, "HIRE 4"), o(2, "FIRE 2")]}                 # unnamed orders are one place too
    assert behaviour.score(bare)["reversals"] == 1


def test_the_ontology_lists_the_names():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root, "studio", "ontology.json"), encoding="utf-8") as f:
        kinds = json.load(f)["building_kinds"]["items"]
    assert kinds["mill:textiles"]["name_es"] == "telar" and kinds["workshop:grain"]["name_es"] == "panadería"
