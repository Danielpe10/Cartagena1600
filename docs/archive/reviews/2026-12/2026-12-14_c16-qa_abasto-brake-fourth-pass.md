# c16-qa — branch `abasto-brake`: fourth pass on the bread brake — 2026-12-14
**Status:** AMBER. The RED of the third note is fixed. A baker who refiles 48.99 or 49 now holds no cap past the first two turns, whether he files before or after the council's step and with or without Honra 0.5. Three things remain open: a mutant that survives every TASA test and changes a rule run (finding 1); a baker who steps just under the council's cap and leaves it to lapse (finding 2, older than this commit); and two document sentences (finding 3).
**Looked at:** pull request 68, head 2de84fd (the fix is ae01db5; 2de84fd merges main and records Daniel's rulings). Worktree `bb`. I committed nothing and this note is uncommitted.

## What I ran
Interpreter: Python 3.12 in Docker image `cartagena-game:latest`. Everything was loaded in memory; I edited no source file.
- I did not rerun the full suite or the golden run, as the caller asked. The author reports 599 passed and 1 skipped after merging main, and GitHub's check runs them too.
- `tests/test_cabildo.py` alone, node ids in reverse order, `PYTHONHASHSEED=123`: 23 passed in 21 s.
- **Mutants.** Each was a `-p` plugin that rewrites one function from its source in memory. I ran them against the two bread tests (`test_the_council_moves_a_cap_on_dear_bread_and_renews_it_while_it_binds`, `test_a_cap_carried_again_at_the_same_price_asks_the_governor_for_no_decision`); the unmutated run gave 2 passed. 10 mutants: 9 caught, 1 survives (finding 1).
  - The surviving mutant also passes all 40 tests in `test_cabildo.py`, `test_laurels_and_wants.py` and `test_options_and_wake.py` (125 s). Those are the three files that use TASA.
- **Rule city.** `cartagena_1600`, 100 turns, seeds 1700 and 42, with the 1586 start off and on: 4 runs. In each run I counted how often the new gate refusal ("no se sube") and the new `_enact` branch ("sin efecto") fired.
- **Probes.** World of `test_cabildo.py` (seed 1700 after 3 turns). The seats were the baker plus six rule houses that neither make nor use bread. Elections and the canvass were off, and the bread quote was set in `e.log[-4:]`. Turns 20 to 59.

## The third note's findings (`2026-12-14_c16-qa_abasto-brake-third-pass.md`)
1. **Fixed (run).** These are the turns each tasa was in force, out of 40:

   | baker's cap | files | Honra | no tasa | baker's cap | 18.20 |
   |---|---|---|---|---|---|
   | 48.99 | before the step | 0 | 1 | 1 | 38 |
   | 48.99 | before the step | 0.5 | 1 | 1 | 38 |
   | 48.99 | after the step (the live path) | 0 | 2 | 0 | 38 |
   | 48.99 | after the step | 0.5 | 2 | 0 | 38 |
   | 49 | before the step | 0 | 2 | 0 | 38 |
   | 49 | before the step | 0.5 | 1 | 1 | 38 |
   | 49 | after the step | 0 | 2 | 0 | 38 |
   | 49 | after the step | 0.5 | 2 | 0 | 38 |

   - Every refiling while 18.20 was in force was refused at the gate with "... no se sube" (37 or 38 refusals per run).
   - **Sham filed first, with no cap held.** It is carried and in force for one turn at most. Then the council's 18.20 replaces it: 18.20 is lower, so the gate and `_enact` let it pass.
   - The mutants that remove the gate check (`agent_actions.py:3232`) and the `_enact` check (`:3291`) both fail the test. So does the mutant where a sham with no effect extends the term.
2. **Fixed (read).** `ECONOMY_JOURNAL.md:419` and `POLITICS_DESIGN.md:213` now say that otherwise a neutral votes by the mover's name and record (`_rule_aye`, `:3586`).
3. **Fixed (run).** All four mutants that survived last time fail the bread test now:
   - `cap < price` dropped: fails at `:632`.
   - `dear or` dropped: fails at `:630`.
   - "binds" read from the last quote: fails at `:610`.
   - `gouged` without `ending`: fails at `:589`.
4. **Fixed (read).** `ECONOMY_JOURNAL.md:417` now reads "no rule councillor's motion is open", which matches `agent_actions.py:3520`.

## New findings (most serious first)
1. **AMBER, run. No test enacts a renewal, so a fix that stops renewals from extending the cap's term passes every test.**
   - **Mutant.** In `_enact` (`agent_actions.py:3291`), change `a["amount"] > held + 0.005` to `> held - 0.005`. A renewal at the same price then has no effect, and the cap lapses at its old term.
   - **Tests.** It passes all 40 tests in the three TASA files. The bread test moves a renewal (`test_cabildo.py:612`) but never enacts it.
   - **Effect on a run.** Seed 42, 1586 start, 100 turns: bread is capped 16 turns instead of 45, cured meat 40 instead of 32, and the run diverges. So a slip in the new comparison changes a run without an error, and only this mutant shows it.
   - **What the code does.** I checked it directly, with no mutant:
     - `_enact` at the same amount moves the term from 28 to 33.
     - +0.01 gives "sin efecto", with the term unchanged.
     - A lower amount replaces the cap and restarts the term.
   - **Breaks:** the claim "renewed while it binds" (A27, Daniel 2026-12-14) has no test of its effect.
   - **Direction:** in the bread test, enact the renewal motion of `:612` and assert the new `_tasa_until`.
2. **AMBER, run. A baker who steps just under the council's cap, and lets his own lapse, takes back about one turn in five. This is older than this commit.**
   - **The rule.** `cabildo_step` (`:3533-3537`) renews only a tasa equal to the brake. A tasa under it is "left to whoever moved it". Since this commit, the council also cannot move 18.20 while 18.19 is in force (the gate refuses a higher cap).
   - **The probe.** Each time the council's 18.20 is in force, the baker, cast, files `TASA bread 18.19`. Neutrals agree to it: it is no higher than the cap held, and the cap binds. He never renews his own. Quote model: the cap while a cap is held, else 49 (the worst case, where bread jumps to the ceiling the turn a cap lapses).
   - **Result over 60 turns:**
     - Baker stepping under: no tasa for 14 turns, 18.19 for 36, 18.20 for 10.
     - Council alone: no tasa for 2 turns, 18.20 for 58.
   - **Breaks:** the brake's purpose (A27): bread goes uncapped for about a quarter of the turns, against 3%. The penny he gives up buys the gaps.
   - **Not checked.** A realistic quote path, which climbs over several turns: the council moves only once bread is quoted above 28. Whether a model baker would find this.
   - **Direction:** for renewal, count a binding cap at or under the brake as the council's own, and renew it at the amount held.
3. **AMBER (small), read. Two document sentences say more than the code.**
   - `ECONOMY_JOURNAL.md:419` and `POLITICS_DESIGN.md:213` say a neutral agrees to a cap "under the plaza's price and no higher than the cap in force". `_abasto` (`:3410-3412`) has two cases:
     - **A cap held:** he agrees to any cap no higher than it, if the good is dear or the cap has bound over the term. Being under the plaza's price is not required: the test asserts an aye with the last quote at 12.6 under a cap of 18.20 (`test_cabildo.py:605-610`).
     - **No cap held:** dear and under the price. There is no cap in force to compare with.
   - `docs/project/DECISIONS.md`, A27 (merge 2de84fd) has "A cap in force is lowered or left to lapse, never raised" straight after Daniel's quoted rulings of 2026-12-14. It reads as his ruling, but it is the builder's fix for my third note. If Daniel did rule it, the source should quote him.
   - **Direction:** split the sentence into the two cases, and attribute the "never raised" line.

## Checked and sound
- **Rule city unchanged by the fix.** In all 4 runs the new gate refusal and the new `_enact` branch fired 0 times, so these runs cannot differ from the third pass's code. Turns bread was capped match the third note:
  - seed 42 with the 1586 start: 45;
  - seed 1700 without it: 8;
  - seed 1700 with it: 0.

  Unexplained money was 0.0 in every run. Rule houses' own input tasas (`CABILDO_RULE_TASA_AT` 1.10, `:3503-3504`) are moved only on a good with no tasa (`good not in book.tasas`), so the new gate check never meets them.
- **Same-price renewal.** It still passes the gate, by a mutant: blocking an equal amount at the gate fails the test at `:612`. It extends the term in `_enact` (above). A lower cap is still allowed at the gate: the mutant that blocks it fails at `:635`.
- **Preview (`_DRY`).** With 18.20 in force, `preview` of a typed `TASA bread 40`:
  - is refused with the same message;
  - previews of 18.20 and 15 pass ("propondría ...");
  - motions, tasas and terms are unchanged after all three.

  The live `apply` returns gate `rate`. (Preview reports every refusal as "refused", as it does for every verb.)
- **Baker files 18.19 and renews it himself.** He holds bread at 18.19 for 38 or 39 turns of 40, with no gap: he only caps himself lower.
- Every refusal message names the good and the cap in force.

## Acknowledged
K4 (the cast and the order table are module state: every probe reset `PERSISTENT_HOUSES` and patched `_honra` only inside a `try`). K5 (the golden run does not reach the 1586 start; I ran it by hand).

## Not checked
- The full suite, the golden run and the ontology check (the caller's instruction).
- Seeds 7 and 123, and the `default` roster.
- A live or paid run.
- Whether the quote in my probes behaves like a real plaza's: I set it by hand.
- How a cast house's memory shows its own motion that was "enacted" with a "sin efecto" note. Its status is "enacted", as for the BREAK and NOMINATE motions that have no effect.

## Asks
- **One cast councillor can hold bread at its usual price (14.00) for 38 or 39 turns of 40.** The councillor makes no bread. He files `TASA bread 14.00` and refiles it each time his motion closes. Neutrals agree while bread is quoted 20, which is under the brake's trigger of 28.
  - This route is older than this commit. Since this commit no one can move a higher cap against it while it is in force, though neutrals already refused one.
  - Is a cap at the usual price, kept by one house, what the abasto should allow? Or should a lower cap than the council's brake need the plaza past the brake's trigger?
- The two asks of the second note (whether a model Governor should be woken by a renewal; trades or the quote for "binds") are not answered in the documents I read.

## Next
- Next: Danilo - A27 in `docs/project/DECISIONS.md`: "never raised" is recorded among Daniel's rulings, but the source is the builder's fix.
- Next: Bruno - bread under a tasa: the trade price against `market["bread"]` (open since the second note).

## State I left
- `_crew_scratch/tomas/` is deleted. It held the probe scripts, the mutant plugin and the rule-run output. `git status` in the worktree is clean apart from this note.
- My containers (`tomas-*`) were all started with `--rm` and have exited. Seen and left: `boring_williamson`, a container I did not start.
- Seen and left in the worktree, from before my session: `tests/__pycache__/*.cpython-39*.pyc` (git-ignored). My runs set `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`, and sent decisions to `os.devnull`.
