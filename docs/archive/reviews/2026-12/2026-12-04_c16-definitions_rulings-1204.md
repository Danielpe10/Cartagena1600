# c16-definitions — were Daniel's rulings of 2026-12-04 carried out as he worded them? — 2026-12-04
**Status:** AMBER — nothing was built that Daniel did not rule, and four of the five built rulings are carried out as worded (the fifth, E10, is carried out in the code but left in words and dead code on both pages). The register is behind the code (E13 and the status line of `UNITS_AND_TIME.md` still say rent and the caps are not built), the sales-tax citation is stronger than the sentence it quotes, "protect main" has no trace in the register, and the builder's choices are marked in some places and not in others.
**Looked at:** commit `16a3c3c` on `rulings-1204` (PR 13), range `09d10a8..16a3c3c`; working tree clean when I started and when I finished.

## Bottom line
The seven answers map onto the code like this: "first only then" (E15), "raise caps then" (E16), "charge it" (E17) and "Remove" (E10) are built; "measure" (E18) was measured and nothing else was done; "sourced 2% from where history?" is a question and nothing was built for it (checked: `config.py:34-36` unchanged, the Governor's rule untouched); "protext" is not doable from code, nothing was built, and the register does not record it. What is left to do is in the documents: bring E13 and `UNITS_AND_TIME.md:3` into step, mark the builder's choices the same way in every row, state the 2% as the one sentence it is, and give "protect main" a line. Daniel has five questions at the end.

## What I ran
- The interpreter the caller named, `PYTHONUTF8=1`. `tools/build_ontology.py --check`: up to date.
- `pytest tests/test_rent.py tests/test_calendar.py tests/test_guardrails.py tests/test_governor_chest.py -q -p no:cacheprovider`: 25 passed. `tests/test_sim.py -k "rest or cast or wake"`: 11 passed. The whole suite was not run (QA's job).
- `cartagena_1600` (39 houses) through `golden.clean_room`, decisions file to nowhere:
  - rent, 60 turns, seeds 1700 and 42: `town.rent_paid` 14.7 at turn 1, 24.5 / 20.2 at turn 30, 36.2 / 35.0 at turn 60; mean over the 60 turns 24.7 and 23.4; `rent_per_turn` 0.062 at turn 1 and 0.081 at turn 60 (pressure 0.84 to 1.01).
  - caps, 160 turns, seeds 1700, 42, 7, 2024: Governor's chest at turn 160 5,762 / 4,974 / 5,087 / 5,047, mean 5,218; turns counted idle by the residencia 30 / 29 / 24 / 28, mean 27.8; contentment at turn 60 on the same four seeds 0.693 / 0.550 / 0.620 / 0.583, mean 0.611.
  - the chest stood at 2.95 to 3.46 turns of his spending at turn 160, with `cap_mult` between 7.4 and 9.8 and the ratchet in "stimulus".
- `git diff 09d10a8..16a3c3c` read whole for code, tests and documents; searches of the tree for the words of each ruling (list in finding 2).
- Not re-run: the "before" side of E16 (16,659 and 113 idle turns, which need the old code), E15's "30.0 against 34.0 asks in 60 turns".

## Earlier findings of my note on E10 to E14 (`2026-12-04_c16-definitions_rulings-e10-e14.md`)
- 1a (E10 residue): the farm rule, the workers' calm gauge, "Desempleo estructural" and the letters of "los sin trabajo" are **fixed** (`buildings/farm.py`, `config.py`, `export_html.py`, `play_server.py`; `tests/test_guardrails.py:64-70`). The Governor's trend column now says "free" (`house_memory.py:728`) and "Free to hire" (`house_memory.py:717`): **fixed**. What is left is finding 2.
- 1c ask 8 (does a known event wake a house): answered, E15. Ask 9 (the gauge and the surge): answered, E10. Asks 1, 2, 3 (debt, sales tax, rent) and the caps: answered by E18, open, E17 and E16.
- Not touched by this range and still open: E13's wording of the nine rows (finding 3), `config.py:1451` and the other stale comments of my section 1b, the fleet's season, "buyers and silver".

## Findings

### 1. AMBER (read). The sales-tax source is quoted at more than it says
- `docs/core/UNITS_AND_TIME.md:68`: "The 2% is the alcabala as the town charged it at Cartagena from 1602 into the 1620s (Ruiz Rivera 2007, p. 13 of the PDF ...)". The page is right (S11, PDF p. 13, `docs/archive/reviews/2026-12/2026-12-03_sources_benchmarks-read.md:114`).
- What the note quotes from that page is one fragment: "aunque la ciudad siguiera cobrando el 2 %". It has no date. "1602" comes from the sentence before it (Zuazo's *cabezón* of 22,000 ducados) and "1620s" from the sources note's own row label, not from the quote. "Siguiera" is the imperfect subjunctive after "aunque": it reads "even though the city went on charging 2%" and equally "even if". It does not say who set the 2% or on what. My confidence that it is a statement of fact in context is moderate; I did not open the PDF.
- The same note gives three other rates beside it: 2% on imports for the Turbaco water works (`...benchmarks-read.md:118`, also S11), the governor arguing after 1645 to lower the alcabala "to 4% only" (`:115`), and an author who says 10% (`:116`). So "2%" is the town's rate in one fragment, and a different 2% (a duty on imports) sits on the same page range. The note's own line 116 says "use the Cartagena figures"; it does not say which of the 2% is the sales tax.
- `docs/core/UNITS_AND_TIME.md:55` (row 7) still says "the town was charged 2%" with no source, and `docs/project/DECISIONS.md` has no line for the open question (it is only in the Rulings list, item 8, which is a list of rulings and holds a question).
- Direction: say "the town's alcabala was 2% in one sentence of one article (S11 p. 13); an import duty of 2% is on the same page range", move the question into DECISIONS as open, and leave row 7's "to decide" as it is.

### 2. AMBER (read, searched). E10 "Remove" is carried out in the code and left behind in words, in dead code and in tests that are too narrow
What I searched: `idle`, `unemploy`, `desempleo`, `sin trabajo`, `ocios`, `payroll`, `labour_pool`, `available_workers`, `surge`, `calm`, `empleo`, `employment`, `free to hire`, `own account`, `por cuenta propia` over code, pages, `cerebro/`, `static/`, `studio/`, `docs/` (not `reviews/`), `CLAUDE.md`, the ontology.
- **Gone, as ruled:** the gauge and its colours (`export_html.py`, `play_server.py`), the sentence "Desempleo estructural" on both pages, the two letters of "los sin trabajo" and the `trabCalma` argument, `FARM_LABOUR_SURPLUS_THRESHOLD` and `FARM_LABOUR_SURGE_CAP` and the "[labour surge]" tag (`buildings/farm.py`, `config.py`). The farm still limits its hiring to the hands available (`buildings/farm.py:232`): that is supply, not a reaction to the share.
- **Left, about a gauge that no longer exists:** `export_html.py:1528` "Calma/Estabilidad de los Trabajadores: escala 0-100 ..." (the paragraph that explains the page) and `export_html.py:1626` the heading "Mano de Obra — Calma / Estabilidad". The poor card under it now shows contentment of the poor stratum and the own-account count. `export_html.py:749` `_czone` and `play_server.py:3223` `cz` are no longer called.
- **Left, treats the unpaid as a problem, in words:** `play_server.py:2484-2489` the random encounter "Trabajador Desocupado" ("a hungry worker begs the Governor for work"), drawn on the map at 20% in a zone, not tied to the share. `play_server.py:3827` the hacendados' letter "Nuestros peones y esclavos quedan ociosos" (the letters do not show today: `checkFactionThreats` is a no-op). `config.py:1083` "idle workers now produce a small quantity of grain" in the same comment that says "this is not unemployment". `cerebro/cerebro_cartagena.py:10` "idle workers". `config.py:799` "Trabajadores faction immediate crisis".
- **Names that say "idle" for people:** `idle_workers` (`cerebro_cartagena.py:462, 1874`), `idle` in the Governor's rows (`house_memory.py:663, 747`) and in the spectator's data (`spectate.py:327`). Words shown to agents are "free to hire" (`cerebro_cartagena.py:591, 821`; `house_memory.py:717, 728`); the key is not shown.
- **Not removed, and not covered by E10:** the mill and the workshop raise the wage as more of the pool is hired (`buildings/mill.py:175-180`, `buildings/workshop.py:171-173`): a price of labour. "Empleo: N%" on the map banner (`play_server.py:2744, 3166`) and "Empleados" (`export_html.py`) are counts. `engine.py:3056-3059, 3178-3181, 3321-3324` print "Employed / Pool" in the text reports. I left these as neutral; they are a question for Daniel only if he wants the word "employed" gone as well.
- **Two documents still hold employment as a target:** `docs/core/WORKSTREAM_ECONOMY_REVIEW.md:146` "Employment at turn 100 >= 60% of building capacity" (this counts capacity, not the pool) and `CLAUDE.md:120` "at full employment" (a wage-bill figure). Neither is a rule of the game; E10 says full employment "is not an aim".
- **Nothing removed beyond E10.** The diff of `export_html.py` and `play_server.py` removes only the gauge, its diagnosis, its two letters and the red colour on the "por cuenta propia" row; the letters of the other factions and the encounters are untouched.
- **The test is narrow:** `tests/test_guardrails.py:64-70` looks for five strings and one constant. It does not see "Calma / Estabilidad", "Desocupado" or "ociosos", and would not catch the gauge rebuilt under another name.
- Direction: remove the two explanatory strings and the two dead helpers; decide whether the encounter and the letter text stay (one line from Daniel, Ask 3); add the heading and "Desocupado" to the test if they go.

### 3. AMBER (read). The register is behind the code
- `docs/project/DECISIONS.md:28` (E13) and `docs/core/UNITS_AND_TIME.md:3` (the status line) still say "rows 3 to 6 built, row 2 in part, rows 1, 7, 8, 9 not". After this range row 8 is built, row 2 is built (caps raised), row 1 is measured and not ruled, row 7 and 9 are open. `docs/project/DECISIONS.md:3` still reads "Last updated: 2026-12-03" and its status sentence stops at 2026-12-03. The same stale lines I listed in my previous note (E4 at line 19, "Still open" lines 121-131, `CLAUDE.md:115`, `docs/README.md:21, 40`) were not touched by this range.
- `docs/core/UNITS_AND_TIME.md:53` (row 5): the cost "a house run by the model is asked on 12 turns in 15, was 9" now sits beside E15's "30.0 times in 60 turns, was 34.0", and `tests/test_sim.py:362` now holds 9 asks in 15 turns (6 rested). The row does not say the 12 in 15 was before E15. The "to decide" cell of the same row still lists "whether a known calendar event should wake a house", which Daniel ruled.
- `docs/core/UNITS_AND_TIME.md:50` (row 2): one cell holds both the pre-change measure ("spending is pinned at its caps ... the chest regrows ... a third of the extra spending goes above full effect") and the change, joined without a stop after "housing upkeep". A reader cannot tell which still holds. "The residencia's treasury count still fails at 85 of 104 audits" was not re-measured after the caps and is not marked as old. With `GOV_EFFECT_MAX` nothing now goes above twice the base, so "a third ... above full effect" is out of date by construction.
- `docs/core/UNITS_AND_TIME.md:67-68` (the Rulings list): item 7 bundles four rulings and item 8 is a question inside a list of rulings.
- Direction: one pass by Laura once Daniel answers.

### 4. AMBER (read, run). The builder's choices are marked in some rows and not in others
| Choice | Where it is marked | Where it is not |
|---|---|---|
| Rent per household, who pays, who receives (E17) | `DECISIONS.md:32`, `UNITS_AND_TIME.md:56` ("builder's choices") | — |
| `RENT_MAX_SHARE_OF_PURSE` 0.25 (`config.py:808`) | `UNITS_AND_TIME.md:56` states it, as a fact | `DECISIONS.md:32` (E17) does not mention it |
| Payment in proportion to what the poor and the middle hold, the whole pooled purse (`town.py:209-222`) | stated in row 8 | E17 says "poor and middle pay": see finding 5 |
| The 4 turns (`GOV_SPEND_DOWN_TURNS`, `config.py:517`) | E16, "builder's" | `UNITS_AND_TIME.md:50` says "ruled by Daniel: ... over 4 turns" |
| The 1.5 turns of spending (`GOV_RATCHET_NORMAL`, `config.py:512`) | E16 calls it a builder's number | **It is not new.** It is the ratchet's own threshold since the chest change of 2026-12-03 (comment at `config.py:503-510`); only the 4 and `GOV_EFFECT_MAX` are new |
| `GOV_EFFECT_MAX` 2.0 (`config.py:520`, `governor.py:720-726`), housing at 2.5 | nowhere as a choice; `UNITS_AND_TIME.md:50` and E16 give it as a part of the ruling ("a work's effect stops at twice its base") | Daniel said "raise caps"; capping the effect keeps the old limit on what the works do and lets only the spending rise |
| Which turns an event "explains" (`events.py:255-263`), the Governor left out (`cerebro_cartagena.py:1579`: `not isinstance(m, OfficeMemory)`), the memory not saved | E15 marks the turns and what still wakes a house | The Governor's exclusion and the loss on restart (`HouseMemory` has no load; `calendar_seen` is not in `to_dict`) are not said; `UNITS_AND_TIME.md:53` has no mark at all |
- Direction: one line per row, same wording as E17's.

### 5. AMBER (read, run). Words: "household", "own account", "wage", "idle"
- **Rent per household is consistent where it is described:** `town.py:201` docstring, `config.py:804-809` comments, `UNITS_AND_TIME.md:56`, `DECISIONS.md:32`, `tests/test_rent.py`, the golden note (`tests/golden/rule_city.json:278`). `rent_per_turn` is shown on no page, only in the log (`town.py:1122`; the new key `rent_paid` at `town.py:1123`). **Confirmed.**
- **"Each waged household" is a count, not a payer.** `town.py:209-222` takes `employed` (hands, dock hands, clerks: `engine.py:2478-2482`) times the rent and collects it from the poor and the middle strata in proportion to what they hold (a pooled purse that includes the own-account majority). The waged household does not pay its own rent. Read with E11 ("one worker is one waged person", about 4 persons to a householder in `UNITS_AND_TIME.md:28`), "household" now has two meanings: the buyers in the town's demand and a waged hand's family.
- **Which wage the 4.7% is against.** `config.py:806` says "0.08 against a wage of 1.69 ... 4.7%". 1.69 is Bruno's mean wage paid; `config.WORKER_UPKEEP` is 1.5, against which 0.08 is 5.3% (`tests/test_rent.py:54` tests against the 1.5, with a 3% to 7% band). With pressure the rent rises to 0.081 by turn 60 (run), 5.4% of 1.5. All three are true; the document says "a wage". The sourced budget is 5% of a family's budget (S8 p. 8-9), which is not the same quantity as 5% of one worker's week.
- **"On their own account" is counted two ways.** Subsistence pays `population x LABOUR_FRACTION - heads` (`town.py:268-271`). The pages and the briefing show `labour_pool - hands` (`town.py:1074-1080`), whose pool is multiplied by happiness, slums and disease (`town.py:639-641`). The two differ whenever a penalty is on. "Free to hire" and "por cuenta propia" name the second; the grain and the pesos go to the first.
- **"Idle" now means four things.** Hands idle for want of input (`agent_actions.py:1366`, `house_memory.py:128`); a chest idle by the residencia's count (`config.py:503-510`, `tests/test_governor_chest.py`); the idle-gold levy (`config.py:1196-1202`); and, in names and the comment at `config.py:1083`, people off the payroll. The shown words moved to "free to hire"; the key and the comment did not.
- **"Free to hire" in the Governor's own books** (`cerebro_cartagena.py:591`) says a thing the Governor cannot do; harmless, but it is an instruction-shaped phrase in a card that holds no hiring verb.
- **"Over 4 turns"** (`GOV_SPEND_DOWN_TURNS`) is four weeks of market under E13 (spending is a flow) and a year of calendar. The documents say "4 turns" only.

### 6. AMBER (read). "Protect main" has no line in the register
Daniel's answer, "protext", is recorded nowhere. `docs/project/DECISIONS.md:115` (O16) lists "protect `main`" as an open decision of `FOUNDATION_PLAN.md` §4 and was not changed by this range; it is not an E-row. Nothing was built, which is right (it is a setting on GitHub, not code). Asked about "protext": I read it as "protect"; the register should say what he wrote.

### 7. Checked and true to the code (E15, E16, E17, E18, E10 as far as the register goes)
- **E15 (run, read).** `note_calendar` counts an event on the turn it begins (`calendar_events` returns only the begin turn: `events.py:276-285`; `engine.py:1847-1849`) and for every cast house that is not bankrupt (`cerebro_cartagena.py:1531-1532, 1577-1583`). The count is taken before the wake test, so the first Holy Week wakes a house by its books and the second does not. `tests/test_calendar.py` covers sales, output and cash falling, idle hands, a fall on a turn no event explains, and the cadence. The effect is on "falls on the shadow turns" only; the event itself never wakes a house, in the first time or after, so "wakes a house the first time only" is read as "its books may wake it".
- **E16.** The chest at turn 160, 5,218 on four seeds, and 27.8 idle turns, reproduce E16's 5,218 and 28; contentment 0.611 at 60 turns reproduces `UNITS_AND_TIME.md:50`. The "before" figures were not re-run. The chest is spent but not to the 1.5 line: it stood at about 3 turns of spending (above the 1.5 that the rule spends down to) because the tax keeps coming in; E16 does not claim otherwise.
- **E17.** Rent moves between strata only; the money stock does not move (`tests/test_rent.py`, `unexplained` under 1e-6 over 12 turns; the golden note). About 25 a turn is the 60-turn mean (24.7 and 23.4); it was 14.7 at turn 1 and 36 at turn 60. "Contentment unchanged": 0.644 to 0.644 in the golden note, not re-run.
- **E18.** Row 1 (`UNITS_AND_TIME.md:49`) agrees with Bruno's debt note (13 times, 14.6 times against the censo, one house in 39 after turn 160, repayment four times the interest, lenders about 5,000 a seed). E18 says "measured, not ruled": true.
- **E10.** Subsistence for people on their own account stays (`town.py:268-282`), as E10 says.

## Acknowledged
K10 (`play_server.py`, `export_html.py` are very long): met, inside its limit.

## Not checked
- The whole suite, the golden file's other figures and the "before" side of E16 (QA).
- E15's 30.0 against 34.0 asks; it needs the cast brain on a scripted model.
- The PDF behind the sales-tax citation (the sources note is the record I had; the quote and the page are from it).
- Whether the contentment of 0.644 before E16 and the waged-hands figures of the golden note hold; I read them.
- Period sense: nothing in this range adds a term; the encounter "Trabajador Desocupado" and the hacendados' letter are older than it.

## Asks (for Daniel, one sentence each)
1. **Sales tax:** is "the town went on charging 2%" (one clause of one article, which may also be the 2% import duty on the same page range) enough to build on? Options: ask for a second source before row 7 moves; take it as the town's alcabala and decide 2%, 4% or the Governor's own rule; leave the Governor's rate as a balance choice and say so in `config.py`.
2. **Caps:** when you said "raise caps", did you mean the effect to rise as well? Today the spending rises and a work's effect stops at twice its base (`GOV_EFFECT_MAX`, the builder's choice). Options: keep the effect cap; raise it; remove it.
3. **E10:** do the encounter "Trabajador Desocupado" and the hacendados' line "peones y esclavos quedan ociosos" go, or are they period colour? Options: remove both; keep both; rewrite them as own-account work.
4. **Rent:** is the household that pays the poor and the middle strata together (as built), or the waged household itself? Options: keep the pool; charge each waged household from its own purse (the code has no purse per household); or leave as built and rename it "a rent on the waged".
5. **Protect main:** "protext" is recorded as an answer to O16 only if you mean "protect"; options: protect `main` on GitHub (a setting you make); leave it open.

## Next
- Next: Laura - `docs/project/DECISIONS.md:3, 28, 115` and a line for the sales-tax question; `docs/core/UNITS_AND_TIME.md:3, 50, 53, 55, 67-68` (status line, row 2's two states, row 5's "12 turns in 15" and its "to decide", row 7's source, the Rulings list); `export_html.py:1528, 1626` once Daniel has answered Ask 3.
- Next: Walter - E15 against a scripted model: asks in 60 turns before and after, the Governor included.

## State I left
Scratch subfolder `_crew_scratch/danilo_pr13/` deleted. `logs/` in the PR's checkout received the test and simulation runs of this note (git-ignored): three files with earlier times were there when I started (`_test_decisions.jsonl`, `cerebro_journal.txt`, `decisions.jsonl`) plus one journal from the morning. No tracked file edited; no git command that writes. This note is the only file added.

## About my brief
- E15 to E18 give "the builder's choice" in one place and the rulings list gives it in another: nothing in the brief says which row is the master, so I checked all three.
- My brief's list of "where definitions live" does not say that `docs/core/UNITS_AND_TIME.md` is now a second register for rulings with its own status line; it needed the same check as `DECISIONS.md`.
