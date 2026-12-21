# c16-tracer — why the export plantations lose money — 2026-12-21

**Status:** AMBER — the path reproduces hop by hop; along it the crop has too few buyers, the farm keeps making it, and the bodega charges for keeping it (and takes it all when the house cannot pay). Nothing is corrupted; money moves on named paths.
**Level:** 1 (asked: trace only; nothing under `c1600/` was changed). **Round:** 1 on this topic. **Took:** about 90 min.
**Looked at:** commit 1867b49 on `house-fixes`; working tree clean (scratch in git-ignored `logs/walter/`, deleted).

## Bottom line
The plantations make 2.5 times what anyone buys, and pay for the rest twice: wages to grow it and bodega fees to keep it. Seed 1700, 200 turns: Cañaveral de Ríos made 6,573 cane and sold 2,735 (42%); of what did not sell 2,267 rotted or was seized and 1,842 sat in the bodegas at the end. Buyers are the two mills of its own chain and, a little, merchants; the merchants' cargo slots are full in 85% of their turns (`merchant.py:738`). The farm's hiring never sees the stock in the bodega (`farm.py:195`), and stock put in a bodega almost never comes out (11% of cane deposited was withdrawn). Two small changes together (hiring that sees stored stock, and a bodega fee of 0.004 instead of 0.008) turn all nine plantation-seeds positive in a free trial (below); either one alone is not enough on every seed.

