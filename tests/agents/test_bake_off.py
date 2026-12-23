"""The bake-off (tools/bake_off.py) and what it needs from the brain: Claude's usage and thinking settings,
and answers cut off at the token limit counted for every provider. No model and no key are needed."""
import json
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from c1600.brain import cerebro_cartagena as c   # noqa: E402
import bake_off                                  # noqa: E402

ANSWER = {"model": "claude-haiku-5-5", "stop_reason": "end_turn",
          "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": ' {"say": "hola"} '}],
          "usage": {"input_tokens": 100, "cache_read_input_tokens": 400, "cache_creation_input_tokens": 50, "output_tokens": 30}}


@pytest.fixture
def sent(monkeypatch):
    """Every request call_anthropic makes, answered with ANSWER (or what the test puts in sent.answer)."""
    log = SimpleNamespace(bodies=[], answer=dict(ANSWER))

    def fake(url, head, body=None):
        assert url == "https://api.anthropic.com/v1/messages" and head["anthropic-version"]
        log.bodies.append(body)
        return log.answer

    monkeypatch.setattr(c, "_http_json", fake)
    for k in ("CEREBRO_THINKING", "CEREBRO_EFFORT", "CEREBRO_MAX_TOKENS", "CEREBRO_THINKING_DISPLAY"):
        monkeypatch.delenv(k, raising=False)
    c._schema_refused.pop("anthropic", None)
    return log


def test_claude_reports_its_usage_and_why_it_stopped(sent):
    assert c.call_anthropic("decide", "claude-haiku-5-5") == '{"say": "hola"}', "thinking blocks carry no answer"
    assert c.LAST_USAGE == {"in": 550, "out": 30, "reasoning": 0, "model": "claude-haiku-5-5", "cached": 400, "stop": "end_turn",
                            "cache_written": 50, "thinking": ""}
    body = sent.bodies[-1]
    assert "thinking" not in body and "output_config" not in body, "nothing set: the model's own default"
    assert body["max_tokens"] == 16000, "a model that may think gets room to think and still answer"


def test_thinking_off_is_disabled_on_haiku_and_between_tools_on_sonnet(sent, monkeypatch):
    monkeypatch.setenv("CEREBRO_THINKING", "off")
    schema = {"type": "object", "properties": {"say": {"type": "string"}}, "additionalProperties": False}
    c.call_anthropic("decide", "claude-haiku-5-5", schema)
    body = sent.bodies[-1]
    assert body["thinking"] == {"type": "disabled"} and body["max_tokens"] == 1200
    assert body["output_config"] == {"format": {"type": "json_schema", "schema": schema}}
    c.call_anthropic("decide", "claude-sonnet-5-5", schema)
    assert sent.bodies[-1]["thinking"] == {"type": "between_tools"}


def test_a_schema_too_large_for_anthropic_is_not_sent_and_the_record_says_why(sent, monkeypatch):
    """Anthropic takes at most 16 union-typed and 24 optional parameters in one schema (its 400s, 2026-12-23). The
    decision schema of a house in the city has far more: it is not sent, the answer is asked for in the prompt, and
    the record names why. A schema within the limits still goes."""
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    monkeypatch.setattr(aa, "DECISIONS_FILE", os.devnull)
    monkeypatch.setattr(aa, "PERSISTENT_HOUSES", set())
    monkeypatch.setattr(c, "_schema_not_sent", {})
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    big = aa.decision_schema(e, "Compañía de Algodón", list(c.MOODS), c.GOOD_ES)
    why = c.schema_too_large_for_anthropic(big)
    assert why.startswith("not sent:") and "takes 16" in why
    c.call_anthropic("decide", "claude-haiku-5-5", big)
    assert "output_config" not in sent.bodies[-1] and len(sent.bodies) == 1, "no format, and no request spent on a 400"
    assert c.schema_note("anthropic") == why and "anthropic" not in c._schema_refused
    small = {"type": "object", "properties": {"say": {"type": ["string", "null"]}}, "required": ["say"], "additionalProperties": False}
    assert c.schema_too_large_for_anthropic(small) == ""
    c.call_anthropic("decide", "claude-haiku-5-5", small)
    assert sent.bodies[-1]["output_config"] == {"format": {"type": "json_schema", "schema": small}}


