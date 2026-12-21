# c16-tracer (Walter) — why "Saladero El Ancla" goes bankrupt with the needs on — 2026-12-21
**Status:** AMBER — the failure is the needs' doing, not chance: with the needs on the house sells 30 to 45 percent less salted fish while its rule keeps making and buying the same; 4 of 7 seeds fail, 0 of 7 with the needs off.
**Level:** 1 (a trace; nothing changed). **Round:** 1 on this topic. **Took:** about 45 min.
**Looked at:** commit 7bc5cfe on branch needs-n6 (= origin/main); working tree clean (my scripts are in the git-ignored `logs/`).

## Bottom line
The house's money is the same either way except for one line: what households and their substitutes buy of its salted fish. With the needs off, the substitution chain (`config.SUBSTITUTES`: dear fresh fish, smoked fish and cured meat move to salted fish) buys about 58 salted fish a turn from it. With the needs on the chain is switched off (`market.py:1218`) and the needs' own spill buys about 23, in bursts. Its hiring, buying and production rules do not look at that and run the same (40 hands, about 120 salted fish made a turn), so it makes about twice what it sells, pays for it, and runs out of gold. Turning the needs on (N6) will fail this house, and others like it, unless the substitution that the chain did is put back in some form, or the house's rule learns to make what it sells.

