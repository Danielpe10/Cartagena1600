# c16-qa — branch `fiel-ejecutor` (the Fiel Ejecutor, E54-E57) — 2026-12-18
**Status:** AMBER. The money claims hold, as do the cap, the office and save/load, in every case tried (unexplained 0.0 on 11 runs). Five things are open: a crash path on ACCEPT, the reserve priced over the tasa, a budget figure that is not the worst case, gates with no test, and a rule bribe sized from the wrong acta.
**Level:** 3 (asked: none named; `c1600/systems/`, `c1600/sim/`, `c1600/orders/`, `tests/golden/` set it). **Round:** 1 on this topic. **Took:** about 21 min (08:39 to 09:00).
**Looked at:** commit `9f838cb` on `fiel-ejecutor` (base `main` at `5e34942`); working tree clean.

## Bottom line
It can merge once F1 to F3 are fixed or accepted by Daniel. F1 is a one-line gate fix. F2 needs a ruling: should the city's reserve be held to the tasa? F3 is a test and two numbers in comments and documents. F4 to F9 are small. On seed 11 the houses' share of money rises from 0.778 to 0.939. That rise is not noise and it is not caused by Honra. The office's fines push the run into a state the city already reaches on seed 42 with the office off: the middle class spends its savings instead of hoarding them (details under "Checked and sound", Q9).

## What I ran
Interpreter: the one the caller named, with `PYTHONUTF8=1`. Unless a line says otherwise, the scenario is `cartagena_1600`.
- Gate: `tools/test_fast.py --all` in Docker gave **841 passed, 2 skipped** (100 s). The quick suite with the test files in **reverse order**, one process (`--workers 1`), gave **818 passed, 2 skipped** (250 s). `ruff check .` passed. `build_ontology.py --check` reported "ontology up to date". `tools/golden.py` reported "golden run unchanged". `tests/test_fiel.py` alone: 24 passed.
- **Office off against `main`** (`main` exported with `git archive`): the full turn log was hashed turn by turn on seed 1700 (1600 start, 60 turns), seed 11 (1586 start, 60 turns) and `default` seed 42 (40 turns). **Identical** on all three.
- **Office on**, a per-turn probe on seeds 1700, 42, 7, 11, 99 and 123 (1586 start, 200 turns), and on seed 1700 and `default` 1700 and 42 (1600 start, 100 turns). It checked: unexplained money; that every `over_cap` (house, good) pair had an OVERCHARGE standing at that market; that no house's trade went over its `cap_of` without one; that the officer is `sorted(regidores)[t % n]`; that no officer inspects himself; and it counted the journal's figures.
- **Other conditions:** office on with no breach (`FIEL_RULE_SHORT=1e9`); `PYTHONHASHSEED` 1 to 4; two engines advanced in turn in one process; a save and load at turn 40 with 2 actas open, then 40 more turns.
- **Defects put back in memory** with a pytest plugin. Each was run against `test_fiel.py`.
- **The budget test** with a spy on the prompts, and again with one cast house as the only regidor.
- **Seed 11:** five variants plus nine perturbed runs.

## Findings
**F1 — ACCEPT of a bribe whose payer has failed raises `AttributeError`** (run). `agent_actions.py:2174-2183` (`_terms_gate`, BRIBE) finds the payer with `_find_agent`, which returns bankrupt houses too. `fiel.py:148` (`bribe_taken`) uses `fiel._find`, which skips them, and then does `payer.gold -= amount` on `None`. Repro: in the `city` fixture of `test_fiel.py`, after `_caught` and `BRIBE 30`, set `bankrupt = True` on the butcher, then `aa.apply(e, off, "ACCEPT <id>", e.turn)`. Result: `AttributeError: 'NoneType' object has no attribute 'gold'`. No money moves and the letter stays open. The rule-driven path is shielded, because `messages.sweep` (`engine.py:1921`) closes letters from failed houses before `rule_house_answers`. A model-played officer is not shielded. The brain catches the exception, so the rest of that answer's message batch is lost. `preview` also says "aceptaría" for that letter. Breaks: the gates decide, not an exception. Fix: in the BRIBE branch of `_terms_gate`, use `_alive(sim, frm)` and `_alive(sim, to)`, and return "standing" when either is false.

