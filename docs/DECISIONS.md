# Cartagena 1600 — decisions register

**Status:** collected 2026-12-03 from the design documents; corrected the same day against Danilo's line-by-line check (`docs/reviews/2026-12-03_c16-definitions_decisions-register.md`); Daniel's rulings of 2026-12-03 and 2026-12-04 added; corrected after the crew's review of pull request 13 (`docs/reviews/2026-12-04_c16-qa_rulings-1204.md`, `docs/reviews/2026-12-04_c16-definitions_rulings-1204.md`). Not yet read through by Daniel as a whole · **Owner:** Daniel decides; Danilo (`c16-definitions`) keeps this file in step · **Last updated:** 2026-12-04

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
| E10 | 2026-12-03 | Wage work is one layer of the town. People on no house's payroll live on their own account (own work, household labour, day work); they are not "unemployed", and full employment is not an aim of the game. A legacy of the Governor game | Daniel, 2026-12-03, in session | Built 2026-12-04 (branch `rulings-1204`), on Daniel's ruling "remove": the workers' calm gauge, the sentence "Desempleo estructural" and the letters of "los sin trabajo" are gone from both pages; the farm surge rule (`FARM_LABOUR_SURPLUS_THRESHOLD`) is deleted; comments, the briefing, the Governor's books and both pages say "on their own account" / "free to hire". `tests/test_guardrails.py` holds it. Subsistence income for people on their own account stays. On Daniel's ruling "rewrite" (2026-12-04), the street encounter "Trabajador Desocupado" is now "Vendedor Ambulante", a seller of his own goods asking for a stall in the plaza (same costs and effects), and the hacendados' letter says their harvests find no buyer, not that their peones and slaves stand idle |
| E11 | 2026-12-03 | One worker is one waged person. The market is the paid layer of the town, about a seventh of it | Daniel, 2026-12-03, in session; evidence in `UNITS_AND_TIME.md` | Stated; no code change needed |
| E12 | 2026-12-03 | A unit of grain is a fanega (81 to 90 pounds). The other staples are to be stated against it, with no price moved | Daniel, 2026-12-03, in session; evidence in `UNITS_AND_TIME.md` | Not built: the table of units per good |
| E13 | 2026-12-03 | Two clocks, declared: a turn shows one week of the market and moves the calendar one season. Flows (wages, yields, sales, spoilage, voyages, the situado, taxes) are a week's worth; the calendar (ages, offices, the residencia, interest, the town's growth) is a season's worth. This settles the turn-length question (E4 against P9) | Daniel, 2026-12-03, in session; evidence in `UNITS_AND_TIME.md` | Stated in the agents' briefing and in `config.py`. Of the nine places where the clocks meet (`UNITS_AND_TIME.md`), as of 2026-12-04: rows 1 to 6 and 8 built (row 1: simple interest, E18), row 7 left as a balance choice (E19), row 9 open |
| E14 | 2026-12-04 | The calendar's events are scheduled by the year, not drawn at random each turn: Holy Week every year, the fleet in its season about two years in three | Daniel, 2026-12-04, in session; `UNITS_AND_TIME.md` row 5 | Built on branch `clocks-calendar`: Holy Week in season 2, the fleet in season 3 (from the source; Daniel may move it). Daniel did not rule on whether agents are told ahead; they are, in one briefing line, and that can be withdrawn. This line is the only record of the ruling's words |
| E15 | 2026-12-04 | A calendar event wakes a house the first time only. Once a house has lived through Holy Week or the fleet, a fall in sales, output or cash on the turns the event explains does not call the model | Daniel, 2026-12-04, in session ("first only then") | Built on branch `rulings-1204` (`HouseMemory.note_calendar`, `events.CALENDAR_SHADOW`). The builder's reading, not Daniel's words: which turns an event explains (Holy Week, its week and the next; the fleet, the turn after it leaves); that an event counts as lived only once the house has three turns of books (so Holy Week of turn 2 does not); that idle hands, piled stock, a rival's move and the cadence still wake the house; that the Governor is left out (no calendar event wakes him directly). The count is kept in a save of the house's memory. Casa Aguirre, cadence 3, four seeds, 60 turns: asked 32.25 times before, 30.75 after |
| E16 | 2026-12-04 | The Governor's spending caps are raised so a full chest is spent | Daniel, 2026-12-04, in session ("raise caps then") | Built on branch `rulings-1204`. What he holds above 1.5 turns of spending (`GOV_RATCHET_NORMAL`, the ratchet's existing threshold) is spent on works over 4 turns (`GOV_SPEND_DOWN_TURNS`, the builder's number). A work's effect still stops at its base: more pay buys more paid hands (households are paid), not more effect; Daniel has not said whether he wanted more effect. Housing is paid only what its build fund can hold, and its unused share goes to guards, patrols and sanitation. Four seeds, 160 turns: chest 16,659 to 4,504; turns the residencia counts idle 113 to 36 of 160; contentment at turn 60 0.644 to 0.641. A Governor agent may order what the rule may spend (A14). The effect staying at base was ruled the same day (E21). Contentment measured against the basket (E20) moves the idle count to 56 |
| E17 | 2026-12-04 | Rent is charged | Daniel, 2026-12-04, in session ("charge it") | Built on branch `rulings-1204`: one rent a turn per waged person (under E11 a waged person keeps a household, so one per household), at `RENT_BASE` 0.08, 4.7% of a wage of 1.69. Paid from the pooled purses of the poor and the middle stratum, so people on their own account and soldiers pay a share; received by the high stratum; never more than a quarter of the payers' purse in a turn (`RENT_MAX_SHARE_OF_PURSE`, has not bound in play). Who pays and who receives stand as built (Daniel, 2026-12-04, "keep it as is"); the per-household reading and the quarter are the builder's choices. Shown in the turn log as `town.rent_paid`, not among the ledger's named flows |
| E18 | 2026-12-04 | Debt against weekly income: measure before deciding. Then, on the measurement: the rate stays a season's, and interest is simple, charged on the principal still owed and never on interest unpaid | Daniel, 2026-12-04, in session ("measure", then "stop compounding unpaid") | Measured: `docs/reviews/2026-12-04_c16-bridge_debt-against-weekly-income.md`. Built on branch `rulings-1204b` (`politics.PoliticsBook.accrue`, `pay`): a loan keeps `principal_left`; a payment goes to interest owed first, then principal; a loan from an older save takes its principal as the smaller of balance and principal. Four seeds, 320 turns: open debt on the book 11,020 to 6,758 a seed; failed houses 2.0 to 2.5 of 39 (one seed 2 to 4, within the spread between seeds); nothing moves before turn 160. The repayment (8% of the balance) is untouched |
| E19 | 2026-12-04 | The sales tax is left where the Governor's rule sets it, 6 to 7% on average: a balance choice, not a historical claim | Daniel, 2026-12-04, in session ("leave"); the one source read is in `UNITS_AND_TIME.md` row 7 | Nothing to build. The rate is not sourced; the only clause read says 2% |
| E20 | 2026-12-04 | Contentment is what a class got against its basket. A good priced out of reach fills nothing | Daniel, 2026-12-04, in session ("what they got vs basket"), on Walter's trace `docs/reviews/2026-12-03_c16-tracer_smuggle-and-happiness.md` | Built on branch `rulings-1204b` (`town.update_happiness`): the town bought asked minus unmet of each good; that is shared among the classes by their baskets, so each class's fill of a good is bought over all baskets for it, capped at 1. Before, the basket was set against the shortfall at the counter only (wine at turn 40: none bought, scored 43%). Four seeds, 160 turns: contentment on average 0.661 to 0.635; turns under the growth threshold (0.65) 62 to 79; the town at turn 160 22,360 to 19,870 people; the Governor's chest idle 36 to 56 turns of 160 (E16's figure). The growth and emigration thresholds were set against the old score and were not moved |
| E21 | 2026-12-04 | A work's effect stops at its base. Pay above it buys more paid hands, not more effect | Daniel, 2026-12-04, in session ("keep effect at base") | Nothing to build: the clamp in `governor._update_effectiveness` already does it (E16) |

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
| A14 | 2026-12-04 | A Governor agent may order what the rule Governor may spend: the agent's limit is raised to the rule's, not the rule held at the agent's | Daniel, 2026-12-04, in session ("raise agents"), on Tomas's finding in `docs/reviews/2026-12-04_c16-qa_rulings-1204.md` | Built on branch `rulings-1204` (`agent_actions.spend_order_top`): a line may be ordered up to the larger of `GOV_ORDER_SPEND_MAX_MULT` (3) times its full effect and the rule's own cap that turn, which a full chest raises (E16). The chest does not raise the escolta for either. An ordered housing line is paid only what the building fund has room for, as the rule's is (before, an order went past the fund and the money came back to the chest). The garrison keeps its own limit, 1.25 times the situado |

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

