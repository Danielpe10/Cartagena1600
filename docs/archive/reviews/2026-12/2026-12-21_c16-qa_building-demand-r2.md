# c16-qa — building demand, rulings E72-E74, re-check after the fixes (da1f707, 9209ef3) — 2026-12-21
**Status:** AMBER. The gate passes and the money balances. Round 1's RED is fixed. Two things are still weak. The shops build a new shop with the materials meant for the repairs they owe, so about 85 shops fall in 300 turns. And one of round 1's seven missed defects still passes the new tests.
**Level:** 3 (asked: none named; `c1600/systems/`, `c1600/sim/`, `c1600/houses/base.py` and `tests/golden/` reach 3). **Round:** 2 on this topic. **Took:** about 16 min (10:16 to 10:32).
**Looked at:** commit 9209ef3 on `building-demand` (pushed; no pull request, so there is no GitHub check to read), in the worktree `<Projects>\c16-building`. The working tree is clean. What the branch adds over main: `git diff fda93b7..9209ef3`.

## Bottom line
- **Mergeable as far as the gate and the money go.**
  - Container: 1 failed, 1041 passed. The one failure is the git-state test, which fails only because the container has no `.git`, as in round 1.
  - Host and container give the same golden run, and lint passes.
  - The balance held to 4e-10 in 13 runs of 300 turns, with the repairs capped at 3.
- **Before merging, decide on the shops.** "The repairs first" holds only when the store holds the whole backlog. Otherwise a new shop takes the materials, the backlog passes 4 bills and a shop falls. In memory, with the repairs truly first, seed 7 loses 49 shops instead of 84 and ends with 104 standing instead of 88.
- **The purse-share test does not bind.** It passes with `TIENDAS_PURSE_SHARE` ignored, so only the golden run catches that defect.

## What I ran
Everything used the interpreter the caller named, with `PYTHONUTF8=1`. Scratch went in the worktree's `logs/_tomas/` (now deleted). Runs used `golden.clean_room()`. "1586" means `START_1586_THIRDS` on; "pinned" means `water_probe.pin_rain_of(seed)`, as the author's probes do.
- **The gate.**
  - `build_ontology.py --check`: up to date, and `engine_holds` now lists `tiendas`.
  - `tools/golden.py`: "golden run unchanged" on the host. Inside `cartagena-game:latest` it gives the same result, and `ruff check .` passes there.
  - `tools/test_fast.py --all` (6 processes): 1 failed, 1041 passed, 4 skipped, 136 s.
  - The same in reverse file order with `--workers 1`: the same result, 331 s. Nothing depends on order.
  - Locally, `test_construction.py`, `test_ontology.py`, `test_run_log.py` and `test_building_demand.py` together: 59 passed.
- **Round 1's reproductions first.**
  - The 7 failing tests now pass.
  - The repair churn (finding 2), seed 7, 1586 start, 300 turns: 101 opened, 84 done, 14 stalled, never more than 3 open. Round 1 had 464 opened, 26 done and 408 abandoned. Pinned, the counts are exactly the journal's 112 / 96 / 13.
  - The 14 mutants of round 1, rebuilt as a pytest plugin, plus 16 new ones for the fixes, run against `tests/core/test_building_demand.py` (25 tests): 23 of the 30 are caught. See finding 2.