## The path (seed 1700, scenario `cartagena_1600`, 1586 start, pinned rain, 200 turns; the one the caller named for Python)
1. **Made.** `Farm.produce` `farm.py:255-307`: land x yield x workers/land x rain x `NPC_PRODUCTIVITY_MULT` 2.0 (`config.py:1591`). Cane 6,573, tobacco 3,720, cacao 1,331 units.
2. **Posted for sale.** `Farm.decide_pricing` / `post_sell_orders` `farm.py:313-395`: only what is on hand is offered (75% of it for a patient owner, `farm.py:387-391`). On hand is held at about 3 turns of yield by the deposit rule (below), so the offer is never what limits sales.
3. **Who buys.** (a) The chain's mills, in `market._fill_raw_agent_trades` `market.py:779-933`: a mill bids for `per_turn x MILL_DESIRED_INVENTORY_TURNS(4) - held` (`mill.py:132-146`), where `per_turn` follows its crew. Two spirits mills want about 19 cane a turn together; Cañaveral alone makes 33. (b) Merchants, Stage 2.5 `market.py:548-647` (trade log says seller `MERCADO`; the real seller is paid at `market.py:618`): cheapest ask first, no ask test, at last price. A merchant buys only while `len(cargo) < max_shipments` (`merchant.py:738`), at most 20 units a lot and 15 a turn (`config.py:867`). Cargo was full in 844 of 994 merchant-turns (seed 1700; 778 of 991 on seed 42). Merchants bought 676 cane, 622 tobacco and 206 cacao in 200 turns (3.4, 3.1, 1.0 a turn) against 1,120 clothing, 872 chocolate. (c) The town backstop buys cacao a little (`TOWN` rows). No fleet calendar exists for crops: merchants ship whenever a slot is free (`engine.py:2950` says "fleet-window timing comes later"); the treasure fleet brings people, not buyers of crops.
4. **What is not sold goes to a bodega.** `engine._process_bodega_deposits` `engine.py:2936-2972`, keep-threshold `engine.py:2984` = land x yield x `BODEGA_DEPOSIT_EXCESS_TURNS` (3, `config.py:1514`). Withdrawal only back up to that same threshold (`engine.py:2995-3011`), and on-hand stock is refilled by every harvest, so little comes out. Deposited / withdrawn: cane 4,061 / 435, tobacco 2,491 / 260, cacao 976 / 211 (seed 42: 4,550 / 176, 2,539 / 244, 1,243 / 44).
5. **The bodega charges.** `Bodega.collect_fees` `bodega.py:293-326`, called `engine.py:2738-2741`: every turn, `qty x BASE_PRICES x BODEGA_STORAGE_FEE_RATE` (0.008, `config.py:1428`), no free tier, taken from the tenant's gold and credited to the bodega's owner house (`_credit`, `base.py:189-197`). Per unit-turn that is 0.012 on cane, 0.0176 on tobacco, 0.024 on cacao: a unit held 100 turns pays 80% of its base price. The two owners (Bodega del Puerto, Almacen del Barrio) pass 8% of gold over 600 each turn to the treasury (60%) and housing fund (40%) (`engine.py:1390-1410`) and spend 120 per +50 capacity on construction pay (`bodega.py:367`, `base.py:184`). Open air costs more per unit (cane 0.010, tobacco 0.015, cacao 0.012, `resources.py:961-964`) but only past 2 turns (`houses/base.py:209-221`), so the bodega is not the dearer place; it is a place where stock nobody wants can live for ever.
6. **A house that cannot pay loses everything.** `bodega.py:311-322`: if gold < fee it pays what it has and `tenant_inventory[aid] = {}`; the goods go to nobody (not to the owner). Seen (run): Vega on seed 1700 turn 167 (1,014 + 456 units in the two bodegas), 185, 199; Cañaveral on seed 42 turn 153 (1,924 + 64), 186, 200; Cacao on seed 42 turn 171 (856 + 95), 190. That is why "stock at turn 200" can fall from 2,048 to 79: it was confiscated, not sold. It also explains the plantations hovering near 0 gold after turn 150: they are in default on fees.
7. **The wages go on.** `Farm.decide_hiring` `farm.py:172-249`: target is `land x WORKERS_PER_FIELD` (all fields) unless (i) no sale for 3 turns and on-hand > 2 weeks' yield (skeleton crew of 1), or (ii) on-hand > 2 weeks' yield for 2 turns (shed 1 a turn). It reads `self.inventory` only, never the bodega. On-hand sits at the 3-week deposit threshold, so (ii) does trigger, but any sale resets the nosale streak and any turn with on-hand at or under 2 weeks resets the overstock streak, and then the target is the full crew again and all are hired at once (`farm.py:231-238`). Seen: Vega on seed 1700 went 15 -> 1 -> 15 workers over turns 107-109 with 790 units in store; Cañaveral 22 -> 10 -> back. Mean crew: cane 13.7 of 22, tobacco 10.3 of 14-16, cacao 4.4 of 22. Wages: `Building.pay_upkeep` `base.py:203-212`, 1.5 a hand (`config.py:720`).

## Key figures (run; per house, 200 turns, gold in pesos)
| | Cañaveral 1700 | Vega 1700 | Cacao 1700 | Cañaveral 42 | Vega 42 | Cacao 42 |
|---|---|---|---|---|---|---|
| Made (units) | 6,573 | 3,720 | 1,331 | 7,647 | 4,559 | 1,801 |
| Sold (units) / share | 2,735 / 42% | 1,674 / 45% | 708 / 53% | 3,061 / 40% | 2,321 / 51% | 698 / 39% |
| of it, to mills / merchants | 2,222 / 513 | 1,284 / 389 | 526 / 182 | 2,598 / 463 | 2,081 / 239 | 468 / 230 |
| Sales received | 4,326 | 3,708 | 2,220 | 4,791 | 5,409 | 2,119 |
| Wages | 4,261 | 3,241 | 1,328 | 5,112 | 4,388 | 1,706 |
| Bodega fees | 2,257 | 1,783 | 1,611 | 1,816 | 2,574 | 1,658 |
| Stock at turn 50 / 100 / 150 / 200 | 327 / 1,135 / 1,220 / 1,842 | 250 / 753 / 1,334 / 49 | 134 / 528 / 471 / 684 | 527 / 1,343 / 2,048 / 79 | 375 / 835 / 1,219 / 1,892 | 362 / 627 / 793 / 85 |
| Lost to decay or seizure | 2,267 | 2,268 | 208 | 4,777 | 616 | 1,289 |
| Change in gold | -2,783 | -1,889 | -1,988 | -2,064 | -2,121 | -1,974 |