### The crew and the repository
| # | Date | Ruling | Source | Carried out |
|---|---|---|---|---|
| C1 | 2026-12-03 | The seven crew agents are the roles step 4 of the foundation plan needs. There is no separate evaluator or historian | Daniel, 2026-12-03, in session | Built: `.claude/agents/c16-*.md`, `docs/CREW.md`. `FOUNDATION_PLAN.md` step 4 still names three other roles; its owner brings it in step |
| C2 | 2026-12-03 | The five untracked files in the main clone and the branch `society-s1`: leave them for now | Daniel, 2026-12-03, in session | Nothing to do. Vera's note of 2026-12-03 lists the files and says what `society-s1` needs before it can merge |
| C3 | 2026-12-03 | Commits use the placeholder identity `Daniel <daniel@local>`. The six commits that carried another address were rewritten on 2026-12-03 | Daniel, 2026-12-03, in session | Done. Commit hashes quoted in notes and documents written before the rewrite may no longer exist |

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
| O16 | The four decisions at the end of `FOUNDATION_PLAN.md` (steps 0-2 before S2; protect `main`; score sheets in git; where the backlog lives) | `FOUNDATION_PLAN.md` §4. Protect `main`: Daniel, 2026-12-04, "protext" (read as yes). A GitHub setting only Daniel can make; not yet made |
| O17 | Confirm "one order per decision: rejected" as a ruling (see the note on A10) | `AGENTS_AND_WORLD.md` §9, session 28 |
| O18 | Does worth subtract debts? Today it is cash plus half of stock; loans are not subtracted and buildings are not counted. The player's `net_worth` is gold plus buildings, with no stock | Danilo's note of 2026-12-03, section 5 |
| O19 | Does "fictional stand-ins" (S5) cover named townspeople? `CREDITS.md` says all persons are fictional; one named townsperson on the real-plan map is a real person, by Daniel's own choice | Danilo's note of 2026-12-03, ask 5 |
| O20 | Proposal A's recipients inside the city, "to be confirmed line by line", and the "calls made beyond the approved table" | `ECON_REVIEW_FINDINGS_2026-12-01.md`, "Proposal A" and "What was built" |
| O21 | Era dates "are from general knowledge and should be checked before they ship" | `ECON_REVIEW_FINDINGS_2026-12-01.md`, "Proposal B" |
| O22 | The style decisions still listed as needed: tile size, palette, outline, language of on-screen text. The view itself was settled later (V2) | `WORKSTREAM_ART.md` §4 |
| O23 | SJinn's terms for streaming use, and the platform's rules for this content, to be checked before a public stream | `WORKSTREAM_ART.md` §7; `studio/README.md`, "Hard rules"; `SOCIETY_FAITH_INQUISITION.md` §7 |
| O24 | `crew/ACKNOWLEDGED.md` is proposed, line by line: it counts once Daniel has read it | `crew/ACKNOWLEDGED.md` |