- **Long runs, 300 turns each.** I tracked the per-turn balance, `unexplained`, the treasury, repairs opened, done and stalled, shops built and ruined, and housing lost.
  - `cartagena_1600`, 1586 start: seeds 7, 42 and 1700 unpinned; 7, 11, 99 and 123 pinned.
  - `cartagena_1600`, 1600 start: seeds 42 and 1700, plus 42 pinned.
  - `default` (56 houses): seed 42 at 1600 unpinned, seed 42 at 1586 pinned, seed 1700 at 1600 pinned.
  - The same probe on an export of 063b02e (round 1's code), for comparison.
- **The author's measures, re-run.** `failure_probe.py` (6 seeds, pinned, 200 and 300 turns) reproduces `eval_failures_building.md` and `eval_failures_building_300.md` exactly. `econ_scorecard.py --label building`, without `--write`, gives the same table as `eval_econ_building.md`.
- **Save and load.** Seed 7, 1586 start, saved at turn 150 with 3 repairs open, two stretches waiting on `repair_after`, a shop under way and materials in store. Loaded under another `PYTHONHASHSEED` and run 30 turns, it gives the same turn-log digests as the run that never stopped.
- **Windows against Linux.** The per-turn digests of seed 7 (1586 start, 300 turns) on the host and in the container are the same except at turns 142 and 237 (see finding 6). With `base.py`'s 1e-9 filter put back to `> 0` in the container, the golden run moves (+472 characters in the scripted run). The new fix is what keeps it still.

## Round 1's findings
| # | Then | Now |
|---|---|---|
| 1 | RED, the gate fails | **Fixed.** The construction tests set `HOUSING_WEAR_RATE` to 0, `sim.tiendas` is made in `SimEngine.__init__` and the ontology lists it. Wear still runs before the build (`governor.py:859`). With it moved after the build (in memory), seed 7 pinned loses 24,972 places against 10,512. That is the journal's direction; it says about 28,000 |
| 2 | AMBER, the wall's repairs churn | **Fixed.** At most 3 open, the most overdue first, a treasury check and an 8-turn wait, each with a test. Across the 13 runs: 3 open at most, 0 to 22 stalled, and the treasury's lowest point after turn 40 was 778 to 1,191. The floor check is loose, see finding 3 |
| 3 | AMBER, the tests miss 7 variants | **Changed: 6 fixed, 1 still open** (finding 2) |
| 4 | AMBER, builders unpaid | **Fixed.** The shop waits; `test_no_shop_stands_with_its_builders_unpaid` |
| 5 | AMBER, wear draws for nothing | **Fixed.** Every good is drawn at the scarcest one's ratio, and lost places come off the town's own houses first, then off `built_structures` with their maintenance. A side effect is finding 5 |
| 6 | AMBER, 24 stretches | **Fixed** in the documents and comments. `MAP_1586.md` now says 48, and `spectate.html:1516` reads `wall.total`. `ashes_view.py:290` is recorded as open in the journal and `docs/core/STATE.md` |
| 7 | Minor, the shops escape a guild's floor | **Open**, recorded (journal, STATE) |
| 8 | Minor, the player's leftovers | **Open**, recorded |
| 9 | Minor, no "high" key | **Fixed**, with a test |

## Findings
1. **AMBER, a new shop takes the materials owed for repairs, and the shops churn (run).**
   - **Where.**
     - `tiendas.py:121` mends only the whole backlog at once: `_use(bk, bk.owed)`.
     - `tiendas.py:126` then builds a new shop from a store that cannot cover the backlog but can cover one bill.
     - The backlog keeps growing by 0.01 of a bill per shop per turn. Past 4 bills a shop falls (`:137`), and a fall takes off only 1 bill, so the next fall comes soon.
   - **Seed 42, 1600 start, unpinned.** In turn 135 the shops owed 2.55 bills and held 4 brick. A shop stood and the debt rose to 3.40. In 46 of 300 turns a shop stood while repairs were owed.
   - **Ruins per 300 turns.** 84 to 95 on the `cartagena_1600` seeds, against 51 and 71 on round 1's code (same seeds, unpinned).
   - **Shops standing at the end.** 83 to 103, where the journal of round 1 had about 125.
   - **With the new-shop loop gated on `bk.owed <= 0` (in memory, pinned):**

     | Run | Ruins (as built → gated) | Shops at the end (as built → gated) |
     |---|---|---|
     | Seed 7, 1586 start | 84 → 49 | 88 → 104 |
     | Seed 42, 1600 start | 95 → 55 | 94 → 108 |

   - **The reserve still swallows the budget.** In 53 of 300 turns on seed 42 (1600 start) and 61 on seed 7 (1586 start), the builders' reserve `pay * (owed + building)` (`:116`) is the whole budget, so no materials are bought that turn. The fix's claim that the reserve "no longer swallows the budget" holds only when the high purse is large.
   - **Reproduce:**
     - Wrap `tiendas.step` and record `owed`, `built` and `ruined` before and after it.
     - Run `SimEngine(seed=42, scenario="cartagena_1600")` for 300 turns.
     - Count the turns where `built` rose while `owed` stayed above 0.
   - **Breaks:** the code's own comment "the repairs first", and E73's "mend them".
   - **Direction:** mend part of the backlog with what the store holds, or start no new shop while repairs are owed.

2. **AMBER, the purse-share test does not bind (run).**
   - Mutant `t_share` (`* float(config.TIENDAS_PURSE_SHARE)` replaced by `* 1.0` in `tiendas.step`) passes all 25 tests in `test_building_demand.py`. Only `test_worldstate.py::test_golden_run_has_not_moved` catches it.
   - `test_the_purse_share_holds_materials_and_builders_together` (line 198) spends about 21 of a 100 budget, so the cap never binds.
   - Five more mutants pass the file:
     - removing the builders' reserve (`reserve = 0.0`) is caught only by the golden run;
     - removing the wear's call from `Governor.act`, or moving it after the build (`governor.py:859`), is caught only by the golden run, because the file calls `_housing_wear` directly and the construction tests switch wear off;
     - removing the repairs' pay check at `:121` is caught by nothing (in practice that check never binds);
     - removing the cap `lost <= housing_capacity` is caught by nothing (an edge case).
   - A sixth, the old rule of starting one shop a turn, also passes. It is a design variant, not a defect.
   - The other 23 mutants each fail a test in the file. Round 1's six (inventory cap, bankrupt seller, offer shrinks, a stalled repair dropped, a wall with no `repairs`, `_ruin_owed` carried) are among them.
   - **Reproduce:** a plugin module that, on import, takes `inspect.getsource` of the function, replaces the one line, `exec`s it in the module's namespace and sets it back. Load it with `-p` and `PYTHONPATH` set to its folder.
   - **Direction:** a purse small enough that the share binds (for example, ask 30 with a purse of 1,000), and a case with materials in store for exactly one bill while repairs are owed.

3. **Minor, the repairs' treasury check counts one repair, not the repairs opened that turn (run).**
   - `muralla.py:382` tests `treasury < cost + floor` without lowering the treasury by what it has already opened.
   - With the treasury at 454 (one repair, 152, over the floor, 300), three repairs open in one turn, with a combined cost of 458.
   - It also leaves out `self.owed()`, which `_cry` counts.
   - In the runs the Crown's buying (10% of the treasury a turn) kept the treasury above 778 after turn 40. So it bends the stated rule rather than breaking the floor.
   - **Direction:** count the cost of the repairs open, and of those opened this turn, against the treasury.

4. **Minor, two comments now say the opposite of the code (read).**
   - `tests/core/test_construction.py:154`: "The dwellings' wear (E72), which draws from the depot after the build". The wear runs before the build.
   - `tiendas.py:10` says "up to TIENDAS_NEW_PER_TURN new ones are started". It is now the number under way at once.
   - `tiendas.py:15` puts the purse share on the materials alone. It now covers the materials and the builders together.
   - The journal (`ECONOMY_JOURNAL.md:1015`) says of seed 7 that "the treasury never [fell] under about 1,000". It fell to 246 at turn 5, and from turn 41 its lowest is 922. This is true only once the wall's repairs begin.

5. **Minor, the wear now changes old turn logs after the fact (run).**
   - `governor.py:1074` lowers `s["capacity"]` and `s["maintenance"]` in place.
   - `Governor.snapshot` (`:1114`) logs `list(self.built_structures)`, a shallow copy, so every earlier `turn_log["governor"]["built_structures"]` shares those dicts.
   - Reproduce:
     - Append a structure of the whole capacity.
     - Run a turn, then call `_housing_wear` with an empty depot.
     - The turn's log now shows capacity 9,405.0 and maintenance 4.95, where it was written as 9,500 and 5.0.
   - It is reached only when the loss goes past the town's own houses. None of my 13 runs reached it. With wear moved after the build, 60 turns' logs changed.
   - `run_record` writes each turn as it ends, so a recorded run and `engine.log` (the report) would disagree.
   - **Direction:** copy each dict in the snapshot, or replace the dict instead of editing it.

6. **Minor, outside the change: the turn log still differs between Windows and Linux in its last digits (run).**
   - Seed 7 (1586 start): at turns 142 and 237 only, `tariff_revenue.bread` is 2.9250703526007555 on the host and 2.92507035260074 in the container. The run does not diverge.
   - The golden run counts the log's characters, so a residue like this inside its 40 turns would move it again on one platform only. That is the class of problem 9209ef3 fixed for one key.
   - **Direction:** round the log's floats, or have the golden run not count characters of unrounded floats.

## Acknowledged
- K3: a save is a pickle.
- K10: `engine.run_turn` grows by the one `tiendas.step` line noted in round 1, nothing more.

## Checked and sound
- **Money.**
  - In all 13 runs of 300 turns, the change in money stock less the net outside flow was under 4e-10 a turn, and `unexplained` was 0.0. The high purse's lowest was 168.
  - The shops' spending (materials and builders) cannot exceed the budget: `spent ≤ budget − reserve` and `labour ≤ budget − spent`. With a purse of 0 or less nothing moves, and nothing is debited.
- **Wear before the build, with the Governor's build loop.**
  - The build reads `pop / capacity` after the loss and draws only what the wear left. Capacity ended at or above population in every run, and never went negative.
  - Slum decay (`engine.py:2556`) is the other writer of `housing_capacity`. It can leave `built_structures` larger than the capacity. Then the "own" houses are 0 and the loss comes off the Governor's buildings, as documented.
- **Repairs.** The most-overdue order, the cap, the retry and the old-wall default each have a test that fails when its line is removed. Save and load carry `repair_after` and open repairs (see What I ran).
- **Documents.** The E72-E74 rows match the code and config (3 open, 8 turns, the share, the purse share with builders). The journal's seed-7 figures (112/96/13, 88 shops, about 10,500 places) are exact when pinned. The golden file's history names the three moves.

## Not checked
- The spectator view in a browser.
- A save from before E74 loaded with `force=True`; round 1 did this. The fix adds only fields read with `.get` and `getattr`.

## Asks
- Shops: when the store cannot cover the whole repair backlog, should the well-off mend part of it, stop starting new shops, or build as now and accept about 85 ruins in 300 turns?

## Next
- Next: Bruno - `turn_log["tiendas"]["shops"]` over 300 turns against the town's target of one shop for 200 people (seed 7, 1586 start, pinned): 88 standing against 125 wanted.

## State I left
- The scratch folder `logs/_tomas/` in the worktree is deleted. It held the probes, the mutation plugin, an export of 063b02e, a 1586 save and turn dumps.
- Three `test_fast` containers and four `docker run --rm` containers ran and removed themselves.
- The first mutation run may have written `tests/core/__pycache__/` (git-ignored); I left it.
- No tracked file was changed. The scorecard and the probes were run without `--write`.
- The worktree's `logs/` holds other files I did not make (`_bld.py`, `_build.py`, `_churn.py` and others, and a `__pycache__`), from the author's session. I left them.

## About my brief
- The caller's scratch place (the worktree's `logs/`) differs from the guide's `_crew_scratch/tomas/`. I followed the caller, as in round 1.
- Lint is run in the image, since the named interpreter has no `ruff`.
