# c16-qa — branch `abasto-brake`: re-check of the cheaper wakes, and first review of the staple cap and the price bounds — 2026-12-13
**Status:** RED — job 1 (re-check) is AMBER, with one small residual. Job 2 is RED: the full suite that CI runs fails on the branch (`test_rescate.py::test_no_house_fails_because_of_the_ransom[1700]`, since 06c9b4b). Also, the new "held" clause in `_abasto` makes the neutral rule councillors vote to lift a binding staple cap to the ceiling.
**Looked at:** commit 2a79bd7 on `abasto-brake` (6 commits over `origin/main` d768dd9); working tree clean apart from this note and my scratch folder.

## Bottom line
Job 1: findings 1, 2, 3, 5 and 7 are fixed, and 4 is fixed. Finding 6 is narrowed but still open for one case: a house whose last candidate does not stand again is still asked on the eve, with no turn to spare. The new end-to-end test is honest. Job 2 needs three things before the PR:
1. Make the ransom test pass again: find out why La Casa Flamenca now fails at turn 39 with the ransom.
2. Make `_abasto` agree only to a cap that is a brake: no higher than the held cap or the plaza's quote.
3. Count only rule houses' motions in the abasto's `tried`.

The cost findings come next. A refused cut at the floor buys a call on the next turn, and each abasto motion buys a call from a model Governor. Both work against item 2 of A27.

## What I ran
Interpreters: Python 3.12 in the Docker image the caller named (the gate, the golden run, rule-city runs, mutants). Python 3.9 from the venv the caller named for the scripted brain runs. Each comparison used one interpreter for both trees. Old trees were exported with `git archive` (`origin/main`, 971cec4, ef29d26, 06c9b4b, 4dab538) into my scratch folder. Scenario `cartagena_1600` unless I say `default`.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged (3.12).
- Full suite on 3.12, as CI runs it (`pytest tests -q`, slow tests included): **1 failed, 587 passed, 1 skipped** in 21 min 40 s. The failure is the ransom test: it passes on `origin/main` and on ef29d26, and fails on 06c9b4b, 4dab538 and the head.
- `test_cabildo.py`, `test_agent_behaviour.py`, `test_laurels_and_wants.py` in reverse order (node ids reversed), `PYTHONHASHSEED=123`: 44 passed.
- Mutants, loaded as a `-p` plugin against `test_cabildo.py` (each one patched in memory):
  - main's wake line in `_process`: 2 tests fail.
  - `_own_last` back to `orders[-1]`: 1 fails.
  - finding 2's early "told": 1 fails.
  - `_abasto` ignoring the held cap: the bread test fails.
  - `CABILDO_ABASTO_GOODS` empty: the bread test fails.
- The new end-to-end test, run without its own `wake_reasons` patch: it fails only at `votes_standing == 1`. The vote is still counted and the house is still asked at most once.
- Scripted brain, 60 turns. Cast: Casa Aguirre, Compañía de Algodón, Taller Moreau and El Gobernador. The model votes for the first candidate when an election is open and the house has not voted, and otherwise holds. Results are in the job 1 table.
- Rule city, 100 turns, `origin/main` against the head, 3.12: seeds 1700 and 42, and `default` with seed 1700. I recorded the tasas, the motions by kind, the hands, unexplained money and the makers of the staples.
- Probes:
  - Grain trades under a cap.
  - A cast councillor moving a lift or a sham motion.
  - The price gate on the typed, preview, tiny and DUMP paths.
  - A house that sells three goods.
  - Refused cuts against calls.
  - Governor calls.
  - The briefing budget, with the bound line forced.
  - The caller's baker trial, on 3.12: confirmed. Bread stays between 15.4 and 18 from turn 11, and the cap is renewed every time.

## Job 1: the earlier findings (docs/archive/reviews/2026-12/2026-12-13_c16-qa_cheaper-wakes.md)

| run (60 turns) | calls | election-only calls | standing votes | check-in wakes | cast votes counted | longest gap between calls (houses) |
|---|---|---|---|---|---|---|
| seed 1700: main / 971cec4 / head | 104 / 73 / 87 | 32 / 0 / 0 | 0 / 24 / 20 | 0 / 0 / 4 | 42 of 42 on each | 4 / 12-14 / 8 |
| seed 42: main / 971cec4 / head | 108 / 85 / 95 | 23 / 0 / 3 | 0 / 16 / 15 | 0 / 0 / 1 | 42 of 42 on each | 4 / 9-21 / 7-8 |

(My provider differs from the one in the first note, so main's 104 is not that note's 128. The three trees here ran the same script.)

