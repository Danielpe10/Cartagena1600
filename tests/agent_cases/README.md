# tests/agent_cases/ — frozen moments for one decision

`cases.json` is read by `tools/agent_cases.py`. Each case stops the city at one moment, asks one house for its decision several times, and counts the answers that break the case's rules. Why this exists: `docs/agents/AGENT_LITERATURE_REVIEW.md` §2.1.

```bash
python tools/agent_cases.py --list
python tools/agent_cases.py                              # the scripted stand-in, free
python tools/agent_cases.py --provider local --asks 20   # a model served on this machine, free
```

## A case

| Field | What it is |
|---|---|
| `id`, `about` | A short name, and one line saying what the moment is |
| `house` | The house that is asked |
| `recipe` | `seed`, `turns`, and optionally `start` (`1586`) and `scenario`. The city is played that many turns with the house holding. Rebuilt each time, on any machine |
| `run` | In place of `recipe`: the name of a recorded run's folder under `logs/runs`. The case is that run's last turn (`world_final.sav`, `memory.json`). Run folders are not in git, so the case is skipped where the run is missing. Set `C1600_RUNS_DIR` or `--runs-dir` when the runs are kept elsewhere (a worktree has no `logs/`) |
| `rules` | What a sound answer must respect (below) |
| `seen_in` | Where the mistake was seen, for the reader |

## Rules

| Rule | An answer breaks it when |
|---|---|
| `{"rule": "no_refused"}` | The gates would refuse one of its orders |
| `{"rule": "forbid", "verb": …}` | One of its orders fits the pattern |
| `{"rule": "require", "verb": …}` | None of its orders fits the pattern |

A pattern names a `verb` and may narrow it by `where`, `good`, `house`, and `pct` (`"cut"` or `"rise"`). Only the keys the pattern names are compared. Verb, good and building are compared as the gates read them, so "caña" is `sugar_cane` and "el taller" is the workshop; `where` may name a kind of building (`workshop`) or a building's own name (`sastrería`).

## What a case is for, and what it is not

- A case measures a change to the briefing or the memory: the world is the same each time, so the count moves only with the change and the model's own spread.
- It does not say whether an agent plays a good game. The score sheet (`tools/agent_eval.py`) does.
- **A case is never answered by a line in the briefing written for it** (Daniel, 2026-12-08: no one-off lines per symptom). If a case fails, the fix is in the memory's design or a gate, and it must move the other cases too.
- A `run` case is built with today's code from an old save, loaded with `force`. The tool says so in its note. When the save no longer loads or the house's page no longer shows the moment, cut the case again from a newer run or turn it into a recipe.
- Add a case when a live run shows a mistake whose sound answer is not in doubt. Leave out moments where two houses could reasonably differ.
