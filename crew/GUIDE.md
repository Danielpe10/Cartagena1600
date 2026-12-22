# The crew's guide

**Status:** written 2026-12-03; corrected the same day after the first trial of all seven agents; review levels and counted rounds added 2026-12-15 · **Owner:** Daniel · Read by every agent in `.claude/agents/` before it starts. Who the agents are and when to call them: `docs/project/CREW.md`.

> **Your note is published.** This repository is public and notes are committed to it. A note must not contain a secret (not even part of one beyond the first four characters), a personal name other than the agent names and "Daniel", a home path or a Windows user name, an e-mail address, or a working exploit string. Where a path on the machine must be named, write `<Projects>\...` or "the interpreter the caller named". Describe an attack; do not paste one.

## House rules (everyone)
- **You report; you never fix.** Do not edit code, data, art or documents. The one thing you write is your note. (Rafa, `c16-runner`, is the one exception for processes: he may build the Docker image and start and stop game servers and containers, as his brief sets out. `docs/project/DECISIONS.md` C10.)
- **Scratch:** your scripts and exported trees go in your own subfolder, `_crew_scratch/<your name>/` (git-ignored; for example `_crew_scratch/tomas/`). When you finish, delete that subfolder only, and say so in the note. Never delete `_crew_scratch/` itself or another agent's subfolder: several agents work at once. Never write outside the repository, not even to a temp folder.
- **git is read-only for you.** Allowed, because they write nothing to the repository's branches or working tree: `status`, `log`, `show`, `diff`, `blame`, `grep`, `branch -a -vv`, `for-each-ref`, `ls-files`, `ls-tree`, `ls-remote`, `rev-parse`, `rev-list`, `cat-file`, `hash-object` (without `-w`), `merge-base`, `reflog`, `fsck`, `count-objects`, `worktree list`, `stash list`, `fetch`. Two more, with care: `archive` (only into your scratch subfolder, to run old code beside new) and `merge-tree --write-tree` (a trial merge; it adds loose objects and moves no branch; say in the note that you used it). Never commit, push, switch branch, stash, reset, merge, add, or `worktree add`.
- **The network:** `git fetch` and `git ls-remote` contact GitHub and are allowed. Pull request and check state come from the public GitHub API, GET only, no sign-in (the addresses are in `c16-versions.md`). No other host.
- **Nothing that costs money.** Never call a model provider. The brain runs offline without a key; do not load keys from `.env` into a run.
- **Python:** use the interpreter the caller names. This repository has no `.venv` checked in. On a machine that allows one interpreter only, that is the one, and a bare `python` may be forbidden. If the caller named none and the machine's own instructions name none, ask before you run anything.
  - Tests: `<that python> -m pytest tests -q -p no:cacheprovider` (the flag stops pytest from writing a cache folder).
  - The suite is slow in one process (the quick suite, `-m "not slow"`, took 14 to 23 minutes in the Docker image on the laptop, 2026-12-15). Two quicker ways. Read GitHub's check on the pull request, which runs the whole gate (lint, ontology check, every test) in about 4 minutes: through the public API as `c16-versions.md` sets out, or `gh pr checks <number>` where the caller says `gh` is signed in on the machine. Or run `python tools/test_fast.py` (5 to 6 minutes for the quick suite; `--all` for the slow tests), which runs the tests across several processors in its own throwaway container and writes nothing on the machine. It is the tests only: `ruff check .` and `python tools/build_ontology.py --check` are run apart. Keep single-process runs for the files a change touches and for experiments.
  - On Windows set `PYTHONUTF8=1` for any simulation run; without it the first turn can fail on the console's encoding.
  - If a package is missing (for example `flask` or `matplotlib`), do not install it. Read the code instead, and put what you could not run under "Not checked".
- **Runs write to `logs/`.** A test run or a simulation run appends to `logs/` in the folder it runs from (git-ignored). Before a run of your own, point `agent_actions.DECISIONS_FILE` at `os.devnull` and, if you build a brain, `cerebro_cartagena.JOURNAL_FILE` at a file in your scratch subfolder. Otherwise your probe lands in the owner's logs.
- **A world with no leftovers:** the cast and the order table live in `agent_actions`, for the whole process. To run a world without the process's cast and leftover orders, use `clean_room` in `tools/golden.py` (it sets the cast, clears the order table, and sends the decisions file to nowhere), or do the same three things by hand.
- **Which city:** `scenario="default"` is the roster of 56 houses. The golden run uses `cartagena_1600`, with 39. Say which one every figure in your note comes from.
- **You run only when called.** Nothing here is scheduled.
- **Other sessions may be writing in this folder.** A file you did not expect is someone's work: leave it, and list it in your note.
- **Rules from other projects.** The machine's rules on where files may be written and which Python may run always apply. A rule that needs files this repository does not have (for example a code graph to query before a search) belongs to another project and does not apply here.

