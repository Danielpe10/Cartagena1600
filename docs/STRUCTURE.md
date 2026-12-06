# Where things live — and where a new file goes

**Status:** written 2026-12-05 · **Owner:** Daniel · **Phase 0 done; phase 1 waits for Daniel's go**

The code is about 40 modules at the repository root plus four folders (`agents/`, `buildings/`, `cerebro/`, `tools/`). That worked for one person and one session. With several sessions, the crew and soon players, it costs: nobody can see the boundaries, `engine.py` imports about 25 root modules, and every new system lands at the root. This document fixes where things go now, and plans the move to packages.

## Today (after phase 0)

| Folder | What lives there | Rule |
|---|---|---|
| root `*.py` | The game: simulation, systems, orders, server, map | **Closed:** no new module here (a test checks it). A new module goes in the folder its layer will have in phase 1, or asks first |
| `agents/` | Rule-driven houses and merchants | One file per house kind |
| `buildings/` | Farm, mill, workshop, bodega, housing | One file per building kind |
| `cerebro/` | The agent brain and house memory | Standard library only |
| `tools/` | Scripts people run: golden, eval, trials, ledgers, art (`tools/art/`), maps (`tools/maps/`), QA shots (`tools/qa/`) | Never imported by the game |
| `tests/` | pytest suite; `tests/golden/` holds the golden run | `tests/conftest.py` keeps every test out of `logs/` |
| `static/` | What the browser loads: the stream view, sprites, music | Edited freely; not an f-string |
| `studio/` | The art studio: the world's look as data, maps, its reviewer | Read `studio/README.md` first |
| `docs/` | Design documents, rulings (`DECISIONS.md`), the document map (`README.md`) | **Flat:** file names are cited by code and tests, so they stay where they are |
| `docs/reviews/` | One note per crew review | Written by the crew; dated file names |
| `docs/archive/` | Write-ups and images kept for the record | Not current; nothing cites them as truth |
| `crew/`, `.claude/agents/` | The crew's shared rules and the agents' briefs | Daniel edits `crew/ACKNOWLEDGED.md` |
| `runs/main.py` | The old console entry point | Kept: `engine.py`, `play_server.py` and a brief cite it |
| `logs/`, `scriptoutputs/`, `art_raw/`, `runs/saves/`, `_crew_scratch/` | Output of runs, trials, art and the crew | Git-ignored (the score sheets `scriptoutputs/eval_*` excepted) |

## Phase 1 — the game as packages (proposed, not started)

One pull request moves every root module into a package by layer. It changes no behaviour: the golden run, the tests and the turn log stay the same.

```
c1600/                      the game, one importable package
  sim/                      engine.py, config.py, ledger.py, resources.py, glossary.py, events.py, chronicle.py, worldstate.py
  systems/                  market, town, governor, gremios, politics, cabildo, residencia, intel, messages,
                            petitions, relations, people, obras, muralla, fleet, world, trade_policy
  houses/                   today's agents/ (rule-driven houses and merchants)
  buildings/                today's buildings/
  player/                   player.py
  orders/                   agent_actions.py, player_gates.py   (every order passes here: ruling A4)
  brain/                    today's cerebro/
  map/                      city_map, real_map, plan_lots, maps, ashes_layer, ashes_view
  server/                   play_server, spectate, run_record, export_html
play.py                     one entry point: python play.py --spectate, --start 1586, --demo ...
tools/  tests/  static/  studio/  docs/  crew/       as today
```

Each package gets a short `CLAUDE.md`: what it owns, what it may import, and how to add to it. The rule between layers is the one `ARCHITECTURE.md` already states, now visible in the paths: `server` and `brain` call `orders`; `orders` call `systems` and `houses`; nothing below calls up.

**What the move must take care of**

| Risk | How it is handled |
|---|---|
| Saves are pickles that name module paths (`engine.SimEngine`, `agents.casa.Casa`) | `worldstate.load` reads with an unpickler that maps each old path to its new one; a test loads a save written before the move |
| Every import changes (about 65 files plus the tests) | Done by a script in one commit, reviewed by Tomas; nothing else in that PR |
| Commands in `CLAUDE.md`, the briefs, Docker and the README | `python play.py` replaces `python play_server.py`; the old name stays one release as a shim that prints the new command |
| Open branches (`human-seat`, `society-s1`) | They rebase after the move; git follows renames. Both are frozen, so the cost is paid once |
| Code comments and tests cite `docs/*.md` names | `docs/` is not moved |

**When:** before the Dec 14 gate, while no other branch is open, or right after the MVP on Jan 2. The later it waits, the more branches pay for it.

## Phase 2 — after the MVP

- Step 2 of `FOUNDATION_PLAN.md` (the system registry) fills `c1600/systems/` one system at a time; saves become JSON.
- `play_server.py`'s page leaves the f-string for `static/`; the player API becomes its own module under `server/`.
- The long documents split as `docs/README.md` proposes (for example `AGENTS_AND_WORLD.md`'s dated log).
