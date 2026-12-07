# Workstream A — Game mechanics, economy and full code review

**Status:** historical record since 2026-12-07 · **Created:** 2026-12-01 · **Log ends:** session 22, 2026-12-02 · **Today's state:** [WORKSTREAMS.md](WORKSTREAMS.md) §2.3

This was the brief the economy work started from. It is kept because the findings file, the decisions register and code comments cite its sections. Do not start from it: §2 describes the code before the fixes (no tests, money draining), the branch `economy-review` was never created (work reaches `main` by pull request from a branch), the three documents §6 asks for (`CODE_REVIEW.md`, `econ_baseline_2026-12.md`, `econ_after.md`) were never written, and of the §5 targets employment was dropped by ruling E10. What became of each target and of the "noticed in passing" list is in `WORKSTREAMS.md` §2.3.

---

## 1. Goal

Make the simulation a sound base for agents and players: an economy that stays alive for 200+ turns, mechanics that do what their comments say, and code that can be changed without fear.

Three outcomes, in this order:

1. **A written review** of every module: what it does, what is wrong, what is risky.
2. **A working economy**: money circulates, houses survive, prices move for reasons.
3. **A safety net**: tests and a ledger tool that catch the next regression in seconds.

## 2. Where things stand

About 24,500 lines of Python, no tests, three commits. Biggest files: `c1600/server/play_server.py` (266 KB, mostly one f-string HTML page), `c1600/sim/engine.py` (151 KB), `c1600/server/export_html.py` (136 KB), `c1600/sim/config.py` (74 KB), `c1600/systems/town.py` (52 KB), `c1600/systems/market.py` (49 KB), `c1600/sim/resources.py` (48 KB), `c1600/systems/governor.py` (45 KB).

The direction changed in April 2026 from a Governor game to a hacendado-merchant game with LLM-driven houses. Parts of the code still assume the old design.

### What was measured on 2026-12-01 (seed 1700, default roster, 56 houses)

| Measure | Value |
|---|---|
| Goods the city wants per turn, at base prices | ~4,760 PoE |
| What households can pay per turn | ~750 PoE |
| Total money (houses + treasury + households), turn 1 → 30 | 75,037 → 41,865 PoE |
| Houses' gold, turn 1 → 100 | 72,400 → ~21,000 PoE |
| Workers employed, turn 1 → 100 | 388 → ~120 (capacity ~1,180; labour pool 3,024) |
| Bankrupt houses at turn 100 | 21 of 56 |
| Goods at or near the price floor at turn 100 | 7 |

**Reading:** the glut is a symptom. The economy destroys about 1,100 PoE per turn, so demand shrinks until houses fail.

### Where the money goes (30 turns)

| Flow | PoE | Returns to anyone in the city? |
|---|---|---|
| Worker upkeep paid by houses | 14,556 | Partly — see wage skim below |
| Houses buy from `MERCADO` | 10,797 | No |
| Governor spending (~290/turn) | ~8,700 | Only 25% of guards + patrols, to the middle stratum |
| Bodega expansion | 3,720 | No |
| Households buy from `ENDOWMENT` | 2,769 | No |
| Mill + workshop + bodega overhead | 2,748 | No |
| Households buy from `IMPORT` | 2,435 | No (leaves the city — may be intended) |
| Houses buy from `STOCK` | 1,058 | No |
| Sales tax | 1,427 | To treasury |

Inflow: households paid houses 18,073; house-to-house trade was 17,636; exports and other income to houses came to roughly 23,000 (inferred as house revenue minus the two trade lines — **verify**).

### Three structural causes

1. **Sinks pay nobody.** The rows marked "No" above remove money permanently.
2. **Wages are skimmed.** `STRATA_SAVINGS_CAP_POOR = 400` while the wage bill is ~470/turn (and ~1,770 at full employment). `Town.allocate_strata_income()` sends everything above the cap to the treasury, so hiring more workers cannot raise demand.
3. **The middle stratum has no income.** It is 30% of the population and receives ~45 PoE/turn (`MILITARY_PAY_MIDDLE_FRAC` × guards/patrols + `CROWN_ENDOWMENT_MIDDLE`). All wages are credited to "poor", including artisans in mills and workshops.

### Experiments already run (in memory only — nothing was changed)

| Variant | Town spend, turn 30 | Houses' gold, turn 100 | Bankrupt, turn 100 |
|---|---|---|---|
| A. Today | 770 | 21,264 | 21 |
| B. Savings caps 4000 / 2000 / 2500 | 1,034 | 27,527 | 18 |
| C. B + 35% of wages to the middle stratum | 1,018 | 22,139 | 20 |

