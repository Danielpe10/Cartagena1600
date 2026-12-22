# Cartagena 1600 — wheat by trade, maize and casabe for the poor: the scope

**Status:** scope, written 2026-12-21 on branch `staples-sea`. Nothing here is built. Daniel ruled the shape and the questions left the same day in session (§6, §7). · **Ruling:** E80 · **Read with:** `ECONOMY_JOURNAL.md` (2026-12-21, the staple works), `NEEDS_DESIGN.md`, `docs/world/LORE_1586.md` §7, `docs/archive/reviews/2026-12/2026-12-21_c16-definitions_wheat-and-local-staples.md` (every place the wheat goods are named, with file and line)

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

1. **S1, maize** (built with S2 in one branch, §8). The good and its farm (a one-stage chain, as water's); maize takes grain's numbers today (price, yield, the staple labour multiplier); the Granja de Trigo grows maize; the endowment, the plots and the Governor's stimulus give maize. The poor's `NEEDS_MIX` moves its wheat share to maize; the middle's and the high's are recalibrated with maize beside wheat. Wheat is still grown in S1, so the change is one thing at a time.
2. **S2, wheat by trade.** No house grows grain; flour and grain come from Sevilla, a standing order with each fleet (§7.1). Imported wheat is sold to the households first. The mill and the bakery work what the ships bring.
3. **S3, casabe.** Cassava farms and a casabe bakery; casabe in the poor's basic food beside maize. The Cabildo's bread brake (A27) follows the poor's loaf to casabe (§7.3).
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

## 7. Daniel's answers to the questions left (2026-12-21, in session)

1. **When the wheat comes:** "A standing order each fleet". Each fleet from Sevilla brings a set amount of flour and grain, sized to the town, whatever was short (not the builder's reading, an order when the town ran short). What sizes the order, and whether it follows the middle's and the high's numbers, is the builder's first guess, measured in S2.
2. **Upriver:** "Later, after Sevilla". S2 builds Sevilla's fleet alone; the river (flour by Mompox) is its own step once the fleet's gaps are measured. **Measured 2026-12-22** (seeds 1700, 42, 99, 1586 start, 200 turns): grain and flour were never out of the fleet's store together, even through 28 turns between fleets (grain alone ran out on 0, 10 and 33 of 180 turns, and the mill had flour); grain piled up instead (362 to 1,337 on average, up to 3,213). Daniel: "Skip it, trim the grain": no river, and the order 25 to 18 grain a turn (journal, 2026-12-22).
3. **The Cabildo's brake (A27):** "Casabe". It follows the poor's loaf to casabe at S3; wheat bread is left to its price.
4. **Fish and meat** stay in every class's basic food as they are (the builder's reading; not asked).

## 8. S1 and S2 as built (2026-12-21)

Daniel's answers while it was built, in session: the maize from the Indian towns is sold by "Encomenderos, local houses"; "Ship S1 and S2 together"; the towns are held by "A few landed houses + the Crown"; "Fixed towns, milpas fill the gap"; "Towns shrink and recover"; then, when the tasa alone left the poor eating less than on wheat bread, "Towns also sell surplus"; and their takings go "Half poor, half middle".

**The encomiendas** (`c1600/systems/encomienda.py`, `ENCOMIENDA_*` in `config.py`):

- Four towns, each with a holder and its tributaries: Turbaco (Hacienda San Marcos, 500), Turbana (Rancho del Norte, 400), Mahates (Cañaveral de Ríos, 350), Bayunca (the Crown, 250). The names after Turbaco, the holders and the sizes are the builder's first guesses.
- **The tasa:** 0.2 maize a turn per tributary, about 300 a turn in all, the city of 1586's ask. A house's tasa goes into its store and onto its tribute book. The Crown's goes into the town's reserve as the Crown's stock, up to six turns of it.
- **The doctrina:** the holder pays the doctrinero 2 a turn for each town, to the middle class (the Crown pays from the treasury).
- **The towns' own maize:** 0.8 a turn per tributary, offered in the city, so the maize reaching the city comes to 1.0 a tributary. What they take is spent in the city, half as the poor's pay (hucksters, porters) and half as the middle's (pulperos, shops), free of alcabala. Taken home instead, the town ended some 3,000 people smaller than with the money spent in the city (probes during the build, six seeds, 1586 start; the journal's entry of 2026-12-21).
- **Pricing:** the holders and the towns price as a farm does: when they sold, halfway from base to the market; when most of what they offered was left, 10% under the market.
- **Where there are towns:** only in a world whose roster holds at least one of their holders. The frontier aldea, without the city's landed houses, has none (the builder's reading, after QA found the Crown paying four towns' doctrina from a chest of 3 to 35 there).
- **Fever and recovery:** a town loses 3% of its people each turn a fever is abroad and regains 5% of the gap after. A holder that fails loses its towns to the Crown.
- Taking more than the tasa, flight, the protector de naturales and the inspector are a later step.

