# Running a live game

*Written 2026-12-28 from the live runs of 2026-12-27 and 2026-12-28 (seeds 42 and 7, a cast of eight on Claude Haiku 5.5) and the scripts in `tools/`. It is the run guide the MVP's ninth box asks for. Update it when a script or a setting it names changes.*

A live game is 100 turns of the city after Drake's fire (the 1586 start) with eight of its houses played by a language model and the rest by their rules. It needs no one at the keyboard once started. This page says how to start one, watch it, stop it, read what it left, and what it costs.

## Before the first run

1. **Python and the packages.** `requirements.txt` says how to make a `.venv` in the project folder. The scripts use, in this order: the interpreter named in the variable `C16_PYTHON`, the project's `.venv`, then `python` on the PATH. On a machine that allows only one interpreter, set `C16_PYTHON` to its full path.
2. **A key.** Put the provider's key in a file named `.env` in the project folder, one line each: `XAI_API_KEY=...` or `ANTHROPIC_API_KEY=...`. The file is git-ignored. A key is never typed on a command line and never printed.
3. **A free port.** The server takes port 5000 unless told otherwise. If another game server is up, stop it or give `-Port 5001`.

## Start it

From PowerShell, in the project folder:

```
.\tools\full_run.ps1                                  # xAI, the cast of eight, 100 turns, seed 1700, at most 10 USD
.\tools\full_run.ps1 -Provider anthropic -Seed 42     # Claude Haiku 5.5
.\tools\full_run.ps1 -Provider offline                # no model and no cost: a dry run of the same thing
.\tools\full_run.ps1 -Turns 6 -Budget 1 -Port 5001    # a short try before a long run
```

The script opens the server in a second window and keeps the run moving from the first, one line a turn. It ends with `END` at the last turn, or with `ALARM` and the reason: the spend ceiling reached, ten failed calls, a server that no longer answers.

**A short try first.** Six turns cost about three cents on Haiku and show in five minutes whether the key, the model and the port are right.

**The settings a run reads.** They are environment variables, set before the script is called; `docs/agents/STATE.md` lists them all. The ones that matter here:

| Variable | What the runs of 2026-12-27 and 28 used | Why |
|---|---|---|
| `CEREBRO_THINKING`, `CEREBRO_EFFORT` | `adaptive`, `medium` | Thinking is what made Haiku beat the rules in the bake-offs (`docs/agents/STATE.md`) |
| `CEREBRO_TIMEOUT` | `300` | A call that thinks can pass the default wait |
| `CEREBRO_LOOP` | not set | The single pass plays the release (ruling A33) |

The spend counter prices each model at its own list prices when the brain knows them (Haiku 5.5, Sonnet 5.5 and 5.6, Opus 5.5 and 5.6, Fable 5.2); any other model is counted at grok-4.20's. For a model it does not know, set `CEREBRO_PRICE_IN`, `CEREBRO_PRICE_CACHED` and `CEREBRO_PRICE_OUT` in USD per million tokens, or the cost it reports is wrong.

**Without the script** (another shell, or to keep the run alive after the terminal closes), the same two steps by hand:

```
python play_server.py --spectate --start 1586 --turns 100 --seed 42 --port 5001 --speed 25 --no-browser
python tools/full_run_drive.py 5001
```

with `CEREBRO_PROVIDER`, `CEREBRO_CAST` and `CEREBRO_BUDGET_USD` set first. The cast of eight is in `tools/live_run.ps1`.

## Watch it

- The isometric page: `http://127.0.0.1:<port>/spectate?speed=25`
- The 3D page: `http://127.0.0.1:<port>/vista3d?speed=25`

Open one page, not two: each asks for the next turn on its own clock. The driver steps the run whether or not a page is open, and gives way to a page that is. Write `127.0.0.1`, not `localhost`, which costs about two seconds a request on Windows.

## Keep the machine awake

The driver asks Windows not to sleep while it runs. A closed lid still sleeps. On 2026-12-27 a run of seed 42 slept at turn 13 and woke eleven hours later: the call open across the sleep timed out and seven turns passed with no house woken, so the model was live on 87 turns of 100 (an unbroken run of seed 7 the next day read 96). The run finished and its record is whole, but it is a flawed pass. Leave the lid open and the charger in.

## Stop it

- **It stops by itself** at the last turn. The record is finished then, and the server stays up so the page can still be read; close it when done.
- **To stop early:** Ctrl+C once in the server's window, and wait for the words `Partida guardada`. A second Ctrl+C while it writes is ignored. Closing the window, or ending the process, leaves a record with no ending.
- **Did it end well?** `run.json` in the run's folder has a `reason`: `turns reached` or `server stopped`. No reason means the ending was never written.

## What a run leaves

Every run writes a folder `logs/runs/<stamp>_s<seed>_<start>/` (`c1600/server/CLAUDE.md`):

| File | What it holds |
|---|---|
| `summary.md` | The city at the first and last turn, every house with its gold, the bankrupt |
| `run_report.md` | Calls made and failed, tokens, the cost, the cost by house |
| `run.json` | The command, the seed, the model, and the reason it ended |
| `turns.jsonl` | Every turn's log, written as each turn ends |
| `decisions.jsonl` | Every order and what the gates answered |
| `thoughts.json`, `brain_journal.txt` | What each house planned, said and was asked |
| `memory.json`, `books.sqlite` | What the houses remember; the books of the play |
| `world_final.sav` | The world at the end |
| `view.jsonl.gz` | What the page was told each turn |

**To watch a run again** with no model and no cost, in either view:

```
python play_server.py --replay logs/runs/<the run's folder>
python play_server.py --replay logs/runs/<the run's folder> --view vista3d
```

`logs/` is git-ignored: a run to keep is copied to the records repository beside this one (ruling C16).

## What it costs

Measured on full runs of 100 turns with the cast of eight, 1586 start:

| Date | Seed | Model | Cost, USD | Calls failed | Bankrupt | Note |
|---|---|---|---|---|---|---|
| 2026-12-08 | 1700 | xAI grok-4.20 | 6.30 | not read for this page | not read for this page | `docs/archive/RUN_REVIEW_2026-12-08.md` |
| 2026-12-27 | 42 | Claude Haiku 5.5, thinking | 0.56 | 1 of 332 | 0 of 50 | Slept at turn 13; the model live on 87 turns |
| 2026-12-28 | 7 | Claude Haiku 5.5, thinking | 0.69 | 0 of 402 | 1 of 50 | Unbroken; the model live on 96 turns |

The ceiling for a run is 10 USD (ruling A27); `-Budget` sets it. A run that reaches it goes on with rule-written lines and no model (ruling A1), and the driver raises an alarm.

## What "the run passed" means

The MVP's first box asks that one command start a 100-turn run that finishes without a crash on three seeds. A run passes when `run.json` says `turns reached` at turn 100, `run_report.md` shows the cost under the ceiling, and the model was live throughout. It says nothing about whether the houses played well: that is the bake-off's question (`docs/agents/TOKEN_ECONOMY.md`).
