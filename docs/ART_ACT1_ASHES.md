# Act I, "Ashes": the city after Drake, in the spectator view

**Status:** proposal and a code prototype, 2026-12-03; decisions of 2026-12-04 in §8 (the history overturned two points: see there); the 1586 map layer is built as data (`MAP_1586.md` §10); nothing in the view yet · **Owner:** Daniel · **Branch:** `art-ashes`
**State on 2026-12-07** (`WORKSTREAMS.md`): the 1586 layer is in the live view on `main` (pull request 23), with ruin, scorched and works art published (31) and the plaza enlarged (36). The branch `art-ashes` is closed; its work reached `main` with 23. Still open from §7: step 4 (haze, title card, top bar) and step 5 (a soak of the rebuilding city).
**Reads with:** `GAME_CONCEPT.md` §2 and §4 (the 1586 start, Act I), `WORKSTREAM_ART.md`, `studio/README.md` (the rules), `studio/maps/cartagena_real.json` → `period_note`.

## 1. What changes

`GAME_CONCEPT.md` starts the game in 1586, after the English raid and the ransom: the city partly burned, its houses poor and in debt. The view still shows a finished, prosperous city of about 1600. This brief makes the picture tell the story: **turn 1 is a city in ashes, and what a viewer sees over the century is the city rebuilding, or failing to.**

The picture becomes a gauge of the game: a house that prospers rebuilds in stone and tile; a house that fails stays a burnt shell and then a cleared lot; the wall rises only as fast as the city pays for it.

## 2. History to check first (from memory; the historian role checks before anything is shown as history)

| Point | What I recall | What it means for the picture |
|---|---|---|
| The raid | Drake took the city on 9-11 February 1586 and held it until March or April (sources differ); ransom about 107,000-110,000 ducats; much of the city plundered and destroyed. How many houses burned is not confirmed | Burned districts, not a flattened city. Most houses scorched or standing. *2026-12-04: 248 houses burned or pulled down, two thirds stone and tile (`LORE_1586.md`); see §8* |
| What burned | Most houses were timber and thatch (bohíos); a few were stone and tile. Fire took the thatch first | Thatched houses mostly gone; stone houses scorched shells. *Overturned 2026-12-04 (§8): stone houses were razed too, most of them in the core* |
| The cathedral | Roofed and nearly finished in 1585, lacking its tower and side rooms. Drake's guns broke three columns, four arches and part of the roof on the Epistle side: **confirmed** (Isaza Londoño; `LORE_1586.md` §3 and §12; corrected 2026-12-07). Drake is said to have lodged in one of its chapels | A whole church with one side shot open and no tower, not a building site (sheet `catedral-1`) |
| **The wall** | **No town wall in 1586** (checked 2026-12-03). The defence was field works: a trench line across the La Caleta neck (the Bocagrande strip) made with sand-filled wine casks, two galleys in the bay firing in support, and **El Boquerón**, a small stone fort of eight guns on the channel. The English stormed the seaward end of the trench; one galley was set alight and beached under El Boquerón; the fort's men slipped away. The stone wall came decades later (Antonelli's design after the raid) | Turn 1 shows the broken field works and the battered fort, ~~and the new wall's trace~~ (*overturned 2026-12-04: no trace at turn 1; the timber line dates from 1595*). The stone wall rises over Acts I-IV: the hundred-year public work of `GAME_CONCEPT.md` §6 |
| After the raid | The Crown pushed rebuilding in stone and tile | Rebuilt houses come back as the current (stone, tile) art: the approved sprites are the "after" picture |

Decision 1 below: the ruins of 1586 are the field works and El Boquerón, not a town wall.

## 3. The stages

**Buildings.** One stage per building, five steps and one side state:

| Stage | Shown as | How it is made | Prototype verdict (`docs/shots/ashes_stages_v1.png`) |
|---|---|---|---|
| **en pie** | the approved sprite | as it is | — |
| **descuidada** (neglected) | faded paint, damp at the foot, rain streaks, a few tiles gone | code, from the sprite | **Works.** Same family as the art, readable |
| **chamuscada** (scorched) | soot over doors and windows, a burnt hole in the roof | code | **Half.** Works on white and timber houses. On ochre and cream walls the colour mask takes the wall for roof and puts the hole on the wall. Needs a roof mask per sprite (see §5) |
| **en ruinas** (burnt shell) | walls standing without a roof, charred top, rubble | code: **fails** on most houses. Needs drawn art | **Fails** except on `casa_alta`. Cutting a sprite cannot invent the inside and back walls a viewer expects |
| **solar** (cleared lot) | rubble mound and charred beams | code | **Works**, a little repetitive: add 2-3 mound shapes |
| **en obra** (rebuilding) | shell or lot with the approved `cabria` hoist and stone | code, from approved sprites | Works where the shell works |

**The wall.** Four stages, cut from `muralla_alta` in code:

| Stage | Shown as | Prototype |
|---|---|---|
| trazada | a line of stakes along the trace | works; small, wants an earth bank (code) |
| cimientos | the bottom course, stone and a hoist at its foot | **works** |
| a medio alzar | half height, ragged top | **works** |
| acabada | the approved wall | — |

