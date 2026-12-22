# c16-qa — branch `abasto-brake`: third pass on the bread brake — 2026-12-14
**Status:** RED — a cast baker on the council still keeps bread capped at 48.99 for 38 turns of 40, against the council's 18.20. He does it by filing his cap while the council's motion is open. Both are carried in the same count and enacted in order of number, and his motion, filed later, is enacted last. He needs no Honra and no ally.
**Looked at:** commit 1146b68 on `abasto-brake` (8 commits over `origin/main` e978236). Working tree clean apart from this note; my scratch folder is deleted.

## Bottom line
The fix closes the route of my second note. A sham cap filed on its own (49, 48.99, 18.21, 27.99) is now refused or replaced by the council's 18.20 within two to four turns. Findings 2 to 9 are fixed, apart from half of 5.

One thing before the PR. The council's cap and a cast cap can be carried together, and whichever was enacted last wins. A councillor with no stake also agrees to keep any cap in force, the baker's own included, though `cabildo_step` counts such a cap as none (new finding 1).

Smaller items: a councillor still agrees by the mover's name to a cap that `_abasto` refuses, so two documents now overstate the rule (finding 2); three of the new conditions have no test (finding 3); and one stale line in the journal (finding 4).

## What I ran
Interpreter: Python 3.12 in the Docker image the caller named. Old code: `origin/main` (e978236) and the previous head (ef405a0), exported with `git archive` into my scratch folder.
- Gate: `tools/build_ontology.py --check` up to date; `tools/golden.py` "golden run unchanged" (under `PYTHONHASHSEED=123`).
- `tests/test_cabildo.py` and `tests/test_agent_behaviour.py` with the node ids in reverse order, `PYTHONHASHSEED=123`: 38 passed in 52 s.
- I did not rerun the full suite. The author reports 589 passed, 1 skipped, and the reverse run, the golden run and the rule runs below gave me no reason to doubt it.
- Mutants, each loaded in memory as a `-p` plugin, run against the three new or changed tests:
  - `test_cabildo.py::test_the_council_moves_a_cap_on_dear_bread_and_renews_it_while_it_binds`
  - `test_cabildo.py::test_a_cap_carried_again_at_the_same_price_asks_the_governor_for_no_decision`
  - `test_agent_behaviour.py::test_a_price_on_the_plazas_bound_is_refused_by_name_and_the_memory_says_so`
  - 15 mutants in all. 9 caught, 4 survive (finding 3), 1 my own error (a double swap that did not apply).
- Rule city, `cartagena_1600`, 100 turns, seeds 1700 and 42, with the 1586 start off and on: 12 runs, head against ef405a0 and against main. For each run I took the hash of the whole turn log, the TASA motions moved and carried by good, the turns each good was capped, the houses failed and the largest unexplained flow.
- Probes in the world of `test_cabildo.py` (seed 1700 after 3 turns). The seats were the baker, cast, plus six rule houses that neither make nor use bread. Elections were switched off in the probe, and the price was set in `e.log[-4:]`. Covered:
  - TASA bread at 49, 48.99, 18.20, 18.21 and 27.99.
  - Bread quoted at 1.4 times its usual price and at 49.
  - The baker's motion filed before the council's step, and after it (the live path: `wire` applies a cast order when the answer arrives, between turns).
  - The baker refiling his cap each time his motion closes.
  - The baker's Honra set by monkeypatch.
  - Casa Aguirre, cast and seated, filing `NOMINATE` each turn.
  - Two TASA motions on bread open at once, through `snapshot`, `politics_news` and `lines_for`.

## The second note's findings (docs/archive/reviews/2026-12/2026-12-14_c16-qa_abasto-brake-recheck.md)
1. **Changed: the route probed is closed, another is open (run).** The same probes as before, with the baker's motion filed on its own:
   - **49:** refused by every neutral at 1.4 times the usual price, then replaced by 18.20 once bread is quoted at 49 (in force from turn 24).
   - **48.99:** the same.
   - **48.99 with bread already at 49:** carried, then replaced by 18.20 two turns later.
   - **18.20:** treated as the council's own and renewed.
   - **18.21:** in force two to three turns, then replaced by 18.20.
   - **27.99:** replaced by 18.20.

   No probe kept the sham past four turns. The new route is new finding 1.
