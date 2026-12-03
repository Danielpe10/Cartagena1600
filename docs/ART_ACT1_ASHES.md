# Act I, "Ashes": the city after Drake, in the spectator view

**Status:** proposal and a code prototype, 2026-12-03; nothing in the view yet · **Owner:** Daniel · **Branch:** `art-ashes`
**Reads with:** `GAME_CONCEPT.md` §2 and §4 (the 1586 start, Act I), `WORKSTREAM_ART.md`, `studio/README.md` (the rules), `studio/maps/cartagena_real.json` → `period_note`.

## 1. What changes

`GAME_CONCEPT.md` starts the game in 1586, after the English raid and the ransom: the city partly burned, its houses poor and in debt. The view still shows a finished, prosperous city of about 1600. This brief makes the picture tell the story: **turn 1 is a city in ashes, and what a viewer sees over the century is the city rebuilding, or failing to.**

The picture becomes a gauge of the game: a house that prospers rebuilds in stone and tile; a house that fails stays a burnt shell and then a cleared lot; the wall rises only as fast as the city pays for it.

## 2. History to check first (from memory; the historian role checks before anything is shown as history)

| Point | What I recall | What it means for the picture |
|---|---|---|
| The raid | Drake took the city on 9-11 February 1586 and held it until March or April (sources differ); ransom about 107,000-110,000 ducats; much of the city plundered and destroyed. How many houses burned is not confirmed | Burned districts, not a flattened city. Most houses scorched or standing |
| What burned | Most houses were timber and thatch (bohíos); a few were stone and tile. Fire took the thatch first | Thatched houses mostly gone; stone houses scorched shells |
| The cathedral | Under construction (begun about 1577). Damage in the raid is often told but **not confirmed**; Drake is said to have lodged in one of its chapels | Cathedral as a damaged building site, not the finished one |
| **The wall** | **No town wall in 1586** (checked 2026-12-03). The defence was field works: a trench line across the La Caleta neck (the Bocagrande strip) made with sand-filled wine casks, two galleys in the bay firing in support, and **El Boquerón**, a small stone fort of eight guns on the channel. The English stormed the seaward end of the trench; one galley was set alight and beached under El Boquerón; the fort's men slipped away. The stone wall came decades later (Antonelli's design after the raid) | Turn 1 shows the broken field works and the battered fort, and the new wall's trace. The stone wall rises over Acts I-IV: the hundred-year public work of `GAME_CONCEPT.md` §6 |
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
| **The cathedral** (`catedral`, `catedral_mayor`) | Under construction in 1586 | "En obra": the works state, not a ruin |
| **Wall pieces** (`muralla*`, `baluarte*`, `puerta*`, `garita`) | | The wall's own stages (trazada → acabada) |
| **Not in 1586 at all** | `boca_puente_obra` (1601), `iglesia_jesuitas` / `iglesia_compania` (Jesuits, about 1604), `palacio_inquisicion` (tribunal 1610), `castillo` (about 1657) | Hidden, their plot an empty lot, until their year (`ashes.NOT_BEFORE`; dates from memory) |
| **No ruin needed** | stalls, fountain, column, hoist, stone pile, cranes, piers, country houses and mine outside the town | As they are (stalls thinned by the recovery figure) |

**Two more sheets proposed** (the 2×2 layout is proven, so both may go at once; 300 credits, about $0.18):
- `ruinas-2`, **the 1586 field works**: a stretch of the cask trench at La Caleta, El Boquerón battered, a burnt galley beached, a heap of rubble and charred beams.
- `ruinas-3`, **the missing families**: a burnt timber warehouse frame, a burnt mill, a church shell with its front and bell gable standing, a burnt arcaded civic building.

## 4. What drives the stage (the view only reads the simulation)

The studio rule stands: the spectator view never changes game state. So:

| Building | Its stage at turn 1 | Its stage later |
|---|---|---|
| A simulated house's home (56) | From the house's debt at the start | Follows the house: cash rising for N turns moves it up one stage; bankrupt (`spectate.py` already knows "en la ruina") moves it to en ruinas, then solar |
| Background houses (about 2,000 on the real map) | A **burn map** seeded at the start: three or four fires in the town core spread over blocks; thatch burns, stone scorches; the edges are only neglected | Rebuild at a city-wide pace taken from the economy (money stock against its start), in order of distance from the Plaza Mayor |
| Landmarks | Cathedral: damaged works; others scorched or standing, by the history above | Hand-set per act |
| The wall | trazada | **Request for Workstream A:** expose the wall works' progress in `turn_log` when the wall contracts exist (`GAME_CONCEPT.md` §6). Until then, by year |

All of it is data in the map's world file (`ashes` block: burn seeds, stage thresholds, pace), so it is tuned without code.

## 5. Making the art: code first, then one test sheet

1. **Bake stages in Python, not in the canvas.** `tools/art/ashes.py` writes `<id>@<stage>.png` and their entries in `static/buildings.json`. The client picks a sprite by stage, through the manifest as now. (A canvas `filter` already failed once for the merlons; baked pixels are safe.)
2. **A roof mask per sprite**, for chamuscada. Colour cannot separate an ochre wall from a terracotta roof. Draw the mask once per sprite in code from the roof's outline (the roof is the part above the eave line, which is known per footprint), or cut it from the sheet before the magenta key. About 25 house sprites.
3. **One test sheet for the shells**, `ruinas-1`: four burnt shells (two-storey stone house, one-storey house, burnt bohío frame, warehouse), 2×2 at 4:3 on the clean reference: the only recipe that has passed. **150 credits (about $0.09).** Only after Daniel approves it: `ruinas-2` (earth bank and palisade, rubble heaps, charred beams, the cathedral as a damaged building site).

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
| 2 | `ruinas-1` test sheet (150 credits) | Daniel approves the sheet |
| 3 | Stages in the view: manifest entries, the burn map, the stage rules from the simulation's houses | QA reviewer on the standard nine views and the real map; then Daniel |
| 4 | Haze, smoke, crowd and stall scaling, title card, top bar | QA reviewer (F and G items); then Daniel |
| 5 | A soak run with the city rebuilding over the hour | Soak log |

## 8. Decisions (Daniel, 2026-12-03)

1. **The wall:** the ruins of 1586 are the field works (the cask trench at La Caleta, El Boquerón, a burnt galley), and the stone wall rises over the century. Approved ("good").
2. **Turn 1 by thirds:** one third razed (shells and lots), one third damaged (scorched or neglected), one third standing. Applies to the houses' own buildings (`REBUILDING_SYSTEM.md` §3) and to the background houses (the burn map).
3. **Shell art:** `ruinas-1` test sheet approved for spend, 150 credits ("clear yes"). `ruinas-2` (cask trench, battered fort, burnt galley hull, rubble, cathedral works) only after `ruinas-1` is approved.
4. **Rebuilding is gameplay (C):** designed in `REBUILDING_SYSTEM.md`. The view starts by inferring stages from money (B) and switches to the system's `condition` key when it exists.
