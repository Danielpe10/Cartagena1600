# Censos (plan step 4, E41, E52): probes

2026-12-17 · branch `censos` (stacked on `water-aljibes`), commit `715d78a` · `python tools/censo_probe.py` (defaults: scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123). Rule-only runs. "Left with no building": a house that ran buildings at the start and has none at the end, not bankrupt (its only building was seized and sold). "Failed or left with none" adds the bankrupt houses. The scorecard's "houses failed" counts only the bankrupt, so it does not see the second.

## As built (`CENSO_PAY_RESERVE` 0, a year of interest unpaid, rule houses borrow only while their cash grows)

| Seed | Censos taken | Redeemed | Seized: unpaid / quiebra | Sold at remate | Held at the end | Interest paid | Fund / lent out at the end | Houses failed | Left with no building | Failed or left with none | Unexplained |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1700 | 11 | 2 | 5 / 0 | 5 | 0 | 2333.7 | 1830.0 / 1112.0 | 3 | Aserradero del Río, Calera de la Bahía, Horno de Ladrillo, Ingenio Balboa, Tejar de Turbaco | 8 | 0.0 |
| 42 | 8 | 1 | 4 / 0 | 4 | 0 | 1452.6 | 2263.0 / 737.0 | 0 | Calera de la Bahía, Horno de Ladrillo, Madereros del Río, Tejar de Turbaco | 4 | 0.0 |
| 7 | 11 | 1 | 6 / 0 | 6 | 0 | 1526.6 | 1864.0 / 1136.0 | 1 | Aserradero del Río, Calera de la Bahía, Horno de Ladrillo, Madereros del Río, Tabaquería Valverde, Tejar de Turbaco | 7 | 0.0 |
| 11 | 12 | 0 | 6 / 0 | 6 | 0 | 2551.8 | 727.0 / 2273.0 | 1 | Aserradero del Río, Chacra Narváez, Granja Alcántara, Horno de Ladrillo, Secadero Bermúdez, Tejar de Turbaco | 7 | 0.0 |
| 99 | 7 | 0 | 3 / 0 | 3 | 0 | 1592.1 | 1980.0 / 962.0 | 0 | Calera de la Bahía, Horno de Ladrillo, Tejar de Turbaco | 3 | 0.0 |
| 123 | 9 | 0 | 3 / 0 | 3 | 0 | 1665.2 | 1989.0 / 1011.0 | 5 | Cañaveral de Ríos, Tejar de Turbaco | 7 | 0.0 |
| **Mean** | 9.7 | 0.7 | 4.5 / 0.0 | 4.5 | 0.0 | 1854 | | 1.67 | 4.33 | 6.00 | 0.0000 |

## Censos off (`--set CENSOS_ON=False`), the same seeds

| Seed | Censos taken | Redeemed | Seized: unpaid / quiebra | Sold at remate | Held at the end | Interest paid | Fund / lent out at the end | Houses failed | Left with no building | Failed or left with none | Unexplained |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1700 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | None / None | 4 | - | 4 | 0.0 |
| 42 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | None / None | 1 | - | 1 | 0.0 |
| 7 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | None / None | 4 | - | 4 | 0.0 |
| 11 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | None / None | 5 | - | 5 | 0.0 |
| 99 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | None / None | 3 | - | 3 | 0.0 |
| 123 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | None / None | 7 | - | 7 | 0.0 |
| **Mean** | 0.0 | 0.0 | 0.0 / 0.0 | 0.0 | 0.0 | 0 | | 4.00 | 0.00 | 4.00 | 0.0000 |

**Paired by seed**, failed or left with none, on minus off: +4, +3, +3, +2, 0, 0; mean **+2.00**, standard error 0.68. Outside the seeds' spread: censos end about two more houses a seed by turn 200. Most are the construction trade (calera, ladrillar, tejar, aserradero, corte de madera), which mostly fail without censos too; with censos their buildings pass to solvent houses and keep working.

## The rule houses' borrowing and the seizure: what was tried (six seeds, 1586 start, 200 turns; the variants before the last row were measured on the working tree before the commit, when the remates closed before the market)

| Variant | Censos taken | Seized | Failed | Left with no building | Failed or left with none |
|---|---|---|---|---|---|
| Censos off | 0 | 0 | 4.00 | 0.00 | 4.00 |
| First cut: a rule house borrows under 100 in hand; a reserve of 20 before interest; a year | 15.2 | 8.3 | 2.00 | 7.33 | 9.33 |
| + only while its cash grew over 8 turns by the censo's interest | 9.5 | 6.0 | 1.67 | 5.83 | 7.50 |
| + no reserve before interest (as built, with the remates closed before the market) | 9.7 | 4.5 | 1.67 | 4.50 | 6.17 |
| **As built**: the same, the convent's turn in the credit step (commit `715d78a`) | 9.7 | 4.5 | 1.67 | 4.33 | 6.00 |
| + a reserve of 20, two years before seizure | 8.5 | 4.5 | 1.67 | 4.33 | 6.00 |
| + no reserve and two years | 9.5 | 4.7 | 1.67 | 4.50 | 6.17 |

In the first cut every seizure was for interest unpaid, none for a quiebra: the houses that borrowed were those short of cash, and they hovered under the 20 pesos the convent left them, so they paid nothing and lost the building a year later.

## 1600 start, 100 turns (`--start 1600 --turns 100`)

| Seed | Censos taken | Redeemed | Seized: unpaid / quiebra | Sold at remate | Held at the end | Interest paid | Fund / lent out at the end | Houses failed | Left with no building | Failed or left with none | Unexplained |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1700 | 2 | 0 | 0 / 0 | 0 | 0 | 201.5 | 2650.0 / 350.0 | 0 | - | 0 | 0.0 |
| 42 | 1 | 0 | 0 / 0 | 0 | 0 | 87.4 | 2825.0 / 175.0 | 0 | - | 0 | 0.0 |
| 7 | 3 | 0 | 0 / 0 | 0 | 0 | 140.6 | 2457.0 / 543.0 | 0 | - | 0 | 0.0 |
| 11 | 2 | 0 | 0 / 0 | 0 | 0 | 62.4 | 2650.0 / 350.0 | 0 | - | 0 | 0.0 |
| 99 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | 3000.0 / 0 | 0 | - | 0 | 0.0 |
| 123 | 0 | 0 | 0 / 0 | 0 | 0 | 0.0 | 3000.0 / 0 | 0 | - | 0 | 0.0 |
| **Mean** | 1.3 | 0.0 | 0.0 / 0.0 | 0.0 | 0.0 | 82 | | 0.00 | 0.00 | 0.00 | 0.0000 |
