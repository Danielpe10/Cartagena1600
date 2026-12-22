# Cartagena 1586-1697 — the game: concept, and the human seat

**Status:** concept agreed in outline with Daniel, 2026-12-03; the human seat (§ on the seat) is built: `tools/seat_desk.py`, `tools/seat_play.py`, landed on `main` 2026-12-06 · **Owner:** Daniel · **Last updated:** 2026-12-06
**Reads with:** `AGENTS_AND_WORLD.md` (what exists), `FOUNDATION_PLAN.md` (the groundwork), `SOCIETY_FAITH_INQUISITION.md` (S0-S5), `TOKEN_ECONOMY.md` (cost).

**Why this document.** By December 2026 the project had a deep economy, a wide set of verbs for agents, and a stream to watch. It had no game for a person: no goal, no loss, no end, and a human player who could reach about 14 logistics actions while the agents had about 40 verbs. This document says what the game is, and sizes the first piece of it: a seat a human can sit in.

---

## 1. The product

- **The product is a multiplayer world**: one city, many houses, some held by people and the rest by agents.
- **The agent town and its telenovela are the showcase** built on top: the stream, the chronicle, the gazette.
- **The human seat is its own workstream**, beside the simulation and the art. It does not wait for the Holy Office work and that work does not wait for it.

## 2. The frame: between two sacks

| | |
|---|---|
| Start | 1586, after the English raid and the ransom. The city is burned in part, and its houses are poor and owed money. **Since 2026-12-08 (rulings N1-N22, `PROLOGUE_1585.md`):** a season opens in late 1585 with a prologue in the intact city, the raid comes on its date, and it is a reset: every house reaches this 1586 start burned, poorer than before the fire, with the same purse (a larger one for the merchant houses, and a cargo on credit from Seville) and an equal, lenient share of the ransom. Late joiners start here |
| End | 1697, the French sack. Everyone knows it is coming |
| Length | 111 years. At 4 turns a year (`config.TURNS_PER_YEAR`), 444 turns |
| A season | One real month for the whole century: one turn about every 97 minutes |
| A generation | A head of house rules about a real week; a season sees four or five heads |

**The known ending shapes the whole century.** Silver in a warehouse is looted in the sack. Land, a title, a chapel, a seat, a son placed in Seville survive it. The question each turn is what to turn money into before the sails appear.

**The ending is not fixed.** What the city built and paid for decides whether 1697 is a repulse, a ransom or a sack.

## 3. The seat

- A player **heads a family house**: one of the city's houses, with its head, heirs, books and record with other houses.
- The player has the **same orders, letters and gates as an agent**: up to three orders and two letters a turn. The limit is the game's action budget.
- A player visits about twice a day. Between visits a **steward** runs the house: the agent brain, following the plan and creed the player wrote.
- A player whose house falls **returns as the nephew from Castile** (the succession code already has him), with the old name's grievances and nothing else. Late joiners arrive the same way, with the fleet.

## 4. Four acts, each opening one system

| Act | Years | Turns | What arrives |
|---|---|---|---|
| I. Ashes | 1586-1610 | 1-96 | Ransom debts, rebuilding, contracts for the walls, the Cabildo, guilds, marriage |
| II. The Holy Office | 1610-1640 | 97-216 | The tribunal opens; denunciation as a weapon; lineage; the Portuguese trade at its height |
| III. The rupture | 1640-1670 | 217-336 | Portugal breaks away and its houses are hunted; plague; Jamaica falls; contraband |
| IV. The reckoning | 1670-1697 | 337-444 | Buccaneers on the coast; the palenque wins recognition; the sack |

Systems arrive on the calendar, so a player learns one at a time and the simulation work has an order.

## 5. How a house is remembered

No single ranking. At the end each ledger has its laurel, and one more goes to the house that holds all four in balance.

