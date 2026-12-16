# Vista 3D, 2026-12-16: ruins and works

*What this folder is: the pictures and figures behind one change to the 3D view (`docs/VISTA_3D_PLAN.md`, row 2.2c).
Daniel's note on the second contact sheet, the same morning: "ruins and constructions look about the same". Both
stood as a low grey block with a cube on it. The pictures of that are yesterday's:
`../2026-12-15/15_contact_sheet_second_06.jpg` and `_07.jpg`.*

| File | What it shows | How it was taken |
|---|---|---|
| `01_sheet_page1_wooden_works.jpg` | Contact sheet, page 1: `obra_bohio` and `obra_madera`, works in wood | `python tools/voxel/voxel.py sheet`, a hidden browser at 1920 by 1080 |
| `02_sheet_page2_ruins_and_works.jpg` | Page 2: every ruin beside every works. A ruin is grey or charred walls of uneven height with gaps, one corner still standing with soot on it, a burnt floor, a fallen beam and stones. A works is pale new walls of one height with an open doorway, a scaffold along one side, and stone and timber stacked in front | the same |
| `03_sheet_page3_rubble_stacks_scaffold.jpg` | Page 3: `escombros` and `solar` (bare earth and stones), `materiales_obra` and `piedras_obra` (a stone pile and a timber stack), `andamio` (poles and plank decks) | the same |
| `fps3d_quick_ruins_and_works.json` | Frame time at the plaza on the real map, hidden browser, frame cap off, 1920 by 1080: **12 ms (83 fps)** with the shadow drawn once; 650,276 triangles, 5 draw calls | `node tools/qa/fps3d.mjs http://127.0.0.1:5000 quick` |

## What to hold against these

- The frame figure is one reading. Yesterday's last reading was 17.5 ms with almost the same triangle count (650,240),
  so the difference is the machine, not this change: the 1600 city has few ruins or works in it.
- Colours are placeholders, as everywhere in the kit. Approval is Daniel's.
- A ruin does not yet take after the building it was: `ruina_iglesia` is a larger ruin, not a church's ruin.
  A works does not either, and small works are small (`obra_casa_alta` is four blocks high).
- On page 2 the last ruin's label (`ruina_tahona`) falls off the bottom of the picture.
- `trinchera_pipas` and `boca_puente_obra` are still plain blocks.
- Not yet through the studio's QA.
