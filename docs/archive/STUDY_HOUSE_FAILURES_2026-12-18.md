# Why houses fail — a study (2026-12-18)

**Status:** study, 2026-12-18, branch `house-failures`. Nothing in the game is changed: one switch is built, off (`config.OWNER_DRAW_CARRIES_LOSSES`, §3). Rulings asked for in §8. · **Read with:** `ECONOMY_JOURNAL.md` (its entry of the same day), the tracers' notes `docs/archive/reviews/2026-12/2026-12-18_c16-tracer_material-houses.md` and `docs/archive/reviews/2026-12/2026-12-18_c16-tracer_gold-mine.md`.

## 1. The question

`CLAUDE.md` said "houses still fail, and why is not yet known". Each of the last three economy changes added failures that were left untraced: water in the abasto about one more house by turn 200 (E62), the ships' water about 0.7 (E63), and seed 123's slower growth. Daniel chose this study as the next work (2026-12-18).

## 2. How it was measured

- **`tools/failure_probe.py`** (new). Every change to a house's gold is put down to the function that made it (file:function), as `tools/econ_ledger.py` does for the city's money; money in and money out are kept apart. For each failure it keeps the turn, the house's buildings as it began, and its money by function over the 20 turns before it failed and over its life; for every house, its money over the run.
- **Runs:** the rule city, scenario `cartagena_1600`, 1586 start (as the scorecard), 200 turns, 18 seeds (1700, 42, 7, 11, 99, 123, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610), and six of them to 300 turns.
- **The same rains** (`--pin-rain`): the year's rain is drawn from (seed, turn), so runs that differ by a switch get the same rains (QA 2026-12-18, F7). The turns of a failure therefore differ from a run without it (the gold mine on seed 1700 fails at turn 103 here, at 77 in the tracer's run).
- **Two tracers** (c16-tracer) followed the building-material houses and the gold mine line by line; their notes are in `reviews/`.

## 3. The answer in one paragraph

Houses do not fail at random. Whole kinds of house lose money in every seed, and a failure by turn 200 is the copy that started with the least or had the worst luck. Three causes do it. **(a) The owner's draw takes 25% of every turn's gain and gives nothing back on a losing turn**, which drains any house whose income comes in lumps: the merchants, the tobacco and spirits mills, the gold mine. **(b) The building-material houses** (tile, brick, lime, sawmill) have too little steady demand for a standing crew: they pay wages through the turns they make nothing, and a tools bill as large as all their inputs. **(c) The gold mine and the export plantations pay to hold stock nobody buys**: the mine's gold dust has one buyer, the mint, and the plantations' crops sit in the bodegas. Because the building-material houses end turn 200 just above the bankruptcy line, any change to a run tips one or two of them over it: that is the "extra failures" of the last three changes.

## 4. Who loses money, by kind of house

Median change in gold over 200 turns of the copies that did not fail, 18 seeds, the same rains. "Failed" counts the seeds in which the house was bankrupt at turn 200.

| House | Makes | Failed | Gold at start (median) | Change (median, survivors) |
|---|---|---|---|---|
| Vega de Torquemada | tobacco (farm) | 0 of 18 | 3,446 | −3,176 |
| Minas del Chocó | gold dust (farm) | 3 | 2,734 | −2,457 |
| Cacao del Orinoco | cacao (farm) | 0 | 2,871 | −2,448 |
| Cañaveral de Ríos | cane (farm) | 0 | 2,603 | −2,316 |
| Tejar de Turbaco | tile (mill) | 5 | 1,224 | −1,432 |
| Aserradero del Río | timber (mill) | 2 | 1,306 | −1,378 |
| Horno de Ladrillo | brick (mill) | 1 | 1,254 | −1,306 |
| Calera de la Bahía | lime (mill) | 3 | 1,215 | −1,270 |
| Secadero Bermúdez, Tabaquería Valverde, Trapiche Hernández | tobacco and spirits (mills) | 0 | 1,200 to 1,260 | −870 to −984 |
| El Contrabandista, La Casa Flamenca, La Compañía Sevillana, Casa de los Genoveses, El Armador Criollo | merchants | 3, 11, 6, 1, 4 | 1,366 to 2,019 | −183 to −980 |

Eight more small houses lose a little (1 to 447 over 200 turns: the timber cutters, a cacao mill, the smaller cistern, the cane mill, three small farms, the clay pit); the other 24 gain. The staple chains gain most: the fishery, the mint, the cloth houses, the bakery, the grain mill and the meat and fish workshops each gain 6,000 to 24,000 over 200 turns.

