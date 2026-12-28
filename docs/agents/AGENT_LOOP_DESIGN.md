# The agent loop: a house that asks before it orders

**Status:** design of 2026-12-21, ruled the same day: Daniel said yes to all eight rulings of §12 (`docs/project/DECISIONS.md` A31). L0 (the books), L1 (the tools), L2 (providers that call them) and L3 (the loop in a play, behind a switch) are built (§10); nothing else is. · **Owner:** Daniel · **Part of:** the agents area (`docs/agents/STATE.md`). It turns M5 of `docs/agents/AGENT_MEMORY_DESIGN.md` §10 ("a decision in steps", named there and not designed) into the brain's main path, and carries M2 (undertakings and blockers, ruled A22) with it. · **Follows:** `docs/agents/AGENT_LOOP_AUDIT.md` (the loop measured stage by stage), `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` §3 and §6 (the target shape and "the agent as a flow").

**Why this page.** On 2026-12-21 the audit ranked eight fixes, most of them edits to the briefing. Daniel's answer: "we need to think really agentic, more than prompt: tools, a database... 300-turn houses need tools and real agentic magic rather than fancy prompts." This page is that design. It keeps the control side the project already has (the verb table, the gates, the preview, the decision record). It changes how a house comes to know things: it asks for them, instead of being handed a page that tries to answer every question in advance.

---

## 1. What the brain is today, and why a better page will not save it

**The shape.** A cast house that wakes is sent one page (the briefing, up to about 9,500 tokens), answers once with a JSON object, and is asked once more if the preview would refuse an order (`Cerebro._typed_orders`). Every provider call takes one prompt string and returns one string (`call_anthropic`, `call_local` and the others in `c1600/brain/cerebro_cartagena.py`). The preview and the options table are tools in all but name, but the engine runs them and pastes their output into the page. The house never chooses to look at anything. The 2026-12-02 review called the interface "still El Cid's". It still is.

**The page is being asked to be a database.** Every feature since the first briefing has added a line. `BRIEFING_TOKEN_BUDGET` went from 6,000 in early December to 7,000, 9,000, 9,350, 9,600, 9,800 and 10,000 by 2026-12-18. Its comment in the code records each raise and says "the next line must take its room from another". PR #162 (A30) won back 564 tokens and set a ceiling. A page that must say in advance everything a house might need has only three ways to go: it grows, it is cut, or it says the same thing three ways.

**The audit's findings, read as symptoms of that shape.** The audit (`docs/agents/AGENT_LOOP_AUDIT.md` §1 and §2) found five behaviours behind the losses. Each one traces back to the push page or to the single pass:

| Audit finding | Cause in the shape | In the loop (this page) |
|---|---|---|
| "How many price cuts have you ordered?" read right 39% of the time; the page gives three counts under one word | the page pre-answers questions, in prose, three times over | `orders(kind="PRICE")` returns the orders, each with its result; one count, by construction |
| The projection ranks FIRE above HIRE (cash only) | the engine chose the measure and the candidate moves | `project(orders)` on any moves the house names, reported on cash *and* worth as the ledger counts it |
| HIRE 4 in 187 of 194 hires; STOCK max 9 under the market in 88 of 109 | example values in a menu are read as advice | tool parameters carry types, bounds and the house's own figures, never a sample value |
| Politics left undone; votes for a rival | an election is one line on a long page; voting is a chore the house must remember | an **agenda** the engine keeps (what is owed this turn: a vote, an answer, a candidacy), shown first and checked at the end of the loop |
| A HIRE dropped in the repair at turn 1 is never asked again | a refusal lives one retry inside one decision, then is gone | the refusal is a tool result inside the loop, then a **blocker** on an undertaking that the engine lifts when its cause clears |
| A new plan in 55% of decisions; forecasts no better than "always HOLD" | the plan is a paragraph the model rewrites at will | undertakings with measures the engine checks (M2); `expect` dropped |

**Why 300 turns settles it.** A turn is a season (`config.TURNS_PER_YEAR` = 4), so 300 turns is 75 years: heads of house die and are succeeded (`Cerebro._succession`), guilds form and break, a seat is held across several terms. A page of fixed size cannot carry that history. Today it folds older turns ten to a line and drops what does not fit. A store the house can query keeps everything. Each decision costs about the same at turn 290 as at turn 10, because the page stays the same size and the history stays in the store.

## 2. What stays

The design changes the interface, not the control. These are kept as they are:

- **The engine is the only source of truth.** Every fact in the store is written by the engine from the turn log. A house writes only its orders, its letters, its undertakings and its words (`docs/agents/AGENT_SYSTEM_DESIGN.md` §1).
- **One verb table and the gates.** Every order, from any actor, still goes through `agent_actions.apply_orders` and its gates. The loop adds no way round them.
- **The preview and the projection** become tools. Their code stays where it is in `c1600/orders/agent_actions.py`.
- **Waking.** The audit found waking sound (§2.6). The wake gate, the check-in and the news that wakes are unchanged. The loop is what happens once a house is awake.
- **The record.** `RunLog` gains one stream (each tool call and its answer). Nothing else changes.
- **The single-pass brain** stays as a fallback and as the yardstick (§10, step L3), until the loop beats it in a paid sitting.
- **Stdlib only** (A5): the store is `sqlite3`; the providers stay plain HTTP.

## 3. The shape

