# -*- coding: utf-8 -*-
"""The agent loop, L2: the providers speak in tool calls, and a house looks before it decides.

docs/agents/AGENT_LOOP_DESIGN.md, sections 8 and 10.  A `Chat` holds one house's conversation for one decision in the
provider's own shape, and only ever adds to it: the providers' prompt caches match on the prefix, and a thinking
model's blocks are valid only in the conversation that produced them, so nothing sent is edited or dropped.
`run_loop` gives the house its briefing, answers its looks with the Desk (c1600/brain/loop_tools.py) and ends on
the `decide` tool, whose arguments are the decision schema the single pass already uses.

    anthropic   Messages API.  The prefix is tools, then system, then messages. The Desk's tools are the same for
                every house and carry a breakpoint of their own (on the last tool before `decide`), so one house's
                decision reads them from the cache another house wrote; `decide`, narrowed to the house, and the
                head come after and are cached within the decision (a breakpoint on the system text); the
                request's own cache_control moves the last breakpoint to the newest message, so each look reads
                the one before it from the cache.  The assistant's content goes back exactly as it came,
                thinking blocks included; the tool results of one look go back in one user message.
    local, xai  The OpenAI chat format: tools as functions, the answer's tool_calls, one "tool" message per call.
    script      A list of steps played in order, for tests: free, and the same every time.

Stdlib HTTP only, as the rest of the brain (c1600/brain/cerebro_cartagena.py, section 10).
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Callable, Dict, List, Optional

from c1600.brain import cerebro_cartagena as cb

MAX_LOOKS = 4                    # rounds of read tools before the house must decide (ruling A31)
DECIDE = "decide"
RESULT_CHARS_MAX = 6000          # the most of one tool's answer sent back (the Desk caps its rows well below this)
LOOP_PROVIDERS = ("anthropic", "local", "xai", "script")

DECIDE_DESCRIPTION = ("Give your decision for this turn: your plan, what to avoid, up to {orders}, up to {messages}"
                      "{expect}, your mood and what you say. This ends your turn.")
HEAD = ("You run a trading house in Cartagena de Indias, c. 1600. Each turn you may look before you decide: the "
        "tools read your own books, your orders and what the gates answered, the plaza, another house as the city "
        "sees it, the rules of an order; check asks the gates about orders without carrying them out, and project "
        "plays them a few turns ahead on a copy of the city. You have at most {looks} looks, each one a round of "
        "tool calls (several calls in one round are one look); in check and project each order that reaches another "
        "house costs a look of its own, and so it does when your decision is checked. Look only when it can change what you do. End every turn by calling decide.")
LAST_LOOK = "That was your last look. Call decide now."
NUDGE = "Give your decision by calling the decide tool."

_strict_refused: Dict[str, str] = {}      # provider -> why it would not take strict tools (then they are sent loose)


class Chat:
    """One house's conversation with one provider for one decision. Append-only."""

    def __init__(self, provider: str, model: Optional[str], system: str, tools: List[dict],
                 script: Optional[List[Any]] = None):
        if provider not in LOOP_PROVIDERS:
            raise ValueError("no tool loop for provider {!r} (known: {})".format(provider, ", ".join(LOOP_PROVIDERS)))
        self.provider = provider
        self.model = model or os.environ.get("CEREBRO_MODEL") or cb.DEFAULT_MODELS.get(provider) or ""
        self.system, self.tools = system, list(tools)
        self.messages: List[dict] = []
        self.script = list(script or [])
        self.sent: List[dict] = []                # every request body, for the tests and the record (script: none)

    # -- what goes in ----------------------------------------------------------------------------------------------
    def user(self, text: str) -> None:
        self.messages.append({"role": "user", "content": text})

    def answer(self, results: List[dict], note: str = "") -> None:
        """The answers to one look: [{"id", "name", "content" (text), "error" (bool)}], and a line after them."""
        if self.provider == "anthropic":
            blocks: List[dict] = [{"type": "tool_result", "tool_use_id": r["id"], "content": r["content"],
                                   **({"is_error": True} if r.get("error") else {})} for r in results]
            if note:
                blocks.append({"type": "text", "text": note})
            self.messages.append({"role": "user", "content": blocks})
            return
        for r in results:
            self.messages.append({"role": "tool", "tool_call_id": r["id"], "content": r["content"]})
        if note:
            self.messages.append({"role": "user", "content": note})

    # -- one model call ----------------------------------------------------------------------------------------------
    def step(self) -> dict:
        """Ask once. Returns {"text", "calls": [{"id", "name", "args", "bad"}], "stop", "usage"}; the answer is
        already appended to the conversation."""
        t0 = time.time()
        if self.provider == "script":
            out = self._step_script()
        elif self.provider == "anthropic":
            out = self._step_anthropic()
        else:
            out = self._step_openai()
        out["usage"]["latency_s"] = round(time.time() - t0, 3)
        return out

    def _step_script(self) -> dict:
        if not self.script:
            raise RuntimeError("the script has no step left")
        step = self.script.pop(0)
        n = len(self.messages)
        if isinstance(step, str):
            self.messages.append({"role": "assistant", "content": step})
            return {"text": step, "calls": [], "stop": "end_turn", "usage": _usage(model="script")}
        calls = [{"id": "s{}_{}".format(n, i), "name": name, "args": args, "bad": ""} for i, (name, args) in enumerate(step)]
        self.messages.append({"role": "assistant", "calls": calls})
        return {"text": "", "calls": calls, "stop": "tool_use", "usage": _usage(model="script")}

    def _anthropic_body(self, strict: bool) -> dict:
        extra = cb._anthropic_thinking(self.model)
        off = (extra.get("thinking") or {}).get("type") in ("disabled", "between_tools")
        tools = []
        for t in self.tools:
            d = {"name": t["name"], "description": t["description"], "input_schema": t["input_schema"]}
            if strict and t.get("strict"):
                d["strict"] = True
            tools.append(d)
        shared = next((i for i, t in enumerate(tools) if t["name"] == DECIDE), len(tools)) - 1
        if shared >= 0:              # the tools every house shares end here: cached across houses and decisions
            tools[shared]["cache_control"] = {"type": "ephemeral"}
        return dict({"model": self.model, "max_tokens": int(os.environ.get("CEREBRO_MAX_TOKENS") or (2000 if off else 16000)),
                     # tools then system is one prefix: this breakpoint caches both, unchanged across the looks
                     "system": [{"type": "text", "text": self.system, "cache_control": {"type": "ephemeral"}}],
                     "tools": tools,
                     "cache_control": {"type": "ephemeral"},     # and this one follows the newest message
                     "messages": list(self.messages)}, **extra)

    def _step_anthropic(self) -> dict:
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        head = {"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"}
        url = "https://api.anthropic.com/v1/messages"
        # a strict tool too large for Anthropic's grammar would only earn a 400 (cerebro_cartagena, 2026-12-23): sent loose
        strict = "anthropic" not in _strict_refused and any(
            t.get("strict") and not cb.schema_too_large_for_anthropic(t["input_schema"]) for t in self.tools)
        body = self._anthropic_body(strict)
        try:
            d = cb._http_json(url, head, body)
        except RuntimeError as e:
            if not strict or "HTTP 400" not in str(e):
                raise
            body = self._anthropic_body(False)
            d = cb._http_json(url, head, body)       # a 400 for another cause fails here too, and is raised
            _strict_refused["anthropic"] = str(e)[:300]     # only now: the same request went through without strict
        self.sent.append(body)
        content = d.get("content") or []
        self.messages.append({"role": "assistant", "content": content})      # exactly as it came: thinking blocks too
        u = d.get("usage") or {}
        read, wrote = int(u.get("cache_read_input_tokens") or 0), int(u.get("cache_creation_input_tokens") or 0)
        calls = [{"id": b.get("id"), "name": b.get("name"), "args": b.get("input"), "bad": ""}
                 for b in content if b.get("type") == "tool_use"]
        return {"text": "".join(b.get("text", "") for b in content if b.get("type") == "text").strip(),
                "calls": calls, "stop": d.get("stop_reason") or "",
                "thinking": "\n".join(str(b.get("thinking") or "") for b in content if b.get("type") == "thinking").strip(),
                "usage": _usage(int(u.get("input_tokens") or 0) + read + wrote, int(u.get("output_tokens") or 0),
                                read, wrote, d.get("model") or self.model)}

    def _step_openai(self) -> dict:
        if self.provider == "local":
            url = os.environ.get("CEREBRO_LOCAL_URL", "http://127.0.0.1:8090/v1").rstrip("/") + "/chat/completions"
            head = {"Content-Type": "application/json"}
            if os.environ.get("CEREBRO_LOCAL_KEY"):
                head["Authorization"] = "Bearer " + os.environ["CEREBRO_LOCAL_KEY"]
            room = int(os.environ.get("CEREBRO_LOCAL_LOOP_MAX_TOKENS", "4000"))   # a thinking model thinks before each call
        else:
            key = os.environ.get("XAI_API_KEY", "")
            self.model = self.model or cb._xai_default_model(key)
            url = "https://api.x.ai/v1/chat/completions"
            head = {"Content-Type": "application/json", "Authorization": "Bearer " + key,
                    "x-grok-conv-id": os.environ.get("CEREBRO_CACHE_ID", "cartagena-1600")}
            room = int(os.environ.get("CEREBRO_MAX_TOKENS") or 16000)
        body: Dict[str, Any] = {
            "model": self.model or "local", "max_tokens": room, "tool_choice": "auto",
            "messages": [{"role": "system", "content": self.system}] + self.messages,
            "tools": [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                        "parameters": t["input_schema"]}} for t in self.tools]}
        if os.environ.get("CEREBRO_TEMPERATURE", "").strip():
            body["temperature"] = float(os.environ["CEREBRO_TEMPERATURE"])
        if self.provider == "local":
            think = os.environ.get("CEREBRO_LOCAL_THINKING", "").strip().lower()
            effort = os.environ.get("CEREBRO_LOCAL_EFFORT", "").strip().lower()
            kwargs = dict(({"enable_thinking": think == "on"} if think in ("on", "off") else {}),
                          **({"reasoning_effort": effort} if effort else {}))
            if kwargs:
                body["chat_template_kwargs"] = kwargs
        d = cb._http_json(url, head, body)
        self.sent.append(body)
        choice = (d.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        kept = {"role": "assistant", "content": msg.get("content") or ""}
        if msg.get("tool_calls"):
            kept["tool_calls"] = msg["tool_calls"]
        self.messages.append(kept)
        calls = []
        for i, c in enumerate(msg.get("tool_calls") or []):
            fn = c.get("function") or {}
            raw = fn.get("arguments")
            args, bad = raw, ""
            if isinstance(raw, str):
                try:
                    args = json.loads(raw) if raw.strip() else {}
                except ValueError:
                    args, bad = None, raw[:500]
            calls.append({"id": c.get("id") or "call_{}".format(i), "name": fn.get("name") or "", "args": args, "bad": bad})
        u = d.get("usage") or {}
        cached = int(((u.get("prompt_tokens_details") or {}).get("cached_tokens", 0)) or 0)
        timings = d.get("timings") or {}
        if not cached and timings.get("cache_n"):
            cached = int(timings["cache_n"])     # llama.cpp: the prompt tokens it kept from the slot's last request
        out = _usage(int(u.get("prompt_tokens", 0) or 0), int(u.get("completion_tokens", 0) or 0), cached, 0,
                     d.get("model") or self.model or self.provider)
        out["reasoning"] = int(((u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)) or 0)
        return {"text": (msg.get("content") or "").strip(), "calls": calls, "stop": choice.get("finish_reason") or "",
                "thinking": str(msg.get("reasoning_content") or ""), "usage": out}


def _usage(t_in: int = 0, t_out: int = 0, cached: int = 0, written: int = 0, model: str = "") -> dict:
    return {"in": t_in, "out": t_out, "cached": min(cached, t_in) if t_in else cached, "cache_written": written,
            "reasoning": 0, "model": model}


def decide_tool(schema: dict) -> dict:
    """The tool that ends a turn: its arguments are the decision (agent_actions.decision_schema), held to it. Its
    description names what this schema asks, no more: the orders and messages it allows, and `expect` only where the
    schema still has it (the loop's does not: loop_brain.loop_schema)."""
    props = schema.get("properties") or {}

    def most(key: str, default: int, one: str, many: str) -> str:
        n = (props.get(key) or {}).get("maxItems")
        n = n if isinstance(n, int) and not isinstance(n, bool) and n > 0 else default
        return "1 " + one if n == 1 else "{} {}".format(n, many)
    from c1600.orders import agent_actions as aa
    text = DECIDE_DESCRIPTION.format(orders=most("orders", aa.max_orders(), "order", "orders"),
                                     messages=most("messages", aa.MAX_MESSAGES, "message", "messages"),
                                     expect=", what you expect of the market" if "expect" in props else "")
    return {"name": DECIDE, "description": text, "input_schema": schema, "strict": True}


def _result_text(answer: Any) -> str:
    text = json.dumps(answer, ensure_ascii=False, separators=(",", ":"), default=str)
    if len(text) > RESULT_CHARS_MAX:
        text = text[:RESULT_CHARS_MAX] + "...(cut)"
    return text


def run_loop(chat: Chat, desk: Any, briefing: str, max_looks: int = MAX_LOOKS,
             on_step: Optional[Callable[[dict], None]] = None,
             on_decide: Optional[Callable[[dict], Optional[str]]] = None) -> dict:
    """Play one decision: the briefing, up to `max_looks` rounds of tool calls answered by the Desk, then decide.

    Returns {"decision": the decide tool's arguments or None, "ended": decide | text | cap | stop | error,
    "looks", "probes", "calls": [{"look", "name", "args", "chars", "error"}], "steps": [usage of each model call], "in", "cached",
    "out", "cached_share", "error"}.  `on_step(step)` is called after each model call (the host charges it); if it
    answers true the host can pay for no more calls: a decision this call carries is taken as it is, with no fix,
    and anything else ends the loop (ended "budget").
    A decision written as text instead of a decide call is taken if it parses (ended "text"); a turn that runs
    past its looks without deciding ends with no decision (ended "cap"), and the host falls back to its single pass.
    A round of calls is one look; when its orders in check or project reach other houses, it costs one look for each
    (A32): the Desk is told the looks left (`probe_room`) and refuses a call that would spend more.
    `on_decide(decision)` is the one fix inside the loop (L3): called on the first `decide` call, it returns None to
    take the decision, or a note that goes back as that call's answer; the house then decides again, and that second
    decision is taken as it is ("first_decision" keeps the one it replaced). A decision written as text in place of
    the call is checked the same way, and the note goes back as a message. The fix itself costs no look; the orders
    it checks that reach other houses do, as in `check` (A32): the Desk is told the looks left before `on_decide`,
    and the probes it counts there are charged."""
    out: Dict[str, Any] = {"decision": None, "ended": "", "looks": 0, "probes": 0, "calls": [], "steps": [], "error": "",
                           "first_decision": None, "fix": ""}
    chat.user(briefing)
    nudged, over = False, 0
    try:
        while True:
            step = chat.step()
            out["steps"].append(dict(step["usage"], stop=step["stop"]))
            halt = bool(on_step(step)) if on_step else False
            if step["stop"] in ("max_tokens", "length", "refusal"):
                out["ended"] = "stop"                     # a cut or refused answer: its tool calls are not run
                break

            def checked(decision: dict) -> Optional[str]:
                """The one fix: the host's note on the first decision, and the looks its probes cost (A32)."""
                if on_decide is None or out["first_decision"] is not None or halt:
                    return None
                room, probed = max(0, max_looks - out["looks"]), getattr(desk, "probes", 0)
                if hasattr(desk, "probe_room"):
                    desk.probe_room = room
                note = on_decide(decision)
                used = max(0, getattr(desk, "probes", 0) - probed)
                out["probes"] += used
                out["looks"] += min(room, used)
                return note

            decide = next((c for c in step["calls"] if c["name"] == DECIDE), None)
            if decide is not None and isinstance(decide["args"], dict):
                note = checked(decide["args"])
                if note:
                    out["first_decision"], out["fix"] = decide["args"], note
                    chat.answer([{"id": c["id"], "name": c["name"], "error": c is not decide,
                                  "content": note if c is decide else _result_text({"error": "not run: you decided"})}
                                 for c in step["calls"]])
                    continue
                out["decision"], out["ended"] = decide["args"], "decide"
                break
            if not step["calls"]:
                typed = cb.parse_json_decision(step["text"]) if step["text"] else None
                if typed is not None:
                    note = checked(typed)
                    if note:                               # no call to answer: the fix goes back as a message
                        out["first_decision"], out["fix"] = typed, note
                        chat.user(note)
                        continue
                    out["decision"], out["ended"] = typed, "text"
                    break
                if halt:
                    out["ended"] = "budget"
                    break
                if nudged:
                    out["ended"] = "text"
                    break
                nudged = True
                chat.user(NUDGE)
                continue
            if halt:
                out["ended"] = "budget"                    # the host pays for no more: the calls are not run
                break
            results = []
            spent = out["looks"] >= max_looks
            room = max_looks - out["looks"]
            probed = getattr(desk, "probes", 0)
            if hasattr(desk, "probe_room"):
                desk.probe_room = room
            for c in step["calls"]:
                if c["name"] == DECIDE:                    # a decide whose arguments did not parse
                    answer, err = {"error": "the decision is not a JSON object: " + (c["bad"] or "")[:200]}, True
                elif spent:
                    answer, err = {"error": "no looks left: call decide"}, True
                elif c["bad"] or not isinstance(c["args"], dict):
                    answer, err = {"error": "the arguments are not a JSON object"}, True
                else:
                    answer = desk.call(c["name"], c["args"])
                    err = isinstance(answer, dict) and "error" in answer and len(answer) == 1
                text = _result_text(answer)
                out["calls"].append({"look": out["looks"] + 1, "name": c["name"], "args": c["args"], "chars": len(text),
                                     "error": bool(err)})
                results.append({"id": c["id"], "name": c["name"], "content": text, "error": bool(err)})
            if spent:
                over += 1
                if over > 1:
                    out["ended"] = "cap"
                    break
            else:
                used = max(0, getattr(desk, "probes", 0) - probed)
                out["probes"] += used
                out["looks"] += min(room, max(1, used))
            chat.answer(results, LAST_LOOK if out["looks"] >= max_looks else "")
    except Exception as e:                                 # a failed call ends the loop; the host falls back
        out["ended"], out["error"] = "error", "{}: {}".format(type(e).__name__, str(e)[:300])
    if out["decision"] is None and out["first_decision"] is not None:
        out["decision"] = out["first_decision"]              # the fix went unanswered: the first decision stands
        out["ended"] = "fix unanswered" + (" ({})".format(out["ended"]) if out["ended"] else "")
    out["in"] = sum(s.get("in", 0) for s in out["steps"])
    out["cached"] = sum(s.get("cached", 0) for s in out["steps"])
    out["out"] = sum(s.get("out", 0) for s in out["steps"])
    out["cached_share"] = round(out["cached"] / out["in"], 3) if out["in"] else 0.0
    return out


def system_text(max_looks: int = MAX_LOOKS) -> str:
    return HEAD.format(looks=max_looks)