| Ledger | What it counts |
|---|---|
| **Caudal** (wealth) | What survives the sack, not what was held before it |
| **Mando** (power) | Seats, offices, the Governor's favour, a title bought from the Crown |
| **Honra** (honour) | Marriages, chapels, a clean name, grievances avenged |
| **Sombra** (cunning) | Debts owned, secrets held, houses ruined without it being traced |

**The palenque has a laurel of its own**, outside the four: whether it stands, recognised, at the end of the century.

**Grievances are inherited.** A broken guild floor, a false denunciation, a refused marriage is a record in the pair ledger that the heirs keep. Avenging it pays Honra, so feuds outlive the people who began them.

**The chronicle is the prize.** Each real morning the city publishes its gazette. At the end every house has its page in the century's history.

## 6. The pressure: walls, fleets and sails

From memory, to be checked by the historian role before any of it is shown as history: between 1586 and 1697 the city itself was not taken, but the sea round it, its neighbours and the fleets were hit throughout the century.

- **The walls are a hundred-year public work.** Houses sell stone, lime, food and labour to it: defence contracts are a road to wealth.
- **Everyone wants walls and nobody wants to pay.** The tax for them is a Cabildo vote; the Governor is audited on the result (the residencia's defence counts).
- **Sails sighted is a scare more often than a raid.** Rumour, hoarding, flight to the haciendas: the first real use for intel.
- **The sea is where money is lost**: ships and the fleet season, not the plaza.

## 7. Decisions taken (Daniel, 2026-12-03)

| # | Decision |
|---|---|
| 1 | The product is the multiplayer world; the agent town and telenovela are the showcase |
| 2 | The human seat is an independent workstream |
| 3 | A human player may set the upkeep of the people the house holds, as agents will (S5, decision 6b). The line "people, never inventory" stands for humans as for agents |
| 4 | The tribunal arrives on its real date, 1610 (the opening of Act II). **This replaces decision 1 in `SOCIETY_FAITH_INQUISITION.md` §8** ("from turn 1"), which was taken for a 1600 start |
| 5 | The palenque has a laurel of its own |
| 6 | One real month is the whole 111 years |

---

## 8. The human seat: what the code says

Read on `main` at `e3de382`. The seat is smaller than it looks, because the seam already exists.

| Finding | Where | What it means |
|---|---|---|
| The brain reaches a simulation through five functions that take a house **name** and need no model: what may be ordered now, the options table, the decision schema, preview, commit orders, send letters | `agent_actions.wire` | A person's desk is a second client of the same seam. The gates need no change |
| A house in `PERSISTENT_HOUSES` keeps its orders past 3 turns, and the rules stop answering guild proposals, offers, marriages and loans for it | `c1600/orders/agent_actions.py` (every use of `PERSISTENT_HOUSES`; lines move, search the name) | That set already means "this seat is held by a mind". A person takes a seat by being put in it |
| `is_player` is tested in six places and set nowhere | `c1600/orders/agent_actions.py` | Dead checks. The old `PlayerCasa` path never reached the verbs, and the seat does not need it |
| The facts a house reads (trend, record, rivals, guild, letters, household, politics) are written by code, with no model | `Cerebro._brief_cast`, `HouseMemory.tabs` | The briefing can be shown to a person as it is |
| A decision is one pass: brief, ask the model, preview, repair once, commit | `Cerebro._process`, `_ask`, `_typed_orders`, `_take` | **The one real change in the brain**: split the pass into "brief" and "take", so an answer can come later and from a person |
| One provider for the whole brain | `Cerebro.provider` | Needs one per seat: person, model or rules |
| Plan, lessons and creed are tabs the agent writes | `HouseMemory` | The player writes them, and they are the steward's instructions |
| A world can be saved and loaded, but not the brain or its memory | `c1600/sim/worldstate.py` | A season that survives a restart needs the brain's memory saved with the world |
| `_overrides` and `PERSISTENT_HOUSES` are module state | `c1600/orders/agent_actions.py` | One world per process. Enough for one city with many seats |
| `c1600/server/play_server.py` builds no brain; `c1600/server/spectate.py` builds one without `wire` | | The seat gets a new small host, modelled on the loop in `tools/agent_trial.py`. `c1600/server/play_server.py` is left alone |

**Not checked:** how long one turn takes with a full cast; whether the economy stays healthy past 100 turns (the health runs are 60-100 turns; a century is 444); how the briefing reads to a person (it is about 5,000 tokens of English tables written for a model).

## 9. The human seat: steps

| Step | What | Size | Done when |
|---|---|---|---|
| **H1** | **The desk, in the console.** A host like `agent_trial.py`: one named house is the person's. Each turn it prints the briefing and the options, takes orders and letters as the same JSON object or a short form, shows the preview's warnings, commits | Small | A person can play 20 turns of Casa Aguirre and form a guild by letter |
| **H2** | **Brief and take, apart.** The brain's pass split in two; a seat is person, model or rules; a decision can be held until answered | Small-medium | The same test passes for a model seat as before the split; a person's answer goes through `_take` |
| **H3** | **The steward.** When the person has not answered by the turn's close, the model answers with the person's plan and creed in its briefing; with no model, the rules do | Small | A seat left alone for 10 turns is not ruined, and its record says which orders were the steward's |
| **H4** | **Goal, loss, end.** The four ledgers computed from the record; a house can fall; the run ends on a turn and writes each house's page | Medium | A run ends with a result a person can read |
| **H5** | **The desk as a page.** A new file in `static/`, served by the seat's host: letters to answer, the three orders, the options as the steward's advice, the chronicle | Medium | A person who has not read the code can play a turn |
| **H6** | **The clock and many seats.** A turn every N minutes; a lock round the turn; a name and a key per seat; the brain's memory saved with the world | Medium-large | Two people and the agents share a city for a day and a restart loses nothing |

H1-H4 are the single-player test. H5-H6 make it the multiplayer world.

**H1, first cut, 2026-12-03:** `tools/seat_desk.py`. Run for five scripted turns as Casa Aguirre (seed 1700): an empty answer holds, a price cut goes through, a hire into a workshop without input is refused by the same gate an agent meets, a bad line is taken as no change. It writes the decisions to `logs/`. Not yet tried: a letter, a guild, a full 20 turns by a person. The briefing is about 170 lines a turn, written for a model: readable, but too long for a person, which is what H5 is for. It calls the brain's `_select_speakers`, `_brief_cast` and `_take` directly; H2 replaces that with a proper split.

## 10. The first test: Act I alone

- **Scenario:** 1586 to 1610, 96 turns, one person against model-driven and rule-driven houses, played at the person's own speed.
- **Start:** every house poor and in debt for the ransom (the debt book exists: `politics.DebtBook`).
- **End:** the tribunal arrives and the ledgers are read.
- **Needs:** H1-H4, and a scenario start for 1586. It needs none of S2-S5.
- **The question it answers:** is one generation worth an evening? If it is, the century is worth building.

## 11. What this asks of the foundation plan

`FOUNDATION_PLAN.md` is being worked on and is not edited here. Three requests to it:

1. **A system declares its player's surface**, beside its phases, verbs, state, briefing tab and log keys (step 2, the registry). Without it every later system is reachable by agents only.
2. **A sentence in the definition of done** (step 4): "the player must choose between X and Y, and both cost something." A system for which it cannot be written is chronicle colour, not a system.
3. **A playtest in the loop** (step 4): someone plays the seat before a system counts as done.

Step 1's save is tied to the code that wrote it. A month-long season will see code changes, so the format that outlives them (promised with step 2) is on the season's critical path.

## 12. Cost

From the score sheets: three agents over 30 turns cost 0.53 USD, about 0.006 USD per agent-turn. Forty model seats over 444 turns is then about 105 USD a season at today's rate, before a wake gate. 94% of paid decisions were HOLD (`TOKEN_ECONOMY.md`), so T2 should remove most of it.

The rule to build for: **calls follow events, not turns or houses.** A steward that has nothing to answer costs nothing.

## 13. Open

- The history in §4 and §6 is from memory and unchecked.
- S5 was ruled for agents and a stream. With a person in the seat, read its guardrails again: what the desk shows and how the chronicle tells it.
- Decision 9 in `SOCIETY_FAITH_INQUISITION.md` (the 1636 wave and the 1640 break as events or as a second scenario) is settled by the frame: they fall in Acts II and III of every season.
- Era tags in `c1600/sim/resources.py` are 1600 / 1650 / 1780. A 1586 start needs a tag or a rule for what exists before 1600.
- Whether a turn every 97 minutes is the right beat, or the clock should rest at night.

## 14. H4, first cut: ledgers, the end, the fall, the save (2026-12-03)

Built in `tools/seat_ledgers.py` and `tools/seat_play.py`; no engine file is changed. **The points and rules below are proposals to be tuned by play, not decisions.**

**The ledgers.** Caudal is the house's worth today (cash in full, stock at half today's price, as ruling E6 has it). The other three are deeds, counted each turn from the events the engine's books emit:

| Ledger | Deed | Points |
|---|---|---|
| Mando | a turn as alcalde / as regidor | 3 / 2 |
| Mando | a motion carried in the Cabildo | 6 |
| Mando | a petition granted / a licence received | 4 / 8 |
| Mando | the Governor's favour today | favour / 10 |
| Honra | a marriage (both houses) | 20 |
| Honra | a turn in a guild without breaking the floor | 1 |
| Honra | a gift to another house / a debt paid off | 2 / 5 |
| Honra | a floor broken / a landing caught / a conviction for contraband / an office lost | -10 each |
| Sombra | contraband landed | 5 |
| Sombra | a house's books looked into / a denunciation | 3 / 4 |
| Sombra | a gift to the Governor | 3 |

**The end.** The game ends on turn 96 (`--turns`). The closing page names the first five houses of each ledger, the laurels the person's house holds (first in a ledger, with more than zero), and its deeds. There is no single winner: a house is named by its laurels.

**The fall.** Two ways: the house goes bankrupt, or its head dies with no son to inherit and it passes to another family (`held_by` in `c1600/systems/people.py`). A steward keeping the house for a son under age is not a fall.

**The save.** After every turn the city is written with the engine's own save (`runs/saves/seat_<house>.world`) and the desk's ledgers beside it (`.desk.json`). Starting the game continues it; `--new` starts over and keeps the last game as `.old`. A save is tied to the code that wrote it: after a change to the simulation's code the old game cannot be continued and a new one starts.

