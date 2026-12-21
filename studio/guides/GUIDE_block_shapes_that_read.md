# Guide: block shapes that read

*What this is for: rules for stage 2 of `docs/view/VISTA_3D_PLAN.md`, where the kit of block buildings, trees and props is built from specs in `studio/voxels.json`.*
*Source: "Low Poly 3D Modeling in Blender", Samuel Sullins, Packt Publishing, 2024, read as extracted text. Everything here is restated in our own words.*
*Status: DRAFT for Daniel to approve. Nothing in it is a ruling until he says so.*
*How to read it: "Book:" is what the book says (chapter given). "For us:" is our own inference for boxes made by code; the book does not say it.*

Our constraints, for a new reader: every building is a stack of plain boxes made by `static/vista3d/main.js` from a short spec. There is no Blender, no hand modelling, no texture and no image model. The city is seen mostly from a high camera, sometimes from the street. The findings quoted below are from `docs/archive/reviews/2026-12/2026-12-15_studio-qa_vista3d-stage1.md`.

A limit of this guide: the extracted text has no figures. The book is a beginner's course and shows most of its visual judgement in pictures. Where a point rests on a picture we could not see, the rule says so.

## A. Silhouette and proportion

**1. A building is a box, but not any box. Decide what makes each kind recognisable before writing its spec.**
- Book (ch. 10, Creating Low Poly Houses and Buildings): buildings are "essentially cubes", yet a random cube does not read as one. What carries it is proportion and a few expected features. The aim is that it looks like a building, not that it is realistic.
- For us: each kind in the kit gets one sentence naming its two or three telling features, written in the spec's note. Church: a tower taller than everything near it, a great door. Bastion: low, wide, sloped or stepped foot, battlements on every edge. Finding D1 ("nothing says which is the cathedral") is this rule broken.

**2. A house is two or three boxes of different sizes joined, not one.**
- Book (ch. 10): houses usually have a more complex mass than towers, several cubes stuck together; adding one more "chunk" to a finished house is named as a cheap way to give it character.
- For us: the spec should allow a main body plus one optional wing or back room, lower than the body, placed by the hash of the plot. This is the cheapest answer to "one field of identical red roofs on white".

**3. On a house the roof does most of the work. Give it an overhang, but a modest one.**
- Book (ch. 10): for houses the roof is called extremely important because it is angled and overhangs; the cottage's roof is widened a little past the walls, "nothing too dramatic".
- For us: from the high camera a house is mostly roof. Keep the eave at one block on every kind, and keep the cap narrower than twice its support. The "mushroom" stalls are a cap far wider than its post.

**4. Three parts, in this order: walls, roof, details.**
- Book (ch. 10): a building is the main mass, the top, and the details (windows, doors). Ch. 5 (Creating Low Poly Mushrooms): get the basic shape right from simple forms first; details come after.
- For us: the generator builds and the gate checks in that order. A kind whose walls-and-roof silhouette cannot be told from another kind's is not fixed by adding details.

**5. Break a complex subject into named parts, and start with the part that sets the scale of the rest.**
- Book (ch. 7, Creating a Low Poly Tractor): the tractor is split into wheels, body, engine, cab and details; the big wheels are built first because the other parts take their size from them.
- For us: landmark specs list their parts (nave, tower, portal, steps). The part that sets scale is the door, because the person is fixed at 4 blocks. Size the door first, then the storey, then the rest.

**6. A plain box is acceptable in a group, not alone.**
- Book (ch. 10): the author admits his simplest tower could pass for a telephone booth on its own, and says it works once it stands among other simple buildings.
- For us: back-row houses that show only as roofs may stay plain. Anything that stands alone on open ground (a stall, a fountain, a customs house on the quay) cannot rely on neighbours and needs its telling features.

## B. One block size

