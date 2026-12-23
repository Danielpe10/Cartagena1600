# Agent system design — houses that compete and deal

**Status:** proposal, agreed in outline 2026-12-01 · **Owner:** Workstream A (simulation) · When written, nothing here was built except where §2 says so. **Much of it is built since** (typed orders, the gates, guilds, petitions, letters, the cast and its wakes): the as-built state is `docs/agents/STATE.md` (corrected 2026-12-21).

The economy now holds together (`docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md`, session 8). This document says how LLM-driven houses will act in it: what they may do, what they are told, what stops a bad order, how they bind each other, and how we know it worked. It borrows two habits Daniel already works by: one approved definition for every figure (the HBH semantic layer) and rules enforced by code with a record in git (the GVP studio, `studio/README.md`).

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
| `c1600/brain/cerebro_cartagena.py` | One model call per turn for `CEREBRO_SPEAKERS` houses (default 4). Output `PLAN / AVOID / ACTION / MOOD / VOICE`, parsed by regex. Offline writer as fallback. **Never run against a live model.** |
| `c1600/orders/agent_actions.py` | Five verbs: `HOLD`, `PRICE <good> ±N%`, `DUMP <good>`, `HIRE n`, `FIRE n`. Applied through the player override hooks; lifted after `AGENT_ACTION_TTL` (3) turns. |
| Limits | `AGENT_ACTION_MAX_PRICE_STEP` 30%, `AGENT_ACTION_MAX_HEADCOUNT_STEP` 10, player-owned buildings untouched. |
| Player verbs | Buy building, buy ship, dispatch ship, standing buy order, sell floor, supply contract, logistics route. **They live on `PlayerCasa` (`c1600/houses/player.py`), a different class from the NPC `Casa`.** NPC houses cannot use them as written. |
| Engine-assigned dealings | Loans (`engine._credit_step`), import charters, the idle-gold donation. All by rule; no house chooses. |
| Record | `logs/cerebro_journal.txt` (git-ignored): prompt and raw answer. No outcome, no gate result. |
| Ontology | `studio/ontology.json`, generated, tested for drift. Lists verbs by name only. |
| Money accounting | `c1600/sim/ledger.py`; a test fails if money moves without a name. |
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
| Metrics | `c1600/houses/metrics.py` | `turn_log`, engine | named figures: `cash`, `cash_change`, `stock_cover_turns`, `market_share[good]`, `price_vs_usual[good]`, `rivals[good]`, `debt`, `standing_with[house]` |
| Context | `c1600/brain/context.py` | metrics, memory, ontology | one context object per house; rendered to text by a template |
| Orders | `c1600/houses/orders.py` (replaces `c1600/orders/agent_actions.py`) | ontology | validated `Order` objects |
| Gates | `c1600/houses/gates.py` | engine state | `GateResult(passed, gate, reason)` |
| Deals | `c1600/houses/deals.py` | orders | `Offer` and `Deal` objects held by the engine |
| Memory | `c1600/houses/memory.py` | deals, trades, defaults | per-house ledger of dealings |
| Record | `c1600/houses/journal.py` → `logs/decisions.jsonl` | all of the above | one line per decision |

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

Kill switches: `CEREBRO_ACTIONS=0` (exists) turns all orders off; add `AGENT_VERBS_ENABLED` in `c1600/sim/config.py` to enable verbs phase by phase.

## 6. Context: what a house is told

Compiled per house, in this order, to a fixed size:

| Block | Content | Source | Visibility |
|---|---|---|---|
| Who you are | Name, archetype persona, what you own, era | ontology, engine | private |
| Your books | Cash and its change, stock and cover, workers, debts, open deals | metrics | private |
| The market you see | For goods you buy or sell: price vs usual, who else sells, whether buyers went unserved | metrics | public |
| The city | Contentment, tax rate, Crown news, events this turn | `turn_log` | public |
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
| Does it stay an economy? | The economy tests still pass with agents on: bankruptcies ≤ 5, contentment ≥ 0.55, unnamed money ≈ 0 |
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

Built for step 0 (2026-12-01): cast selection, token and cost accounting with a budget stop (`c1600/brain/cerebro_cartagena.py`), and `tools/agent_trial.py`, which runs the same seed twice (rules only; one house on the model) and compares that house's gold, worth, workers and rank. Tested offline only: the sandbox cannot reach `api.x.ai`, so the live run has to be started on Daniel's machine.

Known wart: the offline writer's stock phrases say "semana", which breaks the time-agnostic rule. To clean up with step 2.

## 13. Risks

- **Collusion and degenerate play.** Agents may find that never competing is optimal. Mitigation: the evaluation compares against rules; the scoreboard rewards share, not only survival.
- **One model call for many houses leaks information between them.** Mitigation: separate blocks per house; test that no house's private figure appears in another's block; move to one call per house if needed.
- **Cost growth with verbs and memory.** Mitigation: fixed context size, a cast, the budget gate.
- **Pooled household budget (finding B8)** makes which goods sell partly arbitrary; it will distort competition for consumers until fixed.
- **`c1600/server/play_server.py` is fragile.** New agent code stays out of it.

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

Changed the same day (cast houses; `c1600/brain/cerebro_cartagena.py`, `c1600/orders/agent_actions.py`):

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

`c1600/brain/house_memory.py`, one `HouseMemory` per cast house. Tabs, each with an owner and a cap:

| Tab | Written by | Cap | Content |
|---|---|---|---|
| Creed | Agent, in reflection | 220 chars | How it means to run the house |
| Record | Engine | 3 lines | Turns at the helm, worth and rank from start to now, peak, best and worst turn, how it has played (hirings, firings, cuts, rises, plans made) |
| Earlier (chapters) | Engine | 6 lines | Each block of 10 older turns in one line. Past six blocks the older ones fold: the four newest keep a line each, the era of up to 50 turns before them is one line, and all before that is one line (`HouseMemory._spans`, 2026-12-16). No turn leaves the page |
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

### Fourth live run (memory on)

| | Rules | Run 3 (no memory) | Run 4 (memory) |
|---|---|---|---|
| Gold | 3,558 | 5,196 | 6,568 |
| Worth | 3,954 | 6,081 | 7,965 |
| Workers | 18 | 40 | 40 |
| Price cuts | — | 15 | 3 |
| Cost | — | 0.14 USD | 0.21 USD (33 calls) |

