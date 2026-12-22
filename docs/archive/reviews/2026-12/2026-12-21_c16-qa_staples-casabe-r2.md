# c16-qa — E80 step S3, casabe (branch `staples-casabe`), re-check — 2026-12-21
**Status:** AMBER. The fixes do what Daniel ruled, the money balances and the runs repeat in every world tried, and the gate passes. But the re-measured casabe figures halve what the maker bakes. The flour cap that round 1 reported still carries 8 to 0, for a reason round 1 got wrong. Three of the new behaviours have no test that fails when they break.
**Level:** 3 (asked: 3). **Round:** 2 on this topic. **Took:** about 25 min (21:54 to 22:19).
**Looked at:** commit 24a8989 on `staples-casabe` (code 339753b and 65117cf, documents ad3be97, merge of `main` 930af3a), code diffed against 2270c72; working tree clean before this note.

## Bottom line
The code fixes for findings 2, 6 and 8 work as ruled. On the 1586 start, the default roster and `ciudad`, the full turn logs are the same as at 2270c72, hash for hash; only the frontier moves. Before merging, three things need fixing:
- the journal's and §9's casabe figures (N2);
- the claim, made in the documents and in a test comment, that the new table stops the flour cap (N1);
- the missing tests (N4).

Two questions need Daniel: rum and cigars (N3), and how the frontier's poor eat (N5).

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`. Probes ran in `logs/tomas/` under `golden.clean_room`. I exported 2270c72 (round 1) and 930af3a (`main`) with `git archive` into that folder, to run them beside the branch.
- **Gate.**
  - GitHub's check on 24a8989 (PR #172): lint and ontology, core, agents, view and whole all succeeded.
  - `build_ontology.py --check`: up to date.
  - `golden.py`: unchanged.
  - Every test file in reverse order, one process (`test_fast.py --all --workers 1`, Docker): 1219 passed, 4 skipped, 1 failed, 555 s. The failure is the known git-state test (`tests/agents/test_run_log.py`, a worktree path).
  - `test_casabe.py` and `test_needs_n3.py` alone: 30 passed.
- **Round 1's reproductions first.**
  - `logs/_cb2.py` at the 1586 start on both trees: the same output.
  - The flour vote, seed 42.
  - The frontier at 150 turns, six seeds, on three trees.
- **Turn-log hashes, 2270c72 against the branch.** All identical:
  - `cartagena_1600`, 1586 start: seeds 1700 and 42, 200 turns;
  - `default`: seeds 1700 and 99, 150 turns;
  - `ciudad`: seed 7, 100 turns.
- **The frontier.**
  - 1600 start, seeds 1700, 42, 7, 11, 99 and 123, at 100 and at 150 turns, on `main`, 2270c72 and the branch.
  - 1586 start, seed 1700, 100 turns.
  - Council tasas on three seeds.
- **Money, saves and determinism.** Unexplained money was 0.0 on every turn of every run above. A save and load in the middle gave the same hash on:
  - `frontier`, seed 1700, turn 50 of 100;
  - `cartagena_1600`, 1586 start, seed 42, turn 40 of 100;
  - `default`, seed 1700, turn 30 of 60.

  `PYTHONHASHSEED` 0 and 4242 gave the same hashes for the frontier and the 1586 start.
- **Casabe going away in mid-run.** `cartagena_1600` with `ENCOMIENDA_ON=False`; the maker fails at turn 11.
- **Defects put back in memory** (pytest plugins with `-p`, over the nine casabe, needs, cabildo, abasto and staples test files: 161 tests):
  - the turn's refresh of `staples_absent` removed: 0 failed;
  - the brake's mover choice back to `_makes`: 0 failed;
  - the Indian towns never counted as bringing casabe: 0 failed;
  - `allowed_of` dropped from `asked`: 1 failed;
  - `allowed_of` dropped from `met`: 1 failed;
  - `allowed_of` dropped from `demand`: 0 failed. This one is harmless: the frontier hash is the same with and without it;
  - the ports allowed to quote yuca and casabe: 1 failed;
  - casabe and yuca out of `PRODUCT_ALCABALA`: 1 failed.

## Round 1's findings
1. **Changed.** The block is now measured at the 1586 start, but its new figures are wrong in four places (N2).
2. **Fixed as ruled.** `_poor_table` is every good with a share in `NEEDS_MIX["poor"]`. Two things remain: rum and cigars are left out where the poor buy them (N3), and the flour cap was never this table's doing (N1).
3. **Fixed.** `POLITICS_DESIGN.md:213` now reads the needs' table, casabe and the tribute stake.
4. **Fixed.** `test_cabildo.py:49-51` now names the marriage.
5. **Fixed.** Taking yuca and casabe out of `LOCAL_ONLY_GOODS` (the world's copy) or out of `PRODUCT_ALCABALA` now fails `test_yuca_and_casabe_pay_no_alcabala_and_never_leave_the_city`. Casabe's ask is tested off its base.
6. **Fixed as ruled.**
   - In the frontier the poor ask for no casabe: 0.0 on every turn of six seeds × 150 turns.
   - At my round-1 settings (150 turns), failures are now 3.83 a seed against `main`'s 3.0 (4.5 before the fix). Contentment from turn 50 is 0.554 against 0.551.
   - The journal's 100-turn figures re-run exactly (0.67 against 0.50; 0.556 against 0.558; 918 against 894). See N5 for the mix.
7. **Fixed.**
   - a. "A sixth, a third with the tribute": over turns 1 to 200, seed 1700, it is 0.166 and 0.325.
   - b. "A quarter less" is right.
   - c. 0.13 and 0.07 is about two to one, and 0.03 and 0.02 is three to two.
   - d. The comment now says 17 chains.
   - e. The `TOWN_SUPPLIES` comment is right.
8. **Fixed.** `_sells` counts `tribute_stock`. Its use at the mover choice is untested (N4).
9. **Still open, as the journal says.**
10. **Closed.** The no-effect line was reverted.

## Findings
1. **AMBER (run). The flour cap round 1 reported still carries 8 to 0. It never depended on the poor's table, and round 1 was wrong to say it did.**
   - **What I saw.** On seed 42, 1586 start, the bakery moves flour at 8.47 on turn 12, with the plaza at 15.0. On the branch `_abasto` is now False for every voter, yet all seven vote aye, as at 2270c72. The vote comes from `_rule_aye`'s last line (`c1600/orders/agent_actions.py:3784`): with no stake, the record with the mover plus his Honra. The cap holds 8 turns on both trees. The council's caps are the same in every run compared.
   - **Where the documents go wrong.** `ECONOMY_JOURNAL.md:1541` and `STAPLES_DESIGN.md:118` present the 8-to-0 flour vote as the old table's work. The comment at `tests/core/test_casabe.py:175` ("no stake, no agreement to cap Sevilla's flour") says more than `_rule_aye` does.
   - **Repro.** `logs/tomas/p3.py <tree> cartagena_1600 1586 42 30 flour`. It spies on `_rule_aye` and prints each vote with `_makes`, `_sells`, `_uses` and `_abasto`.
   - **Direction.** Say that the table changes one reason and not that vote. Whether a capped Sevilla flour is §8's open risk is a question for Daniel (Asks).
2. **AMBER (run). The "What casabe does" figures are wrong in four places.**
   - **What the maker bakes.** `ECONOMY_JOURNAL.md:1511` says 37 a turn (33 on seed 99), and `STAPLES_DESIGN.md:120` says "about 35". Measured from the works' `production_this_turn` over turns 51 to 200, it bakes 61.8 and 54.9. The figure in the documents is the yuca divided by the recipe's 2; the mill's output also counts `NPC_PRODUCTIVITY_MULT` (2.0) and the works' efficiency (`mill.py:332-334`). The households do buy 61.7 and 56.4 a turn from the maker.
   - **The price.** "2.0 to 4.9 against 6.0" (`:1513` and §9) are the script's eight sample turns. Over every turn from 51 to 200 it is 2.02 to 6.00 on seed 1700 and 2.46 to 6.80 on seed 99.
   - **The low points** (`:1514`). The maker's low is 50 at turn 47. `_cb2.py` counts turns from 0, so its "47" is turn 48, at 79. On seed 99 the farm's low is 17 at turn 52 and the maker's 59 at turn 55, both after "the first 50 turns".
   - **The Open list.** `:1558` still says "the maker's 30 a turn".
   - **Repro.** `logs/tomas/p4.py . 1700` and `. 99`, plus an inline sum of `production_this_turn`.
   - **Direction.** Take the figures from every turn and from the works' output, not from samples and the recipe.
3. **AMBER (run). Rum and cigars are left out of the poor's table where the poor buy them.**
   - **Why.** `_poor_table` (`agent_actions.py:3554-3558`) reads `NEEDS_MIX["poor"]` as written. `needs.mix` gives a good the row does not name the mean share of the goods it does name (`needs.py:100-104`). So in a world with rum and cigars the poor's drink is molasses 0.5 and rum 0.5, and their tobacco is cured tobacco 0.5 and cigars 0.5. Those worlds are the default roster, the frontier, `ciudad` and the 1650 and 1780 eras.
   - **Measured.** On `default`, seed 1700, turn 20, the poor's part of the town's demand is 0.347 for rum and 0.294 for cigars. Both are outside the table.
   - **What it breaks.**
     - the claim "every good with a share in the poor's needs" in `_poor_table`'s docstring, `ECONOMY_JOURNAL.md:1541`, `STAPLES_DESIGN.md:118` and `POLITICS_DESIGN.md:213`;
     - the test name `test_the_council_s_poor_table_is_what_the_poor_buy`.
   - **Effect.** None in the runs tried: the default hashes are unchanged.
   - **Direction.** Read the world's mix (`needs.mix` with `allowed_of`), or say "the row as written" (Asks).
4. **AMBER (run). Three new behaviours pass every test when broken.**
   - **The refresh each turn** (`engine.py:2218`). Without it, a world whose maker fails at turn 11 and has no towns goes on asking for casabe at its floor (2.9 a turn at turns 21 and 40). With it, the world asks for none from turn 12 and buys more maize. `test_a_world_where_no_one_makes_casabe_asks_none_and_eats_maize` calls `staples_absent` directly, so it does not see this. Repro: `logs/tomas/p5.py`, with and without `d_turn`.
   - **The towns** (`encomienda.py:71`). If the towns never count, then with the maker failed and the towns present, casabe is named absent. The branch gives the empty set, which is right. No test has the maker failed and the towns present.
   - **The brake's mover** (`agent_actions.py:3712`). Put back to `_makes`, no test fails. `test_an_encomendero…` tests the vote only.
   - **Direction.** One test for each.
5. **Low (run). In the frontier, casabe's share goes to all the poor's other foods, not to maize alone.**
   - **Measured.** On `main` the poor's basic food in the frontier is maize 0.81 and salted fish 0.137. On the branch it is maize 0.74 and salted fish 0.188; the middle's maize goes from 0.167 to 0.115.
   - **Against the documents.** It matches the comment at `config.py:264-265` ("goes to the need's other goods"). The ruling's words, "Maize only where none is made", can also be read as "the mix before casabe". The rest of the frontier gap to `main` may come from this.
   - **Repro.** `needs.mix(c, "basic_food", None, needs.allowed_of(e.town))` on both trees.
   - **Direction.** Ask Daniel (Asks).
6. **AMBER (read). The two rulings made after round 1 are not in the index.** `docs/project/DECISIONS.md:94` (E80) stops at S3's three answers. "The needs' poor mix" and "Maize only where none is made" are in the journal and §9 only. Direction: add them to the row.

## Acknowledged
- K3: the saves are pickles; this re-check tried saves of the same version only.
- K4: the cast and the order table live in modules; every probe ran in `clean_room`.
- K10: `engine.run_turn` did not grow. The two new lines are in `__init__` and `_town_regenerates`.

## Checked and sound
- **`_AllBut`.** Every reader of `allowed` in `needs.py` (`goods_of`, `mix`, `price_index`, `mean_weight`, and `demand`'s stand-in branch at `:258-260`) only tests membership; nothing iterates over it. The stand-in branch adds nothing for a blended world: the frontier hash is the same with `demand` given `None`.
- **Nothing else needs to drop an absent staple.**
  - `town.py:1174` filters by era after the needs, which ask for no absent staple.
  - `update_happiness`'s baskets (`_STRATA_GOODS`) never name casabe.
  - Contentment comes from `needs.met`, which uses `allowed_of`.
  - In the frontier, casabe and yuca have no trades, the price stays at 6.0 and the council moves no casabe cap.
- **The old row.** `_abasto` was the only reader of `STRATA_BASE_DEMAND["poor"]` that this change touched. `town.py` still reads the table for its baskets and class shares.
- **The houses' stake.** `staples_absent` excludes failed houses and farms (`land`). `tribute_stock` keys persist once the first tribute lands, so the stake does not flicker.
- **No new state outside the engine.** `staples_absent` is an attribute of the town and travels in the save.
- **The rest of this round's documents.**
  - The frontier and scorecard figures in the journal re-run exactly.
  - `sc_r1a`, `b` and `c` equal `sc_s3a`, `b` and `c` apart from their labels.

## Not checked
- The 24-seed run, which I did not re-run. Its six first seeds hash the same as before.
- Two engines interleaved: the new code adds no module state. Read only.
- `today_as_needs` without `allowed_of`: only `tools/needs_calibrate.py` calls it.

## Asks
- **Finding 1.** A councillor with no stake still agrees to the bakery's flour cap, by name and record. Should he? The options: leave it; or refuse a cap below what Sevilla's flour lands at (§8's open risk).
- **Finding 3.** Should the poor's table be the `NEEDS_MIX` row as written (no rum or cigars), or the world's mix (rum and cigars wherever the era has them)?
- **Finding 5.** Where no casabe is made, should its share go to maize alone (the mix before S3, maize 0.81), or to all the poor's other foods, as built (maize 0.74)?

## Next
- Next: Bruno - the maker's output from `production_this_turn` against "bakes about 37" (N2).
- Next: Danilo - "the poor's table": the `NEEDS_MIX` row as written against the mix `needs.mix` gives in a world with rum (N3).

## State I left
- This note is the one file written to the repository; it is not committed.
- My scratch folder, `logs/tomas/`, is deleted: probes, plugins, the two exports and the gate's output. The caller named `logs/` for scratch.
- `logs/pt/` (pytest's base temp) is left, as are the files of others: `logs/_c*.py`, `_d*.py`, `_cb2.py`, `_cb2_*.txt`, `_gh.py`, `_p1.py`, `_pc.py`, `_pr_cb.py`, `_wait.py`, `_wh.py`, `sc_*.txt`, `_test_runs/`, `decisions.jsonl`, `__pycache__/`. I ran `_cb2.py` without changing it.

## About my brief
- The guide still says scratch goes in `_crew_scratch/<name>/`. Here the caller set `logs/`, and I followed the caller.
- Round 1 put the flour vote down to the poor's table without testing the counterfactual. A vote finding should print each voter's reason, as `p3.py` does here.
