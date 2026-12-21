# Running the game server in Docker

`<Projects>` below is the folder that holds this repository's clone and worktrees on the machine.

*Written 2026-12-04. Files: `Dockerfile`, `compose.yaml`, `.dockerignore` in the repository root.*

`docker compose up` gives the same server as `python play_server.py --spectate --start 1586`. The game runs in a
container; the model (llama.cpp) stays native on Windows and the container calls it.

What this fixes:

- **No stale twin.** The container is always named `cartagena-game`, so a second `up` cannot start a second server.
  The port is published by Docker, so if something already holds it (a native `python play_server.py`, say), `up`
  fails with `ports are not available ... Only one usage of each socket address ... is normally permitted` instead
  of two servers sharing the port.
- **You know which worktree is running.** It is the folder you set in `CARTAGENA_TREE` (default: the folder you run
  `docker compose` from). To check: `docker inspect cartagena-game --format "{{range .Mounts}}{{.Source}}{{end}}"`.
- **No Windows venv.** Python 3.12 and the packages in `requirements.txt` are in the image (as of the day it was built: an image built before 2026-12-15 has no `pytest-xdist`, and `tools/test_fast.py` fetches it for the run until the image is rebuilt).

The code is not in the image: the worktree is mounted at `/app` when the container starts. Edits to the code are
picked up on the next start, without a rebuild. Rebuild (`--build`) only when `requirements.txt` changes.
The run records land in the worktree as usual, in `logs\runs\`.

## Start

From the worktree (PowerShell):

```
cd <Projects>\_wt_Cartagena_play1586      # or any worktree of this repository
docker compose up --build      # the first time, or after requirements.txt changes
docker compose up              # every other time
```

Then open http://127.0.0.1:5000/spectate (the container does not open a browser).

Extra arguments for `c1600/server/play_server.py` go in `GAME_ARGS`; they are added after the defaults, and a repeated option
wins:

```
$env:GAME_ARGS = "--seed 42 --turns 300"; docker compose up
```

A variable set with `$env:` stays for the rest of that PowerShell window; `Remove-Item Env:GAME_ARGS` clears it
(the same for `PORT`, `CARTAGENA_TREE`, `CEREBRO_PROVIDER`).

## Stop

Press **Ctrl+C** in the window running `docker compose up`, or run `docker compose down` from another window.
Then **wait for `Partida guardada`** in the log. On a long run, writing the record (world, run.txt, report.html,
summary) can take minutes; Docker waits up to 5 minutes before it kills the server. Do not press Ctrl+C a second
time: that kills the container at once and the record is not finished (turns.jsonl and world_latest.sav still hold
the run up to the last turn).

## Another worktree

`CARTAGENA_TREE` names the folder to serve. Relative paths are relative to the folder holding `compose.yaml`:

```
$env:CARTAGENA_TREE = "..\_wt_Cartagena_x"; docker compose up
```

To go back: `Remove-Item Env:CARTAGENA_TREE`. The worktree must be under `<Projects>\`. Only
one game container runs at a time: `docker compose down` the current one first.

## Another port

```
$env:PORT = "5001"; docker compose up
```

The server is published on 127.0.0.1 only: other machines on the network cannot reach it. Inside the container it
always listens on 5000, so the lines it prints say 5000; the address to open is the one in `PORT`.

## The brain

By default the brain is the local model: `CEREBRO_PROVIDER=local`, at
`CEREBRO_LOCAL_URL=http://host.docker.internal:8090/v1` (the Windows host, seen from the container).

Offline (rule-written lines, no model):

```
$env:CEREBRO_PROVIDER = "offline"; docker compose up
```

Any other `CEREBRO_*` variable set in the shell (`CEREBRO_MODEL`, `CEREBRO_SPEAKERS`, `CEREBRO_LOCAL_MAX_TOKENS`...)
is passed to the container. A `.env` file in the worktree is read as before (API keys, for example).

## Why the model is not in Docker

- The GPU is an RTX 5060 with 8 GB. In Docker on Windows the GPU reaches a container only through WSL GPU
  passthrough, and a Blackwell card needs a CUDA 12.8+ image. That is a second llama.cpp build to keep working, and
  the 8 GB would have to be shared with the native one.
- llama.cpp already works natively, on 127.0.0.1:8090, from `<Projects>\fcc-runtime`. The game
  server is the part that had the stale-port and venv problems; the model did not.

## Checking the brain can reach the model

The llama server listens on 127.0.0.1 only, but Docker Desktop forwards `host.docker.internal` to the host's
loopback, so the container reaches it anyway (verified 2026-12-04: `/v1/models` answered 200 from the container,
and a real brain call to llama-3.1-8b took 39 s with no error). To test again, with the game running:

```
docker exec cartagena-game python -c "import urllib.request; print(urllib.request.urlopen('http://host.docker.internal:8090/v1/models', timeout=5).read()[:200])"
```

The brain's own figures (calls, errors, last_error) are at http://127.0.0.1:5000/api/spectate/thoughts.

## Good to know

- **Start it with compose only.** Inside the container the server listens on every address (`0.0.0.0`); it is
  compose's `ports:` line, `127.0.0.1:<port>:5000`, that keeps it on this machine. Never `docker run -p 5000:5000`,
  never `network_mode: host`, never a `ports:` entry without `127.0.0.1:`. Even so, every process on this machine,
  WSL and every container can call it, with no sign-in (as with the native server).
- Every container on this machine can also reach the llama server through `host.docker.internal:8090`, with no key.
  To close that, start llama.cpp with `--api-key <key>` and set `CEREBRO_LOCAL_KEY` to the same key.

- `run.json` records the branch and commit in Docker too: the image has no git, so compose.yaml mounts four paths of the
  main repository's `.git` read-only under `/repo.git` (`HEAD`, `packed-refs`, `refs`, `worktrees`; never `config`, which
  can hold a credential) (`CARTAGENA_GITDIR`, default `..\_review_Cartagena1600\.git`) and
  `run_record._head_from_files` reads them from there. Whether the tree had uncommitted changes is not known there
  (`"uncommitted": null`).
  All four must exist before `up`: Docker Desktop does not refuse a missing one, it makes an empty folder by that
  name inside `.git` (an empty `packed-refs` folder can break git). `packed-refs` comes with a clone (or
  `git pack-refs --all`); `worktrees` exists while any worktree does. Check with
  `Test-Path ..\_review_Cartagena1600\.git\packed-refs -PathType Leaf` and `... \.git\worktrees`.
- If a run's ending was cut off (`run.json` has no `"files"`: the ending writes that last), finish it from its save:
  `..\_review_Cartagena1600\.venv\Scripts\python.exe tools/finish_run.py logs/runs/<run folder>`.
- The run folders are named by the local time; the container uses `TZ=America/Bogota` (the laptop's zone). Set
  `TZ` to change it.
- The container writes no `__pycache__` into the worktree.
