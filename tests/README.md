# tests/ — the safety net

`python -m pytest tests -q`. CI runs it, with the ontology check and the lint, on every pull request.

- On a slow machine: `python tools/test_fast.py` runs the quick suite on Python 3.12 across several processors in a throwaway container (`--all` for the slow tests too; the tests of one file stay in one process). Measured 2026-12-15 on the laptop: 5 to 6 minutes, against 14 to 23 in one process. A test that fails there and passes alone has met another test's leftovers: report it.
- `conftest.py` points the decision record and the brain's journal at the test session's folder: no test writes to `logs/`.
- `golden/rule_city.json` is the golden run (`tools/golden.py`); a change that moves it on purpose updates it with a reason.
- `test_mvp_acceptance.py` holds the MVP's checkable boxes; `test_guardrails.py` the house rules (fictional governors, one name per thing, `run_turn`'s length, the closed root).
- A fix that closes a crew finding brings a test that fails with the defect put back.
