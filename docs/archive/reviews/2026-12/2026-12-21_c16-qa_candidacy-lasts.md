# c16-qa — a Cabildo candidacy lasts until withdrawn (ruling A31, `WITHDRAW`) — 2026-12-21
**Status:** AMBER. Claims (a) to (e) hold in every case I tried. The golden run moved only through house A's lasting STAND, and no money figure moved. Five behaviours the change claims still pass the tests when I break them. A voter whose candidate withdraws loses its vote without being told. The design page says the chronicle records a withdrawal, and it does not.
**Level:** 3 (asked: 3; `c1600/systems/cabildo.py`, `c1600/orders/agent_actions.py`, `tests/golden/`). **Round:** 1 on this topic. **Took:** about 20 min (first command 21:19, last 21:40).
**Looked at:** commits 533eac7 and 9043e80 on `candidacy-lasts` (draft PR #169), against 373e408 (`origin/vote-fixes`). Working tree clean.

## Bottom line
The engine side is sound. Rule-only worlds play the same turns, a save and load in the middle changes nothing, the money is unchanged, and the briefing loses nothing. Before you mark it ready:
1. Add the missing test cases (Finding 1).
2. Decide whether a voter whose ballot a withdrawal voids is told (Finding 2).
3. Either add a chronicle line for a withdrawal or reword §15 (Finding 3).
4. Keep a house that leaves the cast from standing forever (Finding 4).

## What I ran
I used the interpreter the caller named, with `PYTHONUTF8=1`. Base (`origin/vote-fixes`) and head were exported with `git archive` into `_crew_scratch/tomas/`. Every probe world had `DECISIONS_FILE` set to `os.devnull` and the journal in scratch.
- **GitHub's check.** The PR is stacked on `vote-fixes`, and the API shows 0 check runs on 9043e80, so I ran the gate myself.
  - `ruff check .` in the `cartagena-game` image on `git archive HEAD`: all checks passed.
  - `tools/build_ontology.py --check`: up to date.
- **Whole suite.** `tools/test_fast.py --all --workers 4` gave 1,171 passed, 4 skipped and 1 failed, in 114 s. I ran it again with the 97 test files in reverse order: the same counts, in 124 s. The one failure both times is the known `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash` (the container has no `.git`).
- **`tests/core/test_cabildo.py` alone:** 22 passed, 3 s.
- **Fingerprints** (claim a). `tools/turn_fingerprint.py --write base` on base gave a file identical to the author's `before.json`. `--compare base` on head: all 9 worlds (310 turns) give the same turn logs, but every saved world differs. I then reran the head worlds with `CabildoBook.lasting` popped before the save (it was `[]` in every world): every turn and every saved world was the same as base.
- **Golden** (claim b), on `cartagena_1600`. Head: unchanged, and unchanged again under `PYTHONHASHSEED` 1 and 98765. Against base's file, only 9 `log.*` sizes of `scripted seed 1700` moved. With `CabildoBook.stand` forced to `lasting=False` in memory, head matches base's file exactly. `largest_unexplained_money_move` stays 0.0 in all three runs.
- **Defects put back** with a pytest plugin (`-p`), 15 defects over `test_cabildo.py`. The 6 defects that survived were then run over the 133 non-slow tests in 10 election-related files (`test_brain`, `test_brain_cabildo`, `test_briefing_review`, `test_options_and_wake`, `test_cabildo`, `test_politics`, `test_laurels_and_wants`, `test_prologue`, `test_ontology`, `test_sim`).
- **Probes.** Unless noted, a probe ran on both `cartagena_1600` seed 1700 (cast Casa Aguirre) and `default` seed 42 (cast Ahumadero El Humo).
  - `probe.py`: the menu and the schema before and after STAND, and between elections; STAND refused while the candidacy lasts; the tab line; the Governor; a save and load between the elections (same turn logs for 4 turns, redeclared at the canvass); bankrupt at the canvass; a save without the field (`lasting` deleted from `__dict__`), loaded and run for 5 turns, then STAND.
  - `probe3.py`: a second cast house votes for A, A withdraws, and I followed the chronicle, the news and the brain's wake.
  - `probe4.py`: an offline brain at the second canvass, seated and unseated.
  - `probe5.py`: the money and a second engine alive in the same process (`default` s42 and `cartagena_1600` s123), under `PYTHONHASHSEED` 0 and 777; a house removed from the cast.
- **Briefings.** `tools/agent_briefings.py write` on base and head, then `compare`. The bound (`test_briefing_bound.py -k every_list`) with the budget set to 1 so that it prints its worst case, plus three variants: cast heads wanting an office, a lasting cast house that is not a candidate, and both.

## Findings
**1. AMBER (run). Five claimed behaviours have no test that fails when they break.** The test is `tests/core/test_cabildo.py:524`. Each defect below, put back in memory, passed `test_cabildo.py` and the 133 tests in the 10 files above:
- `redeclare` ignores `alive`. Claim (c) says a dead or bankrupt house's candidacy is dropped.
- `withdraw` records no `withdrew` event (claim c).
- The STAND gate checks only `book.candidates`. A lasting house between two elections could then STAND again; that refusal is part of claim (c).
- The menu offers WITHDRAW only to a house that is a candidate. A lasting house between elections would then see STAND and no WITHDRAW, against claim (e).
- `order_from_json` refuses `{"verb":"WITHDRAW"}` with "verbo sin forma JSON", against claim (e), the typed parser.

The other ten defects each fail the test: never lasting, always lasting, no redeclare, ballots kept, lasting kept, candidate kept, the WITHDRAW gate open, `lasting` left out of the snapshot, the old tab line. An eleventh, `order_text` without WITHDRAW, behaves the same: the fallback already prints "WITHDRAW".

Direction: assert the following.
- Between the elections, `STAND` is refused and the menu has WITHDRAW and no STAND.
- After a WITHDRAW, `withdrew` is in the turn's Cabildo events.
- A bankrupt lasting house is not redeclared and leaves `lasting`.
- `order_from_json({"verb":"WITHDRAW"})` parses.

**2. AMBER (run). A model voter whose candidate withdraws loses its vote without being told.** `CabildoBook.withdraw` (`c1600/systems/cabildo.py:127`) voids the ballots, "those voters may vote again". Nothing tells them.
- `politics_news` (`c1600/brain/cerebro_cartagena.py:922`) speaks only on a turn with a `stood` event.
- `_news_that_wakes` (`:2028`) counts the voter as already told about this election.

Reproduction (`probe3.py`):
1. `cartagena_1600` s1700, cast Casa Aguirre and Compañía de Algodón. Aguirre STANDs on turn 2.
2. On turn 3 the names come out. Algodón votes for Aguirre and is marked told (as the brain does).
3. Aguirre orders WITHDRAW, and Algodón's ballot is gone.
4. On turn 4, Algodón's news is `[]`. `_news_that_wakes` returns `[]` with no other reason; with another reason it returns that reason without the election line.
5. On turn 5 Algodón is not among the voters.

Rule voters are not affected: they vote on election day. Direction: a news line for a house whose ballot a `withdrew` event voided, or count that house as not told.

**3. AMBER (run). The design page says the chronicle records a withdrawal, and it does not.** `docs/core/POLITICS_DESIGN.md` §15 says "the chronicle has a `withdrew` event". The event is in `turn_log["cabildo"]["events"]`, but `chronicle_lines` (`c1600/systems/cabildo.py:333`) has no branch for it. In `probe3.py`, turn 4's chronicle has no line naming Aguirre, while a candidacy is told there ("Se presentan a la elección del Cabildo: ..."). A spectator never learns that a candidate stepped down. Direction: add a chronicle line, or make §15 say "the Cabildo's events".

**4. AMBER (run). A lasting candidacy outlives the house's place in the cast.** `CabildoBook.redeclare` (`cabildo.py:138`) stands again every house in `lasting` that is alive, whoever plays it now. Ruling A31 and §15 say a rule house decides again at each canvass, and a rule house never orders WITHDRAW.

Reproduction (`probe5.py`, `cartagena_1600` s1700):
1. Cast Bodega del Puerto, the poorest house with buildings. It STANDs on turn 2.
2. Set `PERSISTENT_HOUSES` to the empty set, so the house is rule-played (`_rule_house` is True).
3. Run 20 turns. It stands on turns 3, 7, 11, 15 and 19.
4. In the same world with the house never cast, it stands on none of them.

Reach: a save restores its cast (`c1600/sim/worldstate.py:116`), so this needs a cast change inside one process (`tools/agent_trial.py`, `tools/seat_desk.py`; K4). Direction: redeclare only houses that are not rule-played, or drop them from `lasting` at the canvass.

**5. AMBER (run). Two briefing figures are not reached.** First, the case that round 1 of vote-fixes measured (F3, cast heads wanting an office) is now 9,545 tokens. `cerebro_cartagena.py:1301` still gives 9,533 for that case, and the new clause names only the bound's 9,520 to 9,532. Second, no briefing in the bound or in the `agent_briefings` worlds holds a lasting house. The compare's added lines include no WITHDRAW form and no "Your candidacy lasts" line, so "nothing lost" does not cover the new state.

Measured: plain 9,532; heads wanting an office 9,545; a lasting non-candidate tab line forced onto the bound 9,558; both 9,571. The last two put the lasting line beside a STAND form and a full field, which a real world does not produce. All four are under the 10,000 budget. Direction: write 9,545 in the comment, and give `agent_briefings` a world in which a cast house STANDs.

**6. Low (read). `tools/seat_desk.py:287` knows `stand` and not `withdraw`.** It is not in the help at `:28` either. A person at the desk is cast (`:65`), so a STAND there now lasts and cannot be taken back. Direction: add `withdraw`.

**7. Low (read). The counts from `logs/decisions.jsonl` now undercount candidacies.** `tools/politics_count.py:16` has no WITHDRAW. A redeclared candidacy does not pass `apply`, so the decisions file shows one STAND per house for any number of elections. A recount of the audit's "stood in N of M elections" from that file would come out low. Direction: add WITHDRAW, and count `stood` events from the turn log.

## Previous round (vote-fixes, answered by 373e408), briefly
- F1 and F2: fixed. `_standing_vote` reads the memory, and `test_a_house_that_stands_keeps_a_vote_it_chose_itself` is there.
- F3: written down as 9,533, not added to the bound. That figure is now 9,545 (Finding 5).
- F4: fixed. The wording is "your head wants an office: no seat without standing".
- F5 and F6: fixed. `POLITICS_DESIGN.md:209`, `TOKEN_ECONOMY.md:100`, `cerebro_cartagena.py:2034` and `house_memory.py:96` now carry the self-vote.

## Acknowledged
- K4: the cast and the order table live in modules, so every probe set and cleared them. Finding 4 is the case where the cast changes inside one process.
- K10: no lines added to `engine.run_turn`, `play_server.py` or `build_html`.

## Checked and sound
- **(a), run.** 9 worlds give the same turn logs, and the saved worlds are the same once `lasting` is dropped.
- **(b), run.** Only the scripted world moved, and the cause is the lasting STAND alone (forcing `lasting=False` restores base's figures). No headline or money figure moved. Unexplained money is 0.0 in the golden run and in every probe world, the default roster included.
- **(c), run.**
  - WITHDRAW removes the house from the candidates and from `lasting`, voids ballots for it, and records `withdrew` in the Cabildo events.
  - STAND is refused while standing and while lasting, with the quoted reason.
  - A house that withdraws may STAND again in the same canvass.
  - A bankrupt house is dropped at the canvass.
  - A save without the field loads, runs and accepts STAND, and its snapshot omits the key.
  - A save and load between the elections gives the same turn logs, and the house is redeclared.
- **(d), run.**
  - At the second canvass the redeclared house votes for itself with no call (offline brain, 0 calls), both unseated and with a seat.
  - The Governor's STAND and WITHDRAW are refused ("el Gobernador no dirige una casa").
  - A conviction or an expulsion unseats a house and leaves its candidacy, as it does for a rule house's.
- **(e), run.**
  - The compare: 213 briefings pair one for one, nothing is lost, and the bound goes from 9,520 to 9,532.
  - The menu and the schema enum show STAND xor WITHDRAW, as claimed.
  - `parse_action`, `order_from_json` and `order_text` take WITHDRAW. `seat_play` has its label.
  - A preview restores the book (deep copy).
- **Determinism, run.** Identical logs with a second engine alive in the process and under three hash seeds. `redeclare` keeps the list's order.
- **Gates (read).** `redeclare` stands houses without `apply`. STAND's gates (an election ahead, not already standing, the house alive) are all met at that point, so it bypasses no gate.
- **Invariants (read).** No new constant, no module state, no edit to `run_turn`. The ontology is regenerated, not edited by hand. Verb count 52 (`len(VERBS)`), matching `docs/agents/STATE.md`. The register line A31 and §15 match the code, apart from Finding 3.

## Not checked
- A real model's use of WITHDRAW, or of the lasting tab line. There were no model calls.
- The view's spectator page with a withdrawal. The venv lacks flask, so I only read `spectate.py:1310`, which shows candidates and seats and nothing about withdrawals.

## Asks
- Finding 2: should a house whose ballot a withdrawal voids be woken to vote again (a call), only told at its next decision, or left as it is?

## Next
- None needed. If Finding 2 is answered with a news line, Walter could trace it in a live run.

## State I left
- `_crew_scratch/tomas/` is deleted: the exports, the probes, the plugins, the saves and the outputs.
- Early on, one single-process pytest run wrote its `tmp_path` to pytest's default folder under the user's temp directory. I removed that one numbered folder, and every later run used `--basetemp` in scratch. The other numbered folders there belong to other sessions and were left alone.
- The containers `tools/test_fast.py` started were removed by the tool. I also ran one throwaway `--rm` container for ruff.
- Seen and left alone: `scriptoutputs/fingerprints/before.json` and `scriptoutputs/briefings_cand*.jsonl` in the worktree (the author's, ignored by git), and the running containers of other projects.

## About my brief
- The brief says to read GitHub's check. A PR stacked on another branch gets none, so I ran the gate by hand, as last round.
- `tests/core/test_cabildo.py` uses `tmp_path`. On a machine that forbids the temp folder, the guide's test command needs `--basetemp` in the scratch subfolder. The guide could say so.
