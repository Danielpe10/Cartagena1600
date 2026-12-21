# c16-tracer — why SMUGGLE cloth 5 was refused; where happiness 0.761 comes from — 2026-12-03
**Status:** AMBER — both traces reproduce exactly; the contentment figure credits goods nobody asked for or got (finding 1), and at turn 40 it swings with almost any constant (finding 2).
**Looked at:** commit 5b2e254 on `crew`; working tree not clean (other agents' notes in `docs/archive/reviews/`, untracked). First run of this brief: a baseline.

## Bottom line
The mill was refused at the **standing** gate: cloth is not a good it makes, uses or holds. Contentment 0.761 is the population-weighted mean of three per-class scores, each one third "how much of this turn's basket was filled" and two thirds last turn's score. Both chains below were observed on seed 1700, `cartagena_1600`, no cast.

## Trace 1: `SMUGGLE cloth 5`, Molino del Río, turn 5 (run)
1. `agent_actions.py:448` `apply` -> `:204` verb regex -> `:240-243` SMUGGLE branch: `{'verb':'SMUGGLE','good':'cloth','n':5}` (parses; not a shape refusal).
2. `:476-481` house found, not bankrupt -> `:567-568` `_execute` -> `_smuggle` (`:2768`).
3. `:2771` Crown book present. `:2776` `FOB_PRICES['cloth']` = 9.8. `:2777` cloth is in the 1600 era list.
4. `:2778-2779` `mine` = outputs and inputs of its buildings plus anything in store = {flour, grain, tools}. One building: mill, grain -> flour. Store: grain 12, flour 3.38, tools 0.09.
5. **Deciding line `:2780`**: `good not in mine` -> `:2781` gate `standing`, `:2782` message `cloth no llega por mar o no es de su trato`. Cash unchanged (1,431.14).

To pass, all of: the good has a FOB price (`config.py:124`); it is in the era; the house makes it, uses it as an input, or holds any of it (0.09 tools is enough); quantity 1 to 40; no landing by that house this turn; cost (qty x FOB x 1.0) at most half its cash. The same message covers the first three, so it does not say which one failed.
Passes at turn 5: **Taller Moreau, cloth** (mill, raw cotton -> cloth): `(True, 'desembarca 5 cloth sin registro por 49 pesos (por la aduana: 108)')`, cash 958.13 -> 909.13, cloth 1.96 -> 6.96. The mill itself passes with grain, flour or tools. A pass is not a success: Casa Aguirre + cloth and Hacienda San Marcos + raw cotton pass and are caught (goods taken, fine equal to the cost).

## Trace 2: `turn_log["town"]["happiness"]` = 0.761 at turn 40 (run)
`engine.py:2647` `turn_log["town"] = self.town.snapshot()` -> `town.py:1083` `round(self.happiness, 3)` (0.7612 -> 0.761) -> `town.py:735-740` weighted sum -> `:732` rolling score per class -> `:704-723` fill rates. Called at `engine.py:2225` with `market.unmet_demand`.

Inputs at turn 40:
- Class shares (`strata_fracs`): poor 0.6, middle 0.3, high 0.1.
- Last turn's scores: poor 0.7505, middle 0.7325, high 0.7473.
- `w` = 1 / `HAPPINESS_ROLL_TURNS` (3) = 0.333. Population 10,145 / `DEMAND_SCALE_POP` 8,000 = scale 1.268.
- `STRATA_BASE_DEMAND` (`config.py:343`) x scale = each class's quota per good; era filter leaves 7 / 10 / 13 goods (no rum, no cigars).
- `market.unmet_demand`: grain 33.46, bread 25.99, smoked fish 20.55, sausages 13.03, flour 10.04, wine 5.79, clothing 2.69, fine linen 1.21. `town._last_demand` (total asked): grain 73.49, bread 53.72, flour 38.32, smoked fish 28.55, sausages 26.66, clothing 52.65, wine 5.79, fine linen 3.32.

Combination: per good, fill = (quota - unmet x quota/total asked) / quota; class raw = plain mean of its fills (poor 0.8211, middle 0.7539, high 0.7520); new = prev x 2/3 + raw x 1/3 (0.7740, 0.7396, 0.7489); happiness = 0.6 x 0.7740 + 0.3 x 0.7396 + 0.1 x 0.7489 = **0.7612**. Recomputed by hand, equal to the engine.

Sensitivity: each of the 460 non-zero numeric constants and numeric tables in `config.py` (a table scaled as a whole) and 5 values of the scenario entry changed by +10% and -10% in memory, 930 runs, none crashed; restored and re-run: 0.7612. Largest moves at a true 10%, each confirmed in a fresh process:
| Constant | Change | Turn-40 figure |
|---|---|---|
| `IMPORT_FREQUENCY_TURNS` (10) | +10% | 0.624 |
| `BASE_FLOUR_DEMAND` (20) | +10% | 0.656 |
| `BODEGA_DOCK_WORKERS_PER_UNIT` (0.02) | -10% | 0.840 |

Larger but not a plain 10% on a constant: scenario `n_agents` 49 -> 44 gives 0.586; `IMPORT_SHIPMENT_SIZE` 3 -> 2 gives 0.659. The constants the function reads itself move it less: `HAPPINESS_ROLL_TURNS` 0.721 / 0.728, `DEMAND_SCALE_POP` 0.741 / 0.708, `STRATA_BASE_DEMAND` 0.761 / 0.760.

Stream view: `spectate.py:823` and `:842` -> `_build_state`, `:326` `city.happiness` = 0.761 -> `static/spectate.html:1331-1333` writes `Math.round(hap*100)+'%'` into the chip "Ánimo" (`:84`): the viewer sees **76%**, green at 55% or more. `_build_state` was run on the turn-40 log with flask stubbed in memory; the page was read, not opened. No other place in that page reads it.

## Findings
1. **(run) A good that was entirely unserved still scores as partly filled.** `town.py:704-718`: the quota comes from `STRATA_BASE_DEMAND`, the shortfall from the market. Turn 40, wine: the market asked for 5.79, got 0; the high class's quota is 10.14, so fill = (10.14 - 5.79) / 10.14 = 0.429. Bread: the quotas add to 84.96 against 53.72 asked. Reproduce: wrap `town.update_happiness`, print `strata_demand`, `strata_filled`, `_last_demand`. It raises contentment whenever price has cut demand below quota. Direction: decide whether the quota or the demand actually posted is the denominator.
2. **(run) The turn-40 figure is not a stable measure of any one constant.** 348 of 930 changes moved it (median 0.018; 41 by more than 0.05), and both +10% and -10% of `IMPORT_FREQUENCY_TURNS` lower it. The base series itself goes 0.634, 0.646, 0.745, 0.761 over turns 37 to 40. The mean of turns 31 to 40 (base 0.667) ranks differently: `STARTING_GOLD_MAX` -10% +0.057, `IMPORT_FREQUENCY_TURNS` -0.050, `IMPORT_MARKUP_FACTOR` +10% +0.045. Direction: a golden figure averaged over the last turns would say more.
3. **(read) The slum penalty is applied after the composite.** `engine.py:2242` lowers the poor score after `town.py:735` has summed, so the log's `happiness` and `strata_happiness.poor` of the same turn disagree when slums bite; the penalty reaches `happiness` one turn late. Not exercised here (slum index 0.004).
4. **(run) The refusal names the good in English** ("cloth no llega por mar...") when `apply` is called without `good_aliases` (`agent_actions.py:551`).

## Acknowledged
K4 (order table and cast in the module: cleared before each run). K10 (`run_turn` length).

## Checked and sound
Parser, gate order and message for SMUGGLE; the rate gate (second landing same turn: `ya desembarcó esta vuelta`); golden 0.761 reproduced; `tools/build_ontology.py --check`: up to date.

## Not checked
The stream page in a browser and the routes over HTTP (flask is not installed in this machine's Python; the server must not be started). Constants outside `config.py` (`politics.DEFAULTS`, `cabildo.py`). Tuples and sets in `config.py` (5). `CLAUDE.md`, `docs/README.md` and `docs/project/DECISIONS.md` were searched for the two subjects, not read in full. `python -m pytest` not run.

## Asks
None.

## Next
Next: Tomas - finding 1 (fill rate against a quota the market never asked for) and finding 3 (slum penalty one turn late).
Next: Bruno - quotas add to 84.96 bread against 53.72 asked at turn 40.

Scratch: `_crew_scratch/walter/` used and deleted. Files of others seen and left: `_crew_scratch/tomas/`, five untracked notes in `docs/archive/reviews/`.

## About my brief
- `c16-tracer.md` lists tools without Write, yet the guide requires a note file.
- It gives no RED / AMBER meaning for a tracer, though the guide says each brief does.
- It does not say how to build a free engine safely. `agent_actions.apply` appends to `logs/decisions.jsonl` by default and the cast and order table are module state; the pattern is `tools/golden.py` `clean_room` (`:67`). Point to it.
- "A few systems keep defaults of their own (`cabildo.py`)": `politics.py:38-44` too. Every `SMUGGLE_*` limit is there, read through `politics._cfg`, and none is in `config.py`.
- The gate list omits `shape`.
- `GUIDE.md` names a `.venv` in the repository root; there is none. The machine's Python has pytest but no flask, so `spectate.py` and `play_server.py` cannot be imported without a stub.
- `GUIDE.md` says delete `_crew_scratch/`; with several agents at once that removes others' work. Say "your own subfolder".
- `ontology.json` `turn_order` was right (`town.update_happiness` before `town.snapshot`) and `order_verbs.SMUGGLE.standing` matched the gate. `turn_log_keys.town` has `"from": []` though it is `self.town.snapshot()` (same for `market`, `governor`, `agents`), so it did not lead from the key to `town.py`. `order_verbs` gives no function or line per verb, does not mention the era test, and "sell" in fact means "holds any amount".
- Nothing warns that turn-end figures are chaotic, which matters for any "what would it take to change Y" answer.
- On this machine a search hook from another project (graphify) fires on every search here, and the harness wrote a background-task log under the user's temp folder when a command ran past three minutes. Neither is in the briefs.
