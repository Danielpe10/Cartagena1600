# Prologue, 1585: the city before the fire, the raid, and the way into Act I

**Status:** design, 2026-12-08; steps P1 and P3 built since, off by default (`c1600/systems/rescate.py`, `c1600/systems/prologo.py`, `c1600/sim/prologue.py`; `SimEngine(prologue=True)`); no host opens with a prologue yet (ruling N1; P4, P5) · **Owner:** Daniel · **Branch:** `prologue-1585` (merged, deleted 2026-12-18)
**Reads with:** `GAME_CONCEPT.md` (the frame, the acts, the seat), `LORE_1586.md` (§3 the raid, §8 the timeline: the history this builds on), `REBUILDING_SYSTEM.md` and `c1600/systems/obras.py` (the burned city), `ART_ACT1_ASHES.md` (the ruins in the view), `POLITICS_DESIGN.md` (debts, favour, the Cabildo), `INTEL_AND_LIES.md` (rumours), `UNITS_AND_TIME.md` (the two clocks).

**Why this document.** `GAME_CONCEPT.md` §2 opens the game in 1586, after the raid, with every house poor and in debt. A new player lands in a ruined city they never saw standing, with debts they did not run up, and learns six institutions at once. This document puts a **prologue** in front of Act I: a few months of late 1585 in which a house learns the city while rumours of an English fleet grow, then the raid as one dramatic scene, then the title card and Act I as already designed.

---

## 1. Rulings (Daniel, 2026-12-08)

| # | Ruling |
|---|---|
| 1 | **The 1586 start is the state after the prologue.** A season opens in 1585 with the prologue. The 1586 start (`--start 1586`) stays, and is the same city the prologue leads to: the default for late joiners, tests and the stream |
| 2 | **The raid comes on the calendar**, not when a player is ready. News comes on its date; lessons do not hold it back |
| 3 | **Every house starts Act I burned and in debt.** The prologue does not make one house richer than another. Because the whole city starts poor, **the economy needs a way to restart** (§7) |
| 4 | **The raid is a reset.** Nothing the house builds, earns or stocks in the prologue survives it, and the prologue offers no choices that carry over. The starting point of Act I is the same for everyone, as in the games where the hero loses everything in the opening and starts again (the impounded car). What the player keeps is what they learned |
| 5 | **The makers of building materials keep their kilns and sawmills, and lose their stock** like everyone (was Q3) |
| 6 | **Every house owes an equal share of the ransom** (was Q4) |
| 7 | **The debt is lenient: houses must be able to survive and then thrive.** The grace period and the repayments are set so that no house fails because of the ransom, and the measurements in §7 include it (was Q5) |
| 8 | **Model-played houses remember the prologue**, as one line in their memory with no effect on the books (was Q2) |
| 9 | **The same purse for every house**, whatever its trade; how much is set by the measurements in step P2 (was Q3) |
| 10 | **The lenient terms of §7 K1 stand as proposed**: 8 turns' grace, payment only from surplus, the rest forgiven at turn 40 (was Q5) |
| 11 | **"Thrive" means**: by turn 40 at least three houses in four are worth more than at turn 1, and the median house at least 1.5 times its start. Starting targets, to revisit after P2 (was Q4) |
| 12 | **The slow clock stops in the prologue**: no interest, ageing, births, town growth or office terms until Act I (was Q1) |
| 13 | **Santo Domingo's fall is given by its Spanish date, 11 January 1586** (was Q6; §4) |
| 14 | **The Church's lending waits for the Church step** of `SOCIETY_FAITH_INQUISITION.md`; the restart must work without it (was Q8) |
| 15 | **1585-1599 counts as the 1600 era**: the city of 1585 has the goods and houses tagged 1600 (`c1600/sim/resources.py`, `ERAS`). A historian may later flag anything on the 1600 list that did not yet exist (was Q7) |
| 16 | **A house that trades by sea holds a larger purse**: the merchant houses' trade needs the cash for a cargo (was Q9, option 3) |
| 17 | **The mint keeps the ordinary purse** (was Q10) |
| 18 | **One Cabildo election in the prologue, on 1 January 1586 (P7)** (2026-12-13, was Q11) |
| 19 | **The city comes out of the fire poorer than it went in: a lower purse.** A merchant house that then has nothing to trade gets **a cargo on credit from Seville** (2026-12-13, was Q12, option 2) |
| 20 | **The rumours make real demand**: households lay in food that keeps and pay for it, rather than the price being pushed (2026-12-13, was Q13) |
| 21 | **The Seville cargo may be a gift in practice**: the houses repaid 0.5-14% of it in 40 turns over 12 seeds; the rest stays written off at turn 40 (2026-12-13) |
| 22 | **The Seville goods may be re-exported** by the house that holds them (2026-12-13) |

