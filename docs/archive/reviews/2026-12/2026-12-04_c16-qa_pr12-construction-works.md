# c16-qa — Is pull request #12 (construction-works → construction-goods) fit to merge? Re-check after the fix — 2026-12-04
**Status:** AMBER — the gate is green and every earlier finding (W1-W6, the Casas Grandes cap, both "should fix" items) is fixed and guarded by a test, but with the 1586 start on, a player's new building is now abandoned and the player's money is stranded; the player's page still shows the old price; the briefing budget has no headroom.
**Looked at:** commit 48a3ef4 on `construction-works`, diff `df4497b..48a3ef4` (fixes `116db4c..48a3ef4`); working tree clean at start.

## Bottom line
Fit to merge with the 1586 start off, which is the default and which no route switches on. Fix before the start is used in play: a player's new building opened under the start never gets a unit of timber, and after 6 turns its work is abandoned with no way back (finding 1). Before players see this branch, fix the price on the player's page (finding 2). Findings 3 and 4 are small: the token budget sits at the measured maximum, and the findings log is now out of date.

## What I ran
All runs were from the `construction-works` worktree with the interpreter the caller named and `PYTHONUTF8=1`. The decisions file went to `os.devnull`, the cast and the order table were cleared, and the brain used the scripted provider (no key, no network). Scenario `cartagena_1600` (39 houses) unless a line says `default` (56).
- Gate: `tools/build_ontology.py --check`: up to date. `pytest tests -q -p no:cacheprovider`: **200 passed** in 71 s. `tools/golden.py`: unchanged.
- `tests/test_obras.py` alone: 55 passed (11 s). `tests/test_construction.py` alone: 13 passed (7 s). The suite with the test files in reverse order: 200 passed (85 s).
- Mutation: 17 defects put back in memory one at a time by a pytest plugin (`-p`, nothing edited), each run against the two works test files (about 9 s each). Table under "Checked and sound".
- Probes, each a script in my scratch folder:
  - the 1586 start: 100 turns, seeds 1700, 42, 7 and 2024, both scenarios;
  - Casas Grandes: 100 turns, seeds 1700, 42 and 7, both scenarios, with the new cap and the old one;
  - player buildings: 1586 start on and off, seeds 1700, 42 and 7, three stages; with the start off, bought at turns 30, 60 and 90;
  - briefing size: seeds 1700, 42, 7, 2024, 99 and 123, 24 and 40 turns, start on and off; the W2 commit (83cc3fa) exported with `git archive` and measured the same way;
  - determinism: one log hash under two `PYTHONHASHSEED`s; a save at turn 12 and a load (seed 7, start on); two engines interleaved, on head and on df4497b;
  - golden attribution: `tools/golden.py` in an exported 705608d tree, and head with the old depot cap against the golden file from before the cap change;
  - chain respawn: forced in 4 runs by bankrupting every finisher of one chain.