One opening cut (−30%), then the price held at 26.1 for 24 turns while it hired steadily to 40; two small cuts at the end. Spoken lines varied (workers, the Governor, its rival by name, God). The price chase of run 3 did not recur.

Found in the transcript and fixed:
- The model wraps fields in `**bold**`. Two orders arrived as `** HOLD` and were refused, and on turn 3 the plan was overwritten with the literal text `** KEEP`, so for 27 turns its "plan" tab was empty of meaning. Parser, order parser and plan now strip the markers.
- At turn 30 it restated its two turn-20 lessons almost word for word. A lesson that mostly repeats one already held now replaces it.
- One lesson was wrong: "push production hard, because on turn 20 we made 52 units and worth hit its peak". It made 52 and sold 11; worth counts unsold stock at market price, so overproduction looked like success. The Trend table now has an `unsold` column, a finding says how many turns of sales sit in store ("stock is not money until it sells"), and the reflection prompt asks for general rules with thresholds, not one turn's figures.

Open, for Daniel: whether worth should discount unsold stock. And the strongest signal in the run: on turns 23-25 forty hands stood idle for want of cloth and the agent could do nothing about it. `BUY_INPUT` is the verb it needs first.

## 16. First new verb: BUY, with the gate chain (built 2026-12-01)

`BUY <input good> <stock to hold> [max <price>]` — keep that much of an input in store, paying at most the cap. `BUY <good> 0` stops buying; `BUY <good> auto` hands buying back to the house rule.

How it works:
- `agent_actions.VERBS` is now the one verb table. The parser, the prompt's ACTION grammar (`cerebro.action_grammar()`) and `studio/ontology.json` (`order_verbs`, with args, standing and limits) are built from it; a test fails if they differ.
- Simulation side: `Building.player_input_orders[good] = {"stock", "max_price"}`. While set, `desired_purchase` returns `stock − held` and the house rule (four turns ahead, paused while unsold output fills the store) is bypassed. The price cap applies to the bid in the order book and to purchases from the town reserve.
- Gates, in order: **shape** (parses), **standing** (the house has a mill or workshop that uses that input; not bankrupt), **legality** (the good exists in the scenario's era; player-owned buildings untouched), **means** (cash for at least one unit; the stock is cut to `AGENT_BUY_MAX_CASH_FRACTION` = 50% of cash at today's price), **rate** (cut to `AGENT_BUY_MAX_TURNS_OF_USE` = 6 turns of full-capacity use). Cuts are reported back in the order's result; they are not refusals.
- Every order of every verb is appended to `logs/decisions.jsonl` with the gate that decided (`agent_actions.last_decision` holds the latest). Gates for the five older verbs are still the checks inside their branches; they report `standing` on refusal.
- For rule-driven houses the same verb is their existing buying rule; nothing changes for them. An order given to a non-cast house lapses after `AGENT_ACTION_TTL` turns.
- The agent's briefing has an `Input:` line (in store, use per turn now and at full strength, market price, order in force) and a rule explaining the house's own buying rule.

What "no cloth" really was: in run 4 the forty idle hands were not a market shortage. The workshop's rule stops buying input while unsold output fills the store. The memory finding now says so.

Measured with a scripted policy (cut price 30% once, hire to the limit, hold; seed 1700, 30 turns):

| | Idle turns | Made | Sold | Unsold at end | Gold |
|---|---|---|---|---|---|
| Without BUY | 8 | 602 | 578 | 30 | 6,963 |
| BUY cloth 160 max 12 on turn 7 (cut to 103 by the cash gate) | 4 | 736 | 577 | 163 | 6,116 |

BUY does what it says, and it does not sell clothing: the city bought the same 577 either way. Its use is timing and price (stock up while the input is cheap, cap what you pay), not volume. Note also that this three-line script ends with more gold (6,963) than the model did in run 4 (6,568).

**Worth** now counts stock at `AGENT_WORTH_STOCK_FACTOR` = 0.5 of today's price (decided 2026-12-01), in the agent's Standing and in `tools/agent_trial.py`. Worth figures from earlier runs are not comparable.

### Fifth live run: the agent starved itself with the new verb (2026-12-01)

Gold 5,031 (run 4: 6,568; three-line script: 6,963). Rank 3, 40 hands, 26 of 30 orders applied, 0.22 USD.

On turn 1 it ordered `BUY cloth 12 max 14` and repeated it six times. It read BUY 12 as "buy 12 more"; the verb means "keep 12 in store". Forty hands use about 26 cloth a turn, so the level of 12 capped output at 20 garments a turn, later 10, while it paid all forty. It then cut and raised its price by up to 30% a turn looking for takings that the missing output could not give. One reflection lesson was nonsense ("when hands stand idle for want of cloth, hire aggressively").

Changed:
- The verb is now **`STOCK <input> <units> [max <price>]`** ("always keep this many in store"); `BUY` is still parsed as the same order. The prompt says it is a level, not a purchase, tells the agent to set several turns of use, and offers `STOCK <input> auto`.
- The order's result warns when the level is below one turn's use at the current head-count, and the `Input:` line says "TOO LOW ... hands stand idle because of your own order".
- New finding: hands that made far less than their own best rate ("Your 40 hands made 10; at your own best rate they make about 40. They are short of input").
- `tools/agent_trial.py --list-models` prints the model ids the key can use; `--model <id>` picks one.

Lesson for the design: a verb's name is part of its interface. The model's reading of a word beats any explanation after it. And a non-reasoning model has now lost to a three-line script twice; the next comparison should be a reasoning model on the same seed.

### Sixth live run: reasoning model, but only 14 of 30 turns were its own (2026-12-01)

`grok-4.20-0309-reasoning`: gold 5,908, worth 8,487, 221 garments unsold (about nine turns of sales). 15 calls answered, 18 timed out at 45 s; ~45 s per turn.

Not a fair test. On the 16 turns the model missed, the offline stand-in gave the orders, and its rule is "raise the price 5%". The model cut the price six times and the stand-in raised it sixteen times. The stand-in also overwrote the plan fourteen times and wrote the creed.

