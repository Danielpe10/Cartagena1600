# Running our agents: a working guide (draft)

**What this is for.** How Cartagena 1600 should run its three teams of AI agents: the studio (art and map), the crew (review of code and documents) and the game's own agents (the trading houses). It compares what one book recommends with what the project does today, and names the gaps worth closing.
**The book.** Michael Albada, *Building Applications with AI Agents: Designing and Implementing Multiagent Systems*, O'Reilly Media, first edition, September 2025. Read from extracted text: figures are missing and code listings were skipped.
**Status.** A draft for Daniel to approve. Nothing here is decided and nothing has been changed in the project.

**How to read the marks.** **[Book]** = the book says this (in my words; chapter given). **[Ours]** = my inference for this project; the book does not say it. Project files are named from the repository root.

## 1. The three teams, for a new reader

- **A. The studio.** One agent (the art director, `studio/crew/art_director.md`) makes art and the map picture. A second, fresh agent (the QA reviewer, `studio/crew/qc.md`) sees only screenshots and a checklist, and reports. Code (`tools/art/art.py`) enforces the order of work. Daniel approves every generated image. Source of truth: `studio/README.md`.
- **B. The crew.** Seven read-only review agents plus a runner (`.claude/agents/`, `docs/project/CREW.md`). Each writes one note in `docs/archive/reviews/` with RED / AMBER / GREEN. Shared rules: `crew/GUIDE.md`.
- **C. The game's agents.** Each trading house can be driven by a language model. It gets a briefing, answers with one JSON object of orders, and code gates check every order (`c1600/orders/agent_actions.py`, `c1600/brain/cerebro_cartagena.py`, `docs/agents/AGENTS_AND_WORLD.md`).

Two rulings of Daniel's bound everything below: **review agents report and never fix**; and **agent behaviour is not patched with one-off prompt lines per symptom** (fixes go into memory design or a game institution).

## 2. The book's advice against what we do

| The book recommends (chapter) | Studio (A) | Crew (B) | Game agents (C) |
|---|---|---|---|
| Use plain code where the output can be fully specified; a model only where inputs vary (1, 8) | Done: gates and slicing are code (`tools/art/art.py`); "derive, don't regenerate" (`studio/README.md`) | Done: tests and the ontology check run in CI; agents only for judgement | Done: only "decide" and "reflect" call a model (`docs/agents/AGENTS_AND_WORLD.md` §2.1) |
| Narrow roles, clear boundaries, least permission (8, 12) | Done: maker and reviewer are separate briefs | Done: tool lists per agent, read-only git (`crew/GUIDE.md`) | Done: standing gate, one verb table (`agent_actions.VERBS`) |
| Maker and critic, with a written rubric (8, "actor-critic") | Done: `studio/crew/qc.md` checklist, fresh reviewer | Done: Tomas reviews, author fixes, Tomas re-checks (`docs/project/CREW.md`) | Partly: preview and one repair, in code; no model critic, and none seems needed |
| Weigh the cost of each extra critic round (8, 2) | **Missing**: rounds are not counted or costed; a stop rule exists only as prose (`art_director.md`) | Partly: re-checks are on call, not counted | Done: one repair, budget stop (`CEREBRO_BUDGET_USD`) |
| Validate each output against a schema; retry; fall back; log (4, 12) | Done for images (`art.py pack`); **missing** for the reviewer's report (free text) | Partly: fixed note layout, not machine-checked | Done: `decision_schema`, gates, a missed call is HOLD |
| Build each context from what the step needs, inside a token budget (5) | Partly: reviewer gets only checklist and shots; the director reads a 960-line README that is mostly log | Partly: five things to read first (`crew/GUIDE.md`) | Done: bounded and tested (`BRIEFING_TOKEN_BUDGET`); the test shows about 1% of room left |
| Memory, short and long term, scoped and open to inspection (6, 13) | Partly: the README log is the only memory | Done: earlier notes, `crew/ACKNOWLEDGED.md`, `docs/project/DECISIONS.md` | Done: `c1600/brain/house_memory.py`; steps M2-M4 of `docs/agents/AGENT_MEMORY_DESIGN.md` not built |
| Learn from failures: keep a short list of lessons, and add, edit and remove them (7) | Partly: "Rule learned" and "Known behaviour of the model" entries; never pruned | Partly: "About my brief" in each note; fed back once, 2026-12-03 | Done: up to six lessons, each tested against the books |
| An evaluation set with expected results, grown with each feature (9) | **Missing** for the reviewer itself; fixed views exist (`tools/qa/shots.py`) | **Missing**: no seeded-fault trial of the reviewers | Done for whole runs (`tools/agent_eval.py`, `tools/golden.py`); **missing** at the level of one decision |
| Turn each failure into a regression case (10) | Partly: a new rule gets a line in `qc.md`; the failing picture is not kept | Done in code (tests named after live runs) | Done: `tests/whole/test_live_run_1207.py`, `tests/core/test_live_run_1208.py` |
| Re-run to tell noise from a real fault (9, 10) | **Missing**: one reviewer run per build | Missing | Partly: seeds and repeats on the score sheet; noise still larger than the effects tested (`docs/agents/AGENTS_AND_WORLD.md` §5) |
| Human approval at stated thresholds, with context for the human (11, 13) | Done, at the strictest setting: every image | Done: only Daniel changes `ACKNOWLEDGED.md`; "Asks" in every note | Done one level up: Daniel approves verbs and gates |
| Count tokens and spend as a metric (2, 10) | Partly: image credits are in the ledger; agent work is not | Partly: a model tier per agent (`docs/project/CREW.md`) | Done: `Cerebro.run_report()`, `docs/agents/TOKEN_ECONOMY.md` |
| Decision logs that let you rebuild why (10, 13) | Partly: `tools/art/assets.json` keeps results and rejections; only one studio review is filed whole in `docs/archive/reviews/` | Done | Done: `logs/decisions.jsonl`, the journal, the run record |
| Add as few agents as the work needs ("parsimony", 8) | Done: two roles | To check: eight briefs to keep true | By design: the cast is the game |