1. **Fixed (run).** A standing vote is marked `standing`, and `_own_last` skips it. On the head the check-in fires again (4 and 1 wakes), and the longest gap is `CEREBRO_DECIDE_EVERY` (8) instead of 12-21. The mutant that undoes it fails the first test.
2. **Fixed (run).** Reproduction: B stands at log 1, and A is told at log 2 with only [B].
   - A house that has never voted is asked at log 3, when the field is out.
   - A house with an earlier vote for a man who does not stand is asked on the eve (log 4).
   - The mutant fails the test.
3. **Fixed (run).** `test_through_the_brain_...` goes through `submit()`. It fails with main's wake line put back.
   - (f) **It is honest.** The `wake_reasons` patch only takes away the business wakes, so the standing path is what gets tested.
   - Without the patch, the house is told when it wakes for business and votes through the model. Both votes are still counted and it is asked alone at most once; only `votes_standing == 1` fails. The patch's comment says so.
4. **Fixed (read).** `POLITICS_DESIGN.md:209` and `TOKEN_ECONOMY.md:100` now describe the new rule. They keep the dated 12-08 sentence ("The wake on the eve is gone") before the "Since 2026-12-13" text. That reads as history, so I do not raise it.
5. **Fixed (run).** `_news_kept[GOVERNOR]` was set, then `_brief_governor` was called with a `removed` event, and the kept gift was dropped.
6. **Changed, still open (AMBER, small; read plus run).** `cerebro_cartagena.py:1891-1894`.
   - A house with no vote is now asked at E-2, as on main.
   - A house whose last man does not stand again is still asked on the eve (E-1). In the page-driven stream, `/api/spectate/step` does not wait for the brain, so that answer can land after the election.
   - It happened 3 times in 60 turns on seed 42 (Taller Moreau and Compañía at log 28, Casa Aguirre at log 44) and 0 times on seed 1700.
   - Direction: the field is known at E-2, so decide there. Cast the standing vote at E-2 if the man stands, or ask at E-2 if he does not, and keep the eve for a field that changed after that.
7. **Fixed (run).** `[STANDING VOTE]` lines are in the journal (20 in the seed-1700 run, one per standing vote). The decisions record still shows a standing vote and a model's VOTE the same way. Only the journal and the memory (`standing`) tell them apart. That is enough for an audit.

Read only, no finding: `OfficeMemory.wake_reasons` (`house_memory.py:807-810`) would fail on `last = None` if every order were standing. The Governor never gets a standing vote (`election_notice` returns None for him), so this cannot happen today.

## Job 2: findings (most serious first)
1. **RED, run. The gate fails: the slow ransom test.**
   - `tests/test_rescate.py:203-212` fails with seed 1700: `{'La Casa Flamenca'} <= set()` is false.
   - CI runs `python -m pytest tests -q` (`.github/workflows/tests.yml:48`), slow tests included. The caller's fast run could not see this.
   - Bisect: it passes on main and on ef29d26, and fails from 06c9b4b (the staple cap) on.
   - Trace, branch on 3.12:
     - La Casa Flamenca is a Merchant that loses money in every world.
     - With the ransom it is bankrupt at turn 39 (-171).
     - Without the ransom it stands at -89 at turn 40.
     - On main with the ransom it stands at -85 at turn 40.
   - So the cap moves its path, and the ransom then tips it over inside the 40-turn horizon. Ruling N7's property is broken as the test states it.
   - Reproduce: `pytest "tests/test_rescate.py::test_no_house_fails_because_of_the_ransom" -q` on the head.
   - Direction: find what the cap changes for that merchant (it buys and exports staples?) before touching the test.
2. **RED, run. A binding cap makes the neutral councillors vote to lift it.**
   - `agent_actions.py:3386-3388` with `_rule_aye` at `:3525`: `_abasto` is true when the plaza sells at or above the *held* cap. It never compares the *proposed* amount with that cap.
   - Probe: seed 1700, six rule seats that neither make nor use the good. Bread is held at 15.40, the plaza sells at 15.40, and a cast councillor moves `TASA bread 49.00`.
     - On main: 0 ayes, failed.
     - On the head: 6 ayes, passed, and enacted the next turn as `{'bread': 49.0}` (the ceiling, so no cap at all).
   - The same happens for cloth at 16.80 → 49.00.
   - On main the hole already existed when the quote was over the trigger. The branch opens it whenever a cap binds, which the abasto now makes common.
   - A baker or his ally with a seat can undo A27's brake with the council's own votes. This is code built after a ruling that does its opposite.
   - Direction: `_abasto` should agree only to `cap <= held` (when held) and `cap < plaza price`.
