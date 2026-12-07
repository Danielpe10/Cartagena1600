# Cartagena 1600 — document map

*Written 2026-12-02 · Last updated 2026-12-07. Start with `CLAUDE.md` (the guide for a coding session), then `WORKSTREAMS.md` (where each line of work stands), then this page. Nothing here was moved or renumbered: code comments cite these paths and section numbers (for example `AGENTS_AND_WORLD.md` "section 10", "A1", "B1"), and parallel work is editing the files.*

## Read in this order

| If you want to… | Read |
|---|---|
| Know what the target is, where each line of work stands, what is open and what waits for Daniel | `WORKSTREAMS.md` — **start here** (the MVP's nine boxes, seven lines of work, open pull requests) |
| Know where the agent system and the economy stand, what the runs showed, and what is next | `AGENTS_AND_WORLD.md` — the entry point for the agent system; every piece has a status (its log stops on 2026-12-03) |
| Play one house yourself, or read the game a person plays | `GAME_CONCEPT.md` (goal, loss, end; the human seat: `tools/seat_desk.py` in the console, `tools/seat_play.py` in the browser) |
| Add or change anything agents can do | `AGENT_SYSTEM_DESIGN.md` (decisions and live runs, §1-29), then `AGENT_ARCHITECTURE_REVIEW.md` (target shape, steps built) |
| Work on spying, reports, lying | `INTEL_AND_LIES.md` (built and wired 2026-12-02) |
| Work on politics, favour, the Cabildo, debt | `POLITICS_DESIGN.md` |
| Work on faith, the Holy Office, bondage and resistance | `SOCIETY_FAITH_INQUISITION.md` |
| Know what the agents cost and how to cut it | `TOKEN_ECONOMY.md` |
| Understand a number in the economy or a money flow | `ECON_REVIEW_FINDINGS_2026-12-01.md` (bugs, flows, era, wages; supersedes older balance notes in `CLAUDE.md`) |
| Work on art, the map, the spectator view | `studio/README.md` (source of truth) |
| Work on the 1586 start: the map after Drake, the ruins, rebuilding, the construction economy | `MAP_1586.md`, `LORE_1586.md`, `ART_ACT1_ASHES.md`, `REBUILDING_SYSTEM.md`, `CONSTRUCTION_ECONOMY_REVIEW.md` |
| Run the game in a container, or with a model served on this machine | `DOCKER.md` |
| Make the stream view feel alive: wind, clouds, smoke, sound, music rests | `FX_PLAN.md` (stages and gates; stage 1 on `main`, stage 2 begun on the local branch `fx-2`) |
| Read how the economy and art work began (sessions 1-22; the first art brief) | `WORKSTREAM_ECONOMY_REVIEW.md`, `WORKSTREAM_ART.md` (historical records) |
| Know what groundwork comes before the next systems (gate, saved state, system registry) | `FOUNDATION_PLAN.md` |
| Know which crew agent to call (QA, versions, bridge, tracer, librarian, definitions, security, and the runner) | `CREW.md`; their notes are in `docs/reviews/`; their rules in `crew/GUIDE.md` |
| See the layers of the code, the rules between them and the known gaps | `ARCHITECTURE.md` (written 2026-12-05) |
| Know what Daniel has ruled and what is still open | `DECISIONS.md` (an index; each line names its source document) |
| Know what a worker, a unit of a good and a turn stand for | `UNITS_AND_TIME.md` (ruled 2026-12-03; the evidence is in three notes in `reviews/`) |

## What each document is

| File | Kind | Status |
|---|---|---|
| `WORKSTREAMS.md` | Where each line of work stands: the MVP's boxes, what landed, what is open, what waits for Daniel | Written 2026-12-07; kept by whoever lands a change to a row |
| `AGENTS_AND_WORLD.md` | Entry point: state, evidence, open problems, the two lines (A agent system, B world), progress log | Living; updated each session. Sections 1-8 are the state; 9 and 10 hold the dated log |
| `GAME_CONCEPT.md` | The game for a person, and the human seat | Concept 2026-12-03; the seat built and landed 2026-12-06; its rulings G1-G6 are not yet in `DECISIONS.md` |
| `AGENT_SYSTEM_DESIGN.md` | Design and run log | Long (700+ lines). Its header still says "proposal, nothing built"; much of it has since been built. **The as-built state is in `AGENTS_AND_WORLD.md`** |
| `AGENT_ARCHITECTURE_REVIEW.md` | Review and plan | Steps 1, 2 and 4 built (typed orders, evaluation, letters) |
| `INTEL_AND_LIES.md` | Design (B10) | Built and wired (2026-12-02) |
| `POLITICS_DESIGN.md` | Politics, favour, Cabildo, debt: review of what exists, verbs, gates, phases, tests | P1-P5 built and committed 2026-12-02; jail and P3 follow-ups later |
| `SOCIETY_FAITH_INQUISITION.md` | Workplans S0-S6: nación, limpieza de sangre, the Holy Office, Portuguese networks, Church and piety, bondage and resistance (settles B9) | Proposal 2026-12-02; step 1 built (S0, F1-F3, F6); S1 calidad built and on `main` since 2026-12-06 (pull request 30); S2-S6 not started; decisions in §8 |
| `TOKEN_ECONOMY.md` | Audit of what the agents cost and workplan T1-T7 (cache, wake gate, model tiers, cast tiers and director) | Audit 2026-12-02; T1 built |
| `ECON_REVIEW_FINDINGS_2026-12-01.md` | Findings, dated | Frozen record of the economy review |
| `FOUNDATION_PLAN.md` | Review and plan: the project as a software factory, steps 0-6 | Written 2026-12-03. Steps 0, 1 and 4 are on `main` (pull requests 1 to 4, and 24). Steps 2, 3 and 5 not started; step 6 part built (2026-12-07) |
| `WORKSTREAM_ECONOMY_REVIEW.md` | Brief and session log (Workstream A), sessions 1-22 | Historical record since 2026-12-07 |
| `WORKSTREAM_ART.md` | Brief (Workstream B) | Historical record since 2026-12-07 |
| `REBUILDING_SYSTEM.md` | Design: rebuilding the city as gameplay, R1-R4 | R1 and R2 on `main` (pull request 22); R3, R4 not built |
| `CONSTRUCTION_ECONOMY_REVIEW.md` | Review and proposal: lime, stone, tile, the builders' guilds | Goods, works and the wall built (pull requests 11, 22); maestro, concierto, guild and alarife not built |
| `MAP_1586.md` | The 1586 map as a layer on the real-plan map; decisions D1-D19 | Built and in the live view (pull requests 23, 34, 36) |
| `LORE_1586.md` | Research: Cartagena 1586-1600 and its sources | Research; the map it informs is built |
| `ART_ACT1_ASHES.md` | Brief: the city after Drake in the spectator view | In the live view; §7 steps 4 and 5 open |
| `HANDOFF_2026-12-04_ashes_and_construction.md` | Handoff of one day | Superseded 2026-12-05 |
| `DOCKER.md` | Running in a container; a model served on this machine | Written 2026-12-04; agrees with `Dockerfile` and `compose.yaml` |
| `ARCHITECTURE.md`, `UNITS_AND_TIME.md` | The layers of the code; what a turn, a worker and a unit stand for | Written 2026-12-05; ruled 2026-12-03 |
| `FX_PLAN.md` | Plan: motion, weather and sound in the stream view, five stages with gates | Written 2026-12-07; stage 1 approved by Daniel 2026-12-07 and on `main` (pull request 33); stage 2 begun on the local branch `fx-2`, not pushed |
| `studio/README.md`, `studio/crew/qc.md` | Art studio rules and QA | Source of truth for visual work |
| `CREW.md` | Who the eight crew agents are and when to call each | Written 2026-12-03; Rafa the runner added 2026-12-04 |
| `DECISIONS.md` | Index of Daniel's rulings and open questions, each with its source | Collected and corrected 2026-12-03; rulings added to 2026-12-07 (A20); the human seat's G1-G6 and O30-O37 are not in it yet; not yet read through by Daniel as a whole |
| `docs/reviews/` | The crew's notes, one file per review, named `YYYY-MM-DD_<agent>_<topic>.md` (one older note, `QA_2026-12-03_steps_0_1.md`, predates the pattern) | One note per review; a later note corrects an earlier one |
| `crew/GUIDE.md` | The crew's shared rules: scratch, git, Python, status words, the note | Written 2026-12-03; corrected the same day after the first trial |
| `crew/ACKNOWLEDGED.md` | Known things that do not raise a note's status, each with a limit and a date | Proposed 2026-12-03; not yet read by Daniel |
| `.claude/agents/c16-*.md` (eight files: `qa`, `versions`, `bridge`, `tracer`, `librarian`, `definitions`, `security`, `runner`) | The agents' briefs | Written 2026-12-03; corrected the same day after the first trial |
| `studio/ontology.json` | Vocabulary, systems map, and the code layout (packages, modules, layers) | Generated by `tools/build_ontology.py`; never edited by hand; the tests check it is current |

**How work reaches `main`:** by pull request from a branch, since 2026-12-03 (43 pull requests by 2026-12-07). `main` is not yet protected on GitHub (ruling C8). The two briefs of 2026-12-01 name branches `economy-review` and `art-pipeline`, which were never created; the briefs are now historical records.

**The MVP plan** that `DECISIONS.md`, `ARCHITECTURE.md` and `tests/test_mvp_acceptance.py` cite is Daniel's document "MVP definition and work lock" (2026-12-05), kept outside the repository. Its boxes, runs and lock are repeated in `WORKSTREAMS.md`.

## Outside `docs/`

| Path | What it is | Note |
|---|---|---|
| `CLAUDE.md` | Guide for a coding session | Points here |
| `CREDITS.md` | Credits and inspiration; says where the game departs from history | Does not yet credit the music, the generated art, the fonts or Chart.js (Sofia's note, 2026-12-03) |
| `scriptoutputs/` | Trial and score-sheet output (`agent_trial_*.txt`, `eval_*.md/json`, `latest_eval.md`) | Where live-run output goes, so it need not be pasted into chat. Git-ignored except the score sheets `eval_*`, and none of those is in git yet (2026-12-03) |
| `logs/` | Run logs, `decisions.jsonl` | Git-ignored |
| `docs/archive/` | The four April 2026 write-ups (`Cartagena1600_DevArticle_Apr2026.docx` and `_v2`, `cartagena_econ_analysis.docx` and `_v2`) and `claude-outputs/`, preview images from art sessions | Moved from the root on 2026-12-05 (`STRUCTURE.md`, phase 0). They predate the agent work |
| `STRUCTURE.md` | Where code, data and documents live; where a new file goes; the `c1600` package and its layers; old name → new place | Read before adding a module. The layers are also in `studio/ontology.json` (`code_layout`), generated |

## Proposed tidy-up (not done; do it when the working tree is quiet)

1. **Keep `docs/` flat** and keep these filenames. Renaming breaks the comments that cite them and any open session that has them in context.
2. Add a one-line **status header** to each long document in the same form (`Status · Owner · Last updated`), starting with `AGENT_SYSTEM_DESIGN.md`, whose header is stale.
3. ~~Move the four April `.docx` files and `Claude outputs/` into `docs/archive/`.~~ Done 2026-12-05.
4. ~~Edit the two briefs to say how work reaches `main` today, or mark them superseded.~~ Marked historical 2026-12-07; `WORKSTREAMS.md` replaces them.
5. When `AGENTS_AND_WORLD.md` passes about 400 lines, move its dated log (section 9 and the session entries in 10) to `docs/LOG_AGENTS.md` and leave a pointer, keeping the section numbers that code cites.
6. One owner per file, so two sessions do not append to the same one at once. Today the progress log is the only file both lines of work write to.
