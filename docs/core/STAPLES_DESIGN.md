# Cartagena 1600 — wheat by trade, maize and casabe for the poor: the scope

**Status:** scope, written 2026-12-21 on branch `staples-sea`. Nothing here is built. Daniel ruled the shape the same day in session (§6); the questions left are in §7. · **Ruling:** E80 · **Read with:** `ECONOMY_JOURNAL.md` (2026-12-21, the staple works), `NEEDS_DESIGN.md`, `docs/world/LORE_1586.md` §7, `docs/archive/reviews/2026-12/2026-12-21_c16-definitions_wheat-and-local-staples.md` (every place the wheat goods are named, with file and line)

Today the town grows its own wheat: one house farms grain, one mills it, one bakes, and the countryside and the poor's plots add grain for nothing. Wheat is about two thirds of every class's basic food by value. Cartagena did not feed itself so: wheat flour came from Spain or down the river from the New Kingdom, and was the bread of soldiers and officials; the poor ate maize and cassava bread (casabe) brought from the Indian towns. Daniel, 2026-12-21: "grain and flour should only arrive by trade and not locally, ie these were brought from spain or upriver. we should mimic that somewhat ie move these items to elites basket, while creating local grown food staples".

---

## 1. What the sources say

- The city never fed itself: maize and cassava from the encomiendas, cattle and pigs from estates, flour and wine from Spain. Wheat bread gave way to cassava; a 1.5 lb cassava loaf cost half a real (`LORE_1586.md` §7, CONFIRMED, from Borrego Plá). The trades of the city include a baker of cassava and maize bread (§6).
- The encomiendas brought casabe, yuca and maize into the city; tribute was paid in kind (Borrego Plá 1982, cited by the 2024 article on rice below).
- Wheat bread was the diet of soldiers and officials; flour was scarce and came from the Peninsula, New Spain or later North America, and when it failed the city ate maize bread (O'Byrne, for c. 1805: late, a reading for 1600, not a figure).
- In the later eighteenth century wheat flour came down from the interior (Villa de Leyva, Tunja): the "upriver" of Daniel's ruling.
- Plantain as a daily food in Cartagena c. 1600: no source read.

## 2. What exists today

(From the definitions survey; figures not measured there are marked so.)
- **Goods:** `grain` → `flour` → `bread`, the chain `GRAIN_CHAIN`. The key `grain` carries maize's numbers (price 1.0, yield 1.5 a field, a fanega of maize in E12), but three Spanish words: "Grano", "grano", "trigo".
- **Who makes them:** Granja de Trigo (farm), Molino del Río (mill), Panadería La Hogaza (bakery) in the 1600 and 1586 cities; their own three in the frontier roster.
- **Free sources:** the town's endowment (`TOWN_GRAIN_REGEN`, `TOWN_FLOUR_REGEN`), the poor's plots (`SUBSISTENCE_GRAIN_RATE`), the Governor's stimulus food (grain and bread).
- **Who eats them:** `NEEDS_MIX` gives the wheat goods about 69% of the poor's basic food by value, 66% of the middle's, 69% of the high's. A 0 share already keeps a class off a good (the poor's cured meat).
- **Imports:** merchants order a good only when its local price is 35% above the landed price (FOB × 2.2), which a staple sold at cost plus a margin never reaches; `IMPORT_GOOD_PORTS` sends bread and salted fish from Portobelo, and no flour or grain from anywhere.
- **Measured** (1586 start, seed 1700, after E79): the mill buys about 121 of the 130 grain sold a turn (turns 151-200); the poor end each turn with 1,100 to 1,500 pesos on average (never under 670; seeds 1700 and 42) and are short of grain and flour on most turns, not of money.

## 3. The shape (Daniel's answers in §6)

| | Today | After |
|---|---|---|
| The poor's basic food | grain, flour, bread, fish, meat | maize, casabe, fish, meat; no wheat |
| The middle's and the high's | the same goods | wheat bread, flour, grain from the ships; maize and casabe too |
| Wheat (`grain`, `flour`) | grown and milled here | only by ship: flour and grain from Sevilla (7 turns); later down the river (§7) |
| The grain farm | Granja de Trigo grows grain | it grows maize |
| The mill and the bakery | grind local grain, bake for all | grind imported grain, bake wheat bread from it and from imported flour, for the middle and the high |
| New | | maize (a farm good, eaten as it is); cassava (a farm good) → casabe (baked) |
| The countryside, the plots, the Governor's stimulus | grain (and bread) | maize (and casabe) |
| Imported wheat | | sold to the households before a works may buy it (§6, "households first") |

The keys stay: `grain`, `flour` and `bread` keep their names in the code and become the wheat chain, with wheat's words in one set across the label tables; renaming them would touch about 160 lines of code and 250 of tests for no gain to the player. The new goods are `maize`, `cassava` and `casabe`.

