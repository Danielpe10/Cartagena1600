# Handoff, 2026-12-04: Act I "Ashes" art and the construction economy

**Written for:** the next session, on Daniel's own laptop. Read this first, then `studio/README.md` (last entries) and the three design documents below.

**Superseded 2026-12-05.** Every branch listed below has landed on `main` (pull requests 11, 22, 23, 31); `ruinas-4` was approved on 2026-12-06. Kept as the record of that day. Today's state: `WORKSTREAMS.md` §2.4 and §2.6.

## Branches (all pushed to GitHub; none merged into `main`)

| Branch | Based on | What | State |
|---|---|---|---|
| `art-ashes` | `main` (merged in after main was rewritten) | Act I art brief, `tools/art/ashes.py` (damage stages from code, `RUIN_OF`, `NOT_BEFORE`), sheets `ruinas-1..4`, design docs | Docs and specs only; nothing in the spectator view yet |
| `construction-goods` | `main` | Goods `piedra`, `cal`, `teja`; quarry, lime kiln, tile works; Governor housing buys them; whole roster spawns (`DEFAULT_COMPANIES` 49 → 57) | Reviewed and fixed (G1-G5): 144 tests pass, ontology clean, golden updated. Head `df4497b` |
| `construction-works` | `construction-goods` | `c1600/systems/obras.py`: every building takes materials and turns; `condition`/`material`; REBUILD and REPAIR verbs; 1586 start by thirds (switch `START_1586_THIRDS`, off; producers spared, step B); depot no longer discards stock; stalled works abandoned | Reviewed and fixed (W1-W6 and more): 200 tests pass, ontology clean, golden updated. Head `48a3ef4` |
| `construction-contracts` | `construction-works` | **Empty** (fast-forwarded to the fixed works head `48a3ef4`) | Start here (brief below) |

## Design documents (on `art-ashes`)

- `docs/ART_ACT1_ASHES.md`: what the view shows in 1586; stages; coverage of ruins (§3a); Daniel's decisions (§8).
- `docs/REBUILDING_SYSTEM.md`: rebuilding as gameplay (Daniel chose "C").
- `docs/CONSTRUCTION_ECONOMY_REVIEW.md`: what exists, the three goods, **§5a the contractor model Daniel chose** (maestro de obras, concierto, remate, por administración, the gremio gating who may contract, the alarife), decisions (§8).

## Art: sheets and what to do on the laptop

| Sheet | Contents | State |
|---|---|---|
| `ruinas-1` | shells: casa alta, casa baja, bohío, arched warehouse | **Approved** |
| `ruinas-2` | cask trench (La Caleta), El Boquerón battered, burnt galley, rubble | **Approved** |
| `ruinas-3` | timber frame, mill (water wheel: not used), church shell, arcaded civic shell | **Approved** |
| `ruinas-4` | mule mill (`ruina_tahona`), burnt trapiche, scaffolding (`andamio`), materials pile | Recorded and packed: **awaits Daniel's approval** |

Spend for these five tasks is in the ledger (`art_raw/ledger.json`, kept out of git; see `studio/README.md`, Hard rules).

On the laptop (the raw images are git-ignored and live only where they were downloaded):
```
git checkout art-ashes && git pull
python tools/art/art.py sync            # downloads ruinas-1..4 from their recorded URLs
python tools/art/art.py pack ruinas-1   # ...and -2, -3, -4
python tools/art/art.py approve ruinas-4   # only after Daniel says yes
python tools/art/art.py publish ruinas-1   # one sheet at a time; publish only on the laptop
```
**Not yet done for the view:** roof masks per sprite (for the scorched stage); baking stages into `static/buildings/` and the manifest; the burn map by thirds; reading `condition` from the turn log; haze, smoke, crowd and stall thinning; title card; the wall's stages from `turn_log["muralla"]` once the contracts slice writes it. Order and gates: `ART_ACT1_ASHES.md` §7.

## Open findings

From the works slice (`docs/ECON_REVIEW_FINDINGS_2026-12-01.md`, last two entries):
- Without the depot's discarded purchases the construction producers have no steady buyer; the Calera fails in every run. The contracts slice (wear, the wall) is the fix.
- The 1586 start razes the producers that rebuild the city: spare them (step B below).
- Three old money bugs: reserve purchases pay `CAMPO` even for treasury-bought stock; player building losses counted twice; `Casa.remove_building` refunds from nowhere.
- The brick recipe says 3 clay in one place and 4 in another; casas grandes need 40 brick and the depot holds 36.

**Independent code review of `construction-goods` and `construction-works`: done 2026-12-04**, by three reviewer agents. Both branches: **MERGE WITH FIXES**. The fix list (G1-G5, W1-W6) and the full reports: `docs/reviews/2026-12-04/README.md`. Fix those on each branch (tests and ontology green, golden updated with a reason) before opening their pull requests. W3 (a stall limit for works) also answers the "Calera fails" finding above while the contracts slice is built.

## The next build: `construction-contracts` (Daniel: "go")

In order, a commit after each, tests and ontology green, golden updated with a reason when it moves:
- **A. Wear.** Sound buildings become damaged over time by material (thatch fastest, stone slowest), seeded, constants in config.
- **B. Spare the producers in the 1586 start.** **Done on `construction-works`** (`90cee1f`), brought forward because the review fixes made the 1586 start deadlock without it.
- **C. The three money bugs** above, a test each.
- **Also:** tune `TOWN_DEPOT_TREASURY_SHARE` (Daniel kept 0.05 a turn; the Tejar and Calera need the new buyers first).
- **D. The wall by auction (remate).** Stretches with piedra, cal and labour; the Governor funds a `muralla` line; licensed builders `BID <obra> <price>`; lowest bid under the ceiling wins; treasury pays in instalments (named flow); no bidder means the Crown builds por administración at a higher cost. Write `turn_log["muralla"] = {"built", "total", "in_progress"}` for the view.
- **E. Maestro de obras and the concierto.** One or two builder houses in the roster with an obrador; contracts by letter (OFFER with an `obra` term, ACCEPT opens the work); advance, completion payment, penalty, unpaid balance to the debt book; por administración stays the fallback.
- **F. The builders' guild.** Gates who may contract (builder's licence through the existing licence path) and a minimum rate the Cabildo can set or break.
- **G. The alarife** (optional): a Cabildo office that fines late builders.
- At the end: `tools/works_solvency.py`, 100 turns, seeds 1700 and 42, 1586 start off and on: construction houses' and builders' cash, failures, wall stretches built, treasury, depot spend.

## Pull requests (open on GitHub; the test check runs on each)

- `art-ashes` → `main`: **open** (Daniel opened it 2026-12-04).
- `construction-goods` → `main` and `construction-works` → `construction-goods`: **reviewed and fixed; ready to open** (outcome in `docs/reviews/2026-12-04/README.md`).

## Studio files that live only on the laptop

The skill names `studio/HANDOFF_art_map.md` and `studio/crew/art_director.md`. They are not in git (not on any branch). Bring them up to date from this note and commit them.
