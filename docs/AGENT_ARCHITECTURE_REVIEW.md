# Agent system — architecture review (2026-12-02)

Scope: the code that lets a model run a house or the Governor — `c1600/brain/cerebro_cartagena.py` (1,568 lines), `c1600/brain/house_memory.py` (582), `c1600/orders/agent_actions.py` (661), `c1600/systems/gremios.py`, `c1600/systems/petitions.py`, `tools/agent_trial.py`. Question asked: is this a foundation that can be maintained and scaled, and how should agents and the engine talk to each other.

Short answer: the **control side is sound** (one verb table, gates, decision record, engine-written facts). The **interface side is still El Cid's**: prose in, prose out, parsed by regular expressions, assembled in one large file. That is what limits maintenance, scale and agent-to-agent communication.

## 1. What is sound and should be kept

| Part | Why it holds |
|---|---|
| One verb table (`agent_actions.VERBS`) | Prompt grammar, ontology and standing are generated from it |
| Gate chain and `apply()` | Every order, from rule house, model or Governor, passes shape, standing, legality, means, rate |
| Decision record (`logs/decisions.jsonl`) | Every order with its gate result, seed and scenario |
| Facts and opinions kept apart | Engine writes the books; the agent writes plan, lessons, creed |
| One call per agent, wake reasons, budget stop, missed call = HOLD | Cost and failure are bounded |
| 38 tests, including "the brain has no path to the simulation but `on_action`" | |

## 2. Findings, most important first

### F1. The output contract is prose
The model answers with a text block (`PLAN / AVOID / ACTION / EXPECT / MOOD / VOICE`) that one regular expression splits, and the `ACTION` line is a second small language that another set of regular expressions parses.
- Each new field or verb means new prompt wording, a new regex branch and new tests for typos, bold markers, aliases and language. Today's fixes of this kind: `**KEEP`, `BUY` read as "buy more", EXPECT reasons in English, creed with asterisks.
- A malformed order is indistinguishable from a deliberate one until the parser fails.
- One order per call is built into the format; a house cannot hire and reprice in one decision.
- All three providers in use can enforce a JSON schema on the answer (xAI documents `response_format: json_schema` and strict tool arguments). We use none of it.

### F2. A verb is defined in five places
Adding `GREMIO` touched: the `VERBS` entry, a parser branch, an executor branch, hand-written explanation lines in the prompt, and the Spanish result messages; `c1600/systems/gremios.py` holds the rules but not its own orders. The table is the single source for names only.

### F3. The input contract is a string
The briefing is built by some 250 `lines.append(...)` calls with `if governing:` branches. Facts reach the model as English sentences produced by helper functions (`_price_desc`, `_economics`, `tabs()`).
- The same fact is formatted in several places (rival prices in `_economics`, in `_brief_cast`, in `rivals_tab`).
- Nothing structured is kept of what the agent was shown, so a decision cannot be replayed or diffed except by reading the journal text.
- A second kind of actor needed a subclass (`OfficeMemory`) and branches in four functions. A third (Cabildo seat, merchant, bishop) will need the same again.

### F4. Agents cannot talk to each other
All interaction is indirect: posted prices, gremio state, petitions. There is no message, offer, promise or refusal between two houses. Elections, gifts, deals and cartel discipline all need one. It is also the plain reason no gremio has formed in three live runs: a house can only propose into the void and learn the answer turns later.

### F5. Process-wide state
`_overrides`, `PERSISTENT_HOUSES`, `last_decision` and the decisions file path are module globals; the trial tool reloads the module to reset them. One simulation per process, and a hazard for the multiplayer target.

### F6. Memory does not persist and is not typed
`HouseMemory` has `to_dict` but no load: a restarted server forgets every plan, lesson and creed. Rows are free dictionaries. Lessons are not checked against the books (today: "idle for want of cloth → hire", written three times). Everything a house remembers is sent on every call; nothing is retrieved by relevance.

### F7. Runtime
Calls run one after another on one thread, with no retry or backoff. Measured today: about 3,600 tokens in per call, 44 calls and 0.35 USD for 30 turns with three agents. The same cadence for all 38 houses is about 12 times that per 30 turns, and each turn waits for every call in sequence. No use of a cheaper model for routine turns or of provider-side caching of the fixed part of the prompt (the prompt is ordered for it).

### F8. No evaluation harness
Every judgement this week came from one seed, read by eye, and about ten prompt changes were made today on single runs. There is no fixed set of scenarios and seeds, no score sheet, no prompt version on the decision record, and no replay.

