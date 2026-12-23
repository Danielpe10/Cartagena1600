"""The run's record (c1600/brain/run_log.py): every call, order, message and turn of a play, written as it goes,
and changing nothing in the play it records."""
import json, os, shutil, sys, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pytest

from c1600.brain import cerebro_cartagena as c, run_log     # noqa: E402
import agent_eval, agent_trial, bake_off                     # noqa: E402

CAST = ["Casa Aguirre", "Compania de Algodon"]


@pytest.fixture
def out():
    """A folder inside the project (logs/ is ignored by git), emptied after the test."""
    path = os.path.join(ROOT, "logs", "_test_runs", uuid.uuid4().hex[:8])
    os.makedirs(path)
    yield path
    shutil.rmtree(path, ignore_errors=True)


def _play(monkeypatch, record=None, turns=6):
    """A scripted play and every prompt it sent."""
    prompts, script = [], agent_eval.scripted

    def spy(prompt, model, schema=None):
        prompts.append(prompt)
        return script(prompt, model, schema)

    monkeypatch.setitem(c.PROVIDER_CALLS, "script", spy)
    table, orders, status, memory = agent_trial.run(1700, "cartagena_1600", turns, CAST, "script", quiet=True, record=record)
    return {"table": table, "orders": orders, "memory": memory, "world": status["world"], "timeline": status["timeline"],
            "prompts": prompts}, status


def test_recording_a_play_changes_nothing_in_it_and_keeps_every_stream(out, monkeypatch):
    plain, _ = _play(monkeypatch)
    seen, status = _play(monkeypatch, record=out)
    for part in ("prompts", "table", "orders", "memory", "world", "timeline"):
        assert seen[part] == plain[part], "recorded and unrecorded, the play's {} are the same".format(part)
    kept = (seen["table"], seen["orders"], status)
    assert [j["prompt"] for j in run_log.read(out, "journal")] == seen["prompts"], "the journal holds the prompts as sent"
    calls, journal = run_log.read(out, "calls"), run_log.read(out, "journal")
    assert calls and len(calls) == len(journal) == status["report"]["calls"]
    one = calls[0]
    assert one["kind"] == "decide" and one["prompt_chars"] > 1000 and one["started"]
    assert one["brief_chars"][one["names"][0]]["memory"] > 0, "the size of each part of the brief, by house"
    assert journal[0]["prompt"].startswith("=") and journal[0]["answer"], "the prompt and the answer themselves"
    decisions = run_log.read(out, "decisions")
    assert len(decisions) == len(seen["orders"]) and {"turn", "name", "why", "action", "action_result", "plan", "source"} <= set(decisions[0])
    for o in run_log.read(out, "orders"):                 # typed answers only: as written, and what came of them
        assert {"turn", "house", "why", "orders_written", "results", "repaired"} <= set(o)
    turns = run_log.read(out, "turns")
    assert [t["turn"] for t in turns] == [1, 2, 3, 4, 5, 6]
    assert turns[0]["prices"] and len(turns[0]["houses"]) > 10 and "relations" in turns[0] and "messages" in turns[0]
    assert run_log.read(out, "memory"), "a house's plan, creed and lessons when they change"
    index = json.load(open(os.path.join(out, "record.json"), encoding="utf-8"))
    assert index["writes_failed"] == 0 and index["seed"] == 1700 and index["streams"]["turns"] == 6
    # the play's books (c1600/brain/books.py, the agent loop's step L0): every turn, and every order the cast gave
    from c1600.brain import books
    b = books.Books.open_for(os.path.join(out, "books.sqlite"), 1700, "cartagena_1600", 6)
    try:
        assert b.last_turn() == 6 and status["books_failed"] == 0
        typed = run_log.read(out, "orders")
        cast = sorted({o["house"] for o in typed})                 # the houses' own names, as the gates record them
        cast_orders = b.query("SELECT COUNT(*) FROM orders WHERE house IN ({})".format(",".join("?" * len(cast))), cast)[0][0]
        given = sum(len(o["results"]) for o in typed)
        assert len(cast) == len(CAST) and cast_orders == given > 0, "each typed order the cast gave, once"
    finally:
        b.close()


def test_the_rules_play_is_recorded_too(out):
    agent_trial.run(1700, "cartagena_1600", 3, record=out)
    assert len(run_log.read(out, "turns")) == 3 and not run_log.read(out, "calls")


def test_a_record_that_cannot_be_written_does_not_stop_the_play(out):
    log = run_log.RunLog(out)
    log.write("calls", {"bad": object()})                 # written by its name: default=str
    shutil.rmtree(out)
    log.write("calls", {"turn": 1})
    assert log.failed == 1


def test_a_recorder_that_breaks_does_not_stop_the_play(monkeypatch):
    class Broken:
        failed = 0
        def write(self, stream, row):
            raise RuntimeError("no disk")
        def finish(self, extra=None):
            pass

    from c1600.brain import run_log as rl
    monkeypatch.setattr(rl, "RunLog", lambda folder: Broken())
    monkeypatch.setattr(rl, "world_row", lambda *a: {}["missing"])
    plain, _ = _play(monkeypatch, turns=4)
    broken, _ = _play(monkeypatch, record="nowhere", turns=4)
    assert broken["table"] == plain["table"] and broken["orders"] == plain["orders"]


