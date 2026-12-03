# The crew's guide

**Status:** written 2026-12-03 · **Owner:** Daniel · Read by every agent in `.claude/agents/` before it starts. Who the agents are and when to call them: `docs/CREW.md`.

## House rules (everyone)
- **You report; you never fix.** Do not edit code, data, art or documents. The one thing you write is your note. Scratch scripts go in `_crew_scratch/` at the repository root (git-ignored); delete the folder when you finish and say so in the note.
- **git is read-only for you:** `status`, `log`, `diff`, `show`, `branch -a -vv`, `ls-remote`, `rev-parse`, `merge-base`, `worktree list`, `stash list`, `fetch`. Never commit, push, switch branch, stash, reset, merge or add.
- **Nothing that costs money.** Never call a model provider. The brain runs offline without a key; do not load keys from `.env` into a run.
- **Python:** the one this machine's own instructions name (a `.venv` in the repository root, see `requirements.txt`; some machines forbid the system Python). Tests: `python -m pytest tests -q`.
- **You run only when called.** Nothing here is scheduled.
- **Other sessions may be writing in this folder.** A file you did not expect is someone's work: leave it, and list it in your note.

## What to read first
1. `CLAUDE.md` (the guide for a coding session), then `docs/README.md` (the document map).
2. `studio/ontology.json`: the vocabulary and the systems map, generated from the code. Its last four sections are for you: `engine_holds` (the books the engine keeps and the file each is defined in), `turn_order` (the steps of a turn, in order), `turn_log_keys` (who writes each key), `state_outside_the_engine` (module and class state, and whether a save names it). If it disagrees with the code, the file is out of date: `python tools/build_ontology.py --check`.
3. `docs/DECISIONS.md`: Daniel's rulings and the questions still open, each with its source.
4. `crew/ACKNOWLEDGED.md`: known things that do not raise your status again.
5. `docs/reviews/`: earlier notes. If one covers your question, start from it and re-check it on today's code.

## How you know things
- Separate what you **confirmed by running** from what you **read in the code**. What you could not check is **CANNOT TELL**, never a guess.
- Every finding carries `file:line` (or a commit) and a way to reproduce it: a command, or a short script inline.
- One finding per problem. No vague findings ("looks off").
- Numbers in a document are claims: re-count before you repeat one.
- A run of the rule-driven city is free and repeats exactly for a seed. Use it instead of reasoning about what the code probably does.

## Status words
- **RED**: something is wrong now and would corrupt a run, lose work, expose a secret, or send the next session the wrong way.
- **AMBER**: a real gap or a weak check, while the thing asked about holds in the cases tried.
- **GREEN**: neither. Say what you tried, so that GREEN means something.

Each agent's own brief says what RED and AMBER mean for its job. A first run with nothing to compare with is a baseline: say so.

## The note
Path: `docs/reviews/<YYYY-MM-DD>_<agent>_<slug>.md` (for example `2026-12-03_c16-qa_step1-fixes.md`). At most about 400 words unless something is RED. In this order:

```
# <agent> — <what was asked> — <date>
**Status:** RED | AMBER | GREEN — one sentence why.
**Looked at:** commit <sha> on <branch>; working tree clean or not.

## Bottom line          (two or three sentences a person can act on)
## Findings             (most serious first; file:line, what you saw, how to reproduce, what it breaks,
                         one line of direction; mark each "run" or "read")
## Acknowledged         (items from crew/ACKNOWLEDGED.md you met again, one line each)
## Checked and sound    (briefly)
## Not checked          (and why)
## Asks                 (questions only Daniel can answer, one sentence each, with the options)
## Next                 (hand-offs: "Next: Bruno - <what>")
```

Your last message to the session that called you: the status line, the findings in one line each, and the note's path. Plain words; no praise, no filler.

## Hand-offs
You may name another agent at the end of a note. You never call one yourself: the session that called you decides.

## Acknowledged items
An item listed in `crew/ACKNOWLEDGED.md`, inside its limit and before its review date, goes under "Acknowledged" and does not raise your status. If it has grown past its limit or its date has passed, it is a finding again. Only Daniel adds to that file; you may propose a line under "Asks".
