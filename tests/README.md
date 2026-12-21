# tests/ — the safety net

`python -m pytest tests -q` runs everything. CI runs the suites a change needs (below), with the ontology check and the lint, on every pull request.

The tests are filed by area (`docs/project/PARTITION_PLAN.md`, phase 1b):

| Folder | Holds | Run it when you work on |
|---|---|---|
| `core/` | the economy, politics, works, saves, the golden run | `c1600/sim`, `systems`, `houses`, `buildings`, `orders` |
| `agents/` | the brain, briefings, memory, the bake-off, agent cases | `c1600/brain` and the evaluation tools |
| `view/` | the stream view, maps, the seat, reports, the run record | `c1600/server`, `c1600/map`, `static/`, `studio/` |
| `whole/` | acceptance, structure, the house rules, the ontology | always |

`python -m pytest tests/core -m "not slow"` is the quick check for economy work. A change to core can break the other areas, so the whole suite still runs before a pull request. `whole/test_areas.py` holds what a file of each area may import; the files that still cross are listed there and the list only shrinks. A new test file goes in its area's folder; `golden/`, `agent_cases/` and `conftest.py` stay here and serve all four.

`python tools/ci_areas.py` reads what your worktree changes against `origin/main` and prints the suites to run before a pull request. CI runs the same answer: a core change runs all four suites, a change to agents only or to view only runs its own suite and `whole`, and documents alone run two layout tests. A push to `main` runs everything.


- On a slow machine: `python tools/test_fast.py` runs the quick suite on Python 3.12 across several processors in a throwaway container (`--all` for the slow tests too; the tests of one file stay in one process). Measured 2026-12-15 on the laptop: 5 to 6 minutes, against 14 to 23 in one process. A test that fails there and passes alone has met another test's leftovers: report it.
- `conftest.py` points the decision record and the brain's journal at the test session's folder: no test writes to `logs/`.
- `view/fixtures/view_1586_s1700.jsonl.gz` is twenty turns of the 1586 start as the spectator view was told them (`c1600/server/replay.py`). A view test that is about the picture reads it and builds no world (`view/test_replay.py`); `whole/test_view_drift.py` fails when a live run's answers no longer have the fixture's fields, and then `python tools/record_view.py` records it again.
- `golden/rule_city.json` is the golden run (`tools/golden.py`); a change that moves it on purpose updates it with a reason.
- `whole/test_mvp_acceptance.py` holds the MVP's checkable boxes; `whole/test_guardrails.py` the house rules (fictional governors, one name per thing, `run_turn`'s length, the closed root).
- A fix that closes a crew finding brings a test that fails with the defect put back.
