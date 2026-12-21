# c16-qa — PR #32, the laptop's seven commits replayed onto main — 2026-12-07
**Status:** AMBER — the replay lost and duplicated nothing, and the gate holds; but one new cache can serve a stale options table, three of the new tests pass with their feature broken, and the branch adds a home path with the Windows user name.
**Looked at:** commit ad578c8 on `laptop-commits-1203` (base `main` at 4b2d37c, which is also the merge base); the original commits on the local branch `laptop-backup-2026-12-03` (d71aa0e, base 25801f0). I read the branch through `git archive` into my scratch folder. The main working tree is on `publish-ruinas` and I did not touch it.

## Bottom line
It can be merged once findings 5 and 6 are fixed. Both are text: a home path in a committed file, and lines in documents and one code comment that say the opposite of what the code now does. Each replayed commit says what the original said, apart from the moved paths and the new import style, and `main`'s later work in the same lines is kept. Tests, ontology, ruff and the golden run all pass on the branch. Findings 1 to 4 can be follow-ups. Finding 1 is the only one about behaviour: the options table can be stale when the city changes outside the gates within a turn. It is advice in a briefing and never touches the run.

## What I ran
Interpreter: the one the caller named (Python 3.9, pytest 8.4, ruff 0.17). `PYTHONUTF8=1` throughout.
- `git range-diff 25801f0..laptop-backup-2026-12-03 origin/main..origin/laptop-commits-1203` and `git diff origin/main origin/laptop-commits-1203`, file by file.
- `tools/build_ontology.py --check`: up to date. `ruff check .`: all checks passed.
- Full suite in file order: **428 passed, 1 skipped**, 27 min. A second full run in file order earlier gave exit 0, but its pass count was cut off by `tail`. With test files in reverse order (a pytest plugin of mine): 427 passed, 1 failed (`test_seat.py::test_seat_host_end_to_end`). That failure was caused by me: I ran both suites at once in the same tree, and `tests/test_seat.py` uses the fixed folder `runs/_test_seat`. Re-checked: the files that come before it in reverse order (worldstate, structure, small_defects, sim), then test_seat, all in one session: 92 passed. `test_seat.py` alone: 2 passed, twice. `main`'s `test_seat.py` alone: 2 passed. Not order-dependent.
- `--collect-only`: 413 not slow and 16 slow, 429 in all, which matches the author's count. The public API shows the PR's CI check `pytest` on ad578c8 as success (Python 3.12, 4.5 min), and the PR as mergeable, state clean.
- `tools/golden.py`: **golden run unchanged** (28 s).
- `tests/test_options_and_wake.py` alone: 6 passed, 45 s.
- Options tables, `main` against the branch, each in its own process: three worlds (`cartagena_1600` seed 1700 after 3 turns; `default` seed 42 after 5; `cartagena_1600` seed 7 after 6), four houses each, plus one table asked again after a HIRE. All 18 tables are byte-identical between `main` and the branch, and the branch gives the same tables under `PYTHONHASHSEED=123`. Time: 117 s on `main`, 69 s on the branch.
- Skills on (`SKILLS_ENABLED=True`), 40 turns: `default`/1700 and `cartagena_1600`/42. `flows.unexplained` peaks at 0 on both, and quality levels 2 and 3 occur by the end. In 15 turns no building passes quality 2, so the run is identical whether the clearing uses quality or not.
- Tests of the tests (pytest plugins loaded with `-p`): see findings 2 to 4.

