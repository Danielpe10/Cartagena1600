# c16-definitions — line-by-line check of docs/project/DECISIONS.md — 2026-12-03

**Status:** RED — by my brief's rule (code contradicts a recorded ruling): A3 and A4 are not what the code does, and the game page still carries the retired "Esclavos / Palenque" gauge and a letter signed "BENKOS". Nothing here corrupts a run.
**Looked at:** commit 5b2e254 on `crew`; working tree clean except other agents' notes and scratch folders. First run of this brief: a baseline.

## Bottom line
The register is a fair index: 31 of 36 rulings match their source in words, date and section. Five lines are loose or over-stated (E4, A2, A10, V1, V3), and the "Carried out" column is wrong or too kind for A3, A4, P3, S1, S3 and S5. The turn/year question is wider than the register says: the code holds four different lengths of a turn at once.

## Findings

### 1. Register lines that differ from their source (read)
| Id | What is wrong | Source's words | Correction |
|---|---|---|---|
| E4 | Over-stated: drops "new" | `ECON_REVIEW_FINDINGS` l.109: "no **new** constant or comment may assume a week, month or year" | Restore "new"; old week-based comments were never ordered out |
| A2 | Loose | `AGENT_SYSTEM_DESIGN` §12.2: "A small cast: **one house** against the rule-driven city" | Quote it; note the cast is now three (§17, §22) |
| A10 | Not a ruling by Daniel in the source | `AGENTS_AND_WORLD` l.375: "One order per decision: rejected." (a measured result, no "Daniel") | Move to a note under A6, or have Daniel confirm |
| V1 | Stale: "characters in code" | `studio/README` l.45 "code-drawn until Daniel says otherwise"; log l.131, l.164, l.320: `characters-front-1/2/3`, `characters-back-2` approved and in the game | Characters are sheets since 2026-12-01 |
| V3 | Over-stated: "every object" | `studio/README` l.120: "the Grok pass is optional for them"; l.121 "Grok pass dropped for sheets made with the clean reference" | Pass 2 is optional; "polish a whole set or none" (l.32) |
| A6 | Minor | `ARCHITECTURE_REVIEW` §7: "Taken as defaults where the answer was 'yes to all'" | Say so |
| P3 | Carried-out column | Gifts were built in phase P2, contraband in P4 | "Built (P2, P4)" |
| S1 | Carried-out column | `CREDITS.md` l.5 already says the tribunal sits from turn 1 | "Credits line built; tribunal not built" |

All other lines: ruling, date and section confirmed in the source.

### 2. Rulings against the code
| Id | Carried out by | Verdict |
|---|---|---|
| E1 | `resources.py:902,904,975`; `tests/test_sim.py:86-99` | carried out (read) |
| E2 | `ledger.py:31-33,49,57`; `engine.py:2700-2702`; `tests/test_sim.py:75` | carried out |
| E5 | `config.py:1190` `IDLE_GOLD_LEVY_RATE = 0.0` | carried out |
| E6 | `config.py:1475`; `cerebro_cartagena.py:416-422`; `tools/agent_trial.py:24-27` | carried out |
| E7 | `config.py:454`; `market.py:915` | carried out |
| E8 | `config.py:1067`; `engine.py:1820`; `town.py:280` | carried out |
| A1 | `cerebro_cartagena.py:1954-1957`; `tests/test_sim.py:162`. Three default caps: 1.00 (`agent_trial.py:124`), 0.75 (`agent_eval.py:253`), 2.0 (`cerebro_cartagena.py:1424`). Provider default is the first key found, Gemini before xAI (`cerebro_cartagena.py:116-126`) | carried out; defaults differ from "default 1.00" |
| A2 | `agent_actions.py:445` | carried out |
| **A3** | **Not carried out (run).** Rules-only city, seeds 1700/7/42, 80 turns: rule houses passed only ACCEPT, AYE, NAY, OFFER(MARRY), STAND, TASA, VOTE. By reading: they also JOIN, REJECT and DEMAND when asked (`agent_actions.py:839,1802,2325`). No rule path at all for GREMIO (propose), LEAVE, PETITION, SAY, SPY, GIFT, FORGIVE, SMUGGLE, DENOUNCE, BREAK, NOMINATE, or for offering a sale, purchase, loan or report. Rule Governor never uses DENY, REVOKE, FINE, PARDON. `agent_actions.py:1813` refuses every INTEL offer by rule | contradicts the ruling for 11 house verbs |
| **A4** | `play_server.py` never names `agent_actions` (grep: 0 lines). Every `/api/player/*` route (l.5360-5681) and `/directives` (l.5273) writes directly. K1 covers `/directives` only | wider than the register and K1 say |
| A5, A6, A7, A9, A10 | `cerebro_cartagena.py:915,1045,951-953`; `agent_actions.py:87,164-170`; imports l.41-56 are standard library | carried out |
| P1, P2, P4, P5, P7, P9 | `gremios.py`; `cabildo.py:5,75`; `politics.py:32,194`; `config.py:1427`; `people.py:160` | carried out (read) |
| P6 | jail: no code | recorded, not built (as the register says) |
| P8 | `politics.py:248-276,306-310,342`; `relations.py:127`; test `tests/test_politics.py:124` (passes) | carried out in briefings. But `turn_log["politics"]["gifts"]` (`politics.py:225`) lists every gift with giver, receiver and amount for anything that reads the log |
| S1, S2, S4 | no `inquisicion.py`; no `MANTENER` | recorded, not built |
| S3 | No good or price for persons in `resources.py`. No test guards it | holds; unguarded |
| **S5** | `residencia.py:19`; test `test_guardrails.py:62`. But `play_server.py:3917` sender "BENKOS — VOZ DE LOS CAUTIVOS" with invented words (unreachable: `checkFactionThreats` is a no-op, l.3935). `CREDITS.md` l.6 says all persons are fictional; `studio/maps/cartagena_real.world.json:736` has "Doña Dhyna Luna", Daniel's grandmother, by his own choice | Governors done; one real name left in code |

