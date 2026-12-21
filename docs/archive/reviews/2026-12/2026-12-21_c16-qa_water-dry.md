# c16-qa — water scarcer in the dry season (E76), branch `water-dry` — 2026-12-21
**Status:** AMBER — the code does what it claims, money and determinism hold and the tests catch every defect I put back, but the journal's "Why 0.42" table and the reason given for the contract's `dry` 3 were measured on another configuration, and three documents are stale or name a constant that does not exist.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 25 min.
**Looked at:** commits 12f54f0 and 029f9dd on `water-dry` (base 62d7d51), in its own worktree; working tree clean apart from my scratch and this note.

## Bottom line
Merge after the documents are fixed. The table under "Why 0.42" (and the same figures in `config.py`) is wrong: it was measured with the contract's `dry` at 2. With the shipped 3, the poor get 0.67–0.74 in season 1 of a usual year and 0.47–0.51 in a dry year (seeds 1700, 42, 7, needs on), not 0.71–0.77 and 0.51–0.61. The 70% target is still about met: 0.63–0.74 over six seeds. Also worth Daniel's eye: on five seeds of six, one of the two cistern houses now runs its cash down to 0–92. On `main` neither goes under 238.

## What I ran
The interpreter the caller named, `PYTHONUTF8=1`. All runs rule-only, in `golden.clean_room`, 1586 start unless said; `cartagena_1600` (39 houses + 2 cistern houses) unless said. Old code: `git archive 62d7d51` into my scratch.
- `tools/golden.py`: "golden run unchanged". `tools/build_ontology.py --check`: up to date. `tests/whole/test_doc_links.py`: 2 passed.
- `tests/core/test_agua.py test_abasto.py test_aguada.py`: 111 passed, 3.6 s; the other way round: 111 passed. With a plugin that reverses the collected items (and `test_needs_n4.py` added): 122 passed. I did not run the full suite: the caller's gate is running.
- Probe, 6 seeds (1700, 42, 7, 11, 99, 123) × 200 turns, branch and base, needs off and on (`NEEDS_DEMAND=True`). For turns 20 to 200 it records the poor's water by season and by kind of year, the water price, abasto events and fines, the cisterns' size, and the cistern houses' cash.
- Other cities: `default` 1586 and 1600, `cartagena_1600` 1600: seeds 1700 and 42, 100 turns. `frontier`: seed 1700, 60 turns.
- Save at turn 21 and load (same code): the next 9 turn logs are equal. A save made by the base code, loaded into the branch (`force=True`; `WaterBook` has no `season`): turns 22–25 run, with the carriers at 3.0/10 in seasons 1–2 and 2.0/30 in seasons 3–4, `lost` > 0 in the dry season only, unexplained 0.
- `PYTHONHASHSEED` 0 and 7 (without `-I`): the `default` seed 42 probe output is the same byte for byte.
- Seven defects put back by monkeypatch, each caught: `step` leaves out the season; the snapshot's price without the season; no loss in season 2; no loss at all; the contract's `dry` at 2; the market's ceiling at 2.2; the market posts the rains price.