**F2 — An overcharge pulls the city's reserve over the tasa, and the plan says the opposite** (run and read). `market.py:1155-1165`: the reserve (`ENDOWMENT`) sells only after every offer, the overcharger's included, at "the good's price so far this turn". That price now includes sales over the cap. Probe (`cartagena_1600`, 1586 start, 200 turns), counting sales over the tasa by anyone not a house:

| Seed | Office off | Office on |
|---|---|---|
| 1700 | 15 sales, 44 pesos over | 98 sales, 543 pesos over |
| 11 | 11 sales, 60 pesos over | 112 sales, 667 pesos over |

Mostly the reserve's grain and fresh fish. Households pay this money to `CAMPO` (outside). The flow is named, so unexplained stays 0. `PLAN_FLEET_WATER_ABASTO_CENSOS.md:71` says "The town buys them only after every cheaper offer, the imports and the reserve included". For the reserve this is false. Breaks: a statement in a document, and the tasa as law (E54) for the city's own stock. Fix: ask Daniel whether the reserve sells at `min(price so far, tasa)`. Then make the plan line say what the code does.

**F3 — The briefing's worst case is not 9,644, and the schema's comment is stale** (run). The test runs 16 turns. Its two cast regidores take the office turn about, on the same parity as the long censo-arrears line (`tests/test_sim.py:1359-1378`, `1428-1430`). So the INSPECT line never shares a briefing with the longest other lines.

| Briefing | Tokens |
|---|---|
| Worst the test sees (no INSPECT in it) | 9,644 |
| Compañía de Algodón made the only regidor, so INSPECT meets the long lines | **9,697** |
| The same with the three longest house names in the INSPECT line | about 9,700 |

The real headroom is about 1.0%, not the "1.6%" written in `cerebro_cartagena.py:1244`, `ECONOMY_JOURNAL.md:762` and the plan (line 81). The answer schema's worst case is **1,493 of 1,500**, against 1,457 on `main`. `SCHEMA_TOKEN_BUDGET`'s comment (`cerebro_cartagena.py:1245`) still says 1,457 and "3%". Both stay inside their budgets. Breaks: a number in code comments and documents; the bound is a sample again. Fix: in `_fiel_for_the_bound`, seat one cast house alone as regidor, or assert INSPECT in `worst`. Then record 9,697 and 1,493.

