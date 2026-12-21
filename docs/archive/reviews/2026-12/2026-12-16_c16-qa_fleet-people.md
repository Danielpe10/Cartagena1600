# c16-qa — branch `fleet-people` (the fleet's people, E42; promotion per head) — 2026-12-16
**Status:** AMBER — all seven claims hold in every case I tried, and no money goes unexplained. But what the visitors buy counts toward the residents' contentment, visitors go on buying after their stake is gone, and three of the claimed connections have no test that fails when they break.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 30 min (17:06 to 17:36).
**Looked at:** commit f64e2b6 on `fleet-people`, base 1bf8a60. The working tree was clean. `origin/main` has since moved to 01a9c14 (vista-3d merges, no file under `c1600/`, `tests/` or `tools/`). A trial merge (`git merge-tree --write-tree origin/main HEAD`) is clean.

## Bottom line
The money is sound. Unexplained money was 0.0 on every turn, in every scenario, seed, save and load I ran, and with the fleet away the turn log is the same as on `main`. Before the pull request, two things need a decision or a fix. First, the residents' contentment is credited with what the visitors bought (F1). Second, once a class's stake is used up, its visitors are paid for from the residents' money (F2). Both are small per turn but run every fleet season. Add tests for `class_shares`, `needs.headcount_ratio` and the engine's fever hook (F3).

## What I ran
All runs used the Docker image `cartagena-game:latest` (Python 3.12), the one the caller named. Each container copied the worktree from a read-only mount and ran on its own disk. Old trees came from `git archive` of 1bf8a60 and da9337d into `_crew_scratch/tomas/`.
- Gate: `build_ontology.py --check` reports the ontology up to date. `ruff check .` passes. `tools/golden.py` reports the golden run unchanged (11 s). `tests/test_fleet_people.py`, `test_live_run_1207.py` and `test_calendar.py`: 33 passed.
- The quick suite with the files in **reverse order** (a plugin in scratch): 660 passed, 2 skipped, 23 deselected, 12 min 53 s. The slow tests (`-m slow`): 23 passed, 3 min 47 s.
- **Fleet away = `main`:** `CALENDAR_FLEET_ODDS = 0`, 30 turns, on `cartagena_1600` seed 1700 and `default` seed 42. 1bf8a60, da9337d and f64e2b6 give identical turn logs once `town.fleet_people` and `town.fleet_stake` are dropped.
- **Money:** 60 turns each on `cartagena_1600` seeds 1700 and 42, `default` seeds 1700 and 7, and `ciudad` seed 3. I also ran the 1586 start (seed 1700, 200 turns) and `NEEDS_DEMAND = True` (8 turns). The worst unexplained figure was 0.0 everywhere. The 8 to 10 landings per run brought 17,920 to 22,400 and sent 743 to 5,915 back out. The stake was never larger than the purse, and the sail was never cut short by the purse.
- **Save and load:** I saved at the end of turn 3 with the fleet ashore, then loaded and ran 9 more turns. The turn logs equal those of an uninterrupted run on `cartagena_1600` seed 1700 and on `default` seed 7 with a player. Two engines interleaved in one process (`cartagena_1600` seed 42 beside `default` seed 1700) give the same log as seed 42 alone, with no unexplained money in either. `PYTHONHASHSEED` 0, 1 and 12345 give the same log hash, with fever odds raised to 0.6 and a second engine alive. Old saves from 1bf8a60, written at turns 3 and 9, load with `force=True` and run through two fleet seasons with no unexplained money.
- **Defects put back** (a plugin in scratch, monkeypatching), each run against `test_fleet_people.py`, `test_class_purses.py` and the golden test: see F3.
- **Re-counts:** the journal's 100-turn figures from the 1600 start (on da9337d and 1bf8a60). The three scorecards against the journal. The committed `where.py` probe re-run at HEAD.