**7. Keep the smallest visible piece about the same size on every object. Do not shrink a big model to make a small one.**
- Book (ch. 2, Understanding Low Poly Modeling): the "Rule of Polygons". A smaller object should have fewer faces. Scaling a tree down leaves its faces too small beside its neighbours; the book's answer is to build a new small tree whose faces match. It calls this a strong habit, not a law.
- For us: this is the finding "there is no common block size". Every edge of every box is a whole number of blocks (`scale.block`). Today the code uses half blocks, 0.4 blocks, 0.08 tile insets and fractions of the wall width. A small hut is a new spec with fewer boxes, not a house multiplied by 0.6.

**8. The smaller or less important the thing, the fewer boxes it gets.**
- Book (ch. 2): face count follows size and importance in the scene. Ch. 10: details are usually so small that nobody notices them, so keep them simple.
- For us: a budget per kind in `voxels.json`. A crate is 1 to 3 boxes; a stall 5 to 8; a house 8 to 15; a landmark more. This also protects the frame rate (17 to 27 a second today against a target of 60).

**9. Use only as many pieces as the shape needs, and no fewer.**
- Book (ch. 2): the style is the least geometry that still defines the form: simplify as far as possible "but not too much".
- For us: the test is the silhouette at city zoom. If removing a box does not change what the thing reads as, remove it. If the thing reads as something else (a letter T, a mushroom), a box is missing or wrong.

## C. Variety from a small kit

**10. Make variants by changing a copy, not by drawing new things.**
- Book (ch. 8, Low Poly Environment Modeling): a second grass clump is the first one copied, with one blade removed and the sizes and turns changed; two trees share one trunk; a second tree is a copy with branches moved. The stated reason is that a forest of identical trees looks wrong.
- For us: each kind has a few slots that a hash of the plot fills: wall colour, storeys, wing or none, door position, balcony or none, roof direction. Same plot, same house, every run.

**11. Vary size unevenly: one or two large, the rest clearly smaller.**
- Book (ch. 8): in a clump, a couple of blades stay big and the others are made much smaller; leaf masses on the branching tree are a mix of bigger and smaller.
- For us: within a block, most houses are one storey and a few are two, not half and half. Tree crowns are two or three boxes of unequal size, not the single flat slab the review saw.

**12. Turn repeated objects so they do not look copied.**
- Book (ch. 13, Building the Scene): one of three placing rules is to rotate objects a lot so duplicates are not obvious. Ch. 8 says the same of leaf masses.
- For us: boxes stay on the grid, so "turning" means quarter turns and mirroring: which way the ridge runs, which side the wing is on. Free rotation does not carry over. Where neighbours' ridges differ, their roofs must not run into each other (QA rule A1, which stage 1 failed).

**13. Small, separate detail pieces, reused across buildings.**
- Book (ch. 10): the roof door, the vent and the wall unit are built once as their own pieces and then placed on any building.
- For us: a short parts list shared by all kinds: door, great door, window with shutter, balcony, chimney, cross, battlement, awning, counter. A kind's spec names parts and positions; it never redefines a part.

**14. Keep the irregularity small.**
- Book (ch. 5): after roughing up the mushroom the author warns twice not to overdo it, and notes that this hand-made unevenness is for art scenes, not for models made for games.
- For us: the colour jitter per building already in the code is the right scale. Do not add tilted or off-grid boxes for charm.

## D. Colour and material with no textures

**15. Flat colour is enough if each part has its own.**
- Book (ch. 6, Understanding Materials and Shading): every model in the book is coloured with plain materials, no images; parts of one object get different materials (mushroom cap and stem). Ch. 7: the tractor is one body colour plus dark tyres, dark glass and a light.
- For us: a house needs at least four separated colours: wall, roof, wood (door, balcony), and the ground it stands on. The review found plaza and street paving almost the same cream (B1), and beige commoners lost on beige paving.

**16. One named colour per material, shared by everything made of it.**
- Book (ch. 6): one material may be given to many objects, and changing it changes them all; a variant is a copy with one value changed.
- For us: this is already the rule that colours live in `studio/voxels.json`. Hard-coded colours in `main.js` (the door `#4a3320`, the balcony browns, the prop brown `#8a6a44`) should move there, so the approved palette can be taken in one edit.

