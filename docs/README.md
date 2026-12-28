# Cartagena 1600 — document map

*Written 2026-12-02 · Last updated 2026-12-21. Start with `CLAUDE.md` (the guide for a coding session), then this page. Paths here are from `docs/`.*

## How the documents are filed (since 2026-12-21, ruling C19)

| Folder | Holds |
|---|---|
| `core/` | The simulation: economy, politics, society, needs, construction, intel, units and time |
| `agents/` | The agent system: design, architecture, memory, token cost, local models, the guides |
| `view/` | The views: effects, the 3D city, maps, the art acts (`studio/README.md` stays the source of truth for visual work) |
| `world/` | The game for a person, the lore, the prologue |
| `project/` | How the work is run: decisions, the crew, structure, architecture, Docker, the plans for the groundwork |
| `archive/` | Every dated page (handoffs, status pages, run reviews, studies, findings), kept as written; `archive/reviews/YYYY-MM/` holds the crew's notes, one folder a month |

A new document goes in its area's folder; a page with a date in its name goes in `archive/`. Nothing else sits in `docs/` but this page. File names and section numbers were not changed by the move, so a comment that says `AGENT_SYSTEM_DESIGN.md` §21 still names one file. `tests/whole/test_doc_links.py` fails when a path to a document, written anywhere in the repository, leads to no file.

## Read in this order

