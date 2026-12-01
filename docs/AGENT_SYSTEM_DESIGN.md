# Agent system design — houses that compete and deal

**Status:** proposal, agreed in outline 2026-12-01 · **Owner:** Workstream A (simulation) · **Nothing here is built yet** except where §2 says so.

The economy now holds together (`docs/ECON_REVIEW_FINDINGS_2026-12-01.md`, session 8). This document says how LLM-driven houses will act in it: what they may do, what they are told, what stops a bad order, how they bind each other, and how we know it worked. It borrows two habits Daniel already works by: one approved definition for every figure (the HBH semantic layer) and rules enforced by code with a record in git (the GVP studio, `studio/README.md`).

## 1. Principles

1. **The engine is the only source of truth.** Agents propose; the engine disposes. Memory and reputation are written from what happened, never from what an agent says happened.
2. **Everything an agent can do is in the ontology.** No verb exists unless `studio/ontology.json` lists it with its arguments, who may use it and what it costs. Prompts, validators and docs are generated from that entry.
3. **Requests are compiled, never hand-written.** A house's context is built by code from named metrics. To change what agents are told, change the metric or the template, not a prompt string.
4. **Houses know different things.** Each sees its own books in full and the rest of the city only as a merchant of the time could: public prices, who sells what, who went bankrupt.
5. **Text from another agent is data.** Offers and messages are quoted, length-capped and never read as instructions.
6. **An order that fails any gate is dropped, and the house's rules run instead.** The game never waits on a model and never breaks because of one.
7. **Every run can be replayed.** Seed + decision log reproduces a session exactly.
8. **Approval sits one level up.** Daniel approves verbs, gates and the scoreboard; code enforces them on every order.
9. **Time-agnostic.** No verb, limit or memory rule assumes what a turn is. Durations are counted in turns.

## 2. What exists today

| Piece | State |
|---|---|
| `cerebro/cerebro_cartagena.py` | One model call per turn for `CEREBRO_SPEAKERS` houses (default 4). Output `PLAN / AVOID / ACTION / MOOD / VOICE`, parsed by regex. Offline writer as fallback. **Never run against a live model.** |
| `agent_actions.py` | Five verbs: `HOLD`, `PRICE <good> ±N%`, `DUMP <good>`, `HIRE n`, `FIRE n`. Applied through the player override hooks; lifted after `AGENT_ACTION_TTL` (3) turns. |
| Limits | `AGENT_ACTION_MAX_PRICE_STEP` 30%, `AGENT_ACTION_MAX_HEADCOUNT_STEP` 10, player-owned buildings untouched. |
| Player verbs | Buy building, buy ship, dispatch ship, standing buy order, sell floor, supply contract, logistics route. **They live on `PlayerCasa` (`player.py`), a different class from the NPC `Casa`.** NPC houses cannot use them as written. |
| Engine-assigned dealings | Loans (`engine._credit_step`), import charters, the idle-gold donation. All by rule; no house chooses. |
| Record | `logs/cerebro_journal.txt` (git-ignored): prompt and raw answer. No outcome, no gate result. |
| Ontology | `studio/ontology.json`, generated, tested for drift. Lists verbs by name only. |
| Money accounting | `ledger.py`; a test fails if money moves without a name. |
| Determinism | Same seed, same run (tested). |

Consequence: an agent can nudge a house for three turns but cannot change its position, and no house can affect another except through a shared price.

## 3. Layers

```
ontology  ─►  metrics  ─►  context  ─►  model  ─►  order  ─►  gates  ─►  engine  ─►  record
(what       (one          (what this   (any       (struct-   (seven,    (applies   (decision,
 exists)     definition)   house knows) provider)  ured)      in code)   or drops)  outcome)
                               ▲                                                        │
                               └──────────── memory (written by the engine) ◄───────────┘
```

| Layer | Module (proposed) | Reads | Writes |
|---|---|---|---|
| Ontology | `tools/build_ontology.py` → `studio/ontology.json` | code | verbs with schema, standing, cost, preconditions |
| Metrics | `agents/metrics.py` | `turn_log`, engine | named figures: `cash`, `cash_change`, `stock_cover_turns`, `market_share[good]`, `price_vs_usual[good]`, `rivals[good]`, `debt`, `standing_with[house]` |
| Context | `cerebro/context.py` | metrics, memory, ontology | one context object per house; rendered to text by a template |
| Orders | `agents/orders.py` (replaces `agent_actions.py`) | ontology | validated `Order` objects |
| Gates | `agents/gates.py` | engine state | `GateResult(passed, gate, reason)` |
| Deals | `agents/deals.py` | orders | `Offer` and `Deal` objects held by the engine |
| Memory | `agents/memory.py` | deals, trades, defaults | per-house ledger of dealings |
| Record | `agents/journal.py` → `logs/decisions.jsonl` | all of the above | one line per decision |