### F9. Two paths around the gates
The old game screen's `/directives` route and the human player's endpoints write the levers directly.

### F10. Two languages in one prompt
English briefing, Spanish output, with a glossary rule to stop leakage. It works; it is a standing source of small faults.

## 3. Target shape

```
engine ── turn_log ──► Observation (typed, per role) ──► renderer ──► model
                                                                     │  JSON, schema-enforced
simulation ◄── gates ◄── Orders [typed] ◄── Decision ◄────────────────┘
                              ▲                 │ messages [typed]
                              │                 ▼
                         verb registry      message bus ──► other agents' inboxes
```

1. **Verb registry.** One object per verb: name, who may use it, typed parameters, its gates, its executor, its one-line description, its Spanish label. Feature modules register their own (`c1600/systems/gremios.py` owns `GREMIO/JOIN/LEAVE`). Prompt text, JSON schema, ontology and tests are generated from it.
2. **Typed decision.** The model returns JSON checked by the provider against a schema built from the registry:
   ```json
   {"plan": "KEEP", "orders": [{"verb": "HIRE", "n": 6, "where": "workshop"},
                               {"verb": "PRICE", "good": "clothing", "pct": -5}],
    "expect": {"rival": "Compañía de Algodón", "move": "HOLD"},
    "messages": [{"to": "Compañía de Algodón", "kind": "OFFER", "terms": {"verb": "GREMIO", "good": "clothing", "floor": 30}}],
    "mood": "calculador", "say": "…"}
   ```
   Several orders per decision (capped). The text parser stays only as the fallback for a provider without schemas.
3. **Role profiles.** House, Governor, later Cabildo seat: each a declaration of its verbs, its observation builder, its rules, its register, its memory fields and its wake rules. No `if governing`.
4. **Typed observation.** What an agent is shown is a data object first (books, rivals, guild, inbox, own memory), saved with the decision, and rendered to text by one renderer. The spectator view and replay read the same object.
5. **Message bus.** Typed messages between agents — offer, accept, reject, inform — whose terms are orders the engine can check, plus an optional line of free speech that is recorded and treated as data. Inbox as a memory tab; rate limits; a new message is a wake reason. Gremio proposals and petitions become two message kinds instead of two special cases.
6. **Session state and persistence.** Overrides, cast and decision log live on the simulation session; memory saves and loads with the run.
7. **Evaluation harness.** Fixed scenarios × seeds × opponents (rules, scripted policy, model), one score sheet (wealth against the rule baseline, valid-order rate, verbs used, forecast accuracy, cost), prompt and schema version on every decision, replay of a recorded run without the model.
8. **Runtime.** Calls in parallel with a cap, retry with backoff, a cheap model for routine turns and a stronger one for reflection and negotiation.

## 4. Order of work proposed

| Step | What | Why this place |
|---|---|---|
| 1 | Verb registry + typed JSON decision (F1, F2) | Everything else writes or reads orders; removes the parsing class of bug |
| 2 | Evaluation harness, small (F8) | So the next changes are judged on several seeds, not one run |
| 3 | Role profiles + typed observation (F3) | Makes the next actor cheap; needed before messages |
| 4 | Message bus (F4) | The foundation for gremio talks, elections, gifts, deals |
| 5 | Session state + memory persistence (F5, F6) | Needed for a long-running, multi-player server |
| 6 | Runtime (F7) | When the cast grows past a handful |

Each step keeps the tests green and the current trial command working. Steps 1 and 2 are a day's work each; 3 and 4 are larger.

## 5. Decisions needed

1. Approve the order above, or put messages (step 4) earlier.
2. Several orders per decision: how many (suggest 3)?
3. May the brain take a dependency (for example `pydantic` for schemas), or stay standard-library only as now?
4. Language: keep English briefing with Spanish speech, or brief in Spanish.

## 6. The agent as a flow: where tooling, ontology and guardrails can do more (added 2026-12-02)

One decision is a pipeline, and only one stage of it needs a model:

```
wake ─► observe ─► options ─► DECIDE (model) ─► check ─► execute ─► record ─► speak ─► reflect
 code     code       code                        code      code       code     model+lint  model+check
```

Today the model is asked to do work that belongs to the stages around it. Evidence from today's runs, and what would take it over:

| Seen in the runs | Stage that should own it | Mechanism |
|---|---|---|
| Wrong arithmetic in speech ("33" for a price set at 25.7; "9 reales") | speak | The model writes speech with slots; the engine fills every number from the executed order |
| Orders that were bound to be trimmed or refused (housing 80, cut to 40, three times) | options | A **preview** tool: the gates run dry and return what would happen, before the order is spent |
| Orders for things the agent cannot do or does not have | decide | **Per-agent schema**: the JSON schema's choices are narrowed, from the ontology, to this agent's goods, buildings and open matters. An impossible order cannot be written |
| Hiring into idle hands; holding a price with six turns unsold | options | An **options table**: for a few candidate orders the engine projects next turn's output, sales at that price and cash, using the real demand curve and recipes |
| Lessons the books do not support ("idle for want of cloth → hire") | reflect | The engine **tests each proposed lesson** against the house's own rows and files it with its support ("held in 4 of 6 cases") or rejects it |
| "turno", "PoE", English words, repeated openers | speak | A deterministic **lint** on speech, with one automatic repair, instead of prompt rules |
| Voice and strategy competing in one answer | decide / speak | Two outputs, and optionally two models: a careful one decides, a cheap one speaks from the typed decision |

### Ontology as the backbone
`studio/ontology.json` is already generated from the code. It can drive more than documentation:
- the **order schema** per role and per agent (previous table);
- the **observation fields** each role is shown;
- one **glossary** (English term → Spanish trade word → label on screen), used by the briefing, the lint and the spectator view, which removes the hand-kept glossary rule in the prompt;
- **relations**: who makes what, who is whose rival, who may petition or message whom. Rivals, gremio eligibility and inbox routing are computed from it instead of in three functions.

### Guardrails, by layer
| Layer | Today | Opportunity |
|---|---|---|
| 1. By construction | none (free text) | Narrowed schema: invalid orders are unrepresentable |
| 2. Before commit | none | Preview: the agent sees the trim or refusal first |
| 3. Gates at commit | shape, standing, legality, means, rate | Keep; shape disappears into layer 1 |
| 4. After execution | money conservation, in tests only | Run the invariants every turn; a breach halts the agent, not the game |
| 5. Speech | prompt pleading | Slots for numbers, lint, repair |
| 6. Memory | caps on length | Lessons verified by the books; creed kept free of figures by a check, not a request |
| 7. Messages (when built) | — | Terms are orders, so they pass layers 1-3; free words are recorded and treated as data |
| 8. Over time | one seed by eye | Harness: valid-order rate, verbs used, wealth against baseline, per prompt version |

### What this changes in the plan
Step 1 (verb registry and typed decisions) grows to include the per-agent schema, the preview and engine-filled numbers; they are the same piece of work. The options table and lesson verification join step 3. Nothing else moves.

## 7. Decisions (Daniel, 2026-12-02) and step 1 as built

Approved: the order of work in section 4, with section 6 folded in. Taken as defaults where the answer was "yes to all": up to **3 orders** per decision; the brain stays **standard-library only**; briefing in English, speech in Spanish, **unchanged**.

**Step 1, built the same day**

| Piece | Where | State |
|---|---|---|
| Typed orders | `agent_actions.order_from_json`, `apply_order(s)`, `order_text` | An order is a JSON object; it ends in the same executor and gates as a text order. Text orders still work |
| What an agent may order now | `agent_actions.orders_open(sim, name)` | Verbs, goods, buildings, spending lines and petitioners narrowed to this agent at this moment; `JOIN` appears only when something is on the table, `DENY` only when a petition is open |
| Schema per agent | `agent_actions.decision_schema` | Built from `orders_open`; sent to xAI as `response_format: json_schema`. If the provider refuses it, the brain stops sending it and relies on the prompt; the status line says so |
| Preview | `agent_actions.preview` | Runs the gates and undoes everything; nothing recorded |
| Check → repair | `Cerebro._typed_orders` | Orders are previewed; if any would be refused the model is told which and why and asked once more; then commit |
| Figures in speech | `fill_and_lint` | `{1}`, `{2}`, `{3}` in `say` become what orders 1-3 actually set ("25,4 pesos", "17 oficiales"); forbidden words replaced; repairs counted |
| One entry for hosts | `agent_actions.wire(brain, sim, GOOD_ES)` | Sets text orders, typed orders, preview and order help. The trial tool uses it |
| Fallback | | A reply that is not the JSON object is read by the old text parser; a host that only sets `on_action` keeps the old format |