| If you want to… | Read |
|---|---|
| Start work on one area: what is built, what is open, what is next | **The area's state page:** `core/STATE.md` (the simulation), `agents/STATE.md` (the agent system), `view/STATE.md` (the views). Written 2026-12-21; each names its sources |
| Read the agent system's and the economy's history, by session, up to 2026-12-08 | `agents/AGENTS_AND_WORLD.md` (the entry point until 2026-12-21; sections 9 and 10 are the dated log) |
| Play one house yourself, or read the game a person plays | `world/GAME_CONCEPT.md` (goal, loss, end; the human seat: `tools/seat_desk.py` in the console, `tools/seat_play.py` in the browser) |
| Add or change anything agents can do | `agents/AGENT_SYSTEM_DESIGN.md` (decisions and live runs, §1-29), then `agents/AGENT_ARCHITECTURE_REVIEW.md` (target shape, steps built) |
| Work on spying, reports, lying | `core/INTEL_AND_LIES.md` (built and wired 2026-12-02) |
| Work on politics, favour, the Cabildo, debt | `core/POLITICS_DESIGN.md` |
| Work on faith, the Holy Office, bondage and resistance | `core/SOCIETY_FAITH_INQUISITION.md` |
| Know what the agents cost and how to cut it | `agents/TOKEN_ECONOMY.md` |
| Run a local model, or pick the next one to try | `agents/LOCAL_MODELS.md` (Qwen4's server setup, what it measured, Western models that fit the laptop) |
| Know where the model houses lose to the rules, stage by stage, and what to fix first | `agents/AGENT_LOOP_AUDIT.md` (audit 2026-12-21; eight fixes proposed, none built) |
| See where the brain should go: a house that queries its books and calls tools instead of reading one long page | `agents/AGENT_LOOP_DESIGN.md` (design 2026-12-21; nothing built; eight rulings asked) |
| Work on what an agent remembers and how it holds a purpose | `agents/AGENT_MEMORY_DESIGN.md` (steps M0 and M1 built 2026-12-08; M2 to M4 not) |
| Know which pull requests are open, what waits for Daniel and where the MVP stands | `archive/STATUS_2026-12-13.md` |
| Start a live game, watch it, stop it, read what it left, and know what it costs | `project/RUN_GUIDE.md` |
| Know what a full live game looks like today and where the MVP stands | `archive/RUN_REVIEW_2026-12-08.md` (two live runs reviewed by cause against rule-only runs; the nine boxes) |
| See what two books on agent systems offer the game | `agents/AGENT_LITERATURE_REVIEW.md` (review 2026-12-15; its first step, the frozen cases, is built) |
| Understand a number in the economy or a money flow | `archive/ECON_REVIEW_FINDINGS_2026-12-01.md` (bugs, flows, era, wages; supersedes the balance notes the root `CLAUDE.md` held until 2026-12-21, now `archive/BALANCE_DIAGNOSIS_2026-12.md`) |
| Change the economy, or judge a change to it | `core/ECONOMY_JOURNAL.md` (how to write an entry, the scorecard, the scoreboard) |
| Understand what households buy, substitutes, or why the staples run short | `archive/ECONOMY_REVIEW_2026-12-09.md` |
| Work on the fleet's people, water, the abasto or censos | `core/PLAN_FLEET_WATER_ABASTO_CENSOS.md` (plan 2026-12-16, rulings E41-E44, E52-E63; all four steps, the Fiel Ejecutor and the ships' water merged) |
| Work on art, the map, the spectator view | `studio/README.md` (source of truth), `view/WORKSTREAM_ART.md` |
| Work on the view of the city: what is built, what the 3D view still lacks of the isometric one, what comes next, the gates | `view/VISTA_PLAN.md` (the one plan since 2026-12-17, ruling V19: the 3D view is going to be the only view) |
| How an effect of the isometric view was built, or the 3D view's first design and frame-rate work | `view/FX_PLAN.md`, `view/VISTA_3D_PLAN.md` (records; superseded as plans by `view/VISTA_PLAN.md`) |
| Build block shapes for the 3D view, or make it draw faster | `studio/guides/GUIDE_block_shapes_that_read.md`, `studio/guides/GUIDE_fast_city_and_crowd.md` (drafts) |
| Borrow a practice for the brain's model calls, or for how the studio, the crew and the game's agents are run | `agents/GUIDE_model_patterns_for_us.md`, `agents/GUIDE_running_our_agents.md` (drafts; ranked proposals, none built) |
| Pick up the economy workstream's session log | `core/WORKSTREAM_ECONOMY_REVIEW.md` |
| Know what groundwork comes before the next systems (gate, saved state, system registry) | `project/FOUNDATION_PLAN.md` |
| Know which review agent to call (QA, versions, bridge, tracer, librarian, definitions, security) | `project/CREW.md`; their notes are in `archive/reviews/YYYY-MM/`; their rules in `crew/GUIDE.md` |
| See the layers of the code, the rules between them and the known gaps | `project/ARCHITECTURE.md` (written 2026-12-05) |
| Know how the tests, documents, branches and records are being split into three areas (core, agents, view) | `project/PARTITION_PLAN.md` (plan, 2026-12-18; every phase built, closed 2026-12-21) |
| Know why houses fail, and what can be done about it | `archive/STUDY_HOUSE_FAILURES_2026-12-18.md` (study 2026-12-18: three causes, five rulings asked; `tools/failure_probe.py`) |
| Know what Daniel has ruled and what is still open | `project/DECISIONS.md` (an index; each line names its source document) |
| Know what a worker, a unit of a good and a turn stand for | `core/UNITS_AND_TIME.md` (ruled 2026-12-03; the evidence is in three notes in `archive/reviews/2026-12/`) |

## What each document is

