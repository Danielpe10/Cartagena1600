# c16-tracer — how much steady demand the building-material houses have, and what would carry more — 2026-12-21
**Status:** AMBER — the path reproduces hop by hop. The demand is real but it is a wave and then a plateau, and the plateau ends when the town stops growing (turn ~165-170); after that the four makers live on about one unit a turn. Nothing on the path is a defect; one real gap is that housing is never replaced.
**Level:** 3 by the files read (sim/, systems/, buildings/); nothing changed. **Round:** 1 on this topic. **Took:** about 75 min.
**Looked at:** commit ae2f619 on `estates-demand`. The working tree was NOT clean (the caller was editing `farm.py`, `bodega.py`, `casa.py`, `engine.py`, `config.py`, `cerebro_cartagena.py`). Every figure below is from a `git archive HEAD` copy run in my scratch folder, so it does not carry those edits; a first run in the live tree gave the same figures for seed 1700.

## Bottom line
Today's demand for tile, brick, cut timber and lime is: the repair wave after the fire (turns 1-20: 7-8 units a turn of timber, brick and tile), then **the Governor's housing, the one steady buyer** (brick about 4.8 a turn, timber 4.0, tile 2.8, lime almost none, turns 51-150), the wall (lime 4 and stone 9 a turn while it lasts, turns ~20-150, **no** brick, tile or timber), and wear repairs (about 1 unit a turn of each, all run). Housing stops at turn ~165-170 because population reaches its cap of 25,000 and capacity (26,943) then sits below the build trigger (pop/capacity 0.93 < 0.95); the wall is finished (24 of 24) by turn ~150. From turn 171 the whole city buys about 1.0 timber, 0.3 brick, 0.8 tile, 0.5 lime a turn, and on a 300-turn run all four makers go bankrupt (seed 1700: Tejar 222, Calera 273, Horno 277, Aserradero 284).
A maker with two hands breaks even at about 2.0 (timber), 1.7 (brick), 1.4 (lime) and 3.0 (tile; more than two hands can make) units a turn before tools; a four-hand crew at 3.2 / 2.7 / 2.3 / 4.8. The cheapest carrier is **housing that wears out** (the Governor's existing fund -> depot -> draw loop, one new rule of about 0.5% of capacity a turn), which restores timber and brick; lime and tile need a second mechanism (a wall that keeps going and takes brick/tile/timber too, or the Crown using up its depot stock).

## What I ran
Free rule runs, `golden.clean_room()`, `config.START_1586_THIRDS = True`, `SimEngine(seed, scenario="cartagena_1600")`, rains pinned with `water_probe.pin_rain_of(seed)`, seeds 1700 and 42 for 200 turns and seed 1700 for 300, the interpreter the caller named, scratch `logs/walter/` (deleted). The probe wraps, without changing them, `Town.depot_receive` (depot buys), `Town.draw_for_crown` (housing draws), `WorksBook.advance` (units drawn into each work, by kind: repair, rebuild, new, wall) and `WorksBook.open`, `obras.wear`, and reads `turn_log["trades"]` for market buyers and sellers. 39-48 houses, 7 of them the building-material chain (4 makers, 3 raw houses). The runs match each other turn for turn between the live tree and the archive for seed 1700.

## 1. Every buyer, units a turn (seed 1700; seed 42 in brackets where it differs by more than a quarter)
Blocks: wave = turns 1-20; steady = 51-150; late = 171-300 (seed 1700, after the cap); "late" for seed 42 is 151-200.

| Good | Wave 1-20 | Steady 51-150: housing (depot) | Steady: repairs (market) | Steady: wall | Late 171-300 |
|---|---|---|---|---|---|
| cut_timber | 8.7 (rebuild 6.1 + repair 2.5) | 3.2 (2.6) | 0.8 (1.1) | 0 | **1.1** (repairs only) |
| fired_brick | 7.1 (5.8 + 1.4) | 4.6 (3.9) | 0.15 (0.17) | 0 | **0.3** |
| teja | 8.5 (6.4 + 2.1) | 2.2 (1.9) | 0.6 (0.8) | 0 | **0.8** |
| cal | 3.2 (2.0 + 1.2) | 0.3 (0.0) | 0.2 (0.3) | 3.5 (4.0) | **0.5** |
| piedra (raw of cal) | 22 | 0.2 | 0.7 | 6.9 (7.0) | 1.0-2.0 |
| timber_log / clay | 9.3 / 17 | | | | 1.1 / 1.5 |

For each buyer: what decides it, who pays.
- **Works, repair and rebuild (obras.py).** `WorksBook.advance` obras.py:306-314 draws what the house bought into the work. Rebuilds exist only in the wave: the 1586 start razes a third of every house's buildings (`start_1586`, obras.py:467); 12 rebuilds in the first 20 turns, none after turn ~50 (opened-works count: rebuild 12 / 0 / 0 / 0). Repairs follow `wear` obras.py:405-430: each sound, non-player building draws once a turn, 2% thatch, 1.25% timber, 0.4% stone (config.py:1250); city-wide 0.3-0.45 buildings a turn (seed 1700 per 50 turns: 21, 15, 19), a repair takes 25% of the new-building bill (`REPAIR_SHARE`, config.py:1214). Houses buy on the market (the `TOWN` backstop sells 2 a turn of each at base, mostly in the wave: seed 1700, 70 / 51 / 32 / 63 of timber_log / cut_timber / brick / teja over 200 turns, paid to the `CAMPO` outside account, market.py:750), the labour goes to the construction stratum (obras.py:324). **No new building is ever opened in these runs**: `RULE_FOUND_ON` is False (config.py:680), so the wave of "new" works is zero. The player's catalogue uses the same `obras.plan` (player.py:129) and the same market; player buildings never wear (obras.py:420); no player in a rule run, so zero here (read).
- **The royal depot** (engine.py:1998-2036, step 0b): buys from houses at market price, up to `depot_cap` = max(regen x 6 x 3, one tier's draw) = 36 of timber/brick/tile, 36-40 of lime (town.py:732-740; seen: the depot stands at 28-42 of each from turn ~50), from 5% of the treasury a turn (`TOWN_DEPOT_TREASURY_SHARE`, config.py:284). Paid treasury -> house, inside the city (no outside account). Once full it buys only what the Governor draws down, so the depot is a pipe for housing, not a buyer of its own.
- **Housing (governor.py:873-952).** Every turn `housing_spend` (<= `GOV_HOUSING_MAX` 20 x a chest-scaled multiplier) goes into the fund (cap 2,100); when pop/capacity >= 0.95 (`GOV_HOUSING_BUILD_THRESHOLD`) the Governor builds a tier if the fund holds its cost (200 / 400 / 700) and the depot holds its materials (config.py:979-1015). It draws them from the depot (`draw_for_crown`, governor.py:921: no second payment, the depot already paid) and pays the build cost to the public-works stratum (`ledger.household`, governor.py:930). Seen: seed 1700 built 46 structures, +17,443 slots, 0.30 a turn in turns 51-100, 0.42 in 101-150, 0.45 in 151-170, **0 from 171**; per structure on average 9.5 timber, 14.8 brick, 6.9 tile, 1.3 lime. Lime is almost absent from housing (only Mesones and Casas Grandes take it).
- **The wall (muralla.py).** 24 stretches (`MURALLA_STRETCHES`, config.py:1258), each 30 piedra + 15 cal + 150 labour in 4 turns, two at once, cried by auction when the treasury holds the price + 300 (config.py:1259-1265; muralla.py:216-236). Built 17 by turn 100, 24 by turn ~150, then **it ends**: `built 24 / total 24, in_progress 0` at turn 200 and at 300. Totals over the run: piedra 720 and lime 360 by houses' contracts (seed 42: 4 of 24 by the Crown itself, `_crown_buys` muralla.py:341-380). Treasury pays the winner in instalments (muralla.py:261-273, inside the city). It uses no timber, brick or tile (config.py:1259) and a built stretch never wears (the `Lienzo` object, muralla.py:63-73, is not in `wear`'s loop over houses).
- **Households, exports, imports, the player's catalogue, merchants:** no buyer. No household demand table names these goods (trades show buyer `TOWN` for none of them); no `IMPORT` seller; the player pays the same bill (read).

## 2. Population and housing
- **Growth.** `_city_growth_check` engine.py:3036-3050: happiness > 0.65 and `housing_capacity > population`, a per-turn rate by city tier (0.04 to 0.008, config.py:1812) and the absolute cap `GROWTH_POP_CAP` 25,000 (config.py:1810). Seen: seed 1700 pop 8,000 (turn 25) -> 9,420 (50) -> 16,014 (100) -> 22,004 (150) -> 25,000 (170); seed 42 the same shape, 25,000 by ~165. Capacity starts at 9,500 (config.py:1824), is lifted only by the Governor's structures, and **is never reduced**: nothing in town.py or governor.py lowers `housing_capacity` (read, grep).
- **What the 25,000 does to demand.** At pop 25,000 and capacity 26,943 (seed 1700; 26,377 seed 42) the ratio is 0.93 and 0.95, below/at the 0.95 trigger, so no structure is built and the fund fills to 2,100 and spills to the treasury (governor.py:864-871; treasury 4,082 at turn 200, 4,691 at 300).
- **Wear, thatch, tile, shops.** No notion of a dwelling wearing out, of thatch against tile for the town's houses, or of a shop (tienda) as a building: housing is one integer plus a list of `built_structures` (governor.py:346); `thatch | timber | stone` is a property of a house's *production* buildings only. Grep: no `tienda` in `c1600` outside a petition's name.

## 3. The walls
`muralla.py` is a finite line (24), built in about 130 turns, in stone and lime only, with no upkeep. History says the Antonelli works ran for decades (the line stood 1586-1796); the sim finishes them in ~33 years of calendar (one turn is one season, ruling E13) and then the lime demand is 0.5 a turn. The Cantera (piedra) is the winner of it: 2,157 gold at turn 100 on seed 1700.

## 4. Supply side (read from `Mill.produce` mill.py:305-340, `RECIPES` resources.py:403-432, config, seen prices)
One batch needs 2 hands and one recipe lot of the raw; output = int(1 x `NPC_PRODUCTIVITY_MULT` 2.0 x tools bonus 1.0-2.0). So **2 hands make 2 units a turn (4 with 3+ tools); 4 hands 4 (8); 8 hands 8 (16).** Wage 1.5 a hand (config.py:721), mill overhead 2.0 (config.py:1405). Inputs per unit made: timber 2 logs x 1.5 / 2 = 1.5; brick 3 clay x 0.83 / 2 = 1.25; lime 2 piedra x 2.0 / 2 = 2.0; tile 2 clay / 2 x 0.83 = 0.83. Seen prices in the steady years: timber 3.9-5.1 (base 6), brick 3.7-4.7 (6), lime 5.0-6.4 (8), tile 2.1-3.2 (5). Margin per unit: 2.5, 2.95, 3.5, 1.7.

| Crew | Fixed a turn | Makes | Break-even demand (units a turn, before tools and storage) |
|---|---|---|---|
| 2 hands | 5.0 | 2 | timber 2.0, brick 1.7, lime 1.4, **tile 3.0** (cannot: 2 made) |
| 4 hands | 8.0 | 4 | timber 3.2, brick 2.7, lime 2.3, **tile 4.8** (cannot: 4 made) |
| 8 hands | 14.0 | 8 | timber 5.6, brick 4.7, lime 4.0, tile 8.4 (cannot) |

Tile at 2.5 loses at any crew; its break-even price for a crew of two is 3.3. Tools (the earlier tracer note: 984-1,678 over 200 turns per house, bought near 64 against a base 40) add to every row; they are not in the table. Compare: steady-phase demand is timber 4.0, brick 4.8, tile 2.8, lime 3.9 (wall), so timber, brick and lime sit at or above the four-hand break-even for as long as housing and the wall run; tile never does. The raw houses are small: logs 1.8-2.2 a turn, clay 4-7, piedra 9-13 while the wall runs, then 1-2.

## 5. Sizing and options
**Target.** A modest crew of four, 25% above break-even for tools and storage: about **4 timber, 3.5 brick, 3 lime and 5-6 tile a turn, all year, from turn 150 on** (tile only if its price also climbs to about 3.3; otherwise more). Gap against the late plateau: timber +3, brick +3.2, lime +2.5, tile +4.5-5, worth about 45 PoE a turn at today's prices (10 + 13 + 12 + 10).

**Option A — dwellings wear out; the Governor replaces them (least code).** A new rule in the Governor's turn or `Town.regenerate` (town.py:725): `housing_capacity` falls by about 0.5% of itself a turn (about 135 slots a turn at 26,943; a structure's life of 100-200 turns, i.e. 25-50 years at E13). Pop/capacity then crosses 0.95 about every 10 turns and the existing loop builds: needed rate for 3.5 brick or 3 timber a turn is 0.25-0.35 structures a turn, which is **what the loop already built in turns 51-170 (0.30-0.45 a turn, paid for at ~170 PoE a turn from a treasury of 1,600-2,700)**. It carries timber and brick fully and tile to about 2 a turn (6.9 per structure), lime hardly (1.3 per structure: 0.4 a turn). Constraint: population must stay below capacity or growth stops (engine.py:3041); at the cap the trigger window is capacity 25,000-26,316, about 10 turns of decay. Files: `c1600/systems/governor.py` or `town.py`, `c1600/sim/config.py` (one constant), `worldstate` (capacity is already saved), tests `tests/core/test_construction.py`, `test_governor_chest.py`, `tests/golden/rule_city.json` (moves on purpose). Invariant touched: money flows unchanged (depot buy and `housing works` are already inside the city); the golden run, and the growth gate. A tier mix that includes more Mesones raises lime (6 a structure); the Governor picks the tier by the least-happy stratum (governor.py:884-887), so it is not set by this rule.