Bastions and gates follow the same cut. The existing `boca_puente_obra` (the gate half built in scaffolding) is already the right look for a bastion under construction.

## 3a. Which buildings have a ruin (2026-12-03, after `ruinas-1` was approved)

86 building sprites. `ruinas-1` covers **37**: every common house, workshop, hut and arched warehouse, which is most of the town (`ashes.RUIN_OF`).

| Group | Sprites | What they get |
|---|---|---|
| **Covered by `ruinas-1`** (37) | two-storey houses, inns, offices (→ `ruina_casa_alta`); one-storey houses and workshops (→ `ruina_casa_baja`); huts (→ `ruina_bohio`); tavern, customs, market, great warehouse (→ `ruina_bodega`) | All five stages |
| **Need new ruin art** (about 20) | timber buildings: `bodega`, `granero`, `aserradero`, `astillero`, `tinglado`; mills: `molino`, `trapiche`; churches and convents: `iglesia_santo_domingo`, `iglesia_san_francisco`, `iglesia_trinidad`, `convento`, `convento_huerta`; great civic: `palacio_gobernador`, `casa_gobierno`, `cabildo`, `cabildo_mayor`, `portales_a/b`; `torreon`, `hospital_lazaro` | Neglected and scorched from code until then; `ruinas-3` below |
| **The cathedral** (`catedral`, `catedral_mayor`) | Finished but for its tower in 1585, shot open on one side in 1586 (corrected 2026-12-07) | "En obra", drawn as the damaged church under repair (`catedral-1`), not a bare site and not a ruin |
| **Wall pieces** (`muralla*`, `baluarte*`, `puerta*`, `garita`) | | The wall's own stages (trazada → acabada) |
| **Not in 1586 at all** | `boca_puente_obra` (1601), `iglesia_jesuitas` / `iglesia_compania` (Jesuits, about 1604), `palacio_inquisicion` (tribunal 1610), `castillo` (about 1657) | Hidden, their plot an empty lot, until their year (`ashes.NOT_BEFORE`; since 2026-12-04 checked and extended in `MAP_1586.md` §3 and kept as data in `studio/maps/cartagena_real.ashes.json`) |
| **No ruin needed** | stalls, fountain, column, hoist, stone pile, cranes, piers, country houses and mine outside the town | As they are (stalls thinned by the recovery figure) |

**Two more sheets proposed** (the 2×2 layout is proven, so both may go at once):
- `ruinas-2`, **the 1586 field works**: a stretch of the cask trench at La Caleta, El Boquerón battered, a burnt galley beached, a heap of rubble and charred beams.
- `ruinas-3`, **the missing families**: a burnt timber warehouse frame, a burnt mill, a church shell with its front and bell gable standing, a burnt arcaded civic building.

## 4. What drives the stage (the view only reads the simulation)

The studio rule stands: the spectator view never changes game state. So:

| Building | Its stage at turn 1 | Its stage later |
|---|---|---|
| A simulated house's home (56) | From the house's debt at the start | Follows the house: cash rising for N turns moves it up one stage; bankrupt (`c1600/server/spectate.py` already knows "en la ruina") moves it to en ruinas, then solar |
| Background houses (about 2,000 on the real map) | A **burn map** seeded at the start: three or four fires in the town core spread over blocks; thatch burns, stone scorches; the edges are only neglected (*2026-12-04: stone razed too, half the stone core razed; §8*) | Rebuild at a city-wide pace taken from the economy (money stock against its start), in order of distance from the Plaza Mayor |
| Landmarks | Cathedral: damaged works; others scorched or standing, by the history above | Hand-set per act |
| The wall | ~~trazada~~ none (*2026-12-04*: none until 1595, timber line 1595-1608, stone from 1609) | **Request for Workstream A:** expose the wall works' progress in `turn_log` when the wall contracts exist (`GAME_CONCEPT.md` §6). Until then, by year |

All of it is data in the map's world file (`ashes` block: burn seeds, stage thresholds, pace), so it is tuned without code.

## 5. Making the art: code first, then one test sheet

1. **Bake stages in Python, not in the canvas.** `tools/art/ashes.py` writes `<id>@<stage>.png` and their entries in `static/buildings.json`. The client picks a sprite by stage, through the manifest as now. (A canvas `filter` already failed once for the merlons; baked pixels are safe.)
2. **A roof mask per sprite**, for chamuscada. Colour cannot separate an ochre wall from a terracotta roof. Draw the mask once per sprite in code from the roof's outline (the roof is the part above the eave line, which is known per footprint), or cut it from the sheet before the magenta key. About 25 house sprites.
3. **One test sheet for the shells**, `ruinas-1`: four burnt shells (two-storey stone house, one-storey house, burnt bohío frame, warehouse), 2×2 at 4:3 on the clean reference: the only recipe that has passed. Only after Daniel approves it: `ruinas-2` (earth bank and palisade, rubble heaps, charred beams, the cathedral as a damaged building site).

