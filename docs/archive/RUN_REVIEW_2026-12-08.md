# Cartagena 1600 — the two live runs of 2026-12-08, and where the MVP stands

**Status:** written 2026-12-08 from `main` at `b47e923` · **For:** Daniel, and any session picking the work up · **Kind:** a review and a status page; nothing in it is a ruling

This page reviews two live runs by cause (what the agents did, what the economy does anyway, what is plumbing), sets them beside rule-only runs of the same seed, and says where the project stands against the MVP's nine boxes and the larger goals. The run folders are on Daniel's laptop under `logs/runs/` and are not in git; the figures here were read from them.

---

## 1. The short version

1. **The machine works.** A 100-turn game with seven model houses and a model Governor ran start to finish, unattended, in 80 minutes: 701 calls, none failed, no cast turn missed, 1,565 orders carried out and 58 refused, 6.30 USD.
2. **The MVP's gate of 2026-12-21 is met on one seed**, thirteen days early: model houses finished 100 turns, the cost is measured, the Cabildo elects. What is missing for that gate is the ceiling Daniel sets.
3. **The game it plays is not yet a good show.** Three markets ended pinned to the price bounds in `config.py`: bread at its ceiling, clothing and sawn timber at their floors. One house holds 49,206 pesos, more than the other six of the cast together, by owning the only bakery. The wall stands at 2 of 24 stretches after 100 turns.
4. **The cast as a whole did worse than the rules it replaced.** Without the baker, six model houses ended with 23,105 pesos against 46,376 for the same six run by rules on the same seed.
5. **A fifth of the model's cost buys nothing.** 115 of 498 decisions were prompted by "an election is coming and you have not voted", 73 of them for no other reason.

The work this points to is in section 6. None of it is built.

---

## 2. The runs

| | Morning | Evening | Full |
|---|---|---|---|
| Folder (`logs/runs/`) | `20261208_095054_s1700_1586` | `20261208_173435_s1700_1586` | `20261208_194433_s1700_1586` |
| Code | `main` at `b3c6d25` | `main` at `b47e923` | `main` at `b47e923` |
| Turns | 40 | 40 | 100 (years 1586 to 1610) |
| Calls, failed | 146, 0 | 345, 0 | 701, 0 |
| Cast turns missed | 6 | 0 | 0 |
| Decisions | 76 | 222 | 498 |
| Second calls to mend an answer | not counted | 91 | 128 |
| Orders carried out, refused | 214, 21 | 704, 40 | 1,565, 58 |
| Cost, USD | 1.03 | 2.92 | 6.30 |

All three: seed 1700, start 1586, scenario `cartagena_1600`, seven houses and the Governor on xAI `grok-4.20-0309-non-reasoning`, 25 seconds a turn. Between morning and evening `main` gained the memory steps M0 and M1, the building names (A23) and the Cabildo work (wants, the four ledgers, STAND, VOTE, TASA).

**Two controls.** The same seed was run with rule houses only, no model, for 40 and for 100 turns (free; `SimEngine(seed=1700, scenario="cartagena_1600")` with `START_1586_THIRDS`). They are the "rule" columns below. A model's answers are not the same twice: the evening run and the first 40 turns of the full run are the same code and seed and differ (cloth at turn 40: 13.0 and 7.8). One run of a seed is one story, not a measurement.

---

## 3. The full run (100 turns)

### 3.1 The city, model cast against rule houses

| At turn 100 | Rule | Live |
|---|---|---|
| Population | 17,477 | 13,057 |
| Contentment | 0.73 | 0.53 |
| Treasury, pesos | 1,817 | 133 |
| Bread | 11.3 | 49.0 |
| Clothing | 23.1 | 15.5 |
| Cloth | 8.5 | 7.8 |
| Sawn timber | 3.9 | 2.3 |
| Houses bankrupt, of 46 | 0 | 1 |
| Other 39 houses' cash | 62,069 | 58,027 |

### 3.2 The seven houses

| House | Start | Rule, turn 100 | Live, turn 100 |
|---|---|---|---|
| Panadería La Hogaza | 763 | 8,411 | 49,206 |
| Casa Aguirre | 1,067 | 13,166 | 9,538 |
| Compañía de Algodón | 1,366 | 19,742 | 7,024 |
| Taller Moreau | 1,374 | 5,880 | 6,447 |
| Cañaveral de Ríos | 3,321 | 1,835 | 325 |
| Obraje de Getsemaní | 1,329 | 5,697 | −70 |
| Aserradero del Río | 1,103 | 58 | −158, bankrupt at turn 58 |
| **All seven** | 10,323 | 54,787 | 72,311 |
| **Without the baker** | 9,560 | 46,376 | 23,105 |

