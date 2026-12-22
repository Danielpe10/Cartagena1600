# c16-tracer (Walter) — why the town ends smaller after E79: the sanitation line — 2026-12-21
**Status:** AMBER — the path reproduces hop by hop, and it is not the customs: the town's growth rides a cliff (sanitation above 25 PoE adds housing places) that the Governor's chest ratio decides, and E79 nudged that ratio by a few turns.
**Level:** 1 (asked: read and run; no code touched). **Round:** 1 on this topic. **Took:** about 45 min.
**Looked at:** commit db2c9de on `grain-supply` (after) and 59337f2 unpacked into the scratch folder (before); working tree clean except the untracked `.vscode/` and this note.

## Bottom line
1. The customs drop is real but small: bread import tariff, about 1% of the Crown's inflow (2,000 of about 150,000 PoE over 150 turns). It reaches the town only through the Governor's chest ratio and one threshold, so it is a cause on average (about 3 of 105 turns tipped from "investment" to "normal") and not a reliable one: on 24 fresh seeds the population effect is about 1 standard error, and a single seed can swing 2,000 either way for 7 PoE a turn.
2. The mechanism that makes it matter is a rule, not the economy: `engine.py:2618-2644` creates housing places out of nothing (1% of the population per turn) on every turn the Governor's sanitation line is above 25 PoE, and that line is above 25 only when the chest holds at least 1.5 turns of his own spending (`governor.py:543-550`). The ratio sits at that line (mean 1.6 to 1.8, spread 0.25). Of the town's gross capacity growth, that term is 60 to 65%, housing built is the rest.
3. Smallest honest options: say so in the journal and leave it (cost: none), or make the term smooth (cost: a rebalance, golden and scorecard moved). Detail in finding 3.

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, `golden.clean_room`, decisions file to nowhere. Scripts in my scratch subfolder (deleted).
- Per-turn trace of both trees: default roster seeds 1700 and 123, 150 turns; 1586 start (`START_1586_THIRDS`, scenario `cartagena_1600`) seed 1700, 200 turns. Treasury and `Town.housing_capacity` were made properties for the probe, so every change is booked to the function that made it.
- Causal tests, default roster, 150 turns, mean population of the last 10 turns, seeds 11 to 34 (24 seeds, none of them the seeds QA used): before; before with customs not paid in; after; after with 7 PoE a turn added to the chest (the customs gap). Seeds 1, 2, 3, 4, 5, 6, 123, 1700 were run first as a pilot and gave the same direction.
- Bread import lots counted at `post_import_sell_order`, seed 1700.

## Findings

### 1. How sanitation is decided, and why it falls (run + read)
Chain (default roster, seed 1700, 150 turns):
- Spend line, `Governor.allocate_budget`, `governor.py:554-555`: spendable = treasury x 0.8 x `spend_mult`, where `spend_mult` is 0.5, 1.0, 1.5 or 2.0 by the ratchet.
- Ratchet, `governor.py:538-550`: `treasury_ratio = treasury / mean of his last 4 turns of spending` (the 600 PoE situado is in that spending); under 0.5 austerity, under 1.5 normal, under 3.0 investment.
- Share and cap, `governor.py:564,587-589,630,636`: sanitation takes `p_sanitation / total_priority` of spendable (priority 0.8, plus 0.5 if the Gini is above 0.40), capped at `GOV_SANITATION_MAX` (20) x `cap_mult` (`governor.py:613-617`). In normal mode `cap_mult` is 1, so the line is 20; in investment mode it is 1.5 to 2.7, so the line is 30 to 55.
- It reads the treasury and the town's Gini (and `cotton_gap`). It does not read revenue, customs or happiness directly. Customs enter only as PoE in the chest: `engine.py:2658-2661`.
- Where the ratio sits: four traced runs, mean ratio 1.59 to 1.80, spread 0.21 to 0.28, about 40% of turns within 0.15 of the 1.5 line (probe, read at `allocate_budget`). Turns in investment mode: seed 1700, 117 before and 103 after; seed 123, 93 and 79. On the 24 fresh seeds: 105.3 before, 102.4 after (paired -3.0, standard error 2.5).
- Customs is one of many inflows into the chest. Seed 1700, 150 turns, by writer: situado +90,000 (`receive_situado`), alcabala +59,756 before and +56,841 after (`fund_treasury`), customs +1,809 before and +192 after (`_fund_the_treasury`, with the pay-in of crown sales), gold recirculation +9,656 and +7,900. Alcabala moved more than customs in both default runs (-2,915 and -1,836).
- Is customs the cause? Partly, on average, and the test shows it three ways. Before with customs removed entirely: 102.1 investment turns against 105.3 (paired -3.2, SE 2.5), population -340 (SE 337). After with 7 PoE a turn added: 105.2 against 102.4 (paired +2.9, SE 1.6), population +435 (SE 267). E79 itself: -3.0 and -381 (SE 370). Three comparisons, same sign and the same size (about 3 turns, about 350 to 430 people); none significant alone, and at a seed level the swing is far larger than the mean (seed 1700 after: +2,700 people from the 7 PoE top-up; seed 1 the other way, -2,000).
- It is not the only link: in the 1586 run for seed 1700 the same E79 made the town larger (investment turns 125 against 126, mean population 2% (turns 1 to 50) and 5% (turns 51 to 100) higher), and by turn 200 both end at the ceiling `GROWTH_POP_CAP` 25,000 (`config.py:1787`). On six 1586 seeds the end figure is 24,865 before and 24,445 after, at the 25,000 ceiling in five of six seeds before and three of six after, so the 1586 end figure is carried by the slow seeds (seed 4 after: 22,180).

