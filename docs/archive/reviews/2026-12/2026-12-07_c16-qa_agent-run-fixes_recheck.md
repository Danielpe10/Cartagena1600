# c16-qa — re-check of branch `agent-run-fixes` after the fixes to my RED note — 2026-12-07
**Status:** AMBER — the RED is fixed (the seat's plaza gives no orders again, `test_seat.py` passes) and every claim holds in the cases I ran, but the new step-lock test does not catch the lock being removed on this machine, and one line of `docs/agents/AGENTS_AND_WORLD.md` now says "not changed" about what this branch changed.
**Looked at:** commit dbdfdb7 on `origin/agent-run-fixes` (two commits over 1d89dc8), exported with `git archive`; main working tree not touched.

## Bottom line
Mergeable once two small things are done: make the step-lock test independent of how long `order_help` takes (it passes with the lock removed here because the call takes about 0.5 s, the same as the test's wait), and fix the stale "Open, not changed" line about Taller Moreau's hands. `hold_cast_hands` does what it says. It costs a cast that gives no HIRE a lot: with no orders, seven cast houses end 40 turns with 10,037 pesos held against 19,315 not held. That follows from Daniel's ruling, and it should be known before the next live run.

## What I ran
The interpreter the caller named (Python 3.9, `PYTHONUTF8=1`), in the exported tree, no `.env`, no key, no network. Scenario `cartagena_1600`, seed 1700, `START_1586_THIRDS` for the probes.
- `tools/build_ontology.py --check`: up to date (7 s). `tools/golden.py`: **unchanged** (6 s).
- `tests/test_live_run_1207.py tests/test_seat.py tests/test_worldstate.py`: 23 passed (94 s). The fast suite was not run again (caller's instruction; author's run on dbdfdb7: 444 passed).
- `tests/test_live_run_1207.py` holds **8** tests, not 9 as the hand-off said.
- Defects put back in memory with pytest plugins (`-p tomas_defect`, `-p tomas_defect2`), each against `test_live_run_1207.py`: see the table under earlier finding 4.
- Probes: `seat_plaza.py` (five sealed seat turns, `seat_play.main(["--new","--quiet-town","--turns","8"], serve=False)`); `ruin_re.py` (`orders_open` and `HIRE 4` for the three ruined houses at turn 3); `hold_probe.py` (the live run's seven cast houses, Governor left out, 40 turns, `expire` then `run_turn` with no orders, three modes: held, hold switched off, two houses leave the cast at turn 20); `nolock_time.py` (how long `order_help` takes).
- Read-only: `turns.jsonl` of the live runs `20261207_142358` and `20261207_130809` in `logs/runs/`.

## Earlier findings
1. **RED, the plaza wired: fixed (run).** Seat probe: `plaza on_action None, typed False, applied 0, rejected 0`. `test_seat.py` passes (inside the 23 above).
2. **HIRE offered into a ruin: fixed (run).** Obraje de Getsemaní and Secadero Bermúdez get no HIRE line. Compañía de Algodón's `where` is `["farm","workshop"]` (its razed mill is left out). `HIRE 4` into a ruin with a rebuild open is refused with "...hasta que acabe la obra abierta (4 vueltas)" (earlier 6c, fixed too). What is left: an all-ruin house with no hands is still offered `FIRE 2` into the ruin. That is harmless and Low.
3. **`CEREBRO_ACTIONS=0`: fixed (run).** Covered by a test that fails with the defect put back.
4. **Weak tests: changed.**

| defect put back | result |
|---|---|
| hooks not wrapped in `_step_lock` | **8 passed: not caught** |
| re-wire leaves hooks on the first simulation | 1 failed: caught |
| ruin gate removed | 1 failed: caught |
| `hold_cast_hands` a no-op | 1 failed: caught |
| razed rows offered HIRE again | 1 failed: caught |
| `_wire` ignores `actions_enabled` | 1 failed: caught |

   The step-lock test (`test_live_run_1207.py:120-128`) asserts that `order_help` has not finished within 0.5 s while the lock is held. Here `order_help` takes 0.48 to 0.60 s with no lock at all (`nolock_time.py`), so the assertion also holds without the lock. It would catch the defect only on a faster machine. See new finding A.
5. **"23 of the 38": fixed** (now 24). **7, `_wire` not guarded: fixed (read)** (`_wire_lock`, checked again inside the lock).
6. **Low items:** the ruin refusal now names the open work (fixed). The record still keeps the kind that was asked for (still open, Low).

## New findings

**A. AMBER (run). The step-lock test depends on timing and passes with the lock removed.** `tests/test_live_run_1207.py:125-126`. Reproduce: with `PYTHONPATH` set to my plugins folder, `TOMAS_DEFECT=nolock python -m pytest tests/test_live_run_1207.py -p tomas_defect -p no:cacheprovider` gives 8 passed. Breaks: the claim that the test holds the step lock. Direction: inside the hook, record whether the wrapped function was entered while the lock was held (for example, patch `agent_actions.orders_open` to set an event) rather than timing the whole call.

**B. AMBER (read + run). A stale line in the document.** `docs/agents/AGENTS_AND_WORLD.md:415`: "Open, not changed: ... Taller Moreau's hands went 3 -> 21 by the house rule while ...". This branch changes exactly that (`hold_cast_hands`, the bullet at :410-414). The figures elsewhere in the new text agree with the second live run's record (cotton mill 3 -> 24, bakery 3 -> 21 at turn 40, `player_worker_target` None throughout). Direction: move Taller Moreau's hands out of the "not changed" list, or say they are fixed by the bullet above.

**C. Low (run). A hold outlives the cast.** `agent_actions.py:1045-1059`. A house that leaves `PERSISTENT_HOUSES` keeps its held head-count and its `_overrides` entry (expiry 10^9) for good, so the rule never hires for it again. In `hold_probe.py leave`, Taller Moreau and Panadería La Hogaza leave at turn 20 and are still at 3 hands with target 3 at turn 40; "rule houses with a target: [both]". A non-cast HOLD from that house would lift it (`:646-652`). Every persistent order already behaves this way, and no host changes the cast of a running world today (`seat_desk` sets it at the start). Direction: lift the `("workers","")` hold of houses no longer in the cast inside `hold_cast_hands`, or say that the cast is fixed for a world.

**D. Low (read + run). The prompt line "Nobody is hired or dismissed in your house unless you order it"** (`cerebro_cartagena.py:1081-1082`) is false in three cases:
- an empty works takes its first crew by the rule;
- a building that is razed loses its hands (`casa.py:276`);
- the building takes them back up to the held figure, unordered, when it is rebuilt (the target survives the ruin).

The effect is small: none of these is an order the model could have given or refused. Direction: "apart from a new works' first crew and a ruin", or leave it as is.

**E. Low (read).** `agent_actions.py:1055`: the `if` condition runs over one line with about 20 spaces in the middle (`... is None                     and int(b.workers) > 0:`), which looks like a joined line. It is valid Python, but it reads badly.

## What `hold_cast_hands` does (run: `hold_probe.py`, 40 turns, seven cast houses, no orders)
| house | gold held | gold not held | hands held / not held |
|---|---|---|---|
| Cañaveral de Ríos | 2,384 | 2,924 | 20 / 15 |
| Taller Moreau | 944 | 866 | 3 / 24 |
| Casa Aguirre | 1,766 | 6,964 | 3 / 24 |
| Obraje de Getsemaní | 1,407 | 1,429 | 0 / 0 (ruin) |
| Panadería La Hogaza | 1,427 | 2,250 | 3 / 6 |
| Compañía de Algodón | 1,107 | 4,179 | 7+3 / 6+21 |
| Aserradero del Río | 1,002 | 703 | 3 / 6 |

Sum: 10,037 held against 19,315 not held. City `money_stock` at turn 40: 59,022 against 64,974. 0 bankrupt in both. Largest unexplained flow 0.0 in all three modes.
- Hands held while idle (a building with hands and nothing made in the turn): 138 hand-turns held against 345 not held. Holding does not leave more idle hands than the rule did.
- Can the agent see idle hands so it can FIRE? On the typed path, yes (read): the buildings table gives made, on hand and enough_for per building, and the options table projects FIRE. On the text path, only indirectly: Labour, Sold, In store, and the memory note "no <input>" (`cerebro_cartagena.py:1394`). CANNOT TELL how a model reads it.
- Ruin (read + run): a razed held building is skipped by `decide_hiring` (`casa.py:291-311`) and zeroed at `:276`, so no wages are paid in the ruin. The target stays, and the hands come back to it on rebuild.
- Bankrupt: no new hold. Old entries stay, which does no harm because `decide_hiring` returns early for a bankrupt house.
- Seat (run): Casa Aguirre is held at 3 from turn 1 (`('workers','',(3.0,10^9))`). This agrees with `seat_desk.py:65` "the rules stand aside for this seat", and the desk offers HIRE/FIRE. I judge it right for the seat.
- Options projection (read): the clone copies `player_worker_target`, so the "change nothing" row holds the same hands as the real turn. The clone never calls `expire`, so an empty works can grow past its first crew within the projection's horizon and not in the real game. This is a small difference for a rare case.
- Hosts that never call `expire`: the game page's `/turn` (`play_server.py:5221-5233`), `agent_trial` with no brain (the control run), `econ_ledger`, `skill_effect`, `works_solvency`. None of these runs a cast except the game page started with `CEREBRO_CAST` and driven by `/turn` rather than `/spectate`. That case had no expiry either before this branch.
- `tools/agent_eval.py`: not run (time); it goes through `agent_trial.run`, which calls `expire` when a brain is present.

## Golden
`tools/golden.py` reports unchanged on the exported tree. Only the scripted run (cast of two) moved, and a reason was added. Restoring the two rule runs' figures by hand is sound. Those runs have an empty cast (`clean_room`), so `hold_cast_hands` cannot touch them. The restored values pass the check here, and the 0.001 on `log.residencia.abs` is inside `REL = 1e-6`. The file does say "Do not edit by hand"; the reason entry could mention the restore. Whether Python 3.12 on GitHub reproduces the scripted figures that 3.9 wrote: CANNOT TELL here; the PR check will say.

## Acknowledged
- K4: the cast and the order table live in modules (my probes reset them by hand).
- K10: no growth of `engine.run_turn`, `play_server.py` or `build_html`.

## Checked and sound
- House invariants on the changed lines: no money moved, no new constant (10^9 is the existing persistent expiry), no random draw, the ontology not hand-edited.
- Save and load keep the hold (`test_worldstate.py`, passed). Iteration is over `sim.agents` in list order, so it is deterministic.

## Not checked
- The full fast and slow suites, and a reverse-order run (caller's instruction: the author's run and the PR check cover them).
- `tools/agent_eval.py` and a real model (cost).
- The document's control-run figures (17,316 / 17,464 pesos; "kept 6"): the control run's record is not named, so I cannot re-count them.

## Asks
- Should a cast house that never orders HIRE stay at its first crew for the whole game (now: yes; it cost the seven houses about 9,300 pesos in 40 turns with no orders), or should the hold apply only after the house's first head-count order?

## Next
- Next: Bruno - the cast's gold, rule run against held run (10,037 / 19,315 at turn 40, `hold_probe.py`), against the document's control run (17,316).

## State I left
The scratch folder is the caller's, outside the repository. In it: the exported tree `re/`, the probes `hold_probe.py`, `ruin_re.py` and `nolock_time.py`, the plugin `tomas_defect2.py`, and the seat probe's output in `out/seat_re/` (journal, world, desk, jsonl). Older subfolders left as they were. Nothing was written to the main working tree, its branch or `logs/` (read only). No server, no background process.

## About my brief
The guide puts scratch and notes inside `_crew_scratch/`; the caller moved both to a temp folder, and I followed the caller. The earlier note's placeholders RESULT_REV and STATE_LEFT, on the branch, are still unfilled. They should be filled or removed before merge (the reverse-order run was never completed).
