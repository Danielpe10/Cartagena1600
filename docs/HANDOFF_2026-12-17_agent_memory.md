# Handoff: agent memory for long runs, memorable events, the guild's book

**Status:** dated record, 2026-12-17. Written at the end of the session that built these. Where it and `AGENT_LITERATURE_REVIEW.md` differ, the review is the later word once it is edited again.

**Read first:** `AGENT_LITERATURE_REVIEW.md` §2.4, §2.5, §6 and §7 (the plan and Daniel's rulings), then `DECISIONS.md` rows A29, C14 and C15.

## 1. What this line of work is

The later items of the review of two books on agents (Daniel, 2026-12-16: "we need to move on this"). The order is the review's §6.

| Step | What | State |
|---|---|---|
| 1 | Frozen situations (`tools/agent_cases.py`, six cases) | Merged (PR #78) |
| 2 | §2.5 items 1, 3, 4: who is in play comes first in "Who you deal with"; old turns fold into longer spans; the recall test | Built. PR #92, draft, branch `memory-long-run` |
| 3 | §2.5 item 2 and §2.4: memorable events written by the engine; the guild's book | Built. Branch `memorable-events`, stacked on `memory-long-run`; no pull request; **one test fails (§3)** |
| 3, rest | A house's ruin as a memorable event; the Cabildo's and the family's books; the house card in two parts (A29) | Not built |
| 4 | §2.2 the city's lesson book, with M3 and M6 | Not built |
| 5 | The judge, and the cooperation measures on the score sheet | Not built |

Also done in the session and merged: the parallel test script and review by risk (PR #80), ruling A29 in `DECISIONS.md` (PR #84), and the first count of the six cases with a model (review §2.1: xAI, 10 asks a case, 13 of 60 answers broke no rule, 0.24 USD). That count was taken before steps 2 and 3; no "after" count has been run, and none was asked for.

## 2. The two branches

**`memory-long-run` (PR #92, draft).** Head `162845c`, with `main` merged in.
- `relations.in_play`, `in_the_public_eye`, `lines_for(first=, public=)`; `config.BRIEFING_DEALINGS_PUBLIC`; `HouseMemory._spans`; `tests/test_memory_long_run.py`.
- GitHub's check passes on the merged code.
- Reviewed twice by `c16-qa` at level 3: `docs/reviews/2026-12-16_c16-qa_memory-long-run.md` and `-r2.md`. Round 2 was RED on the briefing budget after the merge with `main`; the last commit answers it (an offers line spells out only the side that made offers) and **has not been seen by QA**.

**`memorable-events`.** Head is the commit that adds this file; the work is `b889ed9`.
- `relations.MEMORABLE` and a pair's `marks` (who, what, subject, first and last turn, count; one per doer, deed and subject; never dropped). `relations.deeds_at`, `_guild_goods_up`.
- The gravest harm closes the pair's line as "Of note (...)" in place of "Last (...)".
- `HouseMemory.remember` and `deeds`: one deed kept per ten turns; a span's line under "Earlier" ends with the gravest of its turns.
- `GremioBook.book_of`, `turn_log["gremios"]["books"]`; `gremio_lines` shows the book to members only, and others still see "Breaches so far".
- `tests/test_memorable_events.py` (14 tests). The worst-case filler in `tests/test_sim.py` (`_fill_every_list`) now fills the marks and the books.
- The golden file is updated: only the sizes of the relations and gremios logs moved, no headline figure.
- Not reviewed by `c16-qa`. It touches `c1600/systems`, so it is level 3.

## 3. What fails, and why it is not fixed

`tests/test_sim.py::test_the_briefing_with_every_list_full_stays_inside_its_budget` fails on `memorable-events`, both variants: the worst-case briefing is about 9,009 and 9,060 tokens against `BRIEFING_TOKEN_BUDGET = 9000` (`c1600/brain/cerebro_cartagena.py`). `main` alone measures 8,995, so nothing new fits. The new lines were already shortened once (from 9,032 and 9,083). The constant's own comment says the next tab must take its room from another, so raising it is Daniel's decision and was not made.

Everything else on the branch passed when last run: the full suite gave 714 passed and 4 failed; two of the four were then fixed (the golden file, `test_no_saved_field_is_lost`) and their files pass; the other two are the budget test. The whole suite was not run again after those fixes. Ruff and the ontology check are clean.

## 4. Decisions waiting for Daniel

1. **The budget.** Raise it to about 9,100, or name a tab to cut. Until then `memorable-events` cannot pass the check.
2. **PR #92.** A third QA round, or ready as it stands. Under C15 a third round on a topic is Daniel's to call.
3. **Candidates in "Who you deal with"** (Tomas's question, round 1). Today: one line, for the candidate the house last dealt with. The alternatives: candidates first for every house during the canvass, or only for houses that vote or stand.

## 5. Next steps, in order

1. Get the three answers above.
2. `memorable-events`: apply the budget answer, run `python tools/test_fast.py --all`, open a draft pull request on top of PR #92, have `c16-qa` review it at level 3.
3. Merge PR #92 first, then the stacked branch (update it with `main` after #92 lands).
4. Then the rest of step 3 (ruin, the Cabildo's and the family's books, the house card), step 4 and step 5.

## 6. Traps

- **Tests need Python 3.12.** Use `python tools/test_fast.py` (it runs in the `cartagena-game:latest` Docker image; `--all` adds the slow tests, about 10 to 15 minutes). For one file inside Git Bash: `MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W):/src:ro" -w /src cartagena-game:latest python -m pytest <file> -q -p no:cacheprovider`. With a read-only mount, ruff needs `--no-cache`.
- **A new constant in `config.py`** makes `test_ontology_is_current_and_consistent` fail until `python tools/build_ontology.py` is run and `studio/ontology.json` committed.
- **A new key in the turn log** moves the golden run's sizes: `python tools/golden.py --update "why"`, and check first that no headline figure moved.
- **A new saved field of `HouseMemory`** must be filled in `tests/test_memory_persistence.py::test_no_saved_field_is_lost`.
- **Any new line in a briefing** must be filled to its worst case in `_fill_every_list`, or the budget test is a sample and not a bound.
- The seat desk's own dealings list (`tools/seat_desk.py`, `seat_play.py`) still goes by recency.
- A leaving by bankruptcy is filed as "left the guild" in the marks and the guild's book; a ruin has no mark of its own yet.
