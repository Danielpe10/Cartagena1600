# c16-qa — Are PR #11 (construction-goods → main) and PR #12 (construction-works → construction-goods) fit to merge, and how do they land beside #13/#14? — 2026-12-04
**Status:** PR #11 **AMBER** · PR #12 **AMBER** — both gates are green and every claim I tried holds, but each still carries the open findings of today's earlier QA notes (fixed only on `construction-contracts`), and #11 must not land without #12 once #13/#14 are on main: the trial merge shows housing stalled and two construction houses failing.
**Looked at:** `construction-goods` at df4497b (diff `139666e..df4497b`) and `construction-works` at 48a3ef4 (diff `df4497b..48a3ef4`); both worktrees clean before and after. For landing: `rulings-1204b` at e659af2.

## Bottom line
- Neither PR breaks anything that the rule-driven city exercises: the gates pass, money stays explained (≤ 0.1 a turn), saves and hash seeds hold, and every defect I put back in memory fails a test.
- Merge #11 and #12 together (or #12 right after #11), and after #13/#14 rather than before. Then regenerate `studio/ontology.json` and `tests/golden/rule_city.json` once, with a reason.
- On its own on top of #13/#14, #11 leaves the build fund at its 2,100 ceiling with housing waiting for teja and brick. On seed 1700 the Calera and the Tejar fail.
- Daniel should decide whether the open findings of the earlier notes may wait for `construction-contracts`, which fixes them. They are #11 N1 and N2, and #12 findings 1-4.
- Separate from these PRs: on `main`, a player's building makes money from nothing or loses it, up to about 130 a turn. That breaks ruling E9. The fix is on `construction-contracts` (2e05d60), not in #11 or #12.

## What I ran
Every run used the interpreter the caller named, with `PYTHONUTF8=1`. In my probes the decisions file went to `os.devnull`, and the cast and the order table were empty. Scenario `cartagena_1600` unless a line says otherwise.
- **Gate, in each PR's worktree:**
  - #11: ontology up to date; golden unchanged; **144 passed** (51 s).
  - #12: ontology up to date; golden unchanged; **200 passed** (73 s).
  - The two suites ran at the same time.
- **Order:** #12's suite with the test files in reverse order, 200 passed (92 s). `test_obras.py` + `test_construction.py` alone, 68 passed (11 s).
- **Trial merges** with `git merge-tree --write-tree` (it adds loose objects and moves no branch): df4497b with e659af2, and 48a3ef4 with e659af2. Each result was exported with `git archive` into my scratch folder and its conflicts resolved there by hand:
  - `engine.py`: kept both sides.
  - the Governor test in `test_sim.py`: kept #13/#14's version.
  - the debt test in `test_politics.py`: kept the PR's version.
  - golden: took #13/#14's file, then regenerated it.

  Each trial tree then ran the gate, the ontology and golden were regenerated, and the gate ran again.
- **Behaviour probes, 100 turns, start off.** `cartagena_1600` on seeds 1700 and 42, and `default` 1700 over 80 turns. Run on #11, #12, `rulings-1204b` and both trial merges, then #12 and its trial merge again with the 1586 start on (19 runs). Each probe reads:
  - depot spend, housing builds, deferral messages by good;
  - the build fund and the treasury;
  - rent, contentment, failed houses, the construction houses' cash;
  - the largest unexplained money in a turn.