Engine stays an orchestrator: it calls `orders.apply(...)` at one fixed point in the turn (before hiring), and `deals.settle(...)` at another (before market clearing).

## 4. Orders

An order is a small structured object, not a sentence:

```json
{"house": "Casa Aguirre", "verb": "PRICE", "args": {"good": "clothing", "pct": -10}, "why": "undercut Compañía de Algodón"}
```

The model is asked for exactly this shape (provider JSON mode or tool call where available; the regex parser stays only as the fallback for providers without it). `why` is kept for the stream and the record; it is never executed.

### 4.1 Catalogue

Each row becomes an ontology entry. "Standing" = who may issue it. "Uses" = the existing code it must go through, so an agent can never do what a player could not.

| Phase | Verb | Args | Standing | Uses | Limit |
|---|---|---|---|---|---|
| 0 (exists) | `HOLD` | — | any | lifts overrides | — |
| 0 | `PRICE` | good, pct | sells that good | `player_price_targets` | ±30% per order, inside floor/ceiling |
| 0 | `DUMP` | good | sells that good | same | market × 0.85 |
| 0 | `HIRE` / `FIRE` | n | has a building | `player_worker_target` | 10 per order |
| 1 | `BUY_INPUT` | good, qty, max_price | has a mill or workshop | `Market.post_buy_order` | spend ≤ 30% of cash |
| 1 | `BUILD` | kind (`building_type:chain`) | any; kind must be in era | building catalogue, `ledger.household` (construction) | one per order; cash ≥ cost + reserve |
| 1 | `EXPAND` | building | owns it | capacity step / land purchase | one step per order |
| 1 | `BUY_SHIP` | — | has `trade` licence | `Merchant.buy_ship` | cash ≥ cost + reserve |
| 1 | `SHIP` | good, qty, port | owns a docked ship; port in era | merchant dispatch | ship capacity |
| 2 | `OFFER_SUPPLY` | to, good, qty_per_turn, price, turns | sells that good | `deals` | 1 open offer per pair |
| 2 | `OFFER_LOAN` | to, amount, rate, turns | cash ≥ amount + reserve | `deals` | exposure ≤ 30% of cash |
| 2 | `ACCEPT` / `REFUSE` | offer_id | the addressee | `deals` | — |
| 2 | `SAY` | to, text | any | message queue | 200 characters, 1 per turn |
| 3 | `PETITION` | ask (`lower_tax`, `escort`, `buy_gold`…) | any | Governor's inbox | 1 per N turns |
| 3 (Governor) | `SET_TAX`, `SET_BUDGET`, `SET_GOLD_BUDGET` | value | Governor only | `PlayerDirectives`, `config` runtime values | step limits |

One order per house per turn, plus at most one `ACCEPT`/`REFUSE`/`SAY`. Phase 1 needs a prior refactor: move the player's verbs from `PlayerCasa` into functions that work on any house.

### 4.2 Not offered, on purpose

Selling or transferring buildings, giving gold away, setting another house's prices, anything acting on a player's property, anything outside the scenario's era.

## 5. Gates

Run in order; first failure drops the order.

| # | Gate | Checks | On failure |
|---|---|---|---|
| 1 | Shape | Verb exists; args match the ontology schema; goods, houses, ports resolve to ids | drop; count as malformed |
| 2 | Standing | This house may issue this verb (licence, owns the building, is the addressee) | drop |
| 3 | Legality | In the scenario's era; target is not player-owned; no self-dealing | drop |
| 4 | Means | Cash, stock, ship or capacity is there **now**, checked by the engine | drop |
| 5 | Rate | One order per turn; step limits; open-offer caps; exposure caps | clamp if a number, else drop |
| 6 | Invariants | After the turn: unnamed money < 1 PoE; no negative stock; determinism holds | fail the run in tests; in play, log and disable agent orders for the session |
| 7 | Budget | Model spend for the session under its cap (`logs/model_ledger.json`) | switch to the offline writer |

Gate 6 is the existing test suite turned into a runtime check. Gate 7 mirrors the art credit ledger.

Kill switches: `CEREBRO_ACTIONS=0` (exists) turns all orders off; add `AGENT_VERBS_ENABLED` in `config.py` to enable verbs phase by phase.

## 6. Context: what a house is told

Compiled per house, in this order, to a fixed size:

| Block | Content | Source | Visibility |
|---|---|---|---|
| Who you are | Name, archetype persona, what you own, era | ontology, engine | private |
| Your books | Cash and its change, stock and cover, workers, debts, open deals | metrics | private |
| The market you see | For goods you buy or sell: price vs usual, who else sells, whether buyers went unserved | metrics | public |
| The city | Happiness, tax rate, Crown news, events this turn | `turn_log` | public |
| Your dealings | Last few entries per counterparty: paid, undercut, defaulted, refused | memory | private |
| On your desk | Offers and messages addressed to you, quoted and marked as another party's words | deals | private |
| What you may do | Only the verbs this house passes gates 2-3 for, with current limits filled in | ontology + gates | — |
| Your last order | What you ordered, whether it was applied, what happened | record | private |

Rules: numbers are turned into meaning before the model sees them (the existing narrative builders); a rival's cash, stock and costs are never shown; the "what you may do" block is generated, so the prompt cannot advertise a verb the gates would refuse.

Calls: one call may still cover several houses to save cost, but each house's block is separate and the answer is one order object per house. Which houses speak each turn: those with something on their desk first, then the richest and the most distressed, then rotation.

## 7. Deals

An offer is an object the engine holds, with a state machine:

```
OFFERED ──accept──► ACTIVE ──all turns served──► DONE
   │                   │
   ├─refuse─► REFUSED  └──a party cannot deliver or pay──► DEFAULTED
   └─N turns─► EXPIRED
```

- **Supply:** each turn before clearing, the engine moves the goods and the money (the logic of `engine._execute_contracts`, generalised to any two houses). Short delivery or short payment = default.
- **Loan:** principal moves on accept; repayments each turn (the logic of `_credit_step`). The rule-assigned loans stay as the fallback lender of last resort.
- Money moves through the same paths as today, so the money test covers deals with no extra work.
- Defaults have a cost the engine applies (remaining stock seized up to the debt, as bodegas already do) and are written to both houses' memory.

## 8. Memory and standing

Per house, a ledger written only by the engine:

```json
{"turn": 41, "with": "Compañía de Algodón", "event": "undercut", "good": "clothing", "detail": "-12% while you held"}
{"turn": 44, "with": "El Contrabandista", "event": "loan_repaid", "detail": "275 PoE on time"}
```

Events: `supplied`, `short_delivered`, `paid`, `defaulted`, `refused`, `undercut`, `outbid`, `lent`, `loan_repaid`. `standing_with[house]` is a number derived from these by one formula in `metrics.py`. The last few entries per counterparty go into the context; the rest stay on disk. No free-text diary written by the model is trusted as fact.

## 9. Record

`logs/decisions.jsonl`, one line per house per decision:

```json
{"turn": 41, "seed": 1700, "scenario": "cartagena_1600", "house": "Casa Aguirre",
 "context_hash": "9f2c…", "provider": "gemini", "model": "…", "tokens": [1830, 96], "cost_usd": 0.0007,
 "order": {"verb": "PRICE", "args": {"good": "clothing", "pct": -10}, "why": "…"},
 "gate": {"passed": true}, "applied_turn": 41,
 "outcome": {"cash_change_3t": 212.4, "share_change_3t": 0.04}}
```

`outcome` is filled in three turns later by the engine. A replay tool feeds recorded orders back instead of calling a model. Logs stay git-ignored; a short per-session summary can be committed.

## 10. Evaluation

| Question | How |
|---|---|
| Do orders arrive well-formed? | Share passing gate 1; target ≥ 95% |
| Are they legal and affordable? | Share passing gates 2-5; target ≥ 80% |
| Do agents play better than the rules? | Same seeds, `cartagena_1600`, 100 turns: half the houses model-driven, half rule-driven, swapped on a second run. Compare net worth and survival |
| Does it stay an economy? | The economy tests still pass with agents on: bankruptcies ≤ 5, happiness ≥ 0.55, unnamed money ≈ 0 |
| Is it watchable? | Daniel's call, on a recorded session |
| What does it cost? | Model ledger: cost per turn and per 100-turn session |

The scoreboard the agents and the audience see: net worth, market share by good, deals kept and broken, standing with the Governor.

## 11. Build order

Each step ends with tests and leaves the game playable.

