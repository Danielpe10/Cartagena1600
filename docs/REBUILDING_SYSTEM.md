# Reconstrucción: rebuilding the city as gameplay (system design)

**Status:** design, 2026-12-03; nothing built · **Owner:** Daniel · **Decided:** Daniel chose "C" on 2026-12-03: rebuilding is a decision for houses and for the player, not scenery.
**State on 2026-12-07** (`WORKSTREAMS.md`): R1 and R2 are built and on `main` (pull request 22): the book of works, REBUILD and REPAIR, the start by thirds behind `START_1586_THIRDS`. R3 and R4 are not built. The line above is the header as first written.
**Reads with:** `GAME_CONCEPT.md` (§2 the frame, §4 Act I, §5 the ledgers, §6 the walls), `FOUNDATION_PLAN.md` (step 2, the registry), `ART_ACT1_ASHES.md` (what the view draws from this system).
**Belongs to:** the simulation line (Workstream A owns `c1600/sim/engine.py`, `c1600/orders/agent_actions.py`, `c1600/sim/config.py`, `c1600/buildings/`). The art line only reads what this system writes to `turn_log`.

## 1. The choice it adds

> **The player must choose between rebuilding in stone now, which locks up cash but survives fire and the 1697 sack and earns honour, and keeping the cash to trade, pay the ransom debts or rebuild cheaply in thatch, which earns now and can be lost.**

That is the question `GAME_CONCEPT.md` §2 puts at the centre of the century ("what to turn money into before the sails appear"), made concrete in the first act. Both sides cost something, so it passes the definition-of-done sentence the concept asks of every system.

## 2. State

Each building a house owns gains three fields:

| Field | Values | Meaning |
|---|---|---|
| `condition` | `razed` · `damaged` · `sound` | What the fire left, or what neglect and later disasters do |
| `material` | `thatch` · `timber` · `stone` | What it is built of; decides cost, time and what survives |
| `works` | `None` or `{to_material, turns_left, paid}` | A rebuild in progress |

The city keeps one figure: `rebuilt_share` (sound buildings / all buildings), read by the view for the haze and the top bar.

## 3. The 1586 start (Daniel, 2026-12-03: by thirds)

At the start of the 1586 scenario every building is drawn into one of three equal parts, seeded:

| Third | Condition | Weighting |
|---|---|---|
| Razed | `razed` | Thatch and timber in the town core most likely |
| Damaged | `damaged` | |
| Standing | `sound` | Stone buildings and the edges of town most likely |

Material at the start: mostly thatch and timber, a few stone houses round the Plaza Mayor (the history in `ART_ACT1_ASHES.md` §2; how many burned is not confirmed).

## 4. What condition does

| Condition | Production (farm, mill, workshop, bodega) | Housing | Shown as (view) |
|---|---|---|---|
| `razed` | 0: nothing is made there | none | en ruinas, then solar after N turns |
| `damaged` | `REBUILD_DAMAGED_OUTPUT` (suggested 0.6) | half | chamuscada or descuidada |
| `sound` | 1.0 | full | en pie in its material |
| works under way | as before the works | as before | en obra |

All factors are constants in `c1600/sim/config.py`, none in the module.

## 5. The verb

```
REBUILD <building> <thatch|timber|stone>
```

| | Thatch | Timber | Stone (and tile) |
|---|---|---|---|
| Cost (per footprint tile, suggested) | low | middle | high |
| Materials bought on the market | cut_timber (little) | cut_timber | fired_brick, cut_timber; lime and stone if added (§9) |
| Labour | wages to the construction stratum (middle; ruling E34, corrected 2026-12-07: this cell first said the poor stratum) | the same, more | the same, most |
| Turns | 1 | 2 | 4 |
| Fire | burns, can spread to its neighbours | burns | scorches only (`damaged`) |
| The 1697 sack | lost | lost | survives |
| Honra | none | none | yes on a plaza or main street |