These replace the "Start" row of `GAME_CONCEPT.md` §2 (see the note there) and are entered in `DECISIONS.md` as N1-N22. Rulings 4-17 were given the same day, after the first draft; 18-22 after P3 was built.

## 2. The shape

| Part | Calendar | Turns | What the player does |
|---|---|---|---|
| **Prologue** | 1 Oct 1585 - 19 Feb 1586 | P1-P10, half a month each | Runs a house in an intact city; the escribano gives one lesson a turn or two; rumours of the English grow |
| **The raid** | 19 Feb - 24 Apr 1586 | One scene between P10 and turn 1 | Watches the landing, the fire and the bargaining, and loses everything the prologue built (ruling 4) |
| **Act I, "Ashes"** | spring 1586 - 1610 | 1-96, a season each | As `GAME_CONCEPT.md` §4 and §10 |

A house is drawn at random from those the seat can hold (merchant houses with no workshop or land cannot be held yet: `GAME_CONCEPT.md` §16). Proposed: offer three to choose from, with each head's traits and want shown (`tools/seat_town.py` already makes them).

## 3. The two clocks in the prologue

`UNITS_AND_TIME.md` ruled that a turn shows **one week of market** and moves the calendar **one season**. The run-up to the raid (Santo Domingo falls in January; the sails come on 19 February) is shorter than one season, so the prologue cannot use the season clock.

**Proposal:** in the prologue a turn is still one week of market, and the calendar moves **half a month**. The slow layer (interest, ageing, births, town growth, office terms) **stops** (ruling 12). Everything slow that matters in the prologue is scripted news anyway.

- Ten turns, P1-P10. At about one lesson a turn that is enough, and short enough for one evening.
- The game shows the date, not the season: "15 de noviembre de 1585".
- Act I turn 1 is spring 1586, after Drake leaves (as `LORE_1586.md` §8 already takes it).

## 4. The calendar of news

Dates are Spanish (Gregorian), as in `LORE_1586.md`. The English accounts give the voyage in their own calendar, ten days behind. **New research for this document is marked**; the rest is from `LORE_1586.md`.

| Turn | Date | News in the city | Source and confidence |
|---|---|---|---|
| P1 | 1 Oct 1585 | Word that the King has named a new governor to replace the present one and take his *residencia* (the review of his term). In history: Pedro de Lodeña replacing Busto | Named 30 Aug 1585: CONFIRMED (`LORE_1586.md` §4). When the news reached the city: **game-placed** |
| P4 | 15 Nov | Rumour: an English fleet has landed at Bayona and Vigo, in Galicia, and plundered churches | **New.** The fleet left Plymouth 24 Sep (English date 14 Sep) and lay at Bayona and Vigo 11-21 Oct (English 1-11 Oct): LIKELY (Library of Congress). When the news reached the Indies: **game-placed** |
| P6 | 15 Dec | Rumour: the same fleet has burned Santiago in the Cape Verde islands. Where is it going? | **New.** At Santiago from 27 Nov (English 17 Nov, Library of Congress); Wikipedia gives 11-28 Nov, calendar not stated: LIKELY, the dates disagree. Arrival of the news: **game-placed** |
| P8 | 15 Jan 1586 | Rumour: English sails seen off Hispaniola | Game-placed (Drake was at Santo Domingo from 11 January) |
| P9 | 1 Feb | **"Llega aviso: Santo Domingo ha caído en manos inglesas."** The light boat from Santo Domingo's governor | The fall and the warning boat: CONFIRMED (`LORE_1586.md` §3). The fall on 11 January (Spanish date; ruling 13): the English accounts give New Year's Day, and England kept the old calendar, ten days behind; no source found states the calendar outright: LIKELY. The boat's arrival date is game-placed |
| P9-P10 | Feb | Busto musters about 450 arquebusiers, 100 pikemen, 54 horse and 100 archers; powder and lead are short; women, children, gold, silver and cloth are sent out of the city; the galley captains quarrel about where to put the galleys | CONFIRMED (`LORE_1586.md` §3) |
| P10 | 15 Feb | The eve. Fishermen report sails to the north | Game-placed |
| scene | 19 Feb - 24 Apr | The raid (§5) | CONFIRMED (`LORE_1586.md` §3) |