Neither fixes the decline. Closing the sinks has not been tried yet and is the first thing to test.

### Other things noticed in passing — verify each

- `production_this_turn` was empty for every building in every turn-log snapshot, so "produced" figures downstream may be zero or reset too early. Check where it is cleared relative to `snapshot()`.
- `/api/map` referenced `city_map.MAP_DATA`, which never existed (fixed 2026-12-01). `_build_agent_positions()` in `c1600/server/play_server.py` is defined but never called, so the game UI's agent dots have never rendered.
- `logs/run_default_*.json` and `logs/run_frontier_*.json` are not a plain list of turn logs; the loader shape is unknown. Find the writer and document the format.
- The treasury climbs to ~8,000 by turn 20 and then drains; the Governor's budget rule may be hoarding and then over-spending.
- Many houses report "no sales for N turns" from turn 3 with 60 units of raw stock: opening inventories and opening demand are mismatched.
- `c1600/houses/profile.py` still documents `preferred_good` as `"cloth" or "luxury_cloth"` — a leftover from the single-chain prototype.
- `__pycache__` shows deleted modules (`cotton_farmer`, `weaver`, `vertical_casa`, `agents/bodega`, `agents/mill`). Look for dead references.
- `server.py` and `c1600/server/play_server.py` both exist; confirm `server.py` is dead and remove it.
- April notes list four unfixed balance items: housing capacity is a stub; bread chain ratios (grain→flour→bread) against demand; bodega over-accumulation; merchant arbitrage too easy (FOB ×2.2, 8% threshold).

## 3. Scope

**In:** `c1600/sim/engine.py`, `c1600/systems/market.py`, `c1600/systems/town.py`, `c1600/systems/governor.py`, `c1600/sim/config.py`, `c1600/sim/resources.py`, `c1600/sim/events.py`, `c1600/systems/trade_policy.py`, `c1600/systems/world.py`, `c1600/systems/fleet.py`, `c1600/houses/player.py`, `c1600/houses/`, `c1600/buildings/`, `c1600/orders/agent_actions.py`, `c1600/brain/` (prompt and context only — see §7), the non-HTML Python in `c1600/server/play_server.py`, `runs/main.py`.

**Out:** anything visual. `static/`, `c1600/server/spectate.py`, `tools/art/build_tileset.py`, `tools/art/build_characters.py`, `c1600/map/city_map.py`, `c1600/map/maps.py` and the HTML/JS inside `c1600/server/play_server.py` belong to Workstream B.

## 4. Method

### Phase 1 — Build the instruments first (no behaviour change)

1. `tools/econ_ledger.py`: run N turns for a seed and print the table in §2 — money stock by holder per turn, every sink and source by label, consumer want vs budget, employment, bankruptcies, goods at floor/cap. Every `gold +=` / `gold -=` in the codebase must be attributable to a named flow; anything unattributed is printed as `UNEXPLAINED`.
2. `tests/` with `pytest`:
   - **Determinism:** same seed → identical turn log.
   - **Conservation:** total money changes only by named, intended injections and drains.
   - **Smoke:** 100 turns on 3 seeds without an exception.
   - **Contract:** the `turn_log` keys and agent fields that `c1600/server/spectate.py`, `cerebro` and `c1600/server/export_html.py` read are present.
3. Record today's numbers as `docs/econ_baseline_2026-12.md` so later changes are compared against something.

### Phase 2 — Read everything

One pass per module, in dependency order: `config` → `resources` → `c1600/buildings/` → `c1600/houses/` → `market` → `town` → `governor` → `events`/`trade_policy`/`world`/`fleet` → `player` → `engine` → `play_server` (Python parts).

For each module record in `docs/CODE_REVIEW.md`:

- **Purpose** in two sentences, and whether the docstrings still match the code.
- **Findings**, each with file:line, severity (`bug` / `design` / `debt` / `nit`), and evidence. A finding without a reproduction or a number is a hypothesis; label it so.
- **Dead code** and leftovers from the Governor-game and single-chain eras.
- **Hard-coded numbers** that should live in `c1600/sim/config.py`.
- **Order-of-operations risks** in `engine.run_turn()` (it is ~900 lines; map every phase and what state each reads and writes).

Use sub-agents for breadth if available: one reader per module group, each returning findings in the format above; then verify every `bug` finding yourself before it goes in the document.

### Phase 3 — Fix the economy