| Step | Work | Done when |
|---|---|---|
| 0 | Run the existing brain against a live model on a small budget; add the model ledger and budget gate | 20 turns, cost known, no crash |
| 1 | `orders.py` + `gates.py`: structured orders for the five existing verbs; verbs in the ontology with schema; `decisions.jsonl` | Offline writer and live model both produce valid orders; gate tests |
| 2 | `metrics.py` + compiled per-house context with private/public split | Context for every house builds from metrics only; snapshot test |
| 3 | Refactor player verbs to work on any house; add `BUY_INPUT`, `BUILD`, `EXPAND`, `BUY_SHIP`, `SHIP` | Rule AI can use them; economy tests pass |
| 4 | Evaluation harness and scoreboard | Model vs rules comparison runs from one command |
| 5 | `deals.py` + `memory.py`: supply and loan offers, defaults, standing | Deal state-machine tests; money test passes with deals |
| 6 | `SAY`, petitions, Governor verbs | Injection test: a hostile message cannot cause an order |
| 7 | Second seller in single-seller markets (bread, fish, grain) so price orders matter | Roster change measured on three seeds |

## 12. Decisions (Daniel, 2026-12-01)

| # | Question | Decision |
|---|---|---|
| 1 | Provider and budget | **xAI** for the first live runs. Budget is a per-run cap in USD (`--budget`, default 1.00); the run finishes on the offline writer when it is reached. |
| 2 | How many model-driven houses | **A small cast: one house against the rule-driven city.** `Cerebro(cast=[...])` / `CEREBRO_CAST`; a cast house decides every turn. |
| 3 | How rough | **Anything a verb allows is fair**, including driving a rival under. No extra floor. **The rule-driven houses get the same verbs**: every new verb is added to the rule AI as well as offered to the model. |
| 4 | Human player | **Same gates, one path for everyone.** |
| 5 | Language | **Spanish** for speech and reasons. |

Built for step 0 (2026-12-01): cast selection, token and cost accounting with a budget stop (`cerebro_cartagena.py`), and `tools/agent_trial.py`, which runs the same seed twice (rules only; one house on the model) and compares that house's gold, worth, workers and rank. Tested offline only: the sandbox cannot reach `api.x.ai`, so the live run has to be started on Daniel's machine.

Known wart: the offline writer's stock phrases say "semana", which breaks the time-agnostic rule. To clean up with step 2.

## 13. Risks

- **Collusion and degenerate play.** Agents may find that never competing is optimal. Mitigation: the evaluation compares against rules; the scoreboard rewards share, not only survival.
- **One model call for many houses leaks information between them.** Mitigation: separate blocks per house; test that no house's private figure appears in another's block; move to one call per house if needed.
- **Cost growth with verbs and memory.** Mitigation: fixed context size, a cast, the budget gate.
- **Pooled household budget (finding B8)** makes which goods sell partly arbitrary; it will distort competition for consumers until fixed.
- **`play_server.py` is fragile.** New agent code stays out of it.

## 14. First live run and what it taught (2026-12-01)

xAI `grok-4.20-0309-non-reasoning`, Casa Aguirre, seed 1700, `cartagena_1600`, 30 turns, 0.11 USD.

| | Rules | Agent |
|---|---|---|
| Gold | 3,558 | 1,453 |
| Worth | 4,302 | 1,857 |
| Workers | 18 | 3 |
| Rank | 5 | 18 |

Plumbing worked: 30 calls, 0 errors, 25 of 30 orders applied. The play was poor, and the transcript shows the context caused most of it:

| What the agent did | What it had been told |
|---|---|
| Fired everyone on turns 7 and 12 while profitable | "7 of 40 hands -- mostly idle" (meant unused capacity) |
| Stopped making clothing | "COLLAPSED -- glut, selling below cost is likely" (price vs the usual price, not vs its costs) and a rule "do not make more of a COLLAPSED good" |
| Treated cheap cloth as bad news | The same glut label on its own input |
| Ordered FIRE five times with nobody employed | Nothing about what its last orders did |
| Planned to buy cloth, dump tools, pivot to paper | A verb list that included things it cannot do |
| Hire 8, fire 2, fire 9, hire 4, fire 7 | No goal, no standing, no plan carried between turns; HOLD handed the house back to the rules, which rehired, and the agent fired them again |

Changed the same day (cast houses; `cerebro_cartagena.py`, `agent_actions.py`):

- **Margin** per unit in the house's own terms (asking price, input cost, wages) with a plain verdict; **Output** (made, sold, left, sold out or not); **Rivals** and their asking prices.
- Price words are neutral and role-aware: a cheap input is marked as good for the house.
- Labour wording: "N hands employed, all busy -- room to hire M more".
- **Standing** (worth, rank, change), **Your plan** (carried forward), **You did** (last five orders, whether applied, and what happened next turn).
- Orders of a cast house stay in force until it changes them; HOLD means change nothing (`agent_actions.PERSISTENT_HOUSES`).
- The verb list in the world text matches the five real verbs; the "roughly one week" line is gone; the COLLAPSED rule is replaced by "judge by Margin and Output".

