# Cartagena 1600 — decisions register

**Status:** collected 2026-12-03 from the design documents; corrected the same day against Danilo's line-by-line check (`docs/reviews/2026-12-03_c16-definitions_decisions-register.md`); Daniel's rulings of 2026-12-03 added. Not yet read through by Daniel as a whole · **Owner:** Daniel decides; Danilo (`c16-definitions`) keeps this file in step · **Last updated:** 2026-12-03

One line per ruling, with its date and the place it was recorded. **The source document is the record; this file is the index.** If the two differ, the source wins and this file is wrong: say so. A new ruling is written in its design document first, then added here in the same change. A ruling Daniel gives in a session, before any design document holds it, names the session as its source; this file is then its record until a design document catches up. "Built" below is what the source document says, not a fresh check of the code, unless the cell names a review note.

**"Ruled, not yet built"** means Daniel has decided and the code does not do it yet. It is work to do, not a contradiction.

**About the ids.** The ids below (E, A, P, S, V, C, O) are this register's own. Other documents use the same letters for other things: phases P1-P5 in `POLITICS_DESIGN.md`, workplans S0-S6 and fixes F1-F6 in `SOCIETY_FAITH_INQUISITION.md`, pieces A1-A7 and B1-B10 in `AGENTS_AND_WORLD.md`, findings F1-F10 in `AGENT_ARCHITECTURE_REVIEW.md`. When you cite a line of this file elsewhere, write "ruling A4" or "`DECISIONS.md` A4". The ids are not renamed, because briefs and notes already cite them.

## Rulings

