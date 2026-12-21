# c16-qa — Is `construction-contracts` fit for a pull request? Re-check of PR #11 N1-N2, PR #12 findings 1-5 and definitions findings 1, 4, 9, 10, 11; new work A, C, D and the fixes — 2026-12-04
**Status:** AMBER — the gate is green, money stays explained (largest unexplained move 0.11 in the 75 runs where I tracked it) and every re-checked finding is fixed or changed, but the money-bug fix makes a player's building drain to bankruptcy in 4 of 8 runs, failed wall contractors win the same stretch again and sink its materials, and the briefing's "bound" is broken by sections that have no cap.
**Looked at:** commit 9d2287c on `construction-contracts`, diff `48a3ef4..9d2287c` (13 commits); working tree clean at start.

## Bottom line
Fit for a pull request with the 1586 start off, the default, if Daniel accepts finding 1 or it is changed first: today a player's building can only lose cash, so half of them fail within 100 turns while the page shows a profit every turn. Before the wall is used in play, keep a contractor that has just failed from winning the same stretch again (finding 2), and test the "late" path (finding 5). Findings 3-9 are smaller: a balance change across every processing chain that nobody recorded, a briefing bound that is a sample, a tie rotation that is fair only in some orders, ruling E22 half built, and three house-rule slips.

## What I ran
Everything ran from the `construction-contracts` worktree (old code from `git archive 48a3ef4` into my scratch subfolder), with the interpreter the caller named and `PYTHONUTF8=1`. In my probes the decisions file went to `os.devnull`, the cast and the order table (`agent_actions._overrides`) were cleared, and the brain used the scripted provider (no key, no network). Scenario `cartagena_1600` (39 houses) unless a line says `default` (56). "Start on" means `START_1586_THIRDS = True`.
- Gate: `tools/build_ontology.py --check`: up to date. Full suite: **242 passed** in 94 s. `tools/golden.py`: unchanged.
- `tests/test_contracts.py` alone 27 passed (8 s); `test_obras.py` 63 passed (7 s); `test_construction.py` 19 passed (3 s). The suite with the test files in reverse order: 242 passed (98 s). `test_contracts` + `test_obras` under `PYTHONHASHSEED=987`: 90 passed.
- Mutation: 33 defects put back in memory one at a time by a pytest plugin (`-p`, nothing edited), each run against `test_contracts`, `test_obras`, `test_construction` and two tests of `test_sim` (111 tests, about 55 s each). Table under "Checked and sound".
- Probes (scripts in my scratch subfolder):
  - chains: output by chain and stage, imports, failed houses, 100 turns, both scenarios, seeds 1700 and 42, start off and on: on 48a3ef4, on head, on head with `Building.staffing_cap` removed, on head with the old tie rule (32 runs);
  - the wall's money: both scenarios, seeds 1700, 42, 7, 2024, start off and on, 100 turns (16 runs): instalments against prices, fines, the Crown's store, `crown_sales`, unexplained;
  - player buildings: PR #12 finding 1's reproduction (seeds 1700, 42, 7; Panadería, grain mill, Granja; start on), the same with a budget of 0 and with the house forced bankrupt; and 100 turns with the start off on 48a3ef4 and head (8 buildings each);
  - determinism: one full-log hash under `PYTHONHASHSEED` 1 and 987 (default, seed 7, start on, 60 turns); a save and load with an auction holding bids, with a stretch by remate under works, and with a stretch por administración under works (three runs): each equals the straight run;
  - goods and money through market Stage 1.5 on the building materials (40 turns, three runs, head and 48a3ef4);
  - the briefing: the fixer's worst case (seed 1700, start on, wall cried all run, 12 senders), and the same with 20 and 45 open debts owed by a cast house;
  - the 1586 draw over seeds 1-40 on both rosters; abandoned works per building (8 start-on runs); the depot's sales by house; `tools/works_solvency.py` (with the decisions file sent nowhere).