```
             wake (unchanged)
                  │
                  ▼
   ┌───────── the page: short and fixed ─────────┐
   │ how the game is played (M6)  ◄── cached      │
   │ the house card · the agenda · undertakings   │
   └──────────────────┬───────────────────────────┘
                      ▼
        ┌──►  model turn  ──── tool calls ───►  read tools ──► the books (store, one per play)
        │          │                             check / project ──► the live city, dry run
        │          │                                        │
        └──────────┴──────── tool results ◄─────────────────┘
                   │  (at most N looks)
                   ▼
           decide(orders, letters, undertakings, say)
                   │
             preview ─► one fix inside the loop ─► gates ─► the city
                   │
                   ▼
   record (decision, every look) ─► the engine updates the books, undertakings and blockers
```

One **look** is one model round trip. A look may carry several tool calls; current providers can issue them in parallel, and the brain runs them all before the next look. The loop ends when the model calls `decide`, or when the cap on looks is reached; then it is asked to decide with what it has.

## 4. The books: one store per play

**What.** One SQLite file per play, written by the engine from each turn's log. It holds the same facts the run record already keeps (`run_log.world_row` writes most of them to `turns.jsonl.gz` today), arranged so they can be queried:

| Table | One row per | Written from |
|---|---|---|
| `house_turn` | house × turn: cash, worth (cash plus half the stock, as the ledger counts it), hands by building, made, sold, unsold, input held, price and margin per good, ledgers (Caudal, Mando, Honra, Sombra) | the turn log, every house, the rule houses included |
| `market_turn` | good × turn: price, sold, supply, who sold at what price | the turn log's market |
| `orders` | each order given, by anyone: turn, house, verb, arguments, applied or refused, a typed reason, warning, via (`model`, `standing`, `rule`), the undertaking it served | the gates' results (`apply_orders`) |
| `letters` | each message: from, to, kind, terms, outcome | `turn_log["messages"]` |
| `politics` | each election, candidacy, ballot, seat, motion and vote | the Cabildo's book in the turn log |
| `events` | the memorable events the engine chooses (A29, 4) | the turn log's events |
| `undertakings` | each undertaking: house, aim, measure, opened, state, blocker, closed and why | the brain, checked by the engine (§7) |

**Who sees what.** A house sees its own rows in full. Of the others, it sees what a merchant of the time could: public prices, who sells what, offices, elections, letters addressed to it, and what it bought through intel (`docs/core/INTEL_AND_LIES.md`). The tools enforce this, so the model never sees a rival's books. Principle 4 of `docs/agents/AGENT_SYSTEM_DESIGN.md` §1 is kept by code, not by asking the model to respect it.

**Fed every turn, not by the brain's thread.** In the server the brain runs on its own thread and drops a turn it is too busy for (`Cerebro.submit`). The store must not drop turns, so it is written in the step itself, beside the run record, and the brain only reads it. This also keeps the rule "the brain has no way into the simulation but its hooks".

**Kept with the save.** The file is written beside `memory.json` and the world save. It is loaded under the same check (turn, seed and scenario must match). A recorded play's store goes to the records repository with the rest of its folder.

**The model does not write SQL.** The tools are fixed, parameterised queries. Free SQL would undo the visibility rule, cost tokens on schema, and invite errors. Both books the project has read say that accuracy falls as tools and parameters multiply (`docs/agents/GUIDE_model_patterns_for_us.md`, pattern 21). A query the houses keep needing becomes a new tool.

## 5. The tools

Eight to start, each tested alone before any model uses it.

**Read (they change nothing):**

| Tool | Answers | Built on |
|---|---|---|
| `books(figures, turns)` | the house's own figures over a span, as a small table: cash, worth, made, sold, unsold, input, hands, price, margin, ledgers | `house_turn` |
| `orders(kind, since)` | the house's own orders of a kind, each with what came of it and, when refused, the reason whole | `orders` |
| `market(good, turns)` | a good's price path, how much sold, and who sold it at what price | `market_turn` |
| `house(name)` | another house's public card: what it makes and holds publicly (A29, 2), its offices, its letters with this house, what intel says, and the relation | `politics`, `letters`, intel |
| `rules(topic)` | the game's rules on one subject: a verb, the guild, elections, credit, building and repair. Written once, from the verb table and the design documents | the verb table, M6 |

**Look ahead (dry runs on the live city; nothing is kept):**

| Tool | Answers | Built on | Cost measured |
|---|---|---|---|
| `check(orders, letters)` | what the gates would do now: passed, trimmed or refused, and why | `agent_actions.preview` | about 1 ms |
| `project(orders, turns)` | these orders played up to 3 turns ahead on a copy of the city, against changing nothing: cash, worth, made, sold, unsold, and a rival's answer if asked for | `agent_actions.options` (one move instead of its six) | the six-move table: 0.8 to 1.3 s a house (1600 scenario, seed 1700, turn 20; this laptop, 2026-12-21). One move is about a sixth of that. The 1586 start was not measured |

**Act (they end or shape the decision):**

| Tool | Does |
|---|---|
| `undertake(aim, measure, until)` / `close(id, why)` | opens or closes an undertaking (M2). At most three open (A22, 1) |
| `decide(orders, letters, say, mood)` | the answer. Orders are previewed. A refusal comes back as a tool result, and the model may fix it once inside the loop. Then the gates apply what passed |

