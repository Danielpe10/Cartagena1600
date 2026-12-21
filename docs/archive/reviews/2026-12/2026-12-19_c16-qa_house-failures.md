# c16-qa — branch `house-failures` before merge (the owner's draw, the failure probe, the study) — 2026-12-19
**Status:** AMBER — the code's claims hold in every case tried (off is byte-identical to `main`'s run; the carry is deterministic, saved, loaded and balances money), but one sentence of the study is false and the branch needs care in its merge with today's `main`.
**Level:** 3 (asked: none named; `c1600/sim/engine.py` and `c1600/sim/config.py` are level 3). **Round:** 1 on this topic. **Took:** about 25 min (07:35 to 07:50).
**Looked at:** commit `c66c83a` on `house-failures` (three commits over `aac6ffc`); working tree clean before this note.

## Bottom line
The engine change is safe to merge: with `OWNER_DRAW_CARRIES_LOSSES` off the full turn log is identical to `aac6ffc` in five runs (two scenarios, the 1586 start, the ransom, a player), and with it on the carry survives a save and load mid-run and money still balances. Before merging: fix the study's 300-turn sentence (F1), and in the merge with `main` move `tests/test_owner_draw.py` into `tests/core/` (with a third `dirname`) and resolve the `docs/project/DECISIONS.md` conflict at E61 keeping `main`'s test path (F2, F3).

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, scratch in the worktree's `logs/tomas/`.
- Gate: `tools/build_ontology.py --check` → up to date. `tools/golden.py` → unchanged. `tools/test_fast.py --all` (Docker) → 939 passed, 2 skipped, 1 failed (`tests/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, the container-only failure the caller named), 143 s. The same suite in one process with the test files in reverse order (`--workers 1`, files `sort -r`) → the same 939 / 2 / 1, 360 s. `ruff`: not installed in that interpreter (see Not checked).
- `tests/test_owner_draw.py` alone: 4 passed. Under five mutants of `_owner_draws` loaded as a pytest plugin (`-p`, monkeypatch at import): switch ignored → 1 test fails; sign of the loss flipped → 3; carry not cleared once repaid → 1; carry recorded but not subtracted from the gain → 1; half the draw not paid to the stratum when on → 2. Every mutant is caught.
- Off = as before: an export of `aac6ffc` beside the branch, each run hashing every turn log (`json.dumps(sort_keys)`): `cartagena_1600` seed 1700, 60 turns, 1600 start; seed 42, 80 turns, 1586 start; `default` seed 7, 50 turns with a player; `cartagena_1600` seed 1700, 200 turns, 1586 start (3 failures); seed 99, 120 turns, 1586 start with `START_1586_SAME_FOR_ALL` (the ransom open) and a player. Five of five hashes identical, houses' gold identical to 1e-6, unexplained money 0.0.
- On: seed 1700, 200 turns, 1586, a player, under `PYTHONHASHSEED` 1 and 987 → same hash. Seed 99 with the ransom and a player, 120 turns; `default` seed 7 with a player, 100 turns → unexplained 0.0 every turn. Save at turn 25 and load, then to 60 (seed 42, 1586, on) → turn logs 26-60 and every house's carry identical to a straight run; 36 houses carried a loss at the save. Loading that save with the switch off is refused (config differs).
- The study's figures: re-ran `failure_probe.py` with the committed command for `eval_failures_main.md` (18 seeds) and `eval_failures_300.md` (as now) → tables identical to the committed files. Re-ran `econ_scorecard.py --set OWNER_DRAW_CARRIES_LOSSES=True` (no `--write`) → identical to `eval_econ_owner-draw-carry.md`. From the probe's JSON I recomputed §4 (every median, failure count, the 61 / 50 / −41 line, turns 136-197, 40 failures = 25 + 11 + 3 + 1, the Tejars' censos of 175, four sold), §5 (all three columns, see F4, F5), the plantations at turn 300 (median 8, 8, −22) and the mine on seed 1700 without pinned rain (fails turn 77, draw 1,535).
- The probe does not move the run: its seed 1700 run (no pinned rain) ends with the houses' gold and failures of a plain run (210,610.6; 3).
- The water probe's refactor: old and new `water_probe.py --seeds 1700,42 --turns 80 --pin-rain` → identical output.
- Trial merge with `origin/main` (`fc64e47`) by `git merge-tree --write-tree` (it adds loose objects, moves no branch); the merged tree exported to scratch: golden unchanged, ontology up to date, `tests/test_owner_draw.py` + `tests/whole/test_areas.py` + `tests/whole/test_guardrails.py` → 20 passed.
- Personal data: the branch's diff has no home path, Windows user name or e-mail; the three commits carry the GitHub no-reply address.

## Findings
**F1 (AMBER, run) — a false sentence in the study.** `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md:42`: "By turn 300 (six seeds) failures are 5.0 a seed: the four building-material houses fail in four to six of six seeds each". In the run it cites (as now, `eval_failures_300.md`, first section) the Tejar fails in 2 of 6 seeds (7, 99); Aserradero 5, Calera 6, Horno 4. "Four to six of six" is the run with losses carried forward (4, 5, 6, 6). Reproduce: `awk '/^## Losses carried/{exit} /^\| [0-9]+ \| [A-Z]/' scriptoutputs/eval_failures_300.md | awk -F'|' '{print $3}' | sort | uniq -c`. Breaks: a number in a document. Direction: "two to six", or give each house's count.

**F2 (AMBER, read; trial merge run) — the new test file lands at the root of `tests/` after the merge.** `main` (`fc64e47`, pull request 111) files tests by area and `tests/README.md` says "A new test file goes in its area's folder"; this branch was cut before that and adds `tests/test_owner_draw.py`. In the merged tree it is the only test file at `tests/` root; no test enforces the rule, so it passes unnoticed. Moved to `tests/core/`, its `ROOT = dirname(dirname(...))` (`tests/test_owner_draw.py:8`) must take a third `dirname`, as `tests/core/test_aguada.py:11` on `main` does. The journal's new entry cites `tests/test_owner_draw.py`. Direction: move it in the merge, fix `ROOT` and the citation.

**F3 (AMBER, run) — `docs/project/DECISIONS.md` conflicts with `main` at E61.** `git merge-tree --write-tree HEAD origin/main` → CONFLICT at line 76. The branch says "Built (pull request 110, on `main`) … accepted, E63 … `tests/test_aguada.py`"; `main` says "Built on branch `aguada` … `tests/core/test_aguada.py`". Taking either side whole leaves a false line (a stale status or a path that no longer exists). Direction: the branch's status with `main`'s path.

**F4 (low, run) — §5's "No draw at all" column has no committed command or output, and is not quite no draw.** `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md:50-60`. I reproduced it exactly with `--set AGENT_PROFIT_HIGH_FRAC=0.0` (six seeds, 200 turns, pinned rain), but under that setting the cistern-only houses still draw 85% (`agua.profit_draw_frac` returns `max(AGENT_PROFIT_HIGH_FRAC, ALJIBE_PROFIT_DRAW)`, `c1600/systems/agua.py:208-209`). Direction: give the command in the study and say "no draw (cistern houses excepted)", or add the run to `scriptoutputs/`.

**F5 (low, run) — §4 and §5 do not say what their figures are taken over.** §4's changes are over the copies that did not fail (it says so) and its "Gold at start" is the median start over 18 seeds (Vega de Torquemada starts between 1,987 and 3,741; the column says 3,446); §5's medians are over all copies, failed ones included (its "draw as now" Flamenca −1,384 is all six copies; survivors only give −443). A reader comparing §4 (Flamenca −759) with §5 cannot tell why. Direction: one word in each header ("median start"; "all copies").

**F6 (low, run) — the scorecard is stamped with a commit that lacks the switch.** `scriptoutputs/eval_econ_owner-draw-carry.md:3` says "commit `c0ce051`" for a run with `OWNER_DRAW_CARRIES_LOSSES=True`; the switch arrived in `4a1a826`. The figures do reproduce on `c66c83a`. `tools/econ_scorecard.py:141` stamps `HEAD` even with uncommitted changes. Direction: restamp, or let the tool mark a dirty tree.

**F7 (low, run) — `failure_probe.one()` leaves its patches in the process.** `tools/failure_probe.py:56-66`: `base.Agent.__setattr__` is replaced and never put back; `--pin-rain` leaves `agua.WaterBook.step` patched (`tools/water_probe.py:51`); `--set` and `START_1586_THIRDS` stay on `config`. Reproduce: import `failure_probe`, call `one(1700, 3, "1586", "cartagena_1600", "OWNER_DRAW_CARRIES_LOSSES=True", True)`, then `base.Agent.__setattr__ is <saved original>` → False, `WaterBook.step` → not restored, the switch → True. Harmless today: `main()` runs each seed in its own process and no test or tool imports the module. Direction: restore in a `finally`, or say "one process per call" in the docstring.

**F8 (low, read) — the ruling asked in §8.1 quotes only turn 200.** "failures by turn 200 go from 1.17 to 0" (`STUDY…:104`); the study's own 300-turn run with the switch on still has 3.5 failures a seed (all building-material houses; `eval_failures_300.md:126`). The journal says it; §8, where Daniel reads the ask, does not. Direction: add the 300-turn figure to §8.1.

## Acknowledged
- K3 (a save is a pickle): the carry rides in it as a house attribute; nothing new.
- K10 (`run_turn` long): this branch shortens it by nine lines.

## Checked and sound
- `_owner_draws` with the switch off: same agents (`solvent_agents`), same order, same `_agua.profit_draw_frac`, the same module `ledger` (no local of that name in `run_turn`), called at the same place after `_rescate.collect`; the ontology's `turn_order` gained `engine._owner_draws` and the check passes.
- `draw_loss_carry` is a house attribute, pickled with the world: it needs no line in `worldstate._collect_module_state` (that list is for module state). The config switch is in the save's config, so a world saved with it on will not load with it off.
- The money invariant with the switch on: unexplained 0.0 in every turn of every run above; the test's per-draw check (draw = what the high stratum is owed) holds.
- The probe attributes without perturbing; agents are removed from `sim.agents` only on the player's path (`engine.py:950`), so its `id()` keys cannot be reused in a rule run.
- The journal's figures for the switch (1.17 → 0.00, 0.696 → 0.704, poor/high, 0.380 → 0.355, 0.454 → 0.498, 5.0 → 3.5 at turn 300) match the outputs.
- `CLAUDE.md`'s one changed line names the study, which exists.

## Not checked
- `ruff check .`: not installed in the named interpreter (I install nothing). No pull request yet, so no GitHub check to read; CI runs the lint.
- The two tracers' notes line by line: only spot checks (the mine's draw 1,535 matches; its outgoings come to 9,706 in my probe run against the note's 9,716, storage and bodega fees 7,183 against 7,177: within 0.2%, the tracer's own count).
- Pinned-rain runs on the `default` scenario or the 1600 start (the study says it ran only `cartagena_1600` with the 1586 start).

## Asks
- If Daniel turns the switch on: should every fall in gold count as a loss to carry (a loan or censo repaid, a building bought, the ransom paid), or only an operating loss? And should the carry decay? As built it never does: on seed 1700, 200 turns, 28 of 48 houses end the run still carrying one. Options: as built; operating losses only; a carry that decays.

## Next
- Next: Bruno - the high stratum's "house profits" with the switch on against the scorecard's 0.740 → 0.679 contentment for the high stratum, if the switch is to be ruled on.

## State I left
- Scratch in `logs/tomas/` (git-ignored; an export of `aac6ffc`, the trial merge tree, probe JSON, pytest base folders): deleted at the end. Nothing else written except this note (not committed).
- `git merge-tree --write-tree` added loose objects to the repository; no branch moved.
- The Docker runs removed their containers (none left).
- Seen and left: the author's working files in `logs/` (`_fp_*.json`, `_fp_*.md`, `_card_carry.txt`, `_drift.py` and others), git-ignored.

## About my brief
- The caller asked for scratch in `logs/` (this machine's rules) where the guide says `_crew_scratch/<name>/`; I followed the caller. The guide could name `logs/<name>/` as the fallback for machines like this one.
- `pytest --basetemp=<scratch>` keeps `tmp_path` tests off the machine's temp folder; worth a line in the guide.