3. **AMBER, run. Any mover's motion counts as `tried`, so a cast councillor can block the abasto.**
   - `agent_actions.py:3508`. Probe: bread is held at 2× its usual price for 24 turns. A cast councillor moves a failing `TASA bread 12.60` every 3 turns.
     - The council never moves its own cap: 0 abasto motions, and no tasa at the end.
     - Every 4 turns: the abasto still gets in between.
   - The input-tasa rule above it counts only the mover's own motions (`m["by"] == h`).
   - Direction: count only the motions of rule houses, or only those that are open, passed or enacted.
4. **AMBER, run. A refused cut at the bound buys a model call on the next turn.**
   - `agent_actions.py:869` refuses, and `house_memory.py:226` wakes on "your last order was refused". On main the same order passed as a no-op and the house rested.
   - Run: a scripted cast of three that always orders `PRICE <first good> -10%`, seed 1700, 40 turns. Calls went from **71 to 106 (+49%)**, with 54 refused-wakes.
   - That is a model that never learns. In the live game three clothiers cut at the floor for ten turns.
   - This runs against A27 item 2.
   - Direction: a `price_bound` refusal does not wake (the memory page now states the bound), or wakes once.
5. **AMBER, run. Each abasto motion wakes a model Governor.**
   - `cerebro_cartagena.py:834`: "the Cabildo has carried a motion that awaits your veto or consent".
   - Governor as the only cast member, seed 1700, 100 turns: his calls went from **38 to 55**, and calls asked by a carried motion alone from **11 to 29**.
   - In the rule city (3.12, seed 1700) the abasto moved 29 tasas in 100 turns: grain 13, fresh fish 11, salted fish 3, bread 2.
   - Direction: a renewal at the same cap of a tasa in force rides to his next decision, as a gift does.
6. **AMBER, run (consequence to rule on). The renewal does not end where the cap cannot bring the quote down.**
   - `_abasto` reads `log["market"][good]`, the market's `last_price`. That value is nudged after clearing.
   - Under a grain cap of 1.10, every grain trade is at 1.10 (turns 7-30, seed 1700). The quote reads 1.19-1.31.
   - So "the plaza sells at the cap" is true for as long as demand is unmet, and the cap runs on.
   - Grain was capped 92 of 100 turns on seed 1700 and 89 on seed 42, from turn 7. Fresh fish: 74 and 46.
   - Makers of grain at turn 100, head against main:

     | run | cash | hands |
     |---|---|---|
     | seed 1700 | 2380 against 2856 | 17 against 19 |
     | seed 42 | 2314 against 3218 | 17 against 20 |
     | default | 2381 against 2964 | 16 against 19 |

     None of them failed.
   - A cast house still reads the quote (for example grain 1.28) while it can sell only at 1.10.
   - Direction: if the cap is to end, judge "binds" from the turn's trade prices or from unmet demand, not from the quote. Otherwise state that the cap is meant to be permanent. See Asks.
7. **AMBER, run. The memory's bound covers one good, and the line does not name it.**
   - `house_memory.py:574-588` reads `rows[-1]["good"]`, which is the house's main good only.
   - Compañía de Algodón is in the default cast of the tests and sells raw cotton, cloth and clothing. The memory tracks only clothing:
     - a floor on cloth or raw cotton gives `price_bound() = None`, while the gate refuses the cut by name;
     - with clothing at the floor, the line "Your price is at the lowest the plaza allows (12.0)" names no good, and every CUT lesson (`:458-460`) reads "CANNOT BE DONE NOW", one for cloth included.
   - It is the only house of 41 that sells more than one good.
   - Direction: name the good in the line, and in a lesson check the bound of the good that lesson is about.
8. **AMBER (small), run. The gate's edges.**
   - `PRICE clothing -0.4%` at the floor passes as "baja clothing: 12.00 → 12.00": the `abs(pct) >= 0.5` guard.
   - `DUMP` at the floor is not refused.
   - A target under the floor plus a cut gives "sube 11.50 → 12.00". That was already so before the branch.
   - All 43 bounds are whole cents, so the rounding of `current` against `lo`/`hi` lets nothing through today.
   - The typed path and `preview()` both return the refusal, `gate: rate` and the typed `lack`.
   - Direction: refuse any PRICE whose `new == current` at a bound, whatever the pct.
9. **AMBER, read. A docstring claims more than the code does.**
   - `resources.py:1099` says "The market, the gates and a house's memory all read it here". The market keeps its own table (`market.py:323`, `_clamp_price` at `:363`).
   - The two give the same ceiling for all 43 goods today, so they can drift apart unseen.
   - Direction: make `_clamp_price` call `price_bounds`, or correct the docstring.

**Aside, not this branch (run): DUMP can raise a price.** With the target at 12.00, `DUMP clothing` answered "liquida clothing: 12.00 → 39.98", because it uses the plaza quote times the discount. This was already so on main. Next: Walter.

## Acknowledged
K4 (the cast and the order table are module state; I reset them in every probe). K5 (the golden run does not reach the other scenarios; I ran `default` by hand).

