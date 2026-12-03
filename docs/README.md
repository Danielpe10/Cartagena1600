# Cartagena 1600 — document map

*Written 2026-12-02. Start with `CLAUDE.md` (the guide for a coding session), then this page. Nothing here was moved or renumbered: code comments cite these paths and section numbers (for example `AGENTS_AND_WORLD.md` "section 10", "A1", "B1"), and parallel work is editing the files.*

## Read in this order

| If you want to… | Read |
|---|---|
| Know where the agent system and the economy stand, what the runs showed, and what is next | `AGENTS_AND_WORLD.md` — **the entry point**; every piece has a status |
| Add or change anything agents can do | `AGENT_SYSTEM_DESIGN.md` (decisions and live runs, §1-29), then `AGENT_ARCHITECTURE_REVIEW.md` (target shape, steps built) |
| Work on spying, reports, lying | `INTEL_AND_LIES.md` (module built, wiring listed in §5) |
| `POLITICS_DESIGN.md` | Politics, favour, Cabildo, debt: review of what exists, verbs, gates, phases, tests | P1–P5 built and committed 2026-12-02; jail and P3 follow-ups later |
| `SOCIETY_FAITH_INQUISITION.md` | Workplans S0-S5: nación, limpieza de sangre, the Holy Office, Portuguese networks, Church and piety, bondage and resistance (settles B9) | Proposal 2026-12-02; nothing built; decisions in §8 |
| `TOKEN_ECONOMY.md` | Audit of what the agents cost and workplan T1-T7 (cache, wake gate, model tiers, cast tiers and director) | Audit 2026-12-02; T1 built |
| Understand a number in the economy or a money flow | `ECON_REVIEW_FINDINGS_2026-12-01.md` (bugs, flows, era, wages; supersedes older balance notes in `CLAUDE.md`) |
| Work on art, the map, the spectator view | `studio/README.md` (source of truth), `WORKSTREAM_ART.md` |
| Pick up the economy workstream's session log | `WORKSTREAM_ECONOMY_REVIEW.md` |
| Know what groundwork comes before the next systems (gate, saved state, system registry) | `FOUNDATION_PLAN.md` |
| Know which review agent to call (QA, versions, bridge, tracer, librarian, definitions, security) | `CREW.md`; their notes are in `docs/reviews/`; their rules in `crew/GUIDE.md` |
| Know what Daniel has ruled and what is still open | `DECISIONS.md` (an index; each line names its source document) |

## What each document is

| File | Kind | Status |
|---|---|---|
| `AGENTS_AND_WORLD.md` | Entry point: state, evidence, open problems, the two lines (A agent system, B world), progress log | Living; updated each session. Sections 1-9 are the state; 9-10 hold the dated log |
| `AGENT_SYSTEM_DESIGN.md` | Design and run log | Long (700+ lines). Its header still says "proposal, nothing built"; much of it has since been built. **The as-built state is in `AGENTS_AND_WORLD.md`** |
| `AGENT_ARCHITECTURE_REVIEW.md` | Review and plan | Steps 1, 2 and 4 built (typed orders, evaluation, letters) |
| `INTEL_AND_LIES.md` | Design (B10) | Built and wired (2026-12-02) |
| `INTEL_WIRING.patch` | Patch for `git apply` (not a document) | Applied 2026-12-02; obsolete, not in git, can be deleted |
| `ECON_REVIEW_FINDINGS_2026-12-01.md` | Findings, dated | Frozen record of the economy review |
| `FOUNDATION_PLAN.md` | Review and plan: the project as a software factory, steps 0-6 | Written 2026-12-03; steps 0 and 1 built; QA review in `docs/reviews/` |
| `WORKSTREAM_ECONOMY_REVIEW.md` | Brief and session log (Workstream A) | Open |
| `WORKSTREAM_ART.md` | Brief (Workstream B) | Open |
| `studio/README.md`, `studio/crew/qc.md` | Art studio rules and QA | Source of truth for visual work |

**Known mismatch:** the two workstream briefs name branches `economy-review` and `art-pipeline`. The repository has only `main`; all work has gone there.

## Outside `docs/`

| Path | What it is | Note |
|---|---|---|
| `CLAUDE.md` | Guide for a coding session | Points here |
| `scriptoutputs/` | Trial and score-sheet output (`agent_trial_*.txt`, `eval_*.md/json`, `latest_eval.md`) | Where live-run output goes, so it need not be pasted into chat |
| `logs/` | Run logs, `decisions.jsonl` | Git-ignored |
| `Claude outputs/` | Preview images from art sessions | Not documentation |
| `Cartagena1600_DevArticle_Apr2026.docx` (+ `_v2`), `cartagena_econ_analysis.docx` (+ `_v2`) | Early write-ups (April 2026) | Predate the agent work; candidates for an `archive/` folder |

## Proposed tidy-up (not done; do it when the working tree is quiet)

1. **Keep `docs/` flat** and keep these filenames. Renaming breaks the comments that cite them and any open session that has them in context.
2. Add a one-line **status header** to each long document in the same form (`Status · Owner · Last updated`), starting with `AGENT_SYSTEM_DESIGN.md`, whose header is stale.
3. Move the four April `.docx` files and `Claude outputs/` into `archive/` (or `docs/archive/`), and say so in `CLAUDE.md`.
4. Either create the two branches the briefs name or edit the briefs to say "all work on `main`".
5. When `AGENTS_AND_WORLD.md` passes about 400 lines, move its dated log (section 9 and the session entries in 10) to `docs/LOG_AGENTS.md` and leave a pointer, keeping the section numbers that code cites.
6. One owner per file, so two sessions do not append to the same one at once. Today the progress log is the only file both lines of work write to.