## Earlier findings, re-checked on 48a3ef4
| # | Earlier finding | Now | How I know |
|---|---|---|---|
| W1 | REBUILD/REPAIR parser took the first words and ignored the rest | **Fixed** | run: `REBUILD farm mill stone`, `REBUILD mill stone thatch`, `REPAIR mill stone extra words`, `REBUILD mill stone please`, `REPAIR mill mill` and `REBUILD cal y canto taller` all give `None`; `REBUILD taller cal  y  canto` and `REPAIR molino` parse; a JSON REPAIR that names a material is refused with a reason. The old parser put back fails 8 tests; the JSON refusal removed fails 1 |
| W2 | 50% cash cap per good | **Fixed** | run: seed 1700, Casa Aguirre, gold = first turn + 5 = 255, `REBUILD workshop stone`, beside a twin world without the work. Each turn the works' purchases at market price stay under half the cash at the start of the turn (94/128, 76/109, 0/69, 5/6, 55/63, 97/109, 84/95, 32/37). The dip to 11.5 at turn 6 is the house's own trade: the twin loses 125 the same turn. The per-good cap put back fails 3 of the 4 cap tests (not the 5000-gold case, where the cap does not bind) |
| W3 | A stalled work never ends | **Fixed** for houses; **new problem for player buildings** (finding 1) | run: start on, 8 runs of 100 turns: no work open at the end, last work done by turn 19-37, every building sound except one damaged (default, seed 7) |
| W4 | Player buildings: deed not charged, work stalls | **Fixed with the start off**; **open with the start on** (finding 1); the page's price is now wrong (finding 2) | run: seed 1700, player gold 1000, Panadería, budget 200: player 1000 → 300, house 700, money stock 59,320.9 before and after; in service by turn 7. Start off, bought at turns 30, 60 and 90 on both scenarios: in service or still open, none abandoned |
| W5 | A razed bodega keeps working | **Fixed** | Seed 42 no longer draws a razed bodega (sparing the producers moved the draw); the test searches for a seed that does. `Bodega.razed` forced to `False` fails the bodega test; so does removing only the engine's step 11 check |
| W6 | No tests for "labour waits for cash / for materials" | **Fixed** | Removing `owner.gold >= pay` fails `test_labour_waits_for_cash`; removing the materials pacing fails 4 tests |
| CG | Casas Grandes: 40 brick needed, depot cap 36 | **Fixed as stated**: the reserve reaches 40.0. The tier is still never built, for another reason (see "Asks") | run |
| SF1 | Works draw the house's production inputs | **Fixed** | `obras.input_reserve` forced to 0 fails its test |
| SF2 | The depot buys a house's works materials | **Fixed** | step 0b's works line removed fails its test |
| nit F5 | Three refusal lines per rule house a turn | **Fixed** | `would_pass` forced to `True` fails the one-decision test |
| nit F7e | `works_solvency.py` reset the switch to `False` | **Fixed** | read: `tools/works_solvency.py:30,57`, plus a test |
| nits F6, F7, F8, F6e | HIRE on a razed building; "paid" at today's price; downgrade not in the briefing; worst-case test alternates | Still open, as the fixer's outcome says | read: `obras.py:238`, `tests/test_sim.py:853-855` |