**F4 — Three gates of the new verbs pass their tests while broken** (run). With each defect put back, all 24 tests in `test_fiel.py` still pass:
- (a) the fiel gates ignore `_DRY`, so a preview writes OVERCHARGE, INSPECT and BRIBE;
- (b) the accept-time BRIBE gate in `_terms_gate` is removed (acta still open, right officer, payer's cash);
- (c) the legality gate is missing for INSPECT and BRIBE.

The tests that mention preview in other files pass with these defects too. The behaviour itself is right today: a preview of each verb, and of ACCEPT and REJECT of a bribe, left the book, the letters, every house's gold and the treasury unchanged. Breaks: "a new verb has a test for each gate". Fix: add a preview-purity test over the three verbs and both answers, one test of the accept-time gate for an acta already closed, and one of legality for INSPECT and BRIBE.

**F5 — A rule house's bribe is sized from the wrong acta** (run). `agent_actions.py:4245-4249` (`fiel_turn`) computes the amount from each open acta that has no bribe yet. `BRIBE` always goes to the newest acta (`agent_actions.py:4207`). Repro: a rule cheat holds an older acta with fine 40.96 and a newer one with fine 409.60, neither bribed. After `fiel_turn`, the older acta has no bribe, and the newer was offered **20.0**, half the older fine. A greedy officer then refuses it, because 20 is under 0.4 × 409.6. This did not happen in the six seeds: the 9 actas never bribed all had fines under 2 pesos, or a head who no longer cheats. Fix: compute the amount from `open_actas(name)[-1]` only, or let BRIBE name its acta.

**F6 — The officer's draw uses a generator of its own** (read, and run for its effect). `fiel.py:212` builds `random.Random(zlib.crc32("<seed>|fiel|<turn>"))`; it does not draw from `sim.rng`. Measured: the draw is the same across processes and hash seeds. With the office on and no breach, the run gives the office-off figures (share, money, treasury at every 25th turn; seeds 11, 1700 and 99, 200 turns), so the engine's own draws are untouched. That is a good reason for the choice, but the code does not give it. It bends "every random draw comes from the engine's seeded generator". Fix: write the reason in a comment, and in DECISIONS if Daniel accepts it.

**F7 — Two numbers live outside config** (read). `fiel.py:36` has `PENNY = 0.005`. `agent_actions.py:4309` suggests a bribe of `a["fine"] / 2.0`, while `FIEL_RULE_BRIBE_SHARE` exists for the same idea. Fix: move both into `config.py`, or use the share.

**F8 — The journal's "234 turns of overcharging" counts something else** (run). `ECONOMY_JOURNAL.md:781`. Summed over the six seeds:

| What is counted | Count |
|---|---|
| Turns at whose end an OVERCHARGE still stood (this is the journal's 234) | 234 |
| Turns in which some ask stood over the cap at the market | 336 |
| Turns with a sale over the cap | 227 |
| (house, good, turn) asking over the cap | 389 |

Every other figure in that entry checked out (see "Checked and sound"). Fix: name what is counted, or use 336 or 227.

**F9 — The `fiel` turn-log key and the book `sim.fiel` are not in the ontology** (run). `studio/ontology.json` lists neither in `turn_log_keys` nor in `engine_holds`; `abasto` is missing from both too. This is the known generator gap from the abasto handoff, item 5 (QA F7), now one key wider. Fix: for Danilo, see Next.

## Acknowledged
- K4: `config.FIEL_ON` and the cast (`PERSISTENT_HOUSES`, which decides who is rule-driven) are module-wide.
- K10: `engine.run_turn` did not grow. One line was swapped for one, and the logic is in `_market_offices`.
- K11: `FielBook.actas` keeps every closed acta, so a save grows by a little each catch (142 over 200 turns on six seeds).

## Checked and sound
- **Claim 1** (the economy with the office off and on):
  - Off, the full turn logs equal `main` in three cities.
  - The `fiel-off` scorecard equals `eval_econ_censos.md` except for its header lines.
  - On, unexplained money was 0.0 on every turn of 11 runs. Fines move from house to treasury, bribes from house to house.
  - Office on with no breach gives the office-off figures at every 25th turn (three seeds).
- **Claim 2** (the cap): 0 `over_cap` entries and 0 trades over `cap_of` without an OVERCHARGE standing, over 9 runs. The lower of the tasa and the contract price binds (test, and `abasto.prepare` read). Trade price is `_clamp_price(ask)`, and the tasa's bounds sit inside that clamp, so no false breach is possible.
- **Claim 3** (the office): the officer is `sorted(regidores)[t % n]` on every turn of 9 runs, and he never inspected himself. The INSPECT gates hold (tests). A cast officer who names no one inspects no one (test).
- **Claim 4** (fines and bribes):
  - The fine is 2 × the excess, collected after the grace, up to the house's cash.
  - One bribe per acta. BRIBE cannot travel as letter terms: terms are a whitelist, in text and in JSON.
  - Ledgers: the catch goes to the officer, fined to the house, offered to the briber, taken and refused to the officer.
- **Claim 5:** preview changes nothing; see F4 for the missing tests.
- **Claim 6:** a save at turn 40 (2 actas open, 1 OVERCHARGE standing) and a load give the same 40 turns after, hash for hash, through 85 Fiel events.
- **Claim 8:** layers check clean (`fiel` is in the world layer).
- **Determinism:** the same log under `PYTHONHASHSEED` 1 to 4. Only the order of keys inside `town` differs, as on `main`. Two engines advanced in turn in one process give each one's solo log.
- **Journal figures, re-counted exactly:**
  - 142 caught, 124 fined, 3,428 pesos, all paid in full;
  - 133 bribes offered, 18 taken (339 pesos), 115 refused;
  - 4,074 pesos over the cap;
  - seed 42: no breach in 183 inspections;
  - seed 11: 297k off and 290k on, +41k in the houses, spending ÷ asked 0.382 → 0.432, 1.4k over the cap.
- **Q9, seed 11's share** (1586 start, 200 turns; houses' share at turn 200):

  | Variant | Share |
  |---|---|
  | Office off | 0.778 |
  | Office on | 0.939 |
  | On, with all five Fiel laurel points set to 0 | 0.945 (not Honra) |
  | On, with no fines collected and no bribes | 0.801 |
  | Off, with one fine-sized move (30 pesos, house to treasury) at turn 15, 40 or 80 | 0.781 to 0.813 (nine runs) |
  | Off, with a 0.01 or 1 peso nudge | identical to off |

  So the seed is not fragile; the run of fines is what tips it. The council differs from turn 13 (on 184 of 200 turns), and the tasas differ with it. What differs at the end is the middle stratum's savings:

  | Turn 200 | Middle savings | Houses' share |
  |---|---|---|
  | Seed 11, office off | 51k (hoarded) | 0.778 |
  | Seed 11, office on | 1.5k | 0.939 |
  | Seed 42, office off | 1.8k | 0.938 |

  On turns 101 to 150 the middle stratum spent 95k with the office on and 57k with it off. More bread, smoked fish, sausages and meat reached it (bread 8.2k against 5.1k of 22k asked). Reading: the office's money moves tip seed 11 into the state seed 42 is already in. That state is a matter of the economy, not of the office.

## Not checked
- The player as a seated regidor, and so as officer. Read only: `_rule_house` is false for the player, so he would inspect no one, and he has no route to INSPECT.
- A live model-played officer or briber; only scripted calls were run.
- Sales by letter (SELL terms) of a capped good above the tasa: they are outside the plaza, so neither clamped nor inspected. Not traced.

## Asks
- F2: should the city's reserve be held to the tasa? Options: (a) it sells at `min(price so far, tasa)`; (b) the reserve is not under the law, and the plan says so.
- F6: is a draw of the office's own, seeded from the seed and the turn, acceptable as a rule for side systems? Options: (a) yes, recorded; (b) draw from `sim.rng`, which moves every later draw.

## Next
- Next: Bruno - on seed 11 (1586 start, 200 turns), why the middle stratum hoards 51k with the office off when seed 42 spends down to 1.8k; and whether the houses' share (0.778 against 0.938) is a fair measure across the two.
- Next: Danilo - `turn_log["fiel"]`, `sim.fiel` (and `abasto`) are missing from `turn_log_keys` and `engine_holds`, while the code writes them.

## State I left
- My scratch subfolder `_crew_scratch/tomas/` is deleted: the `main` export, the probes, plugins, logs and one save.
- My local pytest runs wrote `logs/_test_decisions.jsonl`; I deleted it. The other files in `logs/` were there before me and I left them.
- No other files were touched. This note is not committed.

## About my brief
- The caller put scratch in `logs/`, the guide in `_crew_scratch/<name>/`. Both are git-ignored, so I used the guide's.
- One of my probes wrote three `.jsonl` files into the worktree root through a relative path. I removed them at once, and `git status` stayed clean. Worth a line in the guide: probes that `chdir` to the root must make their output paths absolute.