**Known gaps.** The palenque's laurel is not built (no palenque in the simulation yet). The year on screen is still the 1600 scenario's, not 1586. Sombra is shown for every house on the closing page though it is secret during play. Rule-driven houses almost never smuggle, spy or denounce, so a person leads Sombra with very little. The neighbours' model memory is not in the save.

## 15. The living town, first cut (2026-12-03)

Built in `tools/seat_town.py`, on by default in `tools/seat_play.py` (`--quiet-town` turns it off). No file of the simulation is changed: every act goes through `agent_actions.apply`, the same verbs and gates as any house.

- **Characters.** Each head has two traits (codicioso, piadoso, orgulloso, prudente, astuto, generoso, envidioso, leal) and one want (an office, a good match, wealth, the Governor's favour, a rival's fall, peace), drawn from the seed, the house and the head's name. A new head after a death is a new person. Shown on the desk beside each house and each letter.
- **Initiative.** Each turn, with chance 0.45, one rule-played house acts toward the person: offers its goods, asks to buy, asks for a loan, proposes a guild or a match, sends a gift, or writes. Every letter of words from the person gets words back, by the head's first trait; every gift gets its thanks.
- **Shadow.** Greedy houses land contraband, sly ones look into a rival's books, envious ones denounce a house with hidden goods (the person's included), and a house that wants favour gives to the Governor. The pious and the prudent do none of it.
- **Passing turns.** The desk can leave the orders as they are for 2, 4 or 8 turns; it stops when somebody writes or the game ends. This is not yet the steward of section 5 (a mind following the person's plan).

**From a 42-turn scripted run** (seed 1700, the person holding): 19 letters of words, 2 marriage offers and 1 guild offer to the person, 2 gifts received, 1 spy on the person's books; in the city 11 landings, 7 spies, 13 gifts and 19 denunciations (the rate was then cut from 0.10 to 0.04). Sombra was led by a rule-played house with 25 points.

**Known gaps.** Traits do not yet change how a house answers an offer (the engine's rules answer). The letters are fixed sentences, a few per kind. What a house has already written is not kept in the save. The want is shown but drives only gifts to the Governor and marriage offers.

## 16. First review by the crew (2026-12-04)

Tomas (QA) returned RED and Sofia (security) AMBER on the branch as first pushed; their notes are `docs/archive/reviews/2026-12/2026-12-04_c16-qa_human-seat.md` and `docs/archive/reviews/2026-12/2026-12-04_c16-security_human-seat.md`. Fixed the same day, and checked by a 30-turn run against a live host:

- The desk's state failed whenever a letter was waiting (a name used before it was set). Fixed; the page now says so when the desk does not answer.
- A turn could pass without the desk: an unsealed step, the old `/turn` route, another site's page. Now a turn passes only after the desk is sealed; the host answers only this machine and its own page; `/turn`, `/end_run`, `/directives` and `/api/player/*` are refused while a seat is held; a second seal of one turn is refused.
- A continued game: the order table is no longer wiped after the load; the seed and the end turn come from the save; what the town has written and each head's want are saved; opening the saved turn no longer moves the shipment counter.
- A merchant house (no workshop or land) cannot be held yet: the host says so and lists the houses that can.
- Honra counts a conviction as well as a landing caught. A gift is an order and is no longer offered among the letters. The town answers only letters and gifts the books show as sent.
- `runs/saves/` and `_crew_scratch/` are git-ignored.

**Not fixed, for others or for a ruling:** `agent_actions.partners` fails for a house with no buildings, (in the simulation's own code). The options projection's move of the shipment counter is put back since the port to `c1600` (the counter is `sim.shipment_ids`, 2026-12-06). The speech guard is skipped for a model's malformed answer (Sofia's baseline). Acknowledged item K11 says no tool writes or loads a save; the desk now does both, and only Daniel changes that list. The desk has still not been traced in a browser by anyone but Daniel (Tomas hands that to Walter), and the ledger deeds have not been recounted from the turn log (to Bruno).

## 17. Daniel's answers to Danilo's questions (2026-12-04)

From `docs/archive/reviews/2026-12/2026-12-04_c16-definitions_human-seat.md`, asks 1-5:

| # | Question | Daniel's answer |
|---|---|---|
| 1 | Is "1610" (decision 4) a date or a turn? | Turn 97 of a 1586 start: the opening of Act II. On today's 1600 scenario the tribunal is not placed by this ruling |
| 2 | Do the seat's scores and its order preview keep the words "ledger" and "mayordomo"? | The order preview is the **escribano** ("Tu escribano dice"). "Mayordomo" and "steward" stay for the guardian of an heir under age and for the mind that holds a house in its player's absence |
| 3 | Do model-played houses keep "make your own house as rich as you can" as their only goal? | No: each gets a want, like the town's heads |
| 4 | Sombra hidden during play? | Yes, hidden until the closing page |
| 5 | Does a caught landing cost Honra for every house, not only the person's? | Yes, the same rule for every house (as built) |

The register lines Danilo proposed (G1-G6, the amendments to S1, S4, A3 and E6, and the open questions O30-O37) are in his note. `docs/project/DECISIONS.md` is on the branch `crew`; they go there with these answers, by Laura's hand-off, when that branch is next worked on.

## 18. Tomas's re-check, and the answers built (2026-12-04)

Tomas's re-check (`docs/archive/reviews/2026-12/2026-12-04_c16-qa_human-seat-recheck.md`) returned AMBER: every claimed fix held, and a game stopped and continued at turn 12 gave 24 turn logs byte-identical to one never stopped. Then, the same day:

- **A sealed turn that has not run** (a reload between the seal and the step, a failed step) no longer strands the desk: the seal button reads "La vuelta está sellada: pasarla" and runs the turn, and "Pasar vueltas" does the same.
- **A test drives the host**: `tests/view/test_seat.py` starts it in a process of its own and checks the first review's findings (the state with a letter waiting, no turn before the seal, other sites and hosts refused, the old `/turn` route refused, a body over 64 KB refused, one seal per turn, a letter answered and a gift thanked, Sombra hidden in play and shown at the close, nothing after the end, a continued game equal to the saved one). It fails if the Sombra fix is undone.
- **Answers 2-4 of section 17 are built**: the order preview is "Tu escribano dice"; Sombra shows during play only the house's own figure; the two houses a local model plays get their head's traits and want on their "Who:" line (`seat_desk.give_wants`).

**For the brain's owner:** the GOAL line in `c1600/brain/cerebro_cartagena.py` (search `GOAL`) tells every model-played house that its own wealth is what counts. Answer 3 says each should weigh a want beside it. The seat adds the want only for the houses it starts, from outside the brain; the city-wide change belongs in the brain.

**Still open:** K11 (the desk writes and loads a save) is settled: ruling C12 allows it (2026-12-05); the register lines of section 17 wait for Laura on the `crew` branch; Walter has not traced the desk in a browser; Bruno has not recounted the ledgers beyond Tomas's recount of caught and convicted.

## 19. Wants and ledgers for every house (2026-12-08, branch `cabildo-work`)

Section 18 left this "for the brain's owner": the GOAL line told every model-played house that its worth alone counted, and the want and the four ledgers lived only in the seat's tools. The live run of 2026-12-08 showed the cost: seven model houses were offered a seat in the Cabildo for 40 turns and none stood or voted, because nothing they were judged by could be gained there (`POLITICS_DESIGN.md` §12-13).

- **The head's character is the game's** (`c1600/systems/character.py`; the words and the dice are those of `tools/seat_town.py`, moved). The engine draws two traits and a want for every head once, and again for an heir (`agent_actions.characters_step`); it is in `turn_log["people"]["households"][house]["character"]`. The seat's town reads that entry, so the desk and the game show the same man.
- **The ledgers are the game's** (`c1600/systems/laurels.py`, moved from `tools/seat_ledgers.py`, which now only passes the names on). The engine counts the deeds each turn: `turn_log["laurels"]` holds Mando, Honra and Sombra for every live house. Caudal is still reckoned by the reader from the turn log.
- **Three deeds added, as proposals like the rest of the table:** an election won (Mando 4), a vote given in an election (Honra 1, once an election however often the vote moved), a vote given on a motion that closed (Honra 1; the mover's own aye does not count).
- **The brain** (answer 3 of section 17, city-wide): a model-played house's "Who:" line carries its head's traits and want and the ledger that counts it; a "Remembered:" line shows its Mando and Honra with rank and the leader, and its own Sombra only (answer 4); the GOAL rule names the four ledgers and what earns each, in place of "make your own house as rich as you can". `seat_desk.give_wants` adds nothing where the brain has already said it.
- **Rule houses act on the want in one place so far:** a head who wants an office stands for the Cabildo before the richest do, and a head who wants a rival's fall does not vote for him (`POLITICS_DESIGN.md` §13).

**Since, the same day:** Honra weighs in the Cabildo's votes and ayes, and the council can send the city's petition to the Governor (`POLITICS_DESIGN.md` §14).

**Not done.** The Governor has no want. A want does not yet move a rule house's prices, loans, marriages or answers to offers (the town's initiative in section 15 still acts only toward a person's seat). The points are untuned. Rulings G1-G6 are still not in `DECISIONS.md`.