**Real names.** Ruling D9 (`MAP_1586.md`, approved 2026-12-04 in `ART_ACT1_ASHES.md` §8): real names in the title card and the history text, invented people in the mechanics (ruling S5). So the news, the chronicle and the raid scene name Drake, Busto, Lodeña and Antonelli. The Governor the player petitions, gifts and musters for is the game's invented stand-in (`c1600/systems/residencia.py`), and the news about Lodeña reaches the player as "the King has named his successor".

**Rumours are intel.** P4 and P6 arrive as unconfirmed reports, the kind `INTEL_AND_LIES.md` already carries, so houses (and agents) can disbelieve them. P8 is a rumour too; the aviso of P9 is certain. The market reacts from P4: powder, lead, arms and food stores rise; a house that bought early sells dear.

## 5. The lessons

The escribano ("Tu escribano dice", `GAME_CONCEPT.md` §17) gives one goal at a time on the desk. **Every lesson uses an order that exists today** (`agent_actions.VERBS`). The tutorial adds goals and text, not mechanics. Lessons follow the player's pace; the news does not wait for them (ruling 2). A lesson not done by P10 simply stays undone.

| # | Institution | The goal | Verbs |
|---|---|---|---|
| L1 | The market | Set a price and see what sells; keep stock of an input | `PRICE`, `STOCK`, `DUMP` |
| L2 | The town | Hire hands; see who buys and with what wages | `HIRE`, `FIRE` |
| L3 | Trade between houses | Answer a letter offering a sale; make an offer | `OFFER`, `ACCEPT`, `REJECT`, `SAY` |
| L4 | The guild | Join a gremio, or propose a floor price | `JOIN`, `GREMIO` |
| L5 | The Cabildo | Vote on the *posturas* (the prices the council fixes) | `VOTE`, `AYE`, `NAY`, `STAND` |
| L6 | The Governor | Petition him, or win his favour. He is leaving: does that matter? | `PETITION`, `GIFT` |
| L7 | The fleet and the news | Read a rumour; decide what to believe; stock powder or food, or not | `STOCK`, intel |
| L8 | The muster (from P9) | Watch the city arm: the Governor's call for men and powder, women and silver sent to Turbaco, the quarrel over the galleys. Told as news, with nothing to choose (ruling 4) | none |

**Gap: the Church.** Religion is a pillar, but no order reaches the Church today: no tithe, no *capellanía* (a chapel endowment), no *censo* (a Church loan). §7 K4 proposes the Church as the city's lender; it waits for the Church step (ruling 14), and becomes lesson L9 (borrow from a convent) when that step is built.

### 5a. The reset (ruling 4)

The prologue is the house's good season, and the raid takes it away. Whatever the player built in ten turns (cash, stock, hands, a guild seat, the Governor's favour, ledger points) is gone at the title card, and Act I starts from the same point for every house. It is the old opening of many games: the hero has everything, loses it, and starts again knowing more.

| | Lost in the raid | Kept |
|---|---|---|
| The books | Cash, stock, buildings' state, hands, open orders, offers and loans | Nothing: Act I opens on the 1586 start |
| Standing | Favour, guild seats, offices, ledger points of the prologue | Nothing |
| The house | | Its name, its head and family, its trade; who the neighbours are |
| The player | | What the lessons taught: how the market, the guild, the Cabildo and the Governor work |

**The beat to build for.** Before the scene, the desk shows the house at its best: "Casa Aguirre, 1.240 pesos, 14 hands, alcalde's favour". After the title card, the same panel with the 1586 figures, the same for every house. The loss is the point; it is also why the ransom debt and the restart (§7) have to be kind (ruling 7).

**How it is built.** The simplest reset that is exact: at the end of P10 the world is created again as the 1586 start, from the same seed and roster, and each seat keeps its house. A prologue game and a `--start 1586` game are then the same city by construction (ruling 1), and nothing played in the prologue can leak into Act I.

**A player may skip the prologue** and start at 1586 directly: they lose nothing they would have kept.