What the model did on its own turns was good: cut, `STOCK cloth 40 max 12`, three hirings of ten, later `STOCK cloth 80 max 9` when cloth was cheap. Its turn-20 lessons were sound and in Spanish. The headline worth is stock: by gold this run is behind run 4 (6,568) and the script (6,963).

Changed: `CEREBRO_TIMEOUT` (default now 120 s); when the model is silent for a cast house the stand-in may speak but the order is HOLD and the plan is kept (`cast_turns_missed` counts them); the trial summary prints unsold stock in turns of sales and the turns the model missed.

### Seventh live run: reasoning model, all 30 turns its own (2026-12-01)

Gold 6,399, 15 hands at the end, 80 garments unsold, 0.23 USD, ~22 minutes. Good opening (cut, stock, hire), raised its price on turn 9 and held 31.2 for 21 turns while its rival drifted to 22; cut head-count in steps as stock grew (the first run to cut output, not price); never cleared the stock; in the last three turns it was 39% above its rival and sales fell to 4-7. It drew that lesson only in the turn-30 reflection. Still behind the three-line script (6,963). One seed, one house, 30 turns: an anecdote.

## 17. Cadence, and more than one model-driven house (built 2026-12-01)

**Asked less often.** A cast house is asked for an order only when `HouseMemory.wake_reasons` returns something: at least every `CEREBRO_DECIDE_EVERY` turns (default 3 when this was written, 8 since 2026-12-03; `tools/agent_trial.py` and `tools/agent_eval.py` keep `--every 3` so their sheets compare with the older ones: Daniel, 2026-12-07), or sooner when its last order was refused, sales or output fell by 40% against the last three turns, hands went idle for want of input, unsold stock passed three turns of sales, its cheapest rival moved 10% since its last order, or cash fell 10% in a turn. The reasons are shown to the agent ("You are being asked now because: ...") and saved with each order. Facts still go into memory every turn; reflection keeps its own schedule.

Measured with a scripted policy, 30 turns: asked every turn = 33 calls; every 3 = 21 calls (12 turns rested); two houses, every 3 = 36 calls for both. About a third fewer calls, not more.

**One call per house.** Each cast house gets its own prompt, so one house's books and memory never share a call with a rival's. A test spies on the prompts and fails if a rival's block appears.

**A missed call is not an order.** If the model does not answer, the house holds, nothing is recorded as its order, and it is asked again next turn. With `--provider offline` a cast house therefore plays exactly as the rules do.

**Main good.** Memory follows what a house's last-stage building makes, so the integrated Compañía de Algodón is tracked on clothing, not cotton.

**Trial tool.** `--house "Casa Aguirre,Compañía de Algodón"` runs several model-driven houses against the same rules-only baseline and reports each; names may be typed without accents.

### Register: merchant, not knight (2026-12-01)

The first two-house run spoke like El Cid ("Dios mío", "juro aplastarte"). The cause was in the prompt inherited from that game: the VOICE was to be "spoken to a clerk, a rival, the workers, or God ... how this person FEELS", numbers were discouraged, and the personas were drawn as dramatic characters.

Changed in `c1600/brain/cerebro_cartagena.py` and `c1600/brain/house_memory.py`:
- Personas rewritten as ways of doing business (how each kind of house buys, prices, gives credit).
- VOICE is what the head of the house says in his counting-house to his escribano, factor or a rival: the decision and its commercial reason, at most 26 words, figures welcome, "pesos" not "PoE".
- A REGISTER rule with the vocabulary of the trade (obraje, oficiales, jornales, almacén, existencias, de contado, al fiado, alcabala, flota, feria de Portobelo, Cabildo, vuestra merced) and an explicit list of what it is not: prayers, oaths, curses, crushing, vengeance, glory, laments, exclamation marks.
- PLAN and AVOID are written in Spanish; a new plan ends with "HASTA QUE ...". Lessons are "CUANDO ... HACER ... PORQUE ...". The creed follows the same register.
- Not changed: the offline writer's stock phrases (used for houses the model does not speak for) are still in the old register.

## 18. First two-house run, read as a game (2026-12-02)

`grok-4.20-0309-reasoning`, Casa Aguirre and Compañía de Algodón both model-driven, seed 1700, 30 turns, 38 calls, 0.27 USD. (Run before the register change of the same night.)

| House | Gold on rules | Gold as agent | Solo agent (run 7) |
|---|---|---|---|
| Casa Aguirre | 3,558 | 5,524 | 6,399 |
| Compañía de Algodón | 4,475 | 3,207 | — |

Clothing price, turn 1 to 30: Aguirre 37.3 → 25.4 → 29.2 → 18.7 → 21.5; Compañía 36.7 → 27.5 → 13.5 → 17.5 → 16.8.

What happened, in order: both cut on turn 1; Aguirre matched the Compañía's deeper cut on turn 3 ("your cheapest rival moved −30%"); a second round of cuts on turns 15-18 took both to about half the opening price; on turns 21-23 the Compañía followed an Aguirre rise with +30% and +20% ("Aguirre sube sus precios ... subamos los nuestros con mesura"), then cut again when its stock piled up. The Compañía ended worse than its own rules; Aguirre ended worse than when it had no thinking rival.

In game terms this is a repeated price game with undercutting as the tempting move: a price war that cost both, one attempt at tacit coordination (following a rise), and its collapse. None of it was prompted.

What the system lacks for this game to be played well (and watched):

| Gap | Game-theory name | Proposal |
|---|---|---|
| A house sees its rival's price today, not what the rival did after each of its own moves | Repeated game, memory of the other's play | **Rivals tab** (engine-written): each rival's price path and how it answered this house's last moves ("after your 3 cuts it cut within two turns each time") |
| It never states what it expects the rival to do | Belief, level-k reasoning | **EXPECT** field with each order ("the Compañía will match within two turns"); the engine scores it later and shows the record ("your forecasts of the Compañía: right 2 of 7") |
| It cannot see what the war cost | Payoff awareness | Finding: "since turn N both prices fell X%; your takings changed Y" |
| Words between houses cost nothing and bind nothing | Cheap talk vs commitment | `SAY` (cheap talk) and engine-enforced deals (commitment) — design steps 5-6; standing = reputation |
| Cheapest seller is served first until sold out | Mechanism design (ours) | Decide deliberately: this rule makes undercutting pay. Period alternative: a guild (gremio) price floor that houses may form and the Cabildo may break |
| We test an agent only against the rule AI | Exploitability | A small league of fixed opponents: always undercut, follow-the-leader, tit-for-tat, hold |
| Households buy from one pooled purse (finding B8) | Mechanism flaw | Still open; it decides who wins a price war |