## 3. Proposals, ranked

Each names the smallest first step. None asks a reviewer to fix anything.

### 1. Give the studio reviewer its own test set
- **Change.** Keep a small set of screenshots with known faults (and a few clean ones), each with the checklist items that must fail. Run the reviewer on the set whenever `qc.md` changes or the reviewer's model changes, and count faults found and false alarms.
- **Rests on.** [Book] Ch. 9: an evaluation set gives the input and the expected outcome, is scored by recall and precision, and grows with the system. Ch. 10: failures should be kept as test cases. [Ours] Today nothing tells us whether a checklist edit made the reviewer better or worse. The crew already tests its tests by putting a defect back (`.claude/agents/c16-qa.md`); the studio does not test its reviewer.
- **Serves.** A.
- **First step.** Add `studio/qa_cases/cases.json`: for each case the image file, the expected FAIL items and the review it came from. Start with faults already found (the wall seen end-on, the dark patch in the plaza from the 2026-12-15 note).
- **Cost.** Small to start; medium to keep current.
- **What could go wrong.** The checklist gets tuned to the set (the book calls this "metric overfitting"). The set goes stale when the view changes, as it will from isometric to 3D. Whether screenshots belong in a public repository is Daniel's call.

### 2. Make the reviewer's report typed
- **Change.** Keep the free-text observations, but have the checklist part come back as one structured block (item, verdict, file, place, one line). A script checks it and compares it with the last review: fixed, still open, new.
- **Rests on.** [Book] Ch. 4: validate every model answer against a schema, retry on a bad shape, log it. Ch. 9: structured results make scoring automatic. [Ours] Team C already does this for orders; the studio and the crew compare reviews by reading. Proposals 1, 3 and 6 need it.
- **Serves.** A first; B could adopt the same for the findings list.
- **First step.** Add a "machine part" to the report format in `studio/crew/qc.md`, and a `tools/qa/review_diff.py` that reads two reports.
- **Cost.** Small.
- **What could go wrong.** The reviewer spends its care on the format and less on looking. Keep the observations free, since several of the most useful lines in the 2026-12-15 note are observations no rule covered.