- **Mutations:** a pytest plugin in scratch put one defect back in memory per run, against `test_obras` + `test_construction`. These five defects are not in the earlier notes' tables.
- **Determinism:** one full-log hash under `PYTHONHASHSEED` 0 and 4242 (trial merge #12, seed 7, start on, 30 turns). Also a second engine run interleaved with the first, and save then load: on the #12 trial merge at turn 15 of 30 and at turn 9 of 40 (default), and on 48a3ef4 at turn 5 of 40 (seed 42).
- **Briefing:** the budget test's worst case measured on 48a3ef4, `rulings-1204b` and the #12 trial merge (start off and on).
- **Player building:** `add_player_building("grain", "finisher", 200)` with the start off and on, 12-20 turns, seeds 1700 and 42. Run on `main`, #11, #12, `rulings-1204b`, the #12 trial merge and `construction-contracts` (9d2287c).
- **Read:** both diffs, the commit messages, the earlier QA notes for #11, #12 and `construction-contracts` (on `crew`), and the #13/#14 diff for `governor.py`, `town.py` and `config.py`.

## Earlier findings at the same commits
Today's notes `2026-12-04_c16-qa_pr11-construction-goods.md` and `…_pr12-construction-works.md` (on `crew`) reviewed these same heads. I did not repeat their whole work. What I re-ran agrees with them:
- #11 **N1**: the depot's one budget goes to houses in roster order, `engine.py:1784`. **Still open** at df4497b, by reading: the loop is unchanged. `construction-contracts` fixes it (E21).
- #11 **N2**: stale depot figures in the findings log and the step 0b comment. **Still open**; fixed on `construction-contracts`.
- #12 **finding 1**: with the start on, a player's new building is abandoned. **Still open, run**: seed 1700, Panadería, paid 700, `WORK_ABANDONED` at turn 6, nothing in service. Same on the #12 trial merge.
- #12 **findings 2-4**: the page shows the deed price; the briefing budget has no headroom; the findings log is out of date. **Still open** (no change since). See finding 3 below for the headroom after landing.

## Findings
**1. AMBER (run). #11 must not land without #12 once #13/#14 are on main.** #11 trims the depot's stock at `town.py:581-588` (regen × 6 each turn). #13/#14 cap housing pay at the build fund's room, `governor.py:617` on e659af2.

In 100 turns of `cartagena_1600`:

| Tree | Seed | Depot spent | Builds | Deferral messages | Fund at end | Treasury | Failed |
|---|---|---|---|---|---|---|---|
| #11 (df4497b) | 1700 / 42 | 12,125 / 14,090 | 13 / 11 | 0 / 1 | 164 / 40 | 7,808 / 6,447 | 0 / 0 |
| #12 (48a3ef4) | 1700 / 42 | 2,833 / 2,620 | 31 / 26 | 0 / 0 | 118 / 52 | 14,092 / 12,921 | Calera / Calera |
| `rulings-1204b` | 1700 / 42 | 0 / 0 | 28 / 30 | 319 / 289 (timber, brick) | 2,100 / 2,100 | 4,369 / 3,543 | 0 / 0 |
| #11 + rulings | 1700 / 42 | 7,529 / 7,347 | 20 / 19 | 257 / 100 (brick 132, teja 109 on 1700) | 2,100 / 2,100 | 3,039 / 2,624 | **Calera, Tejar** / 0 |
| #12 + rulings | 1700 / 42 | 5,050 / 5,205 | 17 / 15 | 0 / 0 | 1,076 / 38 | 2,880 / 2,314 | 0 / 0 |

- Why: #13/#14's raised caps fill the fund faster, so the Governor tries tiers that need teja and brick more often. #11's reserve still cuts the depot's stock back to the free cap every turn (the discard that #12's bc95472 removes). Housing therefore waits, and the fund sits at its ceiling. #13/#14 then stop housing pay and send it to guards, patrols and sanitation.
- Reproduce: the trial merge above, then `SimEngine(seed=1700, scenario="cartagena_1600")` for 100 turns. Count `CROWN` events containing "diferida" by good, and read `governor.housing_build_fund` and the bankrupt houses.
- What it breaks: no rule. But the order of landing changes the city without an error.
- Direction: land #11 and #12 together, after #13/#14, with one golden regeneration that gives its reason.

**2. AMBER (run). Landing needs a rebase and a golden re-run, not only text merges.**
- Conflicts:
  - `tests/golden/rule_city.json`: both PRs.
  - `tests/test_politics.py`, the long-run debt test: both rewrote it. #11 requires a failed borrower on `default` 42; #13/#14 dropped that assert. On the trial merge the PR's version still passes.
  - `tests/test_sim.py`, the Governor briefing test: both rewrote it, to equivalent effect.
  - `engine.py` (#12 only): `__init__`, where the 1586 start sits beside #13/#14's `_agent_id_high` line. Keep both. The auto-merged `add_player_building` keeps #13/#14's `_use_counters()` call.
- Everything else auto-merges. Both PRs and #13/#14 touch `config.py`, `engine.py` (step 0b against #13/#14's counters), `governor.py` (the material loop at `act()` against the caps and the fund room in the allocation), `town.py` (regenerate and `depot_cap` against rent and contentment), `play_server.py` and `export_html.py`, in different hunks.
- After the merge the gate fails only on the ontology (stale) and the golden run: 198 figures move on #11 + rulings and 213 on #12 + rulings. That includes the scripted seed: money stock 69,410 → 74,485 on #11 + rulings, 74,453 on #12 + rulings. Rules seed 1700, 40 turns, #12 + rulings: treasury 1,960 → 803, household gold 4,499 → 2,692, houses' gold 72,744 → 76,201. After regenerating both files, those two tests pass in each trial tree (the other 182 and 238 passed before).
- Behaviour these PRs rest on that #13/#14 change:
  - The depot's budget is 5% of a treasury that #13/#14 now spend down. Treasury at 100 turns: 14,092 → 2,880 on #12, seed 1700.
  - Housing capacity, now gated by five materials, feeds rent and contentment. Rent over 100 turns: 3,043 against 3,221 on `rulings-1204b` alone. Contentment: 0.631 against 0.666 (seed 1700).
- Direction: rebase, resolve as above, regenerate both files, state the reason.

**3. AMBER (run). After landing, the briefing budget's headroom is 82 tokens with the start off.** `cerebro/cerebro_cartagena.py:1078` (6000 since 05931e5).
- The test's worst case, seed 1700, 24 turns:

  | Tree | Start off | Start on | Budget |
  |---|---|---|---|
  | 48a3ef4 | 5,788 | 5,981 | 6,000 |
  | `rulings-1204b` | 5,800 | n/a | 5,820 |
  | #12 + rulings | **5,906** | 5,918 | 6,000 |

- The merge itself adds about 106 tokens to the start-off case. It fits only because #12 raised the budget for another reason (the 1586 run's change of course).
- Reproduce: the test with the budget set to 0 by a plugin, so its message prints the measured size.
- Direction: the same as #12's earlier finding 3: bound the briefing by its form, not by one sample.

**4. AMBER (read). Statements of the city's size become false when #11 lands.**
- Today: `scenario="default"` is 56 agents and `cartagena_1600` is 39. After #11: 64 and 46 (ciudad 64, frontier 26; run).
- Still written as present facts:
  - `crew/GUIDE.md:19` ("the roster of 56 houses … `cartagena_1600`, with 39"),
  - `.claude/agents/c16-bridge.md:19`,
  - `docs/agents/TOKEN_ECONOMY.md:5` ("The city has 39 houses").
- Today's #12 and `construction-contracts` notes already label `cartagena_1600` "(39 houses)" for runs that had 46.
- Direction: update these lines in the same landing. Next: Laura.

**5. AMBER (run). With #12 alone, the Calera fails in every 100-turn run I made.**
- Runs: `cartagena_1600` 1700 and 42, and `default` 1700, start off. Gold −151, −159, −152; also with the start on (1700, 42).
- The branch's findings log, `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md:368, 388`, records it as the cost of ending the depot's discard. It says that on 42 the Calera is "at −148", not failed; on 48a3ef4 it has failed by turn 100.
- It is not in `crew/ACKNOWLEDGED.md`. On the #12 trial merge it survives (−2.2 / 31.5).
- Direction: Daniel to accept it (Asks), or land after #13/#14 as finding 1 says.

## Outside these PRs (pre-existing on `main`)
**6. RED on `main`, not caused by #11 or #12 (run). A player's building makes and destroys money.** `player.py:642-654`, `PlayerCasa.building_income`.
- What it does: it adds the house's net for the turn to the player and leaves the house's cash as it is.
- Seed 1700, Panadería, budget 200, start off, 20 turns, largest unexplained money in a turn:

  | Tree | Seed 1700 | Seed 42 |
  |---|---|---|
  | `main` | **126.7** | 113.9 |
  | #11 | 43.2 (12 turns) | n/a |
  | #12 | 136.4 | 135.7 |
  | `construction-contracts` | 0.0 | n/a |

- With `building_income` a no-op in memory: 0.1 on #12 and 0.0 on `main`.
- On #12, the work's labour is charged twice while the building is under works: the house pays the workers and the player loses the same sum.
- It breaks E9 (under 1.0 a turn) on a route the player has in `play_server.py`. The golden run does not reach it (K5).
- The earlier #12 note's "the player → house payment leaves the money stock unchanged" is true of the purchase only. Its money checks ran with the start on, where the building never comes into service.
- Fixed by 2e05d60 ("the three old money bugs") on `construction-contracts`.
- Direction: land 2e05d60 soon after these; until then, no figure from a game with a player building is a money figure.

**7. AMBER on `main` (run). A turn's log keeps changing after the turn.** `town.py:1100` on 48a3ef4 (`"strata_filled": self.strata_filled`; `strata_demand` beside it): the town snapshot hands over live dicts.
- Seed 7: turn 1's `town/strata_filled` differs after 5 more turns, on `main`, `rulings-1204b` and #12.
- What it breaks: a saved log or an exported page shows a later turn's figures for earlier turns. A log hashed at the end of a run hides it, so any comparison must snapshot each turn as it is written.
- Direction: copy the dicts in `Town.snapshot`. Next: Walter.

## Acknowledged
- K4: two engines interleaved diverge at turn 2 on 48a3ef4. On the #12 trial merge they do not: #13/#14's per-engine counters fix it.
- K5: the golden run reaches neither the 1586 start nor the player's buildings (finding 6).
- K10: `engine.run_turn` grows 989 → 998 (#11, step 0b, reasons in 05c444d and 84c4f19) → 1016 (#12: works call, razed bodega, works goods in step 0b; reasons in cf24db0 and 0b031d3). It is 1020 after the trial merge. `export_html.build_html` and `play_server.py` grow by 2 lines each (labels). `construction-contracts` (local 418b113, not pushed) moves the logic out.

## Checked and sound
- **Claims:**
  - roster counts: 57 = `len(_DEFAULT_ROSTER)`, 22 = `len(_FRONTIER_ROSTER)`; ciudad spawns the five construction houses;
  - the prices' arithmetic: cal 7.0, teja 4.6;
  - the works calibration per 100 (50 / 100 / 200), and the workshop timber labour 220;
  - the briefing figures in 05931e5: 5,981 with the start on (run 5,981), 5,788 off.
- **Money:** largest unexplained ≤ 0.1 on both heads, 0.0 on the trial merges, in every run without a player building.
- **Mutations** (5 new, each caught):

  | Defect put back | Tests that fail |
  |---|---|
  | reserve trims depot stock again | 1 |
  | works labour paid to nobody | 1 |
  | razed buildings still buy inputs | 4 |
  | condition does not scale output | 1 |
  | `would_pass` opens the work | 1 |

- **Determinism:**
  - Same hash under `PYTHONHASHSEED` 0 and 4242 (df0686b0ea44).
  - Save then load equals the straight run, turn by turn: 15/30 and 9/40 (default) on the #12 trial merge, 5/40 (seed 42) on 48a3ef4, all with the start on.
  - The 1586 generator is seeded with a string, which hashes the same in every process.
- **Other:**
  - The new `turn_log` keys (`depot`, `city`, `works`) collide with no existing key or reader.
  - A pending new building has no owner, and no path reads its inventory.
  - Suite order does not matter.

## Not checked
- The player's page: `play_server.py` was not served.
- A live model: none was called.
- The `construction-contracts` branch beyond the money-bug fix.
- Which turn the Calera and the Tejar fail on the #11 trial merge.

## Asks
1. Land order: (a) #13/#14, then #11 and #12 together with one golden regeneration, as I recommend; (b) #11 and #12 first, then rebase #13/#14 onto them; (c) #11 alone first, which finding 1 advises against.
2. The open findings of the earlier notes (#11 N1-N2, #12 1-4): merge now and take the fixes with `construction-contracts`, or hold #11/#12 until those fixes are cherry-picked?
3. The Calera failing under #12 alone (finding 5): accepted as the cost of ending the depot's discard, or a condition on landing?
4. The player-building money bug on `main` (finding 6): land 2e05d60 next, ahead of the rest of `construction-contracts`?

## Next
- Next: Laura - `crew/GUIDE.md:19`, `.claude/agents/c16-bridge.md:19`, `docs/agents/TOKEN_ECONOMY.md:5` against 64 / 46 agents after #11.
- Next: Walter - trace `turn_log["town"]["strata_filled"]` from `Town.snapshot` to a saved log (finding 7).
- Next: Bruno - the player's credited income against the house's cash over a player building's life on `main` (finding 6).

## State I left
- My scratch subfolder `_crew_scratch/qa11/` (scripts, exported trees, trial merges, probe output) is deleted.
- This note is in `_crew_scratch/reviews/` in the `rulings-1204b` worktree, beside four notes by other agents, left as they were:
  - `…_c16-definitions_rulings-1204b.md`,
  - `…_c16-qa_rulings-1204b.md`,
  - `…_c16-security_open-prs.md`,
  - `…_c16-versions_open-prs.md`.
- The gate runs appended to `logs/` in both PR worktrees (`decisions.jsonl`, `_test_decisions.jsonl`, `cerebro_journal.txt`; git-ignored). My probes wrote nothing there.
- `git merge-tree --write-tree` left loose objects; no branch moved. No commit, checkout or stash. All three worktrees were clean at the end.

## About my brief
- The brief says Python is `.venv` inside the folder; the machine allows one interpreter outside it. I used the caller's.
- The brief's RED example ("unexplained money reaches 1.0 in a turn") would make every branch RED through finding 6, which predates them. I graded each PR on what it changes and put finding 6 apart.
- `python -I` ignores `PYTHONUTF8` and `PYTHONHASHSEED`. Scripts that need either must run without `-I`.