**Model-played houses remember it** (ruling 8): one line in their memory, "lived through the fire", for the telenovela. It has no effect on the books.

## 6. The raid as a scene

**In the stream view** (`static/spectate.html`, a cinematic mode, then back to the normal view):

1. Night on the outer bay. Sails at Bocagrande.
2. Boats on the beach; a column keeping to the water's edge.
3. La Caleta: the casks, the galleys beached prow-in, one volley, the line breaking.
4. The galleys burning under El Boquerón; the convicts swimming ashore.
5. The market place taken at dawn. The governor and the bishop leave for Turbaco.
6. The bargaining: houses burn outward from the plaza, one night at a time; the cathedral's columns fall on the south side.
7. El Boquerón blown up. The sails leave on 24 April.
8. The title card already written in `LORE_1586.md`, and Act I.

**Tone.** The sources give about 9 Spanish and 28 English dead in the fight. What ruined the city was the fire, the plunder (63 guns, the bells, six ships), the ransom, and the several hundred enslaved people and convicts the fleet carried off. The scene is built on fire, flight and bargaining, not on a massacre. It is truer, and it is what Act I has to rebuild.

**In the simulation** the raid is two things: the 1586 start, made the same for every house, and the reset that puts a prologue game onto it.

**The 1586 start, the same for all.** `obras.start_1586` today, extended:

| Step | Today (`start_1586`, at world creation) | Needed |
|---|---|---|
| Buildings razed / damaged / sound | By thirds over the whole city, seeded; stone weighted (`START_1586_RAZE_WEIGHT`); some houses come through untouched | **By house**: each house's buildings in the same proportions, as near as its count allows, and every house hit (ruling 3) |
| Player's buildings | Skipped (`is_player_owned`) | Hit like everyone's |
| Makers of building materials | Spared whole (`START_1586_SPARED_CHAINS`) | Their kilns and sawmills stand; their stock is lost like everyone's (ruling 5) |
| Stock | Untouched | Lost: the plunder took it. Every house starts with none |
| Cash | Each house's own | **The same small purse for every house**, whatever its trade (ruling 9): what was carried to Turbaco and kept back from the ransom (`config`, the amount set in P2) |
| Ransom debt | Nothing | **An equal share for every house** (ruling 6), owed to the Real Caja on lenient terms (§7 K1, ruling 7) |
| The record | `sim.burned_1586` for the map | The same |

The houses still differ in their trade, their buildings and their family: the same start is the same purse, the same debt and the same damage, not the same house.

**The reset.** At the end of P10 the world is created again as this 1586 start, from the same seed and roster, and each seat keeps its house (§5a). There is no second code path: a prologue game and a `--start 1586` game reach the same city by construction (ruling 1).

The 1586 start must stay byte-for-byte what it is today **with the new steps off**, so the golden runs do not move by accident. With them on, the golden file is updated in the same pull request, with the reason.

**The map before the fire.** There is no pre-raid layer. The 1585 city is the 1586 layer with every building standing, plus what the raid destroyed: the cathedral roofed, El Boquerón whole, two galleys at anchor (new art, `galera`, `MAP_1586.md`). The raid moves the view from that state to the burned one, so the ashes layer has to switch mid-run (`spectate.py` builds it once today).

## 7. Restarting the economy (ruling 3)

Everyone burned and in debt means nobody has money to buy from anybody. Already measured: on the `cartagena_1600` roster the 1586 start, **without** any ransom debt, bankrupted 2-6 houses in 146 turns (`c1600/server/play_server.py`, `scenario_for`). Adding the debt, the lost stock and an equal purse can only make that worse, and ruling 7 asks for the opposite: **houses survive the ransom, then thrive.** The restart has to come from **money entering from outside the city and from credit**, through the institutions of the time, not a gift of cash to each house. That is also the project's rule for agent fixes: an institution, not a one-off.

