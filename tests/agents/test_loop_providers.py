"""The agent loop's providers and its look loop (c1600/brain/loop_providers.py, step L2 of
docs/agents/AGENT_LOOP_DESIGN.md; ruling A31). Free: the scripted provider plays fixed tool calls, and the Anthropic
and OpenAI shapes are checked against canned answers, no network. A house looks through the Desk, at most
MAX_LOOKS rounds, and ends on decide; the conversation is only ever added to; the cache marks are where the design
puts them; a thinking block goes back exactly as it came."""
import copy
import json
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest

from c1600.brain import books as books_mod
from c1600.brain import cerebro_cartagena as cb
from c1600.brain import loop_providers as lp
from c1600.brain.loop_tools import Desk
from c1600.orders import agent_actions as aa
from c1600.sim.engine import SimEngine

A = "Casa Aguirre"
DECISION = {"plan": "hold", "avoid": "", "orders": [], "messages": [], "expect": None, "mood": "calculador", "say": "Nada."}


@pytest.fixture(scope="module")
def play():
    """Seed 1700, 1600 scenario, 6 turns and their books; the hooks wired; the decision schema of Casa Aguirre."""
    aa.PERSISTENT_HOUSES = set()
    before = list(aa.DECISION_LISTENERS)
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    b = books_mod.Books(":memory:", e.seed, e.scenario).attach(e)
    for _ in range(6):
        b.write_turn(e.run_turn(), e.market.last_price)
    hooks = types.SimpleNamespace()
    aa.wire(hooks, e)
    schema = aa.decision_schema(e, A, list(cb.MOODS))
    yield e, b, hooks, schema
    b.close()
    aa.DECISION_LISTENERS[:] = before
    aa.PERSISTENT_HOUSES = set()


def _desk(play):
    e, b, h, schema = play
    return Desk(A, e.turn, b, h.on_preview, h.on_project, schema["properties"]["orders"]["items"])


def _chat(play, provider="script", script=None):
    desk = _desk(play)
    return desk, lp.Chat(provider, "m", lp.system_text(), desk.definitions() + [lp.decide_tool(play[3])], script)


def test_a_house_looks_then_decides_and_the_desk_answers_each_look(play):
    e = play[0]
    hire = {"verb": "HIRE", "n": 2, "where": "workshop"}
    desk, chat = _chat(play, script=[
        [("books", {"figures": ["cash", "hands"], "turns": 3}), ("market", {"good": "clothing"})],   # one look, two calls
        [("check", {"orders": [hire]})],
        [(lp.DECIDE, dict(DECISION, orders=[hire]))]])
    before = e.turn, [round(a.gold, 6) for a in e.agents]
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "decide" and got["looks"] == 2 and got["decision"]["orders"] == [hire]
    assert [c["name"] for c in got["calls"]] == ["books", "market", "check"] and not any(c["error"] for c in got["calls"])
    assert len(got["steps"]) == 3
    assert (e.turn, [round(a.gold, 6) for a in e.agents]) == before, "looking changes nothing in the city"
    answers = [m for m in chat.messages if m["role"] == "tool"]
    assert json.loads(answers[0]["content"])["turns"] == [4, 5, 6]


def test_the_looks_are_capped_and_a_house_that_never_decides_ends_with_none(play):
    look = [("rules", {"verb": "HIRE"})]
    desk, chat = _chat(play, script=[look] * (lp.MAX_LOOKS + 2))
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "cap" and got["decision"] is None and got["looks"] == lp.MAX_LOOKS
    assert [c["error"] for c in got["calls"]] == [False] * lp.MAX_LOOKS + [True, True]
    assert {"role": "user", "content": lp.LAST_LOOK} in chat.messages, "the house is told when its last look is spent"
    assert any(m["role"] == "tool" and "no looks left" in m["content"] for m in chat.messages)


def test_a_decision_written_as_text_is_taken_and_prose_is_nudged_once(play):
    desk, chat = _chat(play, script=[json.dumps(DECISION)])
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "text" and got["decision"]["mood"] == "calculador"
    desk, chat = _chat(play, script=["I shall think on it.", "Still thinking."])
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "text" and got["decision"] is None
    assert [m["content"] for m in chat.messages if m["role"] == "user"] == ["BRIEFING", lp.NUDGE]