2. **Fixed (run).** Casa Aguirre, cast and seated, files `NOMINATE` each turn (16 filed). Bread is capped at 18.20 from the third turn. The mutant that restores `if not book.open_motions()` fails the test.
3. **Stated, not changed, as the caller said (read).** The comment (`cerebro_cartagena.py:834-835`), `ECONOMY_JOURNAL.md:346` and `POLITICS_DESIGN.md:213` now say that a model Governor can veto a renewal only if something else has him deciding that turn. This is still in Asks for Daniel.
4. **Fixed (run plus read).** `tried` skips a motion with status "lapsed" (`agent_actions.py:3535`). The mutant that counts a lapsed motion fails the test. I did not rerun the election probe.
5. **Half fixed (run).**
   - The renewal's judgment over the term is tested: the mutant that has `gouged` read the last quote fails.
   - The same mutant in `_abasto` (`:3402`, "binds" by the last quote) still passes every test. See finding 3.
6. **Fixed (read).** `ECONOMY_JOURNAL.md:381` now says the golden run is not the 1586 start, and that there seed 1700 moves (workers 327 to 344) and seed 42 does not. That agrees with my second note, and `tools/golden.py` holds.
7. **Fixed (run).** `test_agent_behaviour.py:246-249` compares `Market._clamp_price` with `price_bounds` for every good. The mutant that drops cloth from `Market._PRICE_CEIL_MULT` fails it.
8. **Fixed (read).** "quoted" in the `_peak_price` docstring, `ECONOMY_JOURNAL.md:343` and `POLITICS_DESIGN.md:213`.
9. **Fixed (read).** The comment at `cabildo.py:52` is gone, and `CABILDO_ABASTO_AT` is described at `:53`. The block's comment names the right constant and no longer says "seldom".

## New findings (most serious first)
1. **RED, run. A cast baker who files his cap while the council's is open keeps bread at 48.99.**
   - **Cause.** Three places in `agent_actions.py`:
     - `:3433-3437`: every carried motion is enacted in order of number, and `_enact` sets the tasa outright (`:3285-3286`). The last one enacted wins.
     - `:3403`: with no tasa held, a neutral agrees to 48.99 when bread is quoted at 49.
     - `:3402`: with a tasa held, a neutral agrees to keep any cap no higher than it, and that includes the baker's 48.99. `cabildo_step` (`:3524-3527`) counts that cap as none and moves 18.20 against it.
   - **The sequence.**
     - Turn 20: the council moves 18.20 (#1). The baker, cast, files 48.99 (#2) before the next step; a cast order lands between turns.
     - Turn 21: both are voted while no tasa is held, and both are carried in the same count.
     - Turn 22: #1 is enacted, then #2, so the tasa is 48.99.
     - The baker refiles 48.99 whenever his motion closes, and neutrals keep it (cap no higher than the one held).
     - Every term the council moves 18.20 again, and again his motion is carried beside it and enacted after it.
   - **Measured.** 40 turns, bread quoted at 49: the tasa was 48.99 for 38 turns and 18.20 for none. The baker's Honra was 0, and so was his record with every neutral. With 49.00 instead and no Honra, the council's 18.20 holds for 38 turns. With 49.00 and Honra 0.5, the tasa is 49.00 for 38 turns (finding 2).
   - **Reproduce.** World of `test_cabildo.py`, seats `[baker] + six neutrals`, `aa.PERSISTENT_HOUSES = {baker}`, elections off, `e.log[-4:]` bread = 49. Then for t in 20..59:
     ```
     aa.cabildo_step(e, t)
     if the baker has no open motion: aa.apply(e, baker, "TASA bread 48.99", t)
     ```
   - **What it breaks.** This is the case ruling A27 asks the brake for, and the claim "a tasa in force above it counts as none". The run changes without an error. The Governor is woken for the carried motions, so a model Governor could veto #2; a rule Governor vetoes only for a house that courted him.
   - **Direction.** Make `_abasto` agree with `own`: no aye to set or keep a cap above the council's brake while the good is past the trigger. Or, when two caps on one good are carried, enact the lower.
2. **AMBER, run plus read. A neutral still agrees, by the mover's name, to a cap that `_abasto` refuses. Two documents now say "only".**
   - When `_abasto` says no, `_rule_aye` (`:3552`) falls through to `_score + _honra > 0` (`:3577`).
   - Probe: the baker with Honra 0.5 (set by monkeypatch) moves TASA bread 49. Bread is quoted at 1.4 times its usual price, so the cap is at the ceiling and above the quote. Every neutral votes aye. The cap is carried and is in force for three turns before the brake replaces it.
   - Combined with finding 1, the same baker holds 49.00 for 38 turns of 40.
   - These say a councillor with no stake agrees "only" to a cap under the plaza's price and no higher than the one in force: `ECONOMY_JOURNAL.md:344` and `POLITICS_DESIGN.md:213`. The test at `test_cabildo.py:592` holds only because the mover's Honra and record are 0 there.
   - This route is older than this commit; the "only" in the documents is new.
   - Direction: let the abasto's no be final for a councillor with no stake, or say in the documents that his name can carry it.
3. **AMBER, run. Three of the new conditions, and one old one, have no test.** Each of these mutants passes all three tests:
   - `_abasto` without `cap < price` (`:3403`, the rule that refuses the 48.99 sham when it is filed on its own).
   - `_abasto` without `dear or` in the held branch (`:3402`).
   - `_abasto` judging "binds" by the last quote (`:3402`), the second half of the second note's finding 5.
   - `gouged` renewing its own cap without `ending(g)` (`:3526`).

   Direction: a case for each in the bread test.
4. **AMBER (small), read. The journal's first bullet is stale.** `ECONOMY_JOURNAL.md:342` says the council moves the cap when "no motion is open". The code (`agent_actions.py:3511`) waits only for a rule house's open motion, and the journal's own fourth bullet (`:345`) says so.

## Acknowledged
K4 (the cast and the order table are module state; every probe reset them). K5 (the golden run does not reach the 1586 start; I ran it by hand).

## Checked and sound
- **Rule city unchanged by the fix.** In all four runs (seeds 1700 and 42, the 1586 start off and on, 100 turns) the whole turn-log hash on the head equals ef405a0's.
- **Against main.**
  - Two of the four runs are byte-identical to main: seed 1700 with the 1586 start, and seed 42 without it.
  - Seed 1700 without the 1586 start, head against main:
    - Carried tasas: cured meat 3, bread 1, fresh fish 4, grain 3, against cured meat 3, fresh fish 4, grain 2.
    - Turns capped: bread 8, fresh fish 32, grain 19, against bread 0, fresh fish 24, grain 16.
  - Seed 42 with the 1586 start, head against main:
    - Bread is carried 6 times and capped 45 turns.
    - Cured meat: 4 motions carried and 32 turns capped, against 6 and 46.
    - Flour: one motion carried, capped 8 turns, against none.
    - Houses failed: 0 against 1.
  - Both of those runs diverge once bread is capped; neither moved a rule house's input tasa before that point. The new `cap < price` rule changes no run where bread is not capped (the hashes equal main's).
