# Cartagena 1600 — the crew

**Status:** written 2026-12-03; corrected the same day after the first trial of all seven · **Owner:** Daniel · **Part of:** step 4 of `docs/project/FOUNDATION_PLAN.md` (the factory's roles for code).

Nine on-call agents for the code side of the project and its screen, defined in `.claude/agents/`. They are Cartagena editions of roles Daniel's other agent teams already use; the originals stay where they are and are not changed. The art side keeps its own reviewer, `studio/crew/qc.md`.

**These seven are the roles step 4 needs** (Daniel, 2026-12-03; `docs/project/DECISIONS.md` C1), **and Rafa runs the servers** (Daniel, 2026-12-04; C10). **Elena edits the screen** (Daniel, 2026-12-24; C21). The plan's step 4 first named a simulation reviewer, an evaluator and a historian. Tomas is the simulation reviewer. No separate evaluator or historian will be made.

**Every one of them reports and never fixes.** Rafa alone also operates: he builds the Docker image and starts and stops game servers and containers, never code, git or a model (C10). None commits, pushes or edits code, art or documents; each writes one note in `docs/archive/reviews/`. The notes are committed to a public repository, so they carry no secrets, home paths, e-mail addresses or personal names beyond the agents' and Daniel's. None runs on a schedule: they run when Daniel, or a session working for him, calls them. None makes a paid model call.

| Agent | Who | Call them for | Model |
|---|---|---|---|
| `c16-qa` | **Tomas**, QA reviewer | "Is this fit to merge?" Runs the gate and his own experiments against a change's claims; RED / AMBER / GREEN | opus |
| `c16-versions` | **Vera**, versions tracker | "Is it on main? What is unpushed? Did the check pass? Would it merge, and would the gate pass after? Are the laptops in step?" | sonnet |
| `c16-bridge` | **Bruno**, bridge builder | Two figures that should agree and do not: money against the ledger, a score sheet against the golden run | opus |
| `c16-tracer` | **Walter**, tracer | "Why does the stream show X? Why did this house do that? Why was this order refused?" | sonnet |
| `c16-librarian` | **Laura**, librarian | Whether the documents and `CLAUDE.md` are true and current | sonnet |
| `c16-definitions` | **Danilo**, definitions keeper | One word, one meaning; whether Daniel's rulings and the guardrails are carried out in code | sonnet |
| `c16-security` | **Sofia**, security watch | Secrets in a public repository, open routes, save files, what a model's text can reach, spend | sonnet |
| `c16-runner` | **Rafa**, runner | "What is running on which port, from which worktree and commit, with which brain?" Starts and stops game servers (Docker or native), builds the image, finishes a run whose ending was cut off, clears leftover test servers | sonnet |
| `c16-ux` | **Elena**, screen editor | "Is this wording right? Is this screen clear to a first-time player? Is one thing called by one name?" Walks the seat's live screens as a player and reads every word against `docs/view/SEAT_WORDS.md`; reports exact text, place and rewrite | opus |

## What they work from

| File | What it gives them |
|---|---|
| `crew/GUIDE.md` | The house rules, what to read first, how to know things, the one status rule (what RED, AMBER and GREEN mean for everyone), the note format. Every brief points here and gives examples of the status rule for its own work |
| `crew/ACKNOWLEDGED.md` | Known things that do not raise a note's status again, each with a limit and a date. Only Daniel changes it; its lines are proposed until he has read them |
| `studio/ontology.json` | The vocabulary, and since 2026-12-03 the systems map: what the engine holds, the order of a turn, who writes each turn-log key, and the state outside the engine. Generated from the code |
| `docs/project/DECISIONS.md` | Daniel's rulings and the open questions, one line each with its source |
| `docs/view/SEAT_WORDS.md` | The seat's glossary and style rule: Elena's standard, and the rule for anyone who writes a line the player reads |
| `docs/archive/reviews/` | Their own earlier notes: the baseline each new note is compared with |

## How they fit the work

| Moment | Who |
|---|---|
| A branch is ready for a pull request | At level 3 (core: anything that moves money, decides an order or is saved), Tomas reviews (`crew/GUIDE.md`, three levels; C14, C18); at levels 1 and 2, GitHub's green check is enough and Tomas reviews only when asked, at the level the change's files call for; the author fixes everything in one go; Tomas re-checks. A draft pull request may be opened first, so that GitHub's check is the gate the review reads; it is marked ready only after the review. `python tools/review_rounds.py` counts the rounds; a third round goes to Daniel (C15) |
| Before merging, or when two sessions have been writing | Vera says what is where |
| After a merge that changes what a document describes | Laura, then Danilo if a term moved |
| A new verb, good, office, era or ruling | Danilo |
| A new route, provider, save format or dependency; before sharing a build | Sofia |
| A number looks wrong | Bruno; Walter when the question is "where does it come from" |
| A game to start or stop, a stale server on a port, a run left without its ending | Rafa |
| A change to what a person reads or does on the seat's screen; after a play that felt patchy | Elena |

They hand off to each other by name at the end of a note (`Next: Bruno - ...`). The session that called them decides whether to follow the hand-off.

## First use

The QA review of 2026-12-03 (`docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md`) was run from Tomas's brief before these files existed. It returned RED on step 1 of the foundation plan: a regression in shipment IDs and a save that left out the cast. Both were then fixed. That review is the pattern for the rest.

## First trial of all seven (2026-12-03)

Each agent ran once from its brief, on the branch `crew`. The seven notes are in `docs/archive/reviews/`, named `2026-12-03_c16-<agent>_<topic>.md`. Each ends with "About my brief": what in the brief or the guide was wrong or missing. Those sections were used to correct the guide, the briefs, this page, `docs/project/DECISIONS.md`, `docs/README.md` and `CLAUDE.md` the same day.

| Agent | Asked | Status |
|---|---|---|
| Tomas | Re-check of the step 1 fix against the ten findings of the first review | AMBER |
| Vera | Baseline: what is where (branches, pull requests, working trees) | AMBER |
| Bruno | Money stock against its named flows; the money line in `CLAUDE.md` against today's game | AMBER |
| Walter | Why one SMUGGLE order was refused; where the contentment figure comes from | AMBER |
| Laura | Baseline: are the documents true and current? | RED |
| Danilo | Line-by-line check of `docs/project/DECISIONS.md` | RED |
| Sofia | Baseline for a public repository | AMBER |

At the time each brief had its own meaning for RED and AMBER, and they differed from the guide's. The guide now has one status rule for everyone, so a status in these seven notes may not match what the same finding would get today.

## Changing the crew

An agent's file is its whole brief: it knows nothing a session did not put there or in the documents it is told to read. When a fact in a brief stops being true (a path, a branch rule, a known defect now fixed), correct the brief in the same change. Laura checks the briefs with the other documents.