### 3. Count review rounds, and put the stop rule in code
- **Change.** Record each review round per deliverable: date, verdict, items failed, what the round took. When the same item fails twice, the tool says so and the director must change approach and tell Daniel. That rule exists today, as prose.
- **Rests on.** [Book] Ch. 8: a maker-critic loop buys quality with extra compute and is worth it only while that cost is acceptable. Ch. 2 and 10: several agents use more tokens than one, and token use and retry counts should be watched. [Ours] `studio/README.md` records some forty reviews in two days, and the wall came back in reviews 14 to 18 and again in 25 to 31. The rule "stop tuning, change approach" was written after the fifteenth; nothing enforces it.
- **Serves.** A; B for re-checks.
- **First step.** A `studio/reviews.jsonl` written by a small `tools/qa/review_log.py`, with a `status` command that lists items on a failing streak.
- **Cost.** Small.
- **What could go wrong.** The log is not kept up. A counter cannot tell a fault of geometry from a fault of colour, so it prompts a decision; it does not make one.

### 4. Split the studio's memory into rules in force and a log
- **Change.** Move the dated log out of `studio/README.md` into its own file. Keep a short list of lessons, each with its evidence, the date it was last confirmed, and where it is enforced: a gate in `art.py`, an item in `qc.md`, or prose only. Lessons are edited, merged and removed, not only added.
- **Rests on.** [Book] Ch. 5: put into context what the step needs, summarise the rest. Ch. 7: keep a distilled list of insights and revise it (add, edit, remove) as experience comes in. [Ours] The README is the director's whole memory and most of it is history. A lesson marked "prose only" is a candidate for a gate, which is the studio's own habit ("gates in code").
- **Serves.** A; the same test applies to `crew/GUIDE.md`.
- **First step.** Add `studio/LESSONS.md` with the lessons now scattered through the log, without moving anything yet.
- **Cost.** Medium, because other documents point into the README.
- **What could go wrong.** Two files drift apart. History is lost in the move. It touches Daniel's rule that every rule learned goes into the README and `qc.md` in the same session, so it needs his yes.

### 5. An approval packet for Daniel, and written tiers
- **Change.** Daniel still approves every generated image. What changes is what he is handed: one page per decision with the contact sheet, the reviewer's verdict, what changed since the last review, what the reviewer could not judge, and the spend so far. Write down which kinds of work need his eye and which need only the reviewer.
- **Rests on.** [Book] Ch. 13: a person receiving an escalation needs to know what was tried, why it was sent up and what is needed from them; autonomy should widen in stages as trust is earned ("progressive delegation"). Ch. 11: send people the uncertain and the consequential cases, to avoid fatigue. Ch. 12: reviewers of agent output suffer "automation bias" and "alert fatigue". [Ours] The tiers already half exist (derived sprites are made in code); they are not written as a table.
- **Serves.** A; B's "Asks" section is the same idea.
- **First step.** Add `studio/crew/approval_packet.md` (a template), then let `art.py` fill it.
- **Cost.** Small.
- **What could go wrong.** A tidy packet with a SHIP verdict invites a quick yes, which is the bias the book warns of. The packet should lead with what was not checked.

### 6. Two reviewer runs at the boundary
- **Change.** When a verdict decides whether Daniel is shown the work, run two fresh reviewers on the same shots and compare. Items they disagree on are reported as disagreements.
- **Rests on.** [Book] Ch. 9: model output varies between runs, so consistency must be tested. Ch. 10: re-run before calling something a fault. Ch. 11: variance between runs is a signal of uncertainty. Ch. 13: an outside auditor sees what insiders miss. [Ours] The outside eye is already planned (Gemini by chat, `docs/view/VISTA_3D_PLAN.md` §6); the same-model repeat is not.
- **Serves.** A; B for a RED that blocks a merge.
- **First step.** One paragraph under "QA reviewer" in `studio/README.md`, using the tool from proposal 2.
- **Cost.** Small to set up; each use doubles the reviewer's cost.
- **What could go wrong.** Two runs of one model share blind spots. Use it at the boundary only.

### 7. Seeded-fault trials for the crew
- **Change.** A short list of planted defects with the finding each agent should return (a money leak, a magic number, a stale statement in a document, a fake secret). Run it when a brief or a model changes.
- **Rests on.** [Book] Ch. 9, as in proposal 1; Ch. 12 on testing safeguards regularly. [Ours] The first trial of all seven (2026-12-03, `docs/project/CREW.md`) is a baseline, not a test: it had no expected answers.
- **Serves.** B.
- **First step.** Add `crew/TRIALS.md`: the cases, the expected status and findings, and the last result.
- **Cost.** Medium.
- **What could go wrong.** Planted patches rot as the code moves. A planted secret must be described, never pasted (`crew/GUIDE.md`).

