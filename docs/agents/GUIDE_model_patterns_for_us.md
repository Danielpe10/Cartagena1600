# Model patterns for Cartagena 1600: a working guide (draft)

This guide picks, from one book, the design patterns that would improve how this project uses language models and image models.
The book is *Generative AI Design Patterns* by Valliappa Lakshmanan and Hannes Hapke (O'Reilly Media, first edition, October 2025). It names 32 patterns.
Everything here is in my own words. It is a **draft for Daniel to approve**; nothing in the project has been changed.
Written 2026-12-15 against the `vista-3d` worktree.

## How to read it

- **[Book]** marks what the book says. **[Ours]** marks my reading of our code and documents, or my inference for our case. The book knows nothing about this project.
- Pattern names and numbers are the book's. Pattern 27 is headed "Degradation Testing" in its own section, and called "Inference Distribution Testing" in the preface and in chapter 8's summary. I use the section heading.
- The three places we use models:
  - **brain**: houses and the Governor decide through `c1600/brain/cerebro_cartagena.py`; orders pass the gates in `c1600/orders/agent_actions.py`.
  - **studio**: images from SJinn, compiled from data by `tools/art/art.py` and `tools/voxel/concept.py`; a reviewer judges screenshots against `studio/crew/qc.md`.
  - **text**: the Spanish voice lines and the chronicle that viewers read.
- No figures for expected gains or costs are given. The book gives none that apply to us, and I have measured nothing.

## 1. The book's patterns that touch us

The "status" and "now?" columns are all **[Ours]**. The "what it is" column is **[Book]**, shortened.

| # | Pattern (book's name) | What it is | Serves | Status here | Now? |
|---|---|---|---|---|---|
| 2 | Grammar | The model's output is held to a schema or formal grammar by the provider or server, instead of asking nicely in the prompt | brain, studio | **Done.** `agent_actions.decision_schema` builds a per-agent schema; providers enforce it (`_with_schema`); the local server holds it. The text parser stays as fallback | no |
| 3 | Style Transfer | Show example input-output pairs (few-shot) so the model copies a style that rules cannot state; for images, a style image plus a control image | studio, text | **Partly.** Studio: one approved reference image per request (`tools/art/style.json` → `reference`). Text: persona words and a register lint (`fill_and_lint`), but no approved example lines | yes (text) |
| 13 | Chain of Thought | Have the model reason in steps before the answer | brain | **Partly.** The decision's `plan` and `avoid` come before `orders`. The book notes steps do not fix a missing fact; our options table supplies the facts | no |
| 17 | LLM-as-Judge | A model scores output against a written rubric | studio, text | **Done for pictures** (`studio/crew/qc.md`: PASS / FAIL / CANNOT TELL, a fresh reviewer). **Missing for text**: nothing judges the Spanish lines as a viewer would | yes |
| 18 | Reflection | Send the answer to an evaluator, feed the critique back, ask again, with a cap on rounds | brain, studio | **Done.** Brain: `agent_actions.preview` then one repair in `Cerebro._typed_orders`; the evaluator is code. Studio: review, fix, re-shoot | no |
| 19 | Dependency Injection | Build the chain so any model step can be swapped for a mock in tests | brain | **Done.** `PROVIDER_CALLS` takes a fake provider (`tests/agents/test_run_report.py`); the brain reaches the world only through the hooks `agent_actions.wire` sets | no |
| 20 | Prompt Optimization | Keep a dataset and an evaluator, and re-tune prompts against them whenever the model changes | brain | **Partly.** `tools/agent_eval.py` is an evaluator over whole runs. There is no fixed set of inputs, and no optimiser | yes (the dataset only) |
| 21 | Tool Calling | The model emits a function call; code runs it and returns the result | brain | **By other means.** Orders are typed JSON, not tool calls; the book calls tool calling an extension of Grammar. Code runs the preview and the options table without being asked | no |
| 22 | Code Execution | The model writes a spec or small program; another system executes it | studio | **Partly, planned.** `docs/view/VISTA_3D_PLAN.md` §6: a local model writes building specs under a schema, the generator writes the blocks | later |
| 23 | Multiagent Collaboration | Several specialised agents share one task, in a hierarchy, as peers, or through a market | studio | **Done in the studio** (director, fresh reviewer, owner approves). The brain's houses are rivals in a simulation, not co-workers: a different thing (section 3) | no |
| 24 | Small Language Model | Use a smaller model within cost and speed limits: distilled, quantised, or backed by a larger one | brain | **Partly.** `call_local` runs a model on the laptop. Tiers by kind of decision (`docs/agents/TOKEN_ECONOMY.md` T3) are not built: one model per brain | yes |
| 25 | Prompt Caching | Reuse whole answers (client side) or the provider's stored state for a repeated prompt prefix (server side) | brain | **Partly.** The prompt is ordered stable-first; the xAI sticky header is built (T1), not confirmed live. Other providers unchecked. No client-side reuse | yes (small) |
| 26 | Inference Optimization | For self-hosted models: batching, speculative decoding, prompt compression | brain | **Partly.** Only "prompt compression" bears on us; the briefing diet (T5) and `BRIEFING_TOKEN_BUDGET` are that idea done in code | later |
| 27 | Degradation Testing | Find the load at which service quality starts to slip, not only where it breaks; watch how it recovers | brain | **Partly.** Missed turns were counted at two speeds (`docs/agents/AGENTS_AND_WORLD.md`, runs of 2026-12-07 and -08). No sweep over cast size and pace; a failed call becomes a missed turn, with no retry | yes |
| 28 | Long-Term Memory | Four memories: working, episodic, procedural, semantic. Prefer extracted facts to raw history | brain | **Partly.** `c1600/brain/house_memory.py` keeps engine-written facts and agent-written plan, lessons, creed. Everything is sent every call; nothing is chosen by relevance (M3 not built) | yes |
| 29 | Template Generation | A model writes templates once; a person reviews them; at run time code only fills slots | text | **Partly.** Speech slots are filled by the engine; the offline writer and `c1600/sim/chronicle.py` are rule-written. No model-written, owner-reviewed bank of templates | yes |
| 30 | Assembled Reformat | Code assembles the facts; the model only rewords them | text, brain | **Partly.** Briefings are assembled by code. The chronicle is never reworded by a model | later |
| 31 | Self-Check | Use token probabilities to flag likely inventions; the simpler form is to give the model a way to say "I don't know" | brain, studio | **The simple form only.** `HOLD` is always a legal order; the reviewer may answer CANNOT TELL. Token probabilities are not offered by all our providers | no |
| 32 | Guardrails | A layer of code around every input and output of the model | brain, studio | **Done.** Gates (shape, standing, legality, means, rate), the speech lint, letters shown as another party's words, `tests/whole/test_guardrails.py`; in the studio, `art.py`'s gates and Daniel's approval | no |
| 11 | Trustworthy Generation | Citations, checks and a human in the loop so answers can be trusted | brain | **In spirit.** Lessons must cite turns and figures and are tested against the books (`HouseMemory.test_lesson`). The book means document search; the likeness is my reading | no |

## 2. Proposals, ranked

Two standing rulings shape all of these. (a) Agent behaviour is not patched with a prompt line per symptom; fixes go into memory design or a game institution such as the Cabildo. (b) The studio's reviewer uses no Gemini key; Gemini is chat only, through Daniel.

### P1. A frozen set of briefings to test any model or prompt on

- **Change.** Save a few dozen real briefings from recorded runs as a fixed test set. Run a model on them with no simulation behind it. Score the answers with code we already have: did the schema hold, would the orders pass the gates, is it the same refused move again, does the speech pass the lint.
- **Rests on.** Pattern 20 (ch. 6) and Pattern 19 (ch. 6). **[Book]** Prompts break when the model changes, so keep a dataset and an automatic evaluator and re-test on them. **[Ours]** We take the dataset and the evaluator and leave out the optimiser framework, since the brain is standard library only.
- **Why first.** **[Ours]** Whole runs of one seed differ more between two runs than between two versions of the code (`AGENTS_AND_WORLD.md` §4.2). Identical inputs remove the part of that spread that comes from runs taking different roads. It also makes the provider bake-off cheap.
- **First step.** Add `tools/briefing_set.py`: read a run's brain journal, write N prompts (with turn, agent, kind) to one JSON file, and replay them through `PROVIDER_CALLS`.
- **Cost.** Small.
- **What could go wrong.** The set goes stale when the briefing format changes; it must be re-cut from a fresh run. It scores single decisions, not a game: a model can look good here and still play badly over forty turns. It complements the score sheet and does not replace it.

### P2. Model tiers: a small model for routine turns, a strong one for the turns that matter

- **Change.** Choose the model by the kind of call, which `_ask` already receives (`kind`): routine check-ins on the cheap or local model; letters, reflection and the Governor in a crisis on the strong one.
- **Rests on.** Pattern 24 (ch. 8), and the worked example in ch. 10. **[Book]** A smaller model can do a narrow task well, and the chapter 10 application keeps three model settings for different trade-offs. **[Book]** has no pattern named "routing"; the choice of which call goes where is **[Ours]**, and is T3 in `docs/agents/TOKEN_ECONOMY.md`.
- **First step.** In `c1600/brain/cerebro_cartagena.py`, one function that returns the model for a `kind`, read from two environment variables, used by `_ask`. Record the model on each row of `call_log`.
- **Cost.** Small to build; medium to prove, because it needs live runs or P1.
- **What could go wrong.** The small model holds the schema but plays worse, and nobody notices because the orders still pass. A house's character may shift between tiers. Measure on P1 and on behaviour counts before trusting it.

### P3. Memory by relevance, chosen in code

- **Change.** Send a house the lessons, order outcomes and pair records that bear on why it was woken, not every tab every time.
- **Rests on.** Pattern 28 (ch. 8). **[Book]** Storing raw history and searching it at run time is slow and hard to debug; better to keep fewer extracted facts that can be looked up in a fixed way. **[Ours]** Our lessons already carry a `WHEN=` tag and wakes already carry reasons, so the match can be exact, with no embeddings. This is M3 of `docs/agents/AGENT_MEMORY_DESIGN.md`, and it is memory design, so it fits ruling (a).
- **First step.** In `c1600/brain/house_memory.py`, a function that orders lessons and outcome rows by match with the current wake reasons; the page takes the top few. Keep a switch to send everything, for comparison.
- **Cost.** Medium.
- **What could go wrong.** The row that mattered is the one left out. An agent that never sees a lesson cannot unlearn it. Check with the behaviour measures in `c1600/brain/behaviour.py` before and after.

### P4. A judge for the Spanish the viewers read

- **Change.** After a run, a model reads a sample of voice lines and chronicle lines and answers fixed yes/no questions: is it period Spanish, free of English and game jargon, does it say what the house actually did, is it a near-repeat of a recent line.
- **Rests on.** Pattern 17 (ch. 6). **[Book]** Judges are lenient and inconsistent. The remedies it lists: yes/no questions instead of fine scales; several criteria instead of one total; a few examples to calibrate; a judge from a different model than the writer; direct comparison instead of comparing two scores. It also reports some evidence that asking the judge to explain itself can worsen its judging.
- **First step.** Add `tools/voice_judge.py`, run on a finished run folder, writing counts beside the score sheet. Use the local model as judge when the lines came from a hosted one. Daniel marks twenty lines by hand once; those are the calibration examples and the check on the judge.
- **Cost.** Small.
- **What could go wrong.** A lenient judge passes everything and gives false comfort. Its findings must not become prompt lines (ruling a): they are a measure, and the fix belongs in P5 or in the lint.

### P5. A reviewed bank of voice templates for houses with no model

- **Change.** A model writes a large set of Spanish line templates with slots (good, price, rival, mood). Daniel, or a reader he trusts, approves them once. The offline writer fills the slots at run time, at no token cost.
- **Rests on.** Pattern 29 (ch. 9), with Pattern 3 (ch. 2) for the tone. **[Book]** When every output cannot be reviewed, review templates beforehand and let run time be plain slot filling. **[Ours]** The first studio review noted that offline lines repeat; the cast is meant to grow to the whole city, and most of it will be extras (`TOKEN_ECONOMY.md` T4).
- **First step.** A data file of templates read by `offline_thought` in `cerebro_cartagena.py` (where it lives: see `docs/project/STRUCTURE.md`). Start with one temperament.
- **Cost.** Medium, mostly Daniel's reading time.
- **What could go wrong.** Slots break Spanish agreement of gender and number. Period wording invented by a model may be wrong and, once approved, is repeated forever. Too many templates to review means the pattern no longer applies; the book says so.

### P6. Calibrate the studio's reviewer and use the second eye as a jury

- **Change.** Keep a small set of past screenshots with known verdicts and show the reviewer two or three as calibration. After fixes, a fresh reviewer re-checks once. File the Gemini chat answer beside the reviewer's and count where they disagree.
- **Rests on.** Patterns 17 and 18 (ch. 6). **[Book]** A reference result steadies a judge; several judges with different views ("LLM-as-jury") reduce inconsistency; a model favours its own kind of output; one round of critique avoids having to define "good enough". **[Ours]** `qc.md` already uses coarse answers and a fresh reviewer. The gap is calibration, and that the first review's fixes were checked by the director and not re-reviewed (`studio/README.md`, 2026-12-01).
- **First step.** Add a "calibration shots" section to `studio/crew/qc.md` naming the files and their verdicts. Gemini stays chat only, through Daniel (ruling b).
- **Cost.** Small.
- **What could go wrong.** The reviewer learns the calibration shots, not the rules. Two lenient judges agreeing proves little. Daniel's approval remains the gate.

### P7. Make the cached prefix a tested property, and replay recorded answers

- **Change.** (i) A test that two successive prompts for one role share the same opening text, so nothing that changes per turn creeps into the part meant to be cached; the run report shows the cached share per provider. (ii) A "replay" provider that returns a recorded run's answers, so the parser, gates and speech can be re-run with no model.
- **Rests on.** Pattern 25 (ch. 8) and Pattern 19 (ch. 6). **[Book]** Server-side caching reuses the state for a repeated prefix and needs the prefix to pass a minimum length; client-side caching returns a stored answer for a prompt seen before. A cache must be dropped when the model version changes. **[Ours]** Replay without the model is asked for in the architecture review (step 7) and is not built.
- **First step.** A test in `tests/agents/test_options_and_wake.py` or a new test file for the shared prefix; then `call_replay` registered in `PROVIDER_CALLS`.
- **Cost.** Small for (i), medium for (ii).
- **What could go wrong.** Replay keyed on prompt text misses after any briefing change; key it on turn, agent and kind, and say plainly that it replays answers and proves nothing about the new prompt.

### P8. Find where the brain starts missing turns, and fall back before it does

- **Change.** A sweep with a stub provider of set delay: cast size against seconds per turn, counting missed turns. Then one retry with a wait, a second provider, and the offline writer last.
- **Rests on.** Pattern 27 (ch. 8). **[Book]** Test for the point where quality starts to degrade, and for how the system recovers, not only for outright failure. The book has no pattern named "fallback"; the retry chain is **[Ours]**, and the fallback provider is open decision 1b in `TOKEN_ECONOMY.md`.
- **First step.** Add `tools/brain_pace.py` using a fake entry in `PROVIDER_CALLS`. No model spend.
- **Cost.** Small for the sweep, medium for the chain.
- **What could go wrong.** A retry that lands after the turn has ended applies a stale order. A second provider mid-run changes a house's voice and play; record which provider answered each call.

## 3. Patterns that do not fit us, and why

- **Logits Masking (1).** Needs access to token probabilities during generation. **[Book]** Few hosted providers give it. Our schema already does the job.
- **Reverse Neutralization (4), Content Optimization (5), Adapter Tuning (15), Evol-Instruct (16).** All need a model fine-tuned on our own data. **[Ours]** Too heavy for a project that changes its briefing weekly and runs on four providers.
- **Basic RAG to Deep Search (6 to 12).** Built for searching large document stores. **[Ours]** An agent's knowledge is its own books, small and structured, and written by the engine. **[Book]** A sidebar in Pattern 6 says a small document can simply go in the prompt. The one future use I can see is period lore for the chronicle (`docs/world/LORE_1586.md`).
- **Tree of Thoughts (14).** Many model calls to explore branches. **[Ours]** The options table explores the branches in code, on the real demand curve, for no tokens.
- **Tool Calling (21) as such.** **[Book]** warns that accuracy falls as tools and parameters multiply, and says not to make the model fill in what code already knows. **[Ours]** Narrowing the verb table per agent (`orders_open`) follows that advice already.
- **Multiagent Collaboration (23) for the brain.** **[Book]** Its agents cooperate on a task, and it reports that errors compound across agents and advises a single agent with a human in the loop where that will do. **[Ours]** Our houses compete inside a game with rules; the engine, not a model, coordinates them. The "market-based" architecture in the book allots tasks by auction and is not a simulated economy.
- **Self-Check (31) with token probabilities.** Not available across our providers. The simple form is in place.

## 4. Open questions for Daniel

1. **P1:** may real briefings from recorded runs be kept in git as test data? They hold no secrets that I saw, but the run folders are git-ignored today.
2. **P2:** which calls count as "the turns that matter"? My list (letters, reflection, the Governor in a crisis) is taken from `TOKEN_ECONOMY.md` T3.
3. **P4 and P5:** who is the judge of period Spanish: you, or a reader you name? A model alone should not be.
4. **P5:** are approved example lines and templates "data, like `style.json`", or do they count as prompt patching under your ruling? I read them as data.
5. **P6:** may old screenshots with verdicts be kept as calibration, given `logs/` is git-ignored?
6. **P8:** when a provider fails mid-run, is a change of voice acceptable on stream, or should the house fall silent until its own provider returns?
7. Should a second book be read against this one before any of this is built? This guide rests on a single source.

## 5. What I could not read, and limits of this guide

- The text was extracted from a PDF. Figures are missing. The summary tables (2-2, 4-1, 5-1, 6-1, 8-2, 9-2) came out with their columns interleaved; I relied on each pattern's own section instead.
- Some symbols were lost, including the formula in Pattern 31.
- I read the opening, solution outline and "Considerations" of the patterns in the table. I skimmed chapters 3 and 4, Patterns 14 to 16, 22 and 26, and most code listings.
- Statuses come from reading documents and code on one branch on one day. I ran nothing. Where a document says "not yet seen in a live run", I have repeated that and not checked further.
- The book's statements about what each provider supports are dated mid-2025 by its authors. Check a provider's current documents before relying on any of them.
