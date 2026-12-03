# Cartagena 1600 — decisions register

**Status:** collected 2026-12-03 from the design documents; not yet read through by Daniel · **Owner:** Daniel decides; Danilo (`c16-definitions`) keeps this file in step · **Last updated:** 2026-12-03

One line per ruling, with its date and the place it was recorded. **The source document is the record; this file is the index.** If the two differ, the source wins and this file is wrong: say so. A new ruling is written in its design document first, then added here in the same change. "Built" below is what the source document says, not a fresh check of the code.

## Rulings

### The economy
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| E1 | 2026-12-01 | Content is tagged by era; a scenario picks an era | `ECON_REVIEW_FINDINGS_2026-12-01.md` session 3, decision 1 | Tags built (`resources.ERAS`, `GOOD_ERA_FROM`); era key wired in session 5 |
| E2 | 2026-12-01 | Open economy with named outside flows. Every outside flow is named and unexplained movement is 0; this replaces "total money within 10%" | same, decision 2 | `ledger.py`; test `test_money_only_moves_through_named_flows` |
| E3 | 2026-12-01 | Treasury surplus: left as is for now | same, decision 3 | Nothing to build |
| E4 | 2026-12-01 | What a turn is: undecided. Code stays time-agnostic: no constant or comment may assume a week, month or year | same, decision 4 | See "To confirm" 1 |
| E5 | 2026-12-01 | Idle-gold levy: off. Proposal A (outside flows, sinks pay households) and Proposal B (era tags only, nothing removed) approved | same, session 4 | Built in session 4 |
| E6 | 2026-12-01 | Worth counts unsold stock at half of today's price (`AGENT_WORTH_STOCK_FACTOR` = 0.5) | `AGENT_SYSTEM_DESIGN.md` §16 | Built |
| E7 | 2026-12-02 | Demand option B: buyers judge each offer (`DEMAND_AT_OFFER_PRICE = True`); luxuries elastic | `AGENT_SYSTEM_DESIGN.md` §24 | Built |
| E8 | 2026-12-02 | The Crown's situado goes through the Governor's treasury (`SITUADO_VIA_TREASURY = True`) | `AGENT_SYSTEM_DESIGN.md` §26 | Built |

### Agents
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| A1 | 2026-12-01 | Provider for the first live runs: xAI. Budget is a cap in USD per run; the run finishes on the offline writer when it is reached | `AGENT_SYSTEM_DESIGN.md` §12, decision 1 | Built; test `test_model_budget_stops_calls` |
| A2 | 2026-12-01 | A small cast against the rule-driven city (`CEREBRO_CAST`) | same, decision 2 | Built |
| A3 | 2026-12-01 | Anything a verb allows is fair, including driving a rival under. Rule-driven houses get the same verbs: every new verb is added to the rule AI too | same, decision 3 | Per verb; check each new verb |
| A4 | 2026-12-01 | The human player passes the same gates: one path for everyone | same, decision 4 | Open: `/directives` changes the Governor's orders without the gates (economy log, session 16) |
| A5 | 2026-12-01 | Speech and reasons in Spanish | same, decision 5 | Built |
| A6 | 2026-12-02 | Up to 3 orders per decision; the brain stays standard-library only; briefing in English, speech in Spanish | `AGENT_ARCHITECTURE_REVIEW.md` §7 | Built |
| A7 | 2026-12-02 | A house's goal is its own wealth; rank is shown for reference only | `AGENT_SYSTEM_DESIGN.md` §25 | Built (prompt) |
| A8 | 2026-12-02 | The Governor is an agent, with the rule policy as his default hands | `AGENT_SYSTEM_DESIGN.md` §20, decision 3 | Built (§22) |
| A9 | 2026-12-02 | The Governor spends: `SPEND <line> <amount or auto>` replaces `CAP` | `AGENT_SYSTEM_DESIGN.md` §25 | Built |
| A10 | 2026-12-02 | One order per decision: tried and rejected (session 28). The switch stays for measuring | `AGENTS_AND_WORLD.md` §9, session 28 | `CEREBRO_MAX_ORDERS` kept |

### Guilds, politics, families
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| P1 | 2026-12-02 | A gremio replaces "cheapest first" for its members: they share the market while the floor holds; undercutting inside it is a breach | `AGENT_SYSTEM_DESIGN.md` §20, decision 1 | Built (§21) |
| P2 | 2026-12-02 | Cabildo seats are elected, not bought; one vote per house | same, decision 2; `POLITICS_DESIGN.md` §1, decision 6 | Built (P3) |
| P3 | 2026-12-02 | Nothing period-true is off the table: gifts to officials and contraband are in | `AGENT_SYSTEM_DESIGN.md` §20, decision 4 | Built (P4) |
| P4 | 2026-12-02 | A house can lose its seat, have goods seized, or be fined | `POLITICS_DESIGN.md` §1, decision 1 | Built (P1-P5) |
| P5 | 2026-12-02 | The Governor's favourites really do get different treatment | same, decision 2 | Built (P2) |
| P6 | 2026-12-02 | Debt enforced as in the design; jail later | same, decision 3 | Jail not built |
| P7 | 2026-12-02 | The Governor hears a few cases a turn, the most likeable to him first | same, decision 4 | Built |
| P8 | 2026-12-02 | Gifts are seen only by giver and receiver | same, decision 5 | Built |
| P9 | 2026-12-02 | A year is 4 turns; heads of houses may die; marriage as proposed; every house is a family; widows and daughters as heads left for later | `AGENTS_AND_WORLD.md` §10 | Built (session 26) |