Work in small commits, one mechanism each, and re-run the ledger after every one.

Suggested order:

1. **Make sinks pay someone.** Route `MERCADO`/`STOCK`/`ENDOWMENT` purchases, overheads, bodega expansion and Governor spending to household strata (suppliers, porters, masons, soldiers, clerks). Imports are the one drain that may be right to keep — but then exports must be the matching inflow.
2. **Stop skimming wages.** Raise or remove the savings caps; if a cap stays, overflow should become demand (or lending), not treasury.
3. **Give the middle stratum wages.** Mill and workshop workers are artisans; pay them into "middle".
4. **Re-tune only after 1–3**: opening inventories, worker upkeep against prices, productivity multipliers (`NPC_PRODUCTIVITY_MULT = 2.0`), floor/ceiling multipliers, the Governor's budget rule.
5. **April list**: housing stub, bread chain, bodega accumulation, merchant arbitrage.

### Phase 4 — Mechanics review against the new design

Answer in `docs/CODE_REVIEW.md`, with a recommendation each:

- What can a player actually do in a turn, and which of those choices matter to the outcome? Which are traps or no-ops?
- What can an LLM house do today (`c1600/orders/agent_actions.py`: HOLD / PRICE / DUMP / HIRE / FIRE) versus a player? Which verbs come next: dispatch ship, buy inputs, build or buy a building, borrow, sign a contract?
- Should the Governor get actions (tax, budget lines, escort) through the same mechanism?
- Is the rule-based house AI good enough to be the fallback when the model is silent? Where does it make obviously bad decisions?
- What breaks first with several human players on one server (shared state, turn timing, `_sim` as a module global)?

## 5. Acceptance targets

Measured with `tools/econ_ledger.py` on seeds 1700, 1701, 1702, 200 turns, no player:

| Target | Threshold |
|---|---|
| Every flow in or out of the city is a named outside account (`EXTERIOR`, `CORONA`, `CAMPO`) | yes — open economy, decided 2026-12-01 |
| `UNEXPLAINED` money movement | 0 |
| Bankrupt houses at turn 100 | ≤ 5 of 56 |
| Employment at turn 100 | ≥ 60% of building capacity |
| Goods pinned at floor or ceiling for 10+ consecutive turns | ≤ 3 |
| City contentment, turns 50–200 average | ≥ 0.55 |
| Household budget ÷ household want | ≥ 0.6 |
| Tests | all green, run in under 60 s |

These are starting numbers. If the review finds a target is wrong for the design, change the target in this file and say why.

## 6. Deliverables

- `docs/CODE_REVIEW.md` — findings by module, sorted by severity, each with evidence.
- `docs/econ_baseline_2026-12.md` and `docs/econ_after.md` — before and after tables.
- `tools/econ_ledger.py` and `tests/`.
- Economy fixes as small commits on `economy-review`, each message stating the measured effect.
- `CLAUDE.md` "Open problems" updated to match.

## 7. Rules of engagement

- **Config is the source of truth.** New constants go in `c1600/sim/config.py` with a comment giving the reasoning and the measured effect.
- **Engine orchestrates only.** New logic goes in the domain module.
- **Do not break the `turn_log` contract** (§4 Phase 1 contract test). `c1600/server/spectate.py` and `cerebro` read it; Workstream B depends on `c1600/server/spectate.py`'s payload staying stable.
- **Coordinate, don't collide.** This workstream owns the files in §3. If a change is needed in `c1600/server/spectate.py`, `static/` or `c1600/map/city_map.py`, write it under "Requests for B" below instead of editing.
- **Design decisions are Daniel's.** Anything that changes how the game plays (who gets paid, what a turn represents, removing a mechanic) is proposed with numbers first, then implemented once agreed. Pure bugs can be fixed directly.
- `c1600/server/play_server.py` and `c1600/houses/player.py` have been truncated by large edits before: make small targeted replacements and confirm the file still parses.
- Known pitfalls are listed in `CLAUDE.md` → Gotchas.

## 8. How to start

```bash
git checkout -b economy-review
pip install flask flask-cors pytest
python -m c1600.brain.cerebro_cartagena --turns 5 --provider offline   # sanity: the sim runs
```

Then Phase 1, step 1.

## 8b. Request from Workstream B (2026-12-01): one ontology for the simulation side

The studio now keeps the visual vocabulary as data (`studio/world.json`, `tools/art/style.json`, `tools/art/assets.json`). The simulation's vocabulary still lives in code in three places and can drift:

- goods and their Spanish names: `resources.BASE_PRICES` and chains vs `cerebro.GOOD_ES`
- house archetypes: engine labels vs `cerebro.PERSONAS` and `cerebro.SPRITE_KIND`
- agent orders: `c1600/orders/agent_actions.py` grammar vs the wording in the cerebro prompt
- building kinds: `(building_type, chain)` pairs vs `studio/world.json` → `house_buildings`

Wanted from A: one file (suggested `studio/ontology.json`, generated from the code by a script, plus a test that fails when they disagree) listing goods, chains, building kinds, archetypes, strata, zones, errands, moods and order verbs, each with its id, Spanish label and where it is defined. B will read sprite and icon ids from it.

## 9. Requests for Workstream B

- 2026-12-01 — `studio/ontology.json` now exists (answer to §8b). It is generated: run `python tools/build_ontology.py`; never edit it by hand. Read sprite and icon ids from `building_kinds`, `goods`, `archetypes`; each entry has `era_from`, 29 of the 41 possible kinds are tagged 1600, and the 1600 roster actually uses 22.
- 2026-12-01 — Trades can now have buyer `CORONA` (the Crown buying gold). `c1600/server/spectate.py` `_PARTY` has no label for it; suggested: "la Corona".
- 2026-12-01 — `turn_log["flows"]` (outside money in and out, pay to households) is available if the stream wants a money ticker.

## 10. Log

