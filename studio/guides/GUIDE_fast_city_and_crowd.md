# Guide: a faster city and a better crowd in the 3D view

*What this is for:* a working guide for the coding agents on `static/vista3d/main.js`: what to measure first, and which techniques apply to each possible cause of the low frame rate and the clumsy crowd.
*Sources:* two books.
- Book 1: "Data Structures and Algorithms for Game Programming in C++", Zhenyu George Li and Charles Shih-I Yeh, Packt Publishing (the extracted text carries this title; its code is C++ on raylib and the authors' small "Knight" engine).
- Book 2: "Mastering C++ Game Animation Programming", Michael Dunsky, Packt Publishing, 2025 (C++ with OpenGL 4.6 and Vulkan; a viewer that draws thousands of animated characters). No chapter was read from first line to last. Read closely, apart from long code walk-throughs: chapters 2, 8 and 13. Read in part, by section: chapters 1, 3, 4, 6, 7, 9, 11, 12 and 14. Chapters 5 and 10 were not read. The whole text was searched for culling, level of detail, shadows, timers and draw calls.

*Status:* DRAFT for Daniel to approve. Nothing here has been built or measured.
*Marks:* **[Book]** = Book 1 says it. **[Book 2]** = Book 2 says it, with the chapter. **[Inference]** = my reasoning for our case, in neither book.
*What the books lack:* Neither has occlusion culling; draw-call counts or what an un-instanced crowd costs; frame budgets and spreading work over frames; hash grids; shared distance fields ("flow fields"); anything about browsers, JavaScript, WebGL or Three.js. Book 1 alone lacks instancing and any structure for many moving things. Book 2 alone lacks camera-view culling (none found by search), the cost of shadows (it only names shadow maps as a later idea), and moving people apart after they overlap (it says it leaves this out).

## 0. Where we stand

- Measured by Daniel: 17 to 27 frames a second at about 1300 px wide on the laptop's graphics card. The plan's target is 60 at 1920x1080.
- **The cause has not been measured.** Everything below about "likely" is a hypothesis to test.
- Facts read from the code (not measurements):
  - The city is one `InstancedMesh` of unit boxes (`buildCity`), one box per ground tile plus the boxes of every placement. It casts and receives shadows.
  - Each person is a `Group` of 6 to 8 separate meshes (`makePerson`), each casting a shadow. With 64 houses, the Governor and a crowd of 60, that is on the order of 750 to 1,000 separate meshes. The plan (5.1) says "people are instanced"; as built they are not.
  - One directional light with a 4096 x 4096 soft shadow map that covers the whole map and is redrawn every frame.
  - Pixel ratio up to 2, antialiasing on.
  - Name tags are HTML elements moved by `left`/`top` every frame (`place`, `renderLabels`).
  - Paths are a breadth-first search over the picture grid (`findPath`), run inside the frame loop when an actor needs one.

## 0a. What the second book adds

Book 2's renderer is instanced from its first chapter, so it never shows what a crowd of separate meshes costs. It neither confirms nor refutes any suspect in this guide; the suspects stay hypotheses. Seven ideas carry over.

1. **One draw call per model, for all its copies.** **[Book 2]** ch. 1: instances are kept grouped by model, so each frame the count is known and one instanced call draws them all; sorting a mixed list every frame would cost frame time.
   *For us:* in `makePerson` / `part`, people become one `InstancedMesh` per body part (leg, arm, body, head, hat) instead of a `Group` of meshes per person (T4).
2. **Per-instance data is a flat array, one row per instance, in drawing order.** **[Book 2]** ch. 2 keeps a world matrix per instance; ch. 3 adds a highlight value per instance in its own array, because all copies share one set of vertices; ch. 8 keeps a centre and radius per sphere. The shader finds its row by instance number.
   *For us:* `setMatrixAt` and `setColorAt` are this layout. **[Inference]** Per-instance colour also replaces today's one material per colour (`mat(c)`).
3. **Find the cost by scaling the count, timing named steps, then profiling.** **[Book 2]** ch. 2 adds instances until the frame suffers, reads a per-step timer panel in milliseconds, confirms the hotspot in a profiler, fixes it, measures the same count again, and profiles again to find the next one. Ch. 4 wraps a step in a start/stop timer and skips timers and panel when the panel is hidden.
   *For us:* this is section 1, steps 2 and 7. It gives no reason to change their order.
4. **Rebuild the "who is near" structure every frame for things that move; build the one for static things once.** **[Book 2]** ch. 8 and ch. 12.
   *For us:* a people grid refilled per frame (T5); the walk grid from `computeWalk` is the static one and already exists.
5. **Search for a path only when the start or the target has changed cell.** **[Book 2]** ch. 13.
   *For us:* `moveActor` already searches once per errand; keep that rule if targets ever move (T8).
6. **Turn towards the next path point a little each frame, with a small dead zone.** **[Book 2]** ch. 13; it also notes that walking from cell centre to cell centre looks jagged.
   *For us:* `moveActor` sets `rotation.y` in one jump; ease it (T10).
7. **Behaviour as a small state machine with events and random waits.** **[Book 2]** ch. 9: walk, turn on a collision event, stop after a random time, play a clip, start again.
   *For us:* named states in `moveActor` (T11); "bumped into someone" becomes an event, not a test spread through the code.

**Does not carry over.**
- **Compute shaders and shader storage buffers** (ch. 2, 7, 8, 10). **[Book 2]** They need OpenGL 4.3 or Vulkan. **[Inference]** The WebGL2 renderer that Three.js uses by default has neither; only its newer WebGPU renderer could run such work, and that is a different project.
- **Skeletal animation, bone matrices, animation lookup tables, face morphs, inverse kinematics** (ch. 1, 2, 7, 10, 12). Box people have four hinges and a sine.
- **The book's timings** (ch. 2: about 24 ms on the processor, under 6 ms on the graphics card, for 1,600 characters of 41 bones). They are its machine and its work, not ours. **[Inference]** Our crowd would write about a thousand simple matrices a frame, a far smaller job, so moving matrix work to the card is not a first suspect; only a measurement can say.
- **Octree, ground triangles, gravity, a navigation mesh made from the level** (ch. 11 to 13). **[Book 2]** It needs these because its maps have bridges and floors above each other. Our city is flat tiles with a walk grid.
- **Level of detail, culling, shadows:** almost nothing. Two short paragraphs in ch. 11 (simpler meshes far away; static light baked into a texture) and one in ch. 14 (shadow maps as a future idea). A search of the text found no camera-view culling.

## 1. Measure first

This section is my own reasoning, not the books'. Both support the method. Book 1's chapter 11 finds its own bottleneck by changing the number of objects and by timing the update, shadow and draw steps, before changing any code. **[Book 2]** Ch. 2 does the same: it raises the instance count, reads per-step timers, confirms the slow function in a profiler, and only then changes code. It also warns that moving more work to the graphics card can cost the card more than it saves the processor, so each move must be measured.

The order of the steps below is unchanged. Book 2 gives no reason to change it: its own first move (scale the count, read the timers) is steps 2 and 7, and it has nothing on draw calls, shadows or pixels, which steps 1, 3 and 4 separate.

Before starting: the module's variables cannot be reached from the browser console, so add temporary URL switches (for example `shadows=0`, `labels=0`, `people=0`, `px=0.5`). Use one fixed camera position (key `0`, then key `f`) and the same window size each time. Record **milliseconds per frame**, average and worst, not only frames a second. Check `chrome://gpu` once: confirm the page runs on the graphics card and not the integrated chip or software.

1. **Read `renderer.info.render.calls` and `.triangles`** once a second, with shadows on and off. Hundreds or thousands of calls point at the people (T4). Triangles in the hundreds of thousands, doubled by the shadow pass, point at the city (T1, T3).
2. **`crowd=0`, then `crowd=300`.** The option exists today. If frame time moves a lot, the cost is per person: draw calls, shadow casters or the per-frame JavaScript (T4, T6, T7).
3. **Shadows off** (`sun.castShadow = false`). A large gain means the shadow pass or the soft filter is the cost (T3). Then try a 2048 map and the plain `PCFShadowMap` to see which part.
4. **Half resolution** (pixel ratio 0.5, or a small window). If frame time falls roughly with the pixel count, the cost is per pixel: resolution, antialiasing, shadow sampling. Geometry work (T1, T2) will then not help much; T3 and the pixel ratio will.
5. **Labels off** (hide `#labels`, skip `renderLabels`). A gain points at browser layout work (T12).
6. **People drawn but not moved** (skip the `moveActor` loop). A gain points at the crowd's JavaScript (T7, T8, T9).
7. **Time the three parts of the loop** with `performance.now()`: the `moveActor` loop, `renderer.render`, `renderLabels`. If the three together are short but the frame is long, the graphics card is the limit. Note that the time of `renderer.render` is only the time to send commands, not the card's work. **[Book 2]** Ch. 2 checks its timers against a profiler; **[Inference]** here that is one recording in the browser's performance tool, to see which functions the time sits in. Remove the timing code after use, or put it behind a switch: **[Book 2]** ch. 4 skips its timers when nobody is reading them.
8. **Whole city (`f`) against close (`0`).** Slower far out suggests vertex and triangle count (everything is in view). Slower close up suggests per-pixel cost.
9. **Watch the worst frame when a turn arrives.** A hitch there, with a fine average, points at the burst of path searches in `applyState` and `moveActor` (T8, T9).

```js
// sketch: time the parts of the frame loop (step 7)
const t0 = performance.now();
for (const a of actors.values()) moveActor(a, dt, now, now);
const t1 = performance.now();
controls.update(); renderer.render(scene, camera);
const t2 = performance.now();
renderLabels(now);
acc.move += t1 - t0; acc.draw += t2 - t1; acc.tags += performance.now() - t2;
// once a second: print acc and renderer.info.render.calls / .triangles, then reset
```

Do one change at a time and write each result down with the date, the map and the window size.

## 2. Techniques

Cost is small (hours), medium (a day or two), large (more).

### T1. Draw only what the camera sees
- **What.** Before drawing an object, test its bounding box against the camera's view volume and skip it if it is wholly outside. **[Book]** Chapter 11 does this per object; chapter 7 does it per node of a quadtree over the terrain, so a whole region is rejected with one test.
- **Book.** Ch. 11 "Continuing Your Learning Journey" (rendering only what is visible); ch. 7 "Rendering a 3D Game World" (quadtree terrain). Book 2: a search of its text found no camera-view culling.
- **Here.** `buildCity`. **[Inference]** Three.js already tests each `Mesh` against the view, but one `InstancedMesh` is tested as a whole, so the entire city is always drawn. Cutting the city into chunks (say 16 x 16 tiles, one instanced mesh each) lets the renderer drop chunks. This is the plan's own design (5.1: "the city is cut into chunks").
- **Cost.** Medium. **Risk.** No gain at the whole-city view, where everything is visible. More draw calls. A chunk needs a correct bounding volume or it vanishes at the screen edge. The shadow pass needs its own test against the light's view.

### T2. Less detail far away (level of detail)
- **What.** Draw near things in full and far things in a cheaper form. **[Book]** Ch. 7 picks the terrain's detail from the camera's distance to each quadtree node, and suggests flat camera-facing pictures ("billboards") for far trees and crowds. Ch. 11 stops casting and receiving shadows beyond a cut-off distance.
- **Book.** Ch. 7 (billboards; level of detail with a quadtree); ch. 11 (less detail for distant objects). **[Book 2]** Ch. 11, one paragraph: a far model covers few pixels, so a simpler mesh does not show; and a group of far objects can be replaced by one merged, simpler mesh ("hierarchical level of detail"). It describes this as data that comes with a level file and does not build it.
- **Here.** **[Inference]** Three places. Book 2's merged far group is the idea behind (c). (a) `moveActor` / `makePerson`: beyond some distance draw a person as one box and skip the limb swing; the QA note says people are 8 to 10 px at city zoom, so limbs cannot be seen there anyway. (b) `buildHouse`: doors, balconies and battlements only in near chunks. (c) `buildGround`: far ground as one flat piece instead of a box per tile.
- **Cost.** Medium for (a), medium to large for (b) and (c). **Risk.** Visible "popping" when a thing changes form; needs two distances (in and out) to avoid flicker. Any change of look goes to Daniel.

### T3. The shadow pass
- **What.** **[Book]** A shadow map means drawing the scene twice each frame: once from the light into a depth picture, once from the camera. Soft edges cost extra samples per pixel. Ch. 11 notes that every shadow caster counts double, limits shadows to a distance from the main camera, and says a smaller light view also gives sharper shadows; too large a view blurs them, too small clips them.
- **Book.** Ch. 7 (multi-pass rendering, shadow maps, soft edges); ch. 11 (shadow cut-off, sizing the light's view). **[Book 2]** has no shadows in its renderer. Ch. 14 names shadow mapping and cascaded shadow maps as things to add later and says nothing of their cost. Ch. 11 describes lightmaps: light and shadow from lights that do not move are worked out once and stored in a texture, which saves per-pixel work each frame. That is the same thought as the last option below (a city that does not move need not have its shadow redrawn every frame); the Three.js way of doing it is mine.
- **Here.** End of `buildCity` (the `sun.shadow` lines) and `part()` (`castShadow = true` on every limb). **[Inference]** Options, cheapest first: people stop casting shadows, or only near people do; the light's view follows the camera target instead of covering the whole map, with a smaller map; plain filter instead of soft; since the city does not move, redraw the shadow map only every few frames or when the camera moves (`renderer.shadowMap.autoUpdate = false`, then set `needsUpdate`).
- **Cost.** Small for each. **Risk.** A light view that follows the camera makes shadow edges "swim" unless its position is snapped to whole texels. Updating every few frames makes people's shadows lag.

### T4. Fewer draw calls for the people
- **What.** **[Book 2]** Ch. 1: all copies of one model are drawn by a single instanced call, on the graphics card. To do so the renderer keeps instances grouped by model, so the count is ready each frame; it says it uses instancing "for performance reasons" (ch. 3). Each frame it fills one array with a matrix per instance and uploads it once (ch. 2); other per-instance values go in arrays of their own, in the same order (ch. 3). **[Inference]** Each separate mesh is its own command to the graphics card, so drawing all left legs as one instanced mesh, all bodies as another, and so on, turns hundreds of commands into about eight. Book 2 never draws its crowd un-instanced, so it gives no figure for the gain; that our draw calls are the cost is still a hypothesis (section 1, steps 1 and 2). Book 1 does not teach instancing; it only notes that some shader values are fixed "per draw call" (ch. 6) and that crowds are a classic case for cheaper drawing (ch. 7).
- **Book.** Book 2 ch. 1 "Working with Open Asset Import Library" (drawing all instances), ch. 2 (per-instance world matrices), ch. 3 (per-instance highlight value). Book 1 ch. 6 and 7, thin.
- **Here.** `makePerson`, `part`, and the last lines of `moveActor`. **[Inference]** Each part type becomes one `InstancedMesh`; `moveActor` writes a matrix per person per part and sets `instanceMatrix.needsUpdate`. Colour by `setColorAt`, which also ends the one-material-per-colour cache in `mat(c)`. Keep the people in a fixed order so that row `i` is the same person in every part's mesh, as Book 2 keeps its arrays.
- **Cost.** Medium. **Risk.** The joint pivots must be done by hand in matrix maths (sketch below). **[Inference]** An instanced mesh is tested against the camera as one object with one bounding sphere; if that sphere is worked out once and the people then walk away from it, the whole crowd can vanish at once. Set `frustumCulled = false` on the people meshes or recompute the sphere; check this in the Three.js version in use. If the people are soon redone from approved art (plan 5.2), build this once, for the new figures.

```js
// sketch: a limb's matrix = the person's place and heading, times the joint, times the swing
const P = new THREE.Matrix4(), J = new THREE.Matrix4(), M = new THREE.Matrix4();
const q = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), ONE = new THREE.Vector3(1, 1, 1);
function writeLimb(mesh, i, a, joint, swing) {       // joint: the hip or shoulder, in the person's own space
  P.makeRotationY(a.heading).setPosition(a.x, a.bob, a.z);
  J.compose(joint, q.setFromAxisAngle(X, swing), ONE);
  mesh.setMatrixAt(i, M.multiplyMatrices(P, J));
}
// after the loop, once per part: mesh.count = people; mesh.instanceMatrix.needsUpdate = true;
```

### T5. A structure for "what is near"
- **What.** **[Book]** A quadtree splits a flat area into four, and each quarter into four again, so a question about one region need not look at the rest (ch. 7, used for terrain only). **[Book 2]** Ch. 8 uses one for moving characters, and sets out the choices:
  - Testing every pair is the thing to avoid; split the world so that a character is tested only against those in its own area, and perhaps the areas next to it.
  - A uniform grid is the simplest split. Its two weaknesses: a thing larger than a cell must go in every cell it touches, and a crowded spot puts many in one cell, so the tests pile up there.
  - A quadtree answers the crowded spot: a cell that passes a set number of occupants splits in four, and merges back when they leave.
  - When most things move every frame, empty the structure and add everyone again each frame; removing and re-adding each mover costs more. Updating in place suits things that mostly stand still.
  - Static level data gets its own structure, built once and never changed (ch. 12).
  - An octree is the same in three dimensions. Book 2 moves to one only when its maps get bridges and upper floors (ch. 11). BSP trees and k-d trees are quick to search but slow to change, so they suit static data.
  - Test cheaply first (boxes), finely second (spheres); compare squared distances to skip the square root.
  - The same structure answers "who is near and in front of me" for one character (ch. 9, used to pick someone to greet).
- **Here.** **[Inference]** For us a uniform grid rebuilt every frame is enough: people are all one size, smaller than a cell, so the first weakness does not arise; the second (a packed plaza) only matters at crowd sizes we do not have, and a quadtree is the answer if it ever does. The world is flat, so nothing calls for an octree. The walk grid is our static structure. Neither book has a hash grid.
- **Book.** Book 1 ch. 7 (quadtree); its ch. 4 uses a hash table for a cache, not for space. Book 2 ch. 8 "An Introduction to Collision Detection", ch. 11 (quadtree to octree), ch. 12 (separate tree for the level).
- **Use.** Needed by T10 (neighbours of a person) and useful for `renderLabels` and for T2(a). At 125 people a full loop per frame is cheap; build the grid when pairs are needed (125 x 125 tests) or the crowd grows.
- **Cost.** Small. **Risk.** Building it before a measurement shows a need.

```js
// sketch: who is near? a uniform grid rebuilt each frame (cell = 2 tiles)
const CELL = 2, GW = Math.ceil(COLS / CELL), GH = Math.ceil(ROWS / CELL);
const head = new Int32Array(GW * GH), next = new Int32Array(list.length);
function rebuild() {
  head.fill(-1);
  for (let i = 0; i < list.length; i++) {
    const k = ((list[i].z / CELL) | 0) * GW + ((list[i].x / CELL) | 0);
    next[i] = head[k]; head[k] = i;            // a linked list per cell, no allocation
  }
}
// neighbours of i: walk head/next in its cell and the 8 cells round it
```

### T6. Pools, and switching off instead of deleting
- **What.** **[Book]** Keep a fixed set of objects made in advance, each with an "active" flag; hand one out when needed and take it back after, instead of creating and destroying. Ch. 2 makes the same point for arrays: disable an entry and reuse it later, do not insert and delete.
- **Book.** Ch. 2 "Data Structures in Action" (enable/disable); ch. 3 "Algorithms Commonly Utilized in Game Development" (object pooling).
- **Here.** **[Inference]** `findPath` builds a new array of `[c, r]` pairs for every path, and `a.path.shift()` moves the whole array at each step: keep one `Int32Array` path per actor and an index into it. Bubbles in `takeThoughts` and tags in `makeActor` are already made once and hidden, which is the pattern. With T4, a person leaving is `count` going down, not a mesh removed.
- **Cost.** Small. **Risk.** A reused object that keeps old state (a stale path, an old bubble text). In JavaScript the gain is fewer garbage-collection pauses, which show as rare long frames, not as a better average.

### T7. Data side by side in memory
- **What.** **[Book]** An array keeps its items next to each other, so the processor reads them fast ("data locality"); linked structures scatter them (ch. 2).
- **Book.** Ch. 2.
- **Here.** **[Inference]** In JavaScript this survives as typed arrays. The walk grid and the search buffers already use them. Actor positions could be one `Float32Array` (x, z, heading, speed per person) that T4 reads straight into instance matrices. **[Book 2]** Ch. 2 reshapes its per-character data in just this way before sending it to the graphics card: plain rows of fixed size, one after another, in instance order; it warns that a wrong row size or order is a common and slow-to-find mistake. `boxes` in `buildCity` is an array of small arrays; it is build-time only, so leave it.
- **Cost.** Small with T4, not worth doing alone. **Risk.** Harder-to-read code for no measured gain at 125 people.

### T8. Pathfinding: the right search, and not searching twice
- **What.** **[Book]** Breadth-first search gives the shortest path when every step costs the same. Dijkstra handles steps of different cost. A* adds an estimate of the distance left (on a grid, the sum of the column and row differences) and so visits fewer cells. The book also lists three kinds of map: grid, graph, navigation mesh.
  **[Book 2]** Ch. 13 agrees on all of this and adds:
  - Breadth-first search spreads outward in rings with no sense of direction; A* heads for the target.
  - Dijkstra's search from one start node yields the shortest distance to *every* other node, and must be run again for each new start.
  - For the estimate, the grid distance (columns plus rows) fits movement along grid lines; the straight-line distance fits free movement. Book 2 uses straight-line because its nodes are triangle centres, not a grid, and advises drawing the paths each estimate gives and comparing.
  - Simple games and many strategy games navigate on a grid. Book 2 uses a navigation mesh because its maps are not flat, and says so.
  - Search again only when the walker or the target has moved to another cell; otherwise keep the stored path. If no path exists, drop the errand.
  - Drop the first node of a found path (the cell the walker already stands in), or it may step backwards to that cell's centre.
  - Walking from centre to centre gives jagged lines when cells are large; it suggests averaging the next few segments or a spline. Keep path points at least half a body's width from walls.
  - Waypoints at doors and forks, each in sight of the next, make planning cheap.
- **Book.** Book 1 ch. 9 "Building AI Opponents" (pathfinding; A* on a grid). Caching as an idea: Book 1 ch. 4 "2D Rendering and Effects" (least-recently-used cache, shown for textures). Book 2 ch. 13 "Adding Simple Navigation".
- **Here.** `findPath`. **[Inference]** Our map is flat with one-tile steps, so by Book 2's own reasoning the grid is the right map and the grid distance the right estimate. (a) A* would cut the cells visited for long errands; it needs a priority queue (a binary heap over typed arrays). (b) Many houses walk to the same few places (plaza, dock, market, home). One breadth-first flood *from the target* gives a distance value for every cell; any walker then steps to the neighbour with the lower value. Keep these fields in a small cache keyed by target cell, cleared in `computeWalk` when the map changes. Book 2's remark on Dijkstra (one run, distances to all nodes) is the fact this rests on; neither book turns it round into a shared field per target ("flow field"), so the design is mine. (c) If streets should be preferred to plazas, or crowded cells avoided, costs differ and Dijkstra or A* is required.
- **Cost.** (a) medium, (b) small to medium. **Risk.** (b) removes the per-person `salt` that varies routes today, so everyone takes the same line; pick among equal neighbours by salt. A stale cache after the 1586 layer changes the town. Do not copy the book's listing style: it allocates a node object per visited cell; our typed arrays are already better.

### T9. Spread work over frames
- **What.** **[Inference]** Give slow jobs a budget per frame and queue the rest. **Neither book covers this.** The nearest thing in Book 2 is ch. 13's rule not to search again unless something changed, and ch. 7's habit of working values out once at load time and looking them up afterwards.
- **Here.** `moveActor` (the two `findPath` calls) and `wander`. `applyState` already staggers the houses with a random wait, which is a rough form of this. `reloadMap` rebuilds the whole city in one go (the plan notes "a short pause").
- **Cost.** Small. **Risk.** A person stands still for a frame or two while waiting; harmless if they are in their idle pose.

```js
// sketch: at most a few path searches per frame
const wanted = [];                                   // actors waiting for a path
function askPath(a, to) { if (!a.asking) { a.asking = to; wanted.push(a); } }
function servePaths(budgetMs) {
  const t0 = performance.now();
  while (wanted.length && performance.now() - t0 < budgetMs) {
    const a = wanted.shift();
    a.path = findPath([Math.floor(a.x), Math.floor(a.z)], a.asking, a.salt);
    a.asking = null;
  }
}
```

### T10. Steering: people who do not stand inside each other
- **What.** **[Book]** A character's velocity each frame is its goal velocity plus corrections. The book's example adds a "push-away" velocity when the character comes within a set distance of another, until they are clear, and lists seek, flee, arrive and wander as the usual behaviours. Its demo has one character and the player, not a crowd.
  **[Book 2]** Ch. 8 and 9 find which characters overlap but do not move them apart: the only reaction is to turn each one a few degrees per frame while they touch, and to turn round at the world's edge. Ch. 8 says outright that separating them ("collision resolution") is left out and points to other books. So the push-away rests on Book 1 alone. Ch. 13 adds one thing for movement: turn towards the next path point by a part of the angle each frame, scaled by frame time, and not at all when the angle is under a few degrees, so the walker does not twitch on a nearly straight path.
- **Book.** Book 1 ch. 9 (steering for movement). Book 2 ch. 8 (collision reaction), ch. 13 (turning towards a target).
- **Here.** `moveActor`, where `a.x`/`a.z` advance along the path. **[Inference]** Add a small push away from neighbours found with T5, then keep the person on a walkable cell. For dwelling, give each person a slot round the target instead of its centre. This answers the QA note of eight figures in one clump by the bridge. An "arrive" slow-down near the target would also soften the stops. Today `moveActor` sets `rotation.y` straight to the new heading at every corner; easing it as Book 2 does would cost a few lines.
- **Cost.** Small to medium. **Risk.** Jitter in narrow streets, people pushed into walls, two people blocking a one-tile lane for ever. Keep the push weak and never let it leave the walk grid.

### T11. States for what a person is doing
- **What.** **[Book]** A finite state machine has named states, rules to move between them, and an action on entering or while in a state; the book uses it to switch a character's animation. A behaviour tree is a tree of checks and tasks with "sequence" and "selector" nodes and a shared "blackboard" of facts; the book uses it for a guard who waits, chases and attacks.
  **[Book 2]** Ch. 9 calls a behaviour tree "only an enhanced finite state machine" and builds the simpler thing: a small graph of nodes per character with actions, fixed and random waits, and event nodes. The renderer puts events (touched another character, reached the world's edge, someone greets you) in a per-character list, and the character's update handles them; an event node has a cool-down so the same event does not fire every frame. Its crowd walks, turns on a collision, stops after a random time, plays a clip and starts again. It names its own limit: the nodes cannot read the character's position or the world.
- **Book.** Book 1 ch. 9 (finite state machines; behaviour trees). Book 2 ch. 9 "Adding Behavior and Interaction".
- **Here.** `moveActor` and `applyState`. Today the state is implied by `path`, `plan`, `wait` and `arriveDwell`. **[Inference]** Named states (`idle`, `walking`, `dwelling`, `speaking`) with enter actions would make poses, bubbles and T2 simpler. Book 2's events with a cool-down are a tidy way to feed T10 ("someone is in my way") into the states. A behaviour tree is more than a wandering crowd needs, and Book 2's own choice of the simpler machine supports that; the houses' decisions come from the simulation, not from the view. Its node editor does not carry over.
- **Cost.** Small. **Risk.** The view must stay read-only (studio hard rule): states describe what is shown, never what the house decides.

### T12. Camera and labels
- **What.** **[Book]** Ch. 5 builds a top-down camera for strategy games (pan, zoom between limits, rotate), a "rail" camera that travels between waypoints and waits at each, and places unit names from each unit's bounding box projected to the screen.
  **[Book 2]** Ch. 6 keeps a list of saved cameras and steps through them with two keys. Among its types: a fixed "surveillance" camera that only zooms, which it recommends for a top-down view of a whole map; a fixed camera that turns to keep one chosen character centred; and a camera that trails a character from behind. It also offers a projection without perspective, where far things stay the same size. Ch. 4 skips all panel and timer work when the panel is hidden.
- **Book.** Book 1 ch. 5 "The Camera and Camera Controls". Book 2 ch. 6 "Extending Camera Handling" (read in part), ch. 4.
- **Here.** `look`, `fitAll`, `goPlaza`, `SHOTS`; `place` and `renderLabels`. **[Inference]** A waypoint camera over the landmarks would give the stream motion with no operator. Book 2's fixed camera that tracks one character suggests a cheaper shot for the stream: stand still over a plaza and turn to follow the house that is speaking. `SHOTS` is already a list of saved cameras in Book 2's sense. For labels: move them with `transform: translate3d()` instead of `left`/`top`, read the window size once per frame, and clamp to the screen edge (QA finding E4, tags cut by the edge).
- **Cost.** Small each. **Risk.** A camera that never rests means every frame is a full redraw, so it must come after the frame rate is fixed.

### T13. Keep the view's logic apart from its drawing
- **What.** **[Book]** Ch. 11 advises separating what an entity is and does from how it is drawn, for readability and so the two can change apart.
- **Here.** **[Inference]** `main.js` is one file where an actor holds both its errand and its meshes. T4 forces the split anyway (people become rows of numbers; drawing reads them). The plan's file list (section 5) already foresees several files.
- **Cost.** Medium. **Risk.** A refactor with no visible result; do it as part of T4, not on its own.

## 3. Which cause leads to which technique

| If the measurements show | Look at |
|---|---|
| Many draw calls; frame time follows `crowd` | T4, then T2(a), T3 (people's shadows) |
| Big gain with shadows off | T3 |
| Frame time follows pixel count | pixel ratio, antialiasing, T3 (filter and map size) |
| Slow far out, fine close up | T2(c), T2(b), fewer boxes for the ground |
| Slow close up only, pixels not the cause | T1 |
| Labels cost | T12 |
| JavaScript in `moveActor` costs | T8, T9, T6, T7 |
| Good average, bad hitches at a turn | T9, T8(b), T6 |
| Frame rate fine, crowd looks wrong | T10, T11 |

## 4. Does not carry over

- **C++ memory management:** `new`/`delete`, smart pointers, recursive destructors, memory fragmentation. JavaScript has a garbage collector; the lesson that survives is "allocate less inside the frame loop".
- **raylib and the Knight engine:** scene actors, components, render-pass classes, raylib drawing calls. Three.js has its own scene graph, does its own per-mesh view test and its own shadow pass; we set options, we do not write the passes.
- **Hand-written shaders** (ch. 6 and 7: lighting, normal maps, the shadow shader). We use Three.js materials. Only the ideas matter: two passes, a depth bias against "shadow acne", extra samples for soft edges.
- **Terrain from a height map** (ch. 7). Our ground is flat tiles. Only the quadtree idea transfers.
- **The book's A\* listing as written:** it allocates an object per visited cell and never frees them. Take the algorithm, not the code.
- **Skeletal animation, inverse kinematics** (ch. 8) and **neural networks** (ch. 10). Our people swing by a sine in code (studio rule: no generated animation), and the houses' brains live in the server.
- **The book's own frame-rate figures** in ch. 11. They belong to its demo and say nothing about our view.
- **From Book 2** (details in section 0a): compute shaders and shader storage buffers; skeletal animation, lookup tables for animation, face morphs, inverse kinematics; octrees, ground triangles, gravity and the navigation mesh built from level triangles; the model loader, the settings file, the on-screen editor and node editor, sound. Its timings belong to its demo.
- **Not in Book 1, now covered by Book 2:** instancing (ch. 1 to 3); grids, octrees, k-d trees and BSP trees as ways to split space (ch. 8, described; only the quadtree and octree are built).
- **In neither book:** hash grids, flow fields, batching, frame budgets, occlusion culling, web workers, the cost of shadows measured, anything about browsers. Book 2 also lacks camera-view culling, which Book 1 has. Where this guide uses one of these, it is marked as inference.

## 5. Open questions for Daniel

1. Which frame rate must hold: 60 at 1920x1080 on this laptop for every view, or for the stream's usual view only? Would a steady 30 do for a first stream?
2. May people cast no shadow, or only a simple dark patch under their feet, if the measurements point at shadows?
3. May far people be drawn simpler than near ones (one box, no limb swing), and far houses without doors and balconies? This changes the look, so it is yours to rule.
4. The people are due to be redone from approved art (plan 5.2). Should instancing (T4) wait for that, or be built now on the stand-in figures?
5. Is the whole-city view (`f`) a view the stream will hold for long? It is the case where culling gives nothing.
6. Should the 3D view get a camera that tours the landmarks on its own (T12), or stay with the operator's mouse?
7. May the measurement switches stay in the page as URL options (like `fps=1`), or must they be removed after use?
8. The crowd's default is 60 and the plan's target is 100. Which number should the measurements use?
