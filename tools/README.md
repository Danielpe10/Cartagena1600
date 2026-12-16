# tools/ — scripts people run

Never imported by the game. Each script says how to run it in its header; run them from the repository root, which they put on `sys.path` to import `c1600`.

| Script | For |
|---|---|
| `golden.py` | The golden run: check, or `--update "why"` |
| `review_rounds.py` | Counts the review rounds on each topic from the notes in `docs/reviews/`, how each ended, and marks a topic at its third round (`docs/DECISIONS.md` C15) |
| `test_fast.py` | The test suite on Python 3.12 across several processors, in a throwaway container of the game's Docker image; tests the worktree as it is on disk and writes nothing to it. For a machine where the suite is slow |
| `live_run.ps1` | A live watched run from PowerShell: provider, cast (eight by default, ruling A20), turns, spend ceiling and seconds a turn (`-Speed`, 25) as parameters; reads the key from `.env` |
| `full_run.ps1`, `full_run_drive.py` | A full live run that can be left alone: opens the server through `live_run.ps1` in a second window and steps the run itself to the last turn (100 by default, spend ceiling 10 USD, ruling A27), whether or not the browser tab is on screen; one line a turn; asks Windows not to sleep |
| `agent_cases.py` | One decision asked many times in a frozen moment, previewed through the gates and counted against the case's rules; the cases are in `tests/agent_cases/` (writes `scriptoutputs/agent_cases_*.md`) |
| `agent_trial.py`, `agent_eval.py` | A cast trial (writes `scriptoutputs/run_report_*.md`) and the score sheet over seeds |
| `econ_ledger.py`, `works_solvency.py`, `skill_effect.py`, `politics_count.py`, `staples_probe.py`, `econ_scorecard.py`, `needs_calibrate.py` | Measurements of the economy (`needs_calibrate.py`: today's demand read as needs, the table `config.NEEDS_AMOUNT` is calibrated on, and with `--runs` what the needs ask against today's demand over six seeds (E40, step N1); `econ_scorecard.py`: the targets over six seeds, written to `scriptoutputs/eval_econ_<label>.md` as evidence for `ECONOMY_JOURNAL.md`; `econ_scorecard.py --set NAME=value` sets a switch of `config.py` for the runs; `staples_probe.py`: food, substitution and a lone baker over six seeds, and with `--found` a second bakery by licence (E38); `ECONOMY_REVIEW_2026-12-09.md`) |
| `finish_run.py` | Finish a run record whose ending was cut off |
| `seat_desk.py`, `seat_play.py`, `seat_town.py`, `seat_ledgers.py` | The human seat: play one house at a console desk or in the browser, with the living town and its ledgers (`docs/GAME_CONCEPT.md`) |
| `local_model_check.py` | Check that a local model server answers the brain's typed orders |
| `build_ontology.py` | Rebuild `studio/ontology.json` (`--check` in CI) |
| `art/` | The art pipeline (`art.py`; read `studio/README.md`); `tools/art/build_characters.py` and `tools/art/build_tileset.py`, the placeholder sprite and tile builders |
| `maps/` | Map builders and previews |
| `qa/` | Screenshots and soak runs (needs Playwright); `qa/shots3d.py`, the 3D view's fixed screenshots, uses the Chrome or Edge on the machine instead; `voxel/voxel.py` is the gate of the 3D view's building kit (`check` the specs, `sheet` the contact sheet); `qa/fps3d.mjs` measures the 3D view's frame time on the graphics chip (needs Node 22 or later, nothing else) |

Output goes to `scriptoutputs/` or `logs/`, never into the tree.