Tests: 40, two new (narrowing, preview leaves no trace, three-order cap; a cast agent answering in JSON, repaired once, figures filled in).

**Not done in step 1**
- The verb table still has hand-written parser and executor branches; `orders_open` and `order_from_json` are new single places for the typed path, but a verb is not yet one object that feature modules register. Finish with step 3.
- The Gremio and petition tabs still quote the old text grammar beside the new JSON examples.
- Not seen against the live xAI API: whether it accepts this schema (nullable enums, nested petition object) is unknown until a run.
- ~~`c1600/server/spectate.py` (art session's file) still sets only `on_action`, so the stream keeps the text format until it calls `agent_actions.wire`.~~ Done 2026-12-07 (branch `briefing-targets`): `spectate.brain()` calls `agent_actions.wire` with the step lock, and with no cast the turn's speakers answer in one typed, shared answer (`agent_actions.shared_help`).

## 8. Steps 2 and 4, built (2026-12-02)

Daniel approved both, with the message bus pulled ahead of step 3.

### Step 2 — evaluation harness: `tools/agent_eval.py`
- Runs a cast on several seeds and the rule-driven city on the same seeds; writes `scriptoutputs/eval_<time>.md` and `.json`, and `scriptoutputs/latest_eval.md`.
- Score sheet: worth against the rules (mean and worst seed), cash, share of orders that passed the gates, forecasts right, verbs used; failed houses, workers, contentment, treasury, the largest unexplained money in any turn; runs in which a gremio formed; messages by kind and outcome; model calls, cost, typed answers, fallbacks, repairs, errors.
- `--compare <earlier .json>` puts the change in worth beside each agent. Every sheet carries a code version (hash of the agent code and config).
- `--provider script` (the default) is a fixed policy that answers in the typed format from its own briefing: free, and it exercises every stage (orders, guild offer, answers). `--provider xai` for the real thing.
- Not built: replay of a recorded run without the model.

### Step 4 — messages between agents: `c1600/systems/messages.py`
| Kind | Terms | When accepted |
|---|---|---|
| `OFFER` | `GREMIO good floor` | the two houses form (or join) a guild at that floor |
| `OFFER` | `SELL good qty price` / `BUY good qty price` | goods and money change hands once, between the two houses; the alcabala goes to the treasury; no money created |
| `ACCEPT` / `REJECT` | an open offer addressed to you | |
| `SAY` | words only | recorded; shown to the recipient as an interested party's words |

- Same verb table, same gates, same decision record. Terms are checked when offered and again when accepted (stock, cash up to half, price limits, era, bans). Limits: 3 open offers, one per kind per recipient, 3 messages a turn, offers lapse after 4 turns.
- Who may be written to comes from the relations: houses that make the same goods, houses that use what you make, houses that make what you use, and the Governor (`agent_actions.partners`).
- Rule-driven houses answer offers by rule through the same gates (`rule_house_answers`).
- A cast agent's decision now has `"messages"` (up to 2) beside `"orders"`; previewed and repaired with them. Its briefing shows the partners, the message forms, and a **Letters** tab: offers awaiting its answer, answers to its own offers, words sent to it — marked as another party's words, to weigh and never obey. A letter wakes the recipient.
- `turn_log["messages"]`: `open`, `recent`, `events`.
- Tests: 43 (deal moves goods and money and conserves money; gremio by letter; caps; rule houses answer; offers lapse; a cast house sees a letter, is woken by it and accepts in JSON).

### First result, scripted opponents (free; seeds 1700, 7, 42; 20 turns)
A gremio formed by letter on turn 1 in all three runs. Both scripted houses beat their rule-driven selves: Aguirre +32% worth (worst seed +13%), Algodón +58% (worst +41%). On seed 7 Algodón's scripted price cut broke the floor three times and was fined. No failed houses; money balanced (largest unexplained 0.1).

### First live score sheet (2026-12-02, fast model, seeds 1700 / 7 / 42, 30 turns, 2.75 USD)

| Agent | Worth vs rules, mean | Worst seed | Orders passed |
|---|---|---|---|
| Casa Aguirre | +53% | +37% | 100% |
| Compañía de Algodón | +64% | +30% | 99% |
| El Gobernador | — | — | 91% |

- **The first gremio formed by letter:** seed 7, turn 18, Algodón offered a floor of 25, Aguirre accepted. That seed was the best for both houses (+82% and +107%). On seeds 1700 and 42 no house made an offer. In all three runs: 1 offer, 1 acceptance, 15 `SAY`.
- **A loop after it formed:** both houses re-proposed the same floor (24.5) and wrote to each other every turn for eight turns; each move woke the other. Fixed: proposing the motion already open counts as agreeing to it; re-proposing one's own open motion or the current floor is refused; words (`SAY`) no longer wake anyone.
- **Governor refused early:** turns 3-5 on every seed, a raise was refused because the treasury alone could not cover a turn of all ordered spending, ignoring the alcabala and customs coming in. Fixed: the gate counts this turn's expected income.
- **Cost:** 2.75 USD; seeds 1700 and 7 reached the 1.00 limit before turn 30. 213 calls, about 5,300 tokens in per call, and **58 repairs** (30% of answers): most for trimmed `STOCK` levels. Fixed: a trimmed order no longer earns a repair; refusals and serious warnings still do.
- City: no failed houses, money balanced, treasury averaged 142 at the end (spent, not hoarded), contentment 0.66.
- One malformed order (`PRICE` with `pct: null`): the flat schema cannot require a field for one verb only.

### Second live score sheet (2026-12-02 13:05; loop and repair fixes; 2.84 USD)

| Agent | Worth vs rules, mean | Change | Worst seed |
|---|---|---|---|
| Casa Aguirre | +30% | -23 | +0.1% (seed 42) |
| Compañía de Algodón | +58% | -6 | +30% |

**The politics came alive.** Gremios formed by letter on two of three seeds (turns 4 and 5). 18 offers (15 guild, 3 cloth purchases), 5 accepted, 13 rejected; 22 letters of words.

**A cartel game with cheating and retaliation, played by the model:**
- Seed 42: Algodón offered 30, Aguirre refused and counter-offered 27; formed at 27 on turn 5. From turn 9 Aguirre priced under the floor four times while Algodón kept offering higher floors (28, 29, 32, 34). Aguirre was fined three times and expelled at turn 14; it then sold at 16-20 for the rest of the run and ended level with its rule-driven self. Algodón ended +56%.
- Seed 7: formed at 28 on turn 4, floor raised to 30. Aguirre broke it at turn 12; Algodón **left the guild the next turn**. Re-formed at 26 on turn 14; both broke it; Algodón expelled at turn 19.
- In both, the house that cheated first did worst. The fine and expulsion rules are biting.

**Faults and fixes**
- After an expulsion both houses kept proposing guilds to a partner who could not join (refused every turn, turns 14-19). Fixed: guild orders and guild offers are only shown when another maker could actually join.
- 68 repairs (32% of calls): the breach warning sent each deliberate cut back for a second call. Fixed: only likely mistakes earn a repair (input cap below the market, too little input for the hands); a deliberate breach does not.
- The sheet now shows the turn at which each seed reached its budget (seeds 7 and 42 reached 1.00 USD).
- Aguirre accepted a higher floor (29) on the same turn it cut to 20. Model incoherence; the result line told it so. Left as is.

### Third live score sheet (2026-12-02 13:40; fewer repairs; 2.62 USD)

| Agent | Worth vs rules, mean | Change | Worst seed |
|---|---|---|---|
| Casa Aguirre | +16% | -14 | -19% (seed 1700) |
| Compañía de Algodón | +36% | -22 | +27% |

- Every seed reached turn 30 inside the budget (203 calls; repairs 47, down from 68).
- Gremios formed on two seeds, but late (turns 20 and 22) and low (floors 22 and 18, later 15.3), after a price war had already taken clothing to 12-19. Seed 1700: Aguirre cut every few turns from 31.7 to the legal floor of 12 by turn 19 and ended 19% below its rule-driven self.
- **The same seed swings more between runs than between versions.** Aguirre on seed 1700: +79% in the previous sheet, -19% in this one; on seed 42: +0.1%, then +29%. Nothing in the last change touches pricing. One run per seed cannot tell a 20-point effect from noise.
- After the gremio formed, both houses again sent each other offers of the floor already in force and accepted them (a no-op, every turn). Fixed: such an offer is refused.
- The Governor re-sent `TAX 4%` while the rate was already 4% (14 tax orders on seed 7). Harmless; left.

**Changes to the harness:** `--repeats N` runs each seed N times and the sheet shows the spread (standard deviation and worst/best run); `--temperature T` sets the model's sampling temperature (`CEREBRO_TEMPERATURE`). The simulation itself is deterministic (scripted repeats give a spread of 0), so all the spread is the model's.
