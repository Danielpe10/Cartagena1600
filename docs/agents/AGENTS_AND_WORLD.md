# Cartagena 1600 — Agents and World: where we stand, and the two lines ahead

*Since 2026-12-21 the places to start are the state pages, `docs/agents/STATE.md` and `docs/core/STATE.md`; this page is kept as the history of the work up to 2026-12-08, and where it and a state page differ, the state page follows the code. Some lines below were corrected on 2026-12-21 and say so.*

*Written 2026-12-02, at the end of the first stretch of agent work (sessions 9-21 of Workstream A); status brought up to date the same evening (A1-A3, B1-B3 and B8 built; B10 built and wired).
This is the entry point; `docs/README.md` is the map of every document. The detailed records stay where they are:*
- `docs/agents/AGENT_SYSTEM_DESIGN.md` — design decisions and every live run, section by section (1-29)
- `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` — the architecture review, the target shape, steps 1, 2 and 4 as built, the score sheets
- `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md` — the economy review: bugs, money flows, era, wages
- `docs/core/WORKSTREAM_ECONOMY_REVIEW.md` — the session log
- `docs/core/INTEL_AND_LIES.md` — B10: spying, sold reports, claims that may be false (built and wired 2026-12-02)

---

## 1. What exists now, in one page

Cartagena de Indias, c. 1600. A city of about 8,000 people and 38 trading houses, each with farms, mills or workshops, buying inputs, paying hands, selling in one plaza. A Governor holds the city for the Crown. The simulation is pure Python, turn by turn, and deterministic for a given seed.

Any house, and the Governor, can be handed to a language model. That agent:
1. is **woken** when it has a reason (every few turns, or when sales fall, a rival moves, a letter or a petition arrives);
2. **reads its own books**: a memory written by the engine (its trend table, record, rivals, forecasts, guild, letters) next to what it wrote itself (plan, lessons, creed);
3. **decides** in one JSON object: up to three **orders** (price, hands, input stock, guild, petition — or, for the Governor, tax, tariffs, spending), up to two **letters** to other agents, a forecast of its rival, a mood, and one line of **speech** in Spanish;
4. has every order **checked before it counts** — a dry run through the same gates every house uses — and is asked once to correct an order that would be refused or is a likely mistake;
5. sees its orders **carried out** by the engine, with every figure in its speech filled in by the engine from what really happened;
6. every few turns **reflects**: draws lessons that must cite turns and figures from its own books, and restates its temperament.

Rule-driven houses play the same game through the same verbs and gates: they answer guild proposals, offers and letters by rule. A human player is meant to pass the same gates.

What the agents have done with it, in live runs: undercut each other into price wars; formed guilds by letter, raised their floors, cheated on them, been fined, left in retaliation, been expelled; bought cloth from suppliers; petitioned the Governor; and a Governor who raised taxes in an emergency, paid the garrison, and spent on housing and guards when the city turned angry. None of that is scripted.

---

## 2. The agent system as built

### 2.1 The flow of one decision

```
 wake ──► observe ──► options ──► DECIDE ──► check ──► repair? ──► execute ──► record ──► speak ──► reflect
 code      code       code        model      code      model (1×)   code        code       code      model + code
```
Only two stages need a model: deciding, and reflecting. Everything around them is code, and that is where the guardrails live.

### 2.2 Parts and where they are

| Part | What it is | File |
|---|---|---|
| Verb table | The one definition of what an agent may order: name, arguments, who may use it, its limits, its Spanish label. Prompt grammar, JSON schema and the ontology are generated from it | `agent_actions.VERBS` |
| Gates | Every order, from any actor, passes shape → standing → legality → means → rate | `agent_actions._apply_act` and executors |
| Typed orders | JSON order objects → the same executors; text orders still accepted | `order_from_json`, `apply_orders` |
| What may be ordered now | Verbs, goods, buildings, lines, petitioners narrowed to this agent at this moment; the schema is built from it | `orders_open`, `messages_open`, `decision_schema` |
| Preview | A dry run through the gates that leaves nothing behind | `agent_actions.preview` |
| Decision record | Every order with its gate result, seed and scenario | `logs/decisions.jsonl` |
| Brain | Context building, prompt, provider calls, repair, speech filling, memory, cadence, budget | `c1600/brain/cerebro_cartagena.py` |
| Memory | Engine-written fact tabs and agent-written opinion tabs, per agent | `c1600/brain/house_memory.py` (`HouseMemory`, `OfficeMemory`) |
| Guilds | Floor price, shared market, breaches, fines, expulsion | `c1600/systems/gremios.py` |
| Petitions | Houses ask the Governor for an exact order; scored by what he does | `c1600/systems/petitions.py` |
| Letters | Offers (guild, sale, purchase, marriage), answers, words between agents | `c1600/systems/messages.py` |
| Relationship ledger | Per pair of agents: offers and answers, deals, guild turns, floors broken, kinship. Engine-written, no score; shown as "Who you deal with" (A1) | `c1600/systems/relations.py` |
| Chronicle | A few Spanish lines per turn, by rule, from the record only (B8) | `c1600/sim/chronicle.py` |
| People | Heads and families: ageing, death, succession, marriage by letter with dowry (B1, B2) | `c1600/systems/people.py` |
| Intel | Spying, claims, sold reports and their audits; lying is legal, the record is kept (B10). **Built, wired and tested** (`tests/core/test_intel.py`, `tests/core/test_intel_wired.py`) | `c1600/systems/intel.py` |
| One hook | `agent_actions.wire(brain, sim)` — the brain's only way into a simulation | |
| Trial and evaluation | One run with a console transcript; a score sheet over seeds and repeats | `tools/agent_trial.py`, `tools/agent_eval.py` → `scriptoutputs/` |

### 2.3 Contracts

- **`turn_log`** (engine → everything downstream): `turn, events, trades, market, town, governor, agents, flows, gremios, petitions, messages, …`. Money is accounted by named flow (`flows.outside`, `flows.households`, `unexplained` ≈ 0).
- **Decision** (model → brain): `{plan, avoid, orders[≤3], messages[≤2], expect, mood, say}`, schema-enforced by the provider, narrowed per agent.
- **Order** (brain → engine): `{"verb": …, …}`; result `{applied, message, text, gate, effect}`.
- **Letter**: `{"kind": OFFER|ACCEPT|REJECT|SAY, "to", "ref", "terms": {GREMIO|SELL|BUY|MARRY …; INTEL designed, not wired}, "words"}`.

### 2.4 Guardrails, layer by layer

| Layer | Mechanism | State |
|---|---|---|
| By construction | Schema narrowed to what this agent can do now | Built |
| Before commit | Preview; one repair for refusals and likely mistakes | Built |
| At commit | Gates: shape, standing, legality, means, rate | Built |
| Money | Named flows; unexplained money checked every turn in tests and in every score sheet | Built (tests and harness; not yet a live halt) |
| Speech | Engine fills every figure an order set; register lint (no PoE, no *turno*, no English) | Built |
| Memory | Facts engine-written and immutable; lessons must cite turns and figures; creed is a temperament without figures | Built; lessons not yet *verified* against the books |
| Letters | Terms are orders, checked when offered and when accepted; words shown as another party's, never as instructions | Built |
| Over time | Score sheet with code version, seeds, repeats, spread | Built |

