# c16-qa — independent review of the five changes `e8d70d2..cc2ef08` (small defects, the Governor's chest, one sailing table, words, the calendar) — 2026-12-04

**Status:** AMBER — the gate is green and the money, determinism and save claims hold in every case tried; but the speech guard now damages clean lines on every path (and makes the offline stand-in repeat itself), four tests are weaker than they look, and three statements in documents are off.
**Looked at:** commit `cc2ef08` on `clocks-calendar`; working tree clean of tracked changes (three untracked notes by other agents, listed under "State I left").

## Bottom line
Nothing here corrupts a run: unexplained money is 0 in four scenarios, the same seed gives the same log in another process, beside another world and across a save at six different turns. Fit to merge on that count.
Before or soon after merging, look at finding 1 (the scrub rewrites "27.5 pesos" as "27. 5 pesos", drops "¡" and "¿", and the stand-in then says the same line seven turns running) and decide finding 2 (model calls: +16% for a house, +44% for a Governor in the cast, over 60 turns). The rest are weak tests and wording.

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`, pytest with `-p no:cacheprovider`. City: `cartagena_1600` unless said; seeds 1700, 42, 7, 2024 unless said. Old code: `git archive` of `e8d70d2`, `eaea839`, `b802421`, `df51cda` (python files only) into my scratch subfolder.
- Gate: `tools/build_ontology.py --check` up to date; `tools/golden.py` unchanged; full suite 154 passed (40 s); suite with the test files in reverse order 154 passed (39 s); the four new files with `test_guardrails.py` alone, 24 passed.
- Defects put back in memory by a pytest plugin (`-p mut`, one defect per run, no file edited): 20 defects, table below.
- Cast cadence: the test's own set-up (Casa Aguirre, cadence 3, scripted model) on each of the five commits, 15 turns and 60 turns x 4 seeds, wake reasons printed per turn. The Governor-briefing test's set-up, 4 and 60 turns, old and new.
- Determinism: full-log hash, 32 turns, 3 scenarios x 3 seeds, under two `PYTHONHASHSEED` values; two worlds stepped in turn in one process against each alone; save at turns 1, 3, 4, 5, 19, 20 then run to 30 against 30 straight, 3 scenarios x 2 seeds (36 cases).
- Claims: 60 turns x 4 seeds on each commit (austerity, idle turns, chest, contentment, Holy Week, fleet, failures, exports, merchants' cash, Havana legs, worst unexplained), also `default` and `frontier`.
- Edge cases: 20,000 random calls of `deduct_consumer_spend`; the donation with the housing fund at 0, cap - 1, cap, cap + 500; the ratchet with an empty and a negative chest and with no situado; the calendar with `TURNS_PER_YEAR` 1, 2, 3, 5, 12, 52; `_js` on 8 hostile values, each evaluated in node and compared with the source data; the game page's script block rebuilt from the source and passed through `node --check`.

## The four older tests that were changed
| Test | Change | Verdict (run) |
|---|---|---|
| `tests/test_sim.py:362` cast cadence | rested `>= 5` -> `>= 4` -> `>= 3` | Hides nothing false, but it is a real cost and the bar now equals the measured value (3): no slack left. See finding 2 |
| `tests/test_sim.py:591-601` Governor briefing | exactly 2 calls -> the petition call found by its text, at most 3 calls | Justified: the third call is "the treasury fell 115 PoE in one turn" on turn 3, new since the chest change. The same wake fires 11 times in 60 turns (was 3). See finding 2 |
| `tests/test_politics.py:231` long-run debt | 80 turns -> 160 | Justified by the run (no loan exists before turn 80 now; worst unexplained 0.0000). But the test now hangs on one event two turns from its end. See finding 4 |
| `tests/test_guardrails.py:57` retired gauge | reads `play_server.py` too, more words | Sound: stricter than before; the page holds none of the six words and its script still parses |

## Findings
1. **AMBER (run). The speech scrub changes lines that carry no banned word, now on every path.** `glossary.py:60` (`_SENTENCE`) with `cerebro/cerebro_cartagena.py:1757`. The sentence pattern excludes "¡" and "¿" and splits at every full stop, so `scrub("¿Quién compra paño a 27.5 pesos?")` returns `"Quién compra paño a 27. 5 pesos?"` with 0 removals. Before `8ddde75` this touched typed orders only; now it touches text answers, the Governor and the stand-in. Two effects seen:
   - a text answer "Vendo a 27.5 pesos." is shown and remembered as "Vendo a 27. 5 pesos." (through `Cerebro.submit` with a text provider);
   - the stand-in's repeat guard compares its raw lines with memory, which now holds the scrubbed line. A house in a good week says "Buena semana! Que corra el vino..." on turns 1, 6, 7, 8, 9, 10, 11, 12 of 12; at `e8d70d2` the five lines rotate. 40 distinct stand-in lines are changed this way (5,280 tried, every good); none is emptied.
   Reproduce: `glossary.scrub("¡Buena semana! A 3.5 pesos.")`; for the repeat, call `Cerebro(provider="offline")._take(sp, {}, "offline", city)` twelve times with `sp["_flow"] = 200`. Breaks: "the stand-in's line ... shown as it came" is replaced by "shown altered". Direction: make the scrub return the text untouched when nothing is removed.
2. **AMBER (run). Model calls rise, and the two documents give the size wrongly.** House (Casa Aguirre, cadence 3), turns asked in 15: 9, 9, 11, 11, 12 at `e8d70d2`, `eaea839`, `b802421`, `df51cda`, `cc2ef08`; rested 6, 6, 4, 4, 3. New wakes at the head: turn 6 "cheapest rival moved +12%" (arrived with the sailing table), turn 10 "sales fell to 0 from about 7" (Holy Week), turn 11 "output fell to 4 from about 8", turn 12 "sales fell / output fell to 0 / hands idle: no cloth / cash fell 149", turn 13 "rival moved +18%". One Holy Week costs three calls in a row. Over 60 turns, four seeds: asked 30, 30, 29, 28 before the five changes; 33, 27, 31, 32 after the chest; the same counts after the sailing table; 38, 32, 31, 35 at the head. Mean 29.3 -> 34.0 (+16%; +11% from the calendar alone); provider calls 35.3 -> 40.0. Governor in the cast (the briefing test's set-up, 60 turns, seed 1700): asked 16 -> 23, of which "the treasury fell" 3 -> 11; no commit message or document mentions this one. `docs/core/UNITS_AND_TIME.md` row 5 says "woken on 12 turns in 15, was 10": 12 is right, "was 10" matches no commit (9 before the five, 11 before the calendar). Reproduce: `tests/test_sim.py` `_memory_after(15, every=3)` on each commit, printing `brain.thoughts_since(0)[i]["why"]`. Direction: Daniel's open question in row 5 (should a known calendar event wake a house) now has its price; add the Governor's.
3. **AMBER (run). `plan` is shown to viewers and does not pass the guard.** `cerebro/cerebro_cartagena.py:1763` returns `got["plan"]` as it came; `static/spectate.html:1369` prints it on the card. A text answer with a banned word in PLAN reaches the thought with the word in place (voice scrubbed, plan not; `mood` is normalised on the text path but not when `_take` is handed a parsed answer). Not introduced by this change, and the commit claims speech only; but "S0 runs on every answer" reads wider than it is. Reproduce: a text provider answering `PLAN: Denunciar al <banned word> de enfrente`, then `brain.thoughts_since(0)[0]["plan"]`.
4. **AMBER (run). `test_no_debt_outlives_a_bankruptcy_over_a_long_run` passes by two turns.** `tests/test_politics.py:231-236`. At the head, seed 42: no loan before turn 80, one house fails (Trapiche Hernández, turn 158 of 160) and its four written-off loans are all that satisfy the last assertion. Seeds 1700 and 7: nobody fails in 160 turns, so the same test would fail there. The next balance change that delays turn 158 breaks it or invites 320 turns. Direction: build the failed debtor directly instead of waiting for one.
5. **AMBER (run). `test_never_in_austerity_with_a_chest_the_residencia_calls_idle` holds its `idle < 8` on its own seed only, and the chest commit's idle figure no longer stands at the head.** `tests/test_governor_chest.py:34`. Idle turns of 48: at `eaea839` 2, 5, 4, 9 (the commit says 2-5: true for its three seeds); at `cc2ef08` 4, 11, 8, 12. Seeds 42 and 2024 are back at or above the old figure of 11; the test's message "idle was 11 of 48 turns under the old yardstick" would fire on them. Austerity (14, 18, 11, 10) and "never in austerity while idle" (0 on all seeds, all scenarios) still hold. Also: with the garrison left out of `spend_history` (`governor.py:514`) this file still passes; only the golden run notices.
6. **AMBER (run). Nothing tests that the briefing carries the calendar line.** With `cerebro_cartagena._calendar_outlook` returning `[]`, `tests/test_calendar.py` and `tests/test_sim.py` pass (66 passed). `test_the_briefing_tells_the_year_ahead` tests `events.calendar_outlook`, not the prompt. Related, read in a real prompt: after turn 4, with the fleet in port and its demand lasting through turn 5, the line says "the fleet, two years in three, in 4 turns" and nothing says it is here now.
7. **AMBER (run). The calendar's seasons are not held to the year's length.** `events.py:260-281`, `config.py:1455-1457`. With `TURNS_PER_YEAR` 2 or 3 the fleet never comes (season 4 does not exist) and the briefing still promises it "in 3 turns"; with 1, neither comes and both are "next turn". "two years in three" and, in `WORLD_KNOWLEDGE`, "four turns make a year" are words that do not read `CALENDAR_FLEET_ODDS` or `TURNS_PER_YEAR`. Default settings are right. Direction: one assertion that both seasons are within the year.
8. **AMBER (read). Stale statements.** `docs/project/DECISIONS.md:28` (E13, edited in `cc2ef08`'s file): "the other eight places ... are not" built, while `docs/core/UNITS_AND_TIME.md` says rows 2 to 6 are. `config.py:1451`: "The only place where a turn has a length: read by the people module alone", two lines above constants that `events.py` reads with it. `docs/core/UNITS_AND_TIME.md` row 4 and the `b802421` message: "exports +20%, merchants' cash +44%, Havana legs 2.5 times" — on my four seeds +32%, +38%, 2.0 times (their seeds are not named, so direction confirmed, size not).
9. **Minor (run and read).** An answer that is wholly banned leaves `voice == ""`: the spectator card shows empty quotation marks and the bubble only the name (`static/spectate.html:1368`, `:1549`); the Governor's line can be emptied the same way. The donation message still prints `tesoro+{donate*0.60}` when the fund is capped (treasury got 228.0, message says 160) and `_hf_overflow` is now unused (`engine.py:1268`, `:1302`). The cadence bar and the briefing budget have no room: rested 3 against `>= 3`; worst briefing 5,806 tokens against 5,820. `engine.run_turn` grew by three lines (the draw site, named in the commit).

## Defects put back (does a test fail?)
| Defect | Caught by its own test | Caught elsewhere |
|---|---|---|
| donation halves rounded | yes (`test_no_money_is_made_or_lost_by_rounding`) | golden |
| household draw rounded | yes (2 tests) | golden |
| no scrub in `_take` | yes | - |
| letter keeps its double quote | yes | - |
| ratchet on the old tax yardstick, new thresholds | yes (idle 11) | golden |
| old thresholds; old yardstick and thresholds | yes | golden |
| `spend_history` not cut to 4 turns | yes | golden |
| garrison left out of `spend_history` | **no** | golden only |
| Havana 4 for merchants; old player ports | yes | golden |
| engine does not draw the calendar | yes | golden |
| fleet every year; fleet never | yes | golden |
| fleet drawn from the global `random` | no | 8 tests in `test_worldstate.py` |
| calendar events not copied | no | golden only |
| Holy Week in season 3; Holy Week also in the dice | yes | golden |
| outlook off by one turn | yes | - |
| calendar line missing from the briefing | **no** | **nothing** |
`test_report_data_cannot_end_the_script_block` and the gauge test read source text, so nothing can be put back in memory; I checked `_js` by running it instead (below).

## Acknowledged
- K3: a save is a pickle tied to its code version; a save from before `spend_history` is refused by `load`, as designed.
- K4: cast and order table are module state; my two-world runs used `clean_room`.
- K10: `engine.run_turn` and `play_server.py` are long; this change adds 3 lines to the first and takes about twenty from the second.

## Checked and sound
- Money (run): worst unexplained 0.0000 over 60 turns x 4 seeds on `cartagena_1600`, `default`, and 24-32 turns on `ciudad`, `frontier`; it was 0.10 on turn 29 of seed 1700 before, as claimed. `deduct_consumer_spend`: 20,000 random cases with zero pools, tiny and huge sums, spending above the pools: gap at most 3e-11, no pool below zero. (A pool that starts negative is not conserved; nothing I ran produces one.) Donation: conserved to 1e-10 with the fund empty, one below the cap, at the cap and above it.
- Determinism and saves (run): same hash under two `PYTHONHASHSEED` values, 9 runs; two worlds in one process equal each alone, their `spend_history` lists distinct; 36 of 36 save-and-load cases equal the straight run, including a save before `spend_history` is full and in the fleet's season.
- Governor (run): turn 1 and an empty or negative chest give austerity and no error; with no situado the first turn is "stimulus" exactly as before the change. Claims re-measured: austerity 36, 36, 37 -> 12, 17, 16; chest 5,138-5,868 -> 2,381-2,924; idle 11-12 -> 2-5 at its own commit.
- Calendar (run): Holy Week 15 times in 15 years on every seed (was 8, 2, 1, 1); fleet 9, 11, 8, 9 (was 4, 6, 3, 6); contentment 0.613 -> 0.650 on my seeds (claimed 0.619 -> 0.643); no house fails. 0.96 table weight, 64/98 = 0.653, 1.02^4 = 1.082 all right. The golden file carries a reason for each of the six updates.
- Sailing table (run and read): every reader of a voyage length goes through `world.TRADE_ROUTES` or `config.EXPORT_PORTS`; the page's copy agrees (rebuilt from source); routes are the same in all four scenarios, so no scenario lacks Havana.
- `_js` (run): no "<" in any output; node evaluates each of 8 values (tags, "<" inside keys, `<!--`, non-ASCII, U+2028, backslashes, numbers) to the same data; all 24 placements are expressions inside the one script block (three more values are computed and never placed). The game page's script parses after the gauge left.
- Words (read): no reader of `monthly_rent` or `monthly_revenue` remains outside the history paragraph of `docs/project/DECISIONS.md`.

## Not checked
- A live model, any provider (costs money). The typed-order path end to end (needs a provider's schema); I read it.
- `export_html.build_html` and `play_server.py` running: `matplotlib` and `flask` are not installed here. I rebuilt the page text from the source instead.
- "165 figures" and "happiness 0.761 -> 0.798" in the chest commit; "workers 313 -> 318" in the golden history.
- The maker's four seeds are not named, so sizes in rows 4 and 5 are compared on mine.
- The player's routes, later eras, runs longer than 160 turns.

## Asks
- Is `plan` (shown on the spectator card) speech under S0: scrub it too, or stop showing it?
- Should a calendar event that the briefing already announces still wake a house (finding 2: about +11% calls), yes or no?
- Should the Governor in the cast be woken by a fall in a chest that his own rule spends (11 of 23 calls), yes or no?

## Next
- Next: Sofia - `export_html.py:2057` and `:2085` put `ev.description` into `innerHTML`; `_js` stops a value closing the script block, not markup written by the page's own script. Does any model-written text reach an event description?
- Next: Danilo - "one yardstick": the Governor averages his last 4 turns of spending against the chest at the moment he acts; the residencia averages the whole term against the chest at the end of the turn. Same unit, two windows.
- Next: Bruno - idle turns of 48 on seed 42: 5 at `eaea839`, 11 at `cc2ef08`; which of the two later changes fills the chest again.

## State I left
- `_crew_scratch/tomas/` deleted (scripts, four exported trees, a probe journal). No other scratch folder touched.
- Seen and left, not mine: untracked `docs/archive/reviews/2026-12/2026-12-04_c16-bridge_money-after-clock-changes.md`, `2026-12-04_c16-definitions_rulings-e10-e14.md`, `2026-12-04_c16-versions_stack-and-landing.md`. `_crew_scratch/danilo/` was there when I started and gone when I finished; I did not remove it.
- The test suite ran here about ten times in full or in part and appends to `logs/` (git-ignored) as it always does; my own probes sent the decisions file to nowhere and the journal to my scratch. `__pycache__` folders were refreshed.
- git: `archive` (into my scratch), `log`, `diff`, `show`, `status`, `ls-tree`, `count-objects` only.

## About my brief
- The guide's gate takes 40 s alone but over five minutes while three other agents run in the same folder; twenty defects against the full suite was not possible, so most were run against the new files and the golden test. A line on which tests are the cheap proxies would help.
- "Put the defect back with a plugin" needs a way to patch a few lines inside a long method (`_gold_recirculation_step`, `Governor.act`); I re-compiled the method's source with the line swapped. Worth one sentence in the brief.
- The scenario list in the guide names two cities; `config.SCENARIO_CONFIGS` has four (`frontier`, `ciudad`).