### 3.3 What happened, by cause

**The baker (agent decision, on an economy with no brake).**
- Panadería La Hogaza is the only real baker: its memory shows no rival for 100 turns. It raised bread 26 times, from 12 to 49, and stopped only because 49.0 is the ceiling in `config.py` (3.5 times the base price of 14).
- It kept selling: 7 to 49 loaves a turn at 49, with flour at 3.7.
- No rule house opened a bakery, and nobody moved a price ruling on bread in the Cabildo. The one ruling the baker itself moved was on flour, its own input.
- The town paid: bread at 49 against 11 under rules. Population is 4,400 lower and contentment fell from 0.73 at turn 80 to 0.53 at turn 100. The link from bread to those two figures is likely but was not traced.

**The clothiers (agent decisions, then the floor).**
- The clothiers' asking prices fell from the 30s to 12.0 and stayed. 12.0 is the floor (0.30 of the base price of 40). At turn 90 Casa Aguirre, Compañía de Algodón and the Obraje all ask it.
- At the floor a price cut is impossible, but the houses' lessons still say "when stock passes two turns of sales, cut the price". Compañía de Algodón ended with 109 garments unsold and 50 hands still at work.
- Three guilds were formed by letter: clothing (standing from turn 10 into the 50s), sugar cane (turns 10 to 20) and cloth (about turn 30). All were gone by turn 60. With them went the prices: cloth from 25 at turn 20 to 4.3 at turn 60.
- Under rules the same houses hold clothing near 22 and end with twice the cash.

**The Obraje (agent decisions).**
- Its works were sound by turn 20 here, earlier than under rules. It never ran them: 3 to 12 hands, 2 to 5 garments a turn.
- Its money went elsewhere: 570 pesos in gifts to the Governor, eleven candidacies, five loans of 275. It ordered cloth it could not pay for ten times in a row.
- It ended at −70 with no hands. Its ledger of office (Mando) is the cast's highest at 112. It chose standing over trade and the trade could not carry it.

**The sawmill (economy first, agent second).**
- Sawn timber has almost no buyer: under rules the sawmill also ends near nothing (58 pesos).
- The agent made it worse: 15 hands sawing 28 boards a turn into a market that took none, price cut to the floor of 1.8 by turn 20, 408 boards unsold by turn 50, three loans, bankrupt at turn 58.

**The sugar estate (economy first, agent second).**
- Cañaveral de Ríos loses money under rules too (3,321 to 1,835). Live it ended at 325; 1,470 of the difference went in gifts to the Governor.

**The Governor (agent decisions).**
- He cut the alcabala from 4% to 1% between turns 3 and 6 and never raised it again. The treasury ended at 133 against 1,817 under the rule Governor.
- He gave 264 spending orders (housing, sanitation, guards) and vetoed one Cabildo ruling (turn 94).
- He received 4,140 pesos in gifts (Casa Aguirre 2,040, Cañaveral 1,470, Obraje 570). Nothing in the record shows what a giver got for it.

**The wall (economy and plumbing).**
- First auction cried at turn 36. One stretch built by contract (turn 42), then nobody bid again and the Crown built by its own hand: one stretch abandoned after six turns without progress, one finished at turn 91.
- 2 of 24 in 100 turns. At that pace the wall is not part of a 100-turn game.

**Plumbing.**
- No failed call, no missed turn, median answer 3.2 seconds, 18% of input tokens cached.
- 128 of 498 first answers held an order the gates would refuse or warn about and were asked again (0.76 USD). The journal does not keep what the second request said, so the orders at fault cannot be listed.
- Every hire and works order named its building by its proper name; the gates answered in the same names.

### 3.4 Why the model was asked (498 decisions)

| Reason given to the house | Times | The only reason |
|---|---|---|
| Candidates have declared, you have not voted | 115 | 73 |
| You have received a gift (the Governor) | 51 | 17 |
| Your cheapest rival moved its price | 47 | 25 |
| The treasury fell (the Governor) | 31 | — |
| Sales fell | 26 | — |
| Your last order was refused | 22 | 8 |