- Paid over the works' turns through the ledger: materials to their sellers, wages to `ledger.household("poor")`. **No money to nobody.**
- Gates (the same for agents, the rules and the player): the house owns the building; it is not `sound` in that material already; one works per building; the first turn's payment is affordable.
- A house may also `REPAIR <building>`: `damaged` to `sound` in the same material, cheap and quick. Without it a `damaged` building can be left as it is; it does not decay on its own (kept simple; decay can come later).

**Rule-driven houses** decide with a plain rule: repair what produces first, rebuild in thatch when poor, in stone when cash covers N turns of costs. **Agents** see their buildings' condition and the three options with costs in their briefing tab. **The player's desk** shows the same.

## 6. Why it helps the economy

`docs/ECON_REVIEW_FINDINGS_2026-12-01.md`: the city wants more goods than it can pay for, and money leaves the loop. Rebuilding is **demand inside the city**: brick, timber and wages paid to local sellers and households. The Governor already builds housing from `cut_timber` and `fired_brick` (`c1600/buildings/housing.py`), so the goods and their chains exist. The wall contracts (Act I, `GAME_CONCEPT.md` §6) will compete for the same materials: private rebuilding and the public wall bid against each other, which is a story by itself.

## 7. What it writes to `turn_log`

| Key | Content | Read by |
|---|---|---|
| `agents[].buildings[].condition`, `.material`, `.works` | as §2 | the view (stage per building), the briefing, the desk |
| `city.rebuilt_share` | 0..1 | the view (haze, top bar), the chronicle |
| `events` of kind `rebuilt`, `razed`, `fire` | which house, which building | ticker, chronicle ("Casa Aguirre levanta su casa de piedra") |

Additive only: no existing key changes (the art contract in `WORKSTREAM_ART.md` §3).

## 8. Tests (definition of done)

- Money moves only through named flows (the existing test, with rebuilding on).
- Same seed, same run, with the system on.
- **The golden run unchanged with the system off.** With it on, the golden file updated in the same pull request, with the reason.
- The 1586 start gives thirds within one building of a third each, for two seeds.
- A razed workshop makes nothing; a repaired one makes its full amount on the next turn.
- A stone building survives the sack event; a thatch one does not.
- The briefing tab stays inside its token budget.
- **A playtest:** someone plays 20 turns of the seat and rebuilds one building (the concept's §11 request).

## 9. Open

1. **Lime, stone and roof tile** are not goods today: reviewed in `CONSTRUCTION_ECONOMY_REVIEW.md` (recommended: piedra, cal, teja, and building work sold as a good so a builders' gremio works through `c1600/systems/gremios.py`). Stone building can use `fired_brick` and `cut_timber` alone (simplest), or add lime (`cal`, from coral and shell burned in kilns, which is period) and tile (`teja`, from clay). Adding goods moves the economy: a decision for the simulation line.
2. **Fire as a recurring event** (thatch towns burned often): in the first cut only the 1586 start and the sack; recurring fire later.
3. **Hurricanes** damage timber and thatch: later.
4. **Ownership of background houses.** About 2,000 houses on the real map belong to no simulated house. The view rebuilds those by the city's `rebuilt_share`, in order of distance from the Plaza Mayor; only the houses' own buildings follow this system.

## 10. Order and size

| Step | What | Size |
|---|---|---|
| R1 | State and start: the three fields, the 1586 thirds, `condition` cuts output, the log keys | Small-medium |
| R2 | `REBUILD` and `REPAIR` for rule-driven houses and agents: gates, costs through the ledger, the briefing tab | Medium |
| R3 | The sack and fire events read `material` | Small |
| R4 | The player's desk shows it (H1 console first, H5 page later) | Small |

**Where it sits in the foundation plan.** It is a new system with a verb, state, a briefing tab and log keys: exactly what step 2's registry is for. Built before the registry, it edits `c1600/sim/engine.py`, `c1600/orders/agent_actions.py` and `c1600/sim/config.py`, the files other sessions are editing now. **Recommended:** build it as the first new system on the registry, or right after `c1600/systems/gremios.py` is moved as the pattern. If it is wanted sooner, R1 alone is small enough to go in first and be moved later.

The view does not wait: until R1 exists it infers a house's stage from its money (`ART_ACT1_ASHES.md` §4, option B), and switches to `condition` when the key appears in the log.