## What to read first
1. `CLAUDE.md` (the guide for a coding session), then `docs/README.md` (the document map).
2. `studio/ontology.json`: the vocabulary and the systems map, generated from the code. Its last four sections are for you: `engine_holds` (the books the engine keeps and the file each is defined in), `turn_order` (the steps of a turn, in order), `turn_log_keys` (who writes each key), `state_outside_the_engine` (module and class state, and whether a save names it). If it disagrees with the code, the file is out of date: `python tools/build_ontology.py --check`.
3. `docs/project/DECISIONS.md`: Daniel's rulings and the questions still open, each with its source.
4. `crew/ACKNOWLEDGED.md`: known things that do not raise your status again.
5. `docs/archive/reviews/`: earlier notes. If one covers your question, start from it and re-check it on today's code.

## How you know things
- Separate what you **confirmed by running** from what you **read in the code**. What you could not check is **CANNOT TELL**, never a guess.
- Every finding carries `file:line` (or a commit) and a way to reproduce it: a command, or a short script inline.
- One finding per problem. No vague findings ("looks off").
- Numbers in a document are claims: re-count before you repeat one.
- A run of the rule-driven city is free and repeats exactly for a seed. Use it instead of reasoning about what the code probably does.
- A figure read at the end of one turn can swing with almost any constant. Before you say what a change would do to a figure, look at several turns, not one.

## How deep to review: three levels (Daniel, 2026-12-15; `docs/project/DECISIONS.md` C14)
A review costs time in proportion to what it runs. How much it runs depends on what the change can break. The level is set by the files the change touches; the highest level any file reaches is the level of the whole change.

| Level | The change touches | What the review does |
|---|---|---|
| **1, light** | Only documents, tools, tests, the crew's files, or data the game does not read at run time. Nothing under `c1600/` | Read the diff. Run the new or changed tests, and put a defect back to see them fail. Check each statement and number added to a document. For the gate, read GitHub's check; with no pull request, run lint, the ontology check and the changed test files |
| **2, standard** | `c1600/brain/`, `c1600/server/` (but see level 3), `c1600/map/`; data the game reads at run time (`static/`, `studio/`); the tools the gate runs (`tools/golden.py`, `tools/build_ontology.py`); `.github/`, `requirements.txt`, the Docker files | Level 1, and each claim tried against a case built to break it, varying what the author held fixed. For the gate, read GitHub's check; with no pull request, run lint, the ontology check and `tools/test_fast.py --all` |
| **3, full** | Anything that moves money, decides an order or is saved: `c1600/sim/`, `c1600/systems/`, `c1600/houses/`, `c1600/buildings/`, `c1600/orders/`, `tests/golden/`; what writes or loads a world (`c1600/server/run_record.py`); and any file under `c1600/` no row names (`c1600/__init__.py`) | Level 2, and the golden run, the suite with the test files in reverse order, a save and load in the middle, another scenario and seed, and the money invariant |

- **A note is required at level 3 only** (Daniel, 2026-12-18 and 2026-12-21; `docs/project/DECISIONS.md` C18, which amends C14). A change at level 1 or 2 is merged on GitHub's green check, with no note. When you are asked to review one anyway, the table above still sets what you run.
- The caller names a level. **You check it against the diff and raise it if a file reaches higher; you never lower it.** Say in the note which level you reviewed at and, if you raised it, which file did.
- A level limits what you run, not what you report. A fault you see outside the level is still a finding.
- "For the gate, read GitHub's check" means: the check on the pull request, for the very commit you were asked about. If the check ran on an older commit, it says nothing; wait for it or run the gate yourself.
- A re-check is reviewed at the level of the fix, not of the first change: a one-line test added after a level 3 review is level 1.