These are the first pieces of design steps 2 (metrics, context) and 5 (memory written from facts). Not yet verified against the live model.

### Second live run (same seed, new briefing)

| | Rules | Agent, run 1 | Agent, run 2 |
|---|---|---|---|
| Gold | 3,558 | 1,453 | 4,726 |
| Worth (stock at usual prices) | 4,302 | 1,857 | 5,288 |
| Workers | 18 | 3 | 11 |
| Orders applied | — | 25 of 30 | 29 of 30 |
| Cost | — | 0.11 USD | 0.14 USD |

The agent hired to 11, undercut its rival twice (−20%, −10%), then held for 26 turns. Its rival Compañía de Algodón ended at 4,769 instead of 5,839. It tried to hire 10 more on turn 4 and was refused.

Found and fixed after reading the transcript:
- **A house with an ordered head-count could never grow.** `decide_hiring` returned before the sold-out logic that raises capacity, so the agent sat at 11 while its rule twin grew to 18. Mills and workshops now earn capacity from selling out under an order too (also applies to a human player's buildings).
- **Worth valued stock at the usual price**, which put the gold mine's unsellable dust at the top of the table. Worth now uses today's market price.

Still open: it never raised its price despite selling out every turn at 26.4 while its rival asked 20.6; its spoken lines repeat; 26 of 30 paid calls returned HOLD (call only when something changed, or every few turns).

### Third live run (capacity fix in)

Rules 3,954 worth / 18 workers; agent 6,081 worth / 40 workers, rank 3; rival Compañía de Algodón 5,221 → 4,353. 30 of 30 orders applied, 0.14 USD.

It hired to the limit of 40 in nine turns, then cut its price fourteen turns running (31.7 → 12.0) to move the larger output, and spent the last third worried.

- **The worry was our error.** The Margin line used the bare recipe (2 cloth per garment) and ignored the yield from skill and tools (about ×3), so it said "−3.0 PoE each, LOSES MONEY" on a turn that earned +436. Fixed: input cost per unit now uses the units actually made per batch.
- **It chased the price down a step at a time** without seeing that takings were not rising. "You did" now shows total takings after each order, and a rule says a cut that does not raise takings means the city cannot absorb more.
- Spoken lines still repeat almost word for word.

## 15. Memory (built 2026-12-01, first version)

`cerebro/house_memory.py`, one `HouseMemory` per cast house. Tabs, each with an owner and a cap:

| Tab | Written by | Cap | Content |
|---|---|---|---|
| Creed | Agent, in reflection | 220 chars | How it means to run the house |
| Record | Engine | 3 lines | Turns at the helm, worth and rank from start to now, peak, best and worst turn, how it has played (hirings, firings, cuts, rises, plans made) |
| Earlier (chapters) | Engine | 6 lines | Each block of 10 older turns in one line |
| Trend | Engine | 10 rows | price, made, sold, takings, hands, cash, worth, rank, cheapest rival, note (e.g. "no cloth") |
| What the numbers show | Engine | 7 lines | Computed findings: did price cuts raise takings, best takings and at what price, most the city ever bought, made-more-than-sold, sold-out runs, idle for want of inputs, gap to the cheapest rival |
| Your last orders | Engine | 5 | Order, applied or refused, and what followed (takings before and after, cash, hands) |
| Lessons | Agent, in reflection | 6 x 170 chars | "WHEN ... DO ... BECAUSE ..."; oldest give way; the agent may DROP one |
| Plan | Agent | 260 chars | Goal, steps, and an UNTIL condition; `PLAN: KEEP` keeps it and its original date |

Rules:
- Fact tabs are rebuilt from the turn log. Nothing the model writes can change them (tested).
- **Reflection** every `CEREBRO_REFLECT_EVERY` turns (default 10): one extra call with the record, chapters, a 20-row trend and the findings; it returns up to two lessons, an optional DROP and a creed. If the call fails or returns nothing usable, lessons are derived from the findings in code.
- The prompt is ordered fixed text first (world, task, rules), then the turn's data, so the provider can bill the unchanged prefix (~1,070 tokens) at its cached rate.
- Spoken lines are no longer echoed back to a cast house (the model copied them); it gets the openings to avoid.
- The memory of a trial is saved in the trial's JSON under `memory`.

Not built yet: retrieval by relevance from the full journal (the journal is still the flat text file), engine checking of numeric claims in lessons, rivals and market-notes tabs, memory that survives between sessions.