**Parameters, not examples.** Each tool's parameters come from `orders_open` and the verb table: the goods, buildings and houses open to this house now, with bounds (a HIRE's size from the free hands and the input on hand; a STOCK cap from the market price). A schema states what is allowed. It never shows a sample value for the model to copy. This is fix 4 of the audit, done by construction.

## 6. The page that remains

What the house is shown before its first look, in a target of about 3,000 tokens against today's ~9,500:

1. **How the game is played** (M6, `docs/agents/AGENT_MEMORY_DESIGN.md` §10). The goal and the four ledgers, how the chain from field to shop makes money, the usual ways to lose, and how each ledger is won (Mando is won at elections: stand and vote for yourself). The same for every house, at the head of the page, so the provider bills it at the cached rate.
2. **The house card.** Cash, worth (labelled as the ledger counts it), hands, stock, prices, place on each ledger, the head and its want. Every figure appears once.
3. **The agenda.** Why the house was woken, and what is owed this turn: a vote in an election it can vote in, a candidacy it may declare, an offer awaiting an answer, a motion before its seat, a contract cried. This replaces the long tabs (letters, debts, censos, the Fiel, the abasto): the agenda gives the item and its count, and the tools give the detail. At the end of the loop, an owed item the house left untouched is named back to it once ("the election is next turn; you have not voted").
4. **Undertakings,** each with its measure, its state and any blocker, as the engine keeps them.
5. **The tools,** sent as the provider's tool definitions, not as prose.

The briefing budget then bounds this page plus the tool definitions. A new system adds a tool or an agenda item, not a tab.

## 7. Memory over many turns

- **Facts** are in the store and are never re-sent: a house asks for what it needs.
- **Purpose** is the undertakings (M2, ruled in A22). An order may name the undertaking it serves. The engine checks each measure every turn and closes what is met.
- **Blockers.** A refusal with a typed reason (the hiring gate already gives one: input, use, unsold stock, a ruin) becomes a blocker on its undertaking. The engine lifts it when the cause clears (cloth arrives, the ruin is rebuilt) and the lifting wakes the house. This is fix 6 of the audit, and what would have saved the Haiku house that kept 3 hands for 100 turns.
- **Lessons** (M3) are drawn at reflection over undertakings that have ended. Reflection uses the same read tools. A lesson is a condition the engine can test against the store, and it is shown only when its condition holds.
- **What does not carry over:** the conversation of one decision. Its looks and answers go to the record. The next decision starts from the page, the store and the undertakings, plus one line on the last decision ("turn 41: cut paño 5% for undertaking 2; takings since: ..."). Nothing accumulates in the prompt, so there is nothing to compact.
- **`expect` is dropped.** It scored no better than always saying HOLD (audit §2.5). A house that wants to know what a rival will do can ask `project` with the rival's answer.
- **Succession.** A new head inherits the undertakings and the store. Only the creed is the new head's to write.

## 8. Providers

A provider call takes a list of messages and a list of tool definitions, and returns text, tool calls or both. Every provider the brain uses can do this, through its own API:

| Provider | Tool calling | To check in step L2 |
|---|---|---|
| Anthropic | native `tools` and `tool_use` blocks; tool calls can be issued in parallel; thinking can be kept between tool calls | the brain sends no `cache_control` today (`call_anthropic`). The loop needs a cache point after the fixed head and after each look, or each look re-buys the page. Tool input schemas may also get round today's refusal of the decision schema (`docs/agents/STATE.md`, "What the runs showed") |
| Local (llama.cpp) | OpenAI-format `tools`; the server already runs with `--jinja` (`docs/agents/LOCAL_MODELS.md` §3), which llama.cpp needs for tool calls. **Measured 2026-12-21:** Qwen4 35B-A3B, thinking off, a toy page with three tools (`books`, `orders`, `decide`) and canned answers, five tries: 5 of 5 ended in a well-formed `decide`, every argument valid JSON inside its schema, 2 to 4 looks, several tool calls a look, 14 to 88 s a decision. It still copies unneeded fields (`"good": "hands"` on a HIRE). The bake-off's Qwen4 plays never used tools (JSON schema only); tool calling on this laptop before was Claude Code on the local Llama 3.1 8B (the `free-claude-code` setup, July 2026) | the 32k context (`--ctx-size 32768`) against a loop of several looks on the real page; tool use with thinking on |
| xAI, Gemini | OpenAI-format tools; Gemini function calling | xAI cannot be reached from this laptop; both are checked when next used |
| Offline / scripted | a fixed policy that calls the tools in a set order, then decides | free, and it exercises every tool and every branch of the loop in the tests |

A provider that cannot call tools gets today's single-pass page. That page is kept, frozen, and no longer grown. (The freeze was lifted for the MVP on 2026-12-28: ruling A33, §12.)

## 9. Time, cost and the live stream

**Time.** In tests, the evaluation tools and the bake-off, the simulation waits for the brain (`background=False`), so the loop changes nothing there. In the live server the page drives the turns and the brain thinks on its own thread, and a loop takes several calls. Proposed: `check` and `project` take the step lock, as the hooks do today, and see the live city. The read tools see the books up to the turn the house was woken on. An answer lands at the next step; one whose turn is more than two turns old is dropped and recorded as dropped.