Stock grows to turn 100 on every row; after that it falls only by seizure (or flattens when a house runs out of gold). A sold unit earns 1.6 (cane) to 2.3 (tobacco) against 0.65 to 0.87 of wage to make it: the margin on units that sell is positive; the loss is the 55 to 60% that do not. City-wide (seed 1700): units in bodegas 1,925 / 5,025 / 9,621 / 12,122 at turns 50 / 100 / 150 / 200; fees 25 a turn in turns 1-50, 639 a turn in 151-200, 54,145 in all (seed 42: 14,499); capacity grown from 300 to 8,400 and 6,525. Every farm hoards the same way (cotton 2,500+, clay, livestock, salted fish); the plantations are not special, they are the ones whose price is lowest against their wage bill.

## Answers
1. **Where the crop goes:** 40-53% sold (80% of that to its two mills, 20% to merchants, who export it), the rest decays (cane about 1%/turn in a bodega, 2.5% on hand), is confiscated, or is still in the bodegas. Stock grows to turn 100 in all six runs. A stored unit has no queue: units are fungible and only 4-11% of deposits came back out, so most stored units wait until decay or confiscation.
2. **Fees:** above, step 5. The fee is below open-air rent but has no free tier and no relation to when anything sells. Against a fleet calendar it cannot be judged: there is none for crops. Against price it is 0.8% of base value a turn, so after about 125 turns a unit has cost more than it is worth.
3. **Why they hold:** not pricing (asks run 1.5-2.5 against market 1.2-2.2 and sales clear at the ask; merchants take any ask, `market.py:605-610`), not a fleet calendar, not the bodega's rules (it takes whatever is deposited until full, then grows): it is demand. Mills' appetite is their crew-sized `desired_purchase` (`mill.py:132-146`), and the merchants' pipe is full (`merchant.py:738`).
4. **Wages:** `decide_hiring` looks at on-hand stock and last turn's sales only; bodega stock is invisible to it, and the answer to the earlier tracer is yes, it does not see unsold stock in store (`farm.py:195`). It does see on-hand stock, and sheds one hand a turn when that is high; the full crew returns the turn after a sale.
5. **Levers** (free trial, 200 turns, 1586 start, pinned rain, change in plantation gold [Cañaveral, Vega, Cacao]; each plantation-seed pair is one row of numbers; run, not a ruling):

| Variant | Seed 1700 | Seed 42 | Seed 7 | Houses failed at the end (1700 / 42 / 7) |
|---|---|---|---|---|
| As built | -2783, -1889, -1988 | -2064, -2121, -1974 | -2980, -3495, -2351 | 0 / 0 / 0 |
| Fee 0.004 (config only, `BODEGA_STORAGE_FEE_RATE`) | -1014, +64, +1089 | -1584, -456, -736 | -1446, -1641, -933 | 0 / 0 / 0 |
| Fee 0 | +104, +1066, +1186 | +158, +1330, +1245 | -318, +1202, +670 | 1 / 0 / 2 |
| Hiring counts stored stock (scratch patch, not in the tree) | +995, +637, +42 | +865, +1277, -1305 | +675, +869, +1310 | 0 / 1 / 2 |
| Both | +1366, +838, +1134 | +1613, +1490, +637 | +661, +1410, +1003 | 0 / 0 / 0 |

   The smallest lever, in order: (a) `farm.py` `decide_hiring` adds the house's bodega stock of the crop to `inv_raw` (about three lines; `Casa` has the bodegas through the engine's list, so it needs a way to ask, which is a layering question); (b) the fee rate; (c) buying less land and planting less: `decide_planting`'s overstock guard (`farm.py:136`) did fire on 7-51% of turns, and fields still rose 14 -> 16 and 16 -> 22 tobacco, 18 -> 22 cane. A new buyer (the Crown buys raws, merchants' slots) would lift sales but is a design ruling. Fee 0 starves the two bodega houses and the treasury donation and fails 1-2 houses on two seeds (who: not traced). The hiring variant failed 1 and 2 houses on seeds 42 and 7 (who: not traced; fewer wages reach the poor stratum, so demand falls).
   Files: `c1600/buildings/farm.py`, `c1600/sim/config.py`, possibly `c1600/sim/engine.py` (deposit threshold). Tests that touch them: `tests/core/test_house_fixes.py`, `test_construction.py`, `test_obras.py`; the golden run (`tests/golden/rule_city.json`, 40 turns) will move for the hiring change. Invariant: fees are house-to-house, so they do not change `ledger` totals; hiring changes the wage flow to the poor stratum (a named flow), so the money invariant holds but contentment and the scorecard will move: a level 3 review and an economy-journal entry with a scorecard apply.

