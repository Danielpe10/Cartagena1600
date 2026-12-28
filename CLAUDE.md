# Cartagena 1600 — Claude Code Guide

Pixel-art colonial economy sim set in Cartagena de Indias, c. 1600. Turn-based, pure-Python simulation served by Flask.

**Direction (since April 2026):** no longer a top-down Governor game. The player is a *hacendado-comerciante* running a trading house (`PlayerCasa`), the Governor is an NPC, and the long-term target is a multiplayer world populated by LLM-driven houses. **New features target the entrepreneur player and the agents, not the Governor.**

**Current focus (Dec 2026):** agents that play and can be watched — a stream-ready spectator view plus an LLM "brain" that gives each house a plan and a voice.

## Three areas: start with yours
The repository is one game in three areas (ruling C16, `docs/project/PARTITION_PLAN.md`). Read your area's state page before anything else, and the `CLAUDE.md` of the code folder you will work in: open them yourself, because a folder's `CLAUDE.md` is loaded only once a file in that folder is opened with the Read tool, and a search or a shell command does not count (the phase 3 trial, 2026-12-21). The code folders that have one: `c1600/sim` (the rules of the core), `c1600/systems` (one line for each system), `c1600/houses`, `c1600/brain`, `c1600/server`, `static`.

| Area | Code | Tests | Start with |
|---|---|---|---|
| **core**: the simulation | `c1600/sim`, `systems`, `houses`, `buildings`, `orders` | `tests/core` | `docs/core/STATE.md` |
| **agents**: the brain and its evaluation | `c1600/brain`, `tools/agent_*`, `tools/bake_off*` | `tests/agents` | `docs/agents/STATE.md` |
| **view**: server, map, the two views, art | `c1600/server`, `c1600/map`, `static/`, `studio/`, `tools/art` | `tests/view` | `docs/view/STATE.md`; `studio/README.md` is the source of truth for any visual work |

`tests/whole` (acceptance, structure, house rules, the drift alarm) runs for every change. Documents are filed the same way: `docs/core`, `agents`, `view`, `world` (lore, prologue, the game for a person), `project` (decisions, crew, structure, plans) and `archive` (every dated page; the crew's notes in `archive/reviews/YYYY-MM/`). `docs/README.md` is the map.

## Rules that hold everywhere
- **The repository is public:** no home path, Windows user name, e-mail address or key in anything committed. `logs/`, `__pycache__/`, `.env` are git-ignored.
- **Work reaches `main` by pull request from a branch** (since 2026-12-03). Commit after each working change.
- **The main folder stays on `main`.** Work on a branch in a worktree beside it (`git worktree add ../c16-<topic> -b <branch> origin/main`), never by switching the main folder's branch: two sessions then never share a checkout (Daniel, 2026-12-21).
- **One package, in layers.** The game is `c1600/`: `sim/`, `systems/`, `houses/`, `buildings/`, `orders/`, `brain/`, `map/`, `server/`. Imports are absolute (`from c1600.sim import config`) with the repository root on `sys.path`. A module imports its own layer or a lower one (`c1600.LAYERS`: foundations, world, orders, run, brain, view); `studio/ontology.json` → `code_layout` maps every module, and the ontology check fails otherwise. The root is closed to new modules. `c1600/brain`, `houses` and `buildings` have a `README.md` saying what they own; the others do not yet. Where a new file goes: `docs/project/STRUCTURE.md` (it also translates old file names that older documents use).
- **A new test or document goes in its area's folder**; a page with a date in its name goes in `docs/archive/`. A cited `docs/...md` path that leads to no file fails `tests/whole/test_doc_links.py`.
- **In the simulation:** config is the source of every number, the engine only orchestrates, every payment goes to someone named, every order passes `c1600/orders` (`c1600/sim/CLAUDE.md`). A change to the economy gets an entry with a scorecard in `docs/core/ECONOMY_JOURNAL.md`.
- **The crew:** seven on-call review agents in `.claude/agents/` (QA, versions, bridge, tracer, librarian, definitions, security), a runner and a screen editor (`c16-ux`: words and use of the seat's screen, against `docs/view/SEAT_WORDS.md`). They report and never fix; who to call for what is in `docs/project/CREW.md`; their shared rules in `crew/GUIDE.md`. Before marking a pull request ready for a core change, have `c16-qa` review the branch (a draft may be opened first, so GitHub's check is the gate the review reads; Daniel, 2026-12-16). Core here is level 3 (`crew/GUIDE.md`): anything that moves money, decides an order or is saved: `c1600/sim`, `systems`, `houses`, `buildings`, `orders`, `tests/golden/`, `c1600/server/run_record.py`. Any other change needs GitHub's green check and no review note (ruling C18, confirmed 2026-12-21); `c16-qa` may still be asked.
- **Daniel's rulings** and open questions are indexed in `docs/project/DECISIONS.md`.
- Python ≤3.11: no backslashes inside f-string `{}`.

## Running
```bash
python play_server.py --player "Don Diego" --archetype hacendado   # play
python play_server.py --spectate                                   # watch (opens /spectate)
python play_server.py --spectate --start 1586                      # the city after Drake's fire, on the real map's 1586 layer
python play_server.py --replay tests/view/fixtures/view_1586_s1700.jsonl.gz   # a recorded run: no simulation, no brain
python -m c1600.brain.cerebro_cartagena --turns 5 --show-prompt   # the brain alone, in the console
```
A full live run to leave alone (100 turns, the model cast, a spend ceiling): `.\tools\full_run.ps1` from PowerShell. Every run is recorded in `logs/runs/` (`c1600/server/CLAUDE.md`); stop a server with Ctrl+C once and wait for "Partida guardada". Brain providers and keys: `c1600/brain/CLAUDE.md`.

`requirements.txt` (Python 3.12): `flask` and `flask-cors` for the server, `pillow` and `numpy` for the art tools, `matplotlib` for the Caribbean map. The simulation, the brain and the tests need only `pytest`. The file says how to make a `.venv`; none is checked in, so use the interpreter your machine allows.

## Tests and the gate
- `python -m pytest -m "not slow"` (about a minute); `python -m pytest` runs the long simulations too (about six). By area: `python -m pytest tests/core` and so on (`tests/README.md`).
- `python tools/ci_areas.py` says which suites your change needs. `.github/workflows/tests.yml` runs the lint, the ontology check and those suites on every pull request to `main`, and everything on a push to `main`: a core change runs all four suites, an agents-only or view-only change its own and `whole` (ruling C17).
- On a slow machine, `python tools/test_fast.py` runs the tests in a throwaway Docker container across several processors.
- The golden run (`tools/golden.py`, `tests/golden/rule_city.json`) holds the rule-driven city's headline figures; a change that moves them on purpose updates it with a reason.

## Records
Screenshots, art previews and bake-off folders are not in this repository: they are in the private sibling repository `../Cartagena1600-records/`, each at the path it had here (ruling C16). `tests/whole/test_records.py` keeps them out.