def test_effort_and_the_schema_share_output_config(sent, monkeypatch):
    monkeypatch.setenv("CEREBRO_THINKING", "adaptive")
    monkeypatch.setenv("CEREBRO_EFFORT", "medium")
    monkeypatch.setenv("CEREBRO_MAX_TOKENS", "8000")
    c.call_anthropic("decide", "claude-opus-5-5", {"type": "object"})
    body = sent.bodies[-1]
    assert body["thinking"] == {"type": "adaptive"} and body["max_tokens"] == 8000
    assert body["output_config"] == {"effort": "medium", "format": {"type": "json_schema", "schema": {"type": "object"}}}


def test_cut_off_and_refused_answers_are_counted(monkeypatch):
    monkeypatch.setenv("CEREBRO_PRICE_IN", "1")
    b = c.Cerebro(provider="anthropic", background=False, cast=[], budget_usd=100)
    for stop in ("max_tokens", "length", "refusal", "end_turn", "stop"):
        c.LAST_USAGE.clear()
        c.LAST_USAGE.update({"in": 10, "out": 5, "stop": stop})
        b._account("prompt", "answer")
    assert b.stats["truncated"] == 2 and b.stats["refused"] == 1
    assert b.status()["truncated"] == 2, "the evaluation reads the counts from status()"


def test_the_contestants_file_is_sound():
    book = bake_off.load()
    names = [x["name"] for x in book["contestants"]]
    assert len(names) == len(set(names))
    for x in book["contestants"]:
        assert x["provider"] in ("local", "xai", "anthropic", "gemini") and x["model"]
        assert len(x["prices"]) == 3 and all(p >= 0 for p in x["prices"]) and x["set"] in ("core", "optional")
        assert all(k.startswith("CEREBRO_") for k in x.get("env") or {})
        if x["provider"] == "anthropic" and x["model"] in ("claude-opus-5-5", "claude-fable-5-2"):
            assert (x.get("env") or {}).get("CEREBRO_THINKING") != "off", "these models cannot turn thinking off"
    core = {x["provider"] for x in bake_off.pick(book)}
    assert {"local", "xai", "anthropic"} <= core


def test_each_contestant_runs_with_its_own_settings_and_a_ceiling_it_can_finish_under(monkeypatch):
    book = bake_off.load()
    by = {x["name"]: x for x in book["contestants"]}
    monkeypatch.setenv("CEREBRO_THINKING", "adaptive")           # left over from the caller: must not leak
    env = bake_off.env_for(by["haiku"])
    assert env["CEREBRO_THINKING"] == "off" and env["CEREBRO_PRICE_IN"] == "0.1"
    assert "CEREBRO_THINKING" not in bake_off.env_for(by["grok-4.20"])
    args = SimpleNamespace(budget=None, turns=30)
    opus = bake_off.budget_for(by["opus-low"], args, book)
    assert opus >= 2.5 * bake_off.estimate(by["opus-low"], book["estimate"], 1) - 0.01
    assert bake_off.budget_for(by["local-llama-8b"], args, book) == 0.25
    assert bake_off.budget_for(by["opus-low"], SimpleNamespace(budget=1.0, turns=30), book) == 1.0