## Findings
**F1 — What the visitors buy counts toward the residents' contentment (run).** `c1600/systems/town.py:913` sizes each class's basket by residents only (`scale = self.population / DEMAND_SCALE_POP`). `:953` then fills that basket from `class_bought`, which since E42 includes what the class's visitors bought with the class's purse. In fleet turns the residents look better fed than they are. I re-ran `update_happiness` with each class's purchases cut to the residents' share of the class's headcount, and compared the rolled contentment. On `cartagena_1600` seed 1700 the version as built is higher by poor +0.02 to +0.07, middle +0.02 to +0.03 and high +0.02 to +0.03 on every fleet turn. On `default` seed 7 the figures are similar. Contentment drives growth, migration and the Cabildo. Reproduce: wrap `Town.update_happiness`. When `fleet_ashore > 0`, run it once on a deepcopy whose `class_bought` and `class_substituted` are multiplied by `population*frac/consumers(c)`, then on the town itself, and diff `strata_happiness`. Breaks: claim 1's "they buy as their class", which stops short of the contentment the class reports. **Direction:** count only the residents' share of a class's purchases in contentment, or ask Daniel whether visitors count.

**F2 — Visitors keep buying after their stake is spent; the residents' money pays (run).** `town.py:260-270`: `fleet_spent` takes the visitors' headcount share of their class's spending off the stake and stops at 0. Their demand stays in the class's demand, and the market spends the whole class purse. I measured the headcount share above the stake left (a spy on `fleet_spent`, 60 turns):