**Option B — the wall goes on and takes the other goods.** In config only: raise `MURALLA_STRETCHES` (24 -> about 150, one stretch every ~6 turns for lime 2.5 a turn at 15 a stretch) and add brick, tile and timber to `MURALLA_STRETCH_MATERIALS` (config.py:1259; `stretch_plan` muralla.py:96 reads it; the Crown's buy and the bids read the same dict, read not run). Lime 2.5 and piedra 5 a turn from the wall alone; with 10 brick + 8 tile + 6 timber a stretch it adds about 1.7 brick, 1.3 tile, 1.0 timber a turn. Cost: a stretch's ceiling is about 430 PoE (materials 180 + labour 150, x1.3), one every 6 turns is ~70 PoE a turn from the treasury, which on the late plateau grows only ~6-50 a turn (treasury 4,082 -> 4,691 over 100 turns), so the pace is not affordable without the housing share moving; **CANNOT TELL** the Governor's budget after the change without a run. History supports it (the line stood two centuries). Files: `config.py`, tests `tests/core/test_contracts.py` (wall), `tests/golden`. Weak side: it feeds lime, a little of the rest.

**Option C — the Crown uses up its depot stock.** The depot already holds 28-42 of each good; a royal upkeep draw (forts, cathedral, the Governor's houses) of ~8% of the stock a turn is about 3 units of each good a turn, which the depot buys back from the makers (5% of the treasury a turn is the only limit: ~100-200 a turn, against a refill of about 48 PoE a turn at today's prices). It is one line in `Town.regenerate` or step 0b (engine.py:2036) and one constant, and it carries all four goods, lime and tile too. The price: a standing drain of ~48 PoE a turn from the treasury that nothing in the game then shows as a work (a flow with no name: it would need a name in `ledger.household` or a decay sink, since the goods vanish but the money paid stays in the city). Invariant touched: named flows. Tests: `test_construction.py`, `test_governor_chest.py`.

**Not recommended: raising wear** (`WEAR_ODDS_PER_TURN`). Doubling it adds ~0.4 repairs a turn, about +1 timber and +0.5 of the rest, but each repair of a stone mill costs a house ~250 PoE of its own purse: it taxes the producers that already fail (E64-E67).
Best fit for the ruling ("houses, shops and wall, the whole thing"): **A for timber, brick, tile; B for lime and stone**, with C only if lime and tile are still short. Shops do not exist as buildings; a "shop" would have to be a new kind in `BUILD_MATERIALS` and a stock in the town, a larger change than A-C.

## Findings
1. **AMBER, run.** All steady demand for the four goods ends when population reaches 25,000 and the wall is done (turn ~170); the makers fail from ~220 on a 300-turn run. Housing capacity is never reduced (grep town.py/governor.py), so nothing replaces dwellings.
2. **AMBER, run.** Tile's price in the steady years (2.1-3.2, base 5.0) is below the break-even of a crew of two (3.3); demand alone does not make the Tejar solvent.
3. **Info, read.** `RULE_FOUND_ON` is False, so no new building is ever opened in a rule run; "new" works carry no demand today.
4. **Info, run.** The countryside's `TOWN` backstop sells 2 a turn of each good at base price, mostly in the wave (it paid the `CAMPO` account 70 / 51 / 32 / 63 units over 200 turns on seed 1700), a small leak of the wave's demand.

## Acknowledged
Not checked against `crew/ACKNOWLEDGED.md` in detail; the material houses' thin demand is the open question of ruling E67.

## Checked and sound
The buyer list is complete for a rule run: every unit of the four goods drawn on the market, by the depot, by housing or by a work is counted (ledger and trades read). The two seeds and the live tree and the archive agree. Money: every flow named above is inside the city except the `CAMPO` backstop.

## Not checked
Seeds other than 1700 and 42 (the later runs on other seeds may differ in when the cap is reached). The player's own building demand (no player in a rule run). The option runs themselves (A-C are sized from the figures above, not run). The treasury's room for B and C. The default scenario of 56 houses.

## Asks
- Should houses wear out (A) with a life of about 150 turns, or should only some tiers (thatch Casas Comunes)? Options: all, poor tier only, none.
- Should the wall run for the whole game (B), as the Antonelli works did, or end?

## Next
Next: Bruno - the Governor's housing fund inflow and the treasury at turns 170-300 against option A's ~170 PoE a turn and B's ~70.
Next: Tomas - a 300-turn rule run in which the four makers fail with the town at its cap (seed 1700).

## State I left
Scratch `logs/walter/` (probe, outputs, a `git archive HEAD` copy) deleted at the end. No tracked file changed. Files of others seen and left: the caller's edits in six tracked files (listed above). A run of mine wrote nothing to `logs/` other than the scratch folder.

## About my brief
The brief's `water_probe.pin_rain_of` helper is imported by `failure_probe`; I imported it from `tools/water_probe.py` directly. The scratch folder named in the caller's message (`logs/walter/`) differs from the guide's `_crew_scratch/<name>/`.
