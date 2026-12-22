# Studio QA: the street trades in blocks (Vista 3D, plan E)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`). Branch `vista-3d-i` at `b104339`, plus the uncommitted trades work in `static/vista3d/main.js` and `studio/voxels.json`.*

*What I reviewed:*
- *Code: the `rod` … `flatbasket` carries in `makeFigure`, `makeCart`, the cart in `spawnAnimals`, `cartStep`, `tradesOn`, `spawnTrades` and `updateTrades`.*
- *Data: the `trades` block, the ten new `people` looks, and `concept_trades.approved_for`.*
- *The reference: `logs/trades/concept_trades.jpg` and Daniel's fixes.*

*Pictures:*
- *I looked at all 13 of the builder's pictures in `logs/trades/pics/`. They were taken at 19:00:23–32, after the last save at 19:00:08. The server on port 5003 serves this `main.js` byte for byte (same md5).*
- *I took my own on that server, with a copy of `main.js` that exposes a few of its variables, in this browser only (`logs/trades/qa/main_qa.js`). The scripts are `logs/trades/qa/probe.mjs`, `probe2.mjs`, `live.mjs`, `shots.mjs` and `mid.mjs`. The numbers are in `logs/trades/qa/probe.json` and `live.txt`, the pictures in `logs/trades/qa/shots/`.*

*Nothing was fixed.*

**VERDICT: AMBER: SHIP WITH FIXES (1–4 must, 5–9 should).**
- **What works:**
  - All four of Daniel's fixes are in:
    - the crier is faceless, in purple with his wide hat;
    - the cart's wheels are solid, a disc of planks round its hub, with a seam that shows it turning;
    - the fruit and bread stalls are kept by women in the line-up's two women's colours (`like: mujer_ocre / mujer_salvia`);
    - the net is a bell of strands from the fist, weighted at the hem: a cone, not a cage (`qa/shots/net_side.jpg`).
  - Sizes come from the 0.9 person, not the picture.
  - The fisherman faces the water and his basket stands on the quay.
  - The crier and drummer walk plaza, palace, market with the drummer on the crier's track and at his side when he reads (`live.txt`). At mid distance the pair reads (`qa/shots/mid_crier.jpg`).
  - Everyone goes in out of market hours, and `?trades=0` takes all of it away, the cart too.
- **Fixes 1–4 (must):** two people drawn inside each other, a drummer inside a tree, a stall keeper inside a stack of barrels, and the bread woman on the plaza paving against Daniel's fix.
- **Fixes 5–9 (should):** the ox-cart's path and size, the keepers' read at the stall, the cloth seller's rod, the crier's first stop under a tree.
- **Fixes 10–14 (minor).**