| Run | Paid beyond the stake (from residents' money) | Stake brought |
|---|---|---|
| `cartagena_1600` seed 1700 | 48 | 17,920 |
| `default` seed 1700 | 1,126 | 20,160 |
| `default` seed 7 | 1,936 | 22,400 |
| `ciudad` seed 3 | 5,021 | 22,400 |

The 1586 start (seed 1700, 200 turns) gave 155. Money is conserved; only the stake's meaning is lost. **Direction:** cap the visitors' share of their class's buying at their stake, or record the rule as intended in the plan.

**F3 — Three claimed connections have no test that fails when they break (run).**

| Defect put back | What still passes |
|---|---|
| `class_shares` reads `strata_fracs` (the old way) | Every test in `test_fleet_people.py`. Only the golden test fails, because a script order is refused, not because shares moved |
| `needs.headcount_ratio` counts residents only | Everything, the golden test too. The path is behind `NEEDS_DEMAND = False` |
| The engine draws for fever but never adds the outbreak | All 35 tests in `test_fleet_people.py`, `test_calendar.py` and `test_worldstate.py`, golden included |

The home (direct) demand line (`town.py:1294`) I did not mutate. **Direction:** one test each that lands a fleet and asserts the shares, the needs' headcount and an outbreak in the engine with `FLEET_FEVER_CHANCE = 1`.

**F4 — A save written on a fleet turn by older code counts the fleet twice for the rest of that stay (run).** The old event in the save keeps `demand_mult` 1.8, and on load `engine.py:1861` lands 4,000 people as well. I saved with 1bf8a60 at turn 3 (`cartagena_1600` seed 1700, event active with 1.8), then loaded at HEAD with `force=True`. Turn 4 ran with both the 1.8 and the visitors. A stake for 2 turns landed for a 1-turn stay, and 1,807 of 2,240 sailed back. Money is conserved. This needs `force=True` and only affects that one turn. **Direction:** on load, set an old fleet event's `demand_mult` to 1.0, or leave it as known.

**F5 — A figure in the committed probes and the journal does not reproduce in the 3.12 image (run).** I re-ran `where.py` exactly as committed in `scriptoutputs/eval_fleet_people_probes.md`, at HEAD (1586 start, seed 1700). It matches `where_fleet_perhead.txt` through turn 75, then drifts. At turn 200 the middle purse is 59,801 against 59,941, and 2 houses are bankrupt against 1. The journal (2026-12-16, second entry) quotes 59,941. The scorecard's own seed 1700 figure (2 failed) agrees with my run. The probe file says it ran "with the local interpreter", which on this machine is 3.9. Cause: CANNOT TELL; 3.12's float `sum()` is a likely one. **Direction:** name the interpreter in the probe file, or re-run it in the image the gate uses.

**F6 — Small statements in documents (read).**
- `c1600/sim/config.py:1624`: the inline comment on `STRATA_PROMOTE_FULLNESS` still says "pool must be ≥ 90 % full". The block above it says per head.
- The journal entries quote overall contentment (0.695 / 0.688 / 0.691). They leave out what the scorecards show by class: middle 0.704 → 0.570 → 0.578 and high 0.623 → 0.709 → 0.724. That is the largest movement in the scorecards, and F1 means even the middle's figure is flattered.
- Plan §2 says the briefing line names "for how long". The line built (`events.py:314`) gives the number, the rents and the sailing, but not the stay.
- Daniel's 2026-12-16 ruling on promotion per head is in the journal only; `docs/project/DECISIONS.md` has no line for it.

**F7 — The stake counts as the class's wealth in the demand boost, but not in promotion (read).** `town.py:1105` reads `strata_gold` with the stake in it, so the visitors' silver raises the residents' per-good wealth boost. Promotion (`:459`) leaves the stake out. The effect is small with today's caps (stake at most 1,280 for the poor against a cap of 20,000). **Direction:** pick one reading.

## Acknowledged
- K4: the ledger and the cast are module state. The fleet's flows stayed in their own world with two engines interleaved.
- K3/K11: an old save is a pickle that needs `force=True` (F4 lives inside that).
- K5: the golden run reaches no fleet fever (F3).
- K10: `run_turn` went from 1,016 to 1,013 lines (2 hook lines added, the dead Phase B.1 block removed). It did not grow.

## Checked and sound
- Claim 1: with the fleet away, the turn log is identical to `main`'s. `consumer_fracs` returns `strata_fracs` itself.
- Claim 2: `fleet_land`, `fleet_spent` and `fleet_sail` balance through `EXTERIOR` in every run above.
- Claim 3: rents and the slum index rise with the lodged visitors (tests). Fever is one draw per landing, and none is drawn on top of a running outbreak. `demand_mult` is 1.0. The briefing names 4,000.
- Claim 4: the hooks are in order and in the ontology's `turn_order`. The removed block was a bare `pass`.
- Claim 5: the rule matches the code and the config text. The promoted money moves within the town, and the totals hold. On the 1586 start, seed 1700, the high class reaches its 25% ceiling on turn 132 ("by turn 140" in the journal).
- Claim 6: old saves load with `force=True` and run.
- Claim 7: both test changes are honest. With OFFER 5, the gate refuses at HEAD: Aguirre holds 3.48 cloth at turn 5, against 7.48 on 1bf8a60, and the message is "no tiene 5 de cloth". OFFER 3 passes on both. The old `test_live_run_1207` fails at HEAD on the unsold-output gate ("hay 6 de cloth sin vender ... primero vender"), which is not what that test is about.
- The golden file carries a reason for each move. The journal's 100-turn figures (156,969 → 166,997; 160,048 → 169,500, which I get as 160,047 from rounding; first failure turn 67 → 93) and the scorecard means and counts (19 / 23 / 20 failed) re-count. No new module state. Every new number is in `config.py`.

## Not checked
- The home-demand line (`town.py:1294`) under a defect.
- The probes on Python 3.9: I used the image only, as asked.
- The server and the spectator view: the branch does not touch them.
- The 200-turn, six-seed scorecards were not re-run whole; I re-ran seed 1700 only.

## Asks
- Should the fleet's visitors count toward their class's contentment (now, by accident, they do), or only toward its demand?
- When a class's visitors have spent their stake, should they stop buying, or go on buying from the class's purse as now?

## Next
- Next: Bruno - `town.strata_happiness` against residents' own fill during fleet turns (F1); `EXTERIOR:fleet people land` minus `sail` against the visitors' purchases at prices (F2).
- Next: Danilo - promotion "per head" in the journal and config, with no line in `DECISIONS.md` (F6).

## State I left
- Scratch `_crew_scratch/tomas/` deleted. All containers `qa-fleet-*` removed. They copied the tree and wrote only inside themselves; nothing was written to the worktree's `logs/`.
- `git merge-tree --write-tree` added loose objects and moved no branch.
- The `cartagena-game` container I found running belongs to someone else; I left it.

## About my brief
- The brief's `-p no:cacheprovider` advice stands. The image's user cannot write `/src`, so the container has to copy the tree to `/tmp/src`. The caller's example command mounts the tree writable, which lets test runs write into the worktree.