### 2.5 Memory: what an agent knows

| Tab | Written by | Content |
|---|---|---|
| Record | engine | Career: worth then and now, best and worst turn, how it has played |
| Trend | engine | Last ten turns: price, made, sold, unsold, takings, hands, cash, worth, rank, cheapest rival |
| Earlier | engine | Older turns folded into chapters |
| What the numbers show | engine | Plain figures only — no advice |
| Rivals | engine | Each rival's price path and how it answered this house's moves |
| Forecasts | engine | Its own rival forecasts, scored after three turns |
| Orders | engine | Its last orders and what followed each |
| Guild, petitions, letters | engine | State, rules, what is open to it, what others offered and wrote |
| Plan | agent | Aim, steps, and the fact that would make it drop the plan; kept until revised |
| Lessons | agent (reflection) | Up to six rules, each citing its evidence |
| Creed | agent (reflection) | Two sentences of temperament |

---

## 3. The economy as built

- **Scenario `cartagena_1600`**: 38 houses (2026-12-02; the code builds 48 agents on 2026-12-21), goods and buildings tagged by era (1600 / 1650 / 1780).
- **An open economy with named outside accounts**: `EXTERIOR` (imports, exports), `CORONA` (the situado, gold bought by the Crown), `CAMPO` (subsistence, reserve stock). Every peso that enters or leaves the city has a name.
- **The situado** (600 a turn) enters the Governor's treasury; he pays the garrison, fortification labourers and officials from it. Unpaid soldiers do not guard.
- **Demand answers to price**: each offer is judged by its own price; goods people can do without are elastic (clothing -1.1, fine linen -1.5), staples are not (grain -0.1, bread -0.25).
- **Gremio**: floor price, equal shares among members at the floor, fined breaches (half the takings under the floor), expulsion at the third, twelve-turn ban.
- **Petitions**: a house asks for an exact order (tax, tariff, spending); the Governor grants, grants in part, denies, or lets it lapse.
- **Private deals by letter**: one-off sales between houses; the alcabala goes to the treasury; no money is created.
- **Health on three seeds, 60-100 turns, rule-driven**: no failed houses, money balanced, 360-490 people employed, contentment 0.62-0.73.

---

## 4. What the evidence says

### 4.1 The path, run by run (seed 1700, 30 turns unless noted)

| Stage | Result | What it taught |
|---|---|---|
| First agent, El Cid's prose briefing | Aguirre 1,453 against the rules' 3,558 | The agent fired everyone: the briefing misled it |
| Honest briefing, margin per batch | 4,726 → 5,196 | Numbers decoded into meaning matter |
| Memory tabs (trend, record, lessons) | 6,568 | Its own history made it play better than the rules |
| Two agents, one market | A price war; both below the rules | A repeated game with no way to coordinate |
| Merchant register in speech | Voice fixed | Register is a rule, not a hope |
| Demand judged at the offer price | Overpricing stopped paying | The market must answer before politics has stakes |
| Reasoning model | Both houses beat the rules; still no guild | The model was not the bottleneck |
| Typed JSON orders | 53/53 answers typed; a price war to the legal floor | More orders per turn → more aggressive play |
| Letters | Guild formed by letter; cartel, cheating, retaliation, expulsion | The houses needed a channel, not a better model |

### 4.2 Score sheets (three seeds, fast model, worth against the rule-driven city on the same seed)

| Sheet | Aguirre | Algodón | Guilds formed | Note |
|---|---|---|---|---|
| Letters introduced | +53% | +64% | 1 of 3 | Two seeds hit the budget |
| Loop and repair fixes | +30% | +58% | 2 of 3 | Cheater fined and expelled; the cheater did worst |
| Fewer repairs | +16% | +36% | 2 of 3 | All seeds within budget |

**The honest reading:** the agents beat the rule-driven city in every sheet, on average, by a wide margin. But the same seed varies more between two runs than between two versions of the code (Aguirre on seed 1700: +79%, then -19%). The simulation is deterministic; all of that spread is the model. Until the spread is measured and reduced, no change of less than about 25 points can be credited or blamed.

### 4.3 Behaviours seen, unscripted

- Price wars, slow (one cut answered by another) and fast (three orders a turn to the legal floor).
- Tacit parity: two houses holding 26-27 for twenty turns without a word.
- Guild proposals, refusals, counter-offers at a lower floor, acceptance.
- Cheating on the floor, retaliation by leaving the guild, re-forming at a lower floor, expulsion.
- A Governor who taxes in an emergency, pays the garrison in full, and spends on guards when the city turns angry.
- Overbuilding: hiring into hands that sit idle for want of input — the most persistent mistake.

---

## 5. Open problems

| Problem | Why it matters |
|---|---|
| Run-to-run noise larger than the effects we test | We cannot yet tell good changes from bad |
| About 1 USD per agent-trio per 30 turns; ~5,000 tokens per call | Cost limits how many runs and how many agents |
| Late, low guilds: cartels form after the price war, not instead of it | Agents do not see what the war is costing them until too late |
| Over-hiring recurs: in 14 of 16 house-runs the repeated move was HIRE, into buildings with no input | Showing it (options table, buildings table) did not stop it. A gate now refuses the hire (session 28); not yet run live |
| Lessons are checked only by a blunt test (worth three turns on); the Governor's are not checked | A wrong lesson can still steer an agent |
| Memory now saves (`memory.json` beside the world save) and loads (`--memory FILE`, `Cerebro.load_memory`: only beside the same world at the same turn, refused otherwise, so with a new world it loads nothing until a resume flag exists); the session's module-level state (`_overrides`, `PERSISTENT_HOUSES`) still does not, and no flag resumes the world itself | One simulation per process still blocks a multiplayer world |
| Agents keep a record of each other (A1) but it holds only offers, deals, guilds, petitions and kin. They cannot yet spy, sell information or lie (B10; built the same evening, 2026-12-02); no run shows whether they use the record to refuse a known cheat | Trust, grudges and scandal need more than deals |
| Only clothing has a real contest (three makers); rule-driven houses never propose a marriage | The rest of the city is quiet |
| Households are one purse (no longer: each class buys from its own purse since 2026-12-09, E39, `CLASS_PURSES`; corrected 2026-12-21) | Rich and poor cannot pull the market in different directions |
| The stream view still uses the old text orders | The spectacle lags the system |

---

## 6. Line A — the agent system

The aim: agents that decide well, cheaply, and in a way that can be measured, replayed and trusted, so that the cast can grow from three to the whole city.