- **All 40 failures in the 18 runs** are of these kinds: 25 merchants, 11 building-material houses, 3 gold mines, and once the cacao mill Tahona Espinoza (seed 34: it took a censo of 350, paid 750 on it, and the convent took its mill).
- **A censo often comes before the end.** All five Tejars that failed had taken a censo of 175 and had their mill seized, and four of the mills were sold (E53): a failing house borrows from the convent and loses its building first.
- **The building-material houses sit on the line.** Of the 61 copies alive at turn 200, 50 have less than nothing (median −41; bankrupt is under −150). Their failures fall between turns 136 and 197. A change that moves any house's sales by a few pesos moves one or two of them over the line or back: with the ships' water the count went from 3 to 5 for the Tejar, 1 to 2 for the Aserradero.
- **By turn 300** (six seeds) failures are 5.0 a seed: the Calera fails in 6 of 6 seeds, the Aserradero in 5, the Horno in 4 and the Tejar in 2 (with losses carried forward: 6, 5, 6 and 4), and the plantations sink to about nothing (median gold 8 to −22) and stay there, kept up by loans.

## 5. Cause (a): the owner's draw, on gains only

`engine._owner_draws` (until this branch, inline in `run_turn`): each turn a house's gold rose, its owner household (high stratum) takes `AGENT_PROFIT_HIGH_FRAC` (25%) of the rise. A turn in which it fell gives nothing back. A house that earns 100 one turn and loses 100 the next has broken even, and has paid its owner 25.

