# c16-definitions — do the code and the documents say what Daniel ruled in E10 to E14? — 2026-12-04
**Status:** AMBER — no code built after a ruling does the opposite of it, but the register misstates what is built (E13), three statements are stronger than their evidence (the fleet's season, "buyers and silver", the alcaldes' source), E10 is carried out in words only and not in all of them, and seven questions these changes opened are in no list.
**Looked at:** commit cc2ef08 on `clocks-calendar` (diff `e8d70d2..cc2ef08`); working tree clean when I started and when I finished.

## Bottom line
E14 and rows 2 to 6 of `docs/core/UNITS_AND_TIME.md` are built as the document says, and the tests that hold them pass. What is wrong is around them: `docs/project/DECISIONS.md` E13 still says eight of the nine places are not built (five are); the fleet's season in `config.py:1457` has no trace in the notes it should rest on, and the one verified source row points to early summer, not autumn; the agents are told the fleet brings "silver" and merchants ship to Veracruz, Lima and Seville, and neither is what the code does. E10 is words only, and the Governor's own books still say "Idle workers". Daniel has ten one-line questions at the end.

## What I ran
- The interpreter the caller named, `PYTHONUTF8=1`.
- `tools/build_ontology.py --check`: up to date.
- `pytest tests/test_calendar.py tests/test_sailing_table.py tests/test_guardrails.py -q -p no:cacheprovider`: 17 passed. The whole suite was not run (QA's job; it writes to `logs/`).
- Rule-driven city through `tools/golden.clean_room`, decisions file to nowhere, 48 turns: `cartagena_1600` seeds 1700 and 42 (39 houses), `default` seed 1700 (56 houses). `logs/` had the same three files with the same times before and after.
- `git diff e8d70d2..cc2ef08`, read whole for code and documents; searches of the tree for the words of each ruling.
- Arithmetic on the anchors table by hand.

## 1. Each ruling against the code

| Ruling | Verdict | Where |
|---|---|---|
| E10 own account | **Partly: words, and not all of them.** Nothing in the simulation's rules punishes the share (the Governor's rule policy, contentment and the residencia do not read it). | below |
| E11 one worker, one waged person | **Stated in documents only.** No line of code or briefing says it. Three places read otherwise. | below |
| E12 a unit of grain is a fanega | **Ruled, not yet built**, as the register says. "fanega" appears in no `.py` file, the glossary or the briefing. | below |
| E13 two clocks | **Carried out** in the briefing (`cerebro/cerebro_cartagena.py:613-615`) and in comments (`config.py:1063`, `1244`, `1268`, `1452`; `town.py:201`). One comment now contradicts it. | section 1b |
| E14 calendar events | **Carried out** (`events.py:233-270`, `engine.py:1847-1849`, `config.py:1456-1458`, `tests/test_calendar.py`). Run: Holy Week on turns 2, 6, ... 46 in all three runs; the fleet in 8, 9 and 8 of 12 years, always in season 4. | section 1c |