def test_a_bad_call_is_answered_as_an_error_and_the_loop_goes_on(play):
    desk, chat = _chat(play, script=[[("market", {"good": "gold bars"}), ("nothing", {}), ("house", "not a dict")],
                                     [(lp.DECIDE, DECISION)]])
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "decide" and [c["error"] for c in got["calls"]] == [True, True, True]


def test_a_failed_call_ends_the_loop_without_raising(play, monkeypatch):
    desk, chat = _chat(play, provider="anthropic")
    monkeypatch.setattr(cb, "_http_json", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("HTTP 529 overloaded")))
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "error" and "529" in got["error"] and got["decision"] is None


# --------------------------------------------------------------------------- the providers' shapes, canned
class _Canned:
    """Stands in for cb._http_json: answers in order, keeps a deep copy of every body sent."""

    def __init__(self, answers):
        self.answers, self.bodies = list(answers), []

    def __call__(self, url, head, body=None):
        self.bodies.append(copy.deepcopy(body))
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return a


def _anthropic(content, stop, read=0, wrote=0, fresh=50):
    return {"model": "claude-haiku-5-5", "content": content, "stop_reason": stop,
            "usage": {"input_tokens": fresh, "cache_read_input_tokens": read, "cache_creation_input_tokens": wrote,
                      "output_tokens": 40}}


def test_anthropic_caches_the_head_returns_thinking_whole_and_answers_a_look_in_one_message(play, monkeypatch):
    thinking = {"type": "thinking", "thinking": "", "signature": "sig-abc"}
    look = [thinking, {"type": "tool_use", "id": "tu1", "name": "books", "input": {"figures": ["cash"]}},
            {"type": "tool_use", "id": "tu2", "name": "rules", "input": {"verb": "HIRE"}}]
    canned = _Canned([_anthropic(look, "tool_use", wrote=3000),
                      _anthropic([thinking, {"type": "tool_use", "id": "tu3", "name": lp.DECIDE, "input": DECISION}],
                                 "tool_use", read=3000, wrote=200)])
    monkeypatch.setattr(cb, "_http_json", canned)
    monkeypatch.setattr(lp, "_strict_refused", {})
    monkeypatch.setattr(cb, "schema_too_large_for_anthropic", lambda s: "")     # a decide schema it would take
    desk, chat = _chat(play, provider="anthropic")
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "decide" and got["looks"] == 1
    first, second = canned.bodies
    assert first["system"][0]["cache_control"] == {"type": "ephemeral"} and first["cache_control"] == {"type": "ephemeral"}
    assert [t["name"] for t in first["tools"]][-1] == lp.DECIDE and first["tools"][-1]["strict"] is True
    assert not any(t.get("strict") for t in first["tools"][:-1]), "only decide is held strictly"
    marks = [i for i, t in enumerate(first["tools"]) if t.get("cache_control")]
    assert marks == [len(first["tools"]) - 2], "the tools every house shares are one cached prefix, ending before decide"
    assert first["tools"] == second["tools"] and first["system"] == second["system"], "the cached prefix does not move"
    assert second["messages"][:len(first["messages"])] == first["messages"], "only ever added to"
    assert second["messages"][1] == {"role": "assistant", "content": look}, "thinking and tool use go back as they came"
    results = second["messages"][2]["content"]
    assert [r["type"] for r in results] == ["tool_result", "tool_result"] and [r["tool_use_id"] for r in results] == ["tu1", "tu2"]
    assert got["in"] == 3050 + 3250 and got["cached"] == 3000 and got["cached_share"] == pytest.approx(3000 / 6300, abs=1e-3)


def test_anthropic_that_refuses_strict_tools_is_asked_again_without_them(play, monkeypatch):
    canned = _Canned([RuntimeError("HTTP 400 from x: strict not supported"),
                      _anthropic([{"type": "tool_use", "id": "t", "name": lp.DECIDE, "input": DECISION}], "tool_use")])
    monkeypatch.setattr(cb, "_http_json", canned)
    monkeypatch.setattr(lp, "_strict_refused", {})
    monkeypatch.setattr(cb, "schema_too_large_for_anthropic", lambda s: "")
    desk, chat = _chat(play, provider="anthropic")
    assert lp.run_loop(chat, desk, "BRIEFING")["ended"] == "decide"
    assert canned.bodies[0]["tools"][-1].get("strict") and not canned.bodies[1]["tools"][-1].get("strict")
    assert "anthropic" in lp._strict_refused


