# Water (plan step 2, E43): probes

2026-12-17 · branch `water-aljibes`, after QA's F1 (a cistern's water stays out of the bodegas) · `python tools/water_probe.py` (defaults: scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123). Rule-only runs. Prices are the plaza's quote: dry = seasons 1-2, wet = 3-4. Carriers' share = the town's water bought from the water-carriers. Unmet = water asked and not bought, as a share of what was asked. Cistern houses: their cash at the end.

## 1586 start, 200 turns

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.16 | 0.87 | 2.2 (80) | 0.026 | 0.016 | 13 of 50 | Santo Domingo 298, los Portales 244 | 9 | 0.0 |
| 42 | 1.16 | 0.86 | 2.2 (32) | 0.017 | 0.013 | 20 of 50 | Santo Domingo 580, los Portales 80 | 3 | 0.0 |
| 7 | 1.19 | 0.89 | 2.2 (68) | 0.026 | 0.014 | 14 of 50 | Santo Domingo 707, los Portales 112 | 4 | 0.0 |
| 11 | 1.22 | 0.93 | 2.19 (152) | 0.055 | 0.023 | 11 of 50 | Santo Domingo 603, los Portales 76 | 5 | 0.0 |
| 99 | 1.27 | 0.98 | 2.19 (128) | 0.062 | 0.022 | 12 of 50 | Santo Domingo 1143, los Portales 136 | 0 | 0.0 |
| 123 | 1.29 | 1.02 | 2.2 (200) | 0.071 | 0.028 | 19 of 50 | Santo Domingo 149, los Portales 441 | 5 | 0.0 |
| **Mean** | 1.21 | 0.93 | | 0.043 | 0.019 | | | 4.33 | 0.0000 |

## 1600 start, 100 turns (`--start 1600 --turns 100`)

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.16 | 0.84 | 2.09 (54) | 0.018 | 0.013 | 7 of 25 | Santo Domingo 270, los Portales 138 | 0 | 0.0 |
| 42 | 1.22 | 0.96 | 2.2 (84) | 0.068 | 0.026 | 10 of 25 | Santo Domingo 406, los Portales 138 | 0 | 0.0 |
| 7 | 1.29 | 1.0 | 2.2 (28) | 0.058 | 0.025 | 11 of 25 | Santo Domingo 341, los Portales 162 | 0 | 0.0 |
| 11 | 1.13 | 0.79 | 1.7 (2) | 0.006 | 0.009 | 2 of 25 | Santo Domingo 420, los Portales 111 | 0 | 0.0 |
| 99 | 1.26 | 0.96 | 2.06 (92) | 0.054 | 0.018 | 10 of 25 | Santo Domingo 381, los Portales 70 | 0 | 0.0 |
| 123 | 1.14 | 0.8 | 1.94 (54) | 0.008 | 0.009 | 4 of 25 | Santo Domingo 273, los Portales 102 | 0 | 0.0 |
| **Mean** | 1.20 | 0.89 | | 0.035 | 0.017 | | | 0.00 | 0.0000 |

## Twelve more seeds, 1586 start, 200 turns

`python tools/econ_scorecard.py --seeds 1,2,3,4,5,6,8,9,10,12,13,14`, water on, and again with `--set WATER_ON=False` (identical to `main`):

| Measure | Water off | Water on |
|---|---|---|
| Houses failed at turn 100 | 0.50 | 0.67 |
| Houses failed at the end | 3.75 | 4.75 |
| Contentment, turn 50 on | 0.685 | 0.691 |
| Poor / middle / high | 0.708 / 0.553 / 0.706 | 0.707 / 0.566 / 0.722 |
| Spending ÷ asked | 0.384 | 0.375 |
| Hands ÷ room | 0.469 | 0.447 |
| Houses' share of the money | 0.807 | 0.789 |
| Unexplained money | 0.0 | 0.0 |

## The governor's austerity turns, 48 turns (`test_governor_chest`'s run)

Water on, by seed (austerity turns, treasury at the end): 1700 27 1523; 42 28 1717; 7 19 1879; 11 18 2047; 99 23 1769; 123 23 1729; 1 19 1556; 2 22 1567; 3 19 1745; 4 17 1662. Seed 1700 in the test's own run: 19 with water off, 27 with it on.