**About using the standing images as reference.** Your note said to make the stages from the standing images. In code, that is exactly what `ashes.py` does. For the model, two studio rules stand against sending a standing sprite and asking for "the same, burnt": one reference image per request (the clean format reference), and "a model is never asked for the same but…" (it redraws the whole house, not the damage). The shells are specified as new objects that match the standing houses' footprints and materials. If you want to try img2img on one sprite anyway, that is a new recipe: one test, never a batch. Decision 3.

## 6. The look round the buildings, and the screen

- **Ash first, colour later.** For the first turns the view is greyed slightly (a haze over the ground, less saturated sky light); it lifts as the city rebuilds. One number in the world file.
- **Smoke.** Smouldering blocks smoke for the first few turns (code-drawn smoke, already planned for workshops).
- **A thinner crowd.** The crowd scales with the city's recovery: the town looks emptied at the start.
- **Fewer stalls, ships and cargo** on the Plaza and the quay at the start, from the same recovery figure.
- **Title card** (code text, Spanish): *Cartagena de Indias, 1586 · Acto I: Cenizas*.
- **Top bar:** year and season instead of the turn number; "La ciudad en pie: 38%"; "Muralla: cimientos"; "Rescate pendiente: …" when the debt book is shown.
- **Ticker:** rebuilding news ("Casa Aguirre levanta su tejado de nuevo").
- **Words.** `tests/test_guardrails.py` bans "quemad…" in chronicle lines (it is there for people, not houses, but it applies to the text). Use *incendio, cenizas, arrasada, chamuscada, en ruinas, solar*.

## 7. Order of work and gates

| # | Deliverable | Gate |
|---|---|---|
| 0 | This brief + the code prototype (done) | **Daniel: decisions 1-4** |
| 1 | Roof masks; descuidada, chamuscada, solar, en obra baked for every house sprite; wall stages for walls, bastions and gates | Contact sheet to the QA reviewer, then Daniel |
| 2 | `ruinas-1` test sheet | Daniel approves the sheet |
| 3 | Stages in the view: manifest entries, the burn map, the stage rules from the simulation's houses | QA reviewer on the standard nine views and the real map; then Daniel |
| 4 | Haze, smoke, crowd and stall scaling, title card, top bar | QA reviewer (F and G items); then Daniel |
| 5 | A soak run with the city rebuilding over the hour | Soak log |

## 8. Decisions (Daniel, 2026-12-03)

1. **The wall:** the ruins of 1586 are the field works (the cask trench at La Caleta, El Boquerón, a burnt galley), and the stone wall rises over the century. Approved ("good").
2. **Turn 1 by thirds:** one third razed (shells and lots), one third damaged (scorched or neglected), one third standing. Applies to the houses' own buildings (`REBUILDING_SYSTEM.md` §3) and to the background houses (the burn map).
3. **Shell art:** `ruinas-1` test sheet approved for spend ("clear yes"). `ruinas-2` (cask trench, battered fort, burnt galley hull, rubble, cathedral works) only after `ruinas-1` is approved.
4. **Rebuilding is gameplay (C):** designed in `REBUILDING_SYSTEM.md`. The view starts by inferring stages from money (B) and switches to the system's `condition` key when it exists.

### Decisions of 2026-12-04 (Daniel, on `MAP_1586.md` D1-D15)

Daniel took every recommendation of `MAP_1586.md`. Where the history found for Act I **overturned** this brief, it is marked.

5. **The 1586 map is a layer** on the current world file, not a separate map (D1); the town **shrinks to the 1586 core**, about a quarter of today's houses, the north of the island and Getsemaní open ground, Getsemaní holding only the San Francisco friary and the slaughterhouse, and grows back over the century (D2, D13).
6. **No wall at turn 1** (D3). *Overturns §2, §3 and §4 above ("the new wall's trace", the wall at "trazada" at turn 1): no trace was staked in 1586.* Antonelli's timber-and-brushwood line from 1595, stone from 1609, Getsemaní's walls from 1631. The wall's code stages stand; a timber stage (`empalizada`) comes first.
7. **Stone houses can be razed** in the 1586 start (D5). *Overturns §2 and §4 ("stone scorches"): the governor's word is "burned and pulled down", and two thirds of the 248 lost houses were stone and tile.* "Stone scorches" may stay for later fires.
8. **Thirds kept overall, the razed third in the stone core** (D4): about half razed round the Plaza Mayor, about a fifth at the edges; the Plaza Mayor's own fronts scorched or standing. Decision 2 above stands for the totals.
9. **The rest as `MAP_1586.md` recommends:** the La Caleta neck as land with the cask trench across it (D6); El Boquerón blown up, the approved art with rubble (D7); an empty harbour at turn 1, two burnt galleys under El Boquerón (D8); real names only in the title card and the history text (D9); the new not-before dates (D10); a well, not a fountain, on the Plaza Mayor (D11); the customs house a plain warehouse until about 1620 (D12); `period_note` corrected and the anchorage moved off Manga (D14); **no new art sheet now** (D15).

Built on branch `world-1586`: `MAP_1586.md` §10 (layer, reader, tests, previews `docs/shots/map_1586_turn1.png` and `map_1600.png`, and the art still needed).