## Still open: two questions that rulings pull on

**Units and time.** A proposal with the evidence is in `docs/UNITS_AND_TIME.md` (2026-12-03): a worker is one waged person, a unit of grain is a fanega, and a turn is a week of market and a season of calendar. Ruled on 2026-12-03 (E11, E12, E13): the turn-length question below is settled by E13 and stays here only for its history.

1. **How long is a turn? (E4 against P9.)** On 2026-12-01 a turn was left undefined and no new code was to assume a length. On 2026-12-02 "a year is 4 turns" was decided for families. The approved proposal said one constant, `TURNS_PER_YEAR`, "read only by the people module. The economy stays time-agnostic" (`AGENTS_AND_WORLD.md` §10). Danilo's check of 2026-12-03 found four lengths in the code at once:
   - a season: `config.TURNS_PER_YEAR` = 4 ("a turn is a season"), read by the people module, the engine, the residencia and the Cabildo's term;
   - a week: storage decay "calibrated for a 1-week turn" in `resources.py`, `weekly_yield` in `buildings/farm.py`, the offline writer's "semana";
   - a month: `monthly_revenue` in `governor.py`, `monthly_rent` in `town.py`;
   - a day: "Port day" in `agents/dye_importer.py`, "three days" in `events.py`.

   Is a turn a season everywhere, so that the week, month and day wording goes? Or does 4 turns a year hold only for people and offices?
2. **What is contentment measured against?** Each class's score is the share of its basket that was filled. The basket is a fixed quota (`STRATA_BASE_DEMAND`, scaled by population), while the shortfall comes from what the market was actually asked for (`town.py`, `update_happiness`). So a good nobody could afford still scores as partly filled. Walter's trace of 2026-12-03 has the worked case. Should the score be measured against what was asked, or against the fixed quota? **Ruled 2026-12-04 (E20): what a class got against its basket.**

## Closed on 2026-12-03

- **A4 against the open `/directives` route.** Ruled: the player's routes go through the gates (A4, ruled, not yet built). The gap is every `/api/player/*` route as well as `/directives`.
- **"Unexplained is 0" (E2) against the tests' `< 1.0`.** Ruled: under 1.0 piece of eight per turn (E9).