### Society, faith and the Holy Office
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| S1 | 2026-12-02 | The tribunal sits from turn 1, ten years before history; the game says so in its credits, not in play | `SOCIETY_FAITH_INQUISITION.md` §8, decision 1 | Not built (S2) |
| S2 | 2026-12-02 | Relajación is a possible sentence, told only as one record line | same, decision 2 | Not built (S2) |
| S3 | 2026-12-02 | B9, option A: enslaved people in the economy with agency (flight, palenque, manumission). People, never inventory: no buying or selling of persons between houses, no per-person price in any table | same, decision 6; `AGENTS_AND_WORLD.md` §7 B9 | Not built (S5); guardrails F2, F3 built |
| S4 | 2026-12-02 | A house sets the upkeep of the people it holds, with flight and revolt as consequences | same, decision 6b | Not built (S5) |
| S5 | 2026-12-02 | Real people get fictional stand-ins (Benkos Biohó, the governors) | same, decision 7 | F6 built; test `test_governors_are_fictional` |

### Art and the stream
| # | Date | Ruling | Source | Carried out (per the source) |
|---|---|---|---|---|
| V1 | 2026-12-01 | Art is made as sheets on SJinn, through gates; characters in code | `WORKSTREAM_ART.md` §7 and log | `tools/art/art.py` |
| V2 | 2026-12-01 | The view is isometric (64 by 32 px diamonds); the 80 by 48 map stays | `WORKSTREAM_ART.md` log | Built in `/spectate` |
| V3 | 2026-12-01 | Two passes for every object | `studio/README.md` | Studio rule |
| V4 | standing | Daniel approves the style sheet and every generated sheet; nothing is generated from an unapproved parent | `studio/README.md`, "Who does what" and "Hard rules" | `art.py emit` refuses |

## Open, waiting for Daniel

| # | Question | Source |
|---|---|---|
| O1 | Switch the skill of the hands on (`SKILLS_ENABLED`)? | `AGENTS_AND_WORLD.md` §9, session 28 |
| O2 | False witnesses before the tribunal: rarely found out, or often? | `SOCIETY_FAITH_INQUISITION.md` §8, 3 |
| O3 | Confession naming others: in from S2a, or held for S2b? | same, 4 |
| O4 | Share of Portuguese houses that are New Christians, and of those who practise in secret (proposed 60% and 30%) | same, 5 |
| O5 | Approve the glossary: terms the engine may write, and terms agents may never use | same, 8 |
| O6 | Later eras: the 1636 wave and the 1640 break as events in long runs, or a second scenario | same, 9 |
| O7 | Spy cost and detection (40 pesos and 25% are first guesses) | `INTEL_AND_LIES.md` §6, 1 |
| O8 | May a house spy on the Governor, and may he sell what he knows? | same, 2 |
| O9 | Do rule-driven houses ever lie? (proposed: no) | same, 3 |
| O10 | The audit delay for intel (three turns today) | same, 4 |
| O11 | A player sees the same audit lines and ledger counts as an agent: confirm | same, 5 |
| O12 | The cheap model tier: grok-4-1-fast, Gemini Flash-Lite, a local model, or two | `TOKEN_ECONOMY.md` §6, 1 |
| O13 | How many protagonists on the strong model at once | same, 2 |
| O14 | A spend ceiling per 100-turn run | same, 3 |
| O15 | Treasury surplus: spend into the city or remit to Spain (parked by E3) | `ECON_REVIEW_FINDINGS_2026-12-01.md` §7, 3 |
| O16 | The four decisions at the end of `FOUNDATION_PLAN.md` (steps 0-2 before S2; protect `main`; score sheets in git; where the backlog lives) | `FOUNDATION_PLAN.md` §4 |

## To confirm (two rulings that pull against each other)

1. **E4 against P9.** On 2026-12-01 a turn was left undefined and the code was to stay time-agnostic. On 2026-12-02 "a year is 4 turns" was decided for families, and the Cabildo's term and the intel audit now count in years of 4 turns. Is a turn now a quarter everywhere, so that E4 is superseded, or does 4 turns a year hold only for those systems? The offline writer's stock phrases still say "semana" (`AGENT_SYSTEM_DESIGN.md` §12, known wart).
2. **A4 against the open `/directives` route.** "Same gates, one path for everyone" is the ruling; the route for the old Governor game still bypasses them. Close the route, or put it behind the gates?
