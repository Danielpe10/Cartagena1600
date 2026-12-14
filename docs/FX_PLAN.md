# FX plan: making the stream view come alive

*Status: stage 1 on `main`, approved by Daniel after watching and listening (2026-12-07: "this looks and sounds really good"). Stage 2: smoke built on branch `fx-2`, the rest not started. Stages 3-5 not started. Owner: art workstream (`static/`). Written 2026-12-07.*

The stream view (`static/spectate.html`) looks good when you stop and look at it, but very little moves unless
the simulation moves it. This plan adds the small, constant motion and sound that make a town feel lived in. Each
stage is built, shown to the QA reviewer (`studio/crew/qc.md`), then to Daniel, before the next stage begins.

## Rules

1. **Motion that means something comes first.** Where a sight or sound can come from the turn log, it does:
   smoke from a workshop that produced something this turn, a crowd where trade is high, a bell when there is news.
   Decoration (wind, clouds, glints) only provides the backdrop.
2. **Sound is sparse.** A quiet bed, plus events. No constant wall of noise.
3. **Don't wear out the music Daniel likes** (Daniel, 2026-12-06: "don't abuse the ones we have I really like").
   The approved music gets rests and cues; it never loops wall to wall. Common sounds (sea, wind, bells, hammers,
   gulls, carts) are fine (same message: "all other sounds are really standard should be no problem").
4. **Anything that keeps time runs on the audio clock**, never on a JavaScript timer (studio log, 2026-12-02: the
   music that stacked up after a tab sat in the background).
5. **Anything meant to run for hours is tested for hours**, or the note says it was not.
6. **Every effect can be switched off from the URL** (`fx=0`, `amb=0`, `rest=0`, `music=0`), for OBS and for QA.
7. **A new piece of art follows the studio's flow** (`studio/README.md`). Code-drawn effects need no sheet.

## The music, traced (2026-12-07)

| File | What it is | Length |
|---|---|---|
| `static/music/town.mp3` | The SJinn clip Daniel approved (`seed-audio-1-0`) | 16.6 s |
| `static/music/town2.mp3` | The same clip 12% slower (ffmpeg `atempo`) | 18.8 s |
| `static/music/town3.mp3` | The code band's night tune, rendered | 24.0 s |
| `static/music/town4.mp3` | The night tune 12% faster | 21.4 s |

`static/music.js` weaves all four into one loop with each clip twice and 2 s crossfades: **about 2.4 minutes**.
Until stage 1 that loop played without a break, so each clip came round about 25 times an hour. The three other
SJinn clips (livelier, calmer, festive) were rejected and never installed.

Since stage 1 (revised 2026-12-07 after Daniel listened) each song plays on its own, twice through, then the
wind and the sea carry a gap of about 75 s (`?rest=N`, varies ±20%; `rest=0` = one song after another), then the
next song. The music is on about a third of the time. Daniel, 2026-12-07: "use wind and wave sounds to separate
tracks", "don't clutter".

## Stages

### Stage 1: wind, clouds, water, the bell (on `main`)
Code only, no new art.
- **One wind** for the whole town (`windAt(t)`: slow waves plus gusts, 0..1, blowing towards screen right).
- **Trees swing and lean with it** (the swing made larger on 2026-12-07 so it shows from the whole-city view): `palma` most, `arbusto` less, `ceiba` least (`SWAY` table). The foot stays put and the
  crown leans (a shear about the foot), and each tree keeps its own time.
- **Ships roll** a little more in a stronger wind.
- **Cloud shadows** drift over land, roofs and sea with the wind: few and light (cut to a third and half the
  darkness after Daniel: "clouds are too much"). They fade at night.
- **Wave glints** run faster in a stronger wind.
- **Sound** (`static/ambience.js`), one thing at a time:
  - **during a song**: the song alone; wind and sea drop almost to silence, no other sound;
  - **between songs**: the wind (louder and brighter with the same wind value as the trees), a low swell and waves
    breaking every 5-10 s, all made in code;
  - **in the gaps only, now and then, one at a time** (8 s of quiet round each): laughing gulls and other gulls,
    five street cries ("¡Agua fresca!", "¡Pescado fresco!", "¡Casabe!", "¡Dulces de coco!", "¡Leña!"), a rooster at
    dawn, a donkey. Files in `static/sfx/`, sources and licences in `static/sfx/SOURCES.md` (public domain and CC0
    from Wikimedia Commons; the cries made with SJinn and checked by transcription).
  - The church bell was tried and dropped (Daniel: it did not sound right).
