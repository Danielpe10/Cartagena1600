"""The local provider: a model served on this machine through the OpenAI chat format
(docs/agents/TOKEN_ECONOMY.md, T3). Tested against a stand-in server; no model is needed."""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.brain import cerebro_cartagena as c


def _server(refuse_schema=False):
    seen = []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, body, self.headers.get("Authorization")))
            if refuse_schema and "response_format" in body:
                self.send_response(400); self.end_headers(); self.wfile.write(b'{"error":"no schema here"}')
                return
            out = {"model": "stand-in", "choices": [{"message": {"content": ' {"say": "hola"} '}}],
                   "usage": {"prompt_tokens": 11, "completion_tokens": 7, "prompt_tokens_details": {"cached_tokens": 5}}}
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps(out).encode("utf-8"))

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, seen


def test_local_provider_sends_the_schema_and_reads_the_answer_and_the_usage(monkeypatch):
    srv, seen = _server()
    try:
        monkeypatch.setenv("CEREBRO_LOCAL_URL", "http://127.0.0.1:{}/v1/".format(srv.server_port))
        monkeypatch.delenv("CEREBRO_LOCAL_KEY", raising=False)
        monkeypatch.setenv("CEREBRO_TEMPERATURE", "0.3")
        c._schema_refused.pop("local", None)
        schema = {"type": "object", "properties": {"say": {"type": "string"}}}
        assert c.call_local("decide", "", schema) == '{"say": "hola"}'
        path, body, auth = seen[-1]
        assert path == "/v1/chat/completions" and auth is None
        assert body["response_format"]["json_schema"]["schema"] == schema and body["temperature"] == 0.3
        assert body["messages"] == [{"role": "user", "content": "decide"}] and body["max_tokens"] > 0
        assert c.LAST_USAGE == {"in": 11, "out": 7, "reasoning": 0, "model": "stand-in", "cached": 5, "stop": "",
                                "thinking": "", "timings": {}}
        assert "response_format" not in (c.call_local("decide", ""), seen[-1][1])[1], "no schema asked, none sent"
    finally:
        srv.shutdown()


def test_a_server_that_refuses_the_schema_is_asked_without_it_from_then_on(monkeypatch):
    srv, seen = _server(refuse_schema=True)
    try:
        monkeypatch.setenv("CEREBRO_LOCAL_URL", "http://127.0.0.1:{}/v1".format(srv.server_port))
        c._schema_refused.pop("local", None)
        assert c.call_local("decide", "", {"type": "object"}) == '{"say": "hola"}'
        assert len(seen) == 2 and "response_format" in seen[0][1] and "response_format" not in seen[1][1]
        assert "local" in c._schema_refused
        c.call_local("decide", "", {"type": "object"})
        assert len(seen) == 3 and "response_format" not in seen[2][1]
    finally:
        c._schema_refused.pop("local", None)
        srv.shutdown()


def test_the_thinking_switch_goes_to_the_chat_template_and_is_sent_only_when_set(monkeypatch):
    srv, seen = _server()
    try:
        monkeypatch.setenv("CEREBRO_LOCAL_URL", "http://127.0.0.1:{}/v1".format(srv.server_port))
        monkeypatch.delenv("CEREBRO_LOCAL_THINKING", raising=False)
        monkeypatch.delenv("CEREBRO_LOCAL_EFFORT", raising=False)
        c.call_local("decide", "")
        assert "chat_template_kwargs" not in seen[-1][1], "unset: the server's own default"
        for value, on in (("off", False), ("ON", True)):
            monkeypatch.setenv("CEREBRO_LOCAL_THINKING", value)
            c.call_local("decide", "")
            assert seen[-1][1]["chat_template_kwargs"] == {"enable_thinking": on}
        monkeypatch.setenv("CEREBRO_LOCAL_EFFORT", "Low")
        c.call_local("decide", "")
        assert seen[-1][1]["chat_template_kwargs"] == {"enable_thinking": True, "reasoning_effort": "low"}
    finally:
        srv.shutdown()


def test_local_is_free_and_is_never_picked_unasked(monkeypatch):
    for k in ("CEREBRO_PROVIDER", "GOOGLE_API_KEY", "XAI_API_KEY", "ANTHROPIC_API_KEY",
              "CEREBRO_PRICE_IN", "CEREBRO_PRICE_OUT", "CEREBRO_PRICE_CACHED"):
        monkeypatch.delenv(k, raising=False)
    assert c.pick_provider() == "offline"
    monkeypatch.setenv("CEREBRO_PROVIDER", "local")
    assert c.pick_provider() == "local"
    b = c.Cerebro(provider="local", background=False, cast=[])
    assert (b.price_in, b.price_cached, b.price_out) == (0.0, 0.0, 0.0)
    assert c.Cerebro(provider="xai", background=False, cast=[]).price_in > 0
