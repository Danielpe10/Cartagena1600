# Prologue, 1585: the city before the fire, the raid, and the way into Act I

**Status:** design, 2026-12-08; nothing built · **Owner:** Daniel · **Branch:** `prologue-1585`
**Reads with:** `GAME_CONCEPT.md` (the frame, the acts, the seat), `LORE_1586.md` (§3 the raid, §8 the timeline: the history this builds on), `REBUILDING_SYSTEM.md` and `c1600/systems/obras.py` (the burned city), `ART_ACT1_ASHES.md` (the ruins in the view), `POLITICS_DESIGN.md` (debts, favour, the Cabildo), `INTEL_AND_LIES.md` (rumours), `UNITS_AND_TIME.md` (the two clocks).

**Why this document.** `GAME_CONCEPT.md` §2 opens the game in 1586, after the raid, with every house poor and in debt. A new player lands in a ruined city they never saw standing, with debts they did not run up, and learns six institutions at once. This document puts a **prologue** in front of Act I: a few months of late 1585 in which a house learns the city while rumours of an English fleet grow, then the raid as one dramatic scene, then the title card and Act I as already designed.

---

## 1. Rulings (Daniel, 2026-12-08)

| # | Ruling |
|---|---|
| 1 | **The 1586 start is the state after the prologue.** A season opens in 1585 with the prologue. The 1586 start (`--start 1586`) stays, and is the same city the prologue leads to: the default for late joiners, tests and the stream |
| 2 | **The raid comes on the calendar**, not when a player is ready. News comes on its date; lessons do not hold it back |
| 3 | **Every house starts Act I burned and in debt.** The prologue does not make one house richer than another. Because the whole city starts poor, **the economy needs a way to restart** (§7) |

These replace the "Start" row of `GAME_CONCEPT.md` §2 (see the note there) and are entered in `DECISIONS.md` as N1-N3.

## 2. The shape

| Part | Calendar | Turns | What the player does |
|---|---|---|---|
| **Prologue** | 1 Oct 1585 - 19 Feb 1586 | P1-P10, half a month each | Runs a house in an intact city; the escribano gives one lesson a turn or two; rumours of the English grow |
| **The raid** | 19 Feb - 24 Apr 1586 | One scene between P10 and turn 1 | Watches the landing, the fire and the bargaining; makes one or two choices that go on the record, not into the books |
| **Act I, "Ashes"** | spring 1586 - 1610 | 1-96, a season each | As `GAME_CONCEPT.md` §4 and §10 |

A house is drawn at random from those the seat can hold (merchant houses with no workshop or land cannot be held yet: `GAME_CONCEPT.md` §16). Proposed: offer three to choose from, with each head's traits and want shown (`tools/seat_town.py` already makes them).

## 3. The two clocks in the prologue

`UNITS_AND_TIME.md` ruled that a turn shows **one week of market** and moves the calendar **one season**. The run-up to the raid (Santo Domingo falls in January; the sails come on 19 February) is shorter than one season, so the prologue cannot use the season clock.

**Proposal:** in the prologue a turn is still one week of market, and the calendar moves **half a month**. The slow layer (interest, ageing, births, town growth, office terms) runs at a sixth of its rate or is held. Everything slow that matters in the prologue is scripted news anyway.

- Ten turns, P1-P10. At about one lesson a turn that is enough, and short enough for one evening.
- The game shows the date, not the season: "15 de noviembre de 1585".
- Act I turn 1 is spring 1586, after Drake leaves (as `LORE_1586.md` §8 already takes it).

**Open (Q1):** hold the slow layer, or run it at a sixth? Holding it is simpler and nothing in five months of history needs it.

## 4. The calendar of news

Dates are Spanish (Gregorian), as in `LORE_1586.md`. The English accounts give the voyage in their own calendar, ten days behind. **New research for this document is marked**; the rest is from `LORE_1586.md`.