| | Mechanism | History | In the code | What it does |
|---|---|---|---|---|
| **K1** | **The ransom is a debt to the Real Caja, with a grace period (*espera*).** Part of the silver came from the King's chest, each man signing to repay it. Lenient (ruling 7): nothing is paid for the first 8 turns (two years); after that **a house pays only from its surplus**, a capped share of its profit over its running costs, never from the cash it needs to work, and pays nothing in a turn it makes a loss. What is still owed at turn 40 (1596) is forgiven by royal order. The Cabildo can petition for a longer grace; the Governor is audited on what is collected. Terms ruled (ruling 10); the figures live in `config` | The King's chest: LIKELY (Castellanos, via Lane). The grace, the surplus rule and the forgiveness: **game rules** | Debts between houses exist (`PoliticsBook.lend`). A debt to an outside account does not. Repayments go to `CORONA` through the ledger | The debt weighs on the books and the briefing, and is a political question for the Cabildo, but it cannot bankrupt a house by itself |
| **K2** | **The repaid ransom pays for the walls.** The Crown assigns the city's repayments to the fortifications, so the money comes back as wall contracts | **Game rule**, not history. It closes the loop the economy review asked for: "the sinks have to pay someone" | Wall contracts exist (`c1600/systems/muralla.py`, bids, a Crown purse) | Money leaves each house and returns to the houses that build |
| **K3** | **Works as demand.** Rebuilding pays timber, brick and wages to local sellers and households; Antonelli's walls (estimate 166,000 ducats) pay contractors from the Crown | CONFIRMED (Antonelli's estimate, `LORE_1586.md` §8) | Built: `REBUILD`, `REPAIR` (`WorksBook`), `BID` (`Muralla`). To tune: the size of the Crown's purse in Act I's first years | The first money in Act I goes to builders, and through their wages to the town |
| **K4** | **The Church lends.** Convents and the cathedral chapter lend by *censo* at the legal 7.14% a year, secured on the house's lots. A burned lot is still security | *Censos* as the colonial credit system: CONFIRMED in the literature; that Cartagena's convents lent after 1586: **to check** | Not built; **waits for the Church step** (ruling 14). `CREDIT_INTEREST_RATE` is 2% a turn, 8% a year | Credit when no house has cash to lend. A new institution and the first door into the Religion pillar (lesson L9) |
| **K5** | **The relief fleet buys.** The summer fleet of 13 July 1586 (Act I turn 2) brings Lodeña and Antonelli. Its crews and ships buy food and stores, paid from outside | The fleet: CONFIRMED. That it provisioned in Cartagena: LIKELY, **to check** | Not built: `fleet.py` has merchant fleets and pirates, no provisioning demand | A one-time injection that comes back each fleet season |
| **K6** | **The Cabildo sets prices** (*posturas*, ordinance of 8 Jul 1586) on food and building materials | CONFIRMED (`LORE_1586.md` §8) | The Cabildo and `TASA` exist | A brake, not a start: it keeps the spared makers from taking all the gain. Optional |

**Not proposed:** grants of cash to houses after the start. The same purse at the start (§6) is the state the raid leaves, not a subsidy; after it, money comes in only through the institutions above.

**Recommended package:** K1 + K3 (both mostly built; tune the numbers) first, then K5. K2 when K1 is in, if the measurements show money draining. K4 comes with the Church step (ruling 14); the measurements must hold without it.

**How we know it works** (before any tuning is called done; Bruno (`c16-bridge`) checks the money):
- Seeds 1700 and 42, roster `cartagena_1600`, the raid with debt on, 40 turns.
- **Survive:** no house goes bankrupt by turn 40 because of a ransom payment (a payment never takes a house below its working cash), and bankrupt houses at turn 40 no more than the 1586 start without debt today.
- **Thrive:** by turn 40 at least three houses in four are worth more than at turn 1, and the median house at least half as much again (ruling 11).
- The town's spending back to its pre-raid level by turn 24 (six years).
- `rebuilt_share` at least 0.5 by turn 40.
- With no model and no player (the rule-driven city alone), the same holds: the restart does not depend on clever play.
- Money moves only through named flows (the existing test).

## 8. Many players

- A season opens in 1585 for everyone. All houses play the prologue together; the raid comes on its date for all (ruling 2).
- The lessons are per seat: each player's escribano follows that player's pace. Agents skip the lessons but hear the same news.
- A player who joins after the raid takes a house as "the nephew from Castile" (`GAME_CONCEPT.md` §3), into the 1586 city (ruling 1).
- The raid scene plays once, for the stream and for every seat.

## 9. Order of work