## Earlier findings, re-checked on 9d2287c
| # | Earlier finding | Now | How I know |
|---|---|---|---|
| PR #11 N1 | The depot's budget went to houses in roster order | **Fixed** (E21) | run: seed 1700, 100 turns, the first lot of a turn went to Tejar 14, Horno 13, Aserradero 10, Calera 8, Cantera 7 times (start off). Roster order put back fails 2 tests |
| PR #11 N2 | Stale depot figures in the findings log and the step 0b comment | **Fixed** | read and run: the dated line and the comment's "~1,700-2,200 PoE" match my runs (1,731 / 2,213 start off; 1,875 / 2,182 start on) |
| PR #12 1 | A player's new building abandoned under the start, money stranded | **Fixed**; one path left (finding 10) | run: 9 of 9 in service at turns 15-25 (was abandoned at 6-12). With a budget of 0, 5 of 9 works stall and are wound up: the house's cash goes back to the player and the building leaves the list and the worth; money stock unchanged. The tie-share removed fails 3 tests; the wind-up removed fails 1 |
| PR #12 2 | The page showed the deed price | **Fixed** | run: `player.building_prices()` equals the engine's charge for all 14 catalogue keys (150 / 350 / 500); `net_worth` = gold + `cost_paid`. Not served: Flask is not installed. Deed-based worth put back fails 1 test |
| PR #12 3 | The briefing budget had no headroom | **Changed**: offers are capped, but the bound is still a sample (finding 4) | run |
| PR #12 4 | The findings log out of date | **Fixed** | run: the new entry's table (cash by producer, houses failed, sound share, wall split, treasury, depot) reproduces on all four runs with `tools/works_solvency.py` |
| PR #12 5 | A stalled repair reopened and abandoned again | **Fixed for buildings; the pattern moved to the wall** (finding 2) | run: 8 start-on runs, no building's own work abandoned twice (0-5 abandonments a run). The cool-down removed fails 3 tests |
| Def. 1 | Step B spared every farm, credited to Daniel | **Fixed** (E16) | run: spared on both rosters = timber farm and mill, brick farm and mill, stone farm and mill, tile mill; every other farm is drawn. The comment cites Daniel's ruling. "Every farm" put back fails 1 test |
| Def. 4 | A damaged bodega stored at full | **Fixed** | full capacity put back fails 1 test |
| Def. 9 | Three meanings of "what a building costs" | **Changed** | read: the page, the charge and the worth now agree. `construction_cost` is still in every building snapshot (`buildings/base.py:434`) as the old calibration; no money path reads it any more (demolition salvages in kind; `add_building` refuses `pay_construction=True`) |
| Def. 10 | Documents describe the state before the fixes | **Partly fixed** | read: the findings log is current. The code still cites `REBUILDING_SYSTEM.md`, `CONSTRUCTION_ECONOMY_REVIEW.md` and `HANDOFF_2026-12-04`, which are only on `art-ashes` and `world-1586`; `muralla.py:5` adds `GAME_CONCEPT.md`, which is only on `human-seat` |
| Def. 11 | Masculine forms with feminine nouns | **Fixed** | masculine-only put back fails 1 test; the new wall and wear lines read right |

