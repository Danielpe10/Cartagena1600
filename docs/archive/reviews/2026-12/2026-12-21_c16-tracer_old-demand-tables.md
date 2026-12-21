# c16-tracer — the old demand tables with the needs on (N6, the rest) — 2026-12-21
**Status:** AMBER — the path reproduces; the old tables are nearly dead with the switch on, but two of them are still read in ways that are not obvious (the offer curve's per-good elasticity, and the pass-through of goods no need covers), and the tests still pin the off path.
**Level:** 3 for the coming change (it touches `c1600/sim`, `c1600/systems`). This note is a survey, no change reviewed. **Round:** 1 on this topic. **Took:** about 40 min.
**Looked at:** commit aab6615 on `needs-n6-retire` (worktree `c16-needs-retire`); working tree clean.

## Bottom line
With `NEEDS_DEMAND` True, `SUBSTITUTES` and its `SUBST_*` limits decide nothing on a normal turn; `STRATA_DIRECT_DEMAND`, `ERA_STANDIN_DEMAND`, `BASE_*_DEMAND`, `STRATA_BASE_DEMAND`, `STRATA_GOODS` and the per-class `DEMAND_ELASTICITY` dict are still computed every turn but only feed the goods order and the pass-through of goods no need of a class lists. The per-good `DEMAND_ELASTICITY_<GOOD>` constants are NOT dead: the market's offer curve reads them (market.py:1076). The goods no need covers are two for every class (`indigo_dye`, `quina_extract`) and one for the high class (`cloth`); in the 1586 run 60 turns, the old path bought 19.8 units against 12,847 by the needs (0.15 %), all of it the high class's cloth.

## What I ran
Free run, the interpreter the caller named, `PYTHONUTF8=1`, `cartagena_1600`, `START_1586_THIRDS=True`, seed 1700, 60 turns, 48 houses, `clean_room`, `NEEDS_DEMAND` True. A wrapper on `needs.demand` took each turn's `today` and the class parts no need of the class lists; `town.class_bought` was split between the two paths in proportion to what each asked of the good (an estimate: the market fills one list per good, it does not tag units). A second script listed, per good, which table names it and which needs cover it.

## 1. What is still read with the switch on
Chain: `Town.consumer_demand` (town.py:1140) builds the whole old demand, then at town.py:1417 calls `needs.demand` (needs.py:206), which replaces it.
- **Per-good base and elasticity** (`BASE_*_DEMAND`, `DEMAND_ELASTICITY_*`, config.py:286-357; read town.py:1217-1346 in `elastic_qty`): computed, then used by `needs.demand` only as `today` (needs.py:223 `class_parts(today)`, :234 the order of goods, the staples first) and for the uncovered goods (needs.py:226-228). Covered goods' quantities are overwritten (needs.py:231).
- **`STRATA_DIRECT_DEMAND`** (config.py:496; town.py:1373-1394): same: added into `today`, discarded for covered goods. Quantities only survive for goods no need of that class lists (none in the table: grain, fresh_fish, salted_fish, flour are all in `basic_food`).
- **`ERA_STANDIN_DEMAND`** (config.py:535; engine.py:639-648 sets `town.standin_demand`; read town.py:1375): same; molasses and cured_tobacco are goods of the `drink` and `tobacco` needs, and `needs.mix` gives a good of a later era its share (needs.py:71-90), so the stand-in is redundant with the switch on.
- **`STRATA_BASE_DEMAND`, `CLASS_BUYER`, `STRATA_GOODS`** (config.py:377, 687, 1722): `class_shares` (town.py:1099) and the wealth boost (town.py:1184, 1365) feed `today` and the class split of uncovered goods. Live only through those.
- **`DEMAND_ELASTICITY` dict** (config.py:438): read only at town.py:1385, inside the `STRATA_DIRECT_DEMAND` loop. Its `tools` rows are never read. Dead as soon as that loop goes.
- **Per-good elasticity constants, the one live use** (market.py:1076): `getattr(config, "DEMAND_ELASTICITY_" + resource.upper(), DEMAND_ELASTICITY_DEFAULT)` in `fill`, with `DEMAND_AT_OFFER_PRICE` True (config.py:491). It sets how much of a good the town buys at each offer's price. This applies to every good the households buy, needs or not, and to `_demand_ref` (market.py:528). Removing the constants without a replacement changes the demand curve for every good: this is the one that must move, not be deleted. Constants with no consumer-fill use: `_COTTON`, `_SUGAR`, `_TOBACCO`, `_CACAO` (inputs; nothing else greps them). `NEEDS[n]["elasticity"]` (config.py:587-596) is a separate figure read in `needs.asked` (needs.py:170) for the quantity, not the offer curve.
- **`SUBSTITUTES`, `SUBST_*`** (config.py:555-569): `chain()` returns no steps (market.py:1220 `range(0 if NEEDS_DEMAND ...)`), so `substitute()` never runs; `_subst_spill` is emptied at town.py:1413; `_apply_food_substitution` (town.py:1060-1092) runs only in the `elif` at town.py:1426. All dead with the switch on (still called with it off). Not dead: the market's `_subst_want/_subst_got` (market.py:657, 1303) are now filled by `needs.spill` (market.py:1295-1306, `NEEDS_SPILL_SHARE`), only the names say "subst"; `town.substituted`/`class_substituted` carry the spill's stand-in and `needs.met` reads them (needs.py:275). Keep those.
- **Read only when the switch is False:** `SUBSTITUTES`, `SUBST_*`, `_apply_food_substitution`, `chain()`, the `else` branches in `Town.update_happiness` (town.py:1007-1011, but `class_bought` is also set with the switch off under class purses, so those are live in the off path only).

## 2. Goods coverage
| Table | Goods | Covered by a need (class) |
|---|---|---|
| `SUBSTITUTES` | bread, flour, fresh_fish, smoked_fish, sausages, cured_meat, clothing; targets: grain, salted_fish, cloth | all covered (basic_food, good_food, simple/fine_clothing) |
| `STRATA_DIRECT_DEMAND` | grain, fresh_fish, salted_fish, flour | basic_food, all three classes |
| `ERA_STANDIN_DEMAND` | rum, molasses, cigars, cured_tobacco | drink, tobacco, all three classes |
| `BASE_*_DEMAND` / per-good elasticity | the above plus livestock, cloth, chocolate, fine_linen, wine_cask, paper_bundle, **indigo_dye**, **quina_extract**, water | covered except below |

NO need covers (the ones to move):
- `indigo_dye` (middle, `CLASS_BUYER`, config.py:687-690) and `quina_extract` (high): no need lists them. They are passed through unchanged (needs.py:226-228). Both exist: producers `indigo_dye` and `quina_extract` at resources.py:710, 726; base prices 42 and 40; but only in later eras (resources.py:1055-1056 gives 1780): the 1586/1600 run asked 184 and 247 units over 60 turns and bought none (dropped by `allowed_goods`, town.py:1434-1436).
- `cloth` for the **high** class (needs list `cloth` only in `simple_clothing`, which the high class has no row for in `NEEDS_AMOUNT`, config.py:607): the one pass-through that buys anything: 19.8 units in 60 turns. High has `STRATA_BASE_DEMAND` cloth 1.
- `rum` and `cigars` in the 1586 era read as uncovered only because the era lacks them (`goods_of` drops them, needs.py:33); they are then dropped by `allowed_goods`. They are covered in a full era (drink, tobacco).
- Not sold or made as demanded: `cacao`, `cotton`, `sugar`, `tobacco` have elasticity constants but are no household good; `tools` is in the `DEMAND_ELASTICITY` dict only, never in `consumer_demand`.

Covered per class, not only per good: `smoked_fish`, `sausages` are covered for middle and high only; `chocolate`, `paper_bundle` for high only; `fine_linen` for middle and high. `class_shares` gives them no poor part, so no gap there.

## 3. Who else depends on them
- **Tests** (read): `tests/core/test_substitution.py` (13 hits, sets `NEEDS_DEMAND` False at :27: the whole file tests the chain); `tests/core/test_class_purses.py:104-128` (False; reads `SUBSTITUTES["bread"][2]`); `tests/core/test_sim.py:131` (False; the era stand-in for rum); `test_needs_n3.py:199`, `test_needs_n5.py:76` (off path of contentment and the log). `tests/golden/rule_city.json:381-382` only names `SUBSTITUTES` in text; the golden figures come from the live run and would move only if a live path moves.
- **Tools:** `tools/staples_probe.py:41-42` sets `SUBST_DEPTH` and `SUBST_SHIFT_MAX`; `tools/turn_fingerprint.py:41` sets `SUBST_AFTER_ALL` (world "switches_on"); both would break on a deleted name only if they assign a missing attribute (setattr on config does not fail, so it would silently do nothing).
- **Brain, server, view, saves, ontology:** no hit for any of the names in `c1600/brain`, `c1600/server`, `static/`, `studio/ontology.json`, `run_record.py`. The turn log carries `substituted` and `moved_on_price` (town.py:1510-1511), read by nobody outside town/tests (grep shows none in server or brain); `moved_on_price` is empty with the switch on. `standin_demand` is rebuilt at engine build (engine.py:640), not saved.
- **Docs that name them:** `docs/core/NEEDS_DESIGN.md:5,26-28,124`, `docs/core/STATE.md:44,91,124`, `docs/core/ECONOMY_JOURNAL.md:59-63,347-348,1202,1250`; archive pages (history, leave).

## 4. Measurement (run)
Old-table path vs needs path, units bought in 60 turns, seed 1700, 1586 thirds, switch on: 19.8 vs 12,847 (cumulative per 10 turns: 0.3 / 1.2 / 1.4 / 4.1 / 5.0 / 19.8 old against 1,231 to 12,847 needs). Per good: old path only `cloth` 19.8 (high class); needs path 157.8 of cloth for the classes that have it. Asked but not bought through the old path: high cigars 494, high rum 413, middle rum 504, poor rum 428 (era lacks them), high quina 247, middle indigo 184, high cloth 79 (19.8 of it bought). The split is estimated from what each path asked of a good, since the market does not tag units; for every good except cloth it is exact (one path asks).

## Findings
1. **AMBER, read+run.** The per-good elasticity constants cannot just be deleted: market.py:1076 reads them for every household good's offer curve; a replacement (per need, or a small per-good table) must exist first. Direction: move the 20-odd values into one small table read at market.py:1076, or derive each from its need's elasticity (that changes the curve, so the scorecard moves).
2. **AMBER, run.** Goods no need covers: `indigo_dye`, `quina_extract` (later eras), `cloth` for the high class. Direction: a need (e.g. `dyes_medicine`) or a small `NEEDS_OTHER` table.
3. **AMBER, read.** `town.py:1369-1394` and `1217-1346` still run every turn for nothing that survives; the `needs.demand` order of goods (needs.py:234) still depends on `today`'s key order, so removing the old dict changes the fill order unless an order is given by config (the order of the needs, then the rest). This is the one place where behaviour can change by deleting code.
4. **AMBER, read.** Four test files pin the off path; they need to go with the chain, and `test_sim.py:131` (era stand-in for rum) needs a needs-based version (molasses in `drink` already covers it).
5. Docs: STATE.md:44 and :91 still list `SUBSTITUTES`, `SUBST_DEPTH`, `SUBST_AFTER_ALL` as live settings.

## Acknowledged
None met (`crew/ACKNOWLEDGED.md` not searched for these names).

## Checked and sound
`chain()` returns nothing with the switch on (market.py:1220); the spill path is separate and live (market.py:1295-1306); covered goods' demand is rebuilt from the needs (needs.py:229-232).

## Not checked
The golden run, the full test suite and the 1600 default roster (56 houses) were not run; a full-era 1600 count of the old path was not taken (the sets above for it are read from tables, not run). Saves from before were not loaded: they hold no config, so the removal of constants cannot break one; a save holding `needs_avail` or `class_substituted` was not tried.

## Recommendation: smallest safe order
1. Add the small tables first: the offer-curve elasticity per good (value-for-value from `DEMAND_ELASTICITY_<G>`), a table for `indigo_dye`, `quina_extract`, high `cloth` (units and class, price-elastic, as `needs.demand` pass-through now does), and a fill order list in config (copy today's key order). Point market.py:1076 and needs.py:223-234 at them. Golden and scorecard must not move (same numbers).
2. Then delete outright: `SUBSTITUTES`, `SUBST_*`, `_apply_food_substitution`, `chain()` and the `substitute()` closure, `ERA_STANDIN_DEMAND` plus engine.py:639-648 and town.py:1375-1377, `STRATA_DIRECT_DEMAND` plus town.py:1369-1394, the `DEMAND_ELASTICITY` dict, `moved_on_price`, and the `NEEDS_DEMAND` False branches. Rename `_subst_*` for what they now are (spill).
3. Last: `BASE_*_DEMAND` and `elastic_qty`'s tier list, once the order and the three uncovered goods live elsewhere; `STRATA_BASE_DEMAND` stays while `class_shares` is read (the fleet, `CLASS_BUYER`).
4. Risks: the golden run moves only through the goods order and the elasticity move (check turn fingerprints with `tools/turn_fingerprint.py`, worlds `1586_s1700` and `switches_on`); the scorecard of `ECONOMY_JOURNAL.md` should be run before and after step 2; tests in section 3 are rewritten, not just deleted (the off path stops existing, so `NEEDS_DEMAND` the switch itself could go too: a later step, with `test_needs.py:32`). Saves from before: none carry these names.

## Asks
Should `NEEDS_DEMAND` itself go with the tables, or stay as a switch for one more round? (Option: remove with step 2 / keep to compare scorecards.)

## Next
Next: Bruno - the same run on the 1600 default roster (56 houses) to see the old path's weight with rum and cigars in the era.
Next: Tomas - `town.py:1060` `_apply_food_substitution` and the `town.substituted` log key look like a defect only when the switch is False (the log says `moved_on_price` empty): confirm nothing outside tests reads it.

## State I left
Scratch scripts `logs/_tracer_probe.py` and `logs/_tracer_cov.py` in the worktree's git-ignored `logs/` were deleted. Nothing tracked changed; this note is untracked.

## About my brief
The paths in the brief were right. The ontology has no entry for these names, so the first search had to be the code.