**F1-F6** (reproduce: `pytest tests/test_guardrails.py -q -p no:cacheprovider`, 9 pass):
| Fix | Test | State |
|---|---|---|
| F1 | `test_guardrails.py:51` | done |
| F2 | none | half done: `config.py:606`, `engine.py:427` still say "enslaved"; `resources.py:50-63` keeps a `slave_intensity` field nothing reads |
| F3 | `test_guardrails.py:57` reads `export_html.py` only | **live in the game page**: `play_server.py:3221,3354-3360` draws "Esclavos — Fuerza Cautiva", computed from unemployment, with "Palenque inminente" |
| F4 | none | not built (`events.py:146`, deferred to S4) |
| F5 | none | not built on `crew` (`agent_actions.py:1619` compares surnames); built on unmerged `society-s1` |
| F6 | `test_guardrails.py:62` | done |

### 3. Missed by the register (read)
Rulings: no ready-made verdicts in briefings ("removed the same day at Daniel's call", `AGENT_SYSTEM_DESIGN` §19); unsold stock "left as is for one more run" (§25.3); the Governor "judged on defence, peace, growth and a solvent Hacienda" (§25.2); votes won through relations, a ledger per pair (§20.2); order of work approved, message bus ahead of step 3 (`ARCHITECTURE_REVIEW` §7, §8); P1 and P2 together (`POLITICS` §1.7); polish pass, irregular lots 0.5, standard map first then the real plan, the wall choices, the music rotation, Plaza de Mercaderes (`studio/README` l.32, 235, 315, 627, 697, 287, 769); "New features target the entrepreneur player and the agents, not the Governor" (`CLAUDE.md` l.6).
Open questions: Proposal A's recipients "to be confirmed line by line" and the "calls made beyond the approved table" (`ECON_REVIEW_FINDINGS` l.147, l.188); era dates "should be checked before they ship" (l.169); tile size, palette, outline, on-screen language (`WORKSTREAM_ART` §4); SJinn terms and platform rules before a public stream (`WORKSTREAM_ART` l.136, `SOCIETY` §7); `crew/ACKNOWLEDGED.md` itself waits for Daniel.
Assumed already: O4 (`society-s1` `config.py:1445,1447`, marked "proposed"); O7, O10 (`config.py:1458-1463`); O8 (`agent_actions.py:103`); O9 (`agent_actions.py:1813`).