- **Music spaced out** by the wind and the sea (above).
- Keys: `m` mutes all sound together.

Checked (2026-12-07, headless Chrome, real-plan map): no page errors. 416 trees swaying and 40 clouds at 82 fps
on the last view. The palm's foot stays fixed. The music rested after one pass (139 s) and came back after the
rest. Daniel listened and approved (2026-12-07).

**One-hour soak (gate 5), 2026-12-07,** headless Chrome with sound muted, real-plan map, the tab hidden for minutes
10-20 and 30-45. Two runs:
- First run: no page errors; 27 songs, none overlapping, music on 29% of the hour; one-shots never overlapped each
  other (smallest gap 8.0 s). Faults: 6 one-shots played over songs (5 while hidden: the page told the ambience
  about songs from its drawing loop, which stops in a hidden tab), and waves and rests stretched while hidden
  (timers held to once a minute; both scripts looked only 2-3 s ahead).
- Fixed: both scripts look 65 s ahead while the tab is hidden; the ambience reads the song times from `music.js`
  (`Music.window()`) and ducks the bed on the audio clock. Second run: 0 one-shots over songs, 0 overlaps, no errors,
  28 songs, music 30%.
- **Still open:** in the long hidden stretch the muted headless tab stopped running timers for 5-7 minutes (no
  waves then, one rest of 147 s); a real tab that plays sound is not frozen that way and OBS never hides its
  source, but neither was tested. In both runs the music's audio clock fell behind wall time (8 minutes over
  the hour), mostly while hidden or while the laptop was loaded; the ambience's clock kept time (1.6 s). Not
  explained. Nothing stacked or overlapped because of it. To check: an hour in a real browser with the tab in the
  background, listening.

### Stage 2: life tied to the simulation
*Smoke built on branch `fx-2` (2026-12-07). Daniel approved it after watching, 2026-12-13 ("looking good"). Work at building sites built on `fx-2` (2026-12-13); Daniel approved it after watching, 2026-12-14 ("looking good on my end"). Crowds built on `fx-crowds` (2026-12-14). Foam and wakes not started.*
- **Smoke** from chimneys of buildings that produced something this turn (workshop, bakery oven, lime kiln, tile
  kiln); smouldering blocks after the 1586 fire (`ART_ACT1_ASHES.md`). Drifts with the wind.
  *Built:* the server lists, each turn, the houses whose mill or workshop made a good over a fire
  (`spectate.py` `_FIRE_GOODS`: sugar, rum, quina and cacao boilings and bread give pale smoke; forges, kilns,
  smokehouses and the mint dark), with a strength from the value made. The page puts each plume on the roof nearest
  the house's home, preferring the building of its trade (bakery, sugar mill, still, foundry, smokehouse) whose
  fire is placed from its picture (`CHIMNEY`). Scorched and ruined blocks smoulder for the first 4 turns, fading.
  Seed 1700 on the 1586 map: 2-3 plumes at turn 2, about 10 by turn 10, as the town comes back. A house with no
  building near its home (the brick and tile kilns out in the fields) makes no smoke until there is a kiln sprite
  (stage 5). `fx=0` turns it off with the rest.
  *Studio QA, 2026-12-13 (three rounds, fresh reviewer each time, `studio/crew/qc.md` plus a smoke section).*
  - Round 1: SHIP WITH FIXES.
    - The bakery's plume started in mid-air: it was being rebuilt, and the chimney spot measured on the finished
      picture did not fit its roof frame.
    - The smouldering was too dark to see.
    - Plumes were single straight bands.
  - Fixed:
    - A building being rebuilt makes no smoke.
    - Chimney spots apply only to finished pictures; other roofs are found from the picture.
    - Each puff has its own drift and is seen from the roof up.
    - The ash is mid grey, thicker and low, with an ember glow.
    - Large ruins (the cathedral) always smoulder, from up to three places.
  - Round 3 still found:
    - Plumes drawn as balls on the whole-city view, fixed by keeping the far-view enlargement at 2.4×.
    - The dark plume's foot reading as a smear, fixed by making dark smoke thinner.
    - The last two fixes were checked by eye, not by a fourth reviewer.
  - Dark smoke was checked by placing one plume by hand: no forge, kiln or smokehouse stood under a roof in seed 1700.
  - Cost:
    - Out of view a ruin puffs nothing.
    - The ruins share 280 puffs, a third of that on wide views.
    - Drawing the smoke, timed in the page with every ruin smouldering: about 1 ms a frame at worst (5-6.5% of a
      frame on the cathedral and whole-city views).
    - Page errors: none.
  - Not this change, found on the way:
    - Raw good ids in the ticker (`fired_brick`, `cut_timber`).
    - Farm buildings standing on crop rows.
    - The "city" view (zoom 0.15) takes about 360 ms a frame with or without smoke.