## Checked and sound
- Money: the largest unexplained figure in any turn was 0.0, in all six 100-turn rule runs and in every probe.
- One motion at a time: the RESOLVE requests are unchanged (8/8, 10/10, 9/9).
- Cases where another staple over the trigger waited because the dearest was `tried`: 1 turn in 100 (seed 42) and 1 turn (`default`).
- Cured meat input tasas: 4 → 2 (seed 1700) and 6 → 5 (`default`). CANNOT TELL whether the abasto's place in the slot caused that.
- Golden run: updated on 3.12 with a reason (`history`). Headline at turn 40, main → head:

  | run | workers | happiness | household gold | money stock |
  |---|---|---|---|---|
  | seed 1700 | 327 → 311 | 0.753 → 0.763 | 5,209 → 6,732 | 90,137 → 91,600 |
  | seed 42 | 352 → 322 | 0.777 → 0.713 | 3,261 → 3,988 | 83,924 → 87,365 |
  | scripted | 279 → 271 | not compared | not compared | not compared |

  - Over 100 turns the hands go both ways: seed 1700 -4%, seed 42 +5%, `default` +4%. Bankruptcies are the same or one more (`default`: 3 against 3 at turn 100).
  - Staples capped in the 3.12 rule runs: on seed 1700, grain from turn 7, fresh fish 9, salted fish 12 and bread 19. On seed 42, grain 7, salted fish 10 and fresh fish 24. Cloth was capped at 77, by the input rule, not the abasto.
- `test_laurels_and_wants.py:113`: `motions.clear()` takes away the council's own motions of the five turns before. All seats are then cast, so no rule motion is added during the test. The test still checks exactly one motion's voters. It is not weakened.
- Cloth, clothing and rum are left out of `CABILDO_ABASTO_GOODS`. A rule councillor does not move a cap on them unasked (in the test, and no rule motion on them in six runs). He does now agree to a cast house's cap on them when one binds: 6/6 for cloth 16.80 → 14.00. That is the spirit of the docstring, apart from finding 2.
- Rule Governor: `_rule_veto` vetoes an abasto motion when a maker has courted him (`_hurt_by` returns the makers). With `tried`, a favoured maker shields his staple for a term at a time. That is the favourites ruling; no veto happened in my six runs. A model Governor sees the motion's text ("tasa de bread a 15.4 la pieza") and is not told that it is a renewal.
- Rule houses never send PRICE through `_execute`. The offline writer does (`cerebro_cartagena.py:1478-1484`), and it now gets refusals too. The player's price route (`player_gates._clamp_price`) does not pass this branch.
- Briefing budget: the worst case is in `tests/test_sim.py::test_the_briefing_with_every_list_full_stays_inside_its_budget`, now ~8956 tokens of 9000 (the constant's comment says 8911). That test puts no house on a bound, so it does not cover the new lines. With `price_bound` forced to the floor for every house (a plugin), the worst case is ~8976: it fits, with 24 tokens left. The next line added to a briefing will need room taken from somewhere else.
- The bread test fails with the defect put back, in both forms I tried.

## Not checked
- A live or paid run (not allowed).
- The page-driven stream with background latency for job 1, finding 6 (not deterministic; counted by read and by the scripted runs only).
- Why La Casa Flamenca's path changes (job 2, finding 1). That is the author's to trace.

## Asks
- Should the abasto's cap on grain run without end while unmet demand keeps the quote above it? It did for 92 of 100 turns. Or should it lapse when the cap no longer changes the trade price?
- Should a cast councillor be able to move the abasto's good at all while the council's cap stands? The options are to keep it with finding 2's guard, or to refuse it at the gate.

## Next
- Next: Bruno - grain under a tasa: the trade price (1.10) against `market["grain"]` (1.19-1.31). Two figures that should agree in what a briefing shows.
- Next: Walter - trace `DUMP` from `_execute` to the ask: a "liquida" that raises the price (12.00 → 39.98).

## State I left
- `_crew_scratch/tomas/` (the exports, scripts, plugins and run output) is deleted.
- My runs sent their decisions to `os.devnull` and their journals to that folder.
- The full suite and the mutant runs in Docker may have written `logs/_test_*` (git-ignored); I left them.
- `c1600/**/__pycache__/*.cpython-39.pyc` dated 19:15-19:42, before my session, are not mine; I left them.
- `scriptoutputs/eval_econ_*` belong to the caller; I left them.
- This note is uncommitted, as asked.

## About my brief
- The guide says scratch lives inside the repository. The caller's worktree is a temporary checkout, so I used `_crew_scratch/tomas/` there.
- The caller's "full fast suite passed" left out the slow tests, which CI runs. A brief for a branch review should say that the full suite is the gate.