**Cost.** Measured in L3 on the local model (§10, L3 as built: about 33,000 input tokens a decision, 71% cached, against the single pass's one call on ~9,500); not yet on a paid one. What was known before:
- today's 100-turn Haiku sitting of 16 December cost about 1.20 USD (the audit session's figure);
- a decision today is one call on a page of up to ~9,500 tokens, plus a repair in a fifth to a third of decisions (`docs/agents/AGENT_ARCHITECTURE_REVIEW.md` §8);
- in the loop, a decision is one call per look on a ~3,000-token page that grows by each look's results, with the head cached.

Whether a decision with three looks costs more or less than today's depends on the caching (§8), and is measured before any paid sitting. The spend ceiling of a 100-turn run stays 10 USD for a cast of eight (A27); the cap on looks is the brake.

**The stream.** The houses' tool calls are worth watching. "Casa Aguirre opens its books: paño sold, last ten turns" and "projects hiring six hands" are the visible thinking the December focus asks for (agents that play and can be watched). The view can show each look as a line in the house's panel, from the same record.

## 10. Order of work

Each step is a pull request with its tests, useful on its own, behind a switch until step L5.

| Step | What | Area and level | Proof | Cost |
|---|---|---|---|---|
| L0 | **The books.** The store, written in the step from each turn's log, for every house including the rule houses; marked at each save, so a world loaded from a save can get back its books (`Books.open_for`; no host loads one yet); a test that it agrees with the turn log turn by turn | agents (reads the turn log; writes no simulation state); the listener in `agent_actions._decide` and the writer in `run_record.py` are level 3 | money and counts agree with `turns.jsonl.gz` on a recorded play; the save round trip | free. **Built 2026-12-21** (below), but for loading a kept store with the world |
| L1 | **The tools** as plain functions over the store, the preview and the projection; the visibility rule tested (no tool returns a rival's private figure); `project` on any moves, reported on cash and worth (this is fix 3's measure, built once for the tool) | agents; `project` is a new function beside `agent_actions.options` (level 3) | each tool alone; the audit's reading test (`tools/agent_quiz.py`) asked again with the tools in place of the page: the 39% question should go to ~100% (moved to L3: it needs the loop to call the tools) | free. **Built 2026-12-21** (below) |
| L2 | **Providers with messages and tools,** local and Anthropic first; the scripted provider plays tool calls; caching for Anthropic | agents | a local model answers through tools on the frozen cases (`tools/agent_cases.py`); cached share of input reported per look | free (local). **Built 2026-12-21** (below) |
| L3 | **The loop** behind `CEREBRO_LOOP=tools` (off by default): the short page, the agenda, the cap on looks, the fix inside the loop, the record of each look | agents | frozen cases and the reading test, loop against single pass, local Qwen4, several asks a case; behaviour counts of the audit (votes for self, HIRE sizes, STOCK caps) on a 30-turn local play | free. **Built 2026-12-22** (below; the reading test not yet) |
| L4 | **Undertakings and blockers** (M2) as write tools; blockers from typed refusals; the lifting wake | agents; typed reasons from more gates (level 3) | the starving-house case: a HIRE refused for want of cloth at turn 1 is ordered again when cloth arrives | free. **Built 2026-12-24** (below), without typed reasons from more gates |
| L5 | **One paid sitting:** 100 turns, Haiku with thinking, new seeds, loop against single pass, the score named before the runs (Caudal, A28, with Mando and balance beside it) | — | `tools/bake_off.py` | estimated from L3's cost per decision before it is asked for (the 16 December sitting cost about 1.20 USD); Daniel's word first |
| L6 | **The long game:** 300 turns, the local model first, then one paid run if L5 says so | — | behaviour counts per 50 turns: do undertakings last, are blockers lifted, does the cost per decision stay flat | free, then Daniel's word |

**L0 as built (2026-12-21, branch `books-l0`).** `c1600/brain/books.py`: the facts of §4 except `undertakings` (L4) and the house's public card (A29, 2, not built), in simpler shapes: the council is one row a turn (`cabildo_turn`, its lists as JSON) in place of `politics`, and an order carries its text, verb, arguments, answer and gate, not yet its way in, warning or undertaking (L3, L4). Every order the gates decide reaches it through `agent_actions.DECISION_LISTENERS`, called after the decision record and never for a preview or a projection; a store hears its own simulation only (a weak reference). The server's run record writes `books.sqlite` in the run folder and closes it at the end; `agent_trial.py` does the same when a play is recorded. A new play never writes into another world's file, nor over a play already kept (`Books` refuses both). `Books.mark(turn, save)` notes each save by its file (the run record calls it for `world_latest.sav` and `world_final.sav`: two saves at one turn are two worlds). `Books.open_for(path, seed, scenario, turn, save)` refuses a store of another world, one that ends too soon or one it cannot open, and cuts the file back to the save: the turns after it, the answers letters got after it, and, when the save is named and was marked, the orders and letters given at its own turn after it. No host calls `open_for` yet: a loaded world starts no store of its own. `books.from_turns` rebuilds a store from a recorded server run's `turns.jsonl`. Tests: `tests/agents/test_books.py`, and the books in `tests/agents/test_run_log.py` and `tests/view/test_run_record.py`. Found on the way:
- The rule houses' orders are in the store too: their candidacies (STAND) pass the same gates. The run-record test (seed 1700, scenario `default`) finds 13 rule-house orders in its first three turns (12 STAND and a BID), beside the one order it gives itself; on `cartagena_1600` the same turns hold 14.
- The turn log rounds cash and prices to the hundredth and stock to the tenth, and leaves thread out of its market. The hosts hand the store the market's own prices, so worth matches the score sheet's to within the logged stock's rounding; a store rebuilt from turn logs alone values stock at the logged prices, so its worth differs a little (about half the `house_turn` rows on a 5-turn test; `test_a_recorded_run_gets_the_books_from_its_turn_logs` holds it within 2%).
- A file another writer holds costs a turn about 0.11 s: the turn's write waits 50 ms twice and counts itself failed, and the orders given while it is held are counted lost without a wait; the next turn's write that gets through lifts it. A reader left open costs nothing (WAL on files). In QA's first test sqlite's own 5 s wait, inside the server's step lock, stalled one turn for 96 s (2026-12-21, F1; round 2, N3).
- A player's casa is not in the turn log's houses, so it has no `house_turn` row.

