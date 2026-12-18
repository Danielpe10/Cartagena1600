# Water (plan step 2, E43): probes

2026-12-17 · branch `water-aljibes`, with the cistern's rules in one place (E51): stone, spared by the 1586 start, untaxed, kept out of the bodegas · `python tools/water_probe.py` (defaults: scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123). Rule-only runs. Prices are the plaza's quote: dry = seasons 1-2, wet = 3-4. Carriers' share = the town's water bought from the water-carriers. Unmet = water asked and not bought, as a share of what was asked. Cistern houses: their cash at the end.

## 1586 start, 200 turns

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.14 | 0.81 | 2.0 (54) | 0.016 | 0.012 | 10 of 50 | Santo Domingo 167, los Portales 347 | 4 | 0.0 |
| 42 | 1.14 | 0.82 | 2.19 (84) | 0.016 | 0.011 | 14 of 50 | Santo Domingo 424, los Portales 243 | 1 | 0.0 |
| 7 | 1.19 | 0.89 | 2.2 (60) | 0.035 | 0.017 | 12 of 50 | Santo Domingo 596, los Portales 409 | 4 | 0.0 |
| 11 | 1.19 | 0.87 | 2.2 (24) | 0.023 | 0.014 | 11 of 50 | Santo Domingo 1408, los Portales 117 | 5 | 0.0 |
| 99 | 1.2 | 0.88 | 2.2 (108) | 0.039 | 0.018 | 13 of 50 | Santo Domingo 440, los Portales 173 | 3 | 0.0 |
| 123 | 1.19 | 0.88 | 2.2 (152) | 0.037 | 0.015 | 13 of 50 | Santo Domingo 272, los Portales 302 | 7 | 0.0 |
| **Mean** | 1.17 | 0.86 | | 0.028 | 0.014 | | | 4.00 | 0.0000 |

## 1600 start, 100 turns (`--start 1600 --turns 100`)

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.16 | 0.85 | 2.09 (54) | 0.024 | 0.015 | 7 of 25 | Santo Domingo 137, los Portales 162 | 0 | 0.0 |
| 42 | 1.18 | 0.85 | 1.93 (42) | 0.021 | 0.011 | 8 of 25 | Santo Domingo 495, los Portales 88 | 0 | 0.0 |
| 7 | 1.27 | 0.97 | 2.2 (28) | 0.044 | 0.018 | 11 of 25 | Santo Domingo 573, los Portales 119 | 0 | 0.0 |
| 11 | 1.19 | 0.87 | 2.05 (92) | 0.035 | 0.015 | 5 of 25 | Santo Domingo 465, los Portales 157 | 0 | 0.0 |
| 99 | 1.24 | 0.94 | 2.06 (92) | 0.046 | 0.018 | 11 of 25 | Santo Domingo 343, los Portales 117 | 0 | 0.0 |
| 123 | 1.13 | 0.8 | 1.92 (54) | 0.007 | 0.009 | 6 of 25 | Santo Domingo 285, los Portales 95 | 0 | 0.0 |
| **Mean** | 1.19 | 0.88 | | 0.030 | 0.014 | | | 0.00 | 0.0000 |

## Twelve more seeds, 1586 start, 200 turns

`python tools/econ_scorecard.py --seeds 1,2,3,4,5,6,8,9,10,12,13,14`, water on, and again with `--set WATER_ON=False` (identical to `main`):

| Measure | Water off | Water on |
|---|---|---|
| Houses failed at turn 100 | 0.50 | 0.42 |
| Houses failed at the end | 3.75 | 4.17 |
| Contentment, turn 50 on | 0.685 | 0.689 |
| Poor / middle / high | 0.708 / 0.553 / 0.706 | 0.708 / 0.549 / 0.728 |
| Spending ÷ asked | 0.384 | 0.373 |
| Hands ÷ room | 0.469 | 0.465 |
| Houses' share of the money | 0.807 | 0.796 |
| Unexplained money | 0.0 | 0.0 |

The same twelve seeds gave 4.75 houses failed with thatch cisterns, and 3.42 with stone cisterns that the 1586 start still razed (E50, before E51). With the cisterns spared, the 1586 start draws every other building as with water off. The rest of the run still differs (the cistern houses and the year's rain draw from the engine's own generator), and the difference, +0.50 paired by seed over 18 seeds with a standard error of 0.41, is within the seeds' spread (QA round 4, S3).