| Step | What | Size | Done when |
|---|---|---|---|
| **P1** | **The same start for all.** `start_1586` extended as in §6: damage by house, player buildings hit, makers keep their kilns, stock lost, the same purse, an equal ransom share on the lenient terms of K1 | Medium | The 1586 start is unchanged with the new steps off; with them on, every house is burned, holds the same purse and owes the same; the golden file is updated with the reason; Tomas (`c16-qa`) reviews |
| **P2** | **The restart measured and tuned.** Runs as in §7; tune K1 and K3; build K5 (and K2) if the runs need it | Medium | The measurements of §7 hold, "survive" and "thrive" included |
| **P3** | **The prologue clock and news.** A 1585 scenario start; turns of half a month; the news of §4 as dated events and intel; the market reacting to the rumours; the reset at the end of P10 (§5a) | Medium | A run from P1 reaches Act I turn 1 in the same state, seed for seed, as a 1586 start, whatever was played in the prologue |
| **P4** | **The lessons on the desk.** Goals L1-L8 for the seat; the escribano's text; the panel before and after the fire (§5a) | Small-medium | A person who has not read the code plays P1-P10 and knows what each institution is for (a playtest, `GAME_CONCEPT.md` §11) |
| **P5** | **The scene in the view.** Cinematic mode in `static/spectate.html`; the intact 1585 city; ships, English soldiers and galleys (new art, through `studio/README.md`'s gates); the ashes layer switching mid-run; the title card | Large | The studio's reviewer, then Daniel |

**P1, built 2026-12-08 (branch `ransom-1586`), off by default.** `config.START_1586_SAME_FOR_ALL` (read only with `START_1586_THIRDS`) turns on: the damage drawn by house (`obras._thirds_by_house`; a house of one building has it damaged, so razed buildings appear only in houses of two or more), every house's stock taken, the same purse (`START_1586_PURSE`: provisional 1,200 when P1 was built, 800 since ruling N19), a larger one for the merchant houses (`START_1586_SEA_PURSE`, provisional 2,400; ruling 16), an equal share of the ransom (`RANSOM_1586_SHARE`, provisional 300) owed to the Real Caja (the Governor's treasury) on the terms of ruling 10 (`c1600/systems/rescate.py`). A house never pays below its working cash: 4 turns of what a bad turn costs it, the more of its running costs and its worst fall in cash over the last 8 turns, which counts the inputs it buys. The turn log gets a `rescate` key only when it is on. Tests: `tests/core/test_rescate.py`. The briefing, the desk and the `--start 1586` flag do not show or switch it yet.

**Tomas's review (AMBER, `docs/archive/reviews/2026-12/2026-12-08_c16-qa_ransom-1586.md`)** found that the first cut's working cash counted wages and upkeep only. The mint, which loses 165-325 in a bad turn buying gold, paid between such turns and failed, and the first draft of this section wrongly said the ransom failed no house. Fixed as above, with tests for what his review found untested. His re-check (`docs/archive/reviews/2026-12/2026-12-08_c16-qa_ransom-1586-recheck.md`) confirmed the fix and found that no test caught the old working cash in `due()` itself; a test now does (it fails with the old rule put back), and the look-back window is tested on both sides.

**Measurements** (`cartagena_1600`, 40 turns, rule-driven city; two figures are seeds 1700 / 42):

| Start | Bankrupt at turn 40 | Houses that grew | Median worth, turn 40 / turn 1 | Rebuilt |
|---|---|---|---|---|
| Today's 1586 start | 0 / 0 | 22 / 26 of 46 | 0.95 / 1.13 | 0.98 / 1.00 |
| First cut: purse 600, working cash = running costs | 6 / 6 | 24 / 26 | 1.05 / 1.09 | 0.91 / 0.98 |
| First cut: purse 1,200 | 2 / 1 | 24 / 24 | 1.01 / 1.02 | 1.00 / 0.98 |
| **As built: purse 1,200, sea purse 2,400, working cash with the worst fall** | **0 / 0** | **27 / 28** | **1.10 / 1.12** | 1.00 / 0.98 |