def test_a_bake_off_runs_end_to_end_on_the_scripted_opponent(tmp_path):
    book = {"estimate": bake_off.load()["estimate"], "contestants": [
        {"name": "script-a", "set": "core", "provider": "script", "model": "fixed", "prices": [0, 0, 0], "env": {}},
        {"name": "script-b", "set": "core", "provider": "script", "model": "fixed", "prices": [0, 0, 0],
         "env": {"CEREBRO_MAX_ORDERS": "1"}}]}
    path = tmp_path / "contestants.json"
    path.write_text(json.dumps(book), encoding="utf-8")
    env = dict(os.environ, BAKE_OFF_CONTESTANTS=str(path), PYTHONIOENCODING="utf-8")
    folder = tmp_path / "out"
    cmd = [sys.executable, os.path.join(ROOT, "tools", "bake_off.py"), "run", "--turns", "3", "--seeds", "1700",
           "--repeats", "1", "--dir", str(folder)]
    out = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert out.returncode == 0, out.stdout + out.stderr
    assert (folder / "script-a.json").exists() and (folder / "script-b.json").exists()
    report = (folder / "comparison.md").read_text(encoding="utf-8")
    assert "| script-a |" in report and "| script-b |" in report and "Casa Aguirre" in report
    again = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert again.returncode == 0 and again.stdout.count("not run again") == 2, "a folder resumes: done sheets are kept"
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    assert [x["name"] for x in plan["contestants"]] == ["script-a", "script-b"] and set(plan["budget_usd_per_run"]) == {"script-a", "script-b"}
    other = subprocess.run(cmd[:cmd.index("--turns") + 1] + ["4"] + cmd[cmd.index("--turns") + 2:] + ["--only", "script-a"],
                           cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert other.returncode != 0 and "would not compare" in other.stdout + other.stderr, "a folder holds one way of playing"


def test_a_sheet_carries_no_folder_of_this_machine(tmp_path):
    """Sheets are committed to a public repository."""
    inside = os.path.join(ROOT, "scriptoutputs", "bakeoff_x", "haiku")
    assert bake_off.in_repo(inside) == "scriptoutputs/bakeoff_x/haiku", "the same on every machine"
    assert bake_off.in_repo(str(tmp_path / "haiku")) == str(tmp_path / "haiku"), "outside the repository it is left alone"
    args = SimpleNamespace(house=bake_off.CAST, seeds="1700", repeats=1, turns=4)
    cmd = bake_off.command_for({"provider": "script", "model": "fixed", "name": "haiku"}, args, inside, 0.25)
    assert cmd[cmd.index("--out") + 1] == "scriptoutputs/bakeoff_x/haiku"


def test_a_finished_folder_is_told_where_its_record_goes(tmp_path):
    """Ruling C16: a bake-off's folder is a record, kept in the sibling repository at the path it has in the game."""
    folder = os.path.join(ROOT, "scriptoutputs", "bakeoff_x")
    there = tmp_path / "Cartagena1600-records"
    missing = bake_off.records_note(folder, records=str(there))
    assert "records folder not found (../Cartagena1600-records)" in missing and "scriptoutputs/bakeoff_x" in missing
    there.mkdir()
    found = bake_off.records_note(folder, records=str(there))
    assert "cp -r scriptoutputs/bakeoff_x ../Cartagena1600-records/scriptoutputs/" in found and "git push" in found
    assert 'git commit -m "bake-off bakeoff_x"' in found
    for text in (missing, found):
        assert str(tmp_path) not in text and ROOT not in text, "it names no folder of this machine"
    assert os.path.dirname(bake_off.RECORDS) == os.path.dirname(ROOT), "the records sit next to the game"


def _openai_answer(stop):
    return {"model": "m", "choices": [{"finish_reason": stop, "message": {"content": ' {"say": "x"} '}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 4}}


@pytest.mark.parametrize("call", ["call_xai", "call_local"])
def test_xai_and_local_report_why_they_stopped(monkeypatch, call):
    monkeypatch.setattr(c, "_http_json", lambda url, head, body=None: _openai_answer("length"))
    assert getattr(c, call)("decide", "m") == '{"say": "x"}'
    assert c.LAST_USAGE["stop"] == "length", "an answer cut off at the limit must be countable"
    monkeypatch.setattr(c, "_http_json", lambda url, head, body=None: {"choices": [{"message": {"content": "{}"}}]})
    getattr(c, call)("decide", "m")
    assert c.LAST_USAGE["stop"] == "", "a server that does not say is not a cut-off"


def test_the_ceiling_and_the_cost_follow_the_turns():
    book = bake_off.load()
    opus = {x["name"]: x for x in book["contestants"]}["opus-low"]
    at30 = bake_off.budget_for(opus, SimpleNamespace(budget=None, turns=30), book)
    at60 = bake_off.budget_for(opus, SimpleNamespace(budget=None, turns=60), book)
    assert at60 == pytest.approx(2 * at30, abs=0.02)


def test_the_provider_message_is_shown_for_a_refused_schema():
    line = 'HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"message":"Enum value \'cloth\' does not match"}}'
    assert bake_off.why_refused(line) == "Enum value 'cloth' does not match"
    assert bake_off.why_refused("timed out") == "timed out" and bake_off.why_refused(None) == ""


def test_dotenv_settings_names_only_the_brain_settings(tmp_path):
    env = tmp_path / ".env"
    env.write_text("XAI_API_KEY=secret\n# CEREBRO_OLD=1\nCEREBRO_THINKING=adaptive\n\nCEREBRO_EFFORT = low\n", encoding="utf-8")
    assert bake_off.dotenv_settings(str(env)) == ["CEREBRO_THINKING", "CEREBRO_EFFORT"]
    assert bake_off.dotenv_settings(str(tmp_path / "none")) == []


ESTIMATE = bake_off.load()["estimate"]
SCRIPT = [{"name": n, "set": "core", "provider": "script", "model": "fixed", "prices": [0, 0, 0], "env": {}} for n in ("a", "b")]


@pytest.fixture
def run_args(tmp_path, monkeypatch):
    """cmd_run on two scripted contestants in tmp_path, with no .env setting and no subprocess."""
    monkeypatch.setattr(bake_off, "load", lambda path=None: {"estimate": ESTIMATE, "contestants": SCRIPT})
    monkeypatch.setattr(bake_off, "dotenv_settings", lambda path=None: [])
    monkeypatch.setattr(bake_off, "write_report", lambda folder: os.path.join(folder, "comparison.md"))
    return SimpleNamespace(smoke=False, only=None, seeds="1700", repeats=1, turns=3, budget=None, house=bake_off.CAST,
                           dir=str(tmp_path), serial=False, no_check=True)



def test_a_crash_in_one_contestant_is_a_failure_and_the_lane_goes_on(run_args, monkeypatch):
    ran = []

    def fake(c, args, folder, say, budget):
        ran.append(c["name"])
        if c["name"] == "a":
            raise ValueError("boom")
        return True

    monkeypatch.setattr(bake_off, "run_one", fake)
    assert bake_off.cmd_run(run_args) == 1, "a crash must not pass as success"
    assert ran == ["a", "b"], "the lane goes on to its next contestant"


def test_a_contestant_none_of_whose_calls_was_answered_has_failed(tmp_path, monkeypatch):
    def fake_call(cmd, **kw):
        sheet = {"summary": {"model": {"calls": 0, "errors": 12}, "agents": {}}}
        (tmp_path / "haiku.json").write_text(json.dumps(sheet), encoding="utf-8")
        return 0

    monkeypatch.setattr(bake_off.subprocess, "call", fake_call)
    args = SimpleNamespace(house=bake_off.CAST, seeds="1700", repeats=1, turns=3)
    said = []
    claude = {"name": "haiku", "provider": "anthropic", "model": "claude-haiku-5-5", "prices": [0.1, 0.01, 0.5], "env": {}}
    assert bake_off.run_one(claude, args, str(tmp_path), said.append, 0.25) is False
    assert "no model call was answered" in said[-1]


def test_a_setting_in_dotenv_stops_the_run_before_anything_is_written(run_args, monkeypatch, tmp_path):
    monkeypatch.setattr(bake_off, "dotenv_settings", lambda path=None: ["CEREBRO_THINKING"])
    with pytest.raises(SystemExit, match="CEREBRO_THINKING"):
        bake_off.cmd_run(run_args)
    assert not (tmp_path / "plan.json").exists()


def test_a_contestant_not_ready_leaves_no_plan(run_args, monkeypatch, tmp_path):
    monkeypatch.setattr(bake_off, "check_one", lambda c: (False, "no key"))
    run_args.no_check = False
    with pytest.raises(SystemExit, match="nothing run"):
        bake_off.cmd_run(run_args)
    assert not (tmp_path / "plan.json").exists(), "the plan records what ran, not what was asked"


@pytest.mark.parametrize("change", [{"code_version": "0000000000"}, {"git": {"commit": "000000000000", "state": "clean"}},
                                    {"git": {"commit": None, "state": "ffffffffff"}}])
def test_a_folder_played_on_other_code_is_refused(run_args, monkeypatch, tmp_path, change):
    import agent_eval
    git = agent_eval.git_state()
    plan = {"seeds": "1700", "repeats": 1, "turns": 3, "cast": bake_off.CAST, "contestants": [], "budget_usd_per_run": {},
            "code_version": agent_eval.code_version(), "git": git}
    plan.update({k: (dict(git, **{x: y for x, y in v.items() if y is not None}) if k == "git" else v) for k, v in change.items()})
    (tmp_path / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    monkeypatch.setattr(bake_off, "run_one", lambda *a: pytest.fail("nothing may run"))
    with pytest.raises(SystemExit, match="would not compare"):
        bake_off.cmd_run(run_args)


def test_a_new_attempt_sets_the_failed_ones_record_aside(tmp_path, monkeypatch):
    old = tmp_path / "a_record" / "seed1" / "model"
    old.mkdir(parents=True)
    (old / "calls.jsonl").write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(bake_off.subprocess, "call", lambda *a, **k: 1)
    said = []
    assert bake_off.run_one(SCRIPT[0], SimpleNamespace(house=bake_off.CAST, seeds="1", repeats=1, turns=1), str(tmp_path), said.append, 0.1) is False
    aside = [p for p in os.listdir(tmp_path) if p.startswith("a_record_failed_")]
    assert len(aside) == 1 and not (tmp_path / "a_record").exists() and any("earlier attempt" in s for s in said)


@pytest.mark.parametrize("key,value", [("seeds", "7"), ("repeats", 2), ("cast", "Casa Aguirre")])
def test_a_folder_played_another_way_is_refused(run_args, monkeypatch, tmp_path, key, value):
    plan = {"seeds": "1700", "repeats": 1, "turns": 3, "cast": bake_off.CAST, "contestants": [], "budget_usd_per_run": {}}
    plan[key] = value
    (tmp_path / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    monkeypatch.setattr(bake_off, "run_one", lambda *a: pytest.fail("nothing may run"))
    with pytest.raises(SystemExit, match="would not compare"):
        bake_off.cmd_run(run_args)


def test_a_kept_sheet_keeps_the_ceiling_it_was_played_under(run_args, monkeypatch, tmp_path):
    plan = {"seeds": "1700", "repeats": 1, "turns": 3, "cast": bake_off.CAST, "contestants": SCRIPT,
            "budget_usd_per_run": {"a": 9.0, "b": 9.0}}
    (tmp_path / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (tmp_path / "a.json").write_text("{}", encoding="utf-8")            # a was played; b was not
    monkeypatch.setattr(bake_off, "run_one", lambda *a: True)
    run_args.budget = 1.0
    assert bake_off.cmd_run(run_args) == 0
    kept = json.loads((tmp_path / "plan.json").read_text(encoding="utf-8"))["budget_usd_per_run"]
    assert kept == {"a": 9.0, "b": 1.0}


def test_a_path_on_another_drive_is_left_alone_and_loses_no_run(tmp_path, monkeypatch):
    """os.path.relpath raises between drives (or to a share): the sheet must still be written (QA re-check, A)."""
    import agent_eval

    def other_drive(path, start=None):
        raise ValueError("path is on mount 'Z:', start on mount 'C:'")

    monkeypatch.setattr(os.path, "relpath", other_drive)
    assert bake_off.in_repo(str(tmp_path / "haiku")) == str(tmp_path / "haiku")
    stem = str(tmp_path / "script")
    for k in [k for k in os.environ if k.startswith("CEREBRO_")] + ["CEREBRO_MODEL", "CEREBRO_MAX_ORDERS", "CEREBRO_OPTIONS",
                                                                 "CEREBRO_TEMPERATURE", "CEREBRO_PRICE_IN", "CEREBRO_PRICE_OUT"]:
        monkeypatch.setenv(k, os.environ.get(k, ""))           # main() sets them: monkeypatch puts back what was here
        if not os.environ[k]:
            monkeypatch.delenv(k)
    monkeypatch.setattr(sys, "argv", ["agent_eval.py", "--provider", "script", "--seeds", "1700", "--turns", "1", "--out", stem])
    agent_eval.main()
    sheet = json.loads((tmp_path / "script.json").read_text(encoding="utf-8"))
    assert sheet["args"]["out"] == stem and (tmp_path / "script.md").exists()
    assert set(sheet["runs"][0]["memory"]) >= {"Casa Aguirre"}, "a sheet keeps each house's memory (its plans and lessons)"


def test_a_lower_case_setting_in_dotenv_is_caught(tmp_path):
    env = tmp_path / ".env"
    env.write_text("cerebro_thinking=off\n", encoding="utf-8")
    assert bake_off.dotenv_settings(str(env)) == ["cerebro_thinking"], "Windows reads it as CEREBRO_THINKING"


def test_list_follows_the_turns(capsys):
    def total(turns):
        bake_off.cmd_list(SimpleNamespace(seeds="1700", repeats=1, turns=turns))
        line = [x for x in capsys.readouterr().out.splitlines() if "core set" in x][0]
        return float(line.split("about ")[1].split(" USD")[0])
    assert total(60) == pytest.approx(2 * total(30), rel=0.01)


def _sheet(folder, name, calls, errors):
    sheet = json.loads(open(os.path.join(ROOT, "scriptoutputs", "bakeoff_20261214", "haiku.json"), encoding="utf-8").read())
    sheet["summary"]["model"].update(calls=calls, errors=errors)
    (folder / (name + ".json")).write_text(json.dumps(sheet), encoding="utf-8")


def test_a_kept_sheet_that_is_not_a_models_play_fails_on_resume(tmp_path):
    claude = {"name": "haiku", "provider": "anthropic", "model": "claude-haiku-5-5", "prices": [0.1, 0.01, 0.5], "env": {}}
    said = []
    for calls, errors, ok in ((0, 30, False), (5, 85, False), (85, 5, True)):
        _sheet(tmp_path, "haiku", calls, errors)
        assert bake_off.run_one(claude, None, str(tmp_path), said.append, 0.25) is ok, (calls, errors)


def test_the_comparison_names_contestants_that_did_not_play(tmp_path):
    claude = {"provider": "anthropic", "model": "claude-haiku-5-5", "prices": [0.1, 0.01, 0.5], "set": "core", "env": {}}
    plan = {"seeds": "1700", "repeats": 1, "turns": 30, "cast": bake_off.CAST, "budget_usd_per_run": {},
            "contestants": [dict(claude, name=n) for n in ("silent", "mostly", "fine", "crashed")]}
    (tmp_path / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    _sheet(tmp_path, "silent", 0, 30)
    _sheet(tmp_path, "mostly", 5, 85)
    _sheet(tmp_path, "fine", 85, 5)
    report = open(bake_off.write_report(str(tmp_path)), encoding="utf-8").read()
    assert "**No model call was answered for silent**" in report
    assert "**More calls failed than were answered for mostly**" in report
    assert "**No sheet yet for crashed**" in report and "fine" not in report.split("No sheet yet")[1]