## Findings
**1. A player's building can only lose cash: half of them go bankrupt while the player is paid every profit. AMBER, run.** `player.py:671-688` (2e05d60, money bug 2).
- What I saw: `building_income` moves a turn's profit from the house to the player and leaves a loss in the house. The house's cash therefore never rises above where the turn started: it only falls. Over 100 turns, start off, 8 player buildings (Panadería, grain mill, Granja, Sastrería; seeds 1700 and 42, budget 200): 4 went bankrupt (turns 38, 42, 55, 63) after the player had been credited 538-1,977 from them. All four were profitable overall (player and house together, +185 to +1,626) and failed anyway. On 48a3ef4, 0 of 8 failed (that code made money, so its figures are not a fair comparison of profit).
- Reproduce: `e = SimEngine(seed=1700, scenario="cartagena_1600")`; `e.add_player("X", "comerciante")`; `e.player.gold = 5000`; `pb = e.add_player_building("grain", "finisher", operating_budget=200)`; run 100 turns. `pb.agent.gold` falls at every loss and never rises; the house is bankrupt at turn 63.
- Breaks: no money rule (money is conserved, which is the fix's point), but the player's game changes without a word: the page reports a profit each turn and the building fails. The test checks one loss turn only (`tests/test_contracts.py:131`).
- Direction: sweep only cash above the operating budget, or sweep the net both ways (a loss drawn from the player); Daniel to choose (Ask 1). Add a long-run test.

**2. A wall contractor that fails wins the same stretch again and sinks its materials again. AMBER, run.** `muralla.py:153-166` (the `late` failure), `muralla.py:117-150` (the BID gates have no bar after a failure).
- What I saw: start on, `default`: on seed 7 the Calera failed stretch 3 times and the Tejar another stretch twice; on seed 2024 the Calera and the Aserradero each failed one stretch twice. 19 of the 21 failures in my 16 runs are `late` (not standing by award + 4 + 6 turns). On `default` 2024 the treasury paid 1,285 on 7 failed contracts and took 619 back in fines; 9 abandoned works sank 1,718 PoE of materials and labour. Money stays explained.
- Reproduce: `config.START_1586_THIRDS = True`; `SimEngine(seed=7, scenario="default")`, 100 turns; wrap `obras.WorksBook._abandon` and count by building: the same `Lienzo` appears 3 times with owner "Calera de la Bahía".
- Breaks: the claim behind finding 5 of PR #12 (no repeat abandonments) returns for the wall; the cool-down of c7103d6 does not reach it (`_abandon(w, events, "late")` passes no turn, and BID does not ask `obras.cooling_down`).
- Direction: bar a house that failed a stretch from bidding for some turns (a rate gate), or look at why the Calera cannot finish 30 piedra + 15 cal in 10 turns.

**3. The hiring cap is a balance change for every processing chain, recorded only for the sawmill. AMBER, run.** `buildings/base.py:266-289` (731a1f4).
- What I saw, head against head with the cap removed (8 runs of 100 turns: both scenarios, seeds 1700 and 42, start off and on), geometric mean of output: gold mill 0.70 (down 25% or more in 6 of 8 runs), indigo mill 0.67 and workshop 0.69, cacao workshop 0.82, tobacco farm, mill and workshop 0.84-0.85; the other stages 0.80-1.14. Failed houses 61 → 38 over the 8 runs; imports 1-16% lower in 7 of 8.
- Cause: the cap binds mostly as "starved" (inputs in hand cannot work the hands it has). Seed 1700, start off: the gold mill is starved at its hiring step in 85 of 100 turns, the molasses mill 122 of 200, cured tobacco 109 of 200. A mill buys inputs in proportion to its hands (`buildings/mill.py:135-138`), so under a shortage it cannot grow its share of the input.
- Breaks: nothing ruled; the commit's numbers are about the sawmill only, and the golden file's reason names no other chain.
- Direction: record the effect in the findings log, or limit "starved" to the shedding case. Next: Bruno.

**4. The briefing's "bound" is a sample: sections without a cap still grow. AMBER, run.** `cerebro/cerebro_cartagena.py:1093`; `politics.py:251-267` (debts and cases, one line each, no cap); `cerebro/cerebro_cartagena.py:650-656` (gremio members and breaches, no cap).
- What I saw: the fixer's worst case measures 6,528 here (Compañía de Algodón). The same case with 20 open debts owed by Casa Aguirre: 6,575; with 45: **7,439**, over the 7,000 budget, and the schema 1,485, over 1,450.
- Reproduce: the test at `tests/test_sim.py:1200`, plus `e.politics.lend(0, <other house>, "Casa Aguirre", 100, 0.05, 999, "loan")` 45 times before the turns.
- Whether a live run reaches 45 open debts: CANNOT TELL (only agents lend; nothing caps the number of loans a house holds).
- Breaks: "a bound, not a sample" (the comment and 52e469c).
- Direction: cap the debt and case lines as the letters are capped, or call the budget a measured margin.

**5. The wall's commonest failure has no test, nor has the retention. AMBER, run.** `tests/test_contracts.py`.
- Mutations that pass all 111 tests: the `late` deadline removed (`MURALLA_GRACE_TURNS = 10000`); the retention removed (`MURALLA_RETENTION_SHARE = 0`, so the builder has 80% of the price before the stretch stands).
- `late` is 19 of the 21 failures I saw (finding 2).
- Direction: a test that lets a won stretch run past its due turn, and one that checks the paid share before and after the stretch stands.

**6. Equal bids take turns only when they are the whole list or contiguous. AMBER, run (claim false in a case; weak test).** `market.py:108-117`.
- `rotate_ties` rotates over the positions of all bids for the good, not of the tied group. Over 120 turns:
  - bids `[hi 20, a 18, b 18, c 18]`: a is first among the ties 60 times, b 30, c 30;
  - 20 higher bids posted before `a, b, player`: a 110 times, b 5, player 5 (the old bias, nearly).
- The test (`tests/test_contracts.py:440`) puts the higher bid last, where the rotation happens to be fair; with it first, its `firsts == {"a","b","c"}` fails.
- In two real runs the earliest-posted bid of a tie group was first 59 times against 64.6 expected (seed 1700, start on) and 26 against 30.3 (`default` 42), so the harm is small today.
- Direction: rotate within each tied group. Change the test to put the higher bid first.

**7. Ruling E22 is half built: the stone share of the razed, and the wall's dates. AMBER, run and read.**
- The draw (`config.py:1121-1129`): run over seeds 1-40, stone is 10.7% / 12.1% of the drawn buildings and 22.1% / 27.3% of the razed (`cartagena_1600` / `default`); a stone building is razed 0.69 / 0.75 of the time. The config comment states these figures correctly. E22 says two thirds of the 248 were stone and tile, "most of the razed third in the stone core". With `START_1586_MATERIAL_ODDS` unchanged, that cannot be reached; the fixer says so in the comment, and the commit is titled "stone is razed (Daniel)".
- The wall: with the start on, the first stone stretch is cried at turn 12-49 and stands at turn 34-55 (four runs). E22: "no wall at turn 1, Antonelli's timber line from 1595, stone from 1609". The wall has one material (stone) and no date gate. At 4 turns a year from 1586 (`TURNS_PER_YEAR`), turn 12 is 1589. No year is attached to a turn in the code, so CANNOT TELL which year a turn is under the start.
- Direction: Ask 3. Next: Danilo.

**8. A number outside config. AMBER (house rule), read.** `muralla.py:400`: the briefing's example bid is `cost * 1.15`. Direction: a `MURALLA_*` constant.

**9. `engine.run_turn` grows by 17 lines, partly without a reason given. AMBER (K10 limit), run.** 1,016 lines on 48a3ef4, 1,033 on head (counted by the parser). 2e05d60 adds the 7-line `crown_sales` block (`engine.py:2465-2470`) and does not mention `run_turn`. 91b23da says "three one-line hooks" and adds five lines (`engine.py:1830-1832`, `2321-2322`). Direction: say so in the commit, or move the block into `town.py`.

**10. Nit, run (forced): a player's new work abandoned for "bankrupt" is not wound up.** `obras.py:254-256`: the wind-up runs only after `stalled`. With the house forced bankrupt at turn 2, the work is abandoned at turn 3; the building stays in the player's list and worth (500), and the player's cash stays in the house (627 on seed 1700). In unforced runs a player's house does not go bankrupt during its work. Direction: wind up on both reasons.

**11. Nit, run: BID is a new verb the player cannot use (A4).** No route in `play_server.py` calls `agent_actions`, and nothing there shows the wall. `test_a_players_building_house_bids_through_the_same_gates` calls the gate with the house's name directly, which no route does. This adds one verb to the A4 gap.

## Acknowledged
- K4: two engines in one process not tried again; the wall's state lives on the engine (`sim.muralla`), and the tie rotation reads `market.turn`.
- K5: the golden run reaches the wall (cried at turns 38-39), wear and the depot's rotation; still not the player's paths or failed contracts.
- K10: see finding 9. `play_server.py` shrinks from 5,736 to 5,728 lines (the commit says 3 lines shorter; it is 8).
- A4: see findings 10 and 11. Player buildings do not wear and the 1586 start does not touch them, so the player's REBUILD/REPAIR gap did not grow.
- A3: the rule houses bid through `aa.apply` (the licence gate removed fails 3 tests).

## Checked and sound
- Money through the wall (16 runs): no stretch was ever paid more than its price; what the treasury paid equals the sum of `paid_this_turn`; every stretch that stands by remate is paid in full; `owed()` equals price minus paid on the stretches still under works; every fine was paid in cash (no open Crown debt at the end). The Crown's store holds 0-42 piedra and 0-21 cal at turn 100, only with a stretch por administración under works. `crown_sales` reached the treasury on `default` (30-199 PoE a run, 1-7 turns); on `cartagena_1600` there was no stimulus food to sell. Largest unexplained in any of my runs: 0.11.
- Pro rata sharing creates and loses no goods. Three runs of 40 turns (2,545 fills, 98% fractional): goods and money balance through Stage 1.5, except 0.36 cal created at turn 4 on seed 1700 (start on). The Calera offered 1.0 cal while holding 0.64, and the seller's stock is floored at 0. The same happens on 48a3ef4 (0.02 cal at turns 5 and 16), so it is not the sharing (Next: Walter).
- Determinism: one full-log hash under two `PYTHONHASHSEED`s. A save and load equal the straight run in three cases: mid-auction with bids, mid-remate, and mid-administración (seed 7, start off, saved at turn 54).
- The C fixes: the reserve's Crown units sold go to the treasury, not CAMPO; the player's loss counted once; demolition makes no money. Each fails its test when put back.
- Wear draws from `sim.rng`: the global generator put back fails 4 tests, including two determinism tests.
- The 1586 numbers in `config.py` and the findings log reproduce.
- Mutation table (each defect put back alone; tests that fail):

  | Defect | Fail | Defect | Fail |
  |---|---|---|---|
  | reserve sale all to CAMPO | 1 | lowest bid → highest | 1 |
  | player loss counted twice | 1 | no penalty | 1 |
  | demolition refunds gold | 1 | admin at the remate cost | 1 |
  | player buildings wear | 1 | licence gate gone | 3 |
  | wear on the global generator | 4 | a second bid may be higher | 1 |
  | depot in roster order | 2 | floor share gone | 1 |
  | ties by posting order | 1 | **late deadline gone** | **0** |
  | no tie share | 3 | **retention gone** | **0** |
  | no hiring cap | 2 | means check gone | 1 |
  | Crown units for sale | 3 | Crown sales dropped | 3 |
  | no cool-down | 3 | `people.tick` old loop | 1 |
  | damaged bodega at full | 1 | player pays the deed | 8 |
  | no wind-up | 1 | offers uncapped | 1 |
  | every farm spared | 1 | old raze weights | 1 |
  | masculine only | 1 | worth = deed | 1 |
  | no Crown stock kept | 4 | whole price at the award | 1 |

  Every defect but two is caught. A first try at the means gate (both config values set to 0) passed, because the test sets the cash to `MURALLA_BID_MIN_CASH - 1`; removing the check itself fails 1 test, so the gate is covered.

## Not checked
- The player's page in a browser (no Flask); read only.
- A live model: only the scripted provider.
- Two engines in one process (K4).
- Whether the claims of 91b23da's state ("sound share 0.65 / 0.67 before") hold: I did not export 91b23da.
- Whether a live run can reach 45 open debts for one house (finding 4).

## Asks
1. A player's building: sweep only the cash above its operating budget, sweep losses from the player too, or keep "profits out, losses stay" and let the player top up?
2. A contractor that fails a stretch of the wall: barred from bidding for some turns, barred from that stretch, or free to bid again?
3. E22: raise stone's share of the 1586 stock so that two thirds of the razed can be stone, or accept "about twice its share"? And should the wall wait for a date (timber line, then stone from 1609), and which year is turn 1 under the 1586 start?

## Next
- Next: Bruno - the player's swept income against the house's cash over a long run (finding 1); and the chains' output with and without `Building.staffing_cap` (finding 3).
- Next: Walter - trace a sell order larger than the seller's stock (the Calera's 1.0 cal against 0.64 held, seed 1700, start on, turn 4).
- Next: Danilo - which calendar year a turn is under the 1586 start, against E22's 1595 and 1609 (finding 7).