| Turn | Date | News in the city | Source and confidence |
|---|---|---|---|
| P1 | 1 Oct 1585 | Word that the King has named a new governor to replace the present one and take his *residencia* (the review of his term). In history: Pedro de Lodeña replacing Busto | Named 30 Aug 1585: CONFIRMED (`LORE_1586.md` §4). When the news reached the city: **game-placed** |
| P4 | 15 Nov | Rumour: an English fleet has landed at Bayona and Vigo, in Galicia, and plundered churches | **New.** The fleet left Plymouth 24 Sep (English date 14 Sep) and lay at Bayona and Vigo 11-21 Oct (English 1-11 Oct): LIKELY (Library of Congress). When the news reached the Indies: **game-placed** |
| P6 | 15 Dec | Rumour: the same fleet has burned Santiago in the Cape Verde islands. Where is it going? | **New.** At Santiago from 27 Nov (English 17 Nov, Library of Congress); Wikipedia gives 11-28 Nov, calendar not stated: LIKELY, the dates disagree. Arrival of the news: **game-placed** |
| P8 | 15 Jan 1586 | **"Llega aviso: Santo Domingo ha caído en manos inglesas."** The light boat from Santo Domingo's governor | The fall and the warning boat: CONFIRMED (`LORE_1586.md` §3). **To check:** `LORE_1586.md` gives the fall as 1 January. If that is the English date, the Spanish date is 11 January. The boat's arrival date is game-placed either way |
| P8-P9 | Jan-Feb | Busto musters about 450 arquebusiers, 100 pikemen, 54 horse and 100 archers; powder and lead are short; women, children, gold, silver and cloth are sent out of the city; the galley captains quarrel about where to put the galleys | CONFIRMED (`LORE_1586.md` §3) |
| P10 | 15 Feb | The eve. Fishermen report sails to the north | Game-placed |
| scene | 19 Feb - 24 Apr | The raid (§5) | CONFIRMED (`LORE_1586.md` §3) |

**Real names.** Ruling D9 (`MAP_1586.md`, approved 2026-12-04 in `ART_ACT1_ASHES.md` §8): real names in the title card and the history text, invented people in the mechanics (ruling S5). So the news, the chronicle and the raid scene name Drake, Busto, Lodeña and Antonelli. The Governor the player petitions, gifts and musters for is the game's invented stand-in (`c1600/systems/residencia.py`), and the news about Lodeña reaches the player as "the King has named his successor".

**Rumours are intel.** P4 and P6 arrive as unconfirmed reports, the kind `INTEL_AND_LIES.md` already carries, so houses (and agents) can disbelieve them. The aviso of P8 is certain. The market reacts from P4: powder, lead, arms and food stores rise; a house that bought early sells dear.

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
| L8 | The muster (from P8) | The Governor asks the houses for men and powder | `GIFT` and two new choices (§5a) |

**Gap: the Church.** Religion is a pillar, but no order reaches the Church today: no tithe, no *capellanía* (a chapel endowment), no *censo* (a Church loan). §7 K4 proposes the Church as the city's lender. If it is built, it becomes lesson L9: borrow from a convent.

### 5a. The raid's choices (ruling 3: on the record, not in the books)

Ruling 3 says no house comes out of the prologue richer. So the choices before and during the raid change **standing**, not cash or goods. The ledger points are proposals, to tune in play, like `GAME_CONCEPT.md` §14:

| When | Choice | What it costs | What it leaves |
|---|---|---|---|
| P8-P10 | Send men to the muster at La Caleta | Those hands do not work the last turns of the prologue | Honra; the Governor's favour; a chance one of the family is wounded or taken (Bravo de Montemayor was taken and ransomed) |
| P8-P10 | Give powder or lead | The stock, now dear | Favour; the Governor's debt to the house (a record, not money) |
| P9 | Send the family to Turbaco, or stay | Nothing in the books | Stay: Honra. Go: none, and no risk |
| scene | At the bargaining, the women of the house offer jewels | Nothing in the books (the raid takes what it takes) | Honra; a line in the chronicle |
| scene | Refuse to pay your share and say so | Nothing in the books (the share is set by rule) | A grievance with the Cabildo's houses; Sombra if hidden, Honra lost if known |

**Open (Q2):** may a house *choose* to give more than its share of the ransom, and so carry more debt into Act I for more Honra? It would break "no house starts richer" only in the player's own disfavour. Proposed: yes, capped.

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

**In the simulation**, the scene is one call between P10 and turn 1:

```
raid_1586(sim, choices)   # replaces the call at world creation when the prologue is played
```

It does what `obras.start_1586` does today and more:

| Step | Today (`start_1586`, at world creation only) | Needed |
|---|---|---|
| Buildings razed / damaged / sound | By thirds over the whole city, seeded; stone weighted (`START_1586_RAZE_WEIGHT`); the makers of building materials spared | **By house**, so that every house is hit (ruling 3). A house's own share of thirds; at least one building damaged |
| Player's buildings | Skipped (`is_player_owned`) | Hit like everyone's |
| Plunder | Nothing | Each house loses a share of its stock and cash, the same share for all (the plunder and the silver bars of the ransom) |
| Ransom debt | Nothing | Each house owes its share of the rest of the ransom to the Real Caja (§7 K1) |
| The record | `sim.burned_1586` for the map | Plus the choices of §5a as deeds |
| When | `SimEngine.__init__` | At the end of P10, **or** at world creation for `--start 1586`. **One function for both** (ruling 1): a 1586 start is the prologue's end with nobody's choices |

