# Code review, 2026-12-04: construction-goods and construction-works

**Written for:** whoever fixes these two branches before their pull requests are opened (Daniel, or the next session).

Three reviewer agents, each with a narrow scope, read the code and ran short probes; none changed code. The lead checked the main findings of each against the code. Full reports: `goods.md`, `works_obras.md`, `works_engine.md` in this folder.

| Branch | Diff | Verdict |
|---|---|---|
| `construction-goods` → `main` | `139666e...0aed41e` | **MERGE WITH FIXES** |
| `construction-works` → `construction-goods` | `0aed41e...116db4c` | **MERGE WITH FIXES** |

## Fix before merge: construction-goods

| # | What | Where | Fix |
|---|---|---|---|
| G1 | The Calera buys back the depot's piedra (which the treasury paid for) through the town reserve, and pays `CAMPO`: city money leaves the city. 97.6 piedra in 80 turns | `resources.py:460` (piedra in `TOWN_SUPPLIES`) → `market.py:658-687` | Do not sell `TOWN_DEPOT_GOODS` through Stage 1 `buy_from_endowment` (or keep the depot in its own dict) |
| G2 | Ciudad scenario still spawns 49 houses: no quarry, kiln, tile works, brick kiln or sawmill; Casas Grandes impossible there | `config.py:1422` | `"n_agents": DEFAULT_COMPANIES` |
| G3 | Depot limit is 5% of the treasury **per lot**: five goods, about 23% of the treasury a turn | `engine.py:1799` | One budget per turn |
| G4 | No test for any new gate (piedra/cal/teja deferral, the materials dict, depot buying the new goods, the `own_inputs` skip) | `tests/` | A test each |
| G5 | `test_no_debt_outlives_a_bankruptcy_over_a_long_run` now passes vacuously (no bankruptcy on that seed) | `tests/test_politics.py:233-241` | A seed or forced failure where a house goes broke; `assert broke` |

Nits: buy-order test bar low (`> 5` of 30; use `> 20`); cal/teja in `DUAL_GOODS` (set is never read; drop them); two sources for the bill of materials in `buildings/housing.py`.

## Fix before merge: construction-works

| # | What | Where | Fix |
|---|---|---|---|
| W1 | The REBUILD/REPAIR text parser takes the first building and material word and ignores the rest: `REBUILD farm mill stone`, `REBUILD mill stone please` pass | `agent_actions.py:253-261` | Exactly `<building>` or `<building> <material>`; refuse leftovers; refuse `material` on JSON REPAIR |
| W2 | The 50% cash cap on materials is per good, so a stone rebuild orders about 2× the house's cash at once (gold 255 → 67) | `obras.py:117-129` | One cap shared across goods, or buy only the next turn's needs |
| W3 | A stalled work never ends (short of materials or cash, or a bankrupt owner) and blocks the building | `obras.py:187-213` | `WORKS_STALL_TURNS` in config: abandon and clear; rule houses fall back to a cheaper material |
| W4 | Player buildings: the deed is no longer charged, and the building's house holds only the operating budget (UI default 200) against a timber work of 350-500, so the work stalls and the building never opens | `engine.py:787`, `engine.py:824` | Seed the house with the work's real cost or gate on it; W3 handles the stall |
| W5 | A razed bodega keeps working (workers, wages, storage): bodegas are in the 1586 draw but the bodega code never reads `condition` | `obras.py:255`, `engine.py:2418-2464` | Honour razed in the bodega steps, or leave bodegas out of the draw |
| W6 | Tests: removing "labour waits for cash" or "labour waits for materials" fails nothing; no parser-refusal or cash-cap test | `tests/test_obras.py` | A test each |

Should fix (before the contracts branch makes the Calera work): a work draws the house's production inputs (the Calera's piedra) into its own needs (`obras.py:126-127, 191-199`); step 0b buys materials a house holds for its own open works (`engine.py:1801`).