## State I left
- My scratch subfolder `_crew_scratch/tomas_contracts/` (scripts, outputs, the exported 48a3ef4 tree, a brain journal) is deleted. `_crew_scratch/` itself is left, empty; it did not exist in this worktree before me. The contracts worktree is clean (`git status` shows nothing).
- `logs/` in the contracts worktree was written by the suite and the mutation runs: `_test_decisions.jsonl` (13:35), `decisions.jsonl` (grown to about 170 MB, 13:49), `cerebro_journal.txt` and two journals rotated by those runs (`cerebro_journal_20261204_133238.txt`, `cerebro_journal_20261204_134907.txt`). `cerebro_journal_20261204_130348.txt` and `logs/_pytest/` predate me. My own probes wrote to `os.devnull` and to my scratch subfolder.
- No git writes; I did not use `merge-tree`. In the crew worktree only this note is new; no other agent's files were seen in either worktree.

## About my brief
- The installed brief says to use the `.venv` inside the Cartagena folder; there is none, and the caller and the machine name another interpreter. The caller's interpreter was used, as the guide says.
- The guide points to `clean_room` in `tools/golden.py`; this branch still has no such function, so I did its three steps by hand (the order table is `agent_actions._overrides`, a name worth putting in the guide).
- The caller's machine-wide rule to query a code graph before searching does not apply to this repository (no graph); the guide's "Rules from other projects" covered it.