Source note: the essay that prompted this review ("Your AI Agents Will Need Game Theory. Or They Will Lose", S. Barros, 12 Nov 2026) is behind a paywall; only its opening was read. The table above is our own analysis.

## 19. Rivals tab and forecasts (built 2026-12-02)

- **Rivals tab** (engine-written, `HouseMemory.rivals_tab`): for up to three sellers of the same good, the price now, the change since first seen, the recent path, and how the rival answered this house's own price moves ("after your 3 cuts it cut within 2 turns 1 times; it cut 2 times when you had not"). (A 'cost of the contest' line was built and removed the same day at Daniel's call: the house judges its own performance from its books — Trend table, chapters, findings — not from a ready-made verdict.) A rival's price is its order in force if it has one.
- **EXPECT** (agent-written, engine-scored): with each order a cast house that has a rival states `CUT`, `HOLD` or `RAISE` for its cheapest rival over the next 3 turns. A move under 5% counts as HOLD. After 3 turns the engine scores it and memory shows "Your forecasts of rivals: right 5 of 11" with the last three. The forecast is saved with the order and appears in the thought (`expect`).
- Reflection sees both tabs.
- In the 1600 scenario clothing has exactly two makers (Casa Aguirre, Compañía de Algodón): a duopoly.

## 20. Politics: guild, licences, Cabildo and Crown (proposal, 2026-12-02 — not built)

Daniel's direction: politics and licences belong in the game ("it's 1600 after all"). The aim is to give houses something to negotiate over besides price, using institutions the period really had. Everything below is a proposal with period terms from general knowledge, to be checked.

### What exists to build on

| Piece | Today |
|---|---|
| Licences | `Casa.licenses` ⊂ {farm, industry, trade}; fixed at spawn; only `trade` gates anything (imports) |
| Governor | Sets alcabala (auto, 4-12%), budget lines, tariffs per good (`PlayerDirectives`); buys gold for the Crown; never asked for anything |
| Royal Monopolist archetype | A persona only; no monopoly exists |
| Smuggling | Config constants and one event; no mechanic |
| Market rule | Cheapest seller is served first until sold out: undercutting always pays |

### The institutions