### 8. Decision cases for the game's agents
- **Change.** A set of frozen briefings, each with the orders that are acceptable and the orders that are not (for example: an order refused last turn; a workshop with no input). Run each several times on a model and count. This measures a memory design before a long live run is paid for.
- **Rests on.** [Book] Ch. 9: test planning with fixed inputs and expected actions, scored for actions missed, actions not needed and wrong arguments. [Ours] `c1600/brain/behaviour.py` scores behaviour after a run, and `tools/agent_eval.py` scores whole runs, where noise is larger than the effects tested. I found no test at the level of one decision. This is a ruler for steps M2-M4 of `docs/agents/AGENT_MEMORY_DESIGN.md`. It must not become a list of prompt lines, one per case.
- **Serves.** C.
- **First step.** Add `tests/agent_cases/` with a few saved briefings and a `tools/agent_cases.py` that runs them on the local model, which costs nothing.
- **Cost.** Medium.
- **What could go wrong.** The memory design is tuned to the cases. Cases go stale when the briefing's layout changes.

### 9. Replay a recorded run without the model
- **Change.** Feed a run's recorded decisions back into the engine. Then a changed briefing can be shown the same recorded moments and its answers compared with the old ones, without a new live run.
- **Rests on.** [Book] Ch. 10: run a new version beside the old on the same inputs without letting it act ("shadow mode"), and keep failed traces as tests. Ch. 11: validate a prompt change offline before it goes live. [Ours] Replay is listed as not built in `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` §8 and as A6 in `docs/agents/AGENTS_AND_WORLD.md`; I found no replay tool in `tools/`.
- **Serves.** C.
- **First step.** A `tools/agent_replay.py` that replays one recorded run on its seed and checks that the turn log matches.
- **Cost.** Medium to large.
- **What could go wrong.** State kept in modules breaks an exact replay. A replay stops being valid at the first turn where a new order differs.

### 10. One backlog of open findings
- **Change.** A single list of findings still open across studio reviews and crew notes: one line each, with source note, tag, and how often it has come back.
- **Rests on.** [Book] Ch. 11: gather findings in one place, merge duplicates, tag by cause, link the evidence, rank by frequency, severity and effort. [Ours] `ACKNOWLEDGED.md` covers accepted items and `DECISIONS.md` covers rulings; open findings live in about eighty separate notes. Check first whether `docs/archive/STATUS_2026-12-13.md` already does this.
- **Serves.** A, B.
- **First step.** Add `docs/archive/reviews/OPEN.md`, kept by the session that calls a reviewer; Laura checks it against the notes.
- **Cost.** Small to start.
- **What could go wrong.** One more document that goes stale. The agents must not edit it, or the "report, never fix" rule is bent.

## 4. When not to use several agents

- [Book] Ch. 8: start with one agent and add another only when tools or tasks outgrow it; each added agent brings overhead in communication and coordination. Ch. 1: if every output can be described in advance, write code.
- [Ours] Do not add a planner or supervisor agent to the studio. The session that calls the reviewer already plays the manager, and the stages and gates are the plan.
- [Ours] Do not let reviewers call each other or vote. The book describes voting among agents as robust but slow and heavy on messages. The crew's rule that the calling session decides each hand-off is the lighter choice.
- [Ours] Where a check can be a script (object count, palette, a frame-rate floor), it should be a gate. `docs/view/VISTA_3D_PLAN.md` §6 already reasons this way.

## 5. Failure modes the book names, and where we have met them