## Findings
1. **The journal's "Why 0.42" table and `config.py`'s figures describe `dry` 2, not the shipped `dry` 3** (run). `docs/core/ECONOMY_JOURNAL.md` 2026-12-21, the table's 0.42 row, and `c1600/sim/config.py:2118-2119` give 0.71–0.77 (usual year) and 0.51–0.61 (dry year). On this commit the same three seeds, needs on, season 1, turns 20–200, give usual 0.735 / 0.700 / 0.668 and dry 0.503 / 0.505 / 0.467. With `config.ABASTO_GOODS["water"]["dry"] = 2.0` set in memory, the same probe gives 0.771 / 0.724 / 0.710 and 0.606 / 0.505 / 0.562: the table's figures exactly. Over six seeds the shipped figures are usual 0.63–0.74 and dry 0.41–0.51 (needs on). Needs off, the game as it runs: usual 0.63–0.79, dry 0.45–0.57, and a worst turn of 0.25 on four seeds. Reproduce: run 200 turns with `NEEDS_DEMAND=True`; for each season-1 turn from turn 20, average `turn_log["town"]["needs_met"]["poor"]["water"]` by `turn_log["agua"]["year_rain"]` (under 0.8 dry, 0.8–1.2 usual); then again after `config.ABASTO_GOODS["water"]["dry"] = 2.0`. Breaks: a number in a document (AMBER). Direction: re-measure the table on the shipped config, or say which config it was measured on.
2. **"With 2 ... the contract was never awarded" holds only for the test's 16 turns** (run). Journal 2026-12-21, "What follows the carriers". Over 200 turns with `dry` 2.0, the water contract is awarded 41, 36 and 41 times (seeds 1700, 42, 7); with 3.0, 47, 45 and 44 times. `test_a_run_awards_water_and_keeps_every_peso` (`tests/core/test_abasto.py:550`) looks only at seed 1700's first 16 turns. The change from 2 to 3 is what pulled the poor's figure down in finding 1. So the reason given for it is narrower than the journal says, and its cost is not stated. Direction: give the 200-turn figures, and say that `dry` 3 lowers the poor's water.
3. **One cistern house now runs its cash down to almost nothing** (run). On `cartagena_1600`, the lowest cash of the weaker cistern house over 200 turns is 0 / 321 / 92 / 36 / 72 / 66 on the branch (seeds 42, 1700, 7, 11, 99, 123); on `main` it is 359 / 310 / 334 / 238 / 309 / 345. On `default` seed 42 one house reaches 0 at turn 108 (`main`: 361). On seed 42, Santo Domingo sits between 0 and 63 from turn 116 to 127 and then takes a loan (`CREDIT`, turn 128). The other house holds the contract at the floor (0.60), so the plaza price in the rains is 0.60. Santo Domingo loses 42% of its cistern in season 1 and sells little. Both houses enlarge to the most allowed (18 enlargements each, size 440) on every seed; on `main` the weaker one stops at 5–11. No cistern house fails within 200 turns, and the abasto fines stay small: 27–418 over a run, no contract lost, against 0–106 on `main`. Neither the journal nor the scorecard reports this. Direction: add the cistern houses' lowest cash to the evidence; Daniel decides whether it matters (Asks).
4. **Stale text about the contract's `dry` and a constant that does not exist** (read). `c1600/sim/config.py:2031-2032` still says "dry 2.0 with floor 0.60: the dry cap is 1.20". `docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md:76` still says "The row's `dry` (2.0) ... twice it in the dry season". `docs/project/DECISIONS.md` E76 and the journal name `ABASTO_ROWS["water"]["dry"]`, but the constant is `ABASTO_GOODS` (`git grep ABASTO_ROWS` finds only those two lines). AMBER under the guide. Direction: correct the three.
5. **The town's "0.72 to 0.73 in season 1" is the two best seeds of six** (run). Measured as the journal measures it (1 − market unmet ÷ the town's demand, season 1, turns 20–200): 0.726 / 0.667 / 0.621 / 0.629 / 0.663 / 0.715 (seeds 1700, 42, 7, 11, 99, 123). Direction: give the six-seed range, 0.62–0.73.

## Acknowledged
- K4 (the cast and the order table shared in a process): met through `clean_room`, as designed.
- K5 (the golden run does not reach the other scenarios): I ran `default`, `frontier` and the 1600 start by hand.

## Checked and sound
- Season on every path that reads the carriers. The market's offer and the record are right; the briefing line repeats the record's price, and since the briefing reports the turn just played, after a season-4 turn it shows the rains price. A save from before the change gets `season` at the first `step`. The fleet's water buys from the market's unsold offers at the season's price.
- Money: unexplained 0.0 on every run (24 six-seed runs, the other cities, the loaded old save). The water lost is a good, not money.
- Season 2 is not short for the town (seeds 1700, 7: seasons 2–4 average 0.99). The short turns there are in season 4 of very dry years (rain 0.30–0.43), as on `main`. The poor lose a little in seasons 2–3 (0.96 against 0.99 on `main`).
- Fiel and tasa: no water tasa is set, and the carriers are never kept away, on any of the six seeds over 200 turns. The obligado's dry cap (3 × his bid) sits under the plaza price.
- Switch-off scorecard (`scriptoutputs/eval_econ_water-dry.md`): the populations (mean 23,913), the failures (La Casa Flamenca, seed 123) and those on `main` (0.33) are the same as my runs. Needs on: Saladero El Ancla fails on 2 seeds on the branch against 4 on `main`. That is N4's open item and the branch makes it better, not worse.
- The golden run is updated, with the reason given in `tests/golden/rule_city.json`. Every constant is in `config.py`; `WATER_CHAIN.price_ceil_mult` equals `PRICE_CEIL_WATER` (a test checks it). `engine.run_turn` is not touched.

## Not checked
- `ruff`: it is not installed for this interpreter, and the caller's gate runs it.
- The full suite, in reverse order: the caller asked me not to start a second full run.
- An agent cast: there are no keys, and this costs nothing only without them.

## Asks
- One cistern house's cash goes down to 0–92 on five seeds and once ends in a loan, though none fails in 200 turns: accept it, or keep the loss smaller and cap the cisterns' size instead (the journal's first open item)?

## Next
Next: Danilo - E76 names `ABASTO_ROWS`; the code's name is `ABASTO_GOODS`.

## State I left
My scratch was in the worktree's git-ignored `logs/tomas/` (the caller's choice for this machine): the probes, an export of 62d7d51 and two save files. I deleted it when I finished. My runs wrote nothing else: `clean_room` sends the decisions file nowhere. Other files in `logs/` (`_sweep.py`, `_mutw.sh`, `gate.txt` and others, the author's) I saw and left alone. This note is not committed.

## About my brief
The guide puts scratch in `_crew_scratch/tomas/`; the caller named `logs/tomas/`, and I followed the caller. `python -I` ignores `PYTHONHASHSEED`, so the check for another hash seed has to run without `-I`. The brief could say so.