Nits: three refusal lines per rule house per turn in the decisions file; HIRE on a razed building reported as applied; a finished work's "paid" values materials at today's price; downgrade and full-price rebuild of a damaged building not shown in the briefing; briefing worst-case test alternates razed and damaged; `works_solvency.py` resets `START_1586_THIRDS` to `False`, not its old value.

## Known before the review (still open)

Casas Grandes needs 40 fired_brick, the depot holds 36 (one config change); the brick recipe says 3 clay and 4; the three old money bugs (reserve purchases pay `CAMPO`, player building losses counted twice, `Casa.remove_building` refunds from nowhere); the Calera has no steady buyer; the 1586 start razes the producers.

## Checked and fine

Money stays explained (`unexplained` ≤ 0.01 over 80 turns); labour paid only through the ledger; nothing paid twice; turn order (step 0b, then `governor.act`, then `regenerate`); rosters 57 and 22 match their counts; `turn_log` additive only; saves carry the new state (the sim is pickled whole); the 1586 thirds are seeded and within one of a third (seeds 1700, 42, 7); the condition factor applied once in farm, mill and workshop; the golden diff explained.

## Outcome (2026-12-04, same day): all fixed

Two fixer agents, one per branch; the lead re-ran the suite and the ontology check on each before pushing.

| Branch | Head | Tests | Fixed |
|---|---|---|---|
| `construction-goods` | `df4497b` | 144 pass, ontology clean | G1-G5 and the nits, a commit each; golden moved by G1 and G3 (treasury keeps more, houses earn less; unexplained ≤ 0.1) |
| `construction-works` | `48a3ef4` | 200 pass, ontology clean | merge of the fixed goods branch; W1-W6; Casas Grandes (`Town.depot_cap` holds each tier's whole bill: brick 36 → 40); both "should fix" items; the nits; golden moved by the brick cap only |

**Decisions and changes beyond the list**
- **Depot share stays 5% a turn** (Daniel). With the per-turn budget the Tejar has almost no buyer (gold 2186 → 142 over 80 turns, seed 1700); tune with `tools/works_solvency.py` once the contracts branch adds wear and the wall.
- **Step B brought forward** (commit `90cee1f`): after the merge, G1 closed the town reserve to houses, and with the 1586 start on seed 1700 razed the only sawmill, so no work could ever finish. Only town buildings now take the thirds; farms and the timber, masonry, stone and tile mills are spared (`START_1586_SPARED_KINDS` / `_CHAINS`). A separate commit, so it can be reverted.
- **`BRIEFING_TOKEN_BUDGET` 5850 → 6000** (`05931e5`): after W3 the 1586 test run takes a different course and its longest briefing is 5981 tokens (two marriage letters); the briefing's form did not change.
- `WORKS_STALL_TURNS = 6`. With the 1586 start on, several early works stall and are reopened one material cheaper; every work finishes by turn 19.

**`tools/works_solvency.py`, 100 turns**

| Seed / 1586 | Calera | Treasury | Depot spend | Works done / abandoned | Houses failed |
|---|---|---|---|---|---|
| 1700 off | fails turn 79 | 14,092 | 2,833 | 0 / 0 | 1 (Calera) |
| 42 off | fails turn 100 | 12,921 | 2,620 | 0 / 0 | 1 (Calera) |
| 1700 on | fails turn 62 | 13,647 | 2,622 | 16 / 10 | 1 (Calera) |
| 42 on | fails turn 93 | 17,030 | 3,167 | 16 / 12 | 1 (Calera) |

Every run ends with every building sound. The Calera still fails (known; the contracts slice gives it buyers).

**Still open (nits, not merge blockers):** HIRE on a razed building reported as applied; a finished work's "paid" at today's prices; downgrades not shown in the briefing; the briefing worst-case test's razed/damaged alternation; `play_server.py` still says "Escritura: deed + capital"; a cast house's BUY order receives less cloth early than the house rule buys; W2's cap is at base prices, so market prices above base can push spend a little over half the cash. A save from the old works code (116db4c) still has its producers razed and keeps abandoning works.
