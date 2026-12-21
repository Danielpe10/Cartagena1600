# c16-qa — branch `loose-ends` before merge — 2026-12-18
**Status:** AMBER. The gate, the golden run and the money hold. With water's row off, the run is the same as `main`'s, turn log for turn log. But a briefing can now exceed its token budget (9,844 of 9,800), the E59 test does not test the market's order it claims to keep, and four smaller things are wrong in messages and documents.
**Level:** 3 (asked: not named; `c1600/systems/abasto.py`, `fiel.py`, `market.py`, `c1600/orders/agent_actions.py`, `tests/golden/` are level 3). **Round:** 1 on this topic. **Took:** about 20 min of commands (12:13 to 12:33), plus the note.
**Looked at:** commit `343bf03` on `loose-ends` (base `origin/main` 062ca5d; commits f996d87, bd56a0e, 6a0285a, 8d24119, 343bf03); working tree clean.

## Bottom line
Water in the abasto works as ruled (E60) in every run I tried. The season is the right one in the market, the Fiel's settle and the fine. Unexplained money is 0.0. A save made mid-contract reloads and plays on identically. With `ABASTO_WATER_ON=False` the full turn log equals `main`'s. Before merging, either fix or accept two things: F1 (the briefing bound does not count the abasto's lines; with water's lines on the worst-case house it is 44 tokens over budget) and F2 (the E59 test passes with the market's order reversed). F3-F7 are small.

## What I ran
Interpreter: the one the caller named. `PYTHONUTF8=1`. Unless a line says otherwise, scenario `cartagena_1600`.
- `python tools/test_fast.py --all`: 860 passed, 2 skipped, 119 s (Docker, 6 processes).
- `python tools/build_ontology.py --check`: up to date. `python tools/golden.py --check`: golden run unchanged. `ruff`: not installed on the host (not checked here; the PR check runs it).
- `tests/test_abasto.py` alone: 39 passed. The suite with the files in reverse order in one host process: 801 passed, 16 skipped, 6 failed in 225 s; all 6 need `flask`, which the host lacks (see "State I left"). On the host, `tests/test_structure.py::test_a_run_imports_nothing_by_an_old_name` fails alone and on `main` alike. The cause is `flask`, which is missing on the host, not test order. Docker passes it.
- `main` exported with `git archive` into my scratch folder. I compared a SHA-256 of every turn log over 40 turns: `main` against the branch with `ABASTO_WATER_ON=False`, on seeds 1700 and 42, with the 1600 start and the 1586 start. All 4 pairs match.
- Determinism with water on: seed 1700 (1600 start) and seed 7 (1586 start), 60 turns, under `PYTHONHASHSEED` 0, 123 and random. Each seed gives the same hash every time.
- A water-contract probe: seeds 1700, 42, 7, 11, 99 and 123, 60 turns, 1600 start. Each turn I checked money (`money_stock` delta = `ledger.net_outside`), unexplained money, and whether the holder sold the TOWN over `price_now` without an OVERCHARGE.
- Save and load: a branch world saved at turn 10 with a water contract running (`dry_price` 1.46), reloaded and run to turn 30, against a run straight through. Also a `main`-written save at turn 10, loaded with `force=True` on the branch and run 20 turns.
- Both scorecards re-run (`tools/econ_scorecard.py`, with and without `--set ABASTO_WATER_ON=False`; 6 seeds, 1586 start, 200 turns).
- The worst-case briefing test (`tests/test_sim.py::test_the_briefing_with_every_list_full_stays_inside_its_budget`, `found=True`), called from a script. In one variant the worst house also makes water and/or meat, holds the contract, and has the auction cried every turn.
- Ontology: I diffed `main`'s file against the branch's. Then I ran turn-log keys and books against `engine_holds` and `turn_log_keys` on cartagena_1600 seed 42, default seed 1700, frontier seed 7, the 1586 start with `START_1586_SAME_FOR_ALL`, the prologue, and a world with a player.
- Defects put back in memory with a pytest plugin (`-p`, scratch on `PYTHONPATH`), each run over `test_abasto.py`, `test_fiel.py`, `test_agua.py` and `test_cabildo.py`. The results are under F2 and "Checked and sound".

## Findings
**F1 (run) — A briefing can exceed its token budget once a house carries water's abasto lines.** `c1600/systems/abasto.py:350-385` (`bid_lines`, `contract_lines`); `BRIEFING_TOKEN_BUDGET = 9800` at `c1600/brain/cerebro_cartagena.py:1244`. The bound test never puts an abasto line on its worst house. Any house may FOUND one cistern (`agent_actions.py:3989`) and then bid for water. While its contract runs out, the renewal auction is cried, so the holder's briefing shows both the contract line and the BID line.

| Worst case for Compañía de Algodón, seed 1700 | Briefing tokens | Schema |
|---|---|---|
| As the test runs it | 9,697 | 1,493 |
| Plus water's contract and BID lines | **9,844** | 1,495 |
| Plus meat's lines only (the gap already on `main`) | 9,828 | — |
| Plus water's and meat's lines | **9,975** | 1,498 |

Reproduce: call the test with `_makes` patched to be True for that house and water, and `AbastoBook.step` patched to keep a contract and an open auction for it. Script: `budget_probe.py` (deleted with the scratch folder; the patch is as described). Breaks the invariant "A briefing stays inside its token budget". The meat case was already over on `main`; this branch adds a second, longer row. Direction: put the abasto's lines into the bound (a cast house holding both rows, auctions cried), then trim the lines or raise the budget with Daniel.

**F2 (run) — The E59 test does not keep the market's order it names.** `tests/test_abasto.py:162` calls `guilds.prepare` and then `b.prepare` by hand. The market's own order is at `c1600/systems/market.py:471-477`. I moved the guild's prepare after the abasto's inside `Market.clear` (in memory). Under that order an obligado who is in the guild is lifted back to the floor and sells over his contract price, which is the opposite of E59. Even so, all 139 tests in `test_abasto`, `test_fiel`, `test_agua` and `test_cabildo` pass. Yet `docs/project/DECISIONS.md:74` (E59, "`tests/test_abasto.py` keeps it") and the test's docstring ("the test keeps it so") say the order is tested. Breaks a claim and leaves a weak test. Direction: drive the case through `Market.clear`, or assert the order in a test that runs the market.

**F3 (run) — The OVERCHARGE reply names the wrong season's cap.** `c1600/orders/agent_actions.py:4181` calls `fiel.cap_of(sim, name, good)` with no turn, so it reads `sim.turn`. The order is for the next turn's market, and the briefing (line 4317) already uses `turn + 1`. Seed 1700, 1600 start, with "Aljibe de Santo Domingo" as the cast: after turn 8 (season 4) the holder is Aljibe de los Portales at 0.73. `OVERCHARGE water` answers "sobre su tope de 0.73", but the cap of turn 9 is 1.46. The briefing and the reply disagree by a factor of 2. Direction: pass `turn + 1` here as well.

**F4 (run/read) — The ontology's `also_set_in` misses most writers of `events`.** In `tools/build_ontology.py:207-220` only assignments count. So `events` gets `also_set_in: ["c1600/systems/fiel.py"]` (fiel.py:196 assigns it). The other writers use `turn_log.setdefault("events", [])`: `abasto.py:272`, `muralla.py:223`, `obras.py:292/414`, `prologo.py:105`, `rescate.py:151/195`, `agent_actions.py:3713`. None is listed, yet the section's definition (line 305) says `also_set_in` "names other modules that write a key". Direction: count `setdefault` writes, or narrow the definition.

**F5 (run) — `engine_holds` lacks `player`.** `self.player = PlayerCasa(...)` at `c1600/sim/engine.py:795` is set in `add_player`, outside `__init__`. With a player added, a run holds the book `player` and the file does not list it. This was already so on `main`; the new test runs without a player, so it cannot see it. Every other book and key matched in the 7 worlds I tried. Direction: read assignments in every `SimEngine` method, or add a player to the test.

**F6 (read/run) — Small errors in the journal and the scorecards.**
- `docs/core/ECONOMY_JOURNAL.md:819` says "eight new" tests. The branch adds nine water tests (8 in 8d24119, plus `test_waters_row_has_its_own_switch` in 343bf03), and two more in earlier commits.
- The same line says "each fails when its piece is broken", but the briefing's `turn + 1` (agent_actions.py:4317) has no test. I put back `turn` in its place and all 139 tests passed.
- Both `scriptoutputs/eval_econ_abasto-water*.md` are stamped "commit `8d24119`". `ABASTO_WATER_ON` does not exist at 8d24119 (`git show 8d24119:c1600/sim/config.py`), so the off card was run on uncommitted code. Its figures are right: I reproduced both cards exactly at 343bf03.

Direction: correct the count and the claim, and re-stamp the cards or say they were run on the working tree.

**F7 (read) — A row's `switch` with a misspelt name silently turns the row off.** `abasto.table` (`abasto.py:49`) does `getattr(config, r.get("switch") or "ABASTO_ON", False)`. Meat has no switch and falls back to `ABASTO_ON`, which `table` has already checked, so meat cannot be switched off by accident. Direction: `assert hasattr(config, switch)`, or a test that every named switch exists.

## Acknowledged
- K4 (the cast and the order table are per process): I ran every probe in `clean_room`.
- K3/K11 (pickle saves tied to the code version): a `main` save loads on the branch only with `force=True`. Expected.
- K5 (the golden run does not reach other scenarios): the second-maker test now covers one of its gaps.

## Checked and sound
- **Season alignment.** The market's prepare, the abasto's settle (and its fine), the Fiel's settle and `agua.turn` all get the same `t` from `run_turn`. The briefing's caps use `turn + 1`, the turn the orders are for. Probe on 6 seeds × 60 turns: 0 sales to the TOWN over `price_now` without an OVERCHARGE, and unexplained money 0.0.
- **Contracts.** 88 water contracts were awarded, all inside the bounds; 4 short turns; no forfeit.
- **Money.** The `money_stock` delta equals `ledger.net_outside` on every turn of every probe. The scorecards' unexplained figure is 0.0 on all 12 runs.
- **Water off equals `main`.** Shown by the turn-log hashes, and by the scorecard (`eval_econ_abasto-water-off.md` equals `eval_econ_fiel.md` apart from the "Set for" line).
- **Meat is unchanged.** No `dry_price` on a meat contract; the award and briefing texts are as before.
- **Save and load mid-contract.** Turns 11-30 hash identically to a run straight through; `dry_price` survives the save.
- **The rule bid.** It is the recent price times 0.95, divided by `year_mult` (1.5). A tiny recent price gives the floor of 0.60. A large one (over about 1.66) means no rule bid, since the bid would pass the 1.05 ceiling. In the runs the first award is about 1.0 (turn 4) and later ones fall to the floor.
- **Gremios, abasto and tasa.** The order in the market is guild floor, then the contract's season price, then the tasa. With a tasa on water, `cap_of` takes the lower of the tasa and the season's price, as the market does.
- **Ontology.** Nothing that was listed lost an entry. Additions: 10 books, 7 keys, `obras.snapshot` in `turn_order`, and `also_set_in` on `events` (F4). I checked keys and books in 7 worlds: no key is missing in any of them. `rescate` and `sevilla` appear only with the 1586 start and `SAME_FOR_ALL`. The one book missing from the file is `player` (F5).
- **Tests that do catch their defect.** I put each defect back and the named tests failed:
  - season ignored: 2 tests failed;
  - seasons inverted: 3 failed;
  - market passes no turn: 1 failed;
  - no `year_mult`: 1 failed;
  - switch ignored: 1 failed;
  - fine at the flat price: 1 failed;
  - holder first whatever his price: 5 failed, the second-maker run among them.
- **Gate claims.** The golden history has the reason line for the move; ontology `--check` passes; the documents' E58/E59/E60 rows, plan and handoff edits say what the code does, apart from F2 and F6.

## Not checked
- The journal's one-price probe (25 against 11 units short, cisterns 5 against 6-7). The one-price row is not in the branch, so I could not re-run it (CANNOT TELL).
- The journal's census table (water prices of 0.87/1.18 against 0.71/1.13, 1,710 against 1,810 units short, cistern sizes 182 against 164, 295 contracts, 9 caught). It needs a census script over 6 × 200 turns that the branch does not ship (CANNOT TELL).
- Seed 123's slower growth: the journal itself marks it as not traced.
- `ruff` (not on the host).

## Asks
- F1: should the briefing bound include a house holding both abasto rows (raise the budget, or trim the abasto lines), or is a cast house that founds a cistern out of scope?

## Next
- Next: Bruno - the census table in the journal's water entry (prices by season, units short, cistern sizes) against a fresh count over the six scorecard seeds.
- Next: Danilo - E59's "a test keeps it" (DECISIONS.md:74) against what the test does (F2); `also_set_in`'s definition against what the generator writes (F4).

## State I left
- Scratch in the worktree's git-ignored `logs/tomas/`, as the caller asked: the exported `main` tree, probe scripts, two save files and run outputs. Deleted at the end. The other `_*.py` and `_gate.txt` files in `logs/` were already there and are not mine; I left them.
- Test runs on the host may have appended to the worktree's `logs/` (git-ignored). `tests/__pycache__` was already there when I started; I ran with `PYTHONDONTWRITEBYTECODE=1`.
- Reverse-order suite on the host: 801 passed, 16 skipped, 6 failed in 225 s. All 6 failures (`test_structure` 1, `test_seat` 2, `test_live_run_1207` 3) are `ModuleNotFoundError: flask` on the host, and each fails the same way run alone, so none depends on order. The same tests pass in Docker.
- No commit, no branch change.

## About my brief
- The guide puts scratch in `_crew_scratch/tomas/`; the caller said the worktree's `logs/`. I followed the caller.
- The guide says the quick suite takes 14-23 minutes in one process. On this host the sim ran far faster (all of `test_abasto.py` in 1.3 s), so the guide's times are not a guide here.