- **Money:** the largest unexplained flow was 0.0 in all 12 runs.
- **Two open motions at once:**
  - `tally` carries both, and `snapshot` lists both.
  - Each councillor's Cabildo tab shows both.
  - `politics_news` wakes the Governor with one line, "a motion awaits", for two.
  - Nothing raised.

## Not checked
- The full suite (the caller asked me not to rerun it unless something made me doubt it). Seeds 7 and 123, and the `default` roster.
- Whether a cast house's Honra can reach 5 points (0.5 of leaning) in a live run. I set it by monkeypatch.
- A live or paid run (not allowed). Whether a model baker would find the race of finding 1. It needs only that he refile his cap; he sees the council's open motion in his tab.

## Asks
- The two asks of the second note are still open: whether a renewal should wait for a model Governor's decision, and whether "binds" should read trades or the quote.
- When a councillor with no stake has said no on the abasto, should the mover's name still carry his aye? The options: no; or yes, and say so in the documents.

## Next
- Next: Bruno - bread under a tasa: the trade price against `market["bread"]` (still open from the second note).
- Next: Walter - trace `DUMP` from `_execute` to the ask (still open from the first note).

## State I left
- `_crew_scratch/tomas/` is deleted. It held the exports of main and ef405a0, the probe scripts, the mutant plugin and the run output. My containers are stopped.
- Seen and left: a container I did not start (`infallible_swartz`, running the golden run and the suite on another worktree). In this worktree, from before my session: `.pytest_cache/`, `.ruff_cache/`, `studio/maps/cartagena_real.grid.json` and `logs/` (all git-ignored).
- My probes sent their decisions to `os.devnull`. The test runs may have appended to `logs/` (git-ignored).
- This note is uncommitted, as asked.

## About my brief
- The caller's probe list was right. The race in finding 1 comes from the live path's timing (a cast order lands between steps), which a probe that files and then steps does not reach. A brief for Cabildo work could say: file a cast motion after the step as well as before.