## What I ran
All free, `cartagena_1600`, `START_1586_THIRDS = True`, `tools/golden.clean_room`, the interpreter the caller named. Scripts (mine, in `logs/`): `_walter_led.py` (gold by turn, trades by buyer), `_walter_sf.py`, `_walter_sp.py`, `_walter_sp2.py` (what the market's substitution bought), `_walter_cap.py`, `_walter_seeds.py`, `_walter_steps.py` (gold change by engine step).

Result by seed, mean over turns 55 to 84 (needs on / off):

| seed | bankrupt (on) | gold at end on / off | salted fish sold a turn on / off | made a turn on / off |
|---|---|---|---|---|
| 7 | turn 86 | -179 / 5,764 | 53 / 102 | 124 / 130 |
| 99 | turn 99 | -184 / 9,392 | 65 / 100 | 119 / 115 |
| 4 | turn 109 | -167 / 6,977 | 43 / 59 | 54 / 60 |
| 5 | turn 107 | -156 / 11,776 | 55 / 99 | 122 / 109 |
| 2 | no | 926 / 7,989 | 66 / 74 | 91 / 74 |
| 3 | no | 275 / 8,316 | 56 / 74 | 73 / 76 |
| 1 | no | 3,900 / 8,147 | 82 / 95 | 115 / 102 |

## The path (seed 7, needs on)
1. Screen: gold 3,019 (turn 55) to 1,715 (61) to -113 (85); bankrupt 86 (`check_bankruptcy`, `houses/casa.py:344`, threshold -150 at `config.py:88`, crossed at turn 86 as the next wage and the fish bill land).
2. Where the gold goes, per turn (engine step wrappers): fresh fish bought in `_market_clears` 210 to 380; wages 56 to 62 (`_pay_workers`); storage fees on the unsold stock 43 to 94 (`_storage_and_bodega_fees`); tools 370, 333, 62 at turns 57, 59, 61 (one 370 purchase also with the needs off). Spending about 350 to 500 a turn needs about 63 to 90 salted fish sold at 5.6. Turns 58 to 62 it sold 16, 38, 68, 22, 13 (revenue 73 to 360). At turns 83 to 84 it sold nothing (`sells {}`), the last two loans (`_credit_step`, +275 each at turns 82 and 83) ran out and gold fell below the line. The credit is a named flow.
3. Who the buyer is: every sale is to "TOWN" (`market.py:1148`, `1188`) or to Ahumadero El Humo (9 to 44 a turn, the same both ways). The households' own demand for salted fish is the same, about 17 to 18 a turn filled (`strata_filled`), on and off. The rest is what `_fill_consumer_demand` buys as stand-in for other goods: 23 a turn on, 58 a turn off (`market._subst_got["salted_fish"]`, seeds 7 and 99 both: 23/58 and 19/63).
4. The deciding lines: `market.py:1218` `for _step in range(0 if config.NEEDS_DEMAND else ...)` (the chain, which carried the price-driven move of fresh fish at 4.0 against base 2.5 onto salted fish, is gone); in its place `needs.spill` (`needs.py`, called at `market.py:1301`) moves 80 percent of the value of goods that are sold out (bread, flour, grain, in turns 55, 56, 63) to the need's other goods on sale. It fires only in turns when those goods sell out, so the house's sales swing 13 to 134 a turn instead of 40 to 110. The needs' mix (`needs.mix`, power 2 on price, `config.py:640`) takes demand off dear fresh fish but hands it to all the need's goods by their shares, bread first (0.556), not to salted fish.
5. Why the house does not adapt: its rules are demand-blind. `Mill.decide_hiring` (`buildings/mill.py:152`) raises capacity on a single sold-out turn (`CAPACITY_EXPAND_STREAK = 1`, `config.py:798`) and lowers it only after 4 turns with nothing sold (`CAPACITY_CONTRACT_STREAK`); the bursts sell the stock out (turns 52, 55, 67) and sales never stop, so capacity goes to 40 and stays (same turn-by-turn capacity on and off, `_walter_cap.py`). The glut guard (`base.py:266`, `STAFF_GLUT_TURNS = 4` of what the hands make) never fires: the stock is about 100, against about 480. `Mill.desired_purchase` (`mill.py:107`) buys fresh fish for the hands it has; the back-pressure stop (`mill.py:143`, 4 turns of output) is not reached either.

## Plain reason
With the needs off, whenever fish or meat is dear the town turns to salted fish by rule, so the house sells most of what it makes. With the needs on, the town spreads a need across all its goods, mostly bread, and only turns to salted fish in the turns when bread, flour or grain run out. The house is built to run flat out when it has sold out once, so in the lean turns it pays for the fish, the hands and the storage of an output nobody buys.

## Findings
1. **AMBER (run)** The switch to needs removes the demand the rule houses' chains were built against. Seeds 7, 99, 4, 5 fail; 2 and 3 end near zero; all 7 seeds hold with the needs off. Not chance, not a hire/stock reaction that differs on and off (capacity, hands and production are the same). `market.py:1218`, `needs.py` spill.
2. **AMBER (read, matches runs)** Rule houses' mills do not read their own unsold stock for the buying and capacity decisions below the 4-turn guards. This is old, shows only when demand is lumpy. `mill.py:107-146`, `mill.py:188-212`.
3. **Note (run)** Salted fish is sold out in the turns of 52, 55, 67 only because the stock is cleared by the spill bursts; the needs' availability (`needs.availability`) reads these as "got it" and the house is shown to be selling well on average turns, so the 6-turn tables in `_sal.py` hide the swing. Look at the per-turn column.

## Acknowledged
None met.

## Checked and sound
- The money path is named: sales, wages, storage fee and the credit step (+275 twice) each show in the step wrappers; nothing moves with no flow.
- Prices of salted fish (5.4 to 5.7) and fresh fish (4.0) are the same on and off, so price is not the cause.
- The households' own demand for salted fish (17 to 19 filled a turn) is the same on and off.

## Not checked
- Whether other rule houses (flour, bread, cured meat) fall the same way with the needs on: only this house was traced. The seeds table is only this house.
- What a restored chain (or a larger `NEEDS_SPILL_SHARE`) would do to the golden scorecard: not run.
- Why the stock decays rather than builds up (storage decay, `config.py:1455`): read, not measured.

## Asks
- Daniel: for N6, put the price-driven substitution back into the needs path (so a dear good's buyers move to its cheaper neighbour, as the chain does), or teach the rule mills to read unsold stock and make what they sell, or accept that some processors fail with the needs on?

## Next
Next: Bruno - the 6-turn tables from `logs/_sal.py` show salted fish "sold" 80 to 134 on turns that sit in bursts of 4 to 22 neighbours; compare the per-turn sales with the mean before the scorecard is read.
Next: Tomas - a mill that has sold out once raises its cap by 7 hands and keeps them while it sells at all (`CAPACITY_CONTRACT_STREAK`), so with lumpy demand it ends at 40 hands making twice what it sells; looks like a defect in the rule, hidden when demand is steady.

## State I left
Scripts `logs/_walter_*.py` in `C:\Users\DanielChaves\Projects\c16-needs-n6\logs` (git-ignored; delete when done). No files of others touched. Runs wrote nothing else (decisions file sent to nowhere by `clean_room`).

## About my brief
Nothing wrong. The guide's scratch folder is `_crew_scratch/<name>/`; the caller named `logs/`, which I used.