def test_a_decide_schema_too_large_for_anthropic_goes_loose_at_once(play, monkeypatch):
    """The city's own decide schema has more union-typed fields than Anthropic's grammar takes (16): held strictly it
    could only earn a 400, so it is sent loose from the first request (2026-12-23)."""
    assert "not sent" in cb.schema_too_large_for_anthropic(play[3])
    canned = _Canned([_anthropic([{"type": "tool_use", "id": "t", "name": lp.DECIDE, "input": DECISION}], "tool_use")])
    monkeypatch.setattr(cb, "_http_json", canned)
    monkeypatch.setattr(lp, "_strict_refused", {})
    desk, chat = _chat(play, provider="anthropic")
    assert lp.run_loop(chat, desk, "BRIEFING")["ended"] == "decide"
    assert len(canned.bodies) == 1 and not any(t.get("strict") for t in canned.bodies[0]["tools"])


def test_a_cut_off_answer_runs_none_of_its_tools(play, monkeypatch):
    canned = _Canned([_anthropic([{"type": "tool_use", "id": "t", "name": "books", "input": {}}], "max_tokens")])
    monkeypatch.setattr(cb, "_http_json", canned)
    desk, chat = _chat(play, provider="anthropic")
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "stop" and got["calls"] == []


def _openai(calls=None, content="", cache_n=0, prompt=900):
    msg = {"role": "assistant", "content": content, "reasoning_content": "thought"}
    if calls:
        msg["tool_calls"] = [{"id": i, "type": "function", "function": {"name": n, "arguments": a}} for i, n, a in calls]
    return {"model": "qwen4", "choices": [{"message": msg, "finish_reason": "tool_calls" if calls else "stop"}],
            "usage": {"prompt_tokens": prompt, "completion_tokens": 30}, "timings": {"cache_n": cache_n}}


def test_the_local_server_gets_functions_and_one_tool_message_a_call(play, monkeypatch):
    canned = _Canned([_openai([("c1", "rules", '{"verb": "HIRE"}'), ("c2", "market", "{not json")]),
                      _openai([("c3", lp.DECIDE, json.dumps(DECISION))], cache_n=880, prompt=1000)])
    monkeypatch.setattr(cb, "_http_json", canned)
    desk, chat = _chat(play, provider="local")
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "decide" and [c["error"] for c in got["calls"]] == [False, True]
    first, second = canned.bodies
    assert first["messages"][0] == {"role": "system", "content": lp.system_text()}
    assert first["tools"][0]["type"] == "function" and "parameters" in first["tools"][0]["function"]
    tools = [m for m in second["messages"] if m["role"] == "tool"]
    assert [m["tool_call_id"] for m in tools] == ["c1", "c2"]
    assert "reasoning_content" not in second["messages"][2], "the thinking is not sent back to the local model"
    assert got["cached"] == 880 and got["in"] == 1900


def test_a_provider_without_a_loop_is_refused_at_once():
    with pytest.raises(ValueError):
        lp.Chat("gemini", None, "x", [])


def test_an_order_that_reaches_another_house_costs_a_look_in_the_loop(play):
    """A look whose check reaches two other houses costs two looks, and a probe past the looks left is refused
    (A32); the look a call was made in is recorded with it."""
    rival, other = "Obraje de Getsemaní", "Bodega del Puerto"
    borrow = lambda to, n: {"verb": "OFFER", "to": to, "terms": {"verb": "BORROW", "amount": n, "rate": 5, "turns": 3}}
    desk, chat = _chat(play, script=[
        [("check", {"orders": [borrow(rival, 400), borrow(other, 400)]}), ("books", {"figures": ["cash"]})],
        [("check", {"orders": [borrow(rival, 200)]})],
        [("check", {"orders": [borrow(rival, 100), borrow(other, 100)]})],      # two probes, one look left
        [(lp.DECIDE, DECISION)]])
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert got["ended"] == "decide" and got["probes"] == 3 and got["looks"] == lp.MAX_LOOKS
    assert [(c["look"], c["error"]) for c in got["calls"]] == [(1, False), (1, False), (3, False), (4, True)]
    assert {"role": "user", "content": lp.LAST_LOOK} in chat.messages