## Findings
1. **The options cache can serve a table from before a change (run).** `c1600/orders/agent_actions.py:2082` keys the snapshot and the shared "change nothing" run on `(id(sim), turn, len(log), STATE_VERSION, horizon)`. `STATE_VERSION` moves only in `_decide` (lines 209-211). Anything else that changes the city within a turn leaves the key unchanged, and `options()` returns the old table. That includes a player route, `POST /directives`, and a host that sets an override directly. On `main` every call made fresh copies, so this could not happen. Reproduction (`cartagena_1600`, seed 1700, 3 turns): call `options(e, "Casa Aguirre")`, set `player_price_targets["clothing"] = 1.0` on a rival's clothing workshop, then call `options()` again. The second table equals the first, while a fresh table (after `_PROJ.update(key=None, blob=None, base=None)`) differs. I also tried a world freed and another built at the same address: no address was reused in 30 tries, so that case is unproven. Breaks: the claim "same output". The run itself is never touched. Direction: drop the cache at every change that does not pass `_decide` (or keep the version on the world), or write down the limit beside `STATE_VERSION`.
2. **The test of the baseline refresh never runs its refresh branch (run).** In `tests/test_options_and_wake.py:52-56`, `aa.apply(e, C, "HIRE 1", e.turn)[0] or True` is refused: "Taller Moreau" gets "mill: en las últimas 3 vueltas sus brazos hicieron 2 de las 6 piezas...". So `if aa.STATE_VERSION != v:` is skipped. With `STATE_VERSION` removed from `_state_key` (plugin `defect_nostate`), the file's 5 fast tests all pass. `test_an_order_moves_the_state_version...` checks the bump, but no test checks that a bump gives a fresh table. Direction: use an order that passes, and assert that the version moved.
3. **No test catches the political wake (run).** If `politics_news` returns nothing everywhere except inside `test_politics_wakes_a_house_and_the_governor` (plugin `defect_nopolitics`), both wake tests still pass. `test_a_cast_house_rests_until_something_touches_it` (lines 101-121) only counts the stats. So nothing tests that a due debt, a case or a vote actually wakes a cast house. Direction: one test where a resting cast house with `decide_every` set high is asked in the turn its debt falls due. The same test also leaves `PROVIDER_CALLS["cap"]` registered after it ends, and it takes 18 s without being marked `slow`.
4. **The quality test passes while the market ignores quality (run).** `tests/test_sim.py:1371-1389` tests `offer_quality`, `quality_factor` and the buildings table, but not the clearing. With `quality_factor` forced to 1.0 when called from `_fill_consumer_demand` (plugin `defect_noquality`), it passes. The claim "buyers rank offers by price for the quality" (`c1600/systems/market.py:962-969`, and the walk-down at :992) has no test. Direction: two offers of one good, the better one asking up to 20% more, and assert that it is filled first.
5. **A home path with the Windows user name, new on this branch (read).** `studio/crew/art_director.md:51` writes the project's full path on the laptop. `git grep` for the user-name path finds nothing on `main` and only this line on the branch. CLAUDE.md: "no home path, Windows user name ... in anything committed". Breaks: the public-repository rule; personal data in a committed file is AMBER. Direction: write the folder as `<Projects>\Cartagena_1600` or "the project root".
6. **Documents and one comment that say the opposite of the code (read).**
   - `c1600/brain/cerebro_cartagena.py:1791`: "A provider that takes no schema (gemini, anthropic) is called without one". This comment came from `main`. After 7feae1b both providers take a schema, and `_takes_schema` now sends them one. A leftover of the conflict.
   - `docs/agents/AGENT_SYSTEM_DESIGN.md:383`: "`CEREBRO_DECIDE_EVERY` turns (default 3; ...)". The default is now 8. Also, `tools/agent_trial.py:127` and `tools/agent_eval.py:267` still pass `--every 3` by default, so trial runs and score sheets never measure the new check-in. That is a choice to state or change.
   - `docs/agents/AGENTS_AND_WORLD.md:381`: "Still to do on skills: a skill column in the buildings table; quality 1-5 on goods that buyers pay for". The same change built both (line 383).
   - The message of commit 7feae1b says it adds `requirements.txt` and `requirements-dev.txt`. On this branch it adds neither (the pinned upstream file was kept). Worth correcting in the squash or merge message.
7. **A number outside config (read).** `c1600/systems/market.py:941`: the `max(0.5, ...)` floor in `quality_factor` is not in `config.py`. With quality 1-5 and `QUALITY_PREMIUM = 0.10` it never binds (lowest 0.9), but it is a constant that lives outside config. Direction: name it in config, or drop it.

## Acknowledged
- K4: `STATE_VERSION`, `_PROJ` and `_POOL` are new module state in `agent_actions`, inside "one world with a cast per process". `STATE_VERSION` is listed in the regenerated ontology. `_PROJ` and `_POOL` are not, because they are dictionaries changed in place, which the ontology's search does not list. They are caches and need no save.
- K10: `engine.run_turn`, `play_server.py` and `export_html.build_html` are untouched by the branch.