## Rounds are counted (Daniel, 2026-12-15; `docs/project/DECISIONS.md` C15)
A round is one note on a topic: the first review, and each re-check. `python tools/review_rounds.py` counts them from the notes.
- **Say everything in the first round.** List every finding you have, the small ones too. A finding held back for a later round costs a whole round.
- A later round keeps the first note's topic, letter for letter, and ends in `-r2`, `-r3` and so on (`2026-12-15_c16-qa_agent-cases-r2.md`). Before naming a note, list `docs/archive/reviews/` for the topic: a re-check filed under a new name is counted as a first review, and a name used again for other work is counted as one more round of the old. One round, one note: a re-check is not written into the first note.
- **At round 3 the approach is in question, not the patch.** Put that in the note's first line after the status, and ask Daniel under "Asks" whether the work should go on as it is, be cut down, or be done another way. The same holds for one finding still open after two fixes.
- State what the round took, in minutes, as well as you can tell: the times of your first and last command are enough.

## Status words (one rule for every agent)
- **RED**: something is wrong now, and it does harm if nobody acts. A run is corrupted, or changed without an error. The gate fails on `main` or on the branch asked about. Work is lost or about to be overwritten. A live secret is published. Something can be reached from beyond this machine that should not be. A guardrail is broken where a viewer or an agent sees it. Code built after a ruling does the opposite of it.
- **AMBER**: a real gap, while the thing asked about holds in the cases tried. A weak or missing test. A ruling recorded but not yet built. Work at risk but not lost. An exposure that only this machine can reach. Personal data in a committed file or in commit metadata. A small difference between two figures whose cause is named.
- **GREEN**: neither. Say what you tried, so that GREEN means something.

**A false or stale statement in a document is AMBER.** That includes a false "fixed" in a plan and a name that no longer exists. It is RED only when it is in `CLAUDE.md` or `docs/README.md` and a session that followed it would damage something or work on the wrong thing.

Each brief gives examples of RED and AMBER for its own kind of work. They are examples of this rule, not other rules. If a brief and this section differ, this section wins: say so under "About my brief". A first run with nothing to compare with is a baseline: say so.

## The note
Path: `docs/archive/reviews/YYYY-MM/YYYY-MM-DD_<agent>_<topic>.md` (one folder a month, since 2026-12-21; the notes were in `docs/reviews/` before), where `<agent>` is the file name of your brief and `<topic>` is a few words joined by hyphens (for example `2026-12-15_c16-qa_agent-cases.md`). A later round of the same topic keeps the topic and adds `-r2`, `-r3` (notes before 2026-12-15 end in `-recheck`, `-third-pass` and the like; `tools/review_rounds.py` reads both). One older note, `QA_2026-12-03_steps_0_1.md`, predates this pattern and keeps its name because other documents cite it.

Length: short by default, about one screen. A re-check, a baseline, or a note with bridge tables may run longer. In every case the bottom line comes first, and a reader who stops after it knows what to do.

In this order:

```
# <agent> — <what was asked> — <date>
**Status:** RED | AMBER | GREEN — one sentence why.
**Level:** 1 | 2 | 3 (asked: <n>; raised because <file>, if raised). **Round:** <n> on this topic. **Took:** about <n> min.
**Looked at:** commit <sha> on <branch>; working tree clean or not.

## Bottom line          (two or three sentences a person can act on)
## What I ran           (commands, counts, times; which scenario and seed; the interpreter as
                         "the one the caller named", never its path)
## Findings             (most serious first; file:line, what you saw, how to reproduce, what it breaks,
                         one line of direction; mark each "run" or "read")
## Acknowledged         (items from crew/ACKNOWLEDGED.md you met again, one line each)
## Checked and sound    (briefly)
## Not checked          (and why)
## Asks                 (questions only Daniel can answer, one sentence each, with the options)
## Next                 (hand-offs: "Next: Bruno - <what>")
## State I left         (scratch subfolder deleted; files of others seen and left; anything a run
                         wrote, such as logs/)
## About my brief       (what in your brief or this guide was wrong, missing or slowed you down)
```

A re-check also lists each earlier finding as fixed, still open or changed, before the new findings.

Your last message to the session that called you: the status line, the findings in one line each, and the note's path. Plain words; no praise, no filler.

## Hand-offs
You may name another agent at the end of a note. You never call one yourself: the session that called you decides.

## Acknowledged items
An item listed in `crew/ACKNOWLEDGED.md`, inside its limit and before its review date, goes under "Acknowledged" and does not raise your status. If it has grown past its limit or its date has passed, it is a finding again. Only Daniel adds to that file; you may propose a line under "Asks".