A decision costs 0.0126 USD on average, so the 90 decisions prompted by an election or a gift alone cost about 1.1 USD of the 6.30.

---

## 4. The evening run (40 turns)

The same code and seed, stopped at turn 40. Its story differs from the full run's first 40 turns, which is the point of reading both.

| At turn 40 | Rule | Live |
|---|---|---|
| Cast's cash, seven houses | 17,315 | 23,755 |
| Population | 9,144 | 8,745 |
| Treasury | 599 | 300 |
| Cloth | 8.5 | 13.0 |
| Bread | 9.7 | 25.9 |
| Sawn timber | 4.2 | 1.8 |

**What the economy did on its own (the same with and without the model).**
- Contentment fell from 0.51 to 0.34 at turn 6 and recovered to 0.73.
- The Obraje's works stayed razed until about turn 32: stone for rebuilding is shared among all open works and the city has almost none.
- No house went bankrupt. No wall auction was cried.

**What the agents did.**
- **The cloth guild held.** Taller Moreau and Compañía de Algodón set a floor of 13 at turn 5 and kept it for 35 turns; without it cloth sits near 8. Moreau ended with 8,631 against 2,132 under rules, Algodón with 6,567 against 3,856.
- **The clothiers paid for it.** Casa Aguirre bought cloth at 13 and ended with 3,270 against 4,854 under rules.
- **The clothing guild's floor trapped its members.** The floor stayed at 29 while the market fell to 22. Aguirre moved its price up and down 10% every two turns and piled up 166 garments.
- **The baker** raised bread from 12 to 34 and tripled its hands: the start of what the full run shows.
- **The sawmill** cut timber from 4.78 to 1.80 with 242 boards unsold and took three loans.
- **Gifts:** 1,790 pesos to the Governor from five houses; the one petition from a giver was denied.

**Cost.** Decisions tripled against the morning (76 to 222) and the cost with them. 92 wakes were the election reminder, 59 of them alone. 91 of 222 first answers were asked again.

---

## 5. How the cast behaved

Scored by `python tools/agent_eval.py --score-run <run folder>`; each figure is the worst house's.

| Measure | Morning | Evening | Full | Target |
|---|---|---|---|---|
| Longest run of one order refused | 6 | 3 | 10 | 2 or less |
| Orders with no hands at work | 21 | 61 | 46 | 2 or less |
| Longest run of price cuts with takings not rising | 3 | 8 | 5 | 3 or less |
| Hire undone by dismiss within two turns | 1 | 2 | 5 | 0 |
| Plans written per ten decisions | 10.0 | 7.2 | 6.1 | 2.0 or less |

- **Plans are kept longer** since M1: 284 kept and 214 new in the full run. Still three times the target.
- **The refused run of 10** is the Obraje ordering cloth with no cash. The gate tells it so each time; the memory does not stop it asking.
- **"Orders with no hands at work" is not a fair measure as built.** It counts votes, candidacies and gifts, and its worst house in both runs is the Obraje, which had no works to run. It needs to count orders of trade only before it is used as a target.
- **Every figure but plans is worse in the full run than in the morning's.** More turns give more chances; the measures are worst-case counts, not rates. A rate per hundred decisions would compare runs of different lengths.

---

## 6. What this points to

In order of what it would buy. These are proposals. Each is at the level of the memory or of a game institution, not a line added to the briefing for one symptom.

1. **Bread needs a brake that is part of the game.** Fixing the price of bread was the Cabildo's first business in a Spanish town. Rule houses on the Cabildo should move a price ruling when a necessity passes some multiple of its usual price, and a rule house should open a bakery when the margin is that fat. The first belongs with the "rule houses acting on their wants" work now in another session.
2. **Votes and gifts should not each cost a model call.** Let a vote ride with the house's next decision, or stand until changed; tell the Governor of gifts when he next decides. Saving: about a fifth of the cost.
3. **A house at the price floor needs to know it is there.** The memory's lessons say "cut" where no cut exists. This is the blockers step (M2) of `AGENT_MEMORY_DESIGN.md`: a blocker "at the floor, 109 unsold" should turn the choice to fewer hands.
4. **A guild's floor needs a rule for following the market**, or its fines must stop once the floor is above what anyone pays. The evening run's clothing guild fined its members for selling at the only price that sold.
5. **Stone.** The same shortage holds up a house's rebuilding for 30 turns and stops the wall. One cause, two symptoms; `CONSTRUCTION_ECONOMY_REVIEW.md` is the place.
6. **The Governor's tax.** One early cut to 1% decided the treasury for 95 turns. His memory should show the alcabala's yield beside what he spends, as the houses see takings beside costs.
7. **Sawn timber and sugar cane have too few buyers** under rules as well. A question of the economy, not of the agents.
8. **Record what the second request said** in the journal, and count mended answers by the order at fault.
9. **Mend the two measures** of section 5 (trade orders only; a rate as well as a worst case).