| # | Piece | What it gives | Size |
|---|---|---|---|
| A1 | **Relationship ledger** | For each pair of agents, engine-written: deals kept and refused, guild floors kept and broken, offers made and answered, letters, petitions supported. Shown as a "Who you deal with" tab. This is memory of others — the basis of trust, grudges and alliances | Medium |
| A2 | **Options table** | Before deciding, the engine projects next turn for a few candidate moves (hold, cut 10%, raise 10%, hire, stock input): output, sales at that price on the real demand curve, cash. Facts, not advice | Medium |
| A3 | **Lesson verification** | Each proposed lesson tested against the agent's own rows; filed with its support ("held in 4 of 6 cases") or refused | Small |
| A4 | **Role profiles and typed observation** | House, Governor, later Cabildo member: each a declaration of verbs, observation, rules, register, memory, wake rules. The observation is a data object first, saved with the decision; one renderer turns it into the prompt | Large |
| A5 | **Noise and cost** | Measure spread at lower temperature; trim the prompt (orders only for the main good, shorter rules); parallel calls; a cheap model for routine turns and a stronger one for letters and reflection | Medium |
| A6 | **Persistence and replay** | Save and load memory and session state with a run; replay a recorded run without the model | Medium |
| A7 | **Verb registry** | A verb as one object that a feature module registers (its parameters, gates, executor, help text) — finishing step 1 | Medium |

## 7. Line B — the world, the economy, and the telenovela

The aim: a city in which the drama comes from the mechanics. Every scene a viewer sees — a betrayal, a marriage of houses, a ruined family, a corrupt Governor — must be traceable to decisions in the record. The engine keeps the facts; the agents supply the motives; the chronicle tells it.

| # | Piece | What it gives | Size |
|---|---|---|---|
| B1 | **People, not only houses** | Each house has a head (name, age, temperament), heirs and a spouse; heads age, fall ill, die; heirs inherit with their own temperament. Succession is where telenovelas live | Medium |
| B2 | **Relationships between families** | Built on A1: debts, favours, grudges, kinship by marriage. Marriage as an offer between houses (dowry as terms); a son placed as factor in another house | Medium |
| B3 | **More contests** | A third clothing maker or imported clothing from Seville; a second contest in another chain (rum, bread). Rivalry needs more than two | Small-medium |
| B4 | **The Cabildo** | Elected seats; votes on bread price (*tasa*), on confirming or breaking a guild, on the local share of the alcabala. Elections won through relationships — favours, gifts, kin | Large |
| B5 | **The Governor's residencia** | Every N turns the Crown audits him on defence, peace, growth, solvency; a bad audit removes him and sends a new one with a different temperament | Small |
| B6 | **Favour, gifts, contraband** | Gifts to officials (recorded, visible to the audit); selling unregistered with a risk of seizure; licences and the estanco | Medium |
| B7 | **Households as three buyers** | Poor, middle and rich, each with its own purse and its own price limits | Medium |
| B8 | **The chronicle** | Every few turns, one short Spanish chronicle of the city's events — who broke a floor, who married whom, who was ruined — written from the record for the stream and the game | Small |
| B9 | **The slave trade** | Cartagena was a main port of the trade in this period. **Decided 2026-12-02: option A**, enslaved people in the economy with agency (flight, palenque, manumission), never as goods traded between houses. Workplan S5 in `docs/core/SOCIETY_FAITH_INQUISITION.md` | Large |
| B10 | **Intel and lies** | A house pays to look into another's books, states facts about houses, sells reports; any may be false; the audit comes later, as figures. Cartels learn to check; scandals have a record. See `docs/core/INTEL_AND_LIES.md` | Small-medium |

## 8. Proposed order

The two lines meet in one place: an agent's memory of others. That is what makes decisions better (whom to trust) and what makes the story (who betrayed whom).

1. **A1 Relationship ledger** — first, because both lines need it. *Built (session 23).*
2. **B3 More contests** — small, and it gives every later piece more to work with. *Built (session 23).*
3. **B8 Chronicle** — small, and it makes the run watchable now. *Built (session 23); world events told in Spanish.*
4. **A5 Noise and cost** — so that what follows can be measured. *Partly built (session 23: token budget, cost tracking); the rest is open.*
5. **A2 Options table** and **A3 Lesson verification**. *Built (sessions 24, 25).*
6. **B1 People** and **B2 Family relationships**. *Built (session 26).*
7. **B5 Residencia**, then **B4 Cabildo**, then **B6 Favour and contraband**. *Not built when written; built 2026-12-02 as politics P1-P5 (`docs/core/POLITICS_DESIGN.md`; corrected 2026-12-21).*
8. **A4 Role profiles**, **A6 Persistence**, **A7 Verb registry** as the cast grows. *Not built.* (A6, added 2026-12-03: the world saves and loads since 2026-12-03, `c1600/sim/worldstate.py`; the brain's memory saves and loads since 2026-12-06: `HouseMemory.from_dict`, `Cerebro.save_memory/load_memory`, `memory.json` in the run folder, `play_server.py --memory FILE` (refused unless turn, seed and scenario match the world: QA 2026-12-07). Replay without the model is still not built.)
9. **B10 Intel and lies** — added 2026-12-02 (evening): the cheapest high-impact step after the letters, since it needs only what exists (letters, ledger, chronicle) and costs no tokens. *Built and wired (2026-12-02); decisions for Daniel in §6 of the intel doc.*

Git: the work through session 26 is committed (last at the time of writing: `e24a656`). `c1600/systems/intel.py`, `tests/core/test_intel.py` and `docs/core/INTEL_AND_LIES.md` are new and not yet committed (committed since).

---

## 9. Progress on the two lines

### 2026-12-02 (session 23) — A1, B3, B8 and the cost guard, built
- **Relationship ledger** (`c1600/systems/relations.py`, `turn_log["relations"]`): one record per pair of agents that have dealt, engine-written from the turn log: offers made and how each was answered, sales done, turns in a guild together, floors broken, guilds left, expulsions, petitions and the Governor's answers, and the last six events. No trust score: the agent reads the record. Since 2026-12-22 (#184; A29 (4)) each pair also keeps memorable **marks** that never age out: one per doer, deed and subject, of the kinds `relations.MEMORABLE` ranks from the gravest (eleven since #187) (`relations.gravity`; the log lists a pair's marks in the order they were first made, and a pair with none has no `marks` key); and the guild keeps a **book** per trade (`GremioBook.book_of`: breaches, fines, who left or was expelled) that outlives its members and itself. Since #187 a ruin is a mark too, the gravest (`ruined`: the house that failed, on every pair it was in; a mark only, not one of the pair's last events, so the page is as before; pairs are keyed by name, so a chain re-founded under the same name shares the old house's pairs and marks), and two more bodies keep a book per house: the Cabildo (`CabildoBook.book_of`: candidacies, seats as alcalde or regidor, seats lost and why, its motions by outcome, its votes aye and nay on others' motions) and the family (`PeopleBook.book_of`: marriages with whom and the dowry, successions, probanzas, the latest `config.BOOK_MAX_ENTRIES` of each; births and deaths counted, the deaths being those the people system tells: a wife's or a child's of twelve or more, a head's death being a succession). A deed has one turn in every book and in the marks: the turn of the log it lands in. All are in the turn log for the agent loop; the single-pass page does not show them (A31 (1)). A world saved before them starts them at its load, so its marks and books count only what came after, while the pair's counters go back further. Shown as the tab **"Who you deal with"** — only the agent's own pairs, the four most recent. *(Since 2026-12-16 the four lines go first to whoever is in play this turn, then to one candidate or mover, then to the most recent; the Governor's tab stays by recency: `relations.in_play`, `in_the_public_eye`, `lines_for`. Since 2026-12-22 a line's counts fit `config.BRIEFING_DEALINGS_COUNTS_CHARS`, the kinds past them named ("also, not counted: ..."), and its last event `BRIEFING_DEALINGS_LAST_CHARS`. Loans made, debts repaid and defaults come right after the offers, so they are always counted (Daniel, 2026-12-22).)*
- **Third clothing maker**: *Obraje de Getsemaní* (rule-driven, cautious, buys its cloth). The city now has 39 houses; on seeds 1700 / 7 / 42 over 60 turns: no failed houses, money balanced, the Obraje survives as the small maker (about 2,600-3,000 pesos, 6 hands). In the scripted check it answered a guild proposal before the other cast house did: sides are now taken.
- **Chronicle** (`c1600/sim/chronicle.py`, `turn_log["chronicle"]`): a few Spanish lines per turn, by rule, from the record only: guild proposals, formations, floors moved, breaches, departures, expulsions; offers accepted and refused; petitions and answers; tax changes; a garrison left unpaid; a city turned angry; a house failed. The trial prints them as it runs and the score data keeps them. World events (storms, blights) are still English text in `c1600/sim/events.py` and are not told yet.
- **Cost guard**: `BRIEFING_TOKEN_BUDGET` (5,600 then; 9,000 since 2026-12-04, a bound over capped lists; ruling A18) and `SCHEMA_TOKEN_BUDGET` (1,100) with a test that also fails if briefings keep growing during a run. Largest briefing today: about 5,200 tokens (Compañía de Algodón, three goods). Cost tracking now uses xAI's listed prices for grok-4.20 (1.25 / 0.20 cached / 2.50 per million) and counts cached tokens.
- Tests: 45.

