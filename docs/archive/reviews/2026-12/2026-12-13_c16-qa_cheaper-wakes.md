# c16-qa — branch `cheaper-wakes` (ruling A27, votes and gifts without a model call) — 2026-12-13
**Status:** AMBER — the claims hold where I tried them (fewer calls, every cast vote still counted), but a standing vote silently turns off the 8-turn check-in, one election case is now missed, the new test does not cover the wiring in `_process`, and two documents are stale.
**Looked at:** commit 971cec4 on `cheaper-wakes` (one commit over `origin/main` d768dd9); working tree clean apart from this note and my scratch folder.

## Bottom line
The eve is computed on the right turn, and a vote cast on the eve's log is counted at the election. Over 60 turns (seed 1700) the calls fell from 128 to 96, the calls asked by an election or a gift alone fell from 32 to 0, and all 14 elections counted all three cast houses on both trees. Fix before merging: a standing vote is written to memory as the house's last order, so it resets the check-in clock (finding 1); also check the early-candidate case (2), add one test through `_process` (3) and correct `POLITICS_DESIGN.md` and `TOKEN_ECONOMY.md` (4).

## What I ran
Interpreter: the one the caller named, Python 3.9, `PYTHONUTF8=1`. Scenario `cartagena_1600` throughout. The caller was running the full suite at the same time, so I did not run it.
- `tools/build_ontology.py --check`: up to date.
- `tests/test_cabildo.py`: 20 passed (14 s). `test_cabildo.py` + `test_options_and_wake.py` in reverse order (node ids passed reversed): 30 passed (49 s). The new test with `PYTHONHASHSEED=123`: passed. With `CEREBRO_ACTIONS=0`: fails (see 3).
- `tools/golden.py` on the branch and on an export of `origin/main` (`git archive`): the same nine drifts on both, byte for byte. The change does not touch the golden run (it does not use the brain).
- Defect plugins (`-p`, patches applied in memory) against the new test: gift no longer rides → fails; no standing vote → fails; eve one turn late → fails; **`_process` given main's wake line back → passes** (and all 30 of the two files pass).
- An end-to-end script, run on both trees: brain wired with `agent_actions.wire`, a scripted provider (votes for the first candidate when an election is open and it has not voted, otherwise HOLD), cast Casa Aguirre, Compañía de Algodón, Taller Moreau and El Gobernador, `background=False`:

| run | calls | election/gift only | standing votes | cast votes counted |
|---|---|---|---|---|
| seed 1700, 22 turns, main / branch | 45 / 35 | 10 / 0 | 0 / 8 | 15 of 15 / 15 of 15 |
| seed 42, 22 turns, main / branch | 44 / 39 | 5 / 0 | 0 / 5 | 15 of 15 / 15 of 15 |
| seed 1700, 60 turns, main / branch | 128 / 96 | 32 / 0 | 0 / 23 | 42 of 42 / 42 of 42 |

- The same script with `background=True`, a provider that sleeps 0.5 to 1.0 s and a step every 2 to 3 s (the page-driven stream). The timings are not fixed, so the results vary from run to run (see 6).
- Direct calls to `_news_that_wakes` for the early-candidate case and for a Governor succession.

## Findings
1. **AMBER, run. A standing vote resets the check-in clock, so a resting house that keeps its vote is never checked in.** `cerebro_cartagena.py:1910` writes the standing vote with `m.record_order`. `HouseMemory.wake_reasons` (`house_memory.py:211-215`) counts "N turns since your last order" from `orders[-1]`. Elections come every 4 turns (`CABILDO_TERM`) and the check-in every 8 (`CEREBRO_DECIDE_EVERY`), so for such a house the check-in can never fire. Run: 60 turns, seed 1700, the table above. On the branch no house was ever woken by the check-in, and the longest gaps between calls were 12 turns (Taller Moreau) and 14 turns (Compañía de Algodón). On main the longest gap was 4. The vote also becomes the baseline for "your cheapest rival moved … since your last order" (`house_memory.py:233`) and the order that `close_last_order` scores. Read, not run: those two effects. This changes how the cast is asked, with no error, and breaks the cadence that `TOKEN_ECONOMY.md` sets (a check-in 8 turns after the last order). Direction: keep the standing vote out of what `wake_reasons` and `close_last_order` read as the last order (a mark on the entry, or a separate record).
2. **AMBER, run. A house told when one early candidate stands is not told when the field declares, and then does not vote at all.** `cerebro_cartagena.py:1879-1885`: `told` is keyed by the election's turn alone. Reproduction: cast A and B, seed 1700. B gives `STAND` after the log of turn 1. A is woken at log 2 for another reason and is told that the candidates are [B]. At log 3 six rule houses declare, and `_news_that_wakes` returns `[]`. At log 4 (the eve) it returns `[]` again, because A has been told. There is no standing vote, since this is the first election. The election at turn 5 has A not among the voters. On main, the "stood" events at log 3 would have asked A with the full field. Only a cast house that stands early makes this happen. It breaks claim 2 of the change: "a house never told … is asked on the eve". Direction: tell the house again when the canvass opens or the field grows (for example, key `told` by the election and the number of candidates).
3. **AMBER, run. The new test does not cover the real path.** `tests/test_cabildo.py:422` calls `_news_that_wakes` directly, with its own `HouseMemory`. With `Cerebro._process` patched back to main's line (`why + _gremio_news`), the new test and both wake files still pass (30 passed). It also clears the private `_election_told` and does not run the election, so it does not show that the vote is counted. It fails when the environment has `CEREBRO_ACTIONS=0`. Direction: add one check through `submit()` with a scripted provider over two elections that counts the calls and reads the `elected` event's voters. The end-to-end script above does this in about 30 s.
4. **AMBER, read. Two documents still describe the old wake.** `docs/core/POLITICS_DESIGN.md:209`: "A cast house is asked once, on the turn the names come out … The wake on the eve is gone". `docs/agents/TOKEN_ECONOMY.md:100`: "asked once, on the turn the names come out". Now the line rides with the house's next decision, and a house with no standing vote is woken on the eve. The A27 row in `DECISIONS.md` is right. Direction: correct the two lines.
5. **AMBER (small), run. A gift to the Governor that has not been told yet is told to his successor.** `_news_kept` is keyed by `GOVERNOR` (`cerebro_cartagena.py:1887-1891`), and nothing clears it on a residencia `removed` event (`cerebro_cartagena.py:2390`). Reproduction: a gift on turn 9 with no decision, so it is kept. At turn 12 the news is "you have just arrived: your predecessor was removed…". `_news_that_wakes` returns that line plus "you have received a gift". The new man's tab shows the gifts of the last 12 turns, so the line is not false, but he did not receive the gift. Direction: drop `_news_kept[GOVERNOR]` where the creed and plan are cleared.
6. **AMBER (CANNOT TELL how large), read plus a rough run. The eve leaves no slack for a brain that trails the world.** On main a house was asked at E-2, so its answer had a turn to land. Now a house with no standing vote is asked on the log of E-1, and its VOTE must be applied before `/api/spectate/step` runs turn E. That step does not wait for the brain (`spectate.py:970-983`). `full_run_drive.py` does wait (QUIET and STALL), so an unattended run is safe. In the background runs with forced latency both trees lost votes. In the hardest setting the branch counted no cast vote in five elections and main counted three. The setting is not deterministic, so this is a pointer, not a measurement. A first election that is missed also leaves no vote to stand at the later ones.
7. **Minor, run.** A standing vote leaves no thought and no journal entry. It appears in the decisions record (`dec_*.jsonl`) at turn E-1, with the same text and message as a VOTE the model gave, so the record cannot tell the two apart. Only the house's memory says "mantenido". This is not a breach of an invariant. Direction: a marker in the decision's message if that matters for audits.

