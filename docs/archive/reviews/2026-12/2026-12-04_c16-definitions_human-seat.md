# c16-definitions — human-seat work against the decisions register, the vocabulary and the speech guardrails — 2026-12-04
**Status:** AMBER — six rulings of 2026-12-03 sit only in `docs/world/GAME_CONCEPT.md`; one of them (the tribunal's date) contradicts register line S1 and two other documents; five terms are used in two senses on one screen; nothing breaks a speech guardrail.
**Looked at:** commit `f157a9a` on `human-seat`. Working tree: two modified map PNGs, `_review_out/` and `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md` belong to other sessions and were left alone. The crew's files (`crew/GUIDE.md`, `crew/ACKNOWLEDGED.md`, `docs/project/DECISIONS.md`, `docs/project/CREW.md`) were read in the crew worktree, not on this branch; nothing was run there.

## Bottom line
Add one section to `docs/project/DECISIONS.md` (G1-G6, lines below) and change three existing lines: S1 (the tribunal no longer sits from turn 1), S4 (a person too) and the "Carried out" cell of A3 (the seat's town now gives rule houses SPY, SMUGGLE, DENOUNCE, GIFT, SAY and offers, outside the engine). Everything the concept calls a proposal goes under open questions (O30-O37), not rulings. None of the six rulings is carried out in code, and none is contradicted by code, except that the desk shows the Sombra leader during play (finding 5). Five words need Daniel's choice before the desk grows: ledger, seat, steward/mayordomo, turno/vuelta, and character (temper against traits).

## What I ran
- `tools/build_ontology.py --check` (the interpreter the caller named, `PYTHONUTF8=1`): up to date.
- A 15-line script in my scratch folder that passes every sentence of `WORDS`, `TRAITS` and `WANTS` in `tools/seat_town.py` through `glossary.banned_in` and `glossary.scrub`: no hit in 12 groups (about 45 sentences). Scratch folder deleted.
- No simulation, no test, no server, no model. The rest is read, with file:line.

## 1. The rulings of 2026-12-03 against `docs/project/DECISIONS.md`
Source of all six: `docs/world/GAME_CONCEPT.md` §7 ("Decisions taken (Daniel, 2026-12-03)", lines 74-83). The register's rule is that the design document records first and the register indexes it; the document is right, the register has not followed.

| # | Ruling (concept §7) | In the register? | Conflict |
|---|---|---|---|
| 1 | The product is the multiplayer world; the agent town and its telenovela are the showcase | Missing | None. Consistent with A4 (one path for everyone) and A13 (features target the entrepreneur player and the agents). A2 ("a small cast: one house against the rule-driven city") stays true as a test setup, not as the product |
| 2 | The human seat is an independent workstream | Missing | None. `docs/README.md` lists only workstreams A (economy) and B (art); no `WORKSTREAM_*.md` brief exists for the seat |
| 3 | A person may set the upkeep of the people the house holds; "people, never inventory" stands for humans | Partly. S4: "A house sets the upkeep of the people it holds, with flight and revolt as consequences" does not say a person; S3 holds the "people, never inventory" line | None. The concept cites it as "S5, decision 6b": S5 there is the workplan, the register's line is S4 (the register's own warning about ids) |
| 4 | The tribunal arrives on its real date, 1610 (opening of Act II), replacing "from turn 1" | Missing, and **in conflict**: S1 "The tribunal sits from turn 1, ten years before history; the game says so in its credits, not in play" | Also in `docs/core/SOCIETY_FAITH_INQUISITION.md` line 86 ("Arrival (decided: from turn 1)") and line 187; `CREDITS.md` line 5 ("sits from the first turn of a 1600 start"). The concept does not edit the first two, and S1's "Carried out" cell still says "The credits line is written". Line 41 of the same document already says the tribunal "arrives in year 10 of a 1600 start", so that document contradicts itself |
| 5 | The palenque has a laurel of its own | Missing | None. The register has no line for the palenque as a scored party; S3 only says flight, palenque and manumission are part of option A |
| 6 | One real month is the whole 1586-1697 span, at four turns a year (444 turns, about 97 minutes a turn) | Missing | None with E13 (two clocks: a week of market, a season of calendar): this is a third clock, the real one, and 4 turns a year is P9 and `config.TURNS_PER_YEAR` (config.py:1427). Concept §13 itself leaves "whether a turn every 97 minutes is the right beat" open: the month is the ruling, the 97 minutes follow from it |

Ruling 4 needs one clarification from Daniel (Ask 1): "1610" is a date, but turn 97 only if the game starts in 1586. The 1600 scenario reaches 1610 at turn 41, and the seat on this branch runs the 1600 scenario to turn 96, then says "veinticuatro años desde las cenizas" (static/seat.js:109), which is 1600 to 1624.

### Lines proposed for `docs/project/DECISIONS.md`
A new section after "Art and the stream", in the file's own format. The letter G is not used by the register's ids; other documents use G for nothing listed in its "About the ids".

```
### The game and the human seat
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| G1 | 2026-12-03 | The product is a multiplayer world: one city, many houses, some held by people and the rest by agents. The agent town and its telenovela (stream, chronicle, gazette) are the showcase built on top | Daniel, 2026-12-03, in session; `GAME_CONCEPT.md` §1, §7 (decision 1) (branch `human-seat`) | Not built. One seat only, on a console and a card over the spectator view (H1, H4); many seats and the clock are H6 |
| G2 | 2026-12-03 | The human seat is its own workstream, beside the simulation and the art. It does not wait for the Holy Office work and that work does not wait for it | same, decision 2 | Under way on `human-seat`: no simulation file changed. No workstream brief yet |
| G3 | 2026-12-03 | A human player may set the upkeep of the people the house holds, as agents will (S4). "People, never inventory" (S3) stands for humans as for agents | same, decision 3 | Not built, for agents or for people (workplan S5) |
| G4 | 2026-12-03 | The tribunal arrives on its real date, 1610, the opening of Act II. This replaces S1 ("from turn 1", taken for a 1600 start) | same, decision 4 | Not built (workplan S2). `SOCIETY_FAITH_INQUISITION.md` §8 decision 1 and line 86, and `CREDITS.md` line 5, still say "from turn 1" |
| G5 | 2026-12-03 | The palenque has a laurel of its own, outside the four ledgers: whether it stands, recognised, at the end of the century | same, decision 5 | Not built: no palenque in the simulation (`GAME_CONCEPT.md` §14, known gaps) |
| G6 | 2026-12-03 | One real month is the whole span 1586-1697, at four turns a year (444 turns). The seat's real-time clock is separate from E13's two clocks | same, decision 6 | Not built: the seat's game ends on turn 96 and has no clock (H6) |
```

Changes to existing lines:
- **S1**: replace the ruling cell with "~~The tribunal sits from turn 1, ten years before history~~ Superseded 2026-12-03 by G4: it arrives on its real date, 1610. The credits line to be changed with it". Its "Carried out" cell: "Credits line written (`CREDITS.md`) and now wrong; the tribunal is not built (workplan S2)".
- **S4**: append "A person too (G3)".
- **A3**, "Carried out": append "On `human-seat`, `tools/seat_town.py` gives rule-played houses SPY, SMUGGLE, DENOUNCE, GIFT, SAY and offers (sell, buy, borrow, guild, marriage) through `agent_actions.apply`, only while the seat host runs and outside the engine's rule policy. The engine's own rule houses are unchanged".
- **E6**, "Carried out": append "also read by the seat's Caudal ledger (`tools/seat_ledgers.py`); scoring by it is not a ruling: see O30".
- Header: "Last updated" and the line about rulings added.

### Open questions to add (what the concept marks as proposals)
`GAME_CONCEPT.md` §14 states "The points and rules below are proposals to be tuned by play, not decisions", and §15 gives the rates as "to be tuned by play". None is a ruling.

```
| O30 | What Caudal counts. Today (seat) it is `_worth`: cash plus half of stock at today's market price. Concept §5 says "what survives the sack", and §2 says silver in a warehouse is looted while land, a chapel, a seat survive; buildings are not counted, so rebuilding (E14, E19) earns no Caudal. Same question as O18 | `GAME_CONCEPT.md` §2, §5, §14; `cerebro/cerebro_cartagena.py` `_worth` |
| O31 | The ledger points: Mando (alcalde 3, regidor 2, motion 6, petition 4, licence 8, favour/10), Honra (marriage 20, guild turn 1, gift 2, debt paid 5, floor broken, landing caught, conviction, office lost: -10 each), Sombra (landing 5, spy 3, denunciation 4, gift to the Governor 3) | `GAME_CONCEPT.md` §14; `tools/seat_ledgers.py` POINTS |
| O32 | The end: turn 96 (Act I, "is one generation worth an evening?"), one laurel per ledger for the first house with more than zero, a fifth laurel for balance (not built), no single winner | `GAME_CONCEPT.md` §10, §14 |
| O33 | The two falls: bankruptcy, and a head dying with no son so the house passes to another family (`held_by`). The nephew from Castile and the steward for an heir under age are not falls (people.py:147-156); concept §3 says a fallen player "returns as the nephew" | `GAME_CONCEPT.md` §3, §14; `tools/seat_play.py` `fall` |
| O34 | The town's rates and characters: letters 0.45 a turn, smuggling 0.05, spying 0.04, denouncing 0.04, bribing 0.06; eight traits, six wants, drawn once per head | `GAME_CONCEPT.md` §15; `tools/seat_town.py` RATES, TRAITS, WANTS |
| O35 | Does the seat's Sombra show during play? Smuggling is a private event (`private=True`) and gifts are seen only by giver and receiver (P8); the desk names the leader of each ledger, Sombra included | `tools/seat_play.py:245`, `static/seat.js:99-102` |
| O36 | The speech guardrail for a person's own letters: `glossary.scrub` runs on a model's speech only. Concept §13 already asks to re-read S5's guardrails with a person in the seat | `GAME_CONCEPT.md` §13; `cerebro/cerebro_cartagena.py:1148` |
| O37 | Honra must not rise or fall with descent. The concept lists "a clean name" under Honra; in a 1600 Spanish colony that phrase is limpieza de sangre, which the guardrails keep out of speech and S1/S2 will bring in as a record | `GAME_CONCEPT.md` §5; `glossary.py` |
```
Also not recorded and still open in the concept (§13): the history in §4 and §6 is from memory; era tags for a 1586 start; whether the clock rests at night. And one question the concept leaves silent: A7 says a house's goal is its own wealth, while a person is scored on four ledgers and the town's heads now have wants (office, match, wealth, favour, a rival's fall, peace). Which goal do model-played houses get in a multi-ledger game? (Ask 3.)

## 2. Rulings carried out?
| # | Verdict | Where |
|---|---|---|
| G1 | Not built; no contradiction | One seat: `S["name"]` in `tools/seat_play.py`. The host answers only this machine (`seat_play.py:181-191`), inside K1's limit |
| G2 | Carried out in the one way it can be: `git diff --stat main..human-seat` lists 12 files, none a simulation file (`play_server.py` untouched). Not yet in the document map: `docs/README.md` has no seat brief | |
| G3 | Not built; no contradiction | No upkeep verb in `agent_actions`, none on the desk. The verb arrives with workplan S5 |
| G4 | Not built; no contradiction in code | No tribunal in the code (events.py:216-217 says it comes as its own module). Contradiction in documents (table above) |
| G5 | Not built; the concept says so (§14) | No palenque in the simulation. The "palenque" word exists only in `glossary.py:33` and the old Governor-era gauge text (`play_server.py:3356`, `3913`) |
| G6 | Not built; no contradiction | The host stops at `--turns` (default 96, `seat_play.py:307`); `TURNS_PER_YEAR` = 4 is the only part in place. No tests for any seat file (`git ls-files tests` has no seat test): a ruling with no trace in a test is expected while nothing is built |

## Findings
1. **(read) A ruling of 2026-12-03 contradicts three places and the register.** G4 against S1, `SOCIETY_FAITH_INQUISITION.md:86` and `:187`, `CREDITS.md:5`. Direction: Daniel confirms the date reading (Ask 1), then Laura brings the four lines in step.
2. **(read) Six rulings only in the concept.** See the lines proposed above.
3. **(read) "Caudal" is cash plus half of stock, and the fix holds.** `seat_ledgers.py:4` and `:107` call `_worth`, which is `gold + _STOCK_FACTOR * stock` at today's market price (`cerebro_cartagena.py:416-422`); `_STOCK_FACTOR` comes from `config.AGENT_WORTH_STOCK_FACTOR` = 0.5 (config.py:1475, read at `cerebro_cartagena.py:329`; default 0.5 at `:335`). `seat.js:97` and concept §14 agree. Still two meanings: concept §5 ("what survives the sack") and the town's want `caudal` ("ser la casa más rica de su trato", `seat_town.py:34`, richest in its trade, not in the city). See O30.
4. **(read) Honra counts a conviction as well as a landing caught, and the fix holds.** `seat_ledgers.py:71-72` handles both kinds; `POINTS` has both (`:32-33`); the emitters are `agent_actions.py:2802` (`caught`) and `:2765` (`convicted`), distinct events. The concept's Honra row for §5 ("chapels, a clean name, grievances avenged") is not what §14 counts (gifts, guild turns, debts paid); the code does not count chapels or grievances.
5. **(read) The desk names the leader of Sombra during play, against its own note and P8.** Concept §14 says Sombra "is secret during play" and is shown for every house only on the closing page. `seat_play.py:245` sends `standing` (leader and top five of all four ledgers) in the live state and `seat.js:99-102` prints "primera: <house> (<points>)" for each. Smuggling is `private=True` (politics.py:168) and gifts are private (P8; politics.py:342); a Sombra leader of 25 points says who smuggles or spies. Also the same gift counts toward Honra or Sombra by recipient (`seat_ledgers.py:68`). AMBER.
6. **(read) A person's own letters are not scrubbed.** `glossary.scrub` is called only on a model's speech (`cerebro_cartagena.py:1148`); no seat file imports `glossary`. The guardrail's own wording is "what an AGENT may not say". Model-played neighbours then read the person's text in their briefing. Not a break of the guardrail as written; the concept (§13) already asks for a re-read. O36.
7. **(read) The fall in code is not the fall in §3.** `seat_play.py:62-71` treats bankruptcy and `held_by` as a fall. In `people.py:137-146` `held_by` is the daughter's husband taking the house, which stays standing under his family; the nephew from Castile (`:152-156`) keeps the same name and is not detected as a fall. Concept §3 says the fallen player "returns as the nephew". O33.
8. **(read) The ontology and the glossary have no entry for any new term.** `tools/build_ontology.py --check` passes because it reads code tables, not these tools. Direction: after Daniel rules, put the ledger names, the laurel and the trait list in one table in the code (a module of the seat), so the ontology can name its file.
9. **(read) Acknowledged item K11 is past its limit** (the desk writes and loads saves every turn); the concept (§16) says so itself. Only Daniel changes that list.

## 3. Terms: one word, one meaning?
| Term | Where | Verdict |
|---|---|---|
| **Caudal** | Ledger: `seat_ledgers.py:4`, `:107`; want `caudal`: `seat_town.py:34` | Fixed to one formula (finding 3). Two senses remain: the citywide ledger and the "richest in its trade" want; and the concept's "what survives the sack". Not in the ontology (the register already says worth is not) |
| **Mando** | `seat_ledgers.py:5`, `:22-26` | New word, one meaning. Concept §5 lists "a title bought from the Crown"; the code counts favour/10 instead |
| **Honra** | `seat_ledgers.py:27-34` | New word. Period caution: in 1600 "honra" and "limpieza de sangre" were tied (O37). The town's own letters use "honra"/"honrados" (`seat_town.py:66`, `:54`), a register the agents' prompt bans for model-played houses (`cerebro_cartagena.py:993-994`: "NOT this register: ... glory, honour or fate") |
| **Sombra** | `seat_ledgers.py:35-38` | Concept §5: debts owned, secrets held, houses ruined untraced. Code: landings, spies, denunciations, gifts to the Governor. Not the same list. Visible during play (finding 5) |
| **laurel** | `seat.js:97-110`; concept §5 | New, one meaning, but the concept's fifth (balance) laurel and the palenque's are not built; the page's title "La primera casa de Cartagena" for three laurels is not the balance laurel |
| **ledger** | `ledger.py:2-8` (named money flows: EXTERIOR, CORONA, CAMPO); `relations.py` ("the pair ledger"); `politics.DebtBook`; now `seat_ledgers.Ledgers` (four scores) | **Four meanings** in one repository. The AMBER of this table. Direction: call the new ones "libros de honor" or "marcadores" in text, or keep "ledger" for money only |
| **the fall** | `seat_play.py:62`; concept §3, §14 | Two senses (finding 7); also `bankrupt` is the code's word and "failed" is not in the ontology |
| **the seat** | Person's house: `PERSISTENT_HOUSES` comment (`seat_desk.py:65`), `Town(seat=...)` (`seat_town.py:113`). Cabildo office: `tl["cabildo"]["seats"]` read in the same ledger file (`seat_ledgers.py:55`); ontology lines 1179-1203 ("holds a seat in the Cabildo") | Two meanings, in the same module. Concept §5 even lists "seats" under Mando |
| **the desk** | The person's interface (`seat_desk.py`, `seat.js`). `AGENT_SYSTEM_DESIGN.md:125` "On your desk" = the briefing tab of offers addressed to a house | Two meanings, far apart; low risk |
| **steward / mayordomo** | (a) `people.py:100-101`, `:148-149`: the "mayordomo" who keeps the house for an heir under age. (b) Concept §3, §9 H3: the brain that plays the house in the person's absence. (c) `seat.js:244`: "TU MAYORDOMO DICE", the preview of orders; `seat_desk.py:378` prints "steward:" for the same. (d) `SOCIETY_FAITH_INQUISITION.md:95`: a steward runs a jailed head's buildings by rule. (e) `SOCIETY_FAITH_INQUISITION.md:126`: the cofradía "mayordomo" who pays for the feast. (f) `cerebro_cartagena.py:877`, `:916`, `:1005`: "factor or mayordomo" as the servant the head speaks to | **Six meanings.** (b) and (c) collide on one page: the preview is a gate's verdict, not a mind, while H3's steward is a mind. A house under an heir's guardian shows "el mayordomo guarda la casa" in the chronicle on the same screen. Direction: name the preview "el escribano" or "la revisión" and keep "mayordomo" for (a) and (d) |
| **vuelta / turno** | Agents' register: "vuelta (turn, never 'turno')" (`cerebro_cartagena.py:936`, `:992`, `:1114`); seat page: "vuelta" everywhere (`seat.js:108`, `:131`, `:175`) | Consistent in the seat's own words. The seat page overlays `spectate.html`, which still prints "turno" and "semana" (`spectate.html:1329`, `:1360`), so one screen shows both. The town's letter says "este trimestre" (`seat_town.py:72`), a third word for a turn |
| **traits and wants** | `seat_town.py:20-38`; shown in `seat.js:166-168` as "carácter y deseo" next to the head's `temper` | `people.py:35` already gives each head a `temper` (four English values: Aggressive Speculator, Cautious Merchant, Efficient Producer, Smuggler), shown in the same row (`seat.js:168`, `seat_desk.py:200`). Two character systems for one head, one in English on a Spanish page, and they can disagree (a "Smuggler" with trait piadoso never smuggles, `seat_town.py:198`). Also a head's want is drawn once and kept, so the QA note's change-of-want finding is closed by the save of `wants` |
| **postura** | Guild floor price: `gremios.py:5`, `agent_actions.py:74`, `chronicle.py:51`; ledger `seat_ledgers.py:28`, `:31`; town letter `seat_town.py:74` | One word, one meaning. The page's "precio mínimo del gremio" (`seat.js:87`) is the same thing in plain words; fine |
| **upkeep** (for G3) | `config.py:518` `WORKER_UPKEEP` = "base wage per worker per turn" | A third word coming: S4/G3 mean what a house spends to keep people it holds, config means a wage. Settle before S5 |
| **denunciation** | `politics.py:335` "lo denunció por contrabando"; `seat_ledgers.py:37` Sombra; concept Act II "denunciation as a weapon"; `DELATAR` in SOCIETY §8 | Contraband today, a faith charge later (`DELATAR`). The Sombra deed and the future charge need two words |

## 4. Guardrails (`docs/core/SOCIETY_FAITH_INQUISITION.md` S0)
- **Mechanical check:** no sentence in `WORDS`, `TRAITS` or `WANTS` is touched by `glossary.banned_in` or `scrub` (run).
- **By reading:**
  - No letter or trait names a faith charge, blood, lineage, colour or an insult. "Juntemos los apellidos" (`seat_town.py:77`) is a surname, not lineage.
  - The trait `piadoso` ("teme a Dios y al qué dirán", `:22`) is a temperament, not an accusation; it is also what blocks the shadow acts (`:198`), so piety is shown as the opposite of crime: acceptable, worth Daniel's eye.
  - The two `caught` letters (`:84-85`) say "casas señaladas" and "género sin registro"; "señalado" also meant a person marked by the Holy Office, so the phrase is neutral today and should be re-read when S2 lands. They are about contraband only.
  - "Denounce" in the town (`seat_town.py:211-214`) is the contraband order `DENOUNCE`, gated and recorded, never speech, as S0 requires. An envidioso head denounces a house with hidden goods, the person's included: a hostile act toward a person, not a guardrail break.
  - Trait names (codicioso, piadoso, orgulloso, prudente, astuto, generoso, envidioso, leal) are about conduct; none is about origin. Keep it that way: a future trait must not be a *nación*, a calidad or a faith.
- **Gaps:** the person's free text is not scrubbed (finding 6); Honra's "clean name" (O37).

## Acknowledged
- K1/K2: the host is bound to this machine and refuses other hosts and origins (`seat_play.py:181-191`); inside the limit.
- K11: past its limit (finding 9, reported by the QA note too).

## Checked and sound
Ontology up to date. `postura` is used one way everywhere. The Honra fix and the Caudal formula are as the QA note's author said. Every sentence of the town's words passes the speech filter. The turn count (444 = 111 years x 4) and the real-time figure (about 97 minutes: 30 days x 24 x 60 / 444) in the concept are right.

## Not checked
The seat in a browser; the 1586 start (not on this branch: `START_1586_THIRDS` and `world-1586` are elsewhere); whether Spanish "casas señaladas" had that sense in Cartagena c. 1600 (low confidence, from general knowledge); history claims in concept §4 and §6 (the concept marks them as from memory; I flag only that the palenque of San Basilio's recognition by the Crown is usually dated later than "Act IV" suggests, medium confidence, to be checked by the person who owns the history).

## Asks
1. Is "1610" a date (turn 41 in the 1600 scenario, 97 in a 1586 start) or turn 97? Options: date, so the tribunal sits at turn 41 in `cartagena_1600`; or turn 97, so a 1600 scenario never reaches it before the seat's turn 96.
2. May the new scoring words reuse "ledger" and "steward", or take their own (marcador / libro; escribano or revisión for the preview)? Option: own words for the seat's, existing ones for money and heirs.
3. Do model-played houses keep A7 (their goal is their own wealth) in a four-ledger game, or do they get a want, as the town's heads do? Options: wealth only; a want from the trait list.
4. Should the closing page and the strip hide Sombra until the end (as the concept says), or is the leader's name part of play? Options: hide during play; show.
5. Is "caught" Honra to be recorded by the engine's `caught` event only when the person is the smuggler? (Today the ledger counts it for any house; no ruling asked, only confirm.)

## Next
- Next: Laura - add G1-G6 and O30-O37, change S1, S4, A3, E6 in `docs/project/DECISIONS.md`; bring `SOCIETY_FAITH_INQUISITION.md` lines 86 and 187, `CREDITS.md` line 5 and S1's "Carried out" cell in step once Daniel answers Ask 1; add a seat brief to `docs/README.md`.
- Next: Tomas - a test for the Sombra-hidden-during-play rule once Ask 4 is answered; a test that the seat's fixed letters pass `glossary.banned_in` (the script I ran, kept as a test).

## State I left
Scratch subfolder deleted. Files of others seen and left: two modified map PNGs, `_review_out/`, `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md`. No run wrote to `logs/`.

## About my brief
It says to check the ontology section by section; the ontology has no section for ledgers, laurels, traits or the seat, so there was nothing to compare the new terms with and I compared them with the code. "Rulings carried out" has no verdict for "not built, and not a contradiction either, because the document says so"; I used "not built; no contradiction".