### 2026-12-02 — first score sheet of the new series (39 houses; seeds 1700 and 42, two runs each; temperature 0.3)

| Agent | Worth vs rules, mean | Spread (sd) | Worst / best run |
|---|---|---|---|
| Casa Aguirre | +15% | 66 | -58% / +102% |
| Compañía de Algodón | +56% | 25 | +21% / +78% |

- **The spread is the game, not the sampling.** At temperature 0.3, Aguirre on seed 42 ended +102% in one run and -58% in the other. In the first no guild formed; in the second it joined one on turn 4, broke the floor three times, was expelled, and slashed its price to the legal floor with 40 hands. Small early choices send a run down different roads. A lower temperature does not remove that.
- **What this means for measuring:** worth is too volatile to judge a change on two or three runs. Use the free scripted runs to check that nothing is broken, and for live runs count behaviours (how long a guild lasts, breaches, turns with idle hands) over at least four runs per condition.
- **Real cost:** 2.13 USD for four runs = **0.53 USD per run** (three agents, 30 turns) at xAI's listed prices; 24% of input tokens were billed as cached. 80 calls a run; a quarter were repairs.
- **Every guild ended in mutual cheating** within about ten turns of forming (3 of 4 runs formed one; all dissolved by expulsion; one re-formed at turn 29). 26 guild offers, 9 accepted, 16 refused. The ledger now records it; whether agents use that record to refuse a known cheat is the thing to watch next.
- **The same failure as every run before:** hire four hands every decision, raise the input level, cut the price — with no view of what that will do. The options table (A2) is the remedy designed for it.
- Fixed: a warning already shown once to an agent no longer earns another repair (Aguirre set its cloth price cap just under the market four times and was asked again each time).
- Live briefings average 5,700 tokens, above the 5,600 the guard allows on the scripted run (live runs carry more letters).

### 2026-12-02 (session 24) — A2 options table and behaviour counts, built
- **Options table** (`agent_actions.options`): before a house decides, the engine copies the city and plays five moves three turns ahead — change nothing, price -10%, price +10%, hire 4, fire 4 — with every other house keeping its present orders. The briefing shows, per move: made, sold, takings, cash change, unsold at the end, hands. A move the gates would refuse is shown as not possible; one that breaks a guild floor is marked. About 0.8 s per decision, no model cost, about 150 tokens.
  - The copy uses its own dice, so the projection does not reveal the real next turn's events.
  - A test proves the real simulation is identical with and without projections.
  - `CEREBRO_OPTIONS=0` or `agent_eval.py --no-options` hides the table, to measure its effect.
  - Houses only; the Governor has no options table yet.
- **Behaviour counts on the score sheet**, mean per run: turns with hands half idle, turns with unsold stock over two turns of sales, final price; turns with a guild in force; breaches.
- Briefing budget raised to 6,000 tokens for the table. Tests: 48.

### 2026-12-02 (session 25) — A3 lesson verification, built
- A lesson now carries a test tag from two small vocabularies: `[WHEN=<situation> DO=<move>]`. Situations: unsold glut, sold out three turns, rival cheaper, rival just cut, idle hands, sales fell, cash falling. Moves: cut price, raise price, hire, dismiss, input level, guild, change nothing.
- The books count, for every past turn in that situation: how often worth rose three turns later when the house made that move, and how often when it did otherwise (`HouseMemory.test_lesson`).
- Each lesson is shown with that count, recomputed every time. A lesson with no tag is shown as not checked.
- A proposed lesson is **refused** when it was tried at least three times, worth rose a third of the time or less, and doing otherwise did better. Refused lessons are shown at the next reflection with the figures.
- Houses only; the Governor's lessons are not checked (different situations and moves).
- Limits: "worth rose three turns later" is a blunt measure, and with few cases it proves little; the count is shown so the agent can weigh it. Tests: 49.

### 2026-12-02 (evening) — B10 intel and lies: module built, not wired
- **`c1600/systems/intel.py`** (no simulation import; draws nothing from the simulation's dice): `IntelBook` with **spy** (true figures as of this turn; the target may learn who asked, rolled from seed, turn and names), **claim** (a statement about a house's price, stock or cash, on a letter or sold as an INTEL offer; checked quietly against the real books when made) and **reveal** (three turns later the recipient is told the figure it was given and the figure the books held that turn). Lying is never refused: the gates check shape, standing and rate, not truth. No verdicts and no trust score; the pair ledger would count matches and misses.
- **Adapters** for the files that own them: `relation_counts` and `intel_summary` (relations), `chronicle_lines` (chronicle), `lines_for` (the briefing tab).
- **Tests**: `tests/core/test_intel.py`, 16, all passing: a lie is accepted and audited; no verdict before the news arrives; the audit shows the figure of the turn it was told; tolerance (a fifth or one unit); unknown figures are never audited; gates and caps; a claim about oneself is allowed in a letter but not for sale; payment first, record only if paid; spy limits and about a quarter found out over many turns; the global random state is not touched.
- **Not touched, on purpose**: `c1600/sim/engine.py`, `c1600/orders/agent_actions.py`, `c1600/systems/messages.py`, `c1600/systems/relations.py`, `c1600/sim/chronicle.py`, `c1600/sim/config.py` and the brain, which were being edited by the people-and-families work. Wiring is a list of small changes in `docs/core/INTEL_AND_LIES.md` §5; until then the module has no effect on any run.
- **Documentation**: this file brought up to date (status on every piece, parts table, open problems); `docs/README.md` added as the index. No document was moved or renumbered, because code comments cite paths and section numbers (for example "section 10", "A1", "B1").