---

## 7. Where the MVP stands

The plan of record is Daniel's "MVP definition and work lock" (2026-12-05), kept outside the repository. The MVP is a private, stream-ready demo: one command runs 100 turns of 1586 Cartagena with two model houses, the Governor and the Cabildo, on the isometric map with Spanish speech and music, at a cost Daniel caps.

| # | Box | State on 2026-12-08 |
|---|---|---|
| 1 | One command starts a 100-turn run that finishes without a crash on 3 seeds | **Part.** Rule runs pass on three seeds by test. One live 100-turn run finished today (seed 1700), started by one command (`tools/full_run.ps1`, in this pull request). Two more seeds live are not run |
| 2 | Tests green on `main`, golden run included; unexplained money under 1.0 a turn | **Holds** for the tests: the check passed on `b47e923`. The money figure was not measured again today |
| 3 | Two houses driven by the model; every order through the gates | **Holds, and more.** Seven houses and the Governor, typed orders, 1,565 carried out and 58 refused at the gates |
| 4 | The Governor spends; the Cabildo elects; a guild's floor holds | **Seen live.** 264 spending orders; an election every four turns; the cloth guild's floor of 13 held 35 turns in the evening run. In the full run all three guilds were gone by turn 60 |
| 5 | A run stays under the cost ceiling Daniel sets | **Measured, not set.** 6.30 USD for 100 turns with eight seats; 0.41 to 1.14 USD a seat. The ceiling is Daniel's (O14) |
| 6 | The stream page | Not looked at today |
| 7 | A 3-minute capture passes QA | Open as far as this session knows |
| 8 | SJinn's streaming terms checked | Daniel's, by 2026-12-14 |
| 9 | `main` protected; the run guide written | `main` is protected (pull request and the `pytest` check required). The guide was not checked today |

**Dates.** Gate 2026-12-14; gate 12-21 (two model houses finish 100 turns, cost measured, Cabildo elects): **met today on one seed**, short of the ceiling being set. Feature freeze 12-24; release candidate 12-29.

**What the boxes do not ask, and the runs show.** A run can tick every box and still be a poor thing to watch: one baker with two thirds of the cast's money, three prices stuck on their bounds for half the game, a wall that does not rise. Items 1, 3 and 5 of section 6 are what stand between "it runs" and "it is worth streaming".

---

## 8. Against the larger goals

- **Agents that play and can be watched.** They play: letters, guilds, loans, candidacies, gifts, a veto, a bankruptcy, all unscripted and all through the gates. Whether they can be watched with pleasure depends on section 6.
- **A head judged by more than worth.** The four ledgers are counted and the heads act on them: the Obraje spent its trade on office; Casa Aguirre holds the highest Sombra (201) from gifts. What the ledgers do not yet do is pay anything back, so the houses that chased them lost.
- **A multiplayer world of model houses.** The cost of a seat is now known: about 0.8 USD per 100 turns on this model, before the saving in item 2.
- **The economy.** No drain of money and no wave of failures. The open faults are of shape, not of survival: necessities with one seller, goods with no buyer, bounds doing the work of markets.

---

## 9. For Daniel to decide

1. **The cost ceiling (O14).** Measured: 6.30 USD per 100 turns for eight seats. A ceiling of 10 USD for a cast of eight, or 3 USD for the MVP's two houses and the Governor, would both have held today.
2. **Which of section 6 comes before the feature freeze of 12-24.** Proposed: items 1, 2 and 3.
3. **Two more live seeds for box 1** (about 13 USD at today's rate, or about 10 after item 2).
4. **Still open from before:** the vocabulary rulings A24 (not built); "ceca" and "tasajería" as building names; pull requests 53 and 56 (another session's), 44 and 38 (stale).
