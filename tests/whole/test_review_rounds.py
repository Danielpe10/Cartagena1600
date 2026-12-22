# -*- coding: utf-8 -*-
"""tools/review_rounds.py: the rounds on a topic are counted from the notes' names, and the third is marked (C15)."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import review_rounds as rr                                                   # noqa: E402


def _note(folder, name, status="GREEN", extra=""):
    with open(os.path.join(str(folder), name), "w", encoding="utf-8") as f:
        f.write("# A note\n**Status:** {} — why.\n{}\n**Looked at:** commit abc.\n".format(status, extra))


def test_a_later_round_is_the_same_topic_however_it_is_named():
    for rest in ("abasto-brake-recheck", "abasto-brake-third-pass", "abasto-brake-r3", "abasto-brake-recheck-2",
                 "abasto-brake-and-recheck", "abasto-brake_r2"):
        assert rr.topic_of(rest) == "abasto-brake", rest
    assert rr.topic_of("render-order") == "render-order"                     # a topic's own letters are left alone
    assert rr.topic_of("recheck") == "recheck"                               # and a name is never emptied


def test_the_round_a_name_states():
    for rest, n in (("x", 1), ("x-recheck", 2), ("x-r2", 2), ("x-second-pass", 2), ("x-third-pass", 3), ("x-r3", 3),
                    ("x-recheck-2", 3), ("x-and-recheck", 2), ("x-r12", 12)):
        assert rr.round_named(rest) == n, rest


def test_rounds_written_on_one_day_come_in_the_order_of_their_rounds(tmp_path):
    _note(tmp_path, "2026-12-10_c16-qa_x.md", "RED")
    _note(tmp_path, "2026-12-10_c16-qa_x-second-pass.md", "AMBER")           # a longer name than the third's
    _note(tmp_path, "2026-12-10_c16-qa_x-third-pass.md", "GREEN")
    _note(tmp_path, "2026-12-10_c16-qa_y.md", "RED")
    _note(tmp_path, "2026-12-10_c16-qa_y-recheck.md", "AMBER")
    _note(tmp_path, "2026-12-10_c16-qa_y-r3.md", "GREEN")
    for row in rr.rounds(str(tmp_path)):
        assert row["statuses"] == ["RED", "AMBER", "GREEN"], row["topic"]


def test_a_recheck_with_no_first_note_is_still_its_round_and_said(tmp_path):
    _note(tmp_path, "2026-12-07_c16-qa_followups-recheck.md", "AMBER")
    _note(tmp_path, "2026-12-07_c16-qa_other-r3.md", "AMBER")
    rows = {r["topic"]: r for r in rr.rounds(str(tmp_path))}
    assert rows["followups"]["rounds"] == 2 and rows["followups"]["missing"] == 1 and not rows["followups"]["flag"]
    assert rows["other"]["rounds"] == 3 and rows["other"]["flag"]
    assert "earlier round not found under this topic" in rr.table([rows["followups"]])


def test_a_status_is_read_however_the_line_is_written(tmp_path):
    for i, line in enumerate(("**Status:** PR #11 **AMBER** — why.", "**Status (re-check, 2026-12-05):** RED. Why.",
                              "**Status:** GREEN", "**Verdict on stage 1:** SHIP WITH FIXES, as a preview only.")):
        with open(os.path.join(str(tmp_path), "2026-12-1{}_c16-qa_t{}.md".format(i, i)), "w", encoding="utf-8") as f:
            f.write("# Note\n" + line + "\n")
    got = sorted((r["topic"], r["statuses"][0]) for r in rr.rounds(str(tmp_path)))
    assert got == [("t0", "AMBER"), ("t1", "RED"), ("t2", "GREEN"), ("t3", "SHIP WITH FIXES")]


def test_the_first_notes_named_by_trade_are_the_same_agents(tmp_path):
    _note(tmp_path, "QA_" + "2026-12-03_steps.md", "RED")
    _note(tmp_path, "2026-12-03_c16-qa_steps-recheck.md", "GREEN")
    row, = rr.rounds(str(tmp_path))
    assert (row["agent"], row["rounds"], row["statuses"]) == ("c16-qa", 2, ["RED", "GREEN"])


def test_rounds_are_counted_per_agent_and_topic_in_the_order_written(tmp_path):
    _note(tmp_path, "2026-12-10_c16-qa_cabildo.md", "RED")
    _note(tmp_path, "2026-12-10_c16-qa_cabildo-recheck.md", "AMBER")
    _note(tmp_path, "2026-12-11_c16-qa_cabildo-r3.md", "GREEN", "**Level:** 3 (asked: 2; raised because c1600/sim/engine.py). **Round:** 3 on this topic. **Took:** about 25 min.")
    _note(tmp_path, "2026-12-10_c16-security_cabildo.md", "GREEN")            # another agent's note is another count
    _note(tmp_path, "2026-12-12_c16-qa_letters.md", "GREEN", "**Level:** 1 (asked: 1). **Round:** 1 on this topic. **Took:** 6 min.")
    _note(tmp_path, "README.md")                                              # not a note
    rows = rr.rounds(str(tmp_path))
    top = rows[0]
    assert (top["agent"], top["topic"], top["rounds"]) == ("c16-qa", "cabildo", 3)
    assert top["statuses"] == ["RED", "AMBER", "GREEN"] and top["flag"]
    assert top["levels"][-1] == "3" and top["minutes"] == 25                  # only the round that states its time is summed
    rest = {(r["agent"], r["topic"]): r for r in rows[1:]}
    assert rest[("c16-security", "cabildo")]["rounds"] == 1 and not rest[("c16-security", "cabildo")]["flag"]
    assert rest[("c16-qa", "letters")]["levels"] == ["1"] and rest[("c16-qa", "letters")]["minutes"] == 6
    assert len(rows) == 3


def test_a_note_that_states_nothing_is_shown_unknown_not_guessed(tmp_path):
    with open(os.path.join(str(tmp_path), "2026-12-10_c16-qa_x.md"), "w", encoding="utf-8") as f:
        f.write("# No header\n")
    row = rr.rounds(str(tmp_path))[0]
    assert row["statuses"] == ["?"] and row["levels"] == ["?"] and row["minutes"] is None


def test_the_table_marks_the_third_round_and_main_filters(tmp_path, capsys):
    for i, name in enumerate(("2026-12-10_c16-qa_a.md", "2026-12-10_c16-qa_a-r2.md", "2026-12-11_c16-qa_a-r3.md", "2026-12-11_c16-qa_b.md")):
        _note(tmp_path, name)
    assert rr.main(["--folder", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "round 3: the approach is in question" in out and "| b |" not in out
    assert "4 notes read; 1 topic(s) shown, 1 at round 3 or later." in out and "The count is a floor" in out
    assert "Not notes by name" not in out
    os.mkdir(os.path.join(str(tmp_path), "2026-12-04"))
    for odd in ("README.md", os.path.join("2026-12-04", "goods.md")):
        with open(os.path.join(str(tmp_path), odd), "w", encoding="utf-8") as f:
            f.write("x")
    assert rr.not_notes(str(tmp_path)) == ["2026-12-04/goods.md", "README.md"]
    rr.main(["--folder", str(tmp_path)])
    assert "Not notes by name, so not counted: 2026-12-04/goods.md, README.md." in capsys.readouterr().out
    rr.main(["--folder", str(tmp_path), "--all"])
    assert "| b |" in capsys.readouterr().out


def test_every_note_in_the_repository_is_read_and_what_is_not_a_note_is_known():
    """A note with a name the counter cannot read would be left out of the count without a word."""
    left = rr.not_notes(rr.NOTES)
    known = {"README.md"}                                                    # at the top of docs/archive/reviews/, if there is one
    assert all(n in known or n.startswith("2026-12-04/") for n in left), left   # the 2026-12-04 folder holds papers, not notes