### 2. The slum term, and how much of the gap each link carries (run)
- `engine._slums_and_sickness`, part C, `engine.py:2615-2644`: sanitation above 25 PoE gives `SLUM_DECAY_GOOD` = -0.01, so `_decay_delta = int(-0.01 x population)` and the capacity rises by that much, only if `population >= housing_capacity` (`engine.py:2632`) and never past 4 x population. Between 10 and 25 the rate is 0 (`SLUM_DECAY_STABLE`), below 10 it removes 0.5% (`config.py:1030-1033`). The 25 and 10 are absolute PoE, not a share of `GOV_SANITATION_MAX`.
- Capacity is the town's limit: population tracks it to within about 100 people (end of run, seed 1700: 22,180 against 22,125 after; 25,000 against 25,031 before).
- Capacity change over the run, by the function that wrote it (probe, before / after):

| run | slum term | housing built (`governor.py:935`) | wear (`_housing_wear`, `governor.py:1066`) | population gap at the end |
|---|---|---|---|---|
| default 1700, 150 turns | +12,305 / +10,884 (-1,421) | +7,500 / +6,300 (-1,200) | -4,274 / -4,559 (-285) | -2,820 |
| default 123, 150 turns | +11,169 / +6,813 (-4,356) | +5,900 / +6,000 (+100) | -4,085 / -3,423 (+662) | -3,614 |
| 1586 1700, 200 turns | +12,678 / +15,911 (+3,233) | +8,400 / +6,000 (-2,400) | -6,089 / -7,123 (-1,034) | 0 (both at 25,000 on turn 200; after was ahead mid-run) |

- So in the two default runs the slum term carries 49% and about 120% of the gap, building 41% and 0%, wear 10% and -18%. Building falls in step with sanitation because both lines are sized by the same `spend_mult` (the housing line is lower in the same turns: seed 1700 turns 101 to 150, 13.8 against 9.9 a turn).
- Rule of thumb from 96 runs: final population against turns above 25 PoE, correlation 0.85, slope 119 people per turn. Three fewer turns is about 360 people, which is the size of the whole gap on the fresh seeds. QA's 800 to 900 over 24 seeds is 6.5 turns (107 to 100.5) at that slope (about 770), so the arithmetic closes.

