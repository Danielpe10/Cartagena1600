# The construction economy: review, and where lime, stone, tile and the builders' guilds fit

**Status:** review and proposal, 2026-12-03 · **Owner:** Daniel · **Asked by:** Daniel ("review this as we've planned on construction guilds and construction economy")
**State on 2026-12-07** (`WORKSTREAMS.md`): stone, lime and tile are goods (pull request 11); works take materials and time, and the wall is let by remate or built por administración (pull request 22). The maestro de obras, the concierto, the builders' guild and the alarife (E26) are not built. S1 calidad, which step 5 waits for, landed in pull request 30.
**Reads with:** `REBUILDING_SYSTEM.md` (the rebuilding system this feeds), `GAME_CONCEPT.md` §6 (the wall as a public work), `AGENT_SYSTEM_DESIGN.md` (institutions: gremio, Cabildo, licence), `ECON_REVIEW_FINDINGS_2026-12-01.md`, `SOCIETY_FAITH_INQUISITION.md` (S5 guardrails on bondage).

**Searched:** `main`, `crew`, `society-s1`, `foundation-step1-fixes`; the design documents; the three Word documents then in the root, now in `docs/archive/` (`Cartagena1600_DevArticle_Apr2026*.docx`, `cartagena_econ_analysis*.docx`). **No written plan for construction guilds was found** in any of them. If it lives elsewhere (the laptop's studio files, another conversation), this review should be checked against it.

---

## 1. What exists

| Piece | Where | What it does |
|---|---|---|
| **Timber chain** | `c1600/sim/resources.py` | `timber_log` → `cut_timber` (aserradero) |
| **Brick chain** | `c1600/sim/resources.py`, `fired_brick` recipe | `clay` → `fired_brick`, 3 clay to 1 brick (horno de ladrillo) |
| Town backstops | `c1600/sim/config.py` 250-254 | Small regen of logs, lumber, clay, brick so the chains never run dry |
| **The Governor builds housing from materials** | `c1600/buildings/housing.py`, `config.GOV_HOUSING_MATERIAL_COSTS` | Three tiers (casas comunes, mesones, casas grandes) each buy cut_timber and fired_brick on the market. **The only real consumer of construction goods today** |
| Private buildings | `c1600/sim/config.py` 904-911, `c1600/houses/casa.py` 134-181 | Farm 150, mill 350, workshop 500, bodega 250 PoE, flat gold, **instant**, no materials ("phased construction later"). Demolition refunds a share |
| Builders' pay | `config.PAY_STRATUM["construction"] = "middle"` | Construction money goes to the middle stratum as "masons, carpenters, shipwrights": a payment, not a business |
| Guilds | `c1600/systems/gremios.py`, verbs `GREMIO`, `JOIN`, `LEAVE`; Cabildo `BREAK` | A **guild of one good**: makers set a floor price and share the market by standing. Breaches fined |
| Planned archetype | Dev article v2 (Apr 2026) | **"Constructor Real"**: one sawmill and one brickyard, "housing construction supply; Governor relations path". Not built |
| Planned institution | `GAME_CONCEPT.md` §4, §6 | Act I: "contracts for the walls". Houses sell stone, lime, food and labour to the wall; the wall tax is a Cabildo vote |

## 2. What is missing

1. **No stone, lime or roof tile.** A colonial stone house (and the wall) is coral stone laid in lime mortar under a tile roof. Brick and timber alone make a different city.
2. **Builders are not actors.** Nobody sells building work. Construction money falls into a stratum, so there is no house that profits from the rebuilding, no guild of builders, no contract to win or lose.
3. **Private building ignores materials.** Only the Governor's housing buys timber and brick; a house's workshop appears for gold alone. Rebuilding (`REBUILDING_SYSTEM.md`) needs materials, or the construction chains stay a Governor-only side show.
4. **Building is instant.** No works in progress, so no "en obra" to see and no time at risk.

## 3. The history (from memory; the historian role checks before any of it is shown)

- Cartagena's stone is **coral stone** (piedra coralina), quarried on the islands of the bay (Tierrabomba is the name usually given).
- **Lime** was made by burning coral and shell in lime kilns (hornos de cal). So **one raw material feeds both stone and lime.**
- **Tile and brick** came from local tile works (tejares), from the same clay.
- The trades: the **alarife** or maestro de obras (master builder, often the city's own), **canteros** (stonecutters; the view already has two, at the Boca del Puente), **albañiles** (masons), **carpinteros**. In Spanish towns these were gremios with ordinances and an examination for the rank of maestro.
- **The great works were built largely by enslaved and forced labour.** That falls under the S5 guardrails ("people, never inventory"): the model below sells **work** (jornadas), never people, and the chronicle's wording follows S5.

## 4. Three options for the goods

| Option | Goods | New buildings | Effect |
|---|---|---|---|
| **A. None** | Stone house = more brick and timber | none | Unblocks rebuilding at once; the city's look and its history drift apart (a stone city built of brick) |
| **B. Three goods, two chains** (recommended) | `piedra` (coral stone, raw), `cal` (lime), `teja` (roof tile) | **cantera** (quarry: piedra), **calera** (lime kiln: piedra → cal), **tejar** (tile works: clay → teja) | One raw feeds stone and lime; clay is shared by brick and tile, so builders compete for it. Small, closed, period |
| C. Many goods | B plus sand, iron fittings, glass… | more | Detail nobody sees on screen |

**Recipes (suggested, to be balanced):**

| Good | Inputs | Building | Notes |
|---|---|---|---|
| `piedra` | none (raw) | cantera, on the islands: needs a boat or a road | Heavy: cost of carriage is the point |
| `cal` | 2 piedra | calera | Wood fuel could be a second input later |
| `teja` | 2 clay | tejar | Same clay as brick |

**What uses them:**

| Work | Thatch | Timber | Stone |
|---|---|---|---|
| A house or workshop (`REBUILDING_SYSTEM.md`) | cut_timber (little) | cut_timber, teja | piedra, cal, teja, cut_timber |
| Governor's housing tiers | as today (timber, brick) | | casas grandes add teja |
| **The wall** (Act I on) | | | piedra and cal, **in great amounts**, every turn, for a century |

The wall is the reason B is worth it: **private rebuilding and the public wall bid for the same stone and lime.** When the Cabildo votes the wall tax, stone prices rise and private rebuilding slows; quarry owners grow rich. That is the Act I story, made by the market.

## 5a. Historical check: a contractor, or a market in days of work? (2026-12-03)

Daniel asked whether selling days of work makes historical sense, or whether builders should be a contracting business.

**What the sources show** (searched 2026-12-03; nothing found for Cartagena itself in the 16th-17th centuries, so this leans on Lima, Seville and New Granada):
- In Lima, the cabildo did not have its own alarifes build public works: works went to **remate**, a public auction announced by the town crier (pregón). The **alarife** was a yearly city appointment, and holding it was compatible with running a masonry business ([Laboratorio de Arte, Univ. de Sevilla](https://revistascientificas.us.es/index.php/LAB-ARTE/article/download/18376/16003/69540)).
- Masons' and carpenters' guilds with ordinances existed in 17th-century Seville ([BSAA, Univ. de Valladolid](https://uvadoc.uva.es/bitstream/handle/10324/10069/BSAA-2001-67-SobreGremiosAlba%c3%b1ileriaCarpinteria.pdf?sequence=1)).
- In the Nuevo Reino de Granada, works were contracted out to a small number of masons, alarifes and carpenters ([Dialnet](https://dialnet.unirioja.es/descarga/articulo/7501325.pdf)).
- Cartagena's fortification workers and their pay are studied for the 18th century; the first defensive works date from Antonelli's arrival about 1586 ([Dialnet](https://dialnet.unirioja.es/descarga/articulo/8917182.pdf)).

**From memory, not checked:** private works were let by a notarised contract (*concierto*) with a maestro: price, materials, deadline, penalty; the maestro paid his oficiales and peones a daily wage (*jornal*); owners hired out enslaved workers by the day.

**Verdict: the business is the contractor, not a market in days.** Day wages existed, but inside the contractor's crew, not as a good anyone bought on the plaza. A market in jornadas would reuse code but reads wrong and loses the drama: late works, cost overruns, a builder who takes the advance and fails, an auction rigged by the guild.

**The contractor model (replaces the `jornada` proposal):**

| Piece | In play | Reuses |
|---|---|---|
| **Maestro de obras** (a builder house) | A house with an *obrador* (yard, tools, crew). Its crew is paid wages through the ledger (the construction stratum) | Buildings, workers, `PAY_STRATUM["construction"]` |
| **Concierto** (private works) | An owner and a builder agree: building, material, price, turns, advance. The builder buys the materials and pays the crew each turn; finishes on time or pays a penalty | `OFFER`/`ACCEPT` letters with an `obra` term; the debt book (`politics.DebtBook`) for the advance and any default; the Governor's cases for disputes |
| **Remate** (public works) | The Governor or the Cabildo cries a work (a stretch of wall, a housing block); builders bid; the lowest sound bid wins | New verb `BID <obra> <price>`; award by the Governor or a Cabildo vote |
| **Por administración** (no contractor) | An owner builds with hired hands: slower and dearer. The fallback for rule-driven houses and for poor owners | Today's instant build, given time and materials |
| **Gremio de albañiles y carpinteros** | Controls **who may take a contract** (the examined maestro, a gate like a licence) and lobbies for a minimum rate (*arancel*) that the Cabildo sets or breaks | Licence gates (`GRANT`/`REVOKE`), Cabildo `TASA` and `BREAK` |
| **The alarife** | A Cabildo office a house can hold: inspects works and fines bad ones. Worth Mando | Cabildo seats and offices |

**Cost against the `jornada` idea:** this needs one new object, a book of works (contract, progress, payments), saved with the world. The guild here gates entry instead of setting a market floor, so `c1600/systems/gremios.py` is extended, not reused as it is. In return it fits the history, the Constructor Real archetype, and the wall contracts of `GAME_CONCEPT.md` §6.

## 5. First proposal: builders sell days of work (superseded by 5a)

Today the work of building is a payment to a stratum. To make builders a trade that houses can enter, profit from and organise, **sell building work as a good**:

- New good **`jornada`** (a day of skilled building work), made by a new building, the **obrador** (builder's yard), from workers and no inputs. Sold on the market like any good.
- Rebuilding and the wall **buy jornadas** with their materials. A house with no obrador buys them; a house with one can build cheaper for itself and sell the rest.
- **The guild needs no new code:** `c1600/systems/gremios.py` already lets makers of a good set a floor. A **gremio de albañiles** is a gremio on `jornada`: a floor on the day rate, members share the work by standing, the Cabildo can break it with `BREAK`, and a `TASA` caps the rate. All the existing verbs, gates and fines apply.
- **The wall contract** (`GAME_CONCEPT.md` §6) becomes an *asiento*: the city buys a fixed amount of piedra, cal and jornadas per turn at a price; houses bid. A builders' gremio can hold the price up; the Governor and the Cabildo want it down. The Constructor Real archetype is the house built to win it.
- **Maestros** (the foundation plan's "quality of goods, maestros"): later, an examined maestro's obrador makes better work (stone that lasts), the guild controls the exam. Not in the first cut.

S5 note: a jornada is the builder house's work sold at a price. Who does the work inside the house is the S5 system's business (upkeep set by the house); the good itself is never a person.

## 6. Effects on the economy (check with the golden run before merging)

- **More demand inside the city.** `ECON_REVIEW_FINDINGS` found the city wants more than it can pay for and money leaving the loop. Building materials and jornadas are bought from local houses and paid as local wages: money stays in.
- **A 1586 start is a demand shock.** Every razed building wants materials at once while every house is broke. Expect stone, lime and tile prices to spike in the first turns. Backstops (town regen, as for brick today) and the debt book carry it; the golden run tells us how much.
- **New goods need era tags** (`resources.GOOD_ERA_FROM`): all three exist from 1586. The 1586 start itself still needs an era rule (`GAME_CONCEPT.md` §13).
- **Every flow through the ledger**: quarry and kiln wages by `WAGE_STRATUM_BY_BUILDING`, sales through the market, the wall contract paid from the treasury to the builder houses (a named flow).

## 7. Order

| Step | What | Waits for |
|---|---|---|
| 1 | Rebuilding R1 (`REBUILDING_SYSTEM.md`) with option A materials (brick, timber) | Registry decision |
| 2 | Goods B: piedra, cal, teja; cantera, calera, tejar; era tags; backstops; golden run updated with the reason | Economy line, step 1 |
| 3 | Works for every building (materials and turns); the maestro de obras, the concierto and por administración (§5a); the gremio gating who may contract | Step 2; Daniel's choice on §5a |
| 4 | Wall contract (asiento) as a system: Cabildo vote on the wall tax, bids, progress written to `turn_log` (the art's request in `WORKSTREAM_ART.md` §12) | Step 3; the registry |
| 5 | Maestros and quality | `society-s1` calidad merged |

## 8. Decisions (Daniel, 2026-12-03)

1. **Goods: B, all three** (piedra, cal, teja). Go ahead: being built on branch `construction-goods`.
2. **Builders as actors: yes, with a historical review.** Done in §5a: **Daniel chose the contractor model (2026-12-03):** maestro de obras, concierto, remate, por administración, the gremio gating who may contract, the alarife. The `jornada` market (§5) is dropped.
3. **Every building takes materials and time**, not only rebuilding: new buildings, rebuilding and repair all go through works with materials and turns (by contract or por administración).
4. **No earlier written plan** for construction guilds survives; this document is the plan.