## Findings
1. **AMBER (run).** The farm makes what it cannot sell, and its hiring never sees the stock in the bodega: `farm.py:195`, `engine.py:2984`. Reproduce: `logs/walter` scratch (deleted); the six rows above come from a per-turn probe of the three houses.
2. **AMBER (run).** Stock stored in a bodega is almost never offered again (4-11% of deposits): the withdraw rule refills only to the deposit threshold, which harvests keep full (`engine.py:2995-3011`). The bodega is a one-way valve for a good with no buyers.
3. **AMBER (run).** A tenant with less gold than its fee loses all its stored goods to nobody (`bodega.py:316-322`): the owner gets none of it, the house loses up to 1,500 units at once (Vega, seed 1700, turn 167: 1,470 units, about 3,200 pesos at base price).
4. **AMBER (read).** `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md` section 7 says "bodega fees" are a cost of an export crop between fleets; there is no fleet calendar in the code for crops (`engine.py:2950`). Stale framing, not a figure.
5. **Not a finding, checked:** pricing is not what holds the crop (above).

## Acknowledged
`crew/ACKNOWLEDGED.md` was not read for this trace; if it lists the plantations or the bodega fee, this note should be read against it.

## Checked and sound
- Fee path is house-to-house and ends with the treasury and construction pay: no unnamed flow.
- Merchant purchases are real sales to the farm (`market.py:618`), only the log's seller word is `MERCADO`; a sale counted as "to merchants" is in the farm's revenue.

## Not checked
- Who fails in the hiring and fee-0 variants; seeds beyond 1700, 42, 7 (the study uses 18); 300 turns.
- Why merchants' cargo slots stay full (voyage length, piracy, `_tick_cargo`) beyond the 85% figure.
- The 1600 start; other scenarios; `flask` was not needed.

## Asks
- Daniel: should the crop find a second buyer (the Crown buys raw crops, as it buys bars), or should the farm shrink to what sells (hiring and planting see all stock)? The trial favours the second with a lower fee; a buyer is a design call.
- Daniel: should a bodega that seizes a defaulting tenant's goods keep them (owner takes the stock) instead of destroying them?

## Next
Next: Bruno - the study's wages for the plantations (2,000-4,400, six-seed mean) against mine on cane (4,261 and 5,112, seeds 1700 and 42): two seeds only, so not a disagreement yet.
Next: Tomas - a house in default on bodega fees still keeps hiring a full crew the turn after one sale (Vega 15 -> 1 -> 15, seed 1700 turns 107-109).

## State I left
Scratch `logs/walter/` deleted. No tracked file edited; this note is not committed. The runs wrote nothing to `logs/` outside it (clean_room sends decisions to nowhere).

## About my brief
The brief was clear; the instrument `failure_probe.py` has no per-good or stock view, so I wrote a per-turn probe in scratch (hooks `Agent.__setattr__`, `Bodega.deposit/withdraw/collect_fees`).