**17. Show an opening by a darker, set-back box, with a lighter frame.**
- Book (ch. 10): windows and the door are pressed into a thin frame so the middle sits back; the second tower is a pale shell with holes that let a coloured core show, the shell standing slightly proud and slightly taller.
- For us: a door is a dark box recessed one block (or a dark box with a lighter lintel and jambs one block proud). A stall is open on the street side: posts, a counter, a dark inside, goods on the counter. The review's "closed brown boxes with a thatch cap" have no opening at all.

**18. A band of a second colour makes a box read as built.**
- Book (ch. 10): the simplest tower is one colour with raised edges in white, and the author says those lines are what make it seem like a building. The challenge building is a tall box ringed by thin wider slabs, the top one serving as roof.
- For us: a plinth one block high in a darker tone, a cornice under the roof, corner stones on landmarks. Cheap in boxes and visible from above. The figures for this were not readable, so the exact look is our reading of the text.

**19. Different shades of one colour for repeated natural things.**
- Book (ch. 8): the author suggests giving different rocks different greys.
- For us: two or three greens for crowns, two tile reds course by course (the concept picture's build list, item 3), by hash.

## E. Scale cues and people

**20. Bring every piece to one scale before judging anything else.**
- Book (ch. 13): the first placing rule is that imported models arrive at the wrong size and each must be matched to the others.
- For us: the scale chain is fixed in data: person 4 blocks, door a little taller than a person, storey 6 blocks, stall lower than a one-storey house. The review found stalls "as big as the house beside them" and ships "about two people long".

**21. The book has nothing on crowds or on reading figures from far away.**
- Book: its only figure is one animal (ch. 9, Modeling a Kangaroo, skimmed), built from side and front reference drawings.
- For us (inference only): people 8 to 10 pixels tall at city zoom need a colour that contrasts with paving, one strong colour per kind, and probably a marker over named heads. This needs its own source; do not cite this book for it.

## F. Composing a block and a square

**22. Sketch the layout with plain boxes and look through the final camera before detailing.**
- Book (ch. 12, Blocking Out the Scene): build the scene first from cubes, simpler than seems reasonable, set the camera, and judge from there; the author says he regrets it whenever he skips the sketch. He also found a view from above more interesting than a side view.
- For us: stage 1 is our blockout, and the five fixed views of `tools/qa/shots3d.py` are our camera. A new kind is judged in those views, in place, not on a turntable. Street level is the weak view ("brown boxes and flat sky") and needs its own check.

**23. Place the main things first, then the fill, then the small life.**
- Book (ch. 13): the author places house and tractor, adjusts ground and camera, then trees, grass and rocks, then the animals.
- For us: on the Plaza Mayor: church and palace, then the open centre and its monument, then stalls, then trees and lanterns. The review found sixteen stalls filling the centre and a house inside the square (D2).

**24. Group small natural things in twos and threes.**
- Book (ch. 13): rocks, trees and grass look better in small groups than singly.
- For us: palms in groves of two or three in yards; never one green slab wedged between roofs. Crates and sacks in small stacks by a stall, not one cube.

**25. The ground is a base with raised plots on it, and things sit on it.**
- Book (ch. 13): the ground is flat tiles with even gaps over a base plane, lowered until they are "not too tall". Ch. 14: the author finds rocks left floating only when he looks at the lit picture. Ch. 8: check from all sides that nothing cuts into anything else.
- For us: block ground one step above the street, clearly darker (build list item 8). The gate already checks floating blocks; overlap between a tree's crown and a house (D3) should be checked the same way.

## G. Light and shadow

**26. Shadows are what give plain shapes depth. Choose them on purpose.**
- Book (ch. 14, The Big Render): lighting sets the mood, and bad lighting spoils a good scene; shadows are described as the point of the lights, since without them everything looks flat. Ch. 2: the style pairs very simple shapes with careful lighting.
- For us: with no textures, shadow is our only surface detail. One sun, lower than noon, so each roof step and each balcony throws a readable shadow.

**27. A warm, nearly white sun over a dim, softly tinted fill.**
- Book (ch. 14): the flat grey default light is replaced by a low-strength tinted sky, then one sun in a very pale yellow-orange. A sun is the light chosen for outdoors.
- For us: `light.sun` and `light.ambient` in `voxels.json` already follow this shape. Shadows should stay dark neutral; the review saw blue-teal blotches in the software render.

**28. Turn the sun for longer shadows, and judge the angle through the camera.**
- Book (ch. 14): the sun is tilted until shadows lengthen, then swung round to set their direction, while watching the camera view.
- For us: pick the sun's direction against the fixed views, so shadows fall across streets and not along them. Long shadows help at city zoom and can bury a narrow street; check both.

**29. Soft shadows make a scene look like a miniature.**
- Book (ch. 14): the author widens the sun to soften shadow edges and says this gives a miniature feel.
- For us: a choice for Daniel, not a rule: crisp reads as a city, soft reads as a model on a table. Crisp is also cheaper in the browser.

## Does not carry over

- **Blender's interface, hotkeys, modes and modifiers** (ch. 1, 3, 4; skimmed): tools we do not use. The ideas behind Array and Mirror (repeat a piece at even spacing; build half and reflect it) are ordinary loops in our generator.
- **Tapering, bending, twisting, triangulating, merging vertices, the knife** (ch. 3, 5, 8, 9): these shape meshes. Boxes on a grid cannot taper or bend. A taper becomes steps; a curve becomes a stair of blocks.
- **Free rotation and slight tilts** for a natural look (ch. 8, 10, 13): off-grid boxes break our block look. Quarter turns only.
- **Organic modelling from reference drawings** (ch. 9): the method needs hand work on a mesh.
- **Roughness, metallic, glass, glowing materials and bloom** (ch. 6, 7): we use flat colours. A lit window or lantern is a brighter colour.
- **Cycles against Eevee, samples, denoising, output settings, the Mac colour fix** (ch. 14, appendix): offline rendering. The book prefers the slow renderer because contact shadows and bounced light come free; in the browser they do not, and frame rate is already short.
- **The Asset Browser** (ch. 11; skimmed): our library is the parts list in `voxels.json`.
- **UV mapping and image textures:** the book does not teach them either; it colours everything with plain materials.

## Proposed checklist additions for the studio's QA

In the style of `studio/crew/qc.md`, as a new section "H. Block shapes (3D view)":

- H1. Every kind can be named from its outline alone at city zoom: church, palace, customs house, bastion, house, hut, stall. Name any that cannot.
- H2. One block size: no box edge on any building, prop, tree or person is visibly finer or coarser than the blocks around it.
- H3. No cap, roof or crown is wider than twice what holds it up (nothing reads as a mushroom or a letter).
- H4. In any row of six houses, no three neighbours are identical in height, colour and outline together.
- H5. Every door is a little taller than a person and is darker than its wall; every stall shows an open side with a counter.
- H6. A stall is lower than the one-storey house nearest to it; a ship is longer than a house.
- H7. Wall, roof, wood and the ground under a building are four colours that can be told apart at city zoom; people do not vanish against the paving.
- H8. Trees and palms stand in groups of two or three or in a yard, never wedged between roofs or touching a wall.
- H9. Each roof step, balcony and tower throws a shadow that can be seen; all shadows are dark and neutral, none coloured.
- H10. At street level at least one thing in the frame says Cartagena about 1600 (balcony, great door, church tower, wall).

## Open questions for Daniel

1. Whole blocks only: may every size in the kit be rounded to whole blocks (rule 7), even where that makes a balcony or eave thicker than in the concept picture, which has detail finer than a block?
2. Is the block 0.25 of a picture tile fine enough for balcony rails and stall counters, or should stage 2 test a finer block against the frame rate?
3. Houses as two or three joined masses (rule 2): allowed, or must each house fill its footprint as one box so the 2D and 3D cities match plot by plot?
4. Shadows: crisp (a city) or soft (a miniature), rule 29?
5. Bands and corner stones on landmarks (rule 18) are our reading of text without its figures. Do you want a concept picture of a landmark first, as the review recommends?
6. People at city zoom are outside this book (rule 21). Which source should set that rule?
7. Should section H go into `studio/crew/qc.md` as it stands, or only after stage 2's first contact sheet?