- **Work at building sites** (`obras`): dust, a hammer's spark, a pile that grows. Hammering is heard only when
  the camera is near.
  *Built (2026-12-13):*
  - The server lists, each turn, the houses drawn en obra whose work went forward in that turn (`ashes_view.view`
    "busy", sent as `works_busy`). A work goes forward when its materials keep pace and its owner pays a turn of
    labour (`obras.advance`). The view sees it as the work's `turns_left` falling since the turn before.
    `last_progress` is no sign: a work opens with it set, and materials coming in alone set it (code review,
    2026-12-14; `tests/test_ashes_view.py`).
  - Only those sites work. A site whose work is waiting is quiet.
  - The crews work from dawn to dusk:
    - pale dust rises at the house's foot and drifts with the wind;
    - every second or two a hammer blow on the roof timbers (found from the house's picture): a small brief flash
      and a few pale wood chips. Brown chips vanished against the timber, and a four-pointed star read as a
      "sparkle" icon (studio QA, 2026-12-13).
  - Each site's dust and chips are drawn in the depth order, just after its own house, so whatever stands in front
    covers them (studio QA, 2026-12-13: drawn last, the dust veiled the trees and houses before the site).
  - Only the sites in view work, and only at zoom 0.35 and closer. From further off the dust read as texture and
    cost frames for nothing (same review), so there the scaffolding and the smoke carry the picture.
  - Capped at 320 dust puffs and 300 chips. Timed at up to 0.7 ms a frame at the widest zoom it shows, 0.1-0.3 ms
    closer in.
  - In seed 1700 nearly every open work goes forward every turn (32-34 works, about 80-106 houses), so here it
    reads as "the town is rebuilding". A stalled site would go quiet.
  - Only on the 1586 map: the standing city of 1600 draws no works yet.
  - Studio QA, 2026-12-13, two rounds:
    - Passed: dust only at working sites, reads as dust, hides nothing, none at night, none on wide views, the
      town reads as rebuilding.
    - Fixed after the second round, checked by eye in a burst of frames, not by a third reviewer: the glint.
    - Not shown in a still: a tree or house in front of a working site covering its dust. A person walking in
      front was seen drawn over it.
  - Not built:
    - The growing pile: the stages of the works art already show it.
    - Hammering heard near the camera: there is no hammer sound yet, and sound that depends on where the camera
      is belongs to stage 3.
- **Crowds follow the city**: the market is full when trade is high and the streets empty when contentment is low;
  a crowd on the wharf when the fleet comes in; fewer people out at night.
  *Built on branch `fx-crowds` (2026-12-14).*
  - The server reads each turn (`spectate.py _crowd`, from the turn logs alone, so a second look gives the same
    answer) and sends three figures. The market's pull: this turn's trade against the mean of the last
    `CROWD_TRADE_MEMORY` turns (8; 0.5 at the usual, 1 at twice the usual or more). The wharf's pull: fleets bound
    for Cartagena that left the log this turn, over `CROWD_FLEETS_FULL` (8). The town's contentment. In seed 1700
    trade runs 2,500-8,700 a turn, fleets come home in about half the turns (up to 13 at once), and contentment
    runs 0.41-0.83, so all three move.
  - The page keeps the share out of doors: everyone by day, a quarter at night, ramping over dawn and over dusk
    (0.66-0.84 of the turn, with the sky). In an
    unhappy city it falls to 45% (contentment 0.35 or below; everyone out at 0.75). Each person keeps a place in the
    order, so the same people stay in. Going in is a few steps to the nearest door and a fade; she steps out of her
    own door next morning.
  - By day, of those out, up to 40% gather at the market stalls (`puesto_*`, the market building) and up to 22% at
    the piers, sheds and cranes (3% always). Each crowd strolls over all the walkable ground within 2 tiles of
    its pieces, picking a new tile at each stroll. Ground within 3 tiles of a ship moored at a pier counts twice.
    The rest, and at night everyone out, stroll near home as before. These are named constants at
    the top of the crowd block in `static/spectate.html`; the sprite prefixes that mark a market or a wharf are
    there too, and a map without them falls back to the `market` and `dock` landmarks.
  - A walk to the market or the wharf is a path search across the town, so one is set out per frame. Cost:
    0.2-0.3 ms a frame normally, about 2-2.7 ms a frame for the few seconds of the morning rush, 7 ms at most.
  - `fx=0` leaves the crowd as before: everyone out, strolling near home.
  - Studio QA, 2026-12-14, round 1: SHIP WITH FIXES.
    - Passed: the market fuller on a busy turn, fewer people at night, thinner streets when gloomy, nobody on
      water or roofs.
    - Fixed: the wharf crowd stood in rows at one shed (each person had one point, and many points snapped to
      the same tiles; now each crowd strolls over the ground round its pieces). Dusk could not be told from day
      (the ramp now follows the sky). A knot stayed at the waterfront stall at night (the stalls and the wharf
      draw only by day).
    - Not this branch: the ticker's raw import line ("spread 62%").
  - Studio QA, 2026-12-14, round 2 (fresh reviewer): SHIP WITH FIXES, one minor finding.
    - Passed: market busy against gloomy, dusk visibly between day and night, gloomy thinner but not empty,
      the wharf crowd spread among the sheds and cargo and reading as a landing.
    - Open: nobody walks out on the piers to the moored ships, and the open quay north of the sheds is no busier.
      The piers are not walkable ground in the map, so the crowd cannot reach them yet.
    - Observations, not this effect: on an ordinary turn the market looks about as quiet as on a gloomy one
      (busy turns may be rare in real runs); the night tint is light.
- **Shoreline foam** along beaches and at the wall's foot; a wake behind a moving ship.

### Stage 3: sound with places and events
- Volume by camera: the harbour (surf, gulls, rigging) is louder near the water, the market's murmur louder near the market.
- Event sounds from the turn log: a cannon salute when the fleet arrives, hammers at works, carts, a dog.
- Street cries in Spanish, short and rare: "¡Agua fresca!" (an *aguador*), "¡Pescado!", the town crier for news.
  A handful of clips, each with a cooldown.
- Music cues: the fleet, a festival, the end of a rest.
- A mixer from the URL: `vol` (music), `amb` (ambience), and a later `sfx`.

### Stage 4: light and weather
- **Night with lights**: a darker blue, and warm points at the gates, windows and wharf torches, replacing the
  flat tint. Long shadows at sunset.
- **Rain by season**: the wet season brings squalls (streaks, a darker sky, people hurrying, rain on the
  sound bed). A turn is a season on the calendar (`UNITS_AND_TIME.md`).

### Stage 5: animals and trades (needs art)
Pelicans and gulls over the harbour, vultures over the slaughterhouse and the market, dogs, chickens in the yards,
*aguadores* with donkeys (water came by carrier: `LORE_1586.md`), vendors who stand and gesture. Sprite sheets
through the studio's flow.

## Gates for each stage
1. No page errors in the standard and real-plan maps (`tools/qa/shots.py` views).
2. Frame rate not worse than before by more than 10% on the widest view.
3. QA reviewer's verdict SHOW on the stage's views.
4. Daniel watches and listens; his word is recorded in the studio log.
5. Sound stages: a run of at least one hour with the tab in the background part of the time, then the music and
   bells checked for drift or stacking.