## Findings
**1. With the 1586 start on, a player's new building is abandoned and the player's money is stranded. AMBER, run.** `engine.py:787-830` (W4: the player pays the work + budget to the building's house), `obras.py:257-258` (W3: abandon after `WORKS_STALL_TURNS`), `market.py` Stage 1.5 (bids sorted by `-max_price` only).
- What I saw: on 9 of 9 tries (seeds 1700, 42 and 7; Panadería, grain mill, farm), the player paid 350-700 and nothing came into service; the work was abandoned at turn 6 (once at 12). The house ends with that cash and no building. `player.buildings` still lists the building, and `net_worth` counts its deed price (seed 1700: 4,300 + 220 = 4,520). With the start off, the same purchases come into service by turns 2-11.
- Cause: the house bids 30 cut_timber at 18 (the ceiling) while the price is 4.8-5.5, and gets nothing for five turns. Every house bids the ceiling, the sort is stable, so ties go by posting order. The player's house is appended last to `engine.agents`, and the rule houses' works take all the supply (about 130 cut_timber a turn asked). No route lets the player reopen the work: `rule_houses` skips player buildings (`obras.py:374`), and the player's routes do not use the verbs (ruling A4, not yet built).
- Reproduce: `config.START_1586_THIRDS = True`; `e = SimEngine(seed=1700, scenario="cartagena_1600")`; `e.add_player("X", "comerciante")`; `e.player.gold = 5000`; `pb = e.add_player_building("grain", "finisher", operating_budget=200)`; run 6 turns. A `WORK_ABANDONED` event follows, and `pb.agent.buildings == []`.
- Breaks: W4's claim that the building comes into service, under the feature this branch builds. The W4 test runs with the start off only (`tests/test_obras.py:177`). It is AMBER because the start is off by default and no route turns it on; it becomes RED the day the start is used in play.
- Direction: do not abandon a player's "new" work (or hand the cash back and drop the `PlayerBuilding`), and add a W4 case with the start on.

**2. The player's page shows the old price. AMBER, run and read.** `play_server.py:4392` (and the table at 4371-4382), `player.py:766`.
- What I saw: the page says "Escritura: deed + capital = Total", so a Panadería shows 220 + 200 = 420. The engine now asks for the work plus the budget: 700. A grain mill shows 450 and costs 550; a Granja shows 400 and costs 350. A player with the starting 600 sees a Panadería they can afford and is refused with "Need 700 PoE".
- `net_worth` counts the deed price (220) for a building that cost the player 500.
- The fixer lists this as an open nit; it is not in `crew/ACKNOWLEDGED.md`.
- Direction: show `obras.cost` of the new building in the catalogue and on the page, and decide what worth counts (see `docs/project/DECISIONS.md` O18).

**3. The briefing budget sits at the measured maximum. AMBER, run.** `cerebro/cerebro_cartagena.py:1078`; the letters at `:696-698`.
- What I saw: the raise is a change of course, not growth in the briefing's form. The forced worst case on seed 1700 measures 5764 at the W2 commit (83cc3fa) and 5981 at W3 (7106da7), and W3 changes no briefing code. Five other seeds stay at 5638-5831 with the start on; with it off, 5643-5788.
- But the same forced case run 40 turns instead of 24 reaches **5999** of 6000, with 21 briefings above the old 5850. Open offers in the letters section have no cap (answers and words are capped at 3).
- So the guard checks one sample with no headroom, and the next change to seed 1700's course will trip it again.
- Direction: cap the open offers listed, or set the budget with a stated margin above a bound.

**4. The branch's findings log is out of date after the fixes. AMBER, read.** `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md:370-396`, written at 116db4c, still says:
- "now only the operating budget is paid" (W4 changed this);
- the 1586 start "razes the construction houses themselves … the goods … come from the town backstop" (90cee1f spares them; G1 closes the reserve to houses);
- "28 works are finished by turn 90 / 70" (now 16 by turns 19 and 23);
- the briefing budget is 5,850 (now 6,000);
- reserve purchases pay `CAMPO` (closed for the depot goods by G1).

No entry records the fixes; the fixer's outcome table lives only in a review folder on another branch. Direction: add a dated entry.

**5. Nit, run: a stalled repair is reopened at once and can be abandoned again.** `obras.py:384-385` (REPAIR has no fallback; REBUILD steps down a material at `:389-391`, and thatch cannot step down). In 6 of 8 start-on runs the same building's repair was abandoned 2-4 times; the most was `default` seed 2024, Molino del Río, 4 times. The materials drawn are sunk each time: 158-1,209 pesos a run, by the "paid" figure at abandonment. Direction: after an abandoned repair, wait or rebuild cheaper.

## Acknowledged
- K4: two engines interleaved in one process diverge from a solo run at turn 2 (`fleets`). The same happens on the base, df4497b, with the start off, so it is not the works code.
- K5: the chain respawn path was reached in none of 12 runs, nor in 4 runs where I bankrupted every finisher of a chain.
- K10: `engine.run_turn` grows by about 6 lines in this range (the razed bodega, works materials in step 0b); each commit gives its reason.
- Ruling A4 (player routes bypass the gates): it adds to finding 1, since the player cannot reopen a work.

## Checked and sound
- Mutation table (each defect put back, test files `test_obras` + `test_construction`):

  | Defect | Tests that fail |
  |---|---|
  | W1 old parser | 8 |
  | W1 JSON material passes | 1 |
  | W2 per-good cap | 3 |
  | W3 never abandon | 4 |
  | W3 bankrupt skipped | 1 |
  | W3 no step down | 1 |
  | W3 abandoned new building in service | 1 |
  | W5 property | 1 |
  | W5 engine wages | 1 |
  | W6 cash gate | 1 |
  | W6 pacing | 4 |
  | old depot cap | 1 |
  | no input reserve | 1 |
  | step 0b buys works materials | 1 |
  | `would_pass` always true | 1 |
  | nothing spared | 3 |
  | player pays only the budget | 3 |

  Every defect is caught.
- 90cee1f (producers spared): on both rosters all six makers of the construction goods (sawmill, brick kiln, clay pits, quarry, lime kiln, tile works) and every farm are spared and sound. The configured chains all exist. The drawn buildings split within one of a third: 7/8/8 of 23 on `cartagena_1600`, 13/14/14 of 41 on `default`.
- 7106da7 (stall limit): works done / abandoned on 1700 and 42 are 16/10 and 16/12, as stated. Abandoning moves no money. Largest `flows.unexplained` over all start-on runs: 0.11 (ruling E9 holds).
- 6941648 (depot cap): only fired_brick moves (36 → 40). Golden attribution holds: the 705608d tree reproduces the earlier figures, and head with the old cap gives the earlier figures exactly.
- 05931e5 (budget 5850 → 6000): justified as a change of course, and the per-commit figures in its message reproduce. See finding 3 for its weak side.
- Determinism: one log hash under `PYTHONHASHSEED` 1 and 987 (seed 7, start on, 36 turns). A save at turn 12, with 12 works open and 5 abandonments still to come, loads and runs on equal to the straight run.
- Money: the player → house payment leaves the money stock unchanged. All new constants are in `config.py`. The rule houses' works go through `agent_actions.apply`, and `would_pass` runs the same gates dry.

## Not checked
- The player's page in a browser: `play_server.py` was read, not served.
- The respawn path with an abandoned "new" work, because a respawn could not be made to happen. Read: an abandoned respawn work leaves a house with no building, and the chain counts as dead again, so the next respawn would found another house with fresh capital and a treasury subsidy.
- The Calera's failure (known, left for the next branch) and the `works_solvency` table in the fixer's outcome; the outcome lives outside this branch.
- A live model: only the scripted provider was used.

## Asks
- A player's new building that cannot get its materials: (a) never abandon it, (b) abandon and refund the house's cash to the player, or (c) let the player reopen it?
- The briefing budget: bound it by the briefing's form (cap the open offers listed), or keep measuring one seed with a margin?
- Casas Grandes is still never built. In 12 runs of 100 turns the Governor built only casas_comunes (11-15 each), because the build fund (200 a tier) never reaches 700. Is that intended, or should the fund or the tier order change?

## Next
- Next: Bruno - after finding 1, the player's `net_worth` against the cash in the abandoned building's house (they should agree, or the deed should drop out).
- Next: Danilo - "deed price": the page's price, the player's book value and what the engine charges are now three different numbers.

## State I left
- My scratch subfolder `_crew_scratch/tomas_pr12/` (scripts, outputs, three exported trees) is deleted. `_crew_scratch/` itself is left, empty. It is not git-ignored on `construction-works` (only on `crew`), so it would show as untracked while it holds files.
- `logs/` in the worktree was written by the suite and the mutation runs: `_test_decisions.jsonl`, `cerebro_journal.txt`, a rotated `cerebro_journal_20261204_120810.txt`, and `decisions.jsonl`, last written 12:16. My own probes wrote to `os.devnull`.
- `.pytest_cache/` predates me.
- No git writes; I did not use `merge-tree`. No other agent's files were seen in this worktree.

## About my brief
- The guide points to `clean_room` in `tools/golden.py`; this branch has no such function, so I did its three steps by hand.
- `_crew_scratch/` is git-ignored only on `crew`. On a code branch the scratch shows as untracked.
- The caller's machine-wide instruction to query a code graph before searching does not apply here: this repository has no graph. The guide's "Rules from other projects" covered it.