def test_the_looks_left_are_told_to_the_desk_on_every_round(play):
    """After a look that only reads, two probes leave one look: a third and fourth probe are refused, not charged at
    a cut rate (QA round 4, 2: setting the room only on the first round gave 4 probes in 3 looks)."""
    rival, other = "Obraje de Getsemaní", "Bodega del Puerto"
    gift = lambda to: {"verb": "GIFT", "house": to, "amount": 5}
    desk, chat = _chat(play, script=[
        [("books", {"figures": ["cash"]})],
        [("check", {"orders": [gift(rival), gift(other)]})],
        [("check", {"orders": [gift(rival), gift(other)]})],
        [(lp.DECIDE, DECISION)]])
    got = lp.run_loop(chat, desk, "BRIEFING")
    assert [c["error"] for c in got["calls"]] == [False, False, True] and got["probes"] == 2


def test_a_decision_written_as_text_is_checked_once_as_a_decide_call_is(play):
    """Review, 2026-12-22: a decision given as text skipped the one fix (4 of 22 asks of the L2 proof ended so)."""
    desk, asked = _desk(play), []
    note = lambda d: asked.append(d) or "fix it"
    chat = lp.Chat("script", "m", "S", [], [json.dumps(dict(DECISION, plan="one")), json.dumps(dict(DECISION, plan="two"))])
    got = lp.run_loop(chat, desk, "B", on_decide=note)
    assert got["ended"] == "text" and got["decision"]["plan"] == "two" and got["first_decision"]["plan"] == "one"
    assert len(asked) == 1 and got["fix"] == "fix it" and {"role": "user", "content": "fix it"} in chat.messages


def test_a_host_that_can_pay_no_more_keeps_the_decision_it_paid_for(play):
    """`on_step` answering true (the spend ceiling): a decision in that call is taken with no fix; a look is not run."""
    asked = []
    desk, chat = _chat(play, script=[[(lp.DECIDE, DECISION)]])
    got = lp.run_loop(chat, desk, "B", on_step=lambda s: True, on_decide=lambda d: asked.append(d) or "fix it")
    assert got["ended"] == "decide" and got["decision"] == DECISION and not asked
    desk, chat = _chat(play, script=[[("rules", {"verb": "HIRE"})], [(lp.DECIDE, DECISION)]])
    got = lp.run_loop(chat, desk, "B", on_step=lambda s: True)
    assert got["ended"] == "budget" and got["decision"] is None and got["calls"] == [] and len(got["steps"]) == 1


def test_a_400_that_is_not_about_strict_tools_does_not_turn_them_off(play, monkeypatch):
    canned = _Canned([RuntimeError("HTTP 400 from x: prompt is too long"), RuntimeError("HTTP 400 from x: prompt is too long")])
    monkeypatch.setattr(cb, "_http_json", canned)
    monkeypatch.setattr(lp, "_strict_refused", {})
    monkeypatch.setattr(cb, "schema_too_large_for_anthropic", lambda s: "")     # sent strict, then refused for another cause
    desk, chat = _chat(play, provider="anthropic")
    assert lp.run_loop(chat, desk, "BRIEFING")["ended"] == "error"
    assert "anthropic" not in lp._strict_refused and len(canned.bodies) == 2


def test_the_decide_tool_describes_the_schema_it_is_given(play):
    from c1600.brain import loop_brain
    full = lp.decide_tool(play[3])["description"]
    loop = lp.decide_tool(loop_brain.loop_schema(play[3]))["description"]
    assert "expect" in full and "expect" not in loop
    assert "up to {} orders".format(aa.max_orders()) in loop and "up to {} messages".format(aa.MAX_MESSAGES) in loop
    one = dict(play[3], properties=dict(play[3]["properties"], orders={"type": "array", "maxItems": 1}))
    assert "up to 1 order," in lp.decide_tool(one)["description"]
