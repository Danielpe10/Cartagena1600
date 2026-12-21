# c16-qa — Walter's F3 and F4 on censos (smoke site, the convent in the run's record) — 2026-12-18
**Status:** AMBER. Every claim holds in the cases tried and the gate passes. Two gaps remain: `export_html.build_html` grows by 30 lines with no reason given (K10's limit), and the card's HTML escaping has no test.
**Level:** 3 (asked: not named; level 3 because `c1600/sim/engine.py` and `c1600/systems/censos.py` are touched). **Round:** 1 on this topic. **Took:** about 35 min of work (06:29 to 06:40 and 07:29 to 07:40). The session was cut in between and the reversed suite was run again.
**Looked at:** commit 9bb94f8 on `censos-report` (base origin/main 44fa454), worktree `c16-censos-report`. The working tree was clean apart from my scratch folder.

## Bottom line
- Fit to merge once the pull request says why `build_html` grows. A test with a name that needs escaping would be good, but is not needed for the merge.
- The report agrees with the convent's own book in two worlds of 200 turns, and is unchanged by a save and load at turn 100 or by another hash seed. All 13 remate sales seen kept the seller's site for the smoke.
- The golden run is unchanged. The ontology moves only by `view -> world` 4 to 5.

## What I ran
- Gate: `tools/test_fast.py --all` in the Docker image `cartagena-game:latest`: **816 passed, 2 skipped**, 251 s. Ruff 0.16.9 in the image, worktree mounted read-only: all checks passed. `tools/build_ontology.py --check`: up to date. `tools/golden.py`: golden run unchanged. The last two ran with the interpreter the caller named.
- Order: the quick suite in reverse file order, in one process, in the image (from a copy on the container's disk): **793 passed, 2 skipped, 23 deselected**, 169 s. The three censos and spectate files alone, in both orders: 53 passed each time.
- Real worlds (`probe_a`, in the image, worktree read-only, start 1586, 200 turns). Every turn: `_assign_homes`, `_building_sites`, `_smoke`. At the end: `censos.report` against `e.censos`, `report_lines`, `build_html`. Then a second world: run to turn 100, save, load, run to 200, compare the reports.
  - Scenario `cartagena_1600`, seed 1700, run under two hash seeds (random, then `PYTHONHASHSEED=7`): report digest 3c9c1e12d2 both times and after the save and load. 5 remate sales, each building's site = the seller's home. No house without sites; 1,442 smoke entries, all with `at`. The highest absolute value of `unexplained` in any turn: 0.0.
  - Scenario `default`, seed 42, `PYTHONHASHSEED=1`: 8 sales, all at the seller's site; the report agrees with the book, the same after the save and load (17a72dae24). 1,630 smoke entries, all with `at`. Highest `unexplained`: 0.0. The card lists the 1 open remate and the 2 open censos.
  - Checked against the book in both worlds: lent (the sum of the principals issued), seized (count), sold (the sum of the prices), fund. All equal.
- Testing the tests: a pytest plugin (`-p`, scratch on `PYTHONPATH`) put seven defects back, one at a time, over `tests/test_censos_report.py` and `tests/test_spectate_ticker.py`. Without a defect: 14 passed.

  | Defect put back | Result |
  |---|---|
  | no sites at all | 2 failed |
  | a site always taken from the current house's home | 2 failed |
  | `export_txt` hook removed | 1 failed |
  | the run's totals taken from the last turn only | 1 failed |
  | the card removed | 2 failed |
  | unsold remates dropped from the report | 3 failed |
  | the card's escaping removed | **all passed** (F2) |
- Function lengths, old commit (`git archive` 44fa454 into my scratch folder) against the new: `build_html` 2379 → 2409 lines, `run_turn` 1016 → 1016, `export_txt` 259 → 262, `_build_state` 71 → 71.

## Findings
**F1 (AMBER, run): `build_html` grows by 30 lines and the commit does not say why.**
- `c1600/server/export_html.py:607` (the call), `:1559` (the card's slot) and `:2475-2496` (the chart's script, inside the f-string). The function goes from 2379 to 2409 lines.
- K10's limit is that this function does not grow without a reason given. The card's HTML went into a helper (`_convent_card`), but the chart's script did not.
- Reproduce: an `ast` count of `build_html`'s lines at 44fa454 and at 9bb94f8.
- Direction: give the reason in the pull request, or have the helper return the chart's script as well.

**F2 (AMBER, run): nothing tests the card's escaping.**
- `export_html.py:173` escapes house, place and lender names, but with `_html.escape` replaced by an identity function, every test in both files still passes.
- The names come from the scenario's roster today, so nothing can be injected now. Only a regression would go unseen.
- Direction: one test with a house name containing `<` or `&`.

**F3 (low, read): "lost by the fund" counts more than remate sales.**
- `censos.py:490` (run.txt) and the card print the `loss` total in brackets after the remate sales.
- `loss` also takes the principal of a censo lost because its house is gone (`censos.py:276`), not only what a sale fell short by (`censos.py:369`).
- Today this is close to unreachable: houses are never removed, `Casa.remove_building` has no caller, and a player's building is not pledged (E52). Both worlds showed 58 PoE, all from sales.
- Direction: book a lost censo apart, or word the figure as the fund's loss in all.

**F4 (low, read): the journal says "first held"; the code means "first seen".**
- `docs/core/ECONOMY_JOURNAL.md:745` says a building takes "the home of the house that first held it".
- `spectate.py:232-236` gives it the home of the house holding it when the view first saw it.
- With `--spectate` these are the same, because every step builds the state. In player mode the game page steps turns without the view. If `/spectate` is opened after a remate sale, the bought building takes the buyer's home.
- Direction: say "when the view first saw it", as the docstring does.

**F5 (low, run): run.txt columns slip on long place names.**
- `censos.py:494` and `:498` use `{:<14}`, but "molino de cacao" and "corte de madera" are 15 characters, so the rest of the line moves one place.
- Seen in both worlds.

**F6 (low, read): a fixed tolerance is copied into a new file.**
- `export_html.py:180` repeats `0.005`, the book's rounding tolerance for arrears (also at `censos.py:139, 188, 291, 391, 435`).
- It is a tolerance, not a game figure, but it is now in two modules.
- Direction: take the threshold from censos.

**Observation (no status):** `_smoke` still emits one plume per house, from its building with the most value made. A buyer with several bought sites (Compañía de Algodón held 5 in `default`, seed 42) shows one plume a turn, and it can move from site to site between turns. That is the old rule; the claim holds for the building that smokes.

## Acknowledged
- K10: `build_html` and `export_txt` are long. The growth in F1 is past its limit because no reason was given.
- K11: the save carries the turn log. The report after a load relies on this, and it holds.

## Checked and sound
- F3's claim: every building sold at a remate in both worlds kept the seller's home as its site.
  - Every house's log matched the sim's buildings, so none fell back to its home.
  - The page receives `at` in the same coordinates as `home`, both from `_homes`.
  - `use_map` clears both tables.
  - Buildings are plain classes hashed by identity. An unhashable one (a dataclass) gets no site and does not raise an error.
- F4's claim: the totals are the sum of per-turn books. The engine's snapshot (`engine.py:1453`) is the only caller that resets them, once a turn.
  - Remates that are open or idle are both listed; a sold one is left out.
  - With censos off: no CONVENT lines, and the card says so (a test covers this).
- The golden run is unchanged, and `run_turn` is untouched. No new random draw, no money moved, and no constant added to `config.py`.
- Two worlds in one process: `_sites` is keyed weakly by building object, so a finished world's buildings leave it.

## Not checked
- The page's JavaScript (`static/spectate.html:2035`, `setSmoke`) and the convent chart in report.html were read, not run: there is no browser here.
- The 1600 start was not run (few censos, nothing seized; the journal's figures).
- A remate bought by the player's house.

## Asks
- None.

## Next
- Next: Walter - trace `smoke[].at` on the stream page in a browser: a plume over the old site of a building bought at a remate.

## State I left
- `_crew_scratch/tomas/` deleted.
- Every Docker run used `--rm` with the worktree mounted read-only; saves went to the container's own disk.
- The two runs with the interpreter the caller named (ontology check, golden run) wrote nothing I could find.
- Left as found, git-ignored, written before my first command (06:24 to 06:29): `.pytest_cache/`, `__pycache__/` folders under `c1600/` and `tests/`, and an empty `logs/`.
- Only this note is new in the worktree, uncommitted.

## About my brief
- The session was cut once, and the reversed suite had to be run again (about 3 minutes in the image). Nothing in the brief caused this.
- The brief asks for "the suite with the test files in reverse order". In one process the quick suite takes about 3 minutes in the image, so I ran that rather than `--all`. The slow tests ran in the gate.