def test_launch_flags_lose_their_folders():
    home = os.path.expanduser("~")
    note = bake_off.no_folders('-m "{}" -ub 4096 --cpu-moe -c 16384'.format(os.path.join(home, "models", "q4.gguf")))
    assert note == '-m "q4.gguf" -ub 4096 --cpu-moe -c 16384' and bake_off.no_folders("-m /srv/models/q4.gguf") == "-m q4.gguf"
    spaced = bake_off.no_folders(r'-m "C:\Users\Some User\my models\q4.gguf" -c 8192')
    assert spaced == '-m "q4.gguf" -c 8192', "a folder with a space in its name goes too"


def test_two_sittings_share_a_folder_only_on_the_same_code():
    plan = {"code_version": "abc", "git": {"commit": "111", "state": "clean"}}
    assert bake_off.code_of(plan) == bake_off.code_of(json.loads(json.dumps(plan)))
    for other in ({"code_version": "abd", "git": plan["git"]}, {"code_version": "abc", "git": {"commit": "222", "state": "clean"}},
                  {"code_version": "abc", "git": {"commit": "111", "state": "0f0f"}}):
        assert bake_off.code_of(other) != bake_off.code_of(plan)


def test_the_git_state_names_new_files_and_is_one_hash():
    g = agent_eval.git_state()
    assert set(g) == {"commit", "changed_files", "new_files", "state"} and len(g["commit"]) == 12
    assert (g["state"] == "clean") == (not g["changed_files"] and not g["new_files"])
    assert not any(os.path.isabs(f) for f in g["changed_files"] + g["new_files"])


def test_no_folder_of_this_machine_is_in_a_record(out):
    agent_trial.run(1700, "cartagena_1600", 4, CAST, "script", quiet=True, record=out)
    home = os.path.expanduser("~")
    for stream in ("calls", "journal", "decisions", "orders", "turns", "memory", "messages"):
        text = json.dumps(run_log.read(out, stream), ensure_ascii=False)
        assert home not in text and home.replace("\\", "/") not in text and os.path.basename(home) not in text, stream


def test_the_code_stamp_is_the_same_on_either_line_ending(out, monkeypatch):
    for name, text in (("a.py", b"x = 1\ny = 2\n"), ("b.py", b"x = 1\r\ny = 2\r\n")):
        with open(os.path.join(out, name), "wb") as f:
            f.write(text)
    monkeypatch.setattr(agent_eval, "ROOT", out)
    monkeypatch.setattr(agent_eval, "VERSIONED", ["a.py"])
    lf = agent_eval.code_version()
    monkeypatch.setattr(agent_eval, "VERSIONED", ["b.py"])
    assert agent_eval.code_version() == lf


def test_the_thinking_summary_is_asked_for_only_when_set(monkeypatch):
    for k in ("CEREBRO_EFFORT", "CEREBRO_THINKING_DISPLAY"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("CEREBRO_THINKING", "adaptive")
    assert c._anthropic_thinking("claude-haiku-5-5") == {"thinking": {"type": "adaptive"}}
    monkeypatch.setenv("CEREBRO_THINKING_DISPLAY", "summarized")
    assert c._anthropic_thinking("claude-haiku-5-5") == {"thinking": {"type": "adaptive", "display": "summarized"}}


def test_the_thinking_text_and_the_servers_speeds_are_kept(monkeypatch):
    answer = {"model": "m", "choices": [{"finish_reason": "stop", "message": {"content": "{}", "reasoning_content": "I weigh it."}}],
              "usage": {"prompt_tokens": 9, "completion_tokens": 4},
              "timings": {"predicted_per_second": 31.5, "prompt_per_second": 1000.0, "predicted_ms": 7.0}}
    monkeypatch.setattr(c, "_http_json", lambda url, head, body=None: answer)
    assert c.call_local("decide", "m") == "{}", "the answer alone goes back into play"
    assert c.LAST_USAGE["thinking"] == "I weigh it."
    assert c.LAST_USAGE["timings"] == {"predicted_per_second": 31.5, "prompt_per_second": 1000.0}
    claude = {"model": "m", "stop_reason": "end_turn", "usage": {"input_tokens": 1, "output_tokens": 2},
              "content": [{"type": "thinking", "thinking": "A summary."}, {"type": "text", "text": "{}"}]}
    monkeypatch.setattr(c, "_http_json", lambda url, head, body=None: claude)
    c._schema_refused.pop("anthropic", None)
    assert c.call_anthropic("decide", "m") == "{}" and c.LAST_USAGE["thinking"] == "A summary."


def test_a_slow_stretch_of_a_local_model_is_found(out):
    play = os.path.join(out, "seed1", "model")
    log = run_log.RunLog(play)
    for i, speed in enumerate([30, 8, 7, 9, 31, 8, 8, 30]):
        log.write("calls", {"started": "t{}".format(i), "timings": {"predicted_per_second": speed}})
    log.write("calls", {"started": "t8", "timings": {}})                 # a failed call carries no speed
    found = bake_off.slow_stretches(out)
    assert [(s["from"], s["to"], s["calls"], s["tokens_per_second"]) for s in found] == [("t1", "t3", 3, 8.0)]
    assert not os.path.isabs(found[0]["play"])
