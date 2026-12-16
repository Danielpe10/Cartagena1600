# -*- coding: utf-8 -*-
"""tools/review_rounds.py: the rounds on a topic are counted from the notes' names, and the third is marked (C15)."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
    assert "4 notes read; 1 topic(s) shown, 1 at round 3 or later." in out
    rr.main(["--folder", str(tmp_path), "--all"])
    assert "| b |" in capsys.readouterr().out


def test_the_repository_notes_are_all_read():
    """Every note in docs/reviews/ has a name the counter understands, so none is left out of the count."""
    names = [n for n in os.listdir(rr.NOTES) if n.endswith(".md") and n != "README.md"]
    unread = [n for n in names if rr.read_note(rr.NOTES, n) is None]
    assert not unread, unread
