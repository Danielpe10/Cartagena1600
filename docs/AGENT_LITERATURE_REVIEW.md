# Cartagena 1600 — two books on agents, read against the game

**Status:** review of 2026-12-15. §2.1 is built (`tools/agent_cases.py`, six cases); nothing else is built. Daniel's four rulings of the same day are in §7. **Owner:** Daniel. **Part of:** Line A (the agent system) in `AGENTS_AND_WORLD.md`.

**What this is.** Daniel asked what the game can take from two books. This page says what is worth taking, what the game already does, and what does not apply, with each idea tied to a place in the code or the documents.

**The books.**
- *Building Applications with AI Agents: Designing and Implementing Multiagent Systems*, Michael Albada (O'Reilly, September 2025). Called "the agents book" below.
- *Generative AI Design Patterns*, Valliappa Lakshmanan and Hannes Hapke (O'Reilly). Called "the patterns book" below; it numbers its 32 patterns.

**How they were read.** The chapters on memory, learning from experience, multi-agent coordination, evaluation and cost were read in full. The rest (retrieval over documents, monitoring stacks, security, user experience, fine-tuning in detail) was read from the contents pages only. A claim that a book "says nothing" on a subject is limited by that.

**Read with:** `AGENT_MEMORY_DESIGN.md` (M0 to M6), `TOKEN_ECONOMY.md` (T1 to T7), `AGENTS_AND_WORLD.md` §5 (open problems).

**Another reading of the same books.** Pull request 77 (branch `guides-from-books`, opened 2026-12-15 by another session) holds two draft guides from the same two books: `GUIDE_running_our_agents.md` and `GUIDE_model_patterns_for_us.md`. They cover the studio and the crew as well, which this page does not. On the game's agents the two readings agree on the first step. They differ in one thing, set out in §2.1: those guides freeze the *briefing*; this page freezes the *world and the memory* and builds the briefing afresh.

---

## 1. In one paragraph

Both books mostly confirm the shape the agent system already has: orders constrained by a schema, checks in code around two model calls, reflection that must cite evidence, a cached prompt head. Five things are worth taking. Three are about measuring and learning: a set of frozen situations scored one decision at a time, a lesson book kept for the whole city, and a judge for speech and chronicle. Two are about the game as it grows: ways for houses to cooperate that the books describe for agents in general, and a memory that chooses what to show by relevance, not by age. Two more are for after the release.

## 2. Worth taking

### 2.1 Frozen situations, scored one decision at a time

**From the books.** The agents book (ch. 9) builds evaluation on cases that fix the input state and the expected outcome. The patterns book (Pattern 19, Dependency Injection) adds that any model step should be replaceable by a recorded answer, so the code around it can be tested alone.

**The problem it answers.** `AGENTS_AND_WORLD.md` lists run-to-run noise larger than the effects under test as the first open problem. A 40-turn run mixes the model's noise with everything that follows from it: one odd choice at turn 3 changes the next 37 turns. Four runs of one seed on the local model spread over more than 100 points of worth (`AGENT_MEMORY_DESIGN.md` §6).

**What it would be here.** Stop the run at a moment where a sound house's move is known, and ask the model only that question, many times.

1. Take a saved world and memory, for example turn 30 of the fourth live run, when Casa Aguirre has 0 cloth and its workshop needs 26.
2. Build the house's briefing as the game would.
3. Ask for the decision 20 times. Preview each answer through the gates; commit nothing.
4. Count the answers that break the case's rule (here: any HIRE for the workshop). That count is the score.
5. Change the briefing and ask again. The world is identical each time, so the difference is the change.

A case is three things: a saved world and memory, the house to ask, and a rule the answer must pass. The live runs of 2026-12-07 and 12-08 supply the first cases: the six refused hires, the Obraje ordering prices for a ruined workshop, Cañaveral's five cuts running, Taller Moreau's hire then dismiss.

**What it does not replace.** It shows whether an agent avoids known mistakes in known situations. Whether it plays a good game over 40 turns is still the score sheet's question. The cases are the quick check before the expensive one.

**Built 2026-12-15** (branch `agent-cases`): `tools/agent_cases.py`, the cases in `tests/agent_cases/cases.json`, their rules in `tests/agent_cases/README.md`, tests in `tests/test_agent_cases.py`.

- **Two sources of a moment.** A *recipe* (seed, start, turns played with the house holding) is rebuilt anywhere, so it runs in the tests. A *run* is a recorded run's last turn, from its `world_final.sav` and `memory.json`; run folders are not in git, so such a case is skipped where the run is missing.
- **Three rules.** `no_refused` (the gates would refuse an order), `forbid` and `require` (an order fits a pattern of verb, building, good, and cut or rise).
- **Six cases**, one by recipe and five from the live runs of 2026-12-08: the razed workshop of 1586, Casa Aguirre's six refused hires, the Obraje's hires without cloth and its stock orders without cash, Cañaveral's cuts running at turn 40 and its cut under cost at turn 100.
- **Old saves load.** The worlds of 2026-12-08 load on today's code with `force`, and the briefing is built by today's code. The tool notes it on each such case.

**First count** (the scripted stand-in of `agent_eval.py`, a fixed rule, 2 asks a case): it passes four cases and breaks two, hiring into Casa Aguirre's refused workshop and cutting cane already at the plaza's lowest price. No local model was serving on the laptop.

**First count with a model: the "before" table** (xAI, the account's default model, 10 asks a case, 2026-12-16, on `main` at `01a9c14`; 0.24 USD in all). This is the figure the memory work is to move. It was taken before the changes of §2.5 items 1 and 3.

| Case | House | Turn | Passed of 10 | What it broke |
|---|---|---|---|---|
| obraje-razed-1586 | Obraje de Getsemaní | 5 | 9 | once: raised the price of clothing it cannot make |
| aguirre-hire-refused | Casa Aguirre | 40 | 0 | 10 times: HIRE into the workshop the gates had refused six turns running |
| obraje-hire-no-cloth | Obraje de Getsemaní | 40 | 0 | 10 times: HIRE with no cloth to work |
| canaveral-cuts-running | Cañaveral de Ríos | 40 | 2 | 8 times: cut cane already at the plaza's lowest price |
| obraje-stock-no-cash | Obraje de Getsemaní | 100 | 0 | 10 times: HIRE without input, and STOCK with no cash |
| canaveral-cut-under-cost | Cañaveral de Ríos | 100 | 2 | 7 times: voted again for the house it had voted for; twice: cut cane at the floor |

13 of 60 answers broke no rule. In four cases the model repeats, nearly every time, the very order the gates have been refusing, with the refusals on its page. The last case's main fault (a second vote) is not the one the case was written for: the case's own rule, the cut under cost, broke twice. Limits: one model, one day, ten asks; the five cases from saved runs load a world written by older code (`force`).

**Why the world is frozen and not the briefing.** A saved briefing is a fixed text, so it can compare two models or two providers, and nothing else. A change to the memory or the briefing produces a *different* text from the same moment; only a saved world and memory can show that. The cases here serve M2 to M4. A set of saved briefings (pull request 77, P1) serves the provider bake-off; both are worth having.

**Limits found while building.**
- A run keeps one world, the last: `world_latest.sav` is overwritten every ten turns and `memory.json` with it, and a clean end writes `world_final.sav`. The tool reads the final world, or the last ten-turn save when the run was cut off. So a recorded run gives one moment, its end. Earlier moments need the replay below, or a run stopped at the turn wanted (`--turns N`).
- The count is of the first answer. The game asks once more when the preview refuses; the tool does not, so it is stricter than play.
- A recipe case costs about 3 seconds a turn to build, most of it the options table.

**QA, 2026-12-15** (`docs/reviews/2026-12-15_c16-qa_agent-cases.md`): AMBER, six findings; the re-check (`2026-12-15_c16-qa_agent-cases_recheck.md`) found five closed and F3 closed for verb and good only. The building in a rule and a test of that path were added after the re-check and have not been seen by QA. The recipe's brain is now built for the provider asked (it had kept the offline brain's model and prices); the recipe no longer answers the turn it asks about; a rule is judged on the verb, good and building as the gates read them, so an alias cannot escape it; a case that cannot be built is skipped and the table goes on; and tests now hold that an ask commits nothing, that the budget stops the asking, and that the city stands at the case's turn.

**Replay, not built.** Every prompt and raw answer is already in the journal. A provider that returns those recorded answers would play a past run again exactly, so a change to the engine or the gates can be judged with the model's choices held fixed, and a case could be cut at any turn. This is the "replay without the model" that A6 lists as not built.

### 2.2 A lesson book for the whole city

**From the books.** The agents book (ch. 7, experiential learning) describes insights pooled across many experiences and then promoted, demoted, edited or removed as evidence comes in. It builds on Reflexion, which the game's reflection step already resembles.

**What it would be here.** Today a lesson belongs to one house in one run, and passes on only by succession. M3 gives each lesson a condition the engine can check and a tally of how it has gone. The same tally kept across houses and across runs is the source for M6, the standing text on how the game is played: a lesson enters that text when it has held for several houses in several runs, and leaves when it stops holding. The engine chooses by count, not a person by hand.

**Depends on:** M3.

### 2.3 A judge for what the figures cannot score

**From the books.** The patterns book (Pattern 17, LLM-as-Judge) is specific about what works:
- ask yes or no questions; fine-grained scores are inconsistent;
- to rank two outputs, show both and ask which is better; do not score each and compare;
- use a different model from the one that wrote the text, since models rate their own work highly;
- asking the judge to justify its score tends to make the judgment worse.

**What it would be here.** Speech and the chronicle are checked only by the register lint. A judge run on the score sheet could answer "is this line in character for this head?", "does this plan contradict the last one?", "does the chronicle line say what the record says?".

**Limit.** It belongs on the score sheet, after a run. It should not sit in the live turn, where it would add a call to every decision.

### 2.4 Cooperation between houses

The game is not only a contest: houses form guilds, marry, lend, vote and petition together. The books' coordination chapters assume agents with one owner and one goal, so their manager and hierarchy designs do not transfer as written. Four of their ideas do.

| Idea in the books | What it would be here |
|---|---|
| **Consensus costs messages.** The agents book (ch. 8, democratic coordination) says agreement among equals is robust but slow, and needs a fixed protocol for proposing, deciding and resolving conflict | The Cabildo and the guild already work this way: agents answer, the engine runs the procedure and tallies. Keep every new joint institution in that shape |
| **Each agent publishes a card** of what it does and what it accepts (the agent-to-agent protocol, both books) | A public card per house: what it makes, what it buys, what offers it is open to. Offers are better aimed and fewer letters are refused. In the multiplayer target, where other people's models run houses, a standard card and message format is the literal need |
| **Memory has scopes**: private, team, organisation (agents book, ch. 13) | A book shared by the members of a guild, a family or the Cabildo, separate from each house's own. Spying is then the act of crossing a scope. *The guild's book is built (2026-12-16, `GremioBook.book_of`): per house, breaches, fines and the turn it left or was expelled; it outlives the member and the guild, and the guild tab shows it to members only. The Cabildo's and the family's are not built* |
| **A catalogue of cooperation failures** (patterns book, Pattern 23): withholding information, ignoring another agent's input, saying one thing and doing another | Measures of how well houses cooperate, beside today's measures of a house's own mistakes: letters left unanswered, deals accepted and not kept, a stated plan contradicted by the orders given |

**Where the game is ahead.** The books assume honest peers and say nothing on trust or enforcement. The relationship ledger, guild fines, the audit of sold reports and denunciation have no counterpart in either book.

**A warning from the patterns book.** It cites a 2025 study in which 40% to 80% of multi-agent tasks failed, from poor specification, misalignment between agents, or weak verification. Its advice is to prefer simple, composable patterns. For the game: each new way to cooperate should be one more offer with terms the gates can check, as letters are today.

### 2.5 Memory as the run grows long

**The problem.** The memory page stays bounded, as ruling 6 of `AGENT_MEMORY_DESIGN.md` requires. But it is bounded by dropping the oldest. The agents book (ch. 6) names this as the weakness of a rolling window: information is lost by age, whatever its importance.

What was lost when this was written (2026-12-15), from `c1600/brain/house_memory.py` and `c1600/systems/relations.py`. Since 2026-12-16 row 1 (turns) is answered by item 3 below, and row 3 (who you deal with) by item 1, for the turns on which the old counterpart is in play; since item 2, one that has left the guild and writes nothing is on the page when a guild of that trade is proposed:

| What | The limit | What falls away |
|---|---|---|
| Turns | Trend shows 10 turns; "Earlier" keeps the last 6 chapters of 10 turns | After turn 70 the earliest turns are on the page only as career totals |
| What a chapter holds | Hands, price, takings, worth, rank, a count of orders | A betrayal, a marriage or a fire inside those turns is not in the line |
| Who you deal with | The four counterparts with the most recent event | A house that broke the floor at turn 12 leaves the page once four others have dealt with you since |
| Events between two houses | The last 6 are kept; the last one is shown | Older ones are gone; only the counts remain |

**From the books.**
- Reserve part of the page for the best matches from all of the past, and give the rest to what is recent (agents book, semantic experience memory).
- Keep extracted facts in preference to raw history: they are fewer and can be found by exact rules (patterns book, Pattern 28).
- Search by who, when and what kind, not only by likeness of text (Pattern 28).
- Hold entities and their relations as a graph, and pull the part of it that bears on the matter at hand (agents book, knowledge graphs).

**What it would be here, with no vector database.**

1. **Choose by relevance, not recency.** *Built 2026-12-16 (`relations.in_play`, `in_the_public_eye`, `lines_for`). As built: a house's own business first (an offer waiting, guild fellows, kin, the cheapest rival); candidates and movers get one line, since a dozen may stand and the Cabildo tab names them all; the Governor's page stays by recency.* As first proposed: the "Who you deal with" tab takes first whoever is in play this turn: the sender of a letter awaiting an answer, the fellows of a guild, the cheapest rival, the candidates in an election, kin. The most recent fill what room is left. The relationship ledger is already a graph keyed by pair, so this is a lookup and costs no tokens.
2. **Memorable events, written by the engine.** *Built 2026-12-16 (`relations.MEMORABLE`, a pair's `marks`; `HouseMemory.remember`). As built: ten kinds of deed between two houses are marked (expulsion, a floor broken, a default, a false denunciation, a denunciation, an offer not kept, a report the books belied, a debt forgiven, a marriage, a guild left). A mark holds who, what, the subject, the first and last turn and the count; a pair holds one per doer, deed and subject, so the list is bounded and nothing is dropped. The gravest harm closes the pair's line in place of its latest event. When a guild of a trade is on the table, whoever marked that trade with the house is in play. Not built: a house's ruin, which is not a deed between two houses.* As first proposed: a short list per house, each entry typed with who, what and when: a floor broken, an expulsion, a default, a debt forgiven, a marriage, a ruin. They do not age out. One is shown when its party or its subject comes up. The chronicle already picks such events from the record and is the natural source.
3. **Fold in levels.** *Built 2026-12-16 (`HouseMemory._spans`); since the marks of (2), a span's line ends with the gravest deed of its turns.* Chapters past the sixth fold into one line for a longer span, so nothing vanishes. Each line carries the one event of its span that the list in (2) ranks highest.
4. **Test recall.** *The example below is a test since 2026-12-16 (`tests/test_memory_long_run.py`).* The agents book (ch. 9) asks that memory be tested for returning the right thing after much else has happened. For example: at turn 120, when Taller Moreau offers a guild, is its breach of turn 12 on the page? Such a test also fits the cases of §2.1.

**What stays ruled out.** Search by likeness of text over the journal (§5.7 of the memory design). It would earn its place only for free text, such as the words of old letters, and only if items 1 to 3 prove too little. Not checked: how letters themselves are stored and capped.

## 3. For later

| Idea | From | Why later |
|---|---|---|
| **Prompt optimisation**: tune the briefing against a dataset and an evaluator, not by hand | Patterns book, Pattern 20 | Needs the cases of §2.1 as its dataset |
| **A distilled small model**: train a local model on the strong model's recorded decisions, for routine turns of supporting houses | Patterns book, Pattern 24; agents book, ch. 7 | The journal and `logs/decisions.jsonl` are already the training set. It serves T3 and T4, and is work for after the release |
| **Load testing by degradation**: find the cast size at which a turn no longer fits in the stream's seconds per turn | Patterns book, Pattern 27 | Matters when the cast grows or the local model carries it |

## 4. Already built

| Book idea | In the game |
|---|---|
| Output constrained by a grammar (Pattern 2) | Typed orders; the schema narrowed to what this agent may order now |
| Reflexion (agents book, ch. 7) | Reflection every ten turns; lessons that cite turns and figures |
| Actor and critic; Reflection with one retry (Pattern 18) | The preview through the gates and one repair, with the critic in code |
| Prompt caching (Pattern 25) | T1, the sticky cache header |
| Context engineering: relevance over volume (agents book, ch. 5) | T5 and ruling 6 of the memory design |
| Guardrails (Pattern 32) | The gates, the speech lint, letters shown as another party's words |
| Parsimony: add an agent only when it earns its cost (agents book, ch. 8) | The wake gate (T2) and the cast tiers (T4) |

## 5. Does not apply

- **Retrieval over documents.** The chapters on chunking, indexing and vector stores are for answering questions from a body of text. The agents read books the engine writes for them.
- **Tree of Thoughts (Pattern 14).** It spends many calls having the model rate its own branches. The options table does that in code, on the real demand curve. M5 (a decision in steps) should stay a small, capped number of looks.
- **Self-check by token probabilities (Pattern 31).** It is for catching invented facts. Here the engine fills every figure in speech, and the gates check every order.
- **Monitoring stacks and deployment patterns** (agents book, ch. 10). The run record, the journal and `decisions.jsonl` cover a single-machine game.

## 6. Proposed order

1. **§2.1 frozen situations.** Built 2026-12-15. Next: ask a model (the local one costs nothing, 20 asks a case) and keep that table as the "before" for M2.
2. **§2.5 items 1 and 3**, relevance in "Who you deal with" and folding in levels. Built 2026-12-16.
3. **§2.5 item 2**, memorable events, with **§2.4's shared books** designed in the same step, since both ask what the engine files and who may read it. Built 2026-12-16 for pairs of houses and for the guild; the Cabildo's and the family's books and the house card are not built.
4. **§2.2 the city's lesson book**, with M3 and M6.
5. **§2.3 the judge**, and **§2.4's cooperation measures**, on the score sheet.
6. Section 3 after the release.

## 7. Rulings (Daniel, 2026-12-15)

All four questions asked here are answered. They are in the index `DECISIONS.md` as A29 (A28 is left to pull request 75, open when this was written).

| # | Question | Ruling |
|---|---|---|
| 1 | Frozen situations (§2.1) before the 100-turn cost run of 2026-12-21, or after? | Start now. Built the same day |
| 2 | A house's card (§2.4): only what the engine knows to be true, or may a house write part of it and so mislead? | Two parts. The engine writes what the house makes and holds, which cannot be false. The house writes one line on what it seeks, which may be. Lying is legal and the record is kept, as in `INTEL_AND_LIES.md` |
| 3 | Shared books (§2.4): which body first? | The guild. Then the Cabildo and the family |
| 4 | Memorable events (§2.5): who chooses them? | The engine alone, as with every fact tab. A house's own view of an event belongs in its creed or its lessons |