## 10. Proposal — B1 People and B2 Families (built in session 26; the decisions are answered at the end of this section)

**Aim:** a house is a family with a head who ages and dies, heirs who differ from him, and marriages that tie houses together. The engine keeps the facts; succession and marriage become moves in the game.

| Piece | Proposal |
|---|---|
| Household | Each family house has a head (name, age, temperament), a spouse, and 0-3 children with ages, generated from the seed. Trading companies (Compañía de Algodón, Cía. Real del Cacao, the mint) have an appointed administrator and no family |
| Time | One constant, `TURNS_PER_YEAR`, read only by the people module. The economy stays time-agnostic |
| Ageing and death | Each year every person ages; a yearly chance of death rising with age; yellow fever and other events raise it for that year |
| Succession | The eldest son of age inherits; else the eldest daughter; a minor heir means the widow runs the house until he is of age; no heir means the house passes to kin by marriage, else it is sold off by the Crown |
| A new head | Keeps the house's books and its record with other houses. Gets his own temperament, an empty creed, and his father's lessons marked as inherited (he may drop them). For a model-driven house, the persona changes: same seat, new character |
| Marriage | A new kind of offer between two family houses: which child of each, and the dowry in pesos (paid by the bride's house). Accepted: the dowry moves, the two houses are kin |
| What kinship does | Shown in each house's record of the other. A child married into another house can inherit if the line fails, so a marriage can end in a merger. Nothing else is forced: whether kin get better prices or guild loyalty is the agents' choice |
| Briefing | One short "Your household" tab: the head's age, heirs, unmarried children, kin houses |
| Chronicle | Births, deaths, successions, betrothals, a widow taking the house, a line dying out |

**Decisions for Daniel**
1. **How many turns make a year?** With 12, a 30-turn run is two and a half years and almost nobody dies. With 4 (a turn is a season), 30 turns are seven and a half years and most runs see a death or a marriage. Recommendation: 4.
2. **May heads die during a run?** Recommendation: yes; it is the engine of the story. A model-driven house continues under its heir.
3. **Marriage as proposed** (dowry from the bride's house; inheritance through marriage, so mergers are possible)?
4. **Companies without families** — acceptable, or should every house be a family?
5. **Widows and daughters heading houses** when there is no son of age — as proposed?

Period customs here (dowry, widows running houses, inheritance) are from general knowledge and should be checked before they are presented as history in the game.

### 2026-12-02 (session 26) — B1 People and B2 Families, built

Decisions (Daniel): a year is **4 turns**; heads **may die**; **marriage as proposed**; **every house is a family**; widows and daughters as heads — **left for later**.

- **`c1600/systems/people.py`**: every house has a head (name, surname, age, temperament), usually a wife, and up to three children. Names and ages are drawn with the people's own dice, seeded from the run's seed, so the economy's random draws are untouched.
- **Each year** (4 turns): everyone ages; a chance of death by age (tripled in a year of yellow fever); births to wives of forty or under; a son under a steward comes of age.
- **Succession**: the eldest son of twenty or more; else the husband of a married daughter (the house then stands under his family, `held_by`); else the steward keeps the house until a son is of age; else a nephew arrives from Castile.
- **Marriage** is a new kind of offer by letter: `{"verb":"MARRY","son_of":<house giving the groom>,"dowry":<pesos>}`. Gates: both houses have an eligible son and daughter (18 and 15), different surnames, the dowry within half the bride's house's cash. Accepted: the dowry moves from the bride's house to the groom's, the bride moves to her husband's household, the houses are kin. Rule-driven houses answer by rule (a groom's house wants at least 5% of its cash; a bride's house pays at most 20% and wants a house not much poorer than itself).
- **For a model-driven house** a succession changes the character: the new head's temperament becomes the persona, the creed is cleared, the plan dropped, and the lessons are marked *(heredada)*. The succession wakes the house.
- **Briefing**: a "Your household" tab (head, wife, children, daughters married out, kin); marriage matches and the offer form appear only when the house has a child of age and another house has a match. The ledger marks a pair as kin.
- **Chronicle**: deaths, successions, births, marriages with their dowry.
- `turn_log["people"]`: `year`, `households`, `events`.
- Over three rule-driven runs of 30 turns: about 8 successions, 6 other deaths and 10 births per run across 39 houses. No marriages yet: rule-driven houses answer offers but do not make them.

**Not built / limits**
- A house inherited by a son-in-law keeps its own books and assets: the two houses are one family, not one firm. A true merger of assets is a separate piece of work (it changes who competes with whom).
- A new head does not change how a *rule-driven* house behaves; only model-driven houses take the new temperament.
- Rule-driven houses never propose a marriage.
- Mortality, birth and dowry figures are first guesses. Period customs are from general knowledge, to be checked.
- Tests: 52.

### 2026-12-02 — first live run with ledger, options, verified lessons and families (seed 1700, 30 turns, 0.65 USD)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, worth | 3,807 | 3,025 |
| Compañía de Algodón, worth | 4,443 | 5,076 |

- **The chronicle reads as a story.** Algodón offers Aguirre a guild at 30 and is refused; it turns to the Obraje and forms one at 26; Aguirre joins the turn after, breaks the floor three times and is expelled; Algodón talks the floor down to 20, then 18, breaks it itself and is expelled; the guild dissolves; both end at the legal minimum of 12. Around them: births, three successions, the Flota, Holy Week, a doubled alcabala.
- **The options table was obeyed — and it was short-sighted.** At turn 13 it showed hiring as the best move and Aguirre hired; at turn 14 it showed a 10% cut as the best move *even after the guild's fine* and Aguirre cut, breaking the floor. The table reckoned every move with rivals standing still, which is exactly the reasoning that produces a price war. Fixed: each price move is now reckoned twice, once with rivals holding and once with rivals answering in kind.
- **Lesson check confirmed a bad lesson.** Algodón's "idle hands → hire" was shown as supported 8 times of 9, because the house's worth was rising anyway. Fixed: "did well" now means worth grew more than the house's usual over three turns. The model also wrote the code words into its lessons ("CUANDO IDLE_HANDS HACER HIRE"); the prompt now says the tag is for the books only.
- **No marriage was proposed** by either model, and rule-driven houses do not propose.
- **Governor:** treasury 162 → 1,174; his lessons counsel restraint in spending. The audit at the end of his term (B5) is the designed remedy.
- **Cost:** 84 calls, 6,100 tokens in per call, 21 repairs. The "already warned" rule was not matching because warning texts carry figures; it now matches on the kind of warning.

### 2026-12-02 (session 27) — rule-house marriages, prompt trim, B5 residencia: built
- **Rule-driven houses seek marriages.** Once a year a rule house with a son of age may (35%) write to the richest house, not much poorer than itself, that has a daughter to marry, asking a dowry of 10% of that house's cash; the offer goes through the same gates and the recipient answers by rule or by model. Over 40 rule-driven turns: 1, 0 and 3 marriages on seeds 1700, 7 and 42.
- **Prompt trim** (largest scripted briefing, Compañía de Algodón: 5,630 → about 5,050 tokens before the new tabs): cast houses no longer get the raw house log, the per-good price lines that 'Margin' repeats, or the Hacienda's budget line in the news; the guild and petition tabs dropped the old text grammar; `DUMP` and guild proposals are listed for the main good only; partner lists are capped at four. Budget guard: 5,800.
- **Residencia** (`c1600/systems/residencia.py`, `turn_log["residencia"]`): every three years (12 turns) the Crown audits the Governor on six counts taken from the turn log — garrison paid (≥ 90% of the situado), guard kept (≥ 40% of full effect), contentment (≥ 0.50), the city not smaller, at most two failed houses, and a treasury between a quarter of a turn and three turns of his spending. Two failed counts remove him: a new Governor arrives with a name and a temperament. One failed count: confirmed with a reproach.
  - The Governor's briefing shows the six counts as they stand, turns left, and the last verdict. He is woken three turns before the audit and when it falls.
  - A model-driven Governor who is removed is replaced in the seat: creed and plan cleared, lessons marked as his predecessor's.
  - Rule-driven Governors on three seeds were confirmed each time, with a reproach for an idle treasury at the later audits.
- Tests: 54 (they now take close to three minutes; the projections are the cost).

### 2026-12-02 — live run with the audit, families and the two-sided options table (seed 1700, 30 turns, 0.57 USD)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, worth (cash) | 3,807 (3,632) | 5,231 (4,771) |
| Compañía de Algodón, worth (cash) | 4,443 (4,380) | 4,593 (2,599) |

- Aguirre +37% in worth. Algodón level in worth but with 240 pieces unsold (13 turns of sales), 83 hands, and far less cash than its rule-driven self: it raised its price six times running to 52.7 while its rivals stood near 21, then cut too slowly.
- The guild formed at 26 (Algodón and the Obraje, then Aguirre through the Obraje). Aguirre broke the floor three times and was expelled again: the two-sided options table did not stop it.
- Aguirre offered to buy cloth by letter from Bodega Castillo (refused): the first private deal attempted by a model.
- The Governor cut the alcabala to 2%, spent on sanitation and housing, and was confirmed at both audits (a reproach for discontent at the first). Treasury 162 → 738.
- **Fault:** every rule-driven house with a son of age asked the richest house in the city (Minas del Chocó) for a bride, every year, and was refused: dozens of lines in the chronicle. Fixed: a rule house now seeks a match among houses of like wealth, chosen by the people's dice, and does not ask again where it was refused. The chronicle now tells marriage offers and refusals as such. In a rule-driven check this gave several marriages per run.
- Repairs fell to 14 of 80 calls. Cost 0.57 USD.

### 2026-12-02 (night) — politics P1 (debt book) and P2 (favour, the Governor's powers): built

- Design and decisions: `docs/core/POLITICS_DESIGN.md` (decisions §1, what was built §9). New `c1600/systems/politics.py`, `tests/core/test_politics.py`; wiring in engine, verbs, briefing, relations, chronicle. 96 tests pass. Not committed.
- Debt: the rule loans moved onto one book. Houses can now lend and borrow by offer, repay, demand, forgive. A bankrupt borrower's debt is settled from its cash and goods, and the rest is written off.
- Favour: gifts (seen only by the two parties) put a house ahead on the Governor's docket (2 items a turn). A rule Governor grants a favourite's petitions, dismisses demands against it and grants it a trade licence. The Governor can grant and revoke licences, fine, seize, pardon and dismiss.
- Next: P3 Cabildo (one vote per house), P4 contraband and denunciation, P5 residencia integrity count; jail later.

### 2026-12-02 (night) — politics P3: the Cabildo, built

- `c1600/systems/cabildo.py`, `tests/core/test_cabildo.py`; tasa hook in `c1600/systems/market.py`. Eight seats elected every 4 turns (one vote per house); motions TASA / BREAK / NOMINATE, carried by majority, subject to the Governor's VETO; seats lost on bankruptcy, debt seizure, fine or guild expulsion. 104 tests pass. Not committed. Details: `docs/core/POLITICS_DESIGN.md` §10.
- Next: P4 contraband and denunciation, P5 residencia integrity count.

### 2026-12-02 (night) — politics P4 (contraband, denunciation) and P5 (residencia integrity count): built and committed

- `SMUGGLE`, `DENOUNCE`, the Governor's `INQUIRE`; officers catch landings less often for the Governor's favourites; a false denunciation costs the accuser. The residencia gains an integrity count (gifts and favours to givers). Tests in `tests/core/test_contraband_residencia.py`; 114 pass (one failure, `test_cast_house_is_asked_on_a_cadence...`, comes from fb85cb3 and is not ours). Details: `docs/core/POLITICS_DESIGN.md` §11.

### 2026-12-02 (session 28) — one order against three, the buildings table, the hire gate, skill of the hands

All live sheets: seeds 1700 and 7, two runs each, 30 turns, temperature 0.3, cast Aguirre, Algodón, Governor. Sheets in `scriptoutputs/eval_20261202_*.md`.

| Sheet | Hands half idle, turns (Aguirre / Algodón) | Same move repeated, decisions | Final clothing price | Gremio formed | Cost USD |
|---|---|---|---|---|---|
| 18:05 three orders, intel on | 8.2 / 21.0 | 7.8 / 8.8 | 17.6 / 16.5 | 1 of 4 | 1.71 |
| 19:27 one order | 12.2 / 17.0 | 6.0 / 7.0 | 16.7 / 17.3 | 0 of 4 | 1.58 |
| 20:18 buildings table, untested lessons, followed column | 10.0 / 19.2 | 8.8 / 9.0 | 14.0 / 13.2 | 1 of 4 | 1.83 |
| 21:10 hire gate (store only) | 11.8 / 16.0 | 11.0 / 9.8 | 18.9 / 18.7 | 0 of 4 | 1.78 |

- **One order per decision: rejected.** No less repetition, more unsold stock (a house cannot cut and restock in one decision), and no letters at all. `CEREBRO_MAX_ORDERS` and `agent_eval.py --max-orders` stay for measuring.
- **The repeated move is HIRE** (14 of 16 house-runs). The offered hire order named whichever building sorted last by name (the workshop); Algodón starved its workshop with 1 hand on the farm. Fixed: the briefing carries a table per building (hands, room, made, hands can make, each takes, input on hand, enough for) and a hire line per building. Algodón now staffs its mill.
- **Lessons** tried under three times in their situation are shown as `UNTESTED`; those the books contradict as `CONTRADICTED`. The options table's "rivals cut too" row counts how often a rival followed ("6 of your 8 cuts").
- **Hire gate.** A HIRE is refused where the input on hand does not feed the hands already there (`AGENT_HIRE_MIN_INPUT_COVER`). Run live it almost never fired: houses stock first, so the store looks full on the turn they hire. It now also reads three turns of books: hands that made under 80% of what they could get no company (`AGENT_HIRE_MIN_USE`, `AGENT_HIRE_USE_TURNS`). **Not yet run live** (the xAI weekly limit was reached).
- **Intel:** no house spied, made a claim or sold a report in 12 live runs.
- **Skill of the hands** (Daniel: "CK3 meets Virtonomics"; quality of goods 1-5 to follow). Built behind `SKILLS_ENABLED = False`: one skill 1-5 per building, start 2, a new hand comes in at 1.5, output +10% and wage +6% per level, learning per turn farm 0.03 / mill 0.05 / workshop 0.04. `tools/skill_effect.py` measures the city with it off and on (rules only, four seeds, 40 turns): workshop output -1.7%, farm +4.5%, skill ends 2.2 / 2.6 / 2.5, wage bill +3.8%, money -2.9% (more imports), contentment +4 points, no failed house. With a new hand at 1.0 rule houses never gained skill and workshop output fell 7%.
- **Still to do on skills:** a named maestro per building, tied to the families. (The skill column in the buildings table and quality 1-5 on goods that buyers pay for were built since: see below.) Switching skills on is Daniel's decision.
- **Housekeeping:** the brain's journal is set aside at 40 MB (three kept), so it no longer grows without limit.
- **Quality of goods (built, same switch).** A good's quality (1-5) is the skill level of the building that makes it; imports are plain (2). Buyers rank offers by price for the quality, 10% a level (`QUALITY_PREMIUM`), and the demand walk-down uses the same figure; the price paid is the price asked. With it, money in the city ends 1.7% lower than with skills off (2.9% without quality): better local goods take sales from plain imports. The buildings table shows `skill` and `quality` when skills are on.
- **Tests split.** `python -m pytest -m "not slow"` runs 113 tests in about a minute; the 14 long simulations are marked `slow` (`pytest.ini`). The whole suite takes about six minutes.

### 2026-12-02 (night) — options table faster, wake gate first step (T2)

- Options table: pickled snapshot, shared "change nothing" run, optional worker processes (`CEREBRO_OPTIONS_WORKERS`); same output, about half the time per house. Wake gate: check-in 8 turns, political events wake houses and the Governor. Stub-model run: 51 → 39 calls, 43 → 19 s. Tests in `tests/agents/test_options_and_wake.py`; 133 pass. Details: `docs/agents/TOKEN_ECONOMY.md` §7.

### 2026-12-07 — first live run from the server with a cast of eight (xAI), and what it showed
Run `logs/runs/20261207_133533_s1700_1586` (kept on Daniel's laptop, not in git): start 1586, seed 1700, 40 turns, seven
houses and the Governor, `grok-4.20-0309-non-reasoning`. 142 calls, none failed; 0.59 USD; 80 orders applied, 38 refused.
- **The server's brain had the text order only.** `spectate.brain()` set `on_action` and never called
  `agent_actions.wire`, so the run used the old path: one order a turn, no options table, no "Buildings:" line, no
  letters. Fixed: the server wires its brain as the tools do (`spectate._wire`). Checked offline on a server for 8
  turns; **not yet run with a model from the server.**
- **24 of the 38 refusals were one word.** Taller Moreau (a cotton mill) and Aserradero del Río (a sawmill) asked for
  hands in a "workshop" and were told "la casa no tiene workshop", 15 and 8 times; the sawmill's one FIRE was refused the
  same way while 419 boards lay unsold and its cash fell 1,103 -> 79. Fixed: where a house has one kind of works, the
  order goes to it; otherwise the refusal names the kinds it has. The prompt's rule no longer says "one workshop".
- **A ruin took orders.** Obraje de Getsemaní's only workshop was razed. It ordered HIRE 6 eight times, was told
  "0 -> 6" each time and never had a hand; it was never told the building was a ruin. Fixed: HIRE into a ruin is
  refused and names REBUILD.
- **Control run, and a second live run** (`20261207_142358`, same seed and cast, 0.63 USD, 51 refusals of which 34 were
  the same word). The same city played 40 turns with no model and no agent orders: the seven cast houses end with
  17,316 pesos between them on rules alone and 17,464 with agents. Casa Aguirre is 5,250 up on its rule-run self and
  the other six about 5,100 down. The largest cause is that the rules repair and rebuild for a rule house and stand
  aside for a cast house (`obras.py`), and on the text path the agent was not told its building's condition: four of
  the seven repaired or rebuilt in the control run, none in the live run. The city bought about 150 boards in 40
  turns and half the cane found no buyer in either run.
- **A cast house's hands are now its agent's.** The building's own rule hired for a cast house until an order of its
  own passed (a bakery 3 -> 21 hands with no hire order, the control run kept 6). `agent_actions.hold_cast_hands`,
  called from `expire`, holds each of a cast house's works at the hands it has; an empty works still takes its first
  crew by the rule. Daniel, 2026-12-07: "fix the rule hiring". Pricing stays the rule's until the agent orders a price.
- **What the hold costs** (QA's probe, 2026-12-07; the seven cast houses, 40 turns, no orders given at all): 10,037
  pesos between them with their hands held against 19,315 with the rule hiring. A cast house whose agent never hires
  stays at its first crew. Open for Daniel: hold from the start (as built), or only after the agent's first HIRE or
  FIRE.
- **Third live run, on the typed path** (`20261207_160801`, same seed and cast, 0.88 USD): 208 orders applied, 15
  refused; the seven cast houses end with 18,363 pesos. Two losses were the agents' own hiring: Cañaveral de Ríos
  took its estate from 20 to 70 hands while half its cane found no buyer, and Aserradero del Río went from 3 to 23 hands
  and ended with 474 boards unsold. Now gated: HIRE is refused, and not offered, while the works' own good lies unsold in the
  house's store at more than `config.AGENT_HIRE_GLUT_TURNS` (4) turns of what it sells
  (`agent_actions.unsold_glut`). Replayed on that run's log, the gate refuses the cane hires at turns 4, 6, 9 and 14
  and the sawmill's from turn 14. Not yet seen in a live run.
- **Pace.** In that run the brain missed 13 of 40 turns (`run.json`): at the page's 12 seconds a turn, a turn ends before
  the answer for it arrives. `play_server.py --speed N` opens the page at N seconds a turn and
  `tools/live_run.ps1` asks for 25 (`-Speed`). Not yet measured at 25.
- **Fourth live run** (`20261208_095054`, same seed and cast, `main` at `b3c6d25`, 1.03 USD, 3.1 USD per 100
  live turns, 2.6 per 100 turns played): 214 orders applied, 21 refused; the brain missed 6 of 40 turns at 25 seconds a turn (13 at 12); the seven
  cast houses end with 22,393 pesos (18,363 the run before). The cane estate, with no HIRE offered, dismissed hands
  (20 to 12) and ends with 3,014 pesos against 690; the sawmill 178 against -145. Taller Moreau cut its cloth
  price six times, cloth fell from 16 to 5.0 and its buyers kept the difference (Moreau 2,634 against 5,396,
  Casa Aguirre 10,354 against 7,096). The wall: 0 of 24, no auction opened.
- **A rebuilding quote now names the material that is short.** Obraje de Getsemaní ordered its workshop in stone
  at turn 2, was told "4 vueltas", and the work was done at turn 32: every stone work in the city shared the same
  lime. Where other houses' open works want more of a material than the city has on hand (its makers' stores and
  the town's reserve), the REBUILD and REPAIR lines and the order's answer now say so, with the two figures
  (`agent_actions.materials_queue`). The house's own store is taken off its need and its own open works added to
  it. No count of turns is given, and no place in a line: the market shares building materials among equal bids.
  A first version reckoned turns from what the makers had made of late; QA found it said "over 40" in a city that
  had not burned, where an idle kiln makes lime as soon as it is asked and the work takes 4 turns
  (`docs/archive/reviews/2026-12/2026-12-08_c16-qa_rebuild-quote.md` and its re-check). Not yet seen in a live run.
- **Open, for the memory work, not patched** (Daniel, 2026-12-08: memory work for the agent as a whole, not a line
  added for each defect found): Casa Aguirre sent "HIRE 1 workshop" on six decisions running, each refused (four for want
  of cloth, one for unsold stock, one for idle hands), with the refusal in its books each time; Taller Moreau cut its price six times with the books saying
  the price had moved one way several times. The agent is shown what happened and does not act on it.
- **Memory, second version: designed, ruled, M0 and M1 built** (2026-12-08; `AGENT_MEMORY_DESIGN.md`, ruling A22).
  A run's agents are scored on five measures from its saved memory (`agent_eval.py --score-run`); the orders tab
  is one line a kind of order with the refusal's reason whole; margin per piece is kept turn by turn. Undertakings
  and blockers (M2) and lessons by relevance (M3) are not built. Not yet seen in a live run.
- **Buildings by their own name** (2026-12-08, ruling A23, branch `building-names`): a house's briefing, the gates'
  answers and the order as memory keeps it say telar, trapiche, sastrería, cantera (`resources.PLACE_ES`), and an
  order may name a building so, with or without its accents; farm, mill and workshop are still accepted, and a typed order is kept under the name (a text order is kept as written). A typed order naming a building that does not exist is refused. A name
  picks the building where a house has two of one stage. A name the house does not have goes to the works of that
  stage, or to its only works, and the answer says which. Not seen in a live run. The spectator page and the
  player's page are not changed.
- **Open, the wall** (`docs/archive/reviews/2026-12/2026-12-08_c16-tracer_wall-never-starts.md`): a stretch is cried only when the
  treasury holds its ceiling plus `MURALLA_TREASURY_FLOOR`; the cast Governor kept tax at 3% and spent every line,
  so the treasury stood at 96 at turn 20 against 536 by the rule. Rule-only, the 1586 city first cries a stretch at
  turn 53 to 58. Daniel, 2026-12-08: the wall should come through the Cabildo, not a line in the Governor's
  briefing. Not designed.
- Open on the glut check (QA, 2026-12-08): a sale by letter and the Crown's buying of wall material are not in
  `sold_last_turn`, so a house that sells that way counts as selling nothing; a house with several works may still
  hire in its farm and mill while its last good piles up (the feed exemption); the rule's own check
  (`staffing_cap`) measures stock against what the hands make and spares farms, and the player's route has none
  (rulings A3, A4 not built).
- Open, not changed: Compañía de Algodón set its cloth ceiling under the market 12 times and got none; the
  Governor's first garrison order (800) was cut to the run's top (750); English words in the voice ("timber_log");
  a redirected HIRE or FIRE is recorded under the kind of works asked for, not the one used; a hold outlives a
  house's place in the cast.

### 2026-12-08 — fourth live run (hire-glut gate), and the Cabildo reworked from it
Run `logs/runs/20261208_095054_s1700_1586` (Daniel's laptop, not in git): `main` at `b3c6d25`, start 1586, seed 1700, 40 turns,
seven houses and the Governor, `grok-4.20-0309-non-reasoning`, 25 seconds a turn. 146 calls, none failed; 1.03 USD.
- **Pace.** The brain missed 6 of 40 turns at 25 seconds a turn (13 of 40 at 12 seconds, 2026-12-07).
- **Orders.** 214 applied, 21 refused; 19 of the refusals were HIRE at the means gate (input cover, hands under use, and
  once the glut: "hay 115 de ropa sin vender y la casa vende 18 por vuelta"). The glut gate is now seen live.
- **Guild.** Clothing: proposed at turn 13 by the Obraje, formed with Casa Aguirre at 14, five breaches, the Obraje
  expelled at turn 40, dissolved. Compañía de Algodón refused the offer.
- **Memory.** Every cast member held a plan, a creed (one house had none in the third run) and 1-3 lessons; 6 lessons
  were refused by the books. Forecasts of the cheapest rival: 30 right of 56 over the five houses that have one.
- **Who you deal with** was nearly empty: Casa Aguirre had one pair on its record at turn 40 and Compañía de Algodón
  two. No SAY letter, no gift, no petition, no spying from the cast.
- **The Cabildo ran on rule houses alone**: no cast house stood, voted or moved in 40 turns; one house took 28-31
  votes at every election; the council fell from 8 seats to 6; 5 of 7 motions vanished at an election. Causes and
  the changes made are in `docs/core/POLITICS_DESIGN.md` §12 (branch `cabildo-work`). Not yet run with a model.
- **Wants and ledgers, the same day and branch.** The brain's GOAL rule no longer says worth alone counts: every head has
  two traits and a want, every house is counted in Mando, Honra and Sombra by the engine, and a model-played house is
  shown both (`GAME_CONCEPT.md` §19, `POLITICS_DESIGN.md` §13). Answer 3 of `GAME_CONCEPT.md` §17 is thereby built
  city-wide. Its effect on how the agents play is not measured: no live run yet.
- **Honra in the vote and the city's petition, the same day and branch.** A rule voter with no tie votes for an
  honoured name, a mover's Honra counts toward a neutral councillor's AYE, and the Cabildo may send the city's own
  petition to the Governor (verb `RESOLVE`, heard first; a rule Governor grants it for eight turns if his chest bears
  it). Measured in rule runs only: `POLITICS_DESIGN.md` §14.

### 2026-12-08 (evening) — fifth and sixth live runs: 40 turns, then the first full game of 100
Runs `20261208_173435_s1700_1586` (40 turns, 2.92 USD) and `20261208_194433_s1700_1586` (100 turns, 6.30 USD), both on
`main` at `b47e923` with seven houses and the Governor. The review by cause, with rule-only runs of the same seed beside
them, is `RUN_REVIEW_2026-12-08.md`. In short:
- **It runs.** 100 turns unattended (`tools/full_run.ps1`): 701 calls, none failed, no cast turn missed, 1,565 orders
  carried out and 58 refused.
- **Three markets ended on the price bounds.** Bread at its ceiling of 49 (one baker, 49,206 pesos); clothing and sawn
  timber at their floors. Without the baker the six model houses hold half what rule houses hold on the same seed.
- **Cost.** 115 of 498 decisions were prompted by the election reminder, 73 by that alone; 128 first answers were asked
  again.
- **The wall:** 2 of 24 stretches in 100 turns.
- **Proposed, not built:** a brake on a necessity's price through the Cabildo; votes and gifts that do not each cost a
  call; the blockers step (M2) so a house at the floor stops cutting.