**What it does** (six seeds, 200 turns, the same rains; the medians are over all copies, the failed ones included, so they differ from §4's, which are over survivors). Each column is `python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 200 --start 1586 --scenario cartagena_1600 --pin-rain`, with nothing set, with `--set AGENT_PROFIT_HIGH_FRAC=0.0`, and with `--set OWNER_DRAW_CARRIES_LOSSES=True`. "No draw at all" is not quite none: the houses with only a cistern still draw 85% (`agua.profit_draw_frac`).

| | Draw as now | No draw at all | Losses carried forward |
|---|---|---|---|
| Failures a seed | 1.83 | 0.67 | 0.17 |
| La Casa Flamenca, median change | −1,384 | −954 | −26 |
| La Compañía Sevillana | −1,138 | −155 | −331 |
| Casa de los Genoveses | −1,019 | +1,109 | +1,002 |
| Secadero Bermúdez (tobacco mill) | −993 | +1,423 | +755 |
| Trapiche Hernández (spirits mill) | −882 | +1,509 | +1,225 |
| Minas del Chocó | −2,073 | +5,370 | −2,164 |
| Tejar de Turbaco | −1,482 | −1,488 | −1,503 |
| Vega de Torquemada (tobacco farm) | −2,380 | −2,057 | −2,449 |

- **Losses carried forward** is the switch built on this branch (`config.OWNER_DRAW_CARRIES_LOSSES`, off): a losing turn is carried, and the owner draws only on gains past it, as a tax that carries losses forward. It helps exactly the houses whose income comes in lumps, and leaves the building-material houses and the plantations where they were: their losses are real.
- **The gold mine** turns strongly positive with no draw at all, but not with losses carried forward; the tracer found its draw small on seed 1700 (1,535 of 9,716 out). The difference with no draw is probably the mint, its one buyer: undrawn, the mint has more money to buy dust. Not traced.
- **The scorecard with losses carried forward** (`scriptoutputs/eval_econ_owner-draw-carry.md`, against main's `eval_econ_aguada.md`, six seeds):

  | Measure | Draw as now | Losses carried forward |
  |---|---|---|
  | Houses failed at turn 100 / at the end | 0.50 / 1.17 | 0.00 / 0.00 |
  | Contentment, turn 50 on | 0.696 | 0.704 |
  | Poor / middle / high | 0.708 / 0.573 / 0.740 | 0.754 / 0.542 / 0.679 |
  | Households' spending ÷ asked | 0.380 | 0.355 |
  | Hands at work ÷ room | 0.454 | 0.498 |
  | Houses' share of the money | 0.786 | 0.806 |
  | Unexplained money | 0.0 | 0.0 |

  The owners draw less, so the high stratum spends and enjoys less; more houses keep their hands at work, and the poor gain.

- **Merchants also lose their ships.** Pirates take a merchant's ships (`engine.py`, the fleet's attack log), and in both runs followed (seeds 1700 and 42) Flamenca had none by turn 60, but went on trading as before: `max_shipments` is not lowered and charters go on. A merchant with no ship pays no ship's upkeep and still ships cargo. A gap in the model, not a cause of failure (it makes the merchant cheaper to run).
- **Why one Flamenca fails and another lives:** on seed 1700 its first 40 turns traded at a loss (bought 1,576, delivered 1,521) and its gold fell from 1,282 to 106; then it could not afford to buy, and its fixed costs and the draw on its few good turns did the rest. On seed 42 the same 40 turns made 439. Merchants live by spreads, which swing; the draw turns the swing into a drift.

## 6. Cause (b): the building-material houses

From the tracer (`docs/archive/reviews/2026-12/2026-12-18_c16-tracer_material-houses.md`; seeds 1700, 42, 7; Tejar de Turbaco on seed 1700 traced hop by hop):

- **Each is a Casa with one mill.** Its margin is positive at the usual price: on tile, a crew of two makes 6.8 a batch against 4.7 of clay and wages.
- **Demand is a wave and then a trickle.** After the 1586 fire the city's repairs take about 8.5 tiles a turn for 20 turns; from then on about 1 a turn in the market and 0.85 to the royal depot, which holds at most 36 units. That is worth about 6.5 pesos a turn; the smallest crew costs 5 (two hands at 1.5 and an overhead of 2). Break-even at best, before tools and storage.
- **The crew is sized for the wave.** A turn that sells out raises the crew's ceiling by 7; shedding is 3 hands every 4 turns. The Tejar had 18 hands at turn 30 with 81 tiles unsold. Over 200 turns 53 to 70% of the wage bill is paid in turns that make nothing (Tejar 677 of 1,046; Calera 1,066 of 1,702).
- **Tools cost as much as all other inputs.** Bought at about 64 against a base of 40, worn at 0.1 a batch for at most 2 more tiles: break-even at best. The bill over 200 turns is 984 to 1,678 a house. With no tools bought (`TOOLS_TARGET_STOCK=0`, one run) the four end 70 to 560 better, and still fall 900 to 1,300 each: tools are the second cause, not the first.
- **The Horno de Ladrillo lives off the depot:** 2,158 of its 2,731 pesos of sales.

## 7. Cause (c): stock nobody buys — the gold mine and the plantations

From the tracer (`docs/archive/reviews/2026-12/2026-12-18_c16-tracer_gold-mine.md`; seed 1700, without the pinned rain, the mine fails at turn 77):

- **The 1586 fire razes the mine and the mint**; the mine makes nothing until turn 37. It begins with 270 units of gold dust in store.
- **Gold dust has one buyer, the mint** (Casa de Moneda), which bids only while its own bars sell. The Crown buys bars and coin, never dust, and at most 2 bars a turn (500 a turn's budget at 175 a bar). Merchants bought dust on turn 1 only (1,942 pesos, which is the mine's early peak); why, not found.
- **So the dust sits, and pays.** Open-air storage is 0.40 a unit a turn on units held past 2 turns (value 80 × 0.005); a bodega charges 0.64. Holding 245 to 300 units cost 7,177 of the mine's 9,716 pesos out (74%). The owner's draw was 16%, wages 3%.
- **Seed 123 fails by another road:** the mint's own bars back up (44 to 100 bars, the Crown taking 2 a turn), it stops bidding for dust, and the mine bleeds on what it holds.
- **The mine's hands:** it hires 22 at turn 38 with 245 units unsold, then sheds one a turn. The tracer asks whether `farm.decide_hiring` should look at the unsold stock.
- **The export plantations** (tobacco, cacao, cane) were not traced line by line. Their money over 200 turns (six seeds, mean) shows the same shape: sales of 3,000 to 4,700 against wages of 2,000 to 4,400 and bodega fees of 1,800 to 2,700. Their crops wait in the bodegas for buyers.

## 8. For Daniel to rule

**Ruled 2026-12-21** (`DECISIONS.md` E64-E67; built on branch `house-fixes`, `ECONOMY_JOURNAL.md` 2026-12-21): 1 turned on as built; 2 left to the builder (demand is the cause; idle hands now go at once; demand open); 3 the Crown buys dust (the hiring question not ruled); 4 open; 5 fixed.


1. **The owner's draw.** Turn on losses carried forward (`OWNER_DRAW_CARRIES_LOSSES`)? It removes the drain on houses whose income comes in lumps; failures by turn 200 go from 1.17 to 0 on the scorecard. By turn 300 it does not end failures: 3.5 a seed instead of 5.0, all of them building-material houses (`eval_failures_300.md`). Should it be turned on, the form matters: as built, every fall in gold is carried as a loss (a loan or censo repaid, a building bought, the ransom paid) and the carry never decays (on seed 1700, 28 of 48 houses end turn 200 still carrying one); it could instead carry operating losses only, or decay. The cost: the high stratum is less content (0.740 to 0.679) and households spend a little less of what they ask (0.380 to 0.355). Other forms are possible: a draw on a rolling mean of profit, or a lower share.
2. **The building-material houses.** Is a standing crew the defect (they should lay off to nothing when nothing sells, and hire for a wave), or is demand too thin (the depot larger, or more works and housing buying tile and brick)? The tracer asks the same.
3. **Gold dust.** Should the Crown buy dust as well as bars, should its 2-bar cap rise, or should a second buyer (merchants, the fleet) take dust? And should `farm.decide_hiring` look at unsold stock?
4. **The plantations' stock in the bodegas**: a cause to trace next, or accepted as the cost of an export crop between fleets?
5. **Merchants without ships** go on shipping (§5): to fix, or leave?

## 9. What this study did not do

- No fix is turned on; the one switch is off, and the golden run is unchanged.
- The plantations, and why merchants bought gold dust on turn 1 only, were not traced line by line.
- Only the 1586 start and the scenario `cartagena_1600` were run.
- The tracers' turns differ from this study's because they ran without the pinned rain.