| File | Kind | Status |
|---|---|---|
| `core/STATE.md`, `agents/STATE.md`, `view/STATE.md` | The entry point of each area: what is built, open and next, at most 150 lines | Written 2026-12-21 from the documents and the code, nothing measured again; update the page when a change lands |
| `agents/AGENTS_AND_WORLD.md` | State, evidence, open problems, the two lines (A agent system, B world), progress log | The entry point until 2026-12-21; its log stops at 2026-12-08. Some of its statements are stale (`agents/STATE.md` and `core/STATE.md` follow the code where they differ) |
| `archive/BALANCE_DIAGNOSIS_2026-12.md` | The root `CLAUDE.md`'s "Open problems" as they stood until 2026-12-21, word for word | Archived; mostly superseded |
| `world/PROLOGUE_1585.md` | Design: the 1585 prologue (lessons, the news of Drake's fleet), the raid as a scene and one function, how the economy restarts after it | Design 2026-12-08; rulings N1-N22; steps P1 (`c1600/systems/rescate.py`) and P3 (`c1600/sim/prologue.py`) built, off by default |
| `world/GAME_CONCEPT.md` | The game for a person, and the human seat | Concept 2026-12-03; the seat built and landed 2026-12-06; its rulings G1-G6 are not yet in `project/DECISIONS.md` |
| `agents/AGENT_SYSTEM_DESIGN.md` | Design and run log | Long (700+ lines). Its header still says "proposal, nothing built"; much of it has since been built. **The as-built state is in `agents/AGENTS_AND_WORLD.md`** |
| `agents/AGENT_ARCHITECTURE_REVIEW.md` | Review and plan | Steps 1, 2 and 4 built (typed orders, evaluation, letters) |
| `core/INTEL_AND_LIES.md` | Design (B10) | Built and wired (2026-12-02) |
| `core/POLITICS_DESIGN.md` | Politics, favour, Cabildo, debt: review of what exists, verbs, gates, phases, tests | P1-P5 built and committed 2026-12-02; jail and P3 follow-ups later |
| `core/SOCIETY_FAITH_INQUISITION.md` | Workplans S0-S6: nación, limpieza de sangre, the Holy Office, Portuguese networks, Church and piety, bondage and resistance (settles B9) | Proposal 2026-12-02; step 1 built (S0, F1-F3, F6); S1 built and landed on `main` 2026-12-06 (§10); decisions in §8 |
| `agents/AGENT_LOOP_AUDIT.md` | The agent loop audited stage by stage (reading, coherence, decision, gates, feedback, waking, letters) against the bake-off records, a reading test and a coherence check; the five behaviours that lose to the rules and eight fixes ranked | Audit 2026-12-21; fixes proposed, none built |
| `agents/AGENT_LOOP_DESIGN.md` | Design: the agent loop. A store of the books per play, read and look-ahead tools, a short fixed page with an agenda, undertakings and blockers, providers with tool calls; steps L0-L6 and what becomes of the audit's fixes | Proposal 2026-12-21, for Daniel's rulings (§12, O30); nothing built |
| `agents/AGENT_MEMORY_DESIGN.md` | Proposal: the agent's memory, second version (undertakings, blockers, outcomes by order, lessons by relevance), with measures and steps M0-M4 | Design 2026-12-08, ruled (A22). M0 (the measures) and M1 (orders and outcomes on the page) are built; M2 (undertakings and blockers; its price-bound part built, A27), M3 (lessons by relevance) and M4 are not |
| `archive/RUN_REVIEW_2026-12-08.md` | Review of the two live runs of 2026-12-08 (40 and 100 turns, cast of eight) by cause, with rule-only controls; what it points to; the MVP's nine boxes | A dated review; not kept current |
| `archive/STATUS_2026-12-13.md` | Pull requests #45 to #68 consolidated: what merged, what is open and in what order to merge it, stale branches; ruling A27's three items; the MVP's nine boxes on 2026-12-13 | A dated status page; not kept current |
| `agents/AGENT_LITERATURE_REVIEW.md` | Two books on agents read against the game: what to take (frozen moments scored one decision at a time, a city lesson book, a judge, cooperation, memory by relevance), what is built, what does not apply | Review 2026-12-15. §2.1 built (`tools/agent_cases.py`); nothing else built; four rulings of Daniel's in §7, not yet in `project/DECISIONS.md` |
| `agents/TOKEN_ECONOMY.md` | Audit of what the agents cost and workplan T1-T7 (cache, wake gate, model tiers, cast tiers and director) | Audit 2026-12-02; T1 built |
| `agents/LOCAL_MODELS.md` | The local models: the laptop, how Qwen4 is served, what it measured, the next models to try and how to test one | Living; written 2026-12-17. None of the Western models in §5 has been tested yet |
| `archive/ECON_REVIEW_FINDINGS_2026-12-01.md` | Findings, dated | Frozen record of the economy review |
| `archive/HANDOFF_2026-12-10_economy.md` | Handoff of the economy work of 9–10 Dec: the PR stack and merge order, rulings, standing, next work, open items | Dated record, 2026-12-10 |
| `core/NEEDS_DESIGN.md` | Needs satisfied by goods, on Victoria 3's model (E40): the scope, a draft needs table, the work N0 to N6 | Scope, 2026-12-09; not built; questions for Daniel in §7 |
| `core/STAPLES_DESIGN.md` | Wheat only by trade, maize and casabe for the poor (E80): the sources, the shape, the work S1 to S4 | Scope, 2026-12-21; ruled (§6, §7), not built |
| `core/ECONOMY_JOURNAL.md` | The economy's journal: every change with its evidence (scorecards in `scriptoutputs/eval_econ_*.md`), the scoreboard against the targets | Living; started 2026-12-09. Write an entry for every change to the economy |
| `core/PLAN_FLEET_WATER_ABASTO_CENSOS.md` | Plan: the fleet's people, water and cisterns, the abasto for any staple, censos from a convent (rulings E41-E44) | Plan, 2026-12-16; all four steps merged (PRs #95, #99, #100, #101); the Fiel Ejecutor merged 2026-12-18 (PR #105; E54-E58); the obligado in a guild ruled (E59); water the abasto's second row, with two prices (E60, PR #107; accepted, E62); the ships' water built (E61) |
| `archive/ECONOMY_REVIEW_2026-12-09.md` | Review of demand: substitution, the staples, why one seller of a staple wins, licences (E38) | Written 2026-12-09; substitution and the staple works' output built (E37); licences ruled, not built |
| `project/FOUNDATION_PLAN.md` | Review and plan: the project as a software factory, steps 0-6 | Written 2026-12-03. Steps 0 and 1 are on `main`. Step 1's corrections are on branch `foundation-step1-fixes` and step 4 (the crew) is on branch `crew`; neither is on `main` yet (2026-12-03). Steps 2, 3, 5 and 6 not started |
| `core/WORKSTREAM_ECONOMY_REVIEW.md` | Brief and session log (Workstream A) | Open |
| `view/WORKSTREAM_ART.md` | Brief (Workstream B) | Open |
| `view/FX_PLAN.md` | Plan: motion, weather and sound in the stream view, five stages with gates | Written 2026-12-07; stage 1 on branch `fx-1`, approved by Daniel 2026-12-07. **Superseded as a plan 2026-12-17 by `view/VISTA_PLAN.md`; kept as a record; all its branches are on `main`** |
| `archive/HANDOFF_2026-12-14_vista_3d.md` | Handoff of the 3D view to the other laptop: how it works, where it stands, the concept picture's state, next steps, traps | Dated record, 2026-12-14; where it and the plan differ, the plan is the later word |
| `archive/HANDOFF_2026-12-17_abasto.md` | Handoff of the fleet's people (step 1, merged) and the abasto (step 3): how the abasto works, the evidence, open questions, next work (water, censos, the Fiel Ejecutor), traps | Dated record, 2026-12-17; where it and the plan differ, the plan is the later word |
| `archive/HANDOFF_2026-12-17_vista_3d.md` | Handoff of the 3D view after the session of 2026-12-16: what is built through step 2.6, the shadow work, what is open and in what order, Daniel's rulings of the day, traps | Dated record, 2026-12-17 |
| `shots/vista3d/<date>/` | The 3D view's record, one folder a day of work: fixed views before and after, Daniel's own screenshots, the frame-time result files, and a `README.md` saying what each shows | Kept since 2026-12-15 by Daniel's word (plan, gate 6). **Moved 2026-12-21 to `../Cartagena1600-records/`** (the records repository), at the same path: `docs/shots/vista3d/<date>/`. Not in this repository; a new day's folder is written here, where git ignores it, then copied there and pushed |
| `view/VISTA_3D_PLAN.md` | Plan: a second view of the city in 3D blocks, in the browser; four levels down to the inside of a house; stages 0-5 with gates; who does what (Claude, SJinn, Gemini, the local model, Grok) | Written 2026-12-14 on branch `vista-3d`; updated 2026-12-15. Stage 1 built (`/vista3d`); the concept picture approved for buildings and light only; studio QA, twice: ship with fixes, as a preview; frame rate measured and below the target (§13); Q1 to confirm, Q6 to Q10 open. **Superseded as a plan 2026-12-17 by `view/VISTA_PLAN.md`; kept as a record** |
| `view/VISTA_PLAN.md` | The one plan for the view: rulings in force, what the 3D view is made of and where it stands, what the isometric view does that it does not, the work in order (A to F), gates, questions for Daniel | Written 2026-12-17, the day of ruling V19; statements about what is built were read from code and git, not tested again |
| `view/SEAT_UI_PLAN.md` | Plan: the screen a person plays on. The city always in view, a bar at the bottom with four tabs (PERSONA, CASA, GREMIO, CABILDO) and their sub-tabs, each house and works marked on the map; three ways to build it, the stages, questions for Daniel | Written 2026-12-22; ruled the same day (V21); S1 to S5 built by 2026-12-23 but for the host's move into `c1600/server/`; waiting for Daniel's look |
| `view/SEAT_STORY_PLAN.md` | Plan, second part (2026-12-23, ruling V24): each works' standing on its sheet (flow, accounts, settings in place of cards), follow-up of the orders given, a market sheet (La Plaza), history for small charts. From a designer's review and an inventory of what the game already records; six stages, six questions for Daniel |
| `view/SEAT_WORDS.md` | The standard for every word a person reads on the seat's screen: eight rules of style and a glossary of one name for each thing (ruling V27). `c16-ux` reviews against it | Written 2026-12-24 |
| `studio/README.md`, `studio/crew/qc.md` | Art studio rules and QA | Source of truth for visual work |
| `studio/guides/GUIDE_block_shapes_that_read.md`, `studio/guides/GUIDE_fast_city_and_crowd.md` | Working guides for the 3D view, restated in our own words from three books: shapes built from boxes that read at a distance; what to measure and what to try for frame rate and the crowd | Drafts written 2026-12-15; not approved by Daniel; nothing in them was measured or built. They name files that are on branch `vista-3d` and not yet on `main` |
| `agents/GUIDE_model_patterns_for_us.md`, `agents/GUIDE_running_our_agents.md` | Working guides from two books: patterns for model calls against what the brain does; how the studio, the crew and the game's agents are run, with ranked proposals | Drafts written 2026-12-15; not approved by Daniel; statuses judged from reading the code, nothing run |
| `project/CREW.md` | Who the seven review agents are and when to call each | Written 2026-12-03 |
| `project/DECISIONS.md` | Index of Daniel's rulings and open questions, each with its source | Collected and corrected 2026-12-03; Daniel's rulings of that day added; not yet read through by Daniel as a whole |
| `archive/reviews/YYYY-MM/` | The crew's notes, one file per review, one folder a month, named `YYYY-MM-DD_<agent>_<topic>.md` (one older note, `QA_2026-12-03_steps_0_1.md`, predates the pattern) | One note per review; a later note corrects an earlier one |
| `crew/GUIDE.md` | The crew's shared rules: scratch, git, Python, status words, the note | Written 2026-12-03; corrected the same day after the first trial |
| `crew/ACKNOWLEDGED.md` | Known things that do not raise a note's status, each with a limit and a date | Proposed 2026-12-03; not yet read by Daniel |
| `.claude/agents/c16-*.md` (nine files: `qa`, `versions`, `bridge`, `tracer`, `librarian`, `definitions`, `security`, `runner`, `ux`) | The agents' briefs | Written 2026-12-03; corrected the same day after the first trial |
| `studio/ontology.json` | Vocabulary, systems map, and the code layout (packages, modules, layers) | Generated by `tools/build_ontology.py`; never edited by hand; the tests check it is current |

**Known mismatch:** the two workstream briefs name branches `economy-review` and `art-pipeline`. Those two branches were never created. Until 2026-12-02 all work went straight to `main`. Since 2026-12-03 work goes to `main` by pull request from a branch (`foundation-*`, `crew`, `society-s1`).

## Outside `docs/`

| Path | What it is | Note |
|---|---|---|
| `CLAUDE.md` | Guide for a coding session: the game, the three areas, the rules that hold everywhere, running and testing | About 50 lines since 2026-12-21; points to the state pages and here |
| `c1600/sim/CLAUDE.md`, `c1600/houses/CLAUDE.md`, `c1600/brain/CLAUDE.md`, `c1600/server/CLAUDE.md`, `static/CLAUDE.md` | The rules, contracts and gotchas that hold in that folder (moved from the root `CLAUDE.md` on 2026-12-21) | A session working in the folder reads it |
| `CREDITS.md` | Credits and inspiration; says where the game departs from history | Does not yet credit the music, the generated art, the fonts or Chart.js (Sofia's note, 2026-12-03) |
| `scriptoutputs/` | Trial and score-sheet output (`agent_trial_*.txt`, `eval_*.md/json`, `latest_eval.md`) | Where live-run output goes, so it need not be pasted into chat. Git-ignored except the score sheets `eval_*`, and none of those is in git yet (2026-12-03) |
| `logs/` | Run logs, `decisions.jsonl` | Git-ignored |
| `../Cartagena1600-records/` | Records: evidence that is not code. The bake-off folders (`scriptoutputs/bakeoff_*`) and, since 2026-12-21, the screenshots (`docs/shots/`) and the art previews (`docs/archive/claude-outputs/`). A record keeps the path it had in the game, so a document here that cites `scriptoutputs/bakeoff_<stamp>/...` is read against that folder | A separate, private repository (ruling C16), cloned next to the game. The game, the tests and CI never read it. Its `README.md` has the rules |
| `docs/archive/` | The four April 2026 write-ups (`Cartagena1600_DevArticle_Apr2026.docx` and `_v2`, `cartagena_econ_analysis.docx` and `_v2`) (the preview images of `claude-outputs/` are in the records repository since 2026-12-21) | Moved from the root on 2026-12-05 (`project/STRUCTURE.md`, phase 0). They predate the agent work |
| `project/RUN_GUIDE.md` | How to run a live game of 100 turns with a model cast: the command, the settings, watching, stopping, the record, the cost measured | Written 2026-12-28 from the live runs of seeds 42 and 7 |
| `project/STRUCTURE.md` | Where code, data and documents live; where a new file goes; the `c1600` package and its layers; old name → new place | Read before adding a module. The layers are also in `studio/ontology.json` (`code_layout`), generated |
| `archive/STUDY_HOUSE_FAILURES_2026-12-18.md` | Study: which houses lose money and fail, and why (the owner's draw, the building-material houses' demand, stock nobody buys) | Study, 2026-12-18; one switch built, off; rulings asked in §8 |
| `project/PARTITION_PLAN.md` | Plan: three areas in one repository. Tests and CI by area, the view on a recorded run, documents by area, branches pruned, records in a sibling repository; the large functions last | Plan 2026-12-18, ruled (C16 to C19); closed 2026-12-21, every phase built |

## Tidy-up still open

1. Add a one-line **status header** to each long document in the same form (`Status · Owner · Last updated`), starting with `agents/AGENT_SYSTEM_DESIGN.md`, whose header is stale.
2. Edit the two workstream briefs to say how work reaches `main` today (by pull request from a branch), or mark them superseded.
