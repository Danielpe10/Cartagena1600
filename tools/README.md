# tools/ — scripts people run

Never imported by the game. Each script says how to run it in its header; run them from the repository root, which they put on `sys.path` to import `c1600`.

| Script | For |
|---|---|
| `golden.py` | The golden run: check, or `--update "why"` |
| `agent_trial.py`, `agent_eval.py` | A cast trial (writes `scriptoutputs/run_report_*.md`) and the score sheet over seeds |
| `econ_ledger.py`, `works_solvency.py`, `skill_effect.py`, `politics_count.py` | Measurements of the economy |
| `finish_run.py` | Finish a run record whose ending was cut off |
| `build_ontology.py` | Rebuild `studio/ontology.json` (`--check` in CI) |
| `art/` | The art pipeline (`art.py`; read `studio/README.md`); `tools/art/build_characters.py` and `tools/art/build_tileset.py`, the placeholder sprite and tile builders |
| `maps/` | Map builders and previews |
| `qa/` | Screenshots and soak runs (needs Playwright) |

Output goes to `scriptoutputs/` or `logs/`, never into the tree.