- **Shared state written by two parties.** [Book] Ch. 12: use operations that can be repeated safely, or that complete fully or not at all. [Ours] Met twice: a full `art.py publish` wiped sprite folders, and a file committed within seconds arrived as its older version (`studio/README.md`, `art_director.md`). Both now have a guard. Parallel sessions in one repository remain the largest risk of this kind.
- **Agents that set each other off.** [Book] Ch. 12: feedback loops between agents need rules of coordination and of conflict resolution. [Ours] The price wars and the repeated hiring are this, inside the game. Daniel's ruling to answer them with an institution (the guild, the Cabildo) or with memory design matches the book's remedy better than a prompt line would.
- **Fluent output that is wrong.** [Book] Ch. 10: agent failures seldom crash; they read well and mislead. [Ours] The plan's point that a judge must look at rendered frames, not at code, is the same lesson, already applied.
- **A manager as the single point of failure.** [Book] Ch. 8. [Ours] For us the manager is the calling session. Its context is the weak point, which is one more reason for proposals 3 and 4.

## 6. The book advises against, and we do it

1. **Judging by eye from a single run.** [Book] Ch. 9 warns against "eyeballing" and gut feeling. [Ours] The studio's verdicts come from one reviewer run with no measure of the reviewer. For team C this was true on 2026-12-02 (architecture review, F8) and is partly mended by the score sheet; the noise problem is still listed as open.
2. **A human reviewing every output, for good.** [Book] Ch. 13 treats this as the first stage of a progression, and Ch. 11 and 12 warn that reviewing everything tires the reviewer. [Ours] Daniel approving every image is a ruling and has reasons (shared credits, the look of the game). The book's caution is about fatigue, not about the rule. Proposal 5 keeps the rule.
3. **A review loop with no cost bound.** See proposal 3.

I found no case where the project does something the book calls outright wrong.

## 7. Does not carry over

- Monitoring stacks, dashboards and alerts for a live service (Ch. 10). We run on one laptop; the files in `logs/` and the run record do this job.
- Canary releases, A/B tests and bandits (Ch. 10, 11): they need user traffic we do not have. Only shadow mode carries over (proposal 9).
- Fine-tuning (Ch. 7), vector stores and knowledge graphs (Ch. 6). An agent's memory here is a few tabs written by the engine; search by similarity solves a problem we do not have.
- Automatic prompt optimisers (Ch. 11). They tune wording against a metric, which is close to the per-symptom patching Daniel ruled out, and our noise would mislead them.
- Agent-to-agent protocols, message brokers, actor frameworks and workflow engines (Ch. 8). Our agents meet through files, or through the engine's own letters.
- Network zones, access roles for an enterprise, and compliance frameworks (Ch. 12, 13). Sofia's brief covers what applies to a public repository.
- GPU scaling (Ch. 2), voice and video interfaces (Ch. 3), swarms and self-designing agent systems (Ch. 8).
- Self-reported confidence scores with fixed thresholds (Ch. 11). The reviewers' CANNOT TELL does the same work without an invented number.
- The human roles of Ch. 13 are written for firms. Only the idea of staged trust carries over.

## 8. What I did not read

Read in full or nearly: chapters 8 (up to automated design), 9, and the parts of 5, 6, 7, 10, 11, 12 and 13 on context, memory, reflection, monitoring patterns, human review, safeguards, internal failures and escalation. Skimmed: chapters 1 to 3. **Read thinly: chapter 4 (tool use), apart from its section on validating and retrying tool calls.** So this guide says little on tool design beyond three points [Book]: keep tools modular (Ch. 2), expect worse choices as one agent's tool list grows (Ch. 8), and test each tool alone (Ch. 9). [Ours] Team C already narrows its 45 verbs to what is open to one house at one moment. No chapter's text was unreadable; figures are absent and some characters are garbled.

## 9. Open questions for Daniel

1. May a set of test screenshots live in the public repository (proposal 1), or must it stay on the laptop like `art_raw/`?
2. Is there any class of studio output you would let pass on the reviewer's verdict alone, or does "every generated image" stand with no tiers?
3. Should the rule "same item fails twice: change approach" stop the tool, or only warn?
4. May the studio's log be moved out of `studio/README.md` (proposal 4), given your rule that the README is the source of truth?
5. Who keeps a backlog of open findings, since the review agents may not edit it?
6. For the game's agents: are frozen-briefing cases an acceptable ruler for the memory work, or do you see them as a road back to per-symptom fixes?
7. Is eight crew briefs the right number? The book's "parsimony" asks whether two of them overlap enough to merge (Bruno and Walter; Laura and Danilo). I have not measured this.
