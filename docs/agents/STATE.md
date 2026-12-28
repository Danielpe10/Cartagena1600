# Agents: the state of the agent system

*State page of the agents area. Written 2026-12-21 from the documents and the code named below; nothing here was measured again for this page. Update it when a change lands.*

## What this area is

Any trading house, and the Governor, can be handed to a language model. This area is the brain that asks the model, the way the agents see the order verbs, and the tools that score them. The simulation, and `c1600/orders`, belong to the core area (`docs/project/PARTITION_PLAN.md`).

| Part | Where |
|---|---|
| Briefings, the prompt, the parser, the providers, the offline writer, the spend counter, the run report | `c1600/brain/cerebro_cartagena.py` (class `Cerebro`) |
| What each house and the Governor remember | `c1600/brain/house_memory.py` (`HouseMemory`, `OfficeMemory`) |
| How a cast behaved, counted from its saved memory | `c1600/brain/behaviour.py` |
| The record of one play: calls, decisions, journal, orders, messages, memory | `c1600/brain/run_log.py` (`RunLog`) |
| The books of one play, a store the agent loop's tools will read (L0 of `docs/agents/AGENT_LOOP_DESIGN.md`) | `c1600/brain/books.py` (`Books`) |
| The tools a house reaches for before it orders (L1) | `c1600/brain/loop_tools.py` (`Desk`); `agent_actions.project` behind the `on_project` hook |
| A decision in looks: the conversation with a provider that calls the tools (L2) | `c1600/brain/loop_providers.py` (`Chat`, `run_loop`) |
| The loop in a play: the head, the house's page and agenda, the fix (L3) | `c1600/brain/loop_brain.py`; `Cerebro.loop_decision`, `_decide_by_loop` |
| Undertakings and blockers in the loop: opened in the decision, measured, blocked, lifted, withheld (L4) | `c1600/brain/undertakings.py`; `HouseMemory.undertakings` |
| The verbs, gates, preview, options table, answer schema (read, not owned) | `c1600/orders/agent_actions.py` |
| Trial, score sheet, frozen cases, bake-off | `tools/agent_trial.py`, `tools/agent_eval.py`, `tools/agent_cases.py` (cases in `tests/agent_cases/`), `tools/bake_off.py` |
| The briefings of fixed worlds and what a change takes from them; a reading test of the model on them | `tools/agent_briefings.py` (on PR #162), `tools/agent_quiz.py` |
| Tests | `tests/agents/` (26 files) |

**How a brain meets a simulation.** `agent_actions.wire(brain, sim, GOOD_ES)` is the brain's only way in. It sets text orders, typed orders, the preview, letters, and the per-house help, options table and schema. The tools call it; the server calls it through `spectate._wire`. The brain never touches the world: it returns orders and the gates apply them.

**What one call covers.** With no cast, one call per turn covers up to `CEREBRO_SPEAKERS` houses (default 4), as commentary with one text order each. With a cast (`CEREBRO_CAST`), each cast house that is woken gets its own call, so no two houses share a prompt. The Governor speaks every 4th turn by default (`Cerebro(governor_every=4)`). A cast house is woken by an event or by a check-in every `CEREBRO_DECIDE_EVERY` turns.

**What a speaker answers.** A cast house answers one JSON object: `plan, avoid, orders (up to 3), messages (up to 2), expect, mood, say` (`agent_actions.decision_schema`). `expect` is CUT, HOLD or RAISE for its cheapest rival, scored after 3 turns. `mood` is one of six Spanish words. The old text block (`PLAN / AVOID / ACTION / EXPECT / MOOD / VOICE`) is still used with no cast or with `CEREBRO_FORMAT=text`.

**Rules that hold.**
- An order is defined once, in `agent_actions.VERBS`, and listed in `studio/ontology.json` under `order_verbs`. Read `docs/agents/AGENT_SYSTEM_DESIGN.md` before adding a verb.
- Gates are code: every order, from any actor, passes shape, standing, legality, means and rate. An order the preview would refuse earns one repair call.
- The brain is standard library only; providers are plain HTTP. The briefing is in English, speech in Spanish (A5, A6).
- Every decision call's prompt and raw answer go to `logs/cerebro_journal.txt` (set aside at 40 MB, three kept). Repair and reflection calls do not go there; a play recorded by `agent_eval.py` (with `C16_RECORD_DIR` set, as the bake-off does) keeps every call in its `journal.jsonl.gz`. Every order and its gate result go to `logs/decisions.jsonl`.
- No key means the `offline` provider: rule-written Spanish lines, no cost. A run that reaches its spend ceiling goes on with the offline writer (ruling A1).
- The briefing has a token bound, `BRIEFING_TOKEN_BUDGET` (10,000), and the schema `SCHEMA_TOKEN_BUDGET` (1,550). Since 2026-12-21 the budget is a ceiling (A30): a new line takes its room from the headroom or by trimming another, and a raise needs a review first, measured with `tools/agent_briefings.py`. That day's review took the worst case (`tests/agents/test_briefing_bound.py`) from 9,981 to 9,520 tokens. On 2026-12-22 (#176) the bound was found never to fill "Who you deal with" (10,631 with every count a line prints): a line is now capped in config and the bound fills the tab, 9,882, so 118 tokens (1.2%) were left. Loans made and defaults then moved right after the offers, so a full line counts them (Daniel, 2026-12-22): 9,860 against main's 9,858 that day (#177 had taken it from 9,882 to 9,858), so 140 tokens (1.4%) were left. Debts repaid then joined them (Daniel, 2026-12-22): 9,866 against main's 9,863 that day (#180 had taken it from 9,860 to 9,863), so 134 tokens (1.3%) are left; the full line now names "its word checked" (what the other said that matched the books) instead of counting it. The tool's `write` also runs a world where the cast houses send each other offers; its `compare` lists the facts that left the line they stood on. Nothing caps a house's buildings, and each adds about 95 tokens (QA 2026-12-21, F1 and R2-1), so the bound is not yet a bound in that; the review left it open.

## Providers and settings

Read in `c1600/brain/cerebro_cartagena.py` and `c1600/orders/agent_actions.py`. Keys can sit in a git-ignored `.env` in the project root; a real environment variable wins.

| Setting | Default in code | What it does |
|---|---|---|
| `CEREBRO_PROVIDER` | first key found, else `offline` | `gemini`, `xai`, `anthropic`, `local`, `offline`. `local` is never picked unasked |
| `GOOGLE_API_KEY`, `XAI_API_KEY`, `ANTHROPIC_API_KEY` | none | Checked in that order when no provider is named |
| `CEREBRO_MODEL` | gemini `gemini-2.5-flash`, anthropic `claude-haiku-5-5`, xai asked of the account, local the server's | Model id |
| `CEREBRO_LOCAL_URL` | `http://127.0.0.1:8090/v1` | A local server in the OpenAI chat format. Also `CEREBRO_LOCAL_KEY`, `CEREBRO_LOCAL_MAX_TOKENS` (700), `CEREBRO_LOCAL_THINKING` (on/off), `CEREBRO_LOCAL_EFFORT` |
| `CEREBRO_SPEAKERS` | 4 | Speakers in one call when there is no cast |
| `CEREBRO_CAST` | empty | Houses played by the model, comma-separated; the rest play by rule |
| `CEREBRO_ACTIONS` | 1 | 0: the brain only comments, no orders |
| `CEREBRO_FORMAT` | `json` | `text` forces the old block format |
| `CEREBRO_PERSONA` | unset | `plain`: one neutral "Who:" line for every house (a test setting); any other value is ignored |
| `CEREBRO_DECIDE_EVERY` | 8 | Check-in turns after a cast house's last order. The trial and eval tools use `--every 3` (A19) |
| `CEREBRO_REFLECT_EVERY` | 10 | Turns between reflections |
| `CEREBRO_OPTIONS` | 1 | 0 hides the options table. `CEREBRO_OPTIONS_WORKERS` (0) sets worker processes for it |
| `CEREBRO_MAX_ORDERS` | 3 | Orders one decision may carry, 1 to 3 (for measuring) |
| `CEREBRO_BUDGET_USD` | 2.0 | Spend ceiling of one brain; then the offline writer |
| `CEREBRO_PRICE_IN`, `_CACHED`, `_OUT` | the model's list prices where the brain knows them (`MODEL_PRICES`: Haiku 5.5 is 0.10, 0.01, 0.50); else 1.25, 0.20, 2.50, grok-4.20's; 0 for `local` | USD per million tokens for the spend counter. Until 2026-12-28 every model was counted at grok-4.20's, so a Haiku run read about twelve times its cost |
| `CEREBRO_PRICE_WRITE` | 1.25 times `CEREBRO_PRICE_IN` | USD per million tokens written to a provider's cache (the loop on Anthropic) |
| `CEREBRO_THINKING`, `CEREBRO_EFFORT`, `CEREBRO_THINKING_DISPLAY` | unset | Anthropic only: `off` or `adaptive`; effort low to max |
| `CEREBRO_MAX_TOKENS` | 1200 with thinking off, else 16000 | Anthropic answer room |
| `CEREBRO_TEMPERATURE` | unset | xAI and local only |
| `CEREBRO_TIMEOUT`, `CEREBRO_LANG`, `CEREBRO_CACHE_ID` | 120, `Spanish`, `cartagena-1600` | Seconds to wait for one answer; language of the speech; xAI header that keeps calls on one cache |
| `C1600_JOURNAL_FILE`, `C1600_DECISIONS_FILE` | `logs/cerebro_journal.txt`, `logs/decisions.jsonl` | Where the journal and the decision record go (the tests move them) |

## What is built

| Piece | State | Document |
|---|---|---|
| Typed orders | JSON orders through the same executors; text orders still accepted; schema narrowed to what this house may order now | `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` §7 |
| Verbs | 52 entries in `agent_actions.VERBS` today (house, Governor, Cabildo, guild, debt, intel, works, abasto and Fiel Ejecutor verbs) | `docs/agents/AGENT_SYSTEM_DESIGN.md` §4 |
| Letters | OFFER, ACCEPT, REJECT, SAY between agents, up to 2 a decision; terms checked when offered and when accepted (`c1600/systems/messages.py`) | `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` §8 |
| Options table | Candidate moves played three turns ahead on a copy of the city; houses only | `docs/agents/AGENTS_AND_WORLD.md` §9 (session 24) |
| Lesson check | A lesson carries a WHEN/DO tag and is counted against the house's books; the Governor's are not checked | `docs/agents/AGENTS_AND_WORLD.md` §9 (session 25) |
| Memory M0, M1 | M0: behaviour measures on every sheet, `agent_eval.py --score-run`. M1: orders by kind with the refusal's reason whole; margin per piece. Price-bound part of M2 built (A27) | `docs/agents/AGENT_MEMORY_DESIGN.md` §7 |
| The books (loop step L0) | One SQLite store a play (`c1600/brain/books.py`): the figures of every house in the turn log each turn (rule houses included, a player's casa not), the market, trades, letters, the council, events, and every order the gates decide from any actor (`agent_actions.DECISION_LISTENERS`). Written by the server's run record (`books.sqlite` in the run folder) and by `agent_trial.py` when a play is recorded; a store refuses another world's file; `Books.open_for` drops what came after a save (no host loads one yet). Nothing reads it yet: the tools are L1 | `docs/agents/AGENT_LOOP_DESIGN.md` §4, §10 |
| The tools (loop step L1) | `loop_tools.Desk`: `books`, `orders`, `market`, `house`, `rules` read the store, and `affairs` reads the house's petitions, household, relations and intel as the host wrote them up to the house's turn; `check` (the preview) and `project` (`agent_actions.project`: any orders up to 3 turns ahead, on cash and worth, against changing nothing) go through the hooks. No tool shows another house's books. Called by the loop of L2; nothing in a play calls them yet (L3) | `docs/agents/AGENT_LOOP_DESIGN.md` §5, §10 |
| The loop in a play (loop step L3) | Behind `CEREBRO_LOOP=tools` (off by default) with the play's books: a cast house decides on a page of about 1,000-1,600 tokens (its card, buildings, memory, affairs, open orders and agenda of what is owed) in up to 4 looks, its decision checked once inside the conversation, then gated as in the single pass; with no decision it falls back to the single pass. In the live server an answer more than 2 turns behind the city is dropped and recorded as dropped, the single pass's stand-in included (A31, 8). Recorded in the run's `looks` stream. Local Qwen4: eleven frozen cases once, 11 of 11 passed, 2.1 looks and 149 s a decision (thinking cap 1,500); a 30-turn play, 58 decisions all through the loop, 135 orders passed and 2 refused | `docs/agents/AGENT_LOOP_DESIGN.md` §10 (L3 as built) |
| A decision in looks (loop step L2) | `loop_providers.run_loop`: up to 4 looks of tool calls, then `decide`; Anthropic (cache points, thinking kept, `strict` with a fallback), the local server and xAI (OpenAI form), and a scripted provider for tests. `tools/agent_cases.py --loop`: local Qwen4, eleven frozen cases, two asks each, 22 of 22 passed, 1.1 looks and 126 s an ask, 77% of input cached | `docs/agents/AGENT_LOOP_DESIGN.md` §10 |
| Memory saved | `memory.json` beside the world save; `play_server.py --memory FILE`, refused unless turn, seed and scenario match | `docs/agents/AGENTS_AND_WORLD.md` §8 |
| Wake gate and cast | Business and political triggers wake a cast house; check-in every 8 turns; an election vote is cast again without a call where it can be (A27); a cast house's hands are held by `hold_cast_hands` | `docs/agents/TOKEN_ECONOMY.md` §7 |
| Score sheet | `tools/agent_eval.py`: seeds, repeats, the four ledgers against the rules, balance by A28, behaviour counts | `docs/agents/TOKEN_ECONOMY.md` §8 |
| Frozen cases | `tools/agent_cases.py`, six cases; one decision asked many times and previewed, nothing committed | `docs/agents/AGENT_LITERATURE_REVIEW.md` §2.1 |
| Bake-off | `tools/bake_off.py` with `tools/bake_off_contestants.json`; one sheet per contestant and a `comparison.md` with intervals (`tools/bake_off_stats.py`) | `docs/agents/TOKEN_ECONOMY.md` §8, `docs/archive/BAKEOFF_PLAN_2026-12-15.md` |
| Local models | `local` provider; Llama 3.1 8B and Qwen models played in the bake-off; `tools/local_model_check.py` | `docs/agents/LOCAL_MODELS.md` |
| Plain persona | `CEREBRO_PERSONA=plain`, on `main` since the bake-off merge (PR #109); off by default | `docs/archive/reviews/2026-12/2026-12-18_c16-qa_bake-off-merge.md` |

## What the runs showed

- **The spread is the game.** Two runs of one seed at temperature 0.3 ended +102% and -58% for one house. Judge a change by behaviour counts over at least four runs, not by worth on two or three (2026-12-02, `docs/agents/AGENTS_AND_WORLD.md` §9).
- **One order per decision was worse:** no less repetition, more unsold stock, no letters (session 28, 2026-12-02, same source). Daniel has not confirmed it as a ruling (O17).
- **The repeated move was HIRE**, in 14 of 16 house-runs, into buildings with no input; gates now refuse such hires (2026-12-02 and 2026-12-07, same source).
- **Every guild formed by agents ended in mutual cheating** within about ten turns (2026-12-02, same source). No house spied, made a claim or sold a report in 12 live runs (session 28).
- **Agents repeat orders the gates have just refused**, and cut a price many times running, with the refusal in their books (2026-12-08, `docs/agents/AGENT_MEMORY_DESIGN.md`, "Why now").
- **A 100-turn live game ran unattended**: seven houses and the Governor, xAI, 701 calls, none failed, 6.30 USD. Six model houses (without the baker) ended with 23,105 pesos against 46,376 for the same houses on rules (2026-12-08, `docs/archive/RUN_REVIEW_2026-12-08.md`).
- **Bake-off, 2026-12-14**, seeds 1700, 7 and 42: only Haiku 5.5 with adaptive thinking stood above the rules (+43.4 [+23.9, +63.0]); every other gap was within noise. Thinking paid more than a bigger model. The local Llama 8B had the widest spread and 96 repairs (`docs/agents/TOKEN_ECONOMY.md` §8).
- **Second Haiku sitting**, seeds 1701 to 1703: with thinking +47.5 [+17.6, +77.5], without -3.0 [-71.0, +65.0] (2026-12-14, same source).
- **Qwen4 35B-A3B**, local, without thinking: +24.7 [-18.5, +67.9], not shown above the rules; it copies unneeded fields into its orders (2026-12-14, same source and `docs/agents/LOCAL_MODELS.md` §4).
- **Anthropic refuses the decision schema**, so Claude answers JSON asked for in the prompt; xAI cannot be reached from this laptop (2026-12-14, `docs/agents/TOKEN_ECONOMY.md` §8).
- Live server runs recorded in the documents are xAI's. Claude, xAI and local models are recorded as bake-off plays through `agent_eval.py`. The sitting of 15 December and the 100-turn games of 15 and 16 December are in the records repository (`scriptoutputs/bakeoff_20261215_*`, `bakeoff_20261216_long100*`); no document here states their results.

## What is open

| Item | Where recorded |
|---|---|
| From #92 (merged 2026-12-22 after QA round 4): whether the Governor counts as in play for a house with an open petition or a recent gift (today his gift lines can give way in the tab); Daniel's. The round's other ask, the dealings line's length, is #176 | `docs/archive/reviews/2026-12/2026-12-22_c16-qa_memory-long-run-r4.md` |
| Branch `memorable-events` (2026-12-17): its engine half is #184 (Daniel, 2026-12-22: engine only, under A31's freeze). The marks of each pair and the guild's book are written to the turn log; no page shows them. Its page half (the "Of note" line, `in_play` by marks, the chapters' deeds, the members' book tab) goes to the agent loop's books and a tool (the loop's L1), not to the single-pass page. The old branch was tagged `archive/memorable-events` and deleted on 2026-12-22: the tag holds the handoff note of 2026-12-17 (not on `main`) and the page-half code the loop will rebuild | #184; `docs/project/DECISIONS.md` A29, A31 |
| Three questions for Daniel from that work: answered 2026-12-21 (A30): the budget reviewed, not raised; #92 brought up to date and given a third QA round; one line for the candidate | `docs/project/DECISIONS.md` A30 |
| Branch `plain-persona`: its two commits reached `main` through PR #109; the branch itself remains | git; `docs/archive/reviews/2026-12/2026-12-18_c16-qa_bake-off-merge.md` |
| QA finding 5: the note "QA 2026-12-16, plain-persona", cited in `tests/conftest.py` and the persona test, is in no branch | Same review |
| QA finding 6: any `CEREBRO_PERSONA` value but `plain` is silently off (`cerebro_cartagena.py`, `plain_persona`) | Same review |
| QA finding 7: no document names `CEREBRO_PERSONA` or the plain run's result (this page now names the setting) | Same review |
| Memory steps not built: M2's undertakings and blockers in the single pass (the loop has them since L4), M3 (lessons by relevance, judged on cash and margin), M4 (after runs). A27 asked for the blockers before the freeze of 2026-12-24 | `docs/agents/AGENT_MEMORY_DESIGN.md` §7; `docs/project/DECISIONS.md` A22, A27 |
| A29 (2), the house card in two parts: the engine writes it (#196): what the house makes, its works take and it holds (its buildings; never cash or stock, A32), and the line the house writes with SEEK, never checked: each line an event in the turn log once, stamped with that log's turn, and the house's latest 20 kept (`BOOK_MAX_ENTRIES`). The rule houses and the cast have cards; the player's house has none yet (left for later, Daniel 2026-12-23). SEEK is not on the single-pass page; the loop will offer it and show the cards. (3) and (4), the guild's, the Cabildo's and the family's books and memorable events chosen by the engine, a ruin among them: the engine writes them (#184, #187); the loop will show them. Who reads them (Daniel, 2026-12-22): the guild's book its members, the Cabildo's book any house, the family's book the house and its kin; the loop's tools will hold to it | `docs/project/DECISIONS.md` A29 |
| Run-to-run noise larger than the effects tested | `docs/agents/AGENTS_AND_WORLD.md` §5 |
| Hold a cast house's hands from the start (as built) or only after its first HIRE or FIRE | `docs/agents/AGENTS_AND_WORLD.md` §9, 2026-12-07 |
| Any HTTP 400 or 422 is filed as "schema refused" (`_with_schema`); the code-version stamp hashes line endings and leaves out the engine | `docs/agents/TOKEN_ECONOMY.md` §8 |
| Fallback provider when xAI's limit is hit (decision 1b); grok-4-1-fast, the ruled cheap tier (A15), is not on the account | `docs/agents/TOKEN_ECONOMY.md` §6, §8 |
| Replay of a run without the model | `docs/agents/AGENTS_AND_WORLD.md` §8 (A6); `docs/agents/AGENT_LITERATURE_REVIEW.md` §2.1 |
| Rule houses do not yet have every verb an agent has (A3, ruled, not built) | `docs/project/DECISIONS.md` A3 |
| Bake-off plan decisions 7 to 9 (the vote question, high effort, caching for Claude); not recorded as answered | `docs/archive/BAKEOFF_PLAN_2026-12-15.md` §11 |

## What is next

0. The agent loop's audit (`docs/agents/AGENT_LOOP_AUDIT.md`, 2026-12-21): eight fixes ranked, for Daniel to choose; the first two (the standing vote, the VOTE form's example) are small and touch Mando and Honra directly. Its fix 6 (a refusal told, not hidden) overlaps M2's blockers below. Fixes 1 and 2 are being built on branch `vote-fixes` (2026-12-21).
0b. The agent loop's design (`docs/agents/AGENT_LOOP_DESIGN.md`, 2026-12-21): the brain as a house that queries a store of its books and calls tools, carrying M2 and M5; it proposes building the audit's fixes 3 to 7 inside that loop rather than as edits to the page. Ruled 2026-12-21: yes to all eight (`docs/project/DECISIONS.md` A31). L0, the books, is built (branch `books-l0`), L1, the tools (branch `loop-tools`), L2, providers that call them (branch `loop-providers`: local Qwen4 passed 22 of 22 frozen asks through the tools), and L3, the loop in a play behind `CEREBRO_LOOP=tools` (branch `loop-l3`: 11 of 11 frozen cases, and a 30-turn local play); L4, undertakings and blockers in the loop, is built (branch `l4-undertakings`, 2026-12-24; what it leaves out: `docs/agents/AGENT_LOOP_DESIGN.md`, L4 as built); the reading test with tools is not run. Steps L0 to L4 cost nothing.
0c. Ruled 2026-12-28 (A33): the single-pass page's freeze (A31, 1) is lifted for the MVP. The single pass plays the release; a new line on its page fits inside the token ceiling (A30). L4, undertakings and blockers, is on `main` (#212): in play the undertakings open, are met and go stale, on Haiku and on the local model, and no blocker has yet formed in a run. L5 as designed has not been run; a sitting of the same shape before L4 (2026-12-23, Haiku with thinking, three seeds, 100 turns) left the loop within noise of the single pass.
1. The blockers step of M2 before the feature freeze of 2026-12-24, then M2's undertakings, M3 and M4 (`docs/project/DECISIONS.md` A27; `docs/agents/AGENT_MEMORY_DESIGN.md` §7).
2. Ask a model the frozen cases and keep the table as the "before" for M2 (`docs/agents/AGENT_LITERATURE_REVIEW.md` §6, item 1).
3. Done 2026-12-22: #92 merged after its fourth QA round; the dealings line capped and ordered (#176, #178, #181); `memorable-events` built engine-only (#184), its page half handed to the loop (A31).
4. Then the literature review's order: the city's lesson book with M3, then the judge and the cooperation measures on the score sheet (`docs/agents/AGENT_LITERATURE_REVIEW.md` §6, items 4 and 5).
5. After the bake-off: the leaner order schema (gap 17), the stamp fix, the 400/422 fix (`docs/agents/LOCAL_MODELS.md` §4; `docs/agents/TOKEN_ECONOMY.md` §8).
6. A bake-off that settles it: one score named before the runs, many new seeds, screening then final (proposed, `docs/agents/TOKEN_ECONOMY.md` §8).
7. New local models, in order: Gemma 4 26B-A4B, Nemotron 30B-A3B, gpt-oss-20b (`docs/agents/LOCAL_MODELS.md` §5).
8. Token work T3 to T6: model tiers, cast tiers and a director (`docs/agents/TOKEN_ECONOMY.md` §5).
9. As the cast grows: role profiles (A4), replay (A6), a verb registry (A7) (`docs/agents/AGENTS_AND_WORLD.md` §8).

## Read for a task

| If you work on | Read |
|---|---|
| A new verb, a gate, or what a house is told | `docs/agents/AGENT_SYSTEM_DESIGN.md` (§4 to §8), then `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` |
| Memory, lessons, undertakings | `docs/agents/AGENT_MEMORY_DESIGN.md`, `docs/agents/AGENT_LITERATURE_REVIEW.md` §2.5 |
| Cost, wakes, cadence, the bake-off | `docs/agents/TOKEN_ECONOMY.md`, `docs/archive/BAKEOFF_PLAN_2026-12-15.md` |
| A local model | `docs/agents/LOCAL_MODELS.md` |
| Frozen cases | `docs/agents/AGENT_LITERATURE_REVIEW.md` §2.1, `tests/agent_cases/README.md` |
| What a live game looks like | `docs/archive/RUN_REVIEW_2026-12-08.md`, `docs/agents/AGENTS_AND_WORLD.md` §9 |
| Intel, politics, the Cabildo as the agents use them | `docs/core/INTEL_AND_LIES.md`, `docs/core/POLITICS_DESIGN.md` |
| The four ledgers a cast house is judged by | `docs/world/GAME_CONCEPT.md` §5, §19 |
| Practices for model calls (drafts, none built) | `docs/agents/GUIDE_model_patterns_for_us.md`, `docs/agents/GUIDE_running_our_agents.md` |
| What Daniel ruled (A1 to A29) and what waits | `docs/project/DECISIONS.md` |

## Instruments

| Check | How |
|---|---|
| The area's tests | `python -m pytest tests/agents -m "not slow"`; `python tools/ci_areas.py` says which suites a change needs |
| Score sheet, free | `python tools/agent_eval.py` (scripted player; `--provider` for a model; `--score-run <run folder>` scores a recorded run) |
| Frozen cases, free | `python tools/agent_cases.py` (scripted stand-in; `--provider local --asks 20` for a local model) |
| The brain alone | `python -m c1600.brain.cerebro_cartagena --turns 5 --show-prompt` |
| A bake-off | `python tools/bake_off.py check` is free; `run` costs money and needs Daniel's word |
| Bake-off records | The sibling private repository `../Cartagena1600-records/`, at the paths the documents cite (`docs/README.md`, "Outside `docs/`") |