The 1586 start must stay byte-for-byte what it is today **with the new steps off**, so the golden runs do not move by accident. With them on, the golden file is updated in the same pull request, with the reason.

**The spared makers (ruling 3 tension).** Today the brick, lime, timber and tile makers are spared whole (`START_1586_SPARED_CHAINS`), so their houses start untouched. Proposed: their kilns and sawmills stand, because the city needs them, but they lose stock and cash to the plunder and owe their share like everyone. **Open (Q3).**

**The map before the fire.** There is no pre-raid layer. The 1585 city is the 1586 layer with every building standing, plus what the raid destroyed: the cathedral roofed, El Boquerón whole, two galleys at anchor (new art, `galera`, `MAP_1586.md`). The raid moves the view from that state to the burned one, so the ashes layer has to switch mid-run (`spectate.py` builds it once today).

## 7. Restarting the economy (ruling 3)

Everyone burned and in debt means nobody has money to buy from anybody. Already measured: on the `cartagena_1600` roster the 1586 start, **without** any ransom debt, bankrupted 2-6 houses in 146 turns (`c1600/server/play_server.py`, `scenario_for`). Adding the debt can only make that worse. The restart has to come from **money entering from outside the city and from credit**, through the institutions of the time, not a gift of cash to each house. That is also the project's rule for agent fixes: an institution, not a one-off.

| | Mechanism | History | In the code | What it does |
|---|---|---|---|---|
| **K1** | **The ransom is a debt to the Real Caja, with a grace period (*espera*).** Part of the silver came from the King's chest, each man signing to repay it. Repayments start after N turns, small per turn. The Cabildo can petition for a longer grace; the Governor is audited on what is collected | The King's chest: LIKELY (Castellanos, via Lane). The grace and its terms: **game rule** | Debts between houses exist (`PoliticsBook.lend`). A debt to an outside account does not. Repayments go to `CORONA` through the ledger | Sets the pressure without killing the first turns |
| **K2** | **The repaid ransom pays for the walls.** The Crown assigns the city's repayments to the fortifications, so the money comes back as wall contracts | **Game rule**, not history. It closes the loop the economy review asked for: "the sinks have to pay someone" | Wall contracts exist (`c1600/systems/muralla.py`, bids, a Crown purse) | Money leaves each house and returns to the houses that build |
| **K3** | **Works as demand.** Rebuilding pays timber, brick and wages to local sellers and households; Antonelli's walls (estimate 166,000 ducats) pay contractors from the Crown | CONFIRMED (Antonelli's estimate, `LORE_1586.md` §8) | Built: `REBUILD`, `REPAIR` (`WorksBook`), `BID` (`Muralla`). To tune: the size of the Crown's purse in Act I's first years | The first money in Act I goes to builders, and through their wages to the town |
| **K4** | **The Church lends.** Convents and the cathedral chapter lend by *censo* at the legal 7.14% a year, secured on the house's lots. A burned lot is still security | *Censos* as the colonial credit system: CONFIRMED in the literature; that Cartagena's convents lent after 1586: **to check** | Not built. `CREDIT_INTEREST_RATE` is 2% a turn, 8% a year | Credit when no house has cash to lend. A new institution and the first door into the Religion pillar (lesson L9) |
| **K5** | **The relief fleet buys.** The summer fleet of 13 July 1586 (Act I turn 2) brings Lodeña and Antonelli. Its crews and ships buy food and stores, paid from outside | The fleet: CONFIRMED. That it provisioned in Cartagena: LIKELY, **to check** | Not built: `fleet.py` has merchant fleets and pirates, no provisioning demand | A one-time injection that comes back each fleet season |
| **K6** | **The Cabildo sets prices** (*posturas*, ordinance of 8 Jul 1586) on food and building materials | CONFIRMED (`LORE_1586.md` §8) | The Cabildo and `TASA` exist | A brake, not a start: it keeps the spared makers from taking all the gain. Optional |

**Not proposed:** a flat grant of cash to every house. It is not period-true and gives no one a choice.

**Recommended package:** K1 + K3 (both mostly built; tune the numbers) first, then K4, then K5. K2 when K1 is in, if the measurements show money draining.