### 4. The two "to confirm" pairs
**Turn and year.** The approved proposal said "`TURNS_PER_YEAR`, read only by the people module. The economy stays time-agnostic" (`AGENTS_AND_WORLD` l.272). Today:
- Season: `config.py:1427` "# a turn is a season"; read by `people.py:160,225` (agents are told "a year is 4 turns"), `engine.py:1739`, `residencia.py:51`; `cabildo.py:27` hard-codes 4 "(a year)"; `config.py:1402,1443`.
- Week: `resources.py:780` "Calibrated for a 1-week turn"; `config.py:1231,1235` "2%/turn ≈ 100%/yr"; `buildings/farm.py` `weekly_yield` (12 lines); `engine.py:1965,2746`; `config.py:1027`; offline writer `cerebro_cartagena.py:1235,1237,1244,1255,1257,1265,1269`; `play_server.py:3906`.
- Month: `governor.py:522` `monthly_revenue` (4 turns); `town.py:197` `monthly_rent`; `config.py:799`.
- Day: `agents/dye_importer.py:198` "Port day"; `events.py:149` "three days".
**A4.** See A3/A4 above: the gap is every player route, not one.

### 5. One word, one meaning
- **worth**: cash + half of stock at today's price (`cerebro_cartagena.py:416`). Loans are not subtracted, buildings not counted. The player's `net_worth` is gold + buildings, no stock (`player.py:766`). The briefing line says "(cash + stock)" (l.1809).
- **money stock**: one definition, `engine.py:823`. Documents say "houses + treasury + households"; the code adds the player, the housing fund and pay pending.
- **failed / bankrupt**: `bankrupt` is a flag below -150 that clears at 50 (`agents/base.py:241,261-271`); the briefing says "the house has failed ... Everything is lost" (l.250, 529). "Houses failed this term" is the net change in the count (`residencia.py:62`). "failed" also means a lost motion, an offer not kept, and an audit count.
- **contentment / happiness**: one figure, `town.happiness`, under two names; "angry" is a bare 0.40 in `cerebro_cartagena.py:574,600`.
- **Ids**: register rows P1-P9, S1-S5, A1-A10 share labels with phases P1-P5, workplans S0-S6 and pieces A1-A7; F1-F10 are also the architecture review's findings; B8 and B9 name both bugs and pieces.

## Acknowledged
K1 (`/directives`): met again; the player routes beside it are not covered. K7: met.

## Checked and sound
Ontology check passes. Every cited test exists and passes. O1-O16 match their sources.

## Not checked
Art gates beyond `art.py:124-136` (read only). Whether a page serves `turn_log["politics"]` to a player. Period sense.

## Asks
1. A3: do rule houses get the eleven verbs, or is the ruling "they answer, agents propose"?
2. A4: gate the player routes, or record that the player is outside for now (widen K1)?
3. Is a turn a season everywhere (then the week, month and day wording goes), or only for people and offices?
4. Does worth subtract debts?
5. S5: does "fictional stand-ins" cover named townspeople, given Doña Dhyna Luna?

## Next
Next: Laura - correct E4, A2, A10, V1, V3 and the carried-out column; rename register ids so they do not clash with phases.
Next: Tomas - F3 gauge in `play_server.py`; a test for S3.

Scratch folder `_crew_scratch/danilo/` deleted. Others' files seen and left: `_crew_scratch/{laura,sofia,tomas,vera,walter}`, `docs/archive/reviews/2026-12/2026-12-03_c16-bridge_money-stock.md`.

## About my brief
- The brief and the guide say `python ...`; this machine allows one interpreter only, and its venv is not a `.venv` in the repository.
- The brief calls F1-F6 "guardrails"; the source calls them "small fixes" and S0 the guardrails. F4 and F5 are deferred work, so "no test is a finding" fires on them by design.
- RED in the brief ("code contradicts a recorded ruling") and RED in the guide ("would corrupt a run") differ; A3 is RED by one and AMBER by the other.
- Nothing says how to tell "not yet built" from "contradicts".
- `studio/ontology.json` has no entry for worth, money stock, failed, happiness, the turn or the year, and no column for which verbs rule houses use.
- The brief does not mention `studio/README.md` or `CREDITS.md`, where art rulings and the "all persons are fictional" claim live.
- The brief lists five tools; no word on `pytest -p no:cacheprovider` or `DECISIONS_FILE`, which the caller had to supply.
- A hook in this session demanded `graphify` first; that graph belongs to another project.