**The milpas** (`buildings/farm.py`): maize yields 9 a field, six times wheat's 1.5 (the yield of maize per hand is not anchored, `UNITS_AND_TIME.md`). A milpa may hold 88 fields and may buy one every 2 turns, while maize sells at base or above (`LAND_MAX_FIELDS_BY_GOOD`, `FARMER_COMMIT_TURNS_BY_GOOD`, `LAND_INVEST_THRESHOLD_BY_GOOD`). The Milpa de Turbaco is the one milpa of the roster.

**The poor's food** (`NEEDS_MIX`): maize is 0.81 of their basic food. That is the share of wheat they actually bought on main, where bread sold at 0.58 of its base price; their fish (0.042 fresh, 0.137 salted) is what they bought there too. The middle eat maize at 0.20 and the high at 0.05 beside their wheat (first guesses).

**Wheat by sea** (`c1600/systems/trigo.py`, `SEA_WHEAT_*`):

- No grain or flour from the countryside (`TOWN_GRAIN_REGEN`, `TOWN_FLOUR_REGEN` 0).
- **The standing order:** each fleet from Sevilla brings 25 grain and 5 flour a turn for 6 turns, at the usual town of 8,000, times the middle's and the high's people against their usual number. The game opens with one such cargo in store, the last fleet's. The flour was first 20 a turn: four fifths of it went unsold and about half spoiled in store (QA), because the mill makes flour from grain more cheaply than it lands; at 5, about three quarters sells (seed 1700, 1586 start).
- **The seller:** the cargo is the shippers', on no house's books. It sells at the landed price (FOB × 2.2, with the customs), 1.54 times base. The customs go to the Crown, the alcabala as for any import, and the rest leaves the city.
- **Households first:** each turn as much as the households asked of a good last turn is offered to them alone, and the rest to the mill and the bakery too. The fleet's wheat past the households' part is the one foreign cargo a works may buy in the wholesale stage (`OrderEntry.to_works`, `market.py`, Stage 1.5), paying the alcabala by the market's rule for a sale (the player's rate for the good, else the good's rate at the Governor's current level); any other foreign cargo (the galera's, the Governor's, a failed importer's) is for the households alone, as before. What is not sold stays in store and spoils at the good's rate.
- **The council:** a rule councillor judges his input dear against what it lands at, for wheat, not its base (`agent_actions.cabildo_step`), or the miller and the baker would ask for a cap under the landed price every turn.

**Open, for S3 and S4:**

- A council cap on flour or grain under the landed price would make the shippers sell at a loss: the cap lowers any ask, an import's too (`market.py`). Closed in S3: the gate refuses one (§9). The abasto's brake moved to casabe in S3.
- The 1586 stores (`PROLOGUE_STORES`), the words and the brain's lines: built in S4 (§10).
- The Milpa de Turbaco is the only grower; a second milpa house is not built.

## 9. S3 as built (2026-12-21)

Daniel's answers, in session: who makes it, "Two new small houses"; how much of the poor's food, "A third of the starch"; whether the towns pay in it, "Yes, part in casabe". The brake was ruled before (§7.3, "Casabe").

- **The goods and the chain:** `cassava` (yuca, base 1.0, rots fast: 0.06 a turn) and `casabe` (base 6.0, keeps for months: 0.004). `CASSAVA_CHAIN` has two stages, as timber's: 2 yuca and one hand make one casabe (`RECIPES["casabe"]`), and the households buy it from the maker; there is no finisher. Both are exempt from the alcabala, stay in the city (`LOCAL_ONLY_GOODS`; the casabe the ships took as provision is a later step), and belong to the 1600 era.
- **The houses:** the Yucal de Ternera (a farm, *Pequeño Agricultor*) and the Casabería de Getsemaní (a works, *Cautious Merchant*), at the end of the roster, so no house before them changes its place (`engine._DEFAULT_ROSTER`; `DEFAULT_COMPANIES` 59, 57 before). Their place names, *yucal* and *casabería*, have no source (`resources.PLACE_ES`, marked (?)).
- **The poor's food:** basic food is maize 0.54 and casabe 0.27 (maize 0.81 alone before); the middle's maize share is split two to one with casabe (0.13 and 0.07), the high's three to two (0.03 and 0.02).
- **Where no one makes it:** casabe is left out of the needs in a world where no house has a works that makes it and no Indian town brings it, the frontier aldea, and its share goes to maize alone, so the poor eat as before casabe (`STAPLES_ONLY_WHERE_MADE` `{"casabe": "maize"}`, `encomienda.staples_absent`, `needs.allowed_of`, `needs.mix`; read every turn). Daniel, 2026-12-21: "Maize only where none is made"; 2026-12-22: "To maize alone".
- **The towns:** the tasa and the towns' own goods are tables by good (`ENCOMIENDA_TASA`, `ENCOMIENDA_SURPLUS`): maize 0.15 and casabe 0.01 a tributary for the tasa, maize 0.55 and casabe 0.02 brought to sell. The tasa's maize is a quarter less (0.20 before) and the towns' own a little over a third less (0.80 before): 0.70 a tributary in all, against 1.0. The casabe was meant as about half the poor's; measured, the towns' own bring about a sixth of what the households buy, a third with the tribute's (QA). Each good is priced on its own from last turn's sale. A world without casabe gets maize alone.
- **The brake (A27):** `CABILDO_ABASTO_GOODS` is `("casabe",)`. A councillor with no stake agrees to a cap on a good of the poor's table, which is now every good with a share in the poor's needs as they are in that world: rum and cigars where they exist, no casabe where none is made (`agent_actions._poor_table`; Daniel, 2026-12-21: "The needs' poor mix"; 2026-12-22: "What the poor buy in that world"). Before, it was the old demand table's poor row (`STRATA_BASE_DEMAND`), which named wheat bread, flour and grain and never maize or casabe.
- **No cap on wheat under its landed price:** the council's gate refuses a cap on grain or flour under what Sevilla's fleet lands it at (Daniel, 2026-12-22: "Refuse it"). The bakery's flour cap had carried 8 to 0 on seed 42, voted by the mover's record and name. An encomendero who sells a good as tribute has a stake in it, as its maker has (`agent_actions._sells`). Wheat bread is left to its price.

**Measured** (seeds 1700 and 99, 1586 start, turns 51-200): the maker bakes about 60 casabe a turn from the farm's yuca (62 and 56). With the tribute's and the towns' casabe on top, casabe sells mostly under its base (2.02 to 6.80 against 6.0), so the yuca farm stays at about its first 7 fields. Both houses run short of money in the first 50 turns, the ashes' years, and end well in hand. The six-seed and 24-seed figures are in the journal's entry of 2026-12-21 (S3).

**Open, for S4 and after:** the words and the pictures (yuca and casabe have labels in the player's page, the brain and the chronicle, no art); the player's archetypes; casabe as the ships' provision; the 1586 stores.

## 10. S4 as built (2026-12-22)

Daniel's answers, in session: the player's buildings, "Milpa, Yucal, Casabería"; the 1585 stores, "Maize and casabe for grain"; the art, "Leave art for later"; casabe as the ships' provision, "Later, after the river".

- **No farm grows wheat** while it comes by sea (`SEA_WHEAT_NOT_GROWN`, `("grain",)`; `trigo.grown_here`). A house's FOUND of a labranza is refused with its reason ("el trigo no se da en esta tierra: llega de Sevilla con la flota"); the briefing never offers one, and the rule houses never found one, as both read `agent_actions._found_what`; the player's BUILD of a wheat farm is refused at its gate (`player_gates.building`), which since QA's review also refuses any type the catalogue lacks, as the engine does. Before S4 any of them could build one, and S2's "no house grows grain" held only because none did. The mill and the bakery stay.
- **The player's buildings:** the catalogue's Granja (`farm:grain`) is gone; the player builds a Milpa (`farm:maize`), a Yucal (`farm:cassava`) and a Casabería (`processor:cassava`), at the prices of the farm and the mill they stand beside (`houses/player.py`, `BUILDING_CATALOGUE`). The Hacendado's licence is maize, not grain. A saved game keeps a wheat farm the player already owns.
- **The 1585 stores:** salted fish, cured meat, maize, casabe and Sevilla's flour (`PROLOGUE_STORES`); grain was in the list and its hoarding never sold more, as the fleet's cargo capped it. The news line says so ("piden más pescado salado, cecina, maíz, casabe y harina").
- **The words:** `grain` is *trigo* in every table (the player's page and server said *grano*, the brain *grano*, the chronicle *trigo*); the page's chain lists and its fill-rate table name maize, yuca and casabe. The brain's world knowledge says wheat (grain) comes by sea, yuca makes casabe, and the poor buy maize, casabe and fish first (`cerebro_cartagena.WORLD_KNOWLEDGE`; meat is about 1% of the poor's food). The Governor's "bread and order" and his lines about *pan* stay: *pan* was any bread, casabe's too.
- **The documents:** `NEEDS_DESIGN.md` and `UNITS_AND_TIME.md` (E12) carry a note on E80.

**Measured:** the rule city does not move (the golden run is unchanged; the scorecard of 2026-12-22, S4). The prologue (seeds 1700, 42, 99, ten turns): the households buy about a fifth more maize before the fire (4,130 to about 5,030) and a tenth more casabe; grain and flour sell as before; the houses hold 350 to 1,150 pesos more on the eve; Act I is the same, as the prologue resets to the same 1586 start.

**Left:** the art (maize, yuca and casabe have no piece in `studio/voxels.json`; a room draws them as its default box); casabe as the ships' provision (the river, which it was to follow, is not built: §7).

## Sources

- `docs/world/LORE_1586.md` §6-7 (Borrego Plá; Antonelli's memoria).
- M. del Carmen Borrego Plá, "El abastecimiento de Cartagena de Indias en el siglo XVI", *Temas Americanistas* (1982): https://revistascientificas.us.es/index.php/Temas_Americanistas/article/download/14865/12991/52724
- "Dinámicas comerciales del arroz en la ciudad de Cartagena de Indias, siglo XVIII", *Tiempo y Economía* (Utadeo, 2024): https://revistas.utadeo.edu.co/index.php/TyE/article/download/dinamicas-comerciales-arroz-ciudad-cartagena-indias-siglo-XVIII/2174/6948
- A. O'Byrne, on food shortages in Cartagena, later eighteenth and early nineteenth centuries, *Historia Crítica* (2013): https://www.redalyc.org/pdf/811/81128082003.pdf
- This repository: `docs/archive/reviews/2026-12/2026-12-21_c16-definitions_wheat-and-local-staples.md`; `docs/archive/reviews/2026-12/2026-12-21_c16-tracer_poor-basic-food.md`.