**How we know it works** (before any tuning is called done; Bruno (`c16-bridge`) checks the money):
- Seeds 1700 and 42, roster `cartagena_1600`, the raid with debt on, 40 turns.
- Bankrupt houses at turn 40 no more than the 1586 start without debt today.
- The town's spending back to its pre-raid level by turn 24 (six years).
- `rebuilt_share` at least 0.5 by turn 40.
- Money moves only through named flows (the existing test).

## 8. Many players

- A season opens in 1585 for everyone. All houses play the prologue together; the raid comes on its date for all (ruling 2).
- The lessons are per seat: each player's escribano follows that player's pace. Agents skip the lessons but hear the same news.
- A player who joins after the raid takes a house as "the nephew from Castile" (`GAME_CONCEPT.md` §3), into the 1586 city (ruling 1).
- The raid scene plays once, for the stream and for every seat.

## 9. Order of work

| Step | What | Size | Done when |
|---|---|---|---|
| **P1** | **The raid as one function.** `raid_1586(sim, choices)` built from `start_1586`: per-house thirds, player buildings hit, plunder, the ransom debt with its grace (K1). `--start 1586` calls it at creation | Medium | The 1586 start is unchanged with the new steps off; with them on, every house is burned and owes; the golden file is updated with the reason; Tomas (`c16-qa`) reviews |
| **P2** | **The restart measured and tuned.** Runs as in §7; tune K3; build K4 if the runs need it | Medium | The four measurements of §7 hold |
| **P3** | **The prologue clock and news.** A 1585 scenario start; turns of half a month; the news of §4 as dated events and intel; the market reacting to the rumours; the raid called at the end of P10 | Medium | A run from P1 reaches Act I turn 1 in the same state, seed for seed, as a 1586 start with the same choices |
| **P4** | **The lessons on the desk.** Goals L1-L8 for the seat; the escribano's text; the raid's choices (§5a) | Small-medium | A person who has not read the code plays P1-P10 and knows what each institution is for (a playtest, `GAME_CONCEPT.md` §11) |
| **P5** | **The scene in the view.** Cinematic mode in `static/spectate.html`; the intact 1585 city; ships, English soldiers and galleys (new art, through `studio/README.md`'s gates); the ashes layer switching mid-run; the title card | Large | The studio's reviewer, then Daniel |

P1 and P2 belong to the simulation line and come first: they are needed by every 1586 start, prologue or not. P5 belongs to the art line and can start as soon as P1 says what the view reads.

## 10. Open

| # | Question |
|---|---|
| Q1 | The slow layer in the prologue: held, or at a sixth (§3)? |
| Q2 | May a house choose to give more than its share of the ransom (§5a)? |
| Q3 | The spared makers: kilns stand but they lose stock and owe (§6)? |
| Q4 | Each house's share of the ransom: by its worth before the raid (the leading houses paid most), or equal? Proposed: by worth |
| Q5 | The grace period (K1): how many turns, and what each turn's repayment is |
| Q6 | The date of Santo Domingo's fall: is `LORE_1586.md`'s 1 January the English date (Spanish 11 January)? |
| Q7 | Era tags: the 1586 start has the same problem as `GAME_CONCEPT.md` §13 (era tags are 1600 / 1650 / 1780), one decade earlier |
| Q8 | The Church's verbs (tithe, *capellanía*, *censo*): built here as K4, or with `SOCIETY_FAITH_INQUISITION.md`'s Church step? |

## Sources (new in this document)

- Library of Congress, "The Caribbean Raid" and the Drake timeline: [loc.gov](https://www.loc.gov/collections/sir-francis-drake/articles-and-essays/drake-biography/the-caribbean-raid/), [timeline](https://www.loc.gov/collections/sir-francis-drake/articles-and-essays/timeline/)
- "Capture of Santiago (1585)", Wikipedia: [en.wikipedia.org](https://en.wikipedia.org/wiki/Capture_of_Santiago_(1585))
- "Francis Drake's descent on Vigo", Wikipedia: [en.wikipedia.org](https://en.wikipedia.org/wiki/Francis_Drake%27s_descent_on_Vigo)
- For exact dates, the primary narrative: Walter Bigges, *A Summarie and True Discourse of Sir Francis Drake's West Indian Voyage* (1589), in Hakluyt; Project Gutenberg 3334: [gutenberg.org](https://www.gutenberg.org/ebooks/3334). The Hakluyt Society edition by Mary Frear Keeler, *Sir Francis Drake's West Indian Voyage, 1585-86* (1981)