- **Survive (ruling 7) holds as built, on `cartagena_1600`**, the roster the 1586 start plays (`scenario_for`): over 20 seeds (1700, 42, 1-18; Tomas's re-check, 27 seeds), no house is bankrupt at turn 40, with the ransom or without it. Either change alone does most of it (Tomas, same 27 seeds): the new working cash with one purse leaves 4 bankrupt with the ransom and 5 without; the sea purse with the old working cash, 0 and 0. On the `default` and `ciudad` rosters (`--scenario`) many houses fail with or without the ransom (10 seeds: 28 against 24, 38 against 35): the purse is too small for them, a question for P2 if a 1586 start is ever played on them. The houses repay 8,500-9,700 of the 13,800 owed; the rest is forgiven at turn 40. A slow test checks seeds 1700 and 42.
- **In the first cut the purse decided who survived:** at 600, five or six houses failed, among them merchant houses and the mint (seed 42: all five merchant houses and the mint; seed 1700: four merchant houses, the mint and the Obraje de Getsemaní). Their trade needs far more working cash than a farm's.
- **"Thrive" (ruling 11) is met by no start, today's included**: a little over half the houses grow and the median house about a tenth. That is the economy's demand, the work of P2, not the purse.

**P3, built 2026-12-13 (branch `prologue-p3`).** Daniel chose to build P3 before P2, which waits for the needs rework (E40) that sets the city's demand.
- **The prologue world:** `SimEngine(prologue=True)` is the city before the fire. No 1586 start is applied, so every building stands and every house keeps its own cash.
- **The news and the dates** (`c1600/systems/prologo.py`): ten turns from 1 October 1585 to 15 February 1586, the news of §4 on its date (rumours marked uncertain, the warning from Santo Domingo certain), and households wanting more food that keeps (`PROLOGUE_STORES`) on news turns (`PROLOGUE_HOARD`, ×1.3 to ×2.0; ruling 20), bought and paid to the sellers like any demand (`town.hoard`, read by `town.consumer_demand`). The turn log gets a `prologue` key (date, news, the turn's hoarding multipliers) only in a prologue. On seed 1700 the households ask for half again to twice as much, but little more is sold: the city's stores were short before the rumours (flour sold almost none in any turn), so the hoarding shows as want, not sales.
- **One Cabildo election** (ruling 18): a prologue world's Cabildo book has its first election on P7 (`PROLOGUE_ELECTION_TURN`; `prologo.start`), and its last (`Cabildo.holds`): the turn log's `next_election` names P7 until the vote and is empty after it, no house stands after P7, and `STAND` is refused. Act I is a new world on the ordinary calendar.
- **The eve is the end:** any prologue world, however it was made or loaded, refuses a turn past P10 (`prologo.check_turn`), and `Prologue.adopt` wraps a loaded prologue world so it can be finished. A `Prologue` keeps its engine arguments (`n_merchants`, ...) on the world, so a save carries them, and `finish()` refuses a 1586 world with a house the prologue did not have.
- **The slow clock is held** (ruling 12, `SimEngine.slow_clock_held`): ageing, deaths and births, the yearly marriages and proofs, loan interest, the city's growth, Holy Week and the fleet. Two terms still count, the Governor's residencia and the Cabildo's grants with a term; the reset wipes both, so neither reaches 1586.
- **The reset** (`c1600/sim/prologue.py`, `Prologue.finish`) builds a new world from the same seed and roster, as a 1586 start is built. A test checks it on seeds 1700 and 42: after a prologue in which every house was given 5,000 pesos, the turn logs after the reset are identical to a direct 1586 start's. A player may finish early (skip). The houses that lived through the fire are left on the new world for the brain (ruling 8).
- **The console:** `python tools/prologue_run.py` plays the prologue, the reset and a few turns of Act I with the rule-driven city. Tests: `tests/core/test_prologue.py`.
- **Not yet:** no host opens with a prologue: the game page, the seat and the stream view (P4, P5). The brain does not yet read `lived_through_fire`. Rumours are events in the turn log, not reports in the intel book. With the needs (N2; the town's demand since N6), the hoarding still raises what households buy: it multiplies the goods' demand after the needs have split it (checked on seed 1700, P9: about twice the stored foods). The record of what the needs asked (`needs.asked`) does not show it.

**The poorer start and the Seville cargo (rulings 19 and 20, built 2026-12-13 on `prologue-p3`).** The purse is now 800 (`START_1586_PURSE`; the sea purse stays 2,400). On seed 1700 the houses hold 58,747 in the prologue's last turn and 44,800 after the fire (76%). Lowering the purse alone brought failures back, nearly all in the two merchant houses with no buildings (El Contrabandista, La Casa Flamenca) and the mint: after the fire the burned city has little to spare for export, so a merchant has nothing to ship and bleeds its upkeep, whatever its purse. Each merchant house now gets `SEVILLA_1586_CARGO` (10 clothing, 10 cloth, 3 casks of wine, 15 flour) on credit. The goods arrive on turn 2 as an import consigned to it, are sold in Cartagena, and it owes Seville their cost there (589 pesos each, `rescate.sevilla_cost`). It repays on the ransom's lenient terms, after the ransom's payment of the turn, to the outside account `EXTERIOR`. What is still owed at turn 40 is written off (`sim.sevilla`, `turn_log["sevilla"]`).

Measured 2026-12-13 with `cartagena_1600`, ransom on, 40 turns, seeds 1700, 42 and 1-10; "grew" is over all seeds and the median is each seed's median house's worth at turn 40 against turn 1:

| Purse (sea purse) | Houses' cash after the fire (before it: 58,747) | Bankrupt (12 seeds) | Houses that grew | Median house |
|---|---|---|---|---|
| 1,200 (2,400), before | 61,200 (104%) | 0 | 59-67% | ×1.07-1.24 |
| 1,000 (2,000) | 51,000 (87%) | 2 | 54-70% | ×1.08-1.29 |
| 800 (2,400), no Seville cargo | 44,800 (76%) | 4 | 61-70% | ×1.07-1.37 |
| **800 (2,400) with the Seville cargo, as built** | **44,800 (76%)** | **0** | **63-72%** | **×1.15-1.48** |

The count of failures below 1,200 does not fall steadily with the purse (900 gave 4 to 14, 1,100 gave 9): which of a few weak houses tips over is chance. With the cargo none did. "Thrive" (ruling 11) is closer and still not met: about two houses in three grow, not three in four, and the median house reaches ×1.5 on no seed.

P1 and P2 belong to the simulation line and come first: they are needed by every 1586 start, prologue or not. P5 belongs to the art line and can start as soon as P1 says what the view reads.

## 10. Open

Daniel answered every question of the first draft on 2026-12-08 (rulings 4-15), and Q9 and Q10 from building P1 (rulings 16 and 17). From building P3, Q11-Q13, answered 2026-12-13 (rulings 18-20); and from its re-check, the two questions on the Seville cargo (rulings 21 and 22, §1):

| # | Question |
|---|---|
| Q11 | **Cabildo elections in the prologue.** The Cabildo elects every 4 turns from turn 5, so the prologue holds two elections, at P5 and P9, in five months. Ruling 12 stops office terms. Holding them needs a change in `cabildo.py` or `agent_actions.cabildo_step`, which another session is editing (December 2026). Proposed: one election, on 1 January (P7), when the cabildos of the Indies elected their alcaldes. To build with P4, whose Cabildo lesson needs a council |
| Q12 | **The houses hold more cash after the fire than before.** Seed 1700: 58,937 pesos in the prologue's last turn, 61,200 at the 1586 start (purses of 1,200, and 2,400 for the merchants). The plunder takes stock, not cash. The story wants a poorer city; the purse is provisional and is set in P2 |
| Q13 | **The rumours barely show in prices.** The rises (×1.05 to ×1.25) are smaller than the market's own swings: salted fish moved from 6.7 to 10.7 at P3 with no news. To tune in play (`PROLOGUE_PRICE_RISE`), or to make the hoarding a demand for the stores rather than a price shock |

## Sources (new in this document)

- Library of Congress, "The Caribbean Raid" and the Drake timeline: [loc.gov](https://www.loc.gov/collections/sir-francis-drake/articles-and-essays/drake-biography/the-caribbean-raid/), [timeline](https://www.loc.gov/collections/sir-francis-drake/articles-and-essays/timeline/)
- "Capture of Santiago (1585)", Wikipedia: [en.wikipedia.org](https://en.wikipedia.org/wiki/Capture_of_Santiago_(1585))
- "Francis Drake's descent on Vigo", Wikipedia: [en.wikipedia.org](https://en.wikipedia.org/wiki/Francis_Drake%27s_descent_on_Vigo)
- For exact dates, the primary narrative: Walter Bigges, *A Summarie and True Discourse of Sir Francis Drake's West Indian Voyage* (1589), in Hakluyt; Project Gutenberg 3334: [gutenberg.org](https://www.gutenberg.org/ebooks/3334). The Hakluyt Society edition by Mary Frear Keeler, *Sir Francis Drake's West Indian Voyage, 1585-86* (1981)
