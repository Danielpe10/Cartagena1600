# Cartagena 1600 — the workstreams, where each stands

**Status:** written 2026-12-07 from `main` at `a621abf` (pull request 33 merged) · **Owner:** Daniel · **Kept by:** whoever lands a pull request that changes a row here; Laura (`c16-librarian`) checks it

This page says what the lines of work are, what landed in the week of 2026-12-01 to 12-07, what is open, and what comes next. It replaces the two briefs of 2026-12-01 (`WORKSTREAM_ECONOMY_REVIEW.md`, `WORKSTREAM_ART.md`) as the place to start; they are kept as the record of how the work began.

The evidence is in five notes and reports of 2026-12-07: `docs/reviews/2026-12-07_c16-versions_consolidation.md` (branches and pull requests), `docs/reviews/2026-12-07_c16-librarian_after-the-week.md` (stale statements), and three readers' reports on the agent line, the economy and the art line, summed up below. Nothing here was measured by a new run; figures are the ones the documents and the crew's notes record.

---

## 1. The target: the MVP

The plan of record is Daniel's document "MVP definition and work lock" (2026-12-05). It is kept outside this repository; `tests/test_mvp_acceptance.py`, `ARCHITECTURE.md` and `DECISIONS.md` cite it as "the MVP plan". Its substance is repeated here so the repository stands alone.

**The MVP** is a private, stream-ready demo: one command runs a 100-turn game of 1586 Cartagena in which two model-run houses, the Governor and the Cabildo play, shown on the isometric map with Spanish speech and music, at a cost Daniel caps. It is done on 2027-01-01 when all nine boxes are ticked.