## Checked and sound
- **The replay, commit by commit (range-diff).** 933dec1, 4bbb67d and 5785157 are the same as the originals, apart from context lines next to `main`'s later text. In TOKEN_ECONOMY's status line, `main`'s T7 sentence is kept and "decisions 1-2 taken" is added. The studio README handoff block sits before `main`'s 2026-12-03 "Ashes" entry. 636b2a1 and ccb2b50 are the same apart from moved paths and `from c1600...` imports. The options rewrite keeps `main`'s `sim._use_counters()` in its `finally`. a58d6ef is identical. In 7feae1b, `_schema_refused` moved above `call_gemini` (not duplicated), xAI's own try/fallback is replaced by `_with_schema`, `call_local` from `main` is kept, and `PROVIDER_CALLS` still has four entries. No file of `main`'s was removed. `requirements.txt` is `main`'s pinned file, so the CI step that checks the six pins still passes, and nothing refers to `requirements-dev.txt`.
- **Duplicates.** One `politics_news`, one `_schema_refused`, one `QUALITY_PREMIUM`. `studio/crew/qc.md`, cited by the new README lines, exists. The `--map cartagena_real` and `art.py sync` named in the handoff still exist.
- **Invariants.** Money: unexplained 0 with skills on (above). The golden run and `tests/golden/rule_city.json` are unchanged. Skills are off by default, and the quality factor is then exactly 1.0. Determinism: identical options tables across hash seeds. `QUALITY_PREMIUM` is in config. No new verb.
- The worker-process path gives the same table as in-process (its slow test passed). Overrides never lapse inside a projection, in-process or in a worker, so the missing `_overrides` in the worker changes nothing.
- The decisions TOKEN_ECONOMY records as taken match `docs/project/DECISIONS.md` A15 and A16.

## Not checked
- The Gemini (`generationConfig.responseJsonSchema`) and Anthropic (`output_config.format`) request shapes against the live APIs: that would mean calling a provider. No test covers them.
- `CEREBRO_OPTIONS_WORKERS > 1` under the real server on Windows (spawn re-imports the program). It would mean starting a server; Rafa's work.
- The skipped test and its reason (pytest `-q` hides it). The author reported 429 passing, so the skip is probably Python 3.9 on this laptop.
- The CLAUDE.md timings ("about a minute" and "about six"). On this shared laptop the full suite took 27 min; CI took 4.5 min.

## Asks
- Should `tools/agent_trial.py` and `tools/agent_eval.py` keep `--every 3` as their default (to compare with older score sheets), or follow the new check-in of 8?

## Next
- Next: Sofia - the home path with the user name in `studio/crew/art_director.md:51` (new on PR #32).
- Next: Danilo - "check-in" cadence: the code says 8 (`CEREBRO_DECIDE_EVERY`), while `docs/agents/AGENT_SYSTEM_DESIGN.md:383` and the trial tools say 3.

## State I left
- Scratch subfolder `_crew_scratch/tomas/` (exported trees of the branch and `main`, probes, plugins, test outputs) is deleted. `_crew_scratch/` did not exist before; I left the empty folder (git-ignored).
- Every test, golden and probe run was made inside the exported trees. Logs went to pytest's temporary folders or `os.devnull`. Nothing was written to the main working tree's `logs/`.
- Files of others seen and left: in the main working tree, uncommitted changes to `c1600/server/spectate.py`, `studio/maps/cartagena_real.ashes.json`, `studio/maps/cartagena_real.world.json`, `tests/test_ashes_layer.py` and `tools/art/ashes.py`, and an untracked `scriptoutputs/`. A `play_server.py --spectate` and a `pip install playwright` were running from the same interpreter the caller named (another session).
- No commit, branch or worktree was made. `git fetch` only.

## About my brief
- The caller suggested a git worktree. The guide forbids `worktree add`, so I used `git archive` into my scratch folder.
- `tests/test_seat.py` writes to the fixed folder `runs/_test_seat`, so two test sessions in one tree break each other. My brief asks for a reverse-order run, and running it beside the forward run cost me a false failure. A line in the guide would help: "never run two suites at once in one tree".