- 2026-12-01 — Brief written. Baseline measurements and experiments A–C recorded above. No economy code changed.
- 2026-12-01 (session 2) — `tools/econ_ledger.py` added (call-site money ledger, no sim changes). Findings, corrected flow table, bug list B1-B9, fix experiments and the period check are in `docs/ECON_REVIEW_FINDINGS_2026-12-01.md`. The §2 flow table above is incomplete: see that file §2. No economy code changed; nothing committed.
- 2026-12-01 (session 3) — Decisions recorded: era-tagged content; open economy with named outside flows (money target in §5 changed accordingly); treasury surplus parked; turn length undecided, code stays time-agnostic; idle levy open. Bugs B1-B5 and B7 fixed in the working tree, `tests/test_sim.py` added (7 tests, ~9 s). New baseline and proposals A (outside flows) and B (era tags) are in the findings file, session 3. Not committed: an art session is committing on `main` in this same folder, so the `economy-review` branch needs its own worktree.
- 2026-12-01 (session 4) — Idle levy off. Proposal A implemented: `c1600/sim/ledger.py`, named outside flows, sinks pay households, savings caps no longer skim, imports consigned, profit share debited; `turn_log["flows"]` added. Proposal B implemented as tags only (`resources.ERAS`, `GOOD_ERA_FROM`, `era_from` on houses); no filtering yet. 10 tests green. Results and open items: findings file, session 4.
- 2026-12-01 (session 5) — Era key wired; scenario `cartagena_1600` (37 houses) runs 100 turns with 2-5 bankrupt and contentment 0.64-0.68 on three seeds. 12 tests green. Employment and household budget targets still fail: wage level vs prices is the next item (findings, session 5).
- 2026-12-01 (session 6) — Wage-versus-prices tests on `cartagena_1600` (14 variants, in memory). Wages and profit share are poor levers; Crown pay (outside money) is the clean one. Session 5's employment figure corrected. No code changed. Findings, session 6.
- 2026-12-01 (session 7) — Crown pay 600/turn; era stand-in demand (molasses, cured tobacco); two money leaks closed (tax bonus, bodega default). `cartagena_1600`: 1-3 bankrupt of 37, ~420 workers, unnamed money ~0. 13 tests green. Findings, session 7.
- 2026-12-01 (session 8) — The Crown buys smelted gold (`config.CROWN_BUYS`, budget 500/turn); the bar smelter is tagged 1600. `cartagena_1600`: 0 bankrupt of 38 on three seeds. `studio/ontology.json` generated by `tools/build_ontology.py`, with a test that fails on drift. 15 tests green. Findings, session 8.
- 2026-12-01 (session 9) — `docs/AGENT_SYSTEM_DESIGN.md` written: ontology-driven orders, seven gates, compiled per-house context, deals, engine-written memory, decision record, evaluation, build order. Proposal only; no code.
- 2026-12-01 (session 10) — Agent design decisions recorded (xAI, cast of one, same verbs for rule AI, same gates for the player, Spanish). Step 0 tooling: cast, spend ledger with budget stop, `tools/agent_trial.py`. Live xAI run pending on Daniel's machine. 17 tests green.
- 2026-12-01 (session 11) — Three live xAI trials of one house against the rules (worth 1,857, 5,288, 6,081 vs 3,954 on rules) drove fixes to the briefing and a capacity bug. Agent memory built: `c1600/brain/house_memory.py` (fact tabs, plan, lessons, creed, reflection). 20 tests green. Design doc sections 14-15.
- 2026-12-01 (session 12) — Fourth live trial with memory: worth 7,965 vs 6,081 without. Fixed bold-marker parsing, lesson restating, and a false lesson caused by valuing unsold stock in full (worth now counts stock at half). First new verb `BUY` with the gate chain, one verb table (`agent_actions.VERBS`) feeding parser, prompt and ontology, and `logs/decisions.jsonl`. 25 tests green. Design doc section 16.
- 2026-12-01 (session 13) — Live trials 5-7 (verb renamed BUY to STOCK after the model misread it; reasoning model; timeout and stand-in fixes). Cast houses are now asked on a cadence or on change, each in its own call; several model-driven houses can run together. 29 tests green. Design doc sections 16-17.
- 2026-12-02 (session 14) — First two-house live run read as a price game (both ended worse off). Voice register rewritten from epic to merchant. Rivals tab and scored EXPECT forecasts built. Politics layer (gremio, Cabildo, licences, Governor, favour, contraband) proposed. 31 tests green. Design doc sections 18-20.
- 2026-12-02 (session 15) — Decisions: gremio replaces cheapest-first for members; Cabildo elected; Governor is an agent on the same standards; nothing period-true off the table. Built the gremio (GREMIO / JOIN / LEAVE, floor, equal shares, fined breach, expulsion). New `turn_log["gremios"]` (for B: `gremios`, `proposals`, `events` with Spanish text, usable as bubbles). 34 tests green. Design doc section 21.
- 2026-12-02 (session 16) — Findings tab cut to plain numbers. Governor can join the cast: TAX / TARIFF / CAP / DENY onto `PlayerDirectives`, `OfficeMemory`, own call and wake rules; houses PETITION. New `turn_log["petitions"]` (for B: `events` are bubble material). 37 tests green. Design doc section 22. Open: `/directives` route bypasses the gates.
- 2026-12-02 (session 17) — First three-agent live run reviewed (design doc §23). Trial output now saved to `scriptoutputs/`. Creed made a temper, lessons no longer cut. Voice and Governor wording fixes. Demand: buyers never judged an offer by its own price; switch `DEMAND_AT_OFFER_PRICE` built, off, with measurements and options (§24) awaiting Daniel.
- 2026-12-02 (session 18) — Demand option B applied (buyers judge each offer; luxuries elastic). Second three-agent live run: a real price game, still no politics used (design doc §25). Open decisions: a house's goal (relative vs own wealth), the Governor's purpose and a spending order. 38 tests green.
- 2026-12-02 (session 19) — House goal is own wealth. Governor: `SPEND` replaces `CAP`; the Crown's situado now enters the treasury and he pays the garrison from it (`SITUADO_VIA_TREASURY`, rule pays in full so rule-only runs are unchanged). `HIRE/FIRE` may name the building. Third live run reviewed (design doc §26-27). For B: `turn_log["governor"]` gains `situado_received`, `garrison_spend`. 38 tests green.
- 2026-12-02 (session 20) — Agent architecture review written (`docs/AGENT_ARCHITECTURE_REVIEW.md`) and approved. Step 1 built: typed JSON orders (up to 3), per-agent narrowed schema, preview, one repair before commit, engine-filled figures in speech. For B: replace `_brain.on_action = …` in `c1600/server/spectate.py` with `agent_actions.wire(_brain, sim, GOOD_ES)` to get typed orders on the stream; without it the old text format keeps working. 40 tests green.
- 2026-12-02 (session 21) — Typed-JSON live run reviewed (design doc §29); speech slots and warnings fixed. Built the evaluation harness (`tools/agent_eval.py`) and the message bus (`c1600/systems/messages.py`: OFFER gremio/sell/buy, ACCEPT, REJECT, SAY). For B: `turn_log["messages"]` (`open`, `recent`, `events`) is bubble and thought-feed material. 43 tests green.
- 2026-12-02 (session 22) — Stepped back: `docs/AGENTS_AND_WORLD.md` written as the entry point (state, evidence, open problems, Line A agent system, Line B world and telenovela, proposed order). Harness gained `--repeats` and `--temperature`.