| # | Box | State on 2026-12-07 |
|---|---|---|
| 1 | One command starts a 100-turn run and finishes without a crash on 3 seeds | **Part.** The rule-driven run passes on 3 seeds (`test_100_turns_on_three_seeds`). `tools/live_run.ps1` starts a live watched run in one line (40 turns by default). The one-command demo (`--demo`, run R7) is not built |
| 2 | Tests green on `main`, golden run included; unexplained money under 1.0 PoE a turn (E9) | **Holds.** The check passed on pull request 33, the last merged. Worst unexplained figure in the golden run: 0.1 |
| 3 | Two houses driven by the model; every order through the gates | **Part.** The acceptance test passes with a scripted provider. On `main` the stream host connects the brain by the old text path (`c1600/server/spectate.py:66` sets `on_action` only), so a live run gets one order a decision, no letters, no preview. Pull request 38 connects it with `agent_actions.wire` |
| 4 | The Governor spends his chest; the Cabildo elects; a guild's floor price holds | **Holds in rule runs** (two acceptance tests). Not yet seen in a live run's record |
| 5 | A run stays under the cost ceiling Daniel sets (O14) | **Open.** The run report is built (pull request 17) and a run stops at `CEREBRO_BUDGET_USD`. The measured 100-turn live run (R3) is not recorded, so there is no ceiling |
| 6 | The stream page: isometric map, moving people, PoE / turno / calidad, Spanish speech, four tracks of music | **Holds**, on the real-plan map's 1586 layer. Wind, cloud shadows and town sounds were added (pull request 33) |
| 7 | A 3-minute capture passes the QA agent | **Open.** No capture taken. The last soak of the view was on 2026-12-02, before the 1586 layer |
| 8 | SJinn's streaming terms and the platform's rules checked (O23) | **Open.** Daniel, by 2026-12-14. Blocks a public link, not the private demo |
| 9 | `main` protected; `docs/README.md` says how to run the demo | **Open.** GitHub reports `main` unprotected (C8 ruled, the setting is Daniel's). The run guide (R12) is not written |

**Dates in the plan:** gate 2026-12-14 (construction merged, three pull requests open at most, player routes behind the gates), gate 12-21 (two model houses finish 100 turns, cost measured, the Cabildo elects), feature freeze 12-24, release candidate 12-29, capture 12-31.

---

## 2. The lines of work

Each line names the documents to read. "Landed" means on `main`.

### 2.1 Agents: brain, orders, memory, cost

**Read:** `AGENTS_AND_WORLD.md` (state and evidence; its log stops on 2026-12-02), `TOKEN_ECONOMY.md`, `AGENT_ARCHITECTURE_REVIEW.md`. `AGENT_SYSTEM_DESIGN.md` is the design record; its header still says nothing is built.

| | |
|---|---|
| Landed this week | The laptop's seven commits replayed onto the package (32, with QA follow-ups in 35): the wake gate (a house is asked every 8 turns or on a reason), the options table twice as fast, political wakes. The run cost report (17). The Governor agent may spend what the rule may (13). The briefing budget of 9,000 (22). A local model through llama.cpp and Docker (23). `tools/live_run.ps1` with a cast of eight (40, ruling A20). The verb table holds 44 verbs |
| Open | **38** `briefing-targets`: the stream host wired for typed orders; speakers limited to their own orders; the rule bidder no longer sends bids the gates refuse; four local-model score sheets. Its last commit has no QA review. **42** `memory-persistence`: the brain's memory saved and loaded between runs (first half of A6) |
| Ruled, not built | A3 (rule houses get every verb agents have). The spend ceiling (A16, O14) waits for the measured run. A model house weighing a want of its own (`GAME_CONCEPT.md` §17, answer 3): the brain's goal line is still own wealth only |
| Next | Land 42 and 38. The 100-turn live run that measures cost (R3), then the ceiling in code (R4). Check the rivals tab and the EXPECT line in that run's journal (R11). After the MVP: `TOKEN_ECONOMY.md` T3 onward, role profiles, the noise between two runs of one seed |
| Not settled | A15 names grok-4-1-fast as the cheap tier; A20's note says the account no longer offers it. The handoff carried by pull request 38 asks for a review of the price and demand model before more briefing work; no document on `main` says so |

### 2.2 The human seat and the player's gates

**Read:** `GAME_CONCEPT.md`; `docs/reviews/2026-12-07_c16-tracer_player-routes-vs-gates.md`.

| | |
|---|---|
| Landed this week | A4 complete: every player route passes `c1600/orders/player_gates.py`, bounds only (19, then the last six routes in 39); `/directives` is always refused. The human seat (29): `tools/seat_desk.py` in the console, `tools/seat_play.py` in the browser, `tests/test_seat.py`. The options fingerprint sees the player's orders, routes and ships (37) |
| Open | Nothing in a pull request |
| Ruled, not built | The player has no route to rebuild, repair or bid on the wall (E22). No route tops up a building's float (E36). Seat steps H2 (brief and take apart), H3 (the steward), H6 (clock, many seats) |
| Not settled | The MVP plan freezes the human player until after the MVP and left the seat as a decision for Daniel; the seat was merged on 2026-12-06 and no ruling records that the freeze was lifted. Its rulings G1-G6 and questions O30-O37 are not in `DECISIONS.md` |

### 2.3 The economy and its clocks

**Read:** `ECON_REVIEW_FINDINGS_2026-12-01.md`, `UNITS_AND_TIME.md`, the E rows of `DECISIONS.md`. `WORKSTREAM_ECONOMY_REVIEW.md` is the record of sessions 1-22.

| | |
|---|---|
| Landed this week | Save and load of a world, the golden run (1-3). The two clocks (E13) carried through: the Governor's chest (6), voyages (7), words (9), the calendar (10), rent and spending caps (13), simple interest and contentment against the basket (14). `server.py` deleted (16). Skill floors in config (37) |
| Open | **43** `play-1586-replay`: FIRE cuts from a building that keeps a whole crew, a first crew only where input feeds a batch, Docker mounts, an ending cut off after a checkpoint. **Its check is red:** its own new test `test_an_ending_cut_off_after_a_checkpoint_is_finished_not_refused` fails on Linux with `FileNotFoundError` (`tests/test_run_record.py:286`) |
| Ruled, not built | E12 (a table of units per good). Row 9 of the clocks (one demography or two) is open |
| Known and not picked up | A ship's price is paid to nobody (`c1600/houses/player.py:355`, a bare `gold -=`; QA on pull request 39, finding 7). 13 of 56 houses fail by turn 100 in the `default` city and the cause is not known (Bruno, 2026-12-03); `cartagena_1600` shows 0 to 2. The staffing cap cuts processing output to 0.71-0.89 with no ruling on it. `tests/test_sim.py:114` still allows 10 PoE unexplained where E9 says 1.0 |
| The old brief's targets | Of the eight in `WORKSTREAM_ECONOMY_REVIEW.md` §5: named accounts and unexplained money hold; contentment holds (0.695, four seeds, E20); employment was dropped as an aim (E10); failed houses hold for `cartagena_1600` and fail for `default`; household budget against want, and goods pinned at a bound, have no measurement since session 5. The run the brief specifies (seeds 1700-1702, 200 turns) was never recorded |
| Frozen by the MVP plan | New economy rules that move the golden figures, unless a bug forces them. Switching skills on (O1) |

### 2.4 Construction and rebuilding after 1586

**Read:** `REBUILDING_SYSTEM.md`, `CONSTRUCTION_ECONOMY_REVIEW.md`, `LORE_1586.md`. All three still carry a header from before the work landed.

| | |
|---|---|
| Landed this week | Stone, lime and tile as goods (11). The book of works, REBUILD and REPAIR, wear, the wall by remate or administración with BID, the depot, the staffing cap (22; rulings E27-E33). The start by thirds, behind `START_1586_THIRDS = False` (23) |
| Ruled, not built | E26 (maestro de obras, concierto, a builders' guild, the alarife). E27 (the Governor's housing is still built at once). R3 (sack and fire reading a building's material) and R4 (the player's routes). `REBUILDING_SYSTEM.md` §5 still says works wages go to the poor (E34 says the middle) |
| Known and not picked up | The Casas Grandes work is never built; construction producers sit near zero cash |
| Next | R3, then R4. The registry move waits until after the MVP (C9) |

### 2.5 Politics, society and people

**Read:** `POLITICS_DESIGN.md`, `SOCIETY_FAITH_INQUISITION.md`, `INTEL_AND_LIES.md`.

| | |
|---|---|
| Landed this week | S1 calidad: lineage, fama and PROBANZA (30). Politics P1-P5 and intel were built on 2026-12-02 and confirmed as built (A17) |
| Ruled, not built | P6 (jail), pledges, COMPADRE. The tribunal and bondage (S2-S5) |
| Waiting for Daniel | O2-O6. Three questions in `SOCIETY_FAITH_INQUISITION.md` §10 that are not in the register: redoing a failed proof, the shares S1 already runs on, the 4× dowry |
| Frozen by the MVP plan | Depth of the Inquisition, families beyond what runs, later eras. S1 itself was merged on 2026-12-06 |
| Not settled | `AGENTS_AND_WORLD.md:209` says the residencia, the Cabildo and favour are not built; they are |

### 2.6 Art, the map and the stream

**Read:** `studio/README.md` (the source of truth), `MAP_1586.md`, `ART_ACT1_ASHES.md`, `FX_PLAN.md`, `DOCKER.md`. `WORKSTREAM_ART.md` describes the placeholder view of 2026-12-01.

| | |
|---|---|
| Landed this week | The 1586 stack: the city after Drake as a layer on the real-plan map, the wall rising from `turn_log["muralla"]`, run records, `--start 1586` (23). Ruin, scorched and works art published, the map census (31). Landmarks and port checked against the sources (34). A bigger Plaza Mayor, burnt and rebuilding houses mixed through the town (36). Effects stage 1: wind, cloud shadows, sea and town sounds (33). 45 sheets specified, 44 approved, 184 sprites published; no sheet waits on Daniel |
| Open | **41** `ceiba-centre`: the ceiba on the square's centre. It now conflicts with `main` in `studio/README.md` (33 added its entry there). **`fx-2`**, a local branch never pushed: effects stage 2, smoke from houses that worked a fire and smouldering ruins; one commit, not yet seen by the reviewer or by Daniel |
| Briefed, not built | The title card "Acto I: Cenizas", haze, crowd and stalls thinning with recovery (`ART_ACT1_ASHES.md` §7 step 4). A soak of the rebuilding city (step 5). Signs of the economy on a house (for sale, stock in the yard). Goods icons and portraits were never specified |
| Not settled | The MVP plan freezes "the second map from the real Cartagena plan" and asks for the standard map dressed (R9). Ruling V13 (2026-12-04) made 1586 a layer on the real-plan map and the demo now runs there, so R9 as written no longer describes the work. Effects are in no MVP box. Stage 1 was approved without the QA review `FX_PLAN.md` asks for |
| Known | `static/spectate.html:1394` counts 52 turns a year for the 1600 start; E13 and the 1586 start use 4 |

### 2.7 Foundations: gate, structure, crew, documents

**Read:** `FOUNDATION_PLAN.md`, `STRUCTURE.md`, `ARCHITECTURE.md`, `CREW.md`, `DECISIONS.md`.

| | |
|---|---|
| Landed this week | Steps 0, 1 and 4 of the foundation plan: requirements and the check on every pull request (1), save and load with the golden run (2, 3), the crew (4) and Rafa the runner (24). Pinned versions and a lint step (18). The architecture map (15). The game as one package, `c1600`, with a closed root and a README per folder (25, 27). The MVP acceptance test (20). Rulings recorded in batches (13, 14, 21) |
| Not started | Step 2 (the system registry; after the MVP, C9), step 3 (a typed `turn_log`), step 5 (a backlog). Step 6 (cost) is part built: see 2.1 |
| Waiting for Daniel | Protect `main` (C8). Whether score sheets are kept in git: pull request 38 commits four of them, so merging it answers the question in practice. Where the backlog lives: the MVP plan names `docs/BACKLOG.md`, which does not exist |

---

## 3. Consolidation: what is not on `main`

From Vera's note of 2026-12-07. Four pull requests are open; the work lock allows three.

| Pull request | Check | Merges into `main` | Note |
|---|---|---|---|
| 42 `memory-persistence` | green | clean | Land first |
| 38 `briefing-targets` | green | clean | Edits the same two memory files as 42: run the check on the merged tree. Last commit not reviewed by QA |
| 43 `play-1586-replay` | **red** | clean | Its own new test fails on Linux (2.3). Edits `agent_actions.py` as 38 does: the ontology check after both |
| 41 `ceiba-centre` | was running | **conflict** in `studio/README.md` | Land last, after resolving the log entry |

| Branch with no pull request | Holds |
|---|---|
| `fx-2` (local only) | **Work that exists nowhere else:** one commit, effects stage 2. Push it or it lives on one disk |
| `laptop-stash-2026-12-06` (local) | Two redrawn map pictures (`cartagena_real.sketch.png`, `.view.png`) that differ from `main`'s; newer or older is not known. The rest is on `main` |
| `preview-all`, local `fx-1`, `claude/github-work-review-591bb5`, `laptop-backup-2026-12-03`, four detached worktrees | Nothing that is not on `main` |
| `origin/play-1586` | Replaced by pull request 43; delete once 43 lands |
| `origin/art-ashes` | On `main` by content |
| `origin/fx-1`, `plaza-1586`, `live-run-script`, `player-gates-rest`, `skill-floors-config` | Merged; can be deleted on GitHub |

---

## 4. The MVP plan's runs

| Run | What | State |
|---|---|---|
| R0.1-R0.8 | Cost report, player gates, pins and lint, `server.py`, architecture map, construction line, acceptance test, rulings | Done 2026-12-05 |
| R1 | Review and land the art of `art-ashes` | Done (23, 31) |
| R2 | Land `play-1586` with `world-1586` | Done (23). Follow-ups in pull request 43, red |
| R3 | Live cost run, 100 turns, two cast houses | **Not done.** Daniel's laptop. Blocks R4 and box 5 |
| R4 | Cost ceiling in code and in the acceptance test | Not started |
| R5 | Branch cleanup | Listed in section 3; nothing deleted yet |
| R6 | Protect `main` | Not done. Daniel |
| R7 | One-command demo | Not started. `tools/live_run.ps1` is a first cut for Windows |
| R8 | Live demo run, 100 turns | Not done |
| R9 | Map dressing of the standard map | Overtaken: the demo runs on the real-plan map (2.6). Needs Daniel's word |
| R10 | Back views of the characters | 15 people have back views; no QA pass recorded |
| R11 | Rivals tab and EXPECT line in a live run | Not done |
| R12-R17 | Run guide, terms, freeze, release candidate, capture | Not started |

## 5. Where the week left the work lock

The lock runs from 2026-12-07; most of this landed just before or on that day. It is listed so the plan and the repository can be made to agree, by a ruling or by a change of plan.

- **Merged though frozen:** the human seat (29), S1 calidad (30). **Built though listed for after the MVP:** the package structure (25, 27), a local model tier (23).
- **In no MVP box:** effects (33, `fx-2`), memory between runs (42), the plaza work (36, 41).
- **Lock rules not yet in force:** three open pull requests at most (four are open); each pull request names its box (none does); `main` protected (it is not); `docs/BACKLOG.md` (not created).
- The lock says a rule is lifted only by a line in `DECISIONS.md`. No such line exists for any of the above.

## 6. Waiting for Daniel

1. **Protect `main`** (C8, R6): the GitHub setting.
2. **The measured live run** (R3) and then **the spend ceiling** (O14).
3. **The plan against the week** (section 5): record the seat, S1 and the real-plan map as rulings, or say what goes back in the freezer. Say whether effects are part of the MVP.
4. **O23**, by 2026-12-14.
5. **`fx-2`**: have it pushed and reviewed, or dropped.
6. **The two map pictures** in `laptop-stash-2026-12-06`: keep or discard.
7. The register's open rows that touch work in hand: O17 (one order per decision), O18 (does worth subtract debt), O1 (skills), and the seat's G1-G6 and O30-O37, which are not yet in the register.