| Institution | What it is in play | New verbs | Enforced by |
|---|---|---|---|
| **Gremio** (guild of one trade) | Makers of a good may form a gremio. It sets a floor price (*postura*) and may set a cap on apprentices (head-count). Members share the market in order of standing, not by lowest price, while they keep the floor | `PROPOSE_GREMIO <good> <floor>`, `JOIN`, `LEAVE`, `VOTE_FLOOR <price>` | Engine: a member's ask is clamped to the floor; selling under it is a breach, fined and recorded |
| **Cabildo** (town council) | Seats held by the wealthiest vecinos. Votes each N turns on: confirming or breaking a gremio, the bread price (*tasa*), the alcabala's local share, public works. A broken gremio cannot re-form for a while | `PETITION <matter>`, `VOTE <yes/no>` (seat-holders) | Engine counts votes; the Governor may veto at a cost in standing |
| **Licencia / estanco** (Crown licence) | The right to a trade is granted, not assumed: making rum, minting, importing a good, sailing outside the fleet. The Governor sells or grants them; an *estanco* is an exclusive one | `BID_LICENCE <kind> <pesos>`, Governor: `GRANT`, `REVOKE` | Engine: gates 2-3 already check standing and legality against licences |
| **Governor and Crown** | The Governor becomes a cast member with his own orders (tax, budget, licences, escort, gold budget) and an inbox of petitions. The Crown is the outside account that pays him, audits him (*residencia*) and buys gold | `SET_TAX`, `SET_BUDGET`, `GRANT`, `REVOKE`, `ANSWER <petition>` | Engine; step limits per turn |
| **Favour** | A number per house with the Governor and with the Cabildo, moved by taxes paid, petitions, gifts, breaches | `GIFT <to> <pesos>` (recorded, visible to the Crown's audit) | Engine-written; shown in each house's memory |
| **Contraband** | Selling unregistered: no alcabala, no licence needed, a chance of seizure that rises with guards and falls with favour | `SMUGGLE <good> <qty>` | Engine roll; seizure fines go to the treasury |

### How it changes the price game

- With a gremio in force the duopoly's choice is no longer cut or hold: it is keep the floor, cheat on it, vote it up, or leave. That is a cartel game with enforcement and a regulator, and every move is an order the engine can check.
- A house that cannot win on price can win in the Cabildo (break the rival's gremio, win a licence) or outside the law.
- The Governor's interest is tax revenue and a quiet city; cheap bread and clothing keep the poor content. He has a reason to break a cartel and a reason to sell it protection.

### Guardrails specific to politics

- Gifts are legal moves and are always recorded; nothing is hidden from the record, only from other houses' briefings.
- A vote or a grant is an order like any other: schema, standing (seat-holder, Governor), legality, rate.
- Words in petitions are data (design principle 5).
- No institution may create or destroy money outside named flows: fines to the treasury, licence fees to the treasury or `CORONA`.

### Build order suggested

1. **Gremio with a floor price** for one good (clothing), two houses, engine-enforced, no Cabildo yet. Smallest step that changes the game; measurable on the existing two-house trial.
2. **Governor as a cast member** with `SET_TAX` and an inbox; houses `PETITION`.
3. **Cabildo votes** on confirming or breaking a gremio.
4. **Licences** as grantable rights, then the estanco.
5. **Favour and gifts**, then contraband.

### Decisions needed

1. Does the gremio replace "cheapest first" for its members (shared market while the floor holds), or only add a floor?
2. Who sits in the Cabildo: the richest N houses, or elected?
3. Is the Governor model-driven from the start, or rule-driven with orders?
4. How dark may it go: gifts to officials and contraband are period-true and make good theatre; say if either is off the table.

### Decisions taken (Daniel, 2026-12-02)

1. **Gremio replaces "cheapest first" for its members.** While the floor holds, members share the market; undercutting inside the gremio is a breach, not a tactic.
2. **Cabildo seats are elected.** Wealth is reputation, not a seat. Votes are won through relations between houses, moved by several levers: gifts first, others later. This needs a relations ledger per pair of houses (engine-written).
3. **Governor: an agent.** He was always meant to be one. Review of what exists:
   - `c1600/systems/governor.py` (1,003 lines) is a full rule policy: health check (Gini, profitability, supply gap, volatility), treasury, spending ratchet (austerity / normal / investment / stimulus), budget across guards, patrols, sanitation, housing, royal escort, a housing build loop that buys timber and brick, and automatic tax moves of half a point between 1% and 12%.
   - `PlayerDirectives` (`c1600/systems/trade_policy.py`) already is his order surface: tax override, per-good alcabala, per-good tariffs, spending caps. It was built for the human governor of the old game and is still wired to `/directives`.
   - In the brain he only speaks (every 4th turn, city-level context, no ACTION).
   - So: keep the rule policy as his default hands, give the model `PlayerDirectives` as its verbs (`SET_TAX`, `SET_ALCABALA <good>`, `SET_TARIFF <good>`, `CAP <line>`), with step limits, and add an inbox for petitions. No new mechanics needed for the first version. The docstring of `Governor.act` already says "Phase 4: replace with LLM call".
4. **Darkness: nothing period-true is off the table.** Gifts to officials and contraband are in. Daniel notes Cartagena's slave trade: the port was the main licensed entry for enslaved Africans in Spanish America in this period (the asiento), and today the sim's labour is all waged "workers". Whether and how the game represents this is an open design question, logged here, not decided.

## 21. Gremio, first version (built 2026-12-02)

**Code:** `c1600/systems/gremios.py` (state and rules), verbs in `agent_actions.VERBS`, two hooks in `c1600/systems/market.py`, four calls in `c1600/sim/engine.py`, constants `GREMIO_*` in `c1600/sim/config.py`, `turn_log["gremios"]`.

| Verb | Standing | Effect |
|---|---|---|
| `GREMIO <good> <floor>` | makes that good; at least one other maker | Opens a proposal. From a member: a motion for a new floor |
| `JOIN <good>` | makes that good; not barred | Accepts the proposal (the gremio forms), joins one in force, or supports a motion (a majority of members moves the floor) |
| `LEAVE <good>` | member | Leaves at once; under 2 members the gremio dissolves |

**Rules the engine enforces**
- A member's offer is lifted to the floor, unless the house's own `PRICE` order is under it. Price orders older than the floor are lifted to it when the gremio forms.
- Among members at the floor the city's buying is split equally, spare shares passed on. Sellers under the floor (outsiders, members in breach) are still served first.
- A breach is fined at `GREMIO_BREACH_FINE_RATE` (50%) of the takings made under the floor, paid to the treasury. Third breach: expelled and barred for 12 turns.
- A `PRICE` order that goes under the floor is accepted with a warning: breaking the floor is a move, with a price.
- Rule-driven houses answer proposals through the same verbs and gates (`agent_actions.rule_house_orders`): they accept a floor no more than 5% under their own asking price. They do not yet propose.
- The brain shows a Gremio tab (state, rule, breaches, the orders open to this house) and wakes a house when another moves in its gremio.

**Scripted check** (seed 1700, 30 turns, both clothing makers scripted, one run each; cash at the end, Aguirre / Algodón)

| Script | Aguirre | Algodón | Both |
|---|---|---|---|
| Hire only, rule prices | 6,409 | 4,339 | 10,748 |
| Alternating 15% cuts | 6,996 | 4,972 | 11,968 |
| Gremio, floor 24, both keep it | 6,675 | 5,362 | 12,037 |
| Gremio, Algodón breaks it four times | 4,823 | 3,676 | 8,499 |

One seed and fixed scripts: a direction, not a measurement.

**Known limits**
- Equal shares are capped per member, but when households run out of money mid-good the member served first sells more (pooled budget, B8).
- A human player's own offers are not yet clamped or shared (they reach the market by a different path).
- Merchants buying for export still take the cheapest offer first.
- Nobody outside the gremio can break it yet: that is the Cabildo's and Governor's part.
- The fine rate, expulsion count and ban length are first guesses.

### Standards every agent follows (no drift)

The Governor, and any later seat-holder, uses the same parts as a house: verbs declared in `agent_actions.VERBS` (prompt grammar, parser and ontology are generated from it); every order through `apply()` and the gate chain; every decision in `logs/decisions.jsonl`; memory in `HouseMemory` (engine-written fact tabs, agent-written opinion tabs, reflection); one call per agent; cadence by `wake_reasons`; missed call = HOLD. A test should fail if an order reaches the simulation by any other path.

## 22. The Governor as an agent, and petitions (built 2026-12-02)

**Findings stripped of advice.** Three lines in "What the numbers show" carried a verdict or an instruction ("Stock is not money until it sells", "check 'Input' and your STOCK order", "more hands will not help"). They now state the number only. The rule of the world they leaned on (the house stops buying inputs while unsold output fills the store) was already in the prompt's rules. To watch on the next live run: the run-4 and run-5 mistakes (hiring into a full store; a STOCK level under one turn's use).

**The Governor** joins the cast by name (`El Gobernador`). Nothing new in the simulation: his orders write to `PlayerDirectives`, which `c1600/systems/governor.py` already obeys; the rule policy keeps dividing the budget and, unless he orders `TAX`, keeps setting the alcabala.

| Verb | Who | Limit |
|---|---|---|
| `TAX <rate>% \| auto` | Governor | one point per order; 1% to 15% |
| `TARIFF <good> <rate>%` | Governor | 15 points per order; up to 150% |
| `CAP <guards\|patrols\|sanitation\|housing\|escolta> <PoE \| auto>` | Governor | |
| `DENY <house>` | Governor | that house has an open petition |
| `PETITION <TAX … \| TARIFF … \| CAP …>` | any house | one open petition per house; lapses after 8 turns |

- A petition names the exact order wanted, so the engine can score the answer: granted, granted in part (the lever moved toward what was asked), denied, lapsed. Free text never reaches the Governor.
- Same parts as a house: verbs in `agent_actions.VERBS` (each actor's prompt shows only its own), `apply()` and the gates, `logs/decisions.jsonl`, his own call, `OfficeMemory` (a `HouseMemory` with the city's books: tax, alcabala, customs, spending, treasury, contentment, people, idle, failed houses, petitions), plan, lessons, creed, reflection.
- He is woken by the calendar, a new petition, a treasury drop of 20%, a failed house, or the city turning angry.
- Houses see their petition's state and the last answers, and are woken when one is answered.
- `turn_log["petitions"]`: `open`, `closed`, `events`.
- Tests: the gates for both sides, the full petition round trip, and a check that the brain's code has no path to the simulation except `on_action`.

**Not yet**
- He cannot break a gremio, grant a licence or call a vote (next: relations ledger, elections, Cabildo).
- Per-good alcabala and export duties exist in `PlayerDirectives` but have no verb.
- The old game UI's `/directives` route still writes the levers directly, outside the gates. It is the human-governor screen of the pre-April game; it should either go through `apply()` or be retired.
- The offline stand-in for the Governor speaks but, like a house's, does not play.

## 23. First three-agent live run (2026-12-02, seed 1700, 30 turns, grok-4.20 non-reasoning, 0.34 USD)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, cash | 3,558 | 6,592 |
| Compañía de Algodón, cash | 4,475 | 4,242 |
| Treasury at the end | about 1,400 | 1,665 |

**What happened**
- No house used `GREMIO`, `JOIN` or `PETITION` once. The Governor's inbox stayed empty.
- Aguirre ended asking 42 and Algodón 16.6, and both sold everything they made.
- Algodón hired from 3 to 24 hands in its first eight calls, several of them right after "sales fell to 2", and ended with 49 hands making 13 pieces. Its reflection wrote the lesson "when hands are idle for want of cloth, hire more".
- Aguirre moved its price up or down 10% on nearly every call (33 → 36 → 40 → 35 → 39 → 35 → 38 → 42 → 38).
- Forecasts of the rival: Aguirre right 6 of 11, Algodón 2 of 12.
- The Governor raised the alcabala on turn 1 "to relieve bread", read `CAP` as an allocation at first (a cap of 25 on a line whose maximum is 20), then capped spending while the treasury grew tenfold.

**Findings**
1. **There is no price game in clothing.** (Corrected in section 24: demand does answer to last turn's average price; what is missing is buyers judging each offer.) The city wanted 22-27 pieces a turn in that run; the two makers together make about that. Cheapest is served first, then the dear one sells the rest at more than double. With no lost sales there is nothing for a gremio to protect. Demand must answer to price before the political layer has stakes. *Design decision for Daniel.*
2. **The advice cut from the findings (section 22) mattered.** The hire-into-idle-hands mistake of run 5 came back in Algodón, and was written down as a lesson. One run, but it is the mistake those lines were added to stop.
3. **Creed and lessons locked behaviour.** Creeds were written as standing orders with numbers ("I will keep the price at 16.6", "spending under 130"). Lessons were cut at 170 characters mid-sentence. Changed the same day: creed is now a temper with no figures and is labelled as binding nothing; lessons may run to 320 characters and are asked for in 40 words.
4. **Voice:** the register is right (orders to the escribano, figures, no epic). Faults: Algodón opened seven lines with the same "Mandad contratar … oficiales más para el obraje"; money units are wrong (8 reales make a peso; "seis reales y ocho maravedíes" was said for 6.80 pesos); "turnos" still appears.
5. **Governor:** treasury hoarding is the rule policy's too (about 1,400 under rules). His orders added little either way in this run.
6. Tool fixes: the trial crashed saving its JSON when the Governor was in the cast; console output is now written to `scriptoutputs/` (`latest.txt` is the newest run).

## 24. Demand and price (2026-12-02; switch built, off, awaiting decision)

**Correction.** Section 23 said the city buys a fixed quantity at any price. That was wrong. `town.consumer_demand` is price-elastic: clothing wanted goes 44 / 30 / 24 / 20 / 16 at a market price of 10 / 20 / 30 / 40 / 60. What is true:
- The quantity is reckoned from **last turn's average price**, once, before clearing.
- It is then filled cheapest-first **at whatever each seller asks**. No buyer refuses a dear offer; the dear seller gets what the cheap ones could not supply.
- Clothing's elasticity is -0.55. Below 1 in size, a higher price always brings more money in, for a single seller and for a cartel alike.

**Switch built:** `config.DEMAND_AT_OFFER_PRICE` (off). When on, the city walks down its demand curve: an offer at price p is filled only up to D(p) less what cheaper sellers already sold. `DEMAND_OFFER_ELASTICITY_MULT` scales the elasticities for the experiment.

**Measured** (seed 1700, 30 turns, scripted houses; cash at the end)

| Rule | Both at rule prices: Aguirre / Algodón | Aguirre +25% twice, Algodón -25% twice |
|---|---|---|
| Today | 6,409 / 4,339 | **11,122** / 4,384 (Aguirre at 58 sells 11 a turn) |
| Offer price, elasticities as they are | 6,158 / 4,239 | 8,925 / 3,981 (sells 9) |
| Offer price, elasticities doubled (clothing -1.1) | 6,161 / 5,057 | 5,444 / 3,906 (sells 5, 62 unsold) |

City after 60 turns on seeds 1700, 7, 42: no bankruptcies under any of the three; workers 386-474, household spending 2,400-2,570 a turn, contentment 0.66-0.74 in all. The change moves who sells, not how much the city spends.

**Options**
- **A. Offer price only.** Buyers judge each offer. Dear sellers lose some sales but still gain overall while elasticities stay under 1.
- **B. A plus a reviewed elasticity table.** Goods people can go without (clothing, rum, cigars, chocolate, fine linen, wine) at -1.0 to -1.5; staples (grain, bread, fish) left inelastic. Then overpricing clothing loses, and overpricing bread still pays, which is exactly what a Cabildo price cap on bread (the *tasa*) is for.
- **C. Households as three buyers** (poor, middle, high), each with its own purse and its own limit of what it will pay. Richest result, fixes the pooled budget (B8), largest change.
- **D. Substitution** (cloth for clothing, fish for meat). Later, on top of any of the above.

Recommendation: B now, C as its own piece of work.

### Decision and result (Daniel, 2026-12-02): option B, applied

`DEMAND_AT_OFFER_PRICE = True`. Elasticities changed in `c1600/sim/config.py` (old value kept in a comment on each line):

| Good | Was | Now |
|---|---|---|
| clothing | -0.55 | -1.10 |
| rum | -0.45 | -1.00 |
| cigars | -0.60 | -1.30 |
| chocolate | -0.65 | -1.40 |
| fine linen | -0.70 | -1.50 |
| wine | -0.60 | -1.30 |
| cloth | -0.40 | -0.80 |
| sausages | -0.40 | -0.80 |
| smoked fish | -0.35 | -0.70 |
| grain, flour, bread, livestock, cured meat, fresh and salted fish, paper | unchanged (-0.10 to -0.40) | |

Same scripted test: both at rule prices 6,305 / 5,473; Aguirre raised to 58: 6,259 / 4,087 (8 a turn sold, 53 unsold). Overpricing no longer pays; it does not yet clearly lose.

City, 60 turns, seeds 1700 / 7 / 42: no bankruptcies; workers 364 / 435 / 375 (before 386 / 446 / 474); household spending about 6% lower; contentment 0.62 / 0.70 / 0.73. Employment fell on two of three seeds: dearer goods now go unsold instead of being bought regardless. To watch.

## 25. Second three-agent live run, with the new demand rule (2026-12-02, seed 1700, 30 turns, 0.37 USD)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, cash (worth) | 3,738 (3,965) | 7,159 (9,427) |
| Compañía de Algodón, cash (worth) | 4,380 (4,655) | 4,742 (4,941) |
| Treasury at the end | — | 2,077 |

**What happened**
- **There is a price game now.** Both houses cut on turn 1 and again on turn 3 (37 → 26), then held 26-27 for some twenty turns: parity without a word exchanged. The first run's 42 against 16.6 did not recur.
- **Still no `GREMIO`, `JOIN` or `PETITION`.**
- **Aguirre overbuilt.** 6 → 40 hands by turn 13; ended with 141 pieces unsold (6.3 turns of sales). Woken at turn 21 by "unsold stock passed three turns of sales", it ordered more cloth. It said "sales cover all we make" at turn 27 with over 100 pieces in store, and cut price only at turn 29. Its own lesson said to cut when stock passes two turns.
- **Algodón** beat its rule-driven self for the first time (4,742 against 4,380). Forecasts right 10 of 11 (Aguirre 8 of 12).
- **Governor:** cut the alcabala to 3% on turn 1, then raised it to 6% over turns 4-8 (once "because the city is angry"), then held to "keep accumulating". Treasury 166 → 2,077.
- **Voice:** openers now vary; creeds read as temperaments; lessons arrive whole. Faults: decimals spoken as reales ("26 pesos y 9 reales"), EXPECT reasons twice in English, head counts that mix one workshop with the whole house, one wrong sum (said 38 for a price set at 29).

**Findings**
1. **The houses are told to beat each other, so they have no reason to combine.** The prompt's goal is "end with more worth than your rivals". A gremio lifts both equally and changes no ranking. *Decision for Daniel: what is a house's goal?*
2. **The Governor has no purpose but the treasury and no order that spends.** `TAX`, `TARIFF`, `CAP` and `DENY` can raise revenue or cut spending; nothing puts money back into the city. Hoarding is the only thing his orders can achieve. *Decision for Daniel: what is he judged on, and what may he spend on?*
3. **Unsold stock is seen and not acted on.** With findings now plain numbers, Aguirre read "141 unsold = 6.3 turns" for eight turns and held.
4. Lessons restated at a later reflection kept their first turn stamp (a turn-10 lesson citing turns 21-30). Fixed: the stamp is now the latest turn.

**Changed after this run:** EXPECT reason in Spanish; money spoken in pesos and half pesos only, no reales; HIRE/FIRE answers show the workshop and the whole house; lesson stamp.

### Decisions after the second run (Daniel, 2026-12-02), applied

1. **A house's goal is its own wealth.** The prompt now says so; rank is shown for reference only.
2. **The Governor spends.** `CAP` is replaced by `SPEND <guards|patrols|sanitation|housing|escolta> <PoE per turn | auto>`: it sets what the Hacienda pays on that line every turn, up or down, replacing the rule for that line (`PlayerDirectives.spending_orders`, obeyed in `Governor.allocate_budget`). Limits: twice the line's level of full effect (later three times, and since 2026-12-04 the rule's own cap where larger: see below and `DECISIONS.md` A14); refused if the treasury cannot cover one turn of everything ordered; paid pro rata if it later runs short. His briefing lists each line with what it does, what is paid and its level of full effect, and how many turns of spending the treasury holds. He is told he will be judged on defence, peace, growth and a solvent Hacienda, not on the hoard.
3. Unsold stock ignored by a house: left as is for one more run.

**Open, raised by Daniel's note that the Governor "gets tax income and the Crown's money for defence":** today the Crown's 600 a turn is paid straight to households and never passes through the treasury; the Governor lives on the alcabala and customs alone (about 120-150 a turn). Routing the Crown's defence money (the *situado*) through the treasury would make his spending the main channel of money into the city.

## 26. The situado goes through the treasury (Daniel, 2026-12-02; built)

`config.SITUADO_VIA_TREASURY = True`. Each turn the Crown's 600 (scaled down for a small town, as before) enters the Governor's treasury as the named flow `CORONA:situado`; he pays the garrison, the fortification labourers and the officials from it, in the same proportions as before (poor 200, middle 300, high 100).
- **The rule pays it in full**, so a rule-driven Governor gives exactly the same city as before (checked: identical figures on seed 1700 over 60 turns).
- **A cast Governor may order `SPEND garrison <amount>`.** Paying less keeps the difference in the treasury; guards, patrols and escort lose effect in proportion (unpaid soldiers do not guard); households lose that income.
- Scripted, seed 1700, 60 turns: paying half leaves household spending 9% lower; paying nothing, 22% lower, contentment 0.62 → 0.56, guard effect zero, treasury 17,000. No bankruptcies in either within 60 turns.
- Other spending lines may now be ordered up to three times their level of full effect (was two; the Governor asked for 80 on housing and was cut to 40). Since 2026-12-04 the limit is three times or the rule's own cap, whichever is larger (`DECISIONS.md` A14).

## 27. Third three-agent live run (2026-12-02, seed 1700, 30 turns, 0.35 USD; own-wealth goal and SPEND in, situado not yet)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, cash | 3,738 | 8,814 |
| Compañía de Algodón, cash | 4,380 | 3,731 |
| Treasury | — | 166 → 2,411 |

- **Why Algodón lost.** It cut 30% on turn 1 (36.7 → 25.7) and never moved its price again. It sold out every turn for 29 turns at a margin near 15 and answered each time with one or two more hands, ending at 27 against the rule's 37. Aguirre, buying cloth at 8-9, hired by sixes, eights and tens to 40 and sold 31-35 pieces a turn at 26.9. Algodón was the cheaper seller and was served first every turn: it was short of goods, not of buyers.
- **A real limit helped it lose:** `HIRE` put hands wherever there was most room, so in a house with farm, mill and workshop the model could not aim at its bottleneck. Fixed: `HIRE 6 workshop` (or mill, farm).
- **No gremio, no petition** for the third run, with the own-wealth goal in place. Both houses sat at 26-27 from turn 3 to the end and made money; nothing pressed them.
- **Governor:** eleven orders, all on housing, up and down (40, 20, auto, 40, auto, 30, 40). He asked for 80, 60 and 50 and was cut to 40 each time. He gave no tax order: the alcabala's rise from 4% to 11% was the Hacienda's rule, which raises it as houses grow rich. Treasury still rose.
- **Lessons:** Algodón again wrote "idle for want of cloth → hire at once"; the Governor wrote a lesson about cloth stock. The reflection prompt's own examples named those two situations and were being copied. Removed; the Governor's reflection now has its own register.
- **Voice:** money is now spoken correctly ("casi veintisiete pesos"). One wrong sum again on turn 1 (said 33 for a price set at 25.7).

## 28. Reasoning-model run (2026-12-02, grok-4.20 reasoning, seed 1700, 30 turns; old text format — started before step 1 of the architecture work)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, cash | 3,738 | 6,174 |
| Compañía de Algodón, cash | 4,380 | 5,688 |
| Treasury | — | 166 → 1,139; contentment 0.50 → 0.72 |

- **Both houses beat the rules** for the first time in the same run.
- **Still no `GREMIO`, `JOIN` or `PETITION`.** The stronger model did not explore them either. So the cause is not the model: the houses have no reason or channel to combine (see the architecture review, F4 and step 4).
- **A slow price war:** cut answered by cut, 37 → 21 over 30 turns (Aguirre 37.3 → 33.6 → 28.5 → 25.7 → 24.4 → 20.7; Algodón 36.7 → 31.2 → 28.0 → 25.2 → 21.5). Aguirre wrote it down as a rule: "when the rival goes below me, cut mine". This is the situation a floor price exists for, and neither house proposed one.
- **Lessons are now grounded:** each cites turns and figures ("turns 10 and 12 with 10 and 9 unsold, the cuts in 11 and 13 sold 30 and 28").
- **Governor governed:** housing 10 → 60, guards 15 → 30 when the city turned angry, sanitation 10 → 20; alcabala to 6% on turn 1 "for the emergency"; never touched the garrison. Asked twice for 80 on housing, above the limit of 60 — the typed format now shows each line's limit before he asks.
- **Cost and time:** 1,969 s (33 min) against about 100 s for the fast model. The reported 0.34 USD left out the hidden reasoning tokens; the accounting now counts them, so the true cost of this run is unknown and higher.
- English leak: "el contentment" (from the Governor's trend table). Added to the speech lint.

## 29. First live run with typed JSON orders (2026-12-02, fast model, seed 1700, 30 turns)

| | Rules | Agent |
|---|---|---|
| Casa Aguirre, cash | 3,738 | 5,236 |
| Compañía de Algodón, cash | 4,380 | 6,310 |
| Treasury | — | 166 → 268; contentment 0.50 → 0.64 |

**The JSON path works.** 53 of 53 answers were typed JSON, none fell back to text; xAI accepted the narrowed schema. 12 answers were sent back once for repair. Nearly every decision used all three orders (price, input level and hands together).

**What changed in play**
- **A price war to the floor.** Both houses cut on almost every decision: 37 → 12 by turn 26, where clothing hits its legal floor (30% of base). Both still beat the rules: with demand now elastic (-1.1), a lower price brings more money in, and cloth was cheap. Still no `GREMIO`, even at the floor — the strongest evidence yet that houses need a way to talk (architecture review, step 4).
- **The Governor now spends nearly all he receives:** about 800 a turn with the situado; treasury 166 → 268 (it had grown to 1,100-2,400 in earlier runs). Sanitation and housing set at 40-60, well above their level of full effect (20); the excess is a transfer to labourers, not lost. One order refused: the treasury could not cover the escort he asked for. Paid the garrison in full throughout. Contentment fell to 0.39 at turn 5, then rose to 0.68.
- **Algodón overbuilt again:** 74 hands, making 12 pieces where they could make 62, because its own `STOCK cloth … max 6.5` sat below the market (8.3), so no cloth came. The order was accepted with a warning.

**Faults and fixes**
- **Speech slots misused:** "bajad el precio de la ropa según 31,7 pesos", "60 pesos por vuelta pesos", "25 oficiales oficiales más". The model treated the slot as a change and added units. Fixed: the prompt says a slot is the value after the order and carries its unit, with examples; the filler drops a repeated unit; "el turno" now becomes "la vuelta" (gender).
- **Warnings now earn the repair too**, not only refusals: a STOCK cap below the market, a price under the guild floor, an order trimmed by a limit.
- **Cost doubled:** 0.69 USD (62 calls, 286,000 tokens in) against 0.35. Causes: 12 repair calls, more wakes (41 against 35), and a longer prompt (the order list for a house with three goods). To trim when the harness can measure it: list `GREMIO` and `DUMP` only for a house's main good; cap repairs per run.