### 3. What the rule does, and what I would change (read + run)
The slum term is not a slum rule: no slum, no overcrowding index, no sickness is read in the decay step (`_slum` is read for the sickness roll at `engine.py:2598`, and that never fired in any traced run: disease turns 0). It is a growth rule: 1% more places a turn for as long as the chest is at least 1.5 turns of spending. It makes up 60 to 65% of the gross capacity growth in the traced runs (seed 1700 before: +12,305 against +7,500 built). An exact-threshold cliff on a ratio that lives at the threshold is what turned a 1% customs line into a visible population gap.
- This is not "growth tied to imports": the customs line only matters because the chest ratio is at 1.5, and anything of the same size (a 7 PoE change in alcabala, the pirate losses of -1,763 against -1,163, gold recirculation -1,757) would do the same. Local bread replacing imported bread is a true economic effect (the Crown loses the 20% tariff on about 415 imported loaves over 150 turns, seed 1700: 1,783 PoE customs at 4.31 a loaf, down to about 45 loaves) and it is not large.
- Alcabala is not gained back: it is charged on the sale whether the loaf is imported or local (`market.py:1096-1100`), so a local loaf pays the same tax on a lower price, and alcabala fell in both default runs (it grew in the 1586 run, where the town was larger).
- Smallest changes, none built:
  1. Nothing; write the cause into the journal entry (the town is smaller by about 3 turns of a cliff, one standard error on 24 seeds). Cost: a paragraph. This is my recommendation if Daniel is content that the town grows only while the Crown is solvent.
  2. Make the term smooth: replace the three steps with a rate proportional to `sanitation_effectiveness` (spend / `GOV_SANITATION_MAX`, already clamped to 0 to 1, `governor.py:755`), for example rate = -0.01 x (effectiveness - 0.5) x 2 between effectiveness 0 and 1, so the rate runs smoothly from +0.01 to -0.01 and has no cliff. Files: `c1600/sim/engine.py` (part C, about 10 lines), `c1600/sim/config.py` (the rate constants), maybe `docs/core/STATE.md` row 83. The disease thresholds share the same steps (`engine.py:2575-2582`) and would need the same decision. Tests: none cover the term; `tests/golden/rule_city.json` and `tests/core/test_worldstate.py` move (40 turns, seeds 1700 and 42); the scorecard (`tools/econ_scorecard.py`) must be rerun. Invariant touched: capacity, which is the population ceiling, so every figure of every economy entry moves. Cost: a rebalance of all growth, new journal entry and a golden update. Not small.
  3. Give the ratchet a margin (stay in investment until the ratio is under, say, 1.3; enter at 1.5), in `governor.py:543-550` with a field kept on the Governor and saved. Cost: a saved field (`run_record`, saves), golden moves. It removes the flip-flop for the turns near the line, and the chest ratio would still be the growth switch.
  4. Drop the negative branch of the term (`SLUM_DECAY_GOOD` to 0) so that building is the only source of places: the most direct and the largest change.

## Acknowledged
None met (no item in `crew/ACKNOWLEDGED.md` bears on this).

## Checked and sound
- Customs by good: bread only, seed 1700 and 123 before 1,783 and 2,112 PoE, after 192 and 1,207; 1586 seed 1700 2,291 against 298 (plus 3 PoE of clothing, unchanged). Writer `market.py:1104-1110`, collected at `engine.py:2657-2673`. The 20% rate is the Portobelo provision lots of 12 loaves at 25.87 (`config.py:1496`; lots posted 72 before, 45 after, seed 1700).
- The Governor's built housing is almost the same in the default runs (+7,500 and +6,300, +5,900 and +6,000): QA's reading holds for seed 123, and for seed 1700 the housing difference is 1,200 of 2,820 places.
- No money appears from nowhere on the path: every treasury change above is booked to a named function (`ledger.household` for the sanitation and housing pay, `governor.py:685, 934`).

## Not checked
- The 1586 start beyond seeds 1, 2, 3, 4, 5, 1700 (six seeds, with the pop ceiling at 25,000 hiding the gap in five); the end figure there cannot show the gap, a measure at turn 100 would.
- Why E79 changes the chest in the first place (alcabala moves in different directions); I did not trace alcabala by good.
- The poor's contentment path (`strata_happiness`, slums debuff `engine.py:2540-2562`): not asked.
- Whether the QA gap on its own 24 seeds is larger than on mine: I did not rerun QA's seeds; on mine it is -381 (SE 370).

## Asks
- Daniel: should the town's growth keep the sanitation cliff (it grows only while the Crown holds at least 1.5 turns of spending), or should it grow by what is built? Options: keep and note (1), smooth (2), margin on the ratchet (3), build-only (4).

## Next
Next: Bruno - the 1% term at `engine.py:2634-2644` produces 60 to 65% of the gross capacity growth in the traced runs; the journal says the Governor "builds the same housing" and the economy entries say little about this term.
Next: Tomas - at the 1.5 ratchet line a 7 PoE-a-turn change in the chest moves a single seed's end population by up to 2,700 either way (seed 1700 after, with and without the top-up): the "smaller town" figure on a few seeds is a coin flip, so a decision on E79 should rest on the 24-seed mean and its error.

## State I left
- Scratch subfolder `_crew_scratch/walter/` and the unpacked parent in `logs/_before` (git-ignored) deleted at the end. Nothing a run wrote to `logs/` (decisions to nowhere; the brain was not built).
- Seen and left: untracked `.vscode/`.

## About my brief
The brief's figures for the slum term and sanitation were right. "The customs drop is the cause" could only be settled by two experiments (customs removed, chest topped up) over many seeds; the brief asked for two seeds, which cannot tell.