## Each trade against the approved picture
| Trade | Result |
|---|---|
| Fruit and bread seller (`vendedora_ocre` and `vendedora_salvia`) | PASS on the look (Daniel's fix). Reading as a keeper: weak, fix 6. |
| Portal seller (`vendedor`) | **FAIL.** He stands in a stack of barrels, fix 3. |
| Cloth seller (`panero`) | Colours PASS (green, cap). The concept's action is lost: he holds the rod in the air beside the stall, not along the cloth (fix 7). |
| Crier (`pregonero`) | PASS on the look: faceless, purple, hat, the paper held up in both hands while he reads. **FAIL** where he stands, fixes 1 and 8. |
| Drummer (`tambor`) | PASS on the look: red, drum on a strap, a stick in each hand. **FAIL** where he starts, fix 2. |
| Ox-cart (`carreta`, `carretero`) | Wheels PASS (`qa/shots/cart_side.jpg`). Carter in grey with his goad: PASS. Oxen too small and headless, and the path faults, fix 5. |
| Fisherman (`pescador`) | PASS. Bare chest, blue drawers, the net a cone (Daniel's fix), the basket of fish at his feet, facing the water. See note 14. |
| Fish seller (`pescadero`) | PASS. Blue shirt, a board of silver fish in front of him, a fish hung from his hand and held up now and then. Nothing meets the board (`probe.json`: all six board points clear). |
| Bread woman (`casabera`) | PASS on the look: orange, flat basket of cassava on her head, one hand steadying it. **FAIL** against Daniel's fix, fix 4. |

## Checklist (as it applies to the trades)
- **E2 / A6 (nothing floats, sinks, clips, or stands where it should not): FAIL.**
  - Fixes 1, 2, 3 and 5.
  - Nobody floats or sinks: every figure stands at y 0, and the cart's wheels and hooves touch the ground.
  - Nobody stands on water.
- **E1 (scale): PASS for the people. FAIL for the oxen**, fix 5.
- **E3 (in front of or behind): FAIL**, fix 8: the crier at his first stop is behind a tree crown from the stream camera.
- **F2, F3: PASS.**
- **Night: PASS.**
  - At `day=0.78` and `day=0.95` all 21 trades are in.
  - The cart is hidden at 0.95 but still out at 0.78: note 12.
- **Rain: PASS with a note.** At `rain=1`, 13 of 21 are in, by the crowd's rule (note 12).
- **Toggles:**
  - **PASS:** `?trades=0` takes away all 21 trades and the cart; `?animals=0` keeps the trades and the cart alone.
  - **Note 13:** the cart changes where every animal stands.

## Fixes
**1. (must) The crier and the second bread woman start inside each other.**
- **Why:** `spawnTrades` puts the crier on `stop('plaza')`. The bread round is `['market', 'plaza'].map(stop)`, so `casabera1` (k = 1) starts on `round[1]`, the same tile. Both stand at (117.5, 291.5) (`probe.json`).
- **What shows:** `qa/shots/crier_stream.jpg`, by the tree: one figure with an orange skirt and purple sleeves, the crier's purple hat sticking up through the bread basket. It is also in the builder's own `wide_plaza.jpg`, top left by the tree. With `move=0` they stay merged. With the page moving they part after 2 s, but every load starts with them merged.
- **Fix:**
  - start the bread women on a `nearWalk` tile of their round point, not on the point itself;
  - or keep every trade at least one tile from any other at spawn (a set of taken tiles in `spawnTrades`).

**2. (must) The drummer starts inside the ceiba.**
- **Why:** he is placed at `cr.z + behind` with no check: (117.5, 292.4). That tile is the `ceiba` placement (`walk` 0, `tileAt` 2), under its crown (crown at 2.25).
- **What shows:**
  - the builder's `tambor.jpg`: nothing but the crown and the trunk, the drummer behind the trunk;
  - my `qa/shots/crier_front.jpg`: the trunk between him and the crier.
- **Moving or not:** with the page moving he walks out to the crier's side within a frame or two. With `move=0` he stays in the tree.
- **Fix:** put him where he stands while the crier reads (the crier's side, `beside`), tested with `clearWalk` and free of tree crowns. Try the other side, then behind, and if none is clear leave him on the crier's tile offset by 0.3.

**3. (must) The portal seller stands in a stack of barrels.**
- **Why:** the keeper's spot (`p.c + p.w - e + out`, or the mirror) is never tested. Keeper ⚒4 stands at (130.1, 289.58), on the `barriles` placement (`tileAt` 2, not walkable). Five barrel boxes cut through his body (`probe.json` → `body`).
- **What shows:** the builder's `vendedor.jpg`, where the barrels are pressed into his chest and legs.
- **Fix:**
  - test the spot (`clearWalk` at its tile, and no box below 0.85 within 0.15 of it);
  - if it fails, take the other side of the stall;
  - if both fail, put the keeper behind the counter or leave that stall without one.

**4. (must) The bread woman works the Plaza Mayor's paving, which Daniel's fix ruled out.**
- **The fix** (`concept_trades.approved_for`): "Not the back row's place on the plaza paving (they work on the quay and in the streets)". The back row is the cart, the carter, the fisherman and the bread woman.
- **What the code does:** `bread.round` is `market` and `plaza`, and her stops are `nearWalk(…, 8)` round them. In `live.txt` the two bread women are on PLAZA (6) or MARKET (7) tiles for most of the 80 s. `casabera1` crosses the Plaza Mayor (117–131, 287–291) and `casabera0` crosses the plaza paving at 148.5, 266–280.
- **The cart:** it also halts on the market square's paving (its market end, (149, 259), is a MARKET tile, `qa/shots/mid_cart.jpg`).
- **Fix:**
  - make her round the streets round the market and the plaza: STREET tiles (1) within 8 of each, with `clearWalk`;
  - for the cart, halt on the street at the market's edge, or ask Daniel whether the market square counts as "plaza paving".

**5. (should) The ox-cart drives through what stands in the street, turns on the spot, and its oxen are too small.**
- **What I did:** I drove its round trip off-line in the page with `cartStep` itself (`probe.mjs`): quay (169, 281) to market (149, 259) and back, 2,025 steps, 10 points of its outline each step.
- **What it hits:**
  - **Clutter:** 898 of 20,250 outline points are on cluttered tiles (crates, stalls, trees). `cartStep` follows `findPath` over `walk`, and the cart is 1 wide and 2.6 long, but only its middle is on the path.
  - **A palm:** 236 points are on unwalkable ground and 8 cut a trunk box, all at the `palma` at (149, 282). The cart's side passes through that palm's trunk (`qa/shots/mid_cart.jpg`, the rear wheel against the palm).
  - **People:** the crowd's paths do not know the cart, so walkers pass through the team. The cart does not stop for them.
- **How it turns:**
  - At each end it turns 180° about its middle (`rot` −3.14 → 0 at the market, `live.txt` 66–70 s). A 2.6-long rigid team spins like a turntable, sweeping 1.3 tiles round it, at a halt chosen only for a 3×3 clear square.
  - On the first tiles of each leg it slides sideways while it turns, because it moves toward the path tile at full speed while facing the old way.
- **The oxen:** the hump is at 0.62 and the back at 0.56 against the 0.9 carter, about two thirds of his height. A criollo ox stands at 80–90% of a man. The head (0.18 high, y 0.38–0.56, z 0.3–0.5) is mostly inside the body, so from the side each ox is a box on legs with two white pegs (`qa/shots/cart_side.jpg`). The concept's oxen reach the carter's shoulder, with a head held forward under the yoke.
- **Fix:**
  - steer the cart only over tiles that are `clearWalk` with a clear tile on each side (a cart mask: `walk` and not cluttered, eroded by one tile), and choose its ends on that mask;
  - at an end, turn in a loop (three or four tiles round a block) or back the team round in two moves, not a pivot;
  - slow to a walk while |turn| > 0.5 rad;
  - stop the cart while a walker is within 0.6 of its front;
  - oxen about 1.25× (back about 0.72), the head as a block ahead of the chest (z 0.45–0.65, y 0.45–0.62) with the horns on top of it;
  - drop the pole to meet the yoke: the pole's top is at 0.47 and the yoke's bottom at 0.60, a 0.13 gap.

**6. (should) The stall keepers read as shoppers, not keepers.**
- **What the code does:** the builder moved each keeper out beside the counter's end (`stand.out` 0.22), facing the street, because behind the counter the awning hid them (`spawnTrades` comment).
- **What shows:**
  - `qa/shots/keeper_front.jpg`: two women in the aisle between two stalls, hands held forward over nothing;
  - `qa/shots/mid_plaza_t0.jpg` and the builder's `wide_plaza.jpg`: a figure next to a stall, like every customer.
  - Only the raised calling arm, every 5–12 s, says "seller".
- **Fix:**
  - turn the keeper to face along the counter (about ±π/2 from the street) with both hands on its top, so she is plainly behind her own wares from any side;
  - or stand her at the counter's front corner inside the post line, with the front valance kept above her head (its bottom is at 1.1, her head at 0.9, so only the camera angle hides her).
  - Either way the "call" pose's resting hands (−0.55) should land on the counter, not in the air.

**7. (should) The cloth seller measures the air.**
- **The concept's read** is the rod drawn along blue cloth on the table.
- **What the code does:**
  - he stands beside the counter, facing the street, with the rod at 0.55 across his belly (`qa/shots/panero_front.jpg`);
  - the cloth is the stall's generic wares (three blocks), behind and to his side;
  - the rod's end comes within 0.05 of the stall's front post on every stroke (the builder's `panero.jpg`: the rod meets the post).
- **Fix:**
  - face him along the counter as in fix 6, with the rod lying on the counter top (y about 0.40) over the wares;
  - give a `tela` stall one long bolt laid along the counter (one colour, blue as in the concept) for the rod to run along.

**8. (should) The crier's first stop is behind a tree crown from the stream camera.**
- **Why:** `stop()` tests `clearWalk` at the tile, which keeps him off the ceiba's own tile but not out from under the crown's line of sight. The crier at (117.5, 291.5) stands just north of the ceiba (117, 292).
- **What shows:** the builder's `pregonero.jpg` is the crown and nothing else. In `mid_plaza_t0.jpg` only his hat shows past the drummer.
- **Fix:** for each stop, reject a tile with any tree crown (a `dynBoxes` box above 0.8) within 1.5 tiles on the camera's side (`VIEW_DIR`); search outward as now.

**9. (should) The builder's placement probe could not see trees.**
- **Why:** `window.__trades().over` uses `standsAt`, which reads `boxes` only. Trees and ships are in `dynBoxes`. Faults 2 and 8 therefore printed `over: 0` in `where.mjs`.
- **Fix:** in the probe, also report the top of any `dynBoxes` box over the spot (as my `probe.mjs` does with `crownOver`), and the spot's `walk` value.

**10. (minor) The trades draw from the crowd's random numbers.**
- **Why:** the `call`, `fish` and `bread` branches of `updateTrades` use `rand()`, the crowd's seeded draw, on wall-clock timers. This is the fault fixed for the animals (animals note, fix 8): the crowd's walks now depend on the frame rate and on `?trades=`.
- **Fix:** give the trades their own draw (`rng(1600)`, reset in `spawnTrades`).

**11. (minor) With `move=0` the crier holds up empty hands after his first 18 s.**
- **Why:** when `now` passes `a.wait` and nothing moves him, `reading` turns false: the paper is shrunk to nothing but both arms stay at −1.9 (only `moveActor` resets them, and it does not run). The drummer goes on beating at the walking rate beside him.
- **Fix:** when `!MOVE`, treat the crier as reading until he moves (`reading = !a.path.length && (now < a.wait || !MOVE)`). Or reset his arms to the hanging pose whenever he is not reading.

**12. (minor) Hours and rain are not one rule for the whole trade.**
- **The cart's hours:** the cart goes in by the animals' night (`DAYP` > 0.84), the others by the trades' `hours` (0.72). From 0.72 to 0.84 the cart still hauls to an empty market.
- **The cart at night:** it vanishes where it stands, mid-street, and reappears there in the morning.
- **Rain:** the keepers, the crier and the drummer go in each by their own salt (`updatePeople`). The drummer can go on drumming beside a crier who has gone in, and the fisherman can go in while the fish seller stays.
- **Fix:**
  - put the cart's `hidden` on `TR.hours` with the same spread, and let it finish its leg before it goes;
  - send the crier and the drummer in together (the drummer takes `lead.in`).

**13. (minor) The cart moves every animal.**
- **Why:** `spawnAnimals` draws the cart's halts from `brand` before any animal (up to 120 `nearWalk` calls of 40 draws). So with trades on, every dog, hen and pig stands somewhere other than where the animals review placed and checked them. `?trades=0` and `?trades=1` give two different animal layouts.
- **Fix:** draw the cart's halts from their own `rng`, or after the animals.

**14. (minor) The net reads as cloth.**
- **What the code builds:** the ten strands are 0.085 h wide with no gaps at the fist, so the bell is solid. Close up it reads as a lampshade or a grass skirt (`qa/shots/net_side.jpg`). At the stream's height it is a white cone at his side (`wide_quay.jpg`).
- **It is a cone, so Daniel's fix holds.**
- **Fix:** eight strands of 0.04 h with ground showing between them, and a darker hem ring, so it reads as mesh.

## Observations
- **At the stream's height (`wide_city.jpg`) the tools do not read.** Only the colours do: the crier's purple, the drummer's red, the bread woman's orange with a pale square on her head. The cart reads by its shape (`qa/shots/mid_cart.jpg`). The fisherman and fish seller read as people on the quay.
  - This is the same for the whole crowd at that distance, and the concept's sizes were ruled out, so it is not a fault.
  - The crier would gain most from his paper being a larger white sheet. A sound already exists for him (`SOUND_NAME.cry`, "pregón").
- **The fisherman never casts.** He holds the net and it sways. A throw every minute or so (the arm up, the cone opening, a splash ring on the water) would make him the quay's moving point.
- **The crier walks through stall tiles** on his way to the market (`live.txt`, 76–78 s: `!K` at (146.5, 259.0)). This is `findPath` over `walk`, the same as the crowd, so it is not new, but the drummer follows him through.
- **Frame cost:** not measured. There are 21 more actors in the people mesh and one more beast of about 90 parts, which is small against the crowd and the animals.

## Re-check, 2026-12-21 (same evening)
*What I checked:*
- *The code: the changed `makeFigure` carries (`rod`, `net`), `makeCart`, `crowned`, `nearest`, `cartWay`, `cartStep`, the cart in `spawnAnimals` and `updateAnimals`, `spawnTrades` and `updateTrades`.*
- *The server on port 5003 serves this `main.js` byte for byte (md5 `21408dae…`).*
- *The builder's 15 new pictures in `logs/trades/pics/`, taken at 19:18:08–19, after the last save at 19:17:55.*

*My own runs, on a fresh copy of `main.js` with the same exposing line:*
- *`probe_recheck.mjs` (placements, and the cart driven off-line for two round trips) → `probe_recheck.json`;*
- *`cart_recheck.mjs` (where the cart's outline meets the city);*
- *`cart_live.mjs` (pictures in `shots2/`);*
- *`parts_recheck.mjs` (every box of every trade's figure against the city's boxes);*
- *`recheck_modes.mjs` (hours, rain, toggles, animal layout);*
- *`live_recheck.mjs` → `live_recheck.txt` (120 s with the page moving).*

**VERDICT: AMBER: SHIP WITH FIXES (R1 must, R2 should).**
- Twelve of the fourteen findings hold, and all four musts are fixed.
- **Still open:**
  - R1: the cart now drives through the market's pillory and hoist on every leg;
  - R2: the cloth seller's rod and cloth cut through the stall's post and hang off the counter.

| Fix | Result |
|---|---|
| 1. Two on one tile | **PASS.** All 21 trades on distinct tiles. Crier (116.5, 296.5), drummer (115.5, 295.5), bread women at (152.5, 251.5) and (119.5, 283.5) (`probe_recheck.json`). In the builder's `pregonero.jpg` the crier and drummer stand apart, both whole. |
| 2. Drummer in the ceiba | **PASS.** He starts on a clear PLAZA tile with no crown over it. When the crier reads, the drummer's spot is tested against clearance and crowns. |
| 3. Keeper in the barrels | **PASS.** The portal seller moved to the other end of his stall (127.9, 289.67). No keeper's body meets a box below 0.85. The builder's `vendedor.jpg` shows him clear. |
| 4. Back row off the paving | **PASS.** Both bread women spawn and halt on STREET tiles (1). The cart's halts are DOCK (4) and STREET (1), at (170, 283) and (152, 251). They still cross the market square on the way between halts (`live_recheck.txt`: tile 7 in passing), which is walking, not working there. The builder's `wide_casabera1.jpg` shows her in a lane off the plaza, in view. |
| 5. Ox-cart | **Partly.** The oxen are right now: scaled 1.3, with the head forward under the yoke and the horns on it, and the pole rising to the yoke. They reach the carter's chest and read as oxen (`pics/carreta.jpg`, `shots2/cart_market_3.jpg`). The trades' hours hold. At each end it turns in an arc, not on the spot (`live_recheck.txt` 88–100 s: −3.14 → 0.30 → 0.01 over about 8 s). **But its road is worse than before: R1.** |
| 6. Keepers read as keepers | **PASS.** Turned along the counter, with one hand on the wares: in 12 of 13 women and the portal seller, a hand box meets a ware box on the counter (`parts_recheck.mjs`). In `pics/wide_plaza.jpg` each keeper leans into her own stall and no longer reads as a shopper. |
| 7. Cloth seller | **FAIL: R2.** |
| 8. Crier under a crown | **PASS.** The stops are open all round with no crown within 2 tiles. He reads in the open at all three (`live_recheck.txt`). |
| 9. Probe sees trees | **PASS.** `crowned()` builds its grid from `dynBoxes`, and `__trades()` gives `clear`. Its `over` still reads `boxes` only, but `crowned` covers what it missed. |
| 10. Own draw | **PASS.** `trand = rng(1600)`, reset in `spawnTrades`. No `rand()` is left in the trades. |
| 11. `move=0` | **PASS.** `reading` holds while `!MOVE`. The builder's `pregonero.jpg` (`move=0`) shows the paper up. |
| 12. Hours and rain | **PASS.** At `day=0.78` and `0.95` all 21 are in, and the cart is hidden at its halt (`out` true, `path` 0). At `rain=0.6` and `rain=1` the drummer goes in with the crier. |
| 13. Cart moves the animals | **PASS.** The layout of the 84 standing animals is identical with `?trades=0` and with trades on (`recheck_modes.mjs`; flying birds and donkeys are left out because they move with the clock and the crowd). |
| 14. Net | **PASS.** Strands 0.055 h. It is still a cone. |

**R1. (must) The ox-cart drives through the market's pillory and hoist, on every leg.**
- **What I did:** I drove `cartStep` off-line along its `way` for two round trips (5,933 steps, 10 outline points, the carter's side at +0.7 included).
- **What it hits:**
  - 701 outline points are off walkable ground and 622 cut a box (the round trip before these fixes: 236 and 5).
  - Almost all of them are at two placements by the market end:
    - the **`rollo`** (pillory) at (151, 255): 406 points, all 10 outline points, all four legs, its stone step `#a8987a` cut 784 times;
    - the **`cabria`** (hoist) at (149, 254): 292 points.
  - The road threads the one-tile gap between them, (150, 255) → (150, 254). The rollo's step reaches into that tile, and at the turn there the 2.6-long team swings over both.
- **What shows:** `shots2/cart_market_2.jpg` (the stone column through the cart's bed and wheel, the hoist's legs through the oxen) and `cart_market_3.jpg` (the wheel against the column). This is on the market square, in view of the stream.
- **Why:** `cartWay` gives a tile next to an obstacle a cost of 5 instead of 1, but it does not forbid it. Here the way round is longer than the penalty, so the road still takes the gap.
- **Fix:**
  - make "open all round" (`openAround(c, r, 1)`) a hard rule for the cart's road, falling back to the cost only if no such road exists;
  - also require the outside of each corner tile to be open for 2 (the team sweeps about 1.3 at a turn);
  - after the change, re-run `logs/trades/qa/cart_recheck.mjs`: the off-walk and box counts should be near 0.
- **Smaller:** at the two ends the arc touches the edge for a moment: 2 points over a building tile at (150, 250) at the market halt, 1 over water at (171, 281) at the quay halt. One more tile of open ground in front of each halt removes them.

**R2. (should) The cloth seller's rod and cloth cut through the stall's front post and hang off the counter.**
- **What the code builds:** the rod and the blue strip (`makeFigure`, `rod`) run along the seller's facing, 0.12–0.69 in front of him and 0.52 high.
- **Where that puts them:**
  - He stands 0.22 out from the stall's side, turned 1.12 rad from the street toward the counter. So the strip crosses the front post (x1 − 0.075 … x1) on its way in.
  - It ends about 0.09 past the counter's front edge, over the street.
  - It floats about 0.13 above the counter top (0.39).
- **The evidence:**
  - `parts_recheck.mjs`: both cloth sellers' rod and cloth meet the post (`#6b4a2a`); ⚒10's also cut two wares on the counter.
  - `pics/panero.jpg`: the blue strip and rod slant across the post, past the counter's end.
- **Fix:**
  - lay the cloth on the counter itself: put the strip in the stall's own boxes for a `tela` stall, along the counter at its top;
  - give the seller only the rod, at counter-top height plus the rod's thickness, with its far end short of the post. Either stand him 0.1 further out, or shorten the rod to 0.45 h and start it 0.25 in front of him.

**Note:** the bread women and the crier still cross the market square's paving and the odd cluttered tile on their way between stops (`live_recheck.txt`: `!K` at (146.6, 257.5)). As before, that is the crowd's `findPath`. It is not a fault of this work, and it is not "working" on the paving.

## Fixes made after the re-check

By the builder, on the same day, after this note:

- **R1, the cart through the pillory and the hoist.**
  - The cart's road (`cartWay`) now keeps to tiles open all round as a hard rule. Only when no such road exists does it fall back to the costed road.
  - Its halts take two tiles of open ground round them where they can.
  - In the end turn, the team backs round when the ground 1.5 ahead is taken.
  - The road now runs from the quay (169, 284) to a street halt at (143, 263), west of the market square, and never passes the pillory or the hoist. The probe (`window.__animals`, `way`) lists it tile by tile.
  - While fixing this, a comment placed mid-line had swallowed the step that records each tile reached, and the page hung on load. Found and fixed before any picture was taken.
- **R2, the cloth seller's rod and cloth.** They now hang from a pivot turned at spawn so that they lie along the counter, whichever way the keeper is turned. They sit on the counter's top (B × 1.55) and stay clear of the corner posts.
- **Frame time** (`node tools/qa/fps3d.mjs <server> trades`, AMD Radeon 610M):
  - plaza: 16.1 ms with the trades against 14.8 ms without, and 14.9 against 14.1 on the repeat;
  - whole city: 17.2 against 17.9 ms, within the noise.