### The economy
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| E1 | 2026-12-01 | Content is tagged by era; a scenario picks an era | `ECON_REVIEW_FINDINGS_2026-12-01.md` session 3, decision 1 | Tags built (`resources.ERAS`, `GOOD_ERA_FROM`); era key wired in session 5 |
| E2 | 2026-12-01 | Open economy with named outside flows. "Every outside flow is named, and unexplained movement is 0"; this replaces "total money within 10%". How close to 0 is settled by E9 | same, decision 2 | `ledger.py`; test `test_money_only_moves_through_named_flows` |
| E3 | 2026-12-01 | Treasury surplus: left as is for now | same, decision 3 | Nothing to build |
| E4 | 2026-12-01 | What a turn is: undecided. "Keep the code time-agnostic: no new constant or comment may assume a week, month or year." The word is "new": older week-based comments were not ordered out | same, decision 4 | See "Still open" 1 |
| E5 | 2026-12-01 | Idle-gold levy: off. Proposal A (outside flows, sinks pay households) and Proposal B (era tags only, nothing removed) approved | same, session 4 | Built in session 4 |
| E6 | 2026-12-01 | Worth counts unsold stock at half of today's price (`AGENT_WORTH_STOCK_FACTOR` = 0.5) | `AGENT_SYSTEM_DESIGN.md` §16 | Built |
| E7 | 2026-12-02 | Demand option B: buyers judge each offer (`DEMAND_AT_OFFER_PRICE = True`); luxuries elastic | `AGENT_SYSTEM_DESIGN.md` §24 | Built |
| E8 | 2026-12-02 | The Crown's situado goes through the Governor's treasury (`SITUADO_VIA_TREASURY = True`) | `AGENT_SYSTEM_DESIGN.md` §26 | Built |
| E9 | 2026-12-03 | Unexplained money: the rule is under 1.0 piece of eight per turn, not exactly 0. The tests' `< 1.0` is right | Daniel, 2026-12-03, in session | Built: the tests of `flows.unexplained` assert `< 1.0` a turn, except one in `tests/test_sim.py` (the era test) that still allows up to 10. Two rounding sites still move a few hundredths (Bruno's note of 2026-12-03); they are inside the rule, and their causes are named there |
| E10 | 2026-12-03 | Wage work is one layer of the town. People on no house's payroll live on their own account (own work, household labour, day work); they are not "unemployed", and full employment is not an aim of the game. A legacy of the Governor game | Daniel, 2026-12-03, in session | Words built: comments, the agents' briefing and both pages say "on their own account" / "por cuenta propia". Not built: the workers' calm gauge and its warning text are still computed from that share; the farm surge rule (`FARM_LABOUR_SURPLUS_THRESHOLD`) still reacts to it |
| E11 | 2026-12-03 | One worker is one waged person. The market is the paid layer of the town, about a seventh of it | Daniel, 2026-12-03, in session; evidence in `UNITS_AND_TIME.md` | Stated; no code change needed |
| E12 | 2026-12-03 | A unit of grain is a fanega (81 to 90 pounds). The other staples are to be stated against it, with no price moved | Daniel, 2026-12-03, in session; evidence in `UNITS_AND_TIME.md` | Not built: the table of units per good |
| E13 | 2026-12-03 | Two clocks, declared: a turn shows one week of the market and moves the calendar one season. Flows (wages, yields, sales, spoilage, voyages, the situado, taxes) are a week's worth; the calendar (ages, offices, the residencia, interest, the town's growth) is a season's worth. This settles the turn-length question (E4 against P9) | Daniel, 2026-12-03, in session; evidence in `UNITS_AND_TIME.md` | Stated. Not built: the nine places where the clocks meet, listed in `UNITS_AND_TIME.md`; the Governor's chest is first |
| E14 | 2026-12-03 | Rebuilding is gameplay (option C): a decision for houses and for the player, not scenery | `REBUILDING_SYSTEM.md` header; `ART_ACT1_ASHES.md` §8.4 | Built for houses (PR #12); the player's part not built (R4) |
| E15 | 2026-12-03 | The 1586 start by thirds: one razed, one damaged, one standing, for the houses' own buildings and the background houses | `REBUILDING_SYSTEM.md` §3; `ART_ACT1_ASHES.md` §8.2 | Built behind `START_1586_THIRDS` (off); the background houses (view) not built |
| E16 | 2026-12-04 | The 1586 start spares only the producers of building materials (the farms and mills of the timber, brick, stone and tile chains); every other farm takes the thirds | Daniel, 2026-12-04, in session, answering the definitions note (Ask 1) | Built wider in 90cee1f (every farm spared); narrowing in progress on `construction-contracts` |
| E17 | 2026-12-03 | Construction goods option B: `piedra`, `cal`, `teja` (cantera, calera, tejar) | `CONSTRUCTION_ECONOMY_REVIEW.md` §8.1 | Built (PR #11) |
| E18 | 2026-12-03 | Builders under the contractor model: maestro de obras, concierto, remate, por administración, a gremio that gates who may contract, the alarife; the `jornada` market is dropped | `CONSTRUCTION_ECONOMY_REVIEW.md` §5a, §8.2 | Remate and por administración built for the wall on `construction-contracts`; maestro, concierto, gremio, alarife not built |
| E19 | 2026-12-03 | Every building takes materials and time (new, rebuilt, repaired) | `CONSTRUCTION_ECONOMY_REVIEW.md` §8.3 | Built for the houses' buildings; the Governor's housing is still built at once |
| E20 | 2026-12-04 | The royal depot spends 5% of the treasury a turn, one budget for all its goods | Daniel, 2026-12-04, in session; `docs/reviews/2026-12-04/README.md` on `art-ashes` | Built (PR #11) |
| E21 | 2026-12-04 | The depot's budget is shared by a rotating start: each turn a different house has first call | Daniel, 2026-12-04, in session, answering the PR #11 QA note (N1) | In progress on `construction-contracts` |
| E22 | 2026-12-04 | The 1586 start follows the history: stone houses can be razed (the governor's count: 248 houses burned or pulled down, two thirds stone and tile), most of the razed third in the stone core round the Plaza; on the map, no wall at turn 1, Antonelli's timber line from 1595, stone from 1609 (the simulation's own wall: E23) | Daniel, 2026-12-04, in session; evidence in `LORE_1586.md` §3 (branch `world-1586`) | In progress: the draw's weights on `construction-contracts`, the map on `world-1586`. Overturns the earlier brief (`ART_ACT1_ASHES.md` §2: thatch burned, stone mostly scorched; the wall trace staked at turn 1) |
| E23 | 2026-12-04 | The wall in the simulation is not tied to historical years: stretches rise when the treasury can pay and a bid wins (remate) or the Crown builds (por administración). The view draws what `turn_log["muralla"]` reports. The historical wall dates of E22 (none in 1586, timber 1595, stone 1609) belong to the map layer, as the picture shown when no simulation drives it | Daniel, 2026-12-04, in session: "we are not building the whole wall, the sim does" (corrects a first reading of E22 that gated the simulation's wall by year) | Built: the wall by auction on `construction-contracts`; the map layer's year stages on `world-1586` |
| E24 | 2026-12-04 | More stone at the 1586 start: the houses' own town buildings round the Plaza start mostly stone and tile, so about two thirds of the razed are stone (the governor's count); farms, huts and the spared producers keep their materials | Daniel, 2026-12-04, in session, answering the contracts QA note (finding 7) | In progress on `construction-contracts` |
| E25 | 2026-12-04 | A player's building keeps a working balance: its operating budget stays with it as a float; only cash above it goes to the player; losses draw the float down and profits refill it first; it fails only if the player stops funding it | Daniel, 2026-12-04, in session, answering the contracts QA note (finding 1) | In progress on `construction-contracts` |

### Agents
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| A1 | 2026-12-01 | Provider for the first live runs: xAI. Budget is a cap in USD per run; the run finishes on the offline writer when it is reached | `AGENT_SYSTEM_DESIGN.md` §12, decision 1 | Built; test `test_model_budget_stops_calls` |
| A2 | 2026-12-01 | "A small cast: one house against the rule-driven city" (`CEREBRO_CAST`) | same, decision 2 | Built. Later runs use a cast of three, two houses and the Governor (§17, §22, §23) |
| A3 | 2026-12-01, confirmed 2026-12-03 | Anything a verb allows is fair, including driving a rival under. Rule houses get the same options as agent houses: every verb an agent can use, the house rule can use too | same, decision 3; Daniel, 2026-12-03, in session | **Ruled, not yet built.** Danilo's check of 2026-12-03 found no rule path for GREMIO (to propose one), LEAVE, PETITION, SAY, SPY, GIFT, FORGIVE, SMUGGLE, DENOUNCE, BREAK, NOMINATE, or for offering a sale, a purchase, a loan or a report. The rule Governor never uses DENY, REVOKE, FINE or PARDON. Rule houses refuse every intel offer |
| A4 | 2026-12-01, confirmed 2026-12-03 | The human player passes the same gates: one path for everyone. The player's routes go through the gates | same, decision 4; Daniel, 2026-12-03, in session | **Ruled, not yet built.** Today every `/api/player/*` route and `POST /directives` in `play_server.py` writes directly; the file never calls `agent_actions` |
| A5 | 2026-12-01 | Speech and reasons in Spanish | same, decision 5 | Built |
| A6 | 2026-12-02 | The order of work in §4 of the review is approved. Taken as defaults "where the answer was 'yes to all'": up to 3 orders per decision; the brain stays standard-library only; briefing in English, speech in Spanish. The message bus was pulled ahead of step 3 | `AGENT_ARCHITECTURE_REVIEW.md` §7, §8 | Built |
| A7 | 2026-12-02 | A house's goal is its own wealth; rank is shown for reference only | `AGENT_SYSTEM_DESIGN.md` §25 | Built (prompt) |
| A8 | 2026-12-02 | The Governor is an agent, with the rule policy as his default hands | `AGENT_SYSTEM_DESIGN.md` §20, decision 3 | Built (§22) |
| A9 | 2026-12-02 | The Governor spends: `SPEND <line> <amount or auto>` replaces `CAP` | `AGENT_SYSTEM_DESIGN.md` §25, decisions after the second run, 2 | Built |
| A11 | 2026-12-02 | No ready-made verdict in a briefing: a house judges its own performance from its books | `AGENT_SYSTEM_DESIGN.md` §19 ("Daniel's call") | Built (§19, §21 "Findings stripped of advice") |
| A12 | 2026-12-02 | Unsold stock ignored by a house: left as is for one more run | `AGENT_SYSTEM_DESIGN.md` §25, decisions after the second run, 3 | Nothing to build |
| A13 | standing, since April 2026 | New features target the entrepreneur player and the agents, not the Governor | `CLAUDE.md`, "Project Summary" | Direction, not a build item |

Note on A10. This register first listed "A10: one order per decision, tried and rejected". The source (`AGENTS_AND_WORLD.md` §9, session 28) records it as a measured result, "One order per decision: rejected", with no decision by Daniel. It is not a ruling. The switch `CEREBRO_MAX_ORDERS` stays for measuring. Daniel may confirm it: see O17.

### Guilds, politics, families
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| P1 | 2026-12-02 | A gremio replaces "cheapest first" for its members: they share the market while the floor holds; undercutting inside it is a breach | `AGENT_SYSTEM_DESIGN.md` §20, decision 1 | Built (§21) |
| P2 | 2026-12-02 | Cabildo seats are elected, not bought; one vote per house. Votes are won through relations between houses, kept in a ledger per pair | same, decision 2; `POLITICS_DESIGN.md` §1, decision 6 | Built (phase P3) |
| P3 | 2026-12-02 | Nothing period-true is off the table: gifts to officials and contraband are in | `AGENT_SYSTEM_DESIGN.md` §20, decision 4 | Built: gifts in phase P2, contraband in phase P4 |
| P4 | 2026-12-02 | A house can lose its seat, have goods seized, or be fined | `POLITICS_DESIGN.md` §1, decision 1 | Built (phases P1-P5) |
| P5 | 2026-12-02 | The Governor's favourites really do get different treatment | same, decision 2 | Built (phase P2) |
| P6 | 2026-12-02 | Debt enforced as in the design; jail later | same, decision 3 | Jail not built |
| P7 | 2026-12-02 | The Governor hears a few cases a turn, the most likeable to him first | same, decision 4 | Built |
| P8 | 2026-12-02 | Gifts are seen only by giver and receiver | same, decision 5 | Built in the briefings. The turn log's `politics.gifts` lists every gift for anything that reads the log (Danilo's check, 2026-12-03) |
| P9 | 2026-12-02 | A year is 4 turns; heads of houses may die; marriage as proposed; every house is a family; widows and daughters as heads left for later | `AGENTS_AND_WORLD.md` §10 | Built (session 26) |
| P10 | 2026-12-02 | Order of work: phases P1 and P2 are built together | `POLITICS_DESIGN.md` §1, decision 7 | Built (§9) |

### Society, faith and the Holy Office
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| S1 | 2026-12-02 | The tribunal sits from turn 1, ten years before history; the game says so in its credits, not in play | `SOCIETY_FAITH_INQUISITION.md` §8, decision 1 | The credits line is written (`CREDITS.md`); the tribunal is not built (workplan S2) |
| S2 | 2026-12-02 | Relajación is a possible sentence, told only as one record line | same, decision 2 | Not built (workplan S2) |
| S3 | 2026-12-02 | B9, option A: enslaved people in the economy with agency (flight, palenque, manumission). People, never inventory: no buying or selling of persons between houses, no per-person price in any table | same, decision 6; `AGENTS_AND_WORLD.md` §7 B9 | Not built (workplan S5). No test guards "no price for persons". The source says fixes F2 and F3 are built; Danilo's check of 2026-12-03 found F2 half done and F3 done in the exported report only: the game page in `play_server.py` still draws the "Esclavos" gauge |
| S4 | 2026-12-02 | A house sets the upkeep of the people it holds, with flight and revolt as consequences | same, decision 6b | Not built (workplan S5) |
| S5 | 2026-12-02 | Real people get fictional stand-ins (Benkos Biohó, the governors) | same, decision 7 | F6 built for the governors; test `test_governors_are_fictional`. One letter signed "BENKOS" is left in `play_server.py` (code that nothing calls today). See O19 |

### Art and the stream
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| V1 | 2026-12-01 | Art is made as sheets on SJinn, through gates. Characters were to stay code-drawn "until Daniel says otherwise"; he approved character sheets from 2026-12-01 on (`characters-front-1`, `-2`, `-3`, `characters-back-2`), so characters are sheets too | `WORKSTREAM_ART.md` §7 and log; `studio/README.md`, "Hard rules" and log | `tools/art/art.py`; character sheets in the game |
| V2 | 2026-12-01 | The view is isometric (64 by 32 px diamonds); the 80 by 48 map stays | `WORKSTREAM_ART.md` log | Built in `/spectate` |
| V3 | 2026-12-01 | Two passes for an object: design on SJinn, then a polish redraw by Daniel. The polish pass is optional: the plain sprite is used until then, and sheets made with the clean reference do not need it. "Polish a whole set or none" | `studio/README.md`, "Two passes for every object", "Hard rules" and log of 2026-12-01 | Studio rule |
| V4 | standing | Daniel approves the style sheet and every generated sheet; nothing is generated from an unapproved parent | `studio/README.md`, "Who does what" and "Hard rules" | `art.py emit` refuses |
| V5 | 2026-12-01 | Lots are laid out irregularly: `lots.irregular` = 0.5 | `studio/README.md` log, 2026-12-01 (night) | Built |
| V6 | 2026-12-02 | Dress the standard map first, then build a second map from the real plan, harbour facing the camera | `studio/README.md` log, "the country round the city; back views" | Both maps exist |
| V7 | 2026-12-02 | The wall: bend the plan where a stretch points at the camera; option A, dress the drawn wall in the approved art | `studio/README.md` log, "the wall passes" and "the wall, option A" | Built (see the log for the reviews) |
| V8 | 2026-12-02 | Music: the four-file rotation is approved; the MP3s are in git | `studio/README.md` log, "music ran too fast" | Built |
| V9 | 2026-12-02 | The Plaza de Mercaderes is in | `studio/README.md` log, "Plaza de Mercaderes and María Mulata" | Built |
| V10 | 2026-12-03 | The ruins of 1586 are the field works (the cask trench at La Caleta, El Boquerón, the burnt galleys); the stone wall rises over the century | `ART_ACT1_ASHES.md` §8.1 | Art approved; view not built |
| V11 | 2026-12-03, 2026-12-04 | Sheets `ruinas-1`, `-2` and `-3` approved; `ruinas-4` awaits approval | `ART_ACT1_ASHES.md` §8.3; handoff 2026-12-04 | Recorded and packed |
| V12 | 2026-12-04 | The 1586 map is a layer on the current world file (an `ashes` block of data), not a separate map; the town shrinks to the 1586 core, about a quarter of today's houses, Getsemaní open ground, and grows back over the century | Daniel, 2026-12-04, in session; `MAP_1586.md` D1, D2, D13 (branch `world-1586`) | In progress on `world-1586` |
| V13 | 2026-12-04 | The rest of `MAP_1586.md`'s recommendations: the La Caleta neck as land; El Boquerón blown up; an empty harbour at turn 1; real names only in the title card and history text; the new not-before dates; a well, not a fountain, on the Plaza; the customs house a plain warehouse until about 1620; fix `period_note` and the anchorage; no new art sheet until the layer works with the existing art | Daniel, 2026-12-04, in session (took every recommendation); `MAP_1586.md` D6-D15 | In progress on `world-1586` |

### The crew and the repository
| # | Date | Ruling | Source | Carried out |
|---|---|---|---|---|
| C1 | 2026-12-03 | The seven crew agents are the roles step 4 of the foundation plan needs. There is no separate evaluator or historian | Daniel, 2026-12-03, in session | Built: `.claude/agents/c16-*.md`, `docs/CREW.md`. `FOUNDATION_PLAN.md` step 4 still names three other roles; its owner brings it in step |
| C2 | 2026-12-03 | The five untracked files in the main clone and the branch `society-s1`: leave them for now | Daniel, 2026-12-03, in session | Nothing to do. Vera's note of 2026-12-03 lists the files and says what `society-s1` needs before it can merge |
| C3 | 2026-12-03 | Commits use the placeholder identity `Daniel <daniel@local>`. The six commits that carried another address were rewritten on 2026-12-03 | Daniel, 2026-12-03, in session | Done. Commit hashes quoted in notes and documents written before the rewrite may no longer exist |
| C7 | 2026-12-04 | Rafa (`c16-runner`, sonnet) joins the crew: the one crew member who operates. He builds the Docker image and starts and stops game servers and containers; he never edits code, uses git beyond reading, or starts, stops or calls a model. Amends C1 | Daniel, 2026-12-04, in session | Built: `.claude/agents/c16-runner.md`, `docs/CREW.md`, the exception in `crew/GUIDE.md`. C4-C6 are on `main` |
| C8 | 2026-12-04 | The commit `bb3fefd` on `play-1586`, whose `docs/DOCKER.md` named a home path and user name (scrubbed in `7ebd71f`, already pushed), is accepted as C4 was; history is not rewritten | Daniel, 2026-12-04, in session | Done |

## Open, waiting for Daniel

| # | Question | Source |
|---|---|---|
| O1 | Switch the skill of the hands on (`SKILLS_ENABLED`)? | `AGENTS_AND_WORLD.md` §9, session 28 |
| O2 | False witnesses before the tribunal: rarely found out, or often? | `SOCIETY_FAITH_INQUISITION.md` §8, 3 |
| O3 | Confession naming others: in from S2a, or held for S2b? | same, 4 |
| O4 | Share of Portuguese houses that are New Christians, and of those who practise in secret (proposed 60% and 30%). The unmerged branch `society-s1` already uses the proposed figures | same, 5 |
| O5 | Approve the glossary: terms the engine may write, and terms agents may never use | same, 8 |
| O6 | Later eras: the 1636 wave and the 1640 break as events in long runs, or a second scenario | same, 9 |
| O7 | Spy cost and detection (40 pesos and 25% are first guesses). The code already uses them | `INTEL_AND_LIES.md` §6, 1 |
| O8 | May a house spy on the Governor, and may he sell what he knows? The code already answers one way | same, 2 |
| O9 | Do rule-driven houses ever lie? (proposed: no). The code already assumes no | same, 3 |
| O10 | The audit delay for intel (three turns today, in the code) | same, 4 |
| O11 | A player sees the same audit lines and ledger counts as an agent: confirm | same, 5 |
| O12 | The cheap model tier: grok-4-1-fast, Gemini Flash-Lite, a local model, or two | `TOKEN_ECONOMY.md` §6, 1 |
| O13 | How many protagonists on the strong model at once | same, 2 |
| O14 | A spend ceiling per 100-turn run | same, 3 |
| O15 | Treasury surplus: spend into the city or remit to Spain (parked by E3) | `ECON_REVIEW_FINDINGS_2026-12-01.md` §7, 3 |
| O16 | The four decisions at the end of `FOUNDATION_PLAN.md` (steps 0-2 before S2; protect `main`; score sheets in git; where the backlog lives) | `FOUNDATION_PLAN.md` §4 |
| O17 | Confirm "one order per decision: rejected" as a ruling (see the note on A10) | `AGENTS_AND_WORLD.md` §9, session 28 |
| O18 | Does worth subtract debts? Today it is cash plus half of stock; loans are not subtracted and buildings are not counted. The player's `net_worth` is gold plus buildings, with no stock | Danilo's note of 2026-12-03, section 5 |
| O19 | Does "fictional stand-ins" (S5) cover named townspeople? `CREDITS.md` says all persons are fictional; one named townsperson on the real-plan map is a real person, by Daniel's own choice | Danilo's note of 2026-12-03, ask 5 |
| O20 | Proposal A's recipients inside the city, "to be confirmed line by line", and the "calls made beyond the approved table" | `ECON_REVIEW_FINDINGS_2026-12-01.md`, "Proposal A" and "What was built" |
| O21 | Era dates "are from general knowledge and should be checked before they ship" | `ECON_REVIEW_FINDINGS_2026-12-01.md`, "Proposal B" |
| O22 | The style decisions still listed as needed: tile size, palette, outline, language of on-screen text. The view itself was settled later (V2) | `WORKSTREAM_ART.md` §4 |
| O23 | SJinn's terms for streaming use, and the platform's rules for this content, to be checked before a public stream | `WORKSTREAM_ART.md` §7; `studio/README.md`, "Hard rules"; `SOCIETY_FAITH_INQUISITION.md` §7 |
| O24 | `crew/ACKNOWLEDGED.md` is proposed, line by line: it counts once Daniel has read it | `crew/ACKNOWLEDGED.md` |
| O25 | The rebuilding system (R1, R2) and the wall were built into `engine.py`, `agent_actions.py` and `config.py` before the step 2 registry, which `REBUILDING_SYSTEM.md` §10 recommended first; no ruling recorded. Confirm after the fact, or say what moves to the registry later | definitions note 2026-12-04 |
| O26 | `BRIEFING_TOKEN_BUDGET` 5850 → 6000 (commit 05931e5): a change Daniel was told of, not a ruling. Confirm, or set a bound | definitions note 2026-12-04; PR #12 QA note finding 3 |
| O27 | Who is paid for works labour: the code pays the construction stratum (middle); `REBUILDING_SYSTEM.md` §5 says the poor; §5a says the construction stratum. Middle, poor, or split between maestro and peones? | definitions note 2026-12-04, Ask 2 |
| O28 | A work's turns: market weeks or calendar seasons (E13)? A stone house takes 4 turns | definitions note 2026-12-04, Ask 4 |
| O29 | The chain ids `stone` and `timber` also name materials: rename the chains, or record the two senses | definitions note 2026-12-04, Ask 5 |

## Still open: two questions that rulings pull on

**Units and time.** A proposal with the evidence is in `docs/UNITS_AND_TIME.md` (2026-12-03): a worker is one waged person, a unit of grain is a fanega, and a turn is a week of market and a season of calendar. Ruled on 2026-12-03 (E11, E12, E13): the turn-length question below is settled by E13 and stays here only for its history.

1. **How long is a turn? (E4 against P9.)** On 2026-12-01 a turn was left undefined and no new code was to assume a length. On 2026-12-02 "a year is 4 turns" was decided for families. The approved proposal said one constant, `TURNS_PER_YEAR`, "read only by the people module. The economy stays time-agnostic" (`AGENTS_AND_WORLD.md` §10). Danilo's check of 2026-12-03 found four lengths in the code at once:
   - a season: `config.TURNS_PER_YEAR` = 4 ("a turn is a season"), read by the people module, the engine, the residencia and the Cabildo's term;
   - a week: storage decay "calibrated for a 1-week turn" in `resources.py`, `weekly_yield` in `buildings/farm.py`, the offline writer's "semana";
   - a month: `monthly_revenue` in `governor.py`, `monthly_rent` in `town.py`;
   - a day: "Port day" in `agents/dye_importer.py`, "three days" in `events.py`.

   Is a turn a season everywhere, so that the week, month and day wording goes? Or does 4 turns a year hold only for people and offices?
2. **What is contentment measured against?** Each class's score is the share of its basket that was filled. The basket is a fixed quota (`STRATA_BASE_DEMAND`, scaled by population), while the shortfall comes from what the market was actually asked for (`town.py`, `update_happiness`). So a good nobody could afford still scores as partly filled. Walter's trace of 2026-12-03 has the worked case. Should the score be measured against what was asked, or against the fixed quota?

## Closed on 2026-12-03

- **A4 against the open `/directives` route.** Ruled: the player's routes go through the gates (A4, ruled, not yet built). The gap is every `/api/player/*` route as well as `/directives`.
- **"Unexplained is 0" (E2) against the tests' `< 1.0`.** Ruled: under 1.0 piece of eight per turn (E9).