### 1a. E10: places that still treat people off the payroll as a problem
All read, except where marked.
1. **The Governor's books, shown to the Governor agent:** `cerebro/house_memory.py:701` "Idle workers {} -> {}" beside contentment, and the column "idle" in his trend table (`house_memory.py:728`). The register says the agents' briefing says "on their own account"; for a house it does (`cerebro_cartagena.py:591`, `821`), for the Governor it does not.
2. **The game page, shown:** `play_server.py:3219-3220` the workers' calm gauge is computed from the share on no payroll; `play_server.py:3351` "Desempleo estructural N%. ... personas sin acceso al mercado formal. Sin obras públicas ... la tensión escalará", on the same card whose row was renamed "Por cuenta propia" (`3349`, still drawn in red).
3. **The exported report, shown:** `export_html.py:745-750` the same gauge; `export_html.py:821-823` the same sentence.
4. **Letters to the Governor, not shown today** (`checkFactionThreats` is a no-op, `play_server.py:3916`): `play_server.py:3882-3904` "Portavoz de los sin trabajo", "El desempleo destruye a las familias", sent when the gauge falls; `play_server.py:3849` "peones y esclavos quedan ociosos".
5. **The farm hiring rule:** `buildings/farm.py:225-235` with `config.py:602` `FARM_LABOUR_SURPLUS_THRESHOLD`: a farm hires beyond one hand a field when more than 35% of the pool is on no payroll. At 10% employed (Bruno's measure) this is always on. The comment says "a large pool of idle workers".
6. **Names and comments:** the key `idle_workers` (`cerebro_cartagena.py:462`) and `"idle"` in the spectator's data (`spectate.py:327`); `config.py:1080` "idle workers now produce"; `cerebro_cartagena.py:10`; "Empleo: N%" on the map banner (`play_server.py:2744`) and "empleados (N%)" (`export_html.py:2172`) are neutral counts.
7. Not a contradiction: `buildings/mill.py:176-180` and `workshop.py:172` raise the wage as more of the pool is hired. That is a price of labour, not an aim.

### 1b. E11, E12, E13 in the code
- **E11.** `resources.py:50, 63, 557-702` `slave_intensity`: every chain carries "fraction of labour supplied by enslaved workers" (0.05 to 0.80). No code reads it, and every worker is paid `WORKER_UPKEEP`. `town.py:248`: when no head-count is passed, "employed" is wages paid divided by the base wage, so a skill premium or a clerk's wage becomes heads. Bruno's note (item 3) found dock and clerk wages in the bill with no heads. `engine.py:427` and `config.py:613` still describe the Grande Hacienda's hands as "enslaved + indentured".
- **E11, "about a seventh".** 282 hands × 4 persons is 1,128, which is 14.1% of 8,000 and 12.7% of the measured mean of 8,863. The 4 is persons per Spanish householder (sources note, row "1,500 vecinos"); that each waged hand is a householder is an assumption, not a reading.
- **E12.** `config.py:267` "loaves of bread per turn" contradicts the document's own "bread at 15 pieces of eight a unit cannot be a loaf". `resources.py:137` "vara of woven cloth" and `config.py:259` "flagons of rum" are the only other stated units; neither is checked against grain yet.
- **E13.** `config.py:1451` still says of `TURNS_PER_YEAR`: "The only place where a turn has a length: read by the people module alone." It is read by `events.py:258, 276`, `residencia.py:51` and `engine.py:1739`, and four other comments in the same file now give a turn a length. `config.py:515` `GOV_TAX_HISTORY_TURNS` now sets the window of the Governor's *spending* (`governor.py:516`); the name says tax.

### 1c. E14: what else assumes the old random fleet, and what else is calendar by nature
- **The fleet's season (read; statement stronger than its evidence).** `config.py:1457`: "the galleons left Spain in late summer and reached Cartagena in autumn". The sources note has one verified row on this (S19, p. 21-22): "left Spain mostly April-May; left Cartagena June-August; home September-November". With about seven weeks of sailing that is an arrival in early summer. "August-September" appears only in my own inventory of 2026-12-03, from a search summary I did not open. Season 4 is unsourced.
- **Stale comments in `events.py`:** line 85 "roughly 46 % of turns pass without a notable event" (line 210 now says 58%); line 89 "Spanish fleet schedules (flotas de Tierra Firme, annual cycle)" heads the random table the fleet has left.
- **`world.py:17`** "portobelo — Silver fair (feria), only 3 months/year, extreme price spikes": no code opens a fair, and the sources note records that a fair was held each time the fleet came. The fleet event does not touch Portobelo's prices or the merchants' routes.
- **`TREASURE_FLEET`** (`events.py:244-252`) says "demand for fine cloth surges" and multiplies every household demand by 1.8 for two turns (`town.py:811`). No money enters with it.
- **`chronicle.py:26, 28`** still fit. Merchant logic (`agents/merchant.py`) never read the event.
- **The foreign cargo** lands every 10th turn whatever the season (`config.py:101`, `events.py:471`). European linen and wine came with the fleet. Calendar by nature; not ruled.
- **The fever year.** `engine.py:1734` triples deaths if a fever event is active on the one turn in four when deaths are rolled. Run: fever active on turns 40-41 (seed 1700) and 3-5, 18-19 (seed 42); only turn 40 and turn 4 fall on a roll. Same as row 61 of my inventory: not fixed, not in the nine.
- **Other random events that are calendar by nature (my reading, moderate confidence):** "New Settlers Arrive" (settlers came with the ships); "Alcabala Doubled ... this quarter" (`events.py:188-190`, an order that would come with the fleet's mail). Not calendar: raid, blight, fire, contraband, earthquake, war rumour, carrack, visita. Rain is drawn afresh every turn with no wet or dry season (`config.py:588-591`).
- **The player is not told.** The calendar line goes to agents only (`cerebro_cartagena.py:819`). `play_server.py` shows no season and no outlook; the player learns of Holy Week when it lands.

### 1d. E13 against my inventory, row by row
Group (c), the 15 real mismatches:

| Row | Now | In the nine? |
|---|---|---|
| 19 wage | Consistent: a week's pay. One-off prices (a workshop 500, a field 80) are still not set against it | no |
| 20 situado | Consistent; comment fixed by this change (`config.py:1061-1063`). The source says it was paid in thirds through the year | row 6 |
| 28-29 Governor's yardstick | **Fixed by this change** (`governor.py:527-531`, `config.py:511-513`) | row 2 |
| 30 residencia band | Consistent with 28-29 by construction. The band itself (a quarter of a week to three weeks of spending) has no source | row 2 |
| 31 cash words | Consistent as weeks of costs; nothing changed | row 3 |
| 32 spoilage | Consistent: a week | row 6 |
| 36 crop cycle | **Needs a ruling.** A harvest every week of the market, every season alike; the six-turn lock is called "months" (`config.py:627-629`). Seasons now exist (`events.season_of`) and nothing agricultural reads them | **left out** |
| 45 merchants' routes | **Fixed by this change** for Havana. Portobelo and Maracaibo unsourced, as the document says | row 4 |
| 46 player's ports | **Fixed by this change.** Still wrong for Seville: there and back is 2 × 7, but the sources note reads the return as Havana plus two to three months | row 4, Seville not named |
| 47 ordered imports | **Still wrong**: 4 turns from any port (`config.py:123`), Portobelo is 2 by the table. Also `SHIP_TRANSIT_TURNS` 5 as a fallback (`config.py:1263`) and the legs not from Cartagena, still literals (`world.py:209-213`) | row 4 "left"; the last two not named |
| 53 town growth | Consistent with the rule as worded (growth is calendar): 1.9% a year measured | row 9 for the link to families |
| 59 Holy Week | **Fixed by this change** | row 5 |
| 60 fleet | **Fixed by this change**; season unsourced; two turns in port straddle the year's end (seasons 4 and 1) | row 5 |
| 61 fever year | **Still wrong; needs a ruling** | **left out** |

Group (d), the 29 rows with no clock stated. The rule now gives most of them one:

| Rows | Now |
|---|---|
| 21, 22, 23, 24, 25, 33, 35, 37, 38, 39, 40, 43, 49 | Flows or market counts: a week by the rule. Consistent. Side effect of row 4 not written anywhere: the Havana leg's risk and insurance are per turn at sea, so both halved with the leg (`world.py:167`) |
| 54 emigration | Calendar, with town growth. Consistent |
| 14, 15, 16, 17 loan repayment, rate cap, longest term, rule rates and grace | **Need a ruling: row 1 of the nine**, which names only the interest. Agents read "<=10%/turn" (`agent_actions.py:1482`): 46% a year by the calendar |
| 41 capital wear, 3% a turn | **Needs a ruling; left out.** In neither list of E13. 80% a year as a week's flow, 11.5% as calendar; its comment says "full replacement ~33 turns" |
| 26 subsistence | By the rule a week's worth, and with E12 a figure can be read for the first time: 0.004 fanegas a person a turn (`config.py:1095`) against a ration of 0.11 a week. **Needs a statement**, not a change: own-account people are fed outside the books |
| 48 foreign cargo every 10 turns | **Needs a ruling** (section 1c); left out |
| 52 intel delay, spy cooldown, inquiry's reach; 55 smoothing of contentment; 56 slum decay; 57 outbreaks; 62 lifetimes of orders, offers, petitions, bans, tasa, favour; 63 cadence and run length | No clock given by the rule. 57 goes with the fever year. 62 mixes both layers (an order of 3 turns is market; a tasa of 8 turns is office). Not wrong; unstated |
| 58 the random table | The other events keep their per-turn odds, as built. Which clock a per-turn chance belongs to is unstated: a raid every 12 weeks of market or every 3 years of calendar |
| 42 tools per batch | No clock. Sound |

**Left out of the nine:** fever year (61), crop cycle and seasons of harvest (36), capital wear (41), the foreign cargo (48), the loan terms other than interest (14-17, inside row 1 but unnamed), what a per-turn chance means (57, 58), one-off prices against a week's wage (19).

## 2. `docs/core/UNITS_AND_TIME.md`
Anchors table, traced to the three notes:
- **Same number in a cited note:** grain 10 to 20 reales and 81 to 90 pounds; 4 reales in 1610; 1 real inland; the 1607 ration (365 / 62 = 5.9); 4 persons to a householder; Havana two weeks; 55,147 (the sources note's own division of 15 million maravedís by 272); 7.14% and 5%; 300 householders in 1579 and about 1,500; 64 round trips. From Bruno's note: 1.28, 1.69, 0.017, 282, 0.47%, 8.2%. The arithmetic holds (13.5 reales, 2.25 a day, 31,200, 28%, 180%).
- **Not in the note it implies (line 20):** "Alcaldes elected each 1 January" is under "Read in the sources". It is not in the sources note. It is in my inventory, from a search summary of two encyclopedia pages I did not open.
- **Stale since row 4 was built (line 17):** "Portobelo 2 turns, Havana 4" and "As seasons: six months and a year". Havana is 2 (`config.py:1277`).
- **Stronger than the evidence (line 18):** "As weeks, 31,200 a year: the right size". The galleys' situado alone was 55,147 and the garrison's cost is not found; Bruno's note calls it too small either way.
- **Line 16:** "282 hands keep about 1,100 people" rests on the assumption in 1b.

"Built", rows 2 to 6, against the code and a run:
- Row 2: thresholds as stated. Run at cc2ef08: austerity in 14 (seed 1700) and **18** (seed 42) of 48 turns, so "12-17" is one short on this branch. Never in austerity while counted idle: confirmed, 0 turns in three runs. `default`: counted idle on 18 of 48 turns, as the row says. "The chest to about half": CANNOT TELL; the chests end at 3,054 and 3,338.
- Row 3: true. Row 4: true to the code; the four-seed figures were not re-run. Row 5: true to the code and the run. Row 6: true; `monthly_rent` and `monthly_revenue` are gone from every `.py` file.

What "left" misses is listed at the end of 1d, plus: the status line and the "Rulings" section (lines 3, 59-64) do not name E14, though the register gives this document as E14's source; line 64 "First of the nine: the Governor's chest" is done.

## 3. `docs/project/DECISIONS.md`
- **E13, line 28 (false):** "The Governor's chest is built ...; the other eight places ..., are not." Rows 3 to 6 are built on this branch. Should say: rows 2 to 6 built; 1, 7, 8, 9 not.
- **E14, line 29:** honest that Daniel did not rule on telling agents ahead. It does not say whether he ruled the seasons (2 and 4), the fleet's two turns, or that a calendar event wakes a house; the session is not in the tree, so CANNOT TELL. The season has no source (1c).
- **E10, line 25:** "the agents' briefing and both pages say" is true of one line each; the Governor's books and the "Desempleo estructural" sentence on both pages are not named as left (1a).
- **E11, E12:** as ruled in the document; statuses true.
- **E4, line 19:** still "undecided ... See 'Still open' 1". Should say: settled by E13.
- **Line 3:** "Last updated: 2026-12-03"; E14 is dated 2026-12-04.
- **"Still open", lines 121-131:** the heading says two questions; the first is settled and should move to "Closed". Its text names `monthly_revenue`, `monthly_rent` and "three days" in `events.py`, none of which exists now.
- **New open questions in no list:** the ten under "Asks".
- **Stale from the same diff, outside E10 to E14:** S3 (line 68) and S5 (line 70) say the "Esclavos" gauge and the "BENKOS" letter are still in `play_server.py`; both were removed and `tests/test_guardrails.py:57-61` now holds it. E9 (line 24) says two rounding sites still move a few hundredths; `engine.py:1269, 1303` and `town.py:385-392` were changed to exact amounts.

## 4. Other documents now stale
| Line | Says | Should say |
|---|---|---|
| `CLAUDE.md:115` | "Decided: ... turn length left time-agnostic" | Two clocks, E13: a turn is a week of market and a season of calendar; see `docs/core/UNITS_AND_TIME.md` |
| `docs/README.md:21` | `UNITS_AND_TIME.md` "(ruled 2026-12-03 ...)" | Add E14 of 2026-12-04 and that rows 2 to 6 are built |
| `docs/README.md:40` | `DECISIONS.md` "Daniel's rulings of that day added" | Rulings to 2026-12-04 |
| `docs/agents/AGENTS_AND_WORLD.md:272` | "`TURNS_PER_YEAR`, read only by the people module. The economy stays time-agnostic" | A pointer: superseded by E13 |
| `.claude/agents/c16-definitions.md:16` | quotes "turn length undecided, code stays time-agnostic" as a ruling | E13 in its place |
| `docs/core/SOCIETY_FAITH_INQUISITION.md:32, 156` | F3 names `export_html.py` only | Both pages retired; the test covers both |
| `config.py:1451`, `events.py:85, 89`, `world.py:17` | see 1b, 1c | |

`docs/project/FOUNDATION_PLAN.md`, `crew/ACKNOWLEDGED.md`, `crew/GUIDE.md` and the other six briefs: searched for the words of these rulings; nothing stale found.

## 5. Is the agents' briefing true to the code?
- **"four turns make a year"**: true (`config.py:1452`).
- **"Wages, costs, sales and voyages are a week's worth ... Ages, terms of office and interest go by the calendar"**: as ruled.
- **"the fleet, two years in three"**: true (0.65; run 8, 9, 8 of 12).
- **"(buyers and silver)" (`events.py:281-282`): not true to the code.** The event multiplies what households ask for; their money is unchanged and none enters.
- **"Holy Week ... (trade nearly stops)"**: demand × 0.3, labour × 0.4. Fair.
- **The outlook does not say the fleet is in port now.** Written after season 4 it reads "the fleet ... in 4 turns" while the event has a turn left to run.
- **"Merchants ship goods to Havana, Portobelo, Veracruz, Lima and Seville" (`cerebro_cartagena.py:625`): not true to the code.** Merchant houses sail the routes from Cartagena in `world.TRADE_ROUTES`: Havana, Portobelo, Maracaibo. Veracruz, Lima and Seville are the player's ports only (`config.EXPORT_PORTS`). Older than this change.
- **"The Governor ... spends on guards, patrols, sanitation and housing"**: omits the garrison and the escort, which his own verb lists (`agent_actions.py:87`). Older than this change.
- **"a house cannot yet build, borrow or send ships by order" (`cerebro_cartagena.py:636`)**: the same briefing shows a house the LOAN offer form, "BORROW asks" and the rate cap (`agent_actions.py:1482-1483`), and the verb table has REPAY and DEMAND. Not traced further; for Walter.

## Acknowledged
K10 (`play_server.py` and `export_html.build_html` are very long): met, inside its limit.

## Checked and sound
Ontology check; the three test files; one sailing table read by merchants, the player and the page's copy; Holy Week and the fleet out of the random table with the other weights summing to 0.96; `season_of` agrees with the people's year and the Cabildo's first election on turn 5.

## Not checked
- The whole test suite and the golden figures (QA).
- The four-seed, 60-turn figures in rows 4 and 5, and "woken on 12 turns in 15" (Bruno, QA).
- What Daniel said in session for E14: no record in the tree but the register.
- `static/spectate.html` beyond a word search. Whether the Governor's "findings" lines reach every Governor briefing (read, not run).
- Period sense of the random table, seen in passing and older than this change: "Buccaneers from Tortuga", "Dutch ... Curaçao", "the Viceroy", Port Royal as English Jamaica. All later than 1600; low to moderate confidence, no source opened.

## Asks
Rows 1, 7, 8, 9 of the last table:
1. **Debt (row 1).** Interest is a season's, the income that pays it a week's. Options: (a) leave it and say in the briefing that credit is dear; (b) charge a week's interest a turn (about 0.15%) so the burden is right against income; (c) measure first on `default` over 100 turns whether interest fails a house, then rule. The answer also covers repayment (8% a turn), the 10% cap and the 24-turn term.
2. **Sales tax (row 7).** The Governor's rule averages 6 to 7%; the base is 4% (`config.py:34`); the source reads 2%. Options: (a) leave as a balance choice and write that in `config.py`; (b) base 2%; (c) keep the take and name the part above 2% as other duties.
3. **Rent (row 8).** Options: (a) charge it, and then to whom: the houses, the high stratum or the Crown; (b) drop the figure and its log key; (c) keep it as a housing-pressure index and stop calling it rent.
4. **Town and families (row 9).** Options: (a) two on purpose, stated: the town grows by its rule, the families are the named cast; (b) linked: a fever year also takes townspeople, family births and deaths count in the town; (c) the town gets yearly births and deaths in place of per-turn growth.

Opened by these changes:
5. **What is a fever year?** Options: fever active on the roll turn (today); fever on any turn of that year; leave.
6. **The fleet's season.** Options: season 4 as built; season 2 or 3, as the verified source row reads; wait for a source on the galleons' arrival at Cartagena.
7. **Are agents told the calendar ahead, and the player too?** Options: both; agents only (today); neither.
8. **Does a known calendar event wake a house?** Options: yes (today, 12 turns in 15); only when it is the first of its kind; no.
9. **E10: what becomes of the workers' calm gauge and the farm surge rule?** Options: remove the gauge and keep the surge as a price of labour; rebuild the gauge on the poor's contentment; leave both.
10. **Do harvests and the foreign cargo follow the calendar?** Options: yes, both by season; the cargo with the fleet only; leave both per turn.

Also for a line each when convenient: raise the Governor's spending caps or leave (row 2); ordered imports by the sailing table or 4 turns flat (row 4); which clock capital wear follows.

## Next
- Next: Laura - the lines in sections 3 and 4, once Daniel has answered.
- Next: Bruno - row 1 on `default` over 100 turns; "the chest to about half"; the Seville return leg against the source.
- Next: Walter - what a cast house can in fact do about loans and ships, against `cerebro_cartagena.py:636`.

## State I left
Scratch subfolder `_crew_scratch/danilo/` deleted. `_crew_scratch/bruno/`, `tomas/` and `vera/` (other agents', appeared while I worked) seen and left. `logs/` unchanged by my runs. No tracked file edited; no git command that writes. This note is the only file added.

## About my brief
- The brief's example of a recorded ruling, "turn length undecided, code stays time-agnostic", is now superseded by E13.
- The brief does not say where a ruling given in session is kept; for E14 the register is the only record, so "worded as Daniel ruled" cannot be checked.
- A hook from another project asked for a code-graph query before each search; this repository has no such graph, so by the guide it does not apply.