## 4. Work, in order

Each step is one branch, measured with the scorecard on six seeds (and QA's 24 where the gap is small), reviewed by c16-qa, with a journal entry.

1. **S1, maize.** The good and its farm (a one-stage chain, as water's); maize takes grain's numbers today (price, yield, the staple labour multiplier); the Granja de Trigo grows maize; the endowment, the plots and the Governor's stimulus give maize. The poor's `NEEDS_MIX` moves its wheat share to maize; the middle's and the high's are recalibrated with maize beside wheat. Wheat is still grown in S1, so the change is one thing at a time.
2. **S2, wheat by trade.** No house grows grain; flour and grain come from Sevilla. Merchants order a staple when the town went short of it last turn, not on the price spread (§7 Q1). Imported wheat is sold to the households first. The mill and the bakery work what the ships bring.
3. **S3, casabe.** Cassava farms and a casabe bakery; casabe in the poor's basic food beside maize. The Cabildo's bread brake (A27) follows the poor's loaf (§7 Q3).
4. **S4, the words and the pictures.** One set of labels; art for maize, cassava, casabe (a `voxels.json` piece each); the brain's briefing lines that say the poor eat bread (`cerebro_cartagena.py`); the player's archetypes that hold grain and flour licences; the 1586 stores (`PROLOGUE_STORES`); the documents that say otherwise (`NEEDS_DESIGN.md`, `UNITS_AND_TIME.md`, E12).

## 5. Risks

- **The golden run and every scorecard move** at S1, S2 and S3; the needs tables were calibrated on the old basket, and `tests/core/test_needs*.py` with them.
- **Wheat from ships is dear and slow.** At the landed price flour costs about three times the local; the middle and high can pay, but a fleet seven turns away leaves gaps. The bakery and the mill may lose money and fail; they hold large cash today (the tracer's note of 2026-12-21 had the bakery at 12,000 to 20,000).
- **The era tag cannot say "imported for ever" and keep a mill**: `IMPORT_ONLY_BEFORE` drops the house that makes the good from every era scenario. S2 needs its own rule, not the era tag. `PORT_ERA_FROM["sevilla"]` is 1780 although the 1586 cargo from Seville carries flour.
- **The brain's briefing budget is tight** (9,979 of 10,000 at the last count): new goods in the briefing need room found, not a raise.
- **About 250 mentions in 26 test files.**

## 6. Daniel's answers (2026-12-21, in session)

- **Ruling:** wheat by trade only, from Spain or upriver; the wheat goods to the elites' basket; local staples for the rest.
- Which staples come by sea: flour and grain.
- Who buys imported staples first: the households.
- The local staples: maize and casabe ("Maize and casabe", the recommended option).
- Who loses wheat: the poor; the middle and the high keep it ("Poor lose it; middle and high keep").
- The wheat works: the farm turns to maize; the mill and the bakery stay and work imported wheat ("Farm turns maize; mill and bakery stay").
- The free sources: all become maize ("All become maize").

## 7. Questions left, with the builder's readings

1. **When merchants order a staple.** Reading: when the town went short of it last turn (sold out with households still asking), at the landed price; the richest house with a trade licence orders, as now. Daniel's ruling makes the ships the only wheat, so the price-spread rule would leave the middle and high without bread.
2. **Upriver.** Flour down the Magdalena from the New Kingdom (by Mompox): a second source, nearer than Sevilla. Reading: Sevilla only in S2, the river as a later step once the fleet's wheat is measured.
3. **The Cabildo's brake on bread (A27)** guards "the food of the poor's table". Reading: it follows the poor's loaf to casabe at S3, and wheat bread is left to its price.
4. **Fish and meat** stay in every class's basic food as they are.

## Sources

- `docs/world/LORE_1586.md` §6-7 (Borrego Plá; Antonelli's memoria).
- M. del Carmen Borrego Plá, "El abastecimiento de Cartagena de Indias en el siglo XVI", *Temas Americanistas* (1982): https://revistascientificas.us.es/index.php/Temas_Americanistas/article/download/14865/12991/52724
- "Dinámicas comerciales del arroz en la ciudad de Cartagena de Indias, siglo XVIII", *Tiempo y Economía* (Utadeo, 2024): https://revistas.utadeo.edu.co/index.php/TyE/article/download/dinamicas-comerciales-arroz-ciudad-cartagena-indias-siglo-XVIII/2174/6948
- A. O'Byrne, on food shortages in Cartagena, later eighteenth and early nineteenth centuries, *Historia Crítica* (2013): https://www.redalyc.org/pdf/811/81128082003.pdf
- This repository: `docs/archive/reviews/2026-12/2026-12-21_c16-definitions_wheat-and-local-staples.md`; `docs/archive/reviews/2026-12/2026-12-21_c16-tracer_poor-basic-food.md`.
