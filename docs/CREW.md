# Cartagena 1600 — the crew

**Status:** written 2026-12-03 · **Owner:** Daniel · **Part of:** step 4 of `docs/FOUNDATION_PLAN.md` (the factory's roles for code).

Seven on-call agents for the code side of the project, defined in `.claude/agents/`. They are Cartagena editions of roles Daniel's other agent teams already use; the originals stay where they are and are not changed. The art side keeps its own reviewer, `studio/crew/qc.md`.

**Every one of them reports and never fixes.** None commits, pushes or edits code, art or documents; each writes one note in `docs/reviews/`. None runs on a schedule: they run when Daniel, or a session working for him, calls them. None makes a paid model call.

| Agent | Who | Call them for | Model |
|---|---|---|---|
| `c16-qa` | **Tomas**, QA reviewer | "Is this fit to merge?" Runs the gate and his own experiments against a change's claims; RED / AMBER / GREEN | opus |
| `c16-versions` | **Vera**, versions tracker | "Is it on main? What is unpushed? Did the check pass? Are the laptops in step?" | sonnet |
| `c16-bridge` | **Bruno**, bridge builder | Two figures that should agree and do not: money against the ledger, a score sheet against the golden run | opus |
| `c16-tracer` | **Walter**, tracer | "Why does the stream show X? Why did this house do that? Why was this order refused?" | sonnet |
| `c16-librarian` | **Laura**, librarian | Whether the documents and `CLAUDE.md` are true and current | sonnet |
| `c16-definitions` | **Danilo**, definitions keeper | One word, one meaning; whether Daniel's rulings and the guardrails are carried out in code | sonnet |
| `c16-security` | **Sofia**, security watch | Secrets in a public repository, open routes, save files, what a model's text can reach, spend | sonnet |

## What they work from

| File | What it gives them |
|---|---|
| `crew/GUIDE.md` | The house rules, what to read first, how to know things, status words, the note format. Every brief points here |
| `crew/ACKNOWLEDGED.md` | Known things that do not raise a note's status again, each with a limit and a date. Only Daniel changes it |
| `studio/ontology.json` | The vocabulary, and since 2026-12-03 the systems map: what the engine holds, the order of a turn, who writes each turn-log key, and the state outside the engine. Generated from the code |
| `docs/DECISIONS.md` | Daniel's rulings and the open questions, one line each with its source |
| `docs/reviews/` | Their own earlier notes: the baseline each new note is compared with |

## How they fit the work

| Moment | Who |
|---|---|
| A branch is ready for a pull request | Tomas reviews; the author fixes; Tomas re-checks |
| Before merging, or when two sessions have been writing | Vera says what is where |
| After a merge that changes what a document describes | Laura, then Danilo if a term moved |
| A new verb, good, office, era or ruling | Danilo |
| A new route, provider, save format or dependency; before sharing a build | Sofia |
| A number looks wrong | Bruno; Walter when the question is "where does it come from" |

They hand off to each other by name at the end of a note (`Next: Bruno - ...`). The session that called them decides whether to follow the hand-off.

## First use

The QA review of 2026-12-03 (`docs/reviews/QA_2026-12-03_steps_0_1.md`) was run from Tomas's brief before these files existed. It returned RED on step 1 of the foundation plan: a regression in shipment IDs and a save that left out the cast. Both were then fixed. That review is the pattern for the rest.

## Changing the crew

An agent's file is its whole brief: it knows nothing a session did not put there or in the documents it is told to read. When a fact in a brief stops being true (a path, a branch rule, a known defect now fixed), correct the brief in the same change. Laura checks the briefs with the other documents.