## Acknowledged
None met.

## Checked and sound
- Question 1, the eve. `CabildoBook.snapshot(t)` gives `next_election(t+1)`. Rule houses stand during turn E-2's `cabildo_step`, so the names are in log E-2, which is not the eve. Log E-1 has `eve` true, with the candidates there and the ballots not yet cleared. Orders from that log are applied before turn E. `cabildo_step` at E counts them, and `elect` clears the ballots only afterwards. Confirmed by 23 standing votes all counted (60-turn run).
- Question 2. A list holding only the house itself gives `None`, as main did (main needed a "stood" event by another house). A cast candidate whose last vote went to itself gets no standing vote, because it is left out of `candidates`, so it is asked on the eve. That costs a call but loses nothing. A house cannot be woken at E-2 before the names are out, because they are out in that same log. Exception: finding 2.
- Question 3. `on_orders(name, [{"verb":"VOTE","house":X}], turn)` passes `order_from_json` and the Cabildo gate, uses `sim.turn`, and writes the decisions record. It runs on the brain thread before any model call of that turn, as `_take`'s orders already do. Nothing new is shared between threads.
- Question 4. The memory file saves `orders`, the standing vote included. A fresh Cerebro after a load loses `_election_told` (a house may be told once more, which does no harm) and `_news_kept` (a gift line not told, while the tab shows gifts for 12 turns and the Governor's check-in is 8). Nothing that matters is lost.
- Question 5. A Governor with no orders yet is woken by "no order yet". The gift is not added, the same as on main. `election_notice` gives the Governor `None`. Exception: finding 5.
- Question 6. Nothing but `_news_that_wakes` reads `_gremio_news`. The prompt uses `_why`. A standing vote counts as `cast_turns_rested`, not `woken_by_event`. The test at `test_options_and_wake.py:150` still passes.
- Money, randomness, verbs and the golden run: no ledger change, no new random draw, no new verb, golden unchanged. The figures in the documents: 90 = 73 + 17 (`RUN_REVIEW_2026-12-08.md` §3.4); 6.30 USD; `full_run.ps1` and `tools/README.md` agree on 10 USD, and no "12 USD" is left in `docs/` or `tools/`.

## Not checked
- A live run, or any paid provider (not allowed).
- The full suite (the caller was running it).
- The Governor's gift wake end to end: no gift reached him in my scripted runs. It was checked by direct calls only.

## Asks
- A house that was told of the election and gave no VOTE loses the standing vote that a resting house keeps. Is that intended (it chose to abstain), or should its last vote stand on the eve as well?

## Next
Next: Walter - trace a standing vote from `_standing_vote` to the `elected` event's voters, and see whether the spectator feed or `summary.md` should show it.

## State I left
`_crew_scratch/tomas/` (the export of `origin/main`, the scripts, the plugins and the run output) is deleted. My runs wrote their journal and decisions files only inside that folder. `logs/_test_decisions.jsonl`, `logs/_test_runs/` and `logs/decisions.jsonl` were written during my session. The test runs (mine, or the caller's suite running beside them) may have written them; I cannot tell which. They are git-ignored, and I left them. Other files seen: none unexpected. This note is uncommitted, as asked.

## About my brief
The guide asks for a full-suite run. Here the caller was running it already and asked me not to run it at the same time, so I ran the changed test files alone and in reverse order.