**L1 as built (2026-12-21, branch `loop-tools`).** `c1600/brain/loop_tools.py`: a `Desk` holds one house's tools for one decision, `definitions()` gives them in a provider-neutral form (name, description, JSON schema narrowed to the goods traded, the houses in play and the verbs; about 5,900 characters with a generic order schema), and `call(name, args)` answers a JSON-able dict and never raises. The read tools (`books`, `orders`, `market`, `house`, `rules`) answer from the store up to the turn the house was woken on. `orders` gives one count by what it counts (given, passed, refused; for PRICE, cuts and raises that passed), the question the page answered three ways. `check` and `project` go through the hooks `agent_actions.wire` sets (`on_preview`, and a new `on_project`, which the server also wraps in the step lock). `agent_actions.project` is new beside `options`: any orders (up to the decision's cap), carried out on a copy of the city as they would be in it, then played up to `AGENT_PROJECT_MAX_TURNS` (3) turns ahead with every house's orders carried out too, so a rival's answer to an OFFER lands in the projection (a flag, `_ON_COPY`, keeps the gates from recording anything; the copy's own ledger and counters are put in use first). It is reported for every good the house makes, on cash and on worth as the score sheet counts it, against its own "change nothing" run played the same way, kept for the city's state, one for each number of turns. The options table's copies still run dry, as the single-pass page always had them (frozen, A31). Refused orders come back with the gates' reason, and the city and the books are left as they were. On seed 1700 at turn 20 (1600 scenario), for Casa Aguirre against changing nothing (measured again after QA, with `main` of 2026-12-21 merged): HIRE 4, cash -2 and worth -2; FIRE 4, cash -69 and worth -143; PRICE clothing -10%, cash -106 and worth -110; GIFT 200 to the Governor, -200 on both; about 0.05 s a projection after the first. Its limits, and the read tools' (`LOOP_READ_MAX_TURNS`, `LOOP_ROWS_MAX`), are in `config`. QA's round 1 (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_loop-tools.md`, AMBER) found `project` running the orders dry, so a GIFT, a SMUGGLE or a PROBANZA cost nothing, and its shared run reading every house's "change nothing" cash as +0 in the options table. Round 2 (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_loop-tools-r2.md`, AMBER) found the turns after the orders still run dry, so Obraje de Getsemaní's acceptance of Casa Aguirre's offer of cloth never landed, and five defects the tests let through; all fixed, with tests (each test leaves the city, the gates' flags and tables, the state version and the decision record as it found them). Left as they are: `check` passes an ACCEPT whose deal the executor may still refuse (the preview checks the terms, not the deal; the tool's description says so), and a gate's answer may name a figure of the other house's ("Hacienda San Marcos sólo tiene 121 de raw cotton"), which `orders` and `project` give back whole, `project` before any order is given and as often as the model asks: whether that is a private figure under A31 (5) is Daniel's to say. Round 3 (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_loop-tools-r3.md`, AMBER) widened it: the yes or no itself is the leak, so rewording the answer does not close it. Asking `check` for ever smaller loans against the lender's means gate finds a rival's cash to within a peso in about 20 checks, and since the copy's turns are carried out, asking `project` for ever smaller purchases finds its stock. The cap of 4 looks bounds this in one decision but not across decisions. Daniel ruled (A32, 2026-12-22): the tools stay whole, and each order in `check` or `project` that reaches another house (an ACCEPT or REJECT of its letter, or an order whose `to` or `house` names it; not the Governor) costs one of the decision's looks. `Desk.probes_in` counts an order as a probe when any text in it, in any field, is the name of another house the books have held, or a party's field (`to`, `house`, `son_of`, `about`) names anyone but the house and the Governor (QA's rounds 4 and 5 found a good named in Spanish, then a rival named in `house` beside another name in `to`, slipping past a count that read one field; round 6, a count that let everything through when the store knew no houses, so it now fails closed). Four verbs reach a house they do not name (BRIBE, BID, AYE and NAY, JOIN) and stay free: QA found none of them gives a figure, the host sets `Desk.probe_room` to the looks left, and a call that would go past it is refused whole and spends nothing; the answer says how many looks it spent (`looks_spent_on_other_houses`). QA's search of 21 checks now takes 4 looks a decision, while the rival's cash moves between decisions. A rival's stock is private as its cash is, so the deal's refusal for want of goods no longer says what the seller has ("no tiene 1121 de raw cotton", the amount asked). Tests: `tests/agents/test_loop_tools.py`; the visibility test fails, as it should, when the `house` tool is made to show a rival's cash. Not yet: the reading test with tools (L3), and the house's public card of A29 (2), which `house` stands in for.

**L2 as built (2026-12-21, branch `loop-providers`).** `c1600/brain/loop_providers.py`: a `Chat` keeps one decision's conversation for one provider (`anthropic`, `local`, `xai` or `script`) and `run_loop(chat, desk, briefing)` drives it: the model may look up to 4 times (each look one or several tool calls, answered by the `Desk` of L1) and ends by calling `decide`, whose input is the decision schema. Each step's tokens, cached tokens, thinking and seconds are counted. A call with arguments that are not JSON, or with an unknown tool, is answered with an error and costs a look; a call past the fourth look is answered "no looks left: call decide", and the loop ends after a second such round. Since A32 (2026-12-22) a look whose orders in `check` or `project` reach other houses costs one look for each, at least one: the loop tells the Desk the looks left before each round, the Desk refuses a call that would spend more, and each call is recorded with the look it was made in. A decision written as JSON text in place of the `decide` call is taken; prose gets one reminder. A cut or refused answer is never run. For Anthropic the request carries a cache point on the system text and one at the top level, so each look reads the page from the cache and pays only for its results; thinking blocks go back unchanged; the results of one look go back in one message; `decide` is sent `strict`, and sent again without it if the API refuses the schema. No paid call was made: the Anthropic path is tested on canned answers (`tests/agents/test_loop_providers.py`). For the local server and xAI the same conversation goes in the OpenAI form. `tools/agent_cases.py --loop` asks the frozen cases through the loop and adds a table of looks, endings, tools, tokens, cached share and seconds. A play calls the loop from L3 (below).

The proof, local Qwen4 35B-A3B with thinking on (`docs/agents/LOCAL_MODELS.md` §3), the eleven frozen cases of the A/B set, two asks a case: **22 of 22 passed** (no rule broken, every answer a decision). A single-pass run of the same eleven cases on `main` the same day passed 86 of 88 (eight asks a case); two asks a case is too few to say the loop is better, only that it is not worse and that the local model uses the tools. Per ask: 1.1 looks on average (4 asks decided at once, none reached the cap), 26,400 input tokens of which 77% came from the server's cache, 4,100 output tokens, 126 s. The 40 tool calls: `check` 19, `project` 8, `house` 4, `rules` 4, `books` 3, `market` 2; `orders` was never called. 18 asks ended on `decide`, 4 on a decision written as text. The longest conversation reached 16,800 tokens of the 32,768 the server holds. Found on the way:
- The brain's 120 s timeout is too short for a look on this laptop: a ~13,000-token page with thinking runs past it. The proof ran with `CEREBRO_TIMEOUT=900`.
- The model checks before it decides far more often than it reads its books: `check` is half the calls and `orders`, the count the page answered three ways, is never asked for. Whether a shorter page sends it to the books is L3's question.

**L3 as built (2026-12-22, branch `loop-l3`).** With `CEREBRO_LOOP=tools`, the play's books and a provider that calls tools (`local`, `anthropic`, `xai`), a cast house (not the Governor) decides through the loop (`Cerebro._decide_by_loop`, `loop_decision`); with any of them missing, or when the loop gives no decision, it decides in the single pass as before (`loop_fell_back`). `c1600/brain/loop_brain.py` writes what the model reads: a head the same for every house (the rules of the loop, how the game is played, how a decision is written; cached), and the house's page: its card (money, hands, store, sales, margins, standing), its buildings with their hands and whether each stands, its memory (creed, lessons, plan, last decision), its guild and its affairs, its open orders one line each with today's limits, and the **agenda**: why it is asked now and what is owed this turn (a vote in an election, an offer to it awaiting an answer, a motion in the Cabildo it sits in). The decision is checked by the gates before anything is carried out; what they would refuse or warn of, and an owed item left untouched, go back once inside the conversation, and the second decision is taken as it is (the fix itself costs no look; since the review below, the orders it checks that reach another house do). Orders and messages with nothing in them are dropped first. The orders then pass the gates as in the single pass, and each decision is recorded in the run's `looks` stream (the agenda, the page's size, every call, the fix, the first and last decisions, the tokens). The server gives the brain the run record's books when the switch is on, and writes each turn to them before the brain is asked; `tools/agent_trial.py` does the same, with a store in memory for an unrecorded play. `tools/agent_cases.py --loop` asks the frozen cases through `loop_decision`. The page is about 1,000 to 1,600 tokens (the single pass's about 9,500); the head about 1,100. Tests: `tests/agents/test_loop_brain.py`.

The proofs, local Qwen4 with thinking (`CEREBRO_TIMEOUT=900`), the eleven frozen cases of the A/B set:

| Step | Asks | Passed | Looks a decision | Seconds | Input tokens (cached) | Sent back for a fix |
|---|---|---|---|---|---|---|
| L2, the single pass's page through the tools | 22 | 22 | 1.1 | 126 | about 26,000 (77%) | not asked |
| L3 as first built | 22 | 17 | 3.7 | 218 | 45,200 (87%) | 13 |
| + the page's buildings, every candidate named (the five failures' cases only) | 8 | 8 | 3.8 | 214 | 41,300 (94%) | 1 |
| + empty entries dropped, the house's orders on the page | 11 | 10 | 2.6 | 173 | 34,500 (72%) | 3 |
| + a vote counts as an order, a spoken line is no message; the server's thinking cap 1,500 | 11 | 11 | 2.1 | 149 | 33,100 (71%) | 7 |

The five failures of the first proof were the page's: the Obraje razed in 1586 cut its price twice, as no part of the loop told it its workshop was in ruins (the `house` tool answers for other houses); three votes on an election's eve were refused (for a house not standing, as a fourth order, with no house named), the agenda having named only eight of twelve candidates. The fixes of the last row are an owed vote reminded (three), a HIRE into a workshop short of cloth, a message with no house, an ACCEPT with no number and a fourth order; each second decision passed. The last row changed two things at once (the head's two lines and the cap), measured once a case.

**The 30-turn play** (2026-12-22, local Qwen4, 1586 start, seed 1700, five houses of the cast on the loop, the thinking cap 3,000, the page before the order lines): 58 decisions, all through the loop, none fell back; 135 orders passed and 2 were refused; 3.4 looks and about 42,000 input tokens a decision (81% cached). 36 decisions went back for a fix, 29 of them for a message with every field empty, which the strict schema has the model fill when it means nothing (now dropped). The audit's counts: in a decision the houses voted for themselves 3 times and for a rival 7 times (the standing vote, 19 and 6); 4 stood; HIRE and FIRE moved 2 to 10 hands an order; none of the 12 STOCK orders with a level was warned the price cap would bring nothing. Of 48 houses the five ended 3rd, 4th, 5th, 16th and 31st (the median house is worth about 1,500 PoE). Cañaveral de Ríos let its 20 hands go by turn 8 and stayed idle to the end, by a plan it gave in words: its cane sold at 1.60 under the cost of the hands, hire again above 1.75; its cash rose from 3,322 to 4,538 and it held the Cabildo's offices from turn 12. The play took 3 h 13 min, almost all of it the model's thinking (2 to 4 minutes a house a decision on this laptop at the 3,000 cap; a turn where all five decide, about 15 minutes).

Not yet: the reading test with tools (`tools/agent_quiz.py` reads stored briefings; asked through the loop it needs live worlds), and a single-pass play of the same 30 turns beside it. Open for Daniel: whether a vote for a rival in a decision is a fault to fix or a choice to leave (the audit counted it as one), whether BRIBE, BID, AYE or NAY and JOIN should cost a look in `check` and `project` (A32 left them free), and whether an owed item named back once, then left to the house, is what he wants.

**After the review of 2026-12-22 (branch `loop-l3-fixes`).** Five defects of L2 and L3, each with a test. A decision written as text in place of the `decide` call is now checked once as a call is (it skipped the fix; 4 of the 22 asks of L2's proof ended so), and the note goes back as a message. A server run keeps each loop decision in `looks.jsonl` in its run folder (`Cerebro.on_looks`, `RunRecorder.looks`): only `tools/agent_trial.py` gave the brain a record before, so a live run kept no looks. The `decide` tool's description names what its schema asks (no `expect` in the loop, the orders and messages allowed). A 400 from Anthropic turns strict tools off only when the same request then goes through without them. A decision whose call reaches the spend ceiling is carried out, not thrown away for the single pass's offline writer. And A32 in the fix, on Daniel's word the same day: the fix put up to three orders and two messages to the gates at no cost, so a decision could probe nine times, not four. Each entry of the decision that reaches another house now costs a look when the fix checks it; with no look left it is not checked, is named in the note if one is sent, and goes to the gates as written. Not done here: the spectator page does not show the looks, and ruling 8 (an answer more than two turns old is dropped) is not built.

**Before L5 (branch `loop-before-l5`, 2026-12-22).** Four items the review left for before the paid sitting, each with a test. The spend counter bills tokens written to a provider's cache above plain input (`CACHE_WRITE_FACTOR` 1.25, or `CEREBRO_PRICE_WRITE` in USD per million); it billed them as plain input before, which understated a caching sitting. The read tools, `check` and `project` are now the same text for every house and carry a cache mark of their own, so the next house's first look can read them from the cache; only `decide`, which comes after them, stays narrowed to the house. Two costs: `check` and `project` take any order with a known verb (the gates still refuse what the house may not do), and a house's own name is in the `house` tool's list (asking after itself returns an error that points to its books). Whether the shared tools do come back from Anthropic's cache is not verified: the tests check the request's shape, and a paid call must show cached tokens on a first look. Ruling 8 is built: in the live server a loop answer more than `LOOP_ANSWER_MAX_TURNS_LATE` (2) turns behind the city is dropped, recorded as dropped in the looks row, and the house is not sent to the single pass in its place. The same holds with no decision (Daniel, 2026-12-23): a loop that ends that late asks no stand-in, and a stand-in that comes back that late is not carried out (`loop_standin_dropped`). The cast decides one house after another, so the later houses are the likelier to be dropped; that is accepted. The affairs the single pass reads and the loop did not (petitions, household, relations, intel) are behind a new `affairs` tool, one subject a call (several calls in one round are one look), at most `LOOP_AFFAIRS_LINES_MAX` (30) lines; the page gives one line counting each.

**L4 as built (2026-12-24, branch `l4-undertakings`).** `c1600/brain/undertakings.py`, in the brain only: no gate, no simulation file and no single-pass page changed. The loop's `decide` takes two more fields and each order one more (`loop_brain.loop_schema`): `undertake`, a list of undertakings to open (an aim in the house's words, a figure, its good, at least or at most, a value, and the turns to bring it about, at most 30), `close`, undertakings given up by number with a reason, and `for`, the undertaking an order serves (0 for none). The figures are those the brain reads from each turn's log: a good's stock, the hands making it, made, sold, the house's price and margin per piece; cash, takings and worth. At most three are open (A22, 1); a fourth needs one closed in the same decision. What is wrong with them (a figure the brain cannot check, no room, an order for an undertaking that is not open) goes back in the one fix, and is not opened. Each turn, for each house with an open one (`Cerebro._brief_cast`): the figure is measured; met, the undertaking closes as met; past its turns, as stale; either wakes the house. An order for it that the gates refuse (but for an order they cannot read, or one too many) blocks it, keeping the order, the gates' answer and the typed `lack` the hiring and price gates already give. The blocking order is put to the gates again each turn through the preview; when it would pass, the blocker lifts and the house is woken to say so. That refusal itself no longer wakes the house each turn ("your last order was refused"): the lifting does. While it is blocked, an order for it of the blocking kind that the gates would still refuse is withheld, not sent to them (A22, 2), and kept with the undertaking as withheld; the fix says it will be. The page shows the open undertakings with their figure, value now, turns and blocker, and the two last closed. They are saved with the house's memory (`HouseMemory.undertakings`) and each change goes to the run's `undertakings` stream. The head gained one line on how to use them. Not built: typed reasons from more gates (a refusal without one still blocks and lifts, as the preview decides it), a give-up condition on a figure (only the turns), measures of a building's state, a seat or a debt, the store's `undertakings` table (§4: the brain writes them on its own thread, so they live in memory), lessons drawn over ended undertakings (M3, memory §5.5), and the Governor's (A22, 4: he is not on the loop). The plan field stays beside them. Tests: `tests/agents/test_undertakings.py`, among them the starving house on a real city: a HIRE refused for want of cloth blocks its undertaking, the check-in's HIRE is withheld while the cloth stays out, the house is woken when cloth comes and the gates would pass it, orders it again, and the undertaking is met.

**What happens to the audit's fixes.**

| Audit fix | In this design |
|---|---|
| 1. The standing vote never repeats a rival's vote when the house stands | Being built now on branch `vote-fixes` (with fix 2). Kept: the no-call vote outlives the page |
| 2. The VOTE form names the house itself | Same branch. In the loop, the agenda says "you stand; you have not voted" |
| 3. The projection by worth | Built once, as `project`'s report (L1) |
| 4. Menu examples without bait | By construction: parameters, no samples (L1, L3) |
| 5. Rules and labels that agree with the figures | The page shrinks to figures stated once (L3). The worth label and the building table's tools should still be fixed in the single-pass page while it is the one that plays |
| 6. A refusal told, not hidden | Tool results inside the loop, and blockers after it (L3, L4) |
| 7. Plans checked, the forecast dropped | Undertakings (L4); `expect` dropped (L3) |
| 8. A candidacy lasts until withdrawn | A game rule, independent of this design; ruling 7 below |

## 11. Risks

- **Looks without use.** A model may query a lot and still decide by habit. The guard is the audit's behaviour counts, measured in L3 on the same cases, not the number of looks.
- **Cost runs away.** The cap on looks per decision, the cache, and the spend ceiling bound it. The record shows looks per decision, so a house that always uses the cap is visible.
- **The local model calls tools badly.** Then the local contestant stays on the single pass, and the loop is judged on Haiku. The free steps lose some of their value, so L2 checks this first.
- **The store and the city disagree.** One writer, in the step, tested against the turn log (L0), and loaded only when turn, seed and scenario match.
- **Layers.** The store reads turn logs and lives in `c1600/brain`; it must be listed in `studio/ontology.json`'s `code_layout`. The writer called in the step is the run layer's (`c1600/server`, `tools`), as the run record is today.
- **Two brains to keep.** While the switch is off, the single-pass page is frozen: no new tabs. A new system goes to the agenda and a tool. (Lifted for the MVP on 2026-12-28, ruling A33: two brains are kept for now.)

## 12. Rulings asked of Daniel

1. **Direction.** The loop of this page becomes the brain's main path, built in the order of §10. The single-pass page is frozen (no new lines) and kept as a fallback and a yardstick until the loop wins the paid sitting (L5). **Amended 2026-12-28 (ruling A33, `docs/project/DECISIONS.md`): the freeze is lifted for the MVP. The single pass plays the release and its page may grow again inside the token ceiling (A30). Daniel ruled after two sittings showed no gain for the loop: on Haiku with thinking it ended within noise of the single pass over 100 turns (2026-12-23, before L4), and with L4 on, 32 of 37 decisions made no look (2026-12-27, 30 turns).**
2. **The store.** One SQLite file per play (stdlib), written by the engine every turn for every house including the rule houses, saved beside the world and the memory.
3. **Fixed queries.** The model calls named tools. It never writes SQL.
4. **Looks per decision.** Proposed: at most 4, each able to carry several tool calls, then a decision. Measured in L3 and changed by Daniel's word only.
5. **Visibility.** No tool returns a rival's private figure. Only public facts, the house's own letters and offices, and what intel bought.
6. **The audit's fixes 3 to 7** are built as parts of L1 to L4, not as edits to the page, except the two labels named in §10 (worth, and tools in the building table).
7. **Fix 8, the audit's ruling:** a candidacy lasts until the house withdraws it (or loses its standing), as a rule house's does in effect. Proposed: yes. It turns a chore repeated every election into one decision, and the agenda then owes only the vote.
8. **The live server:** an answer from the loop may land at the next step, and one more than two turns old is dropped.
