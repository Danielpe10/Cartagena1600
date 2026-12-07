# FX plan: making the stream view come alive

*Status: stage 1 built on branch `fx-1` (2026-12-07), awaits Daniel. Owner: art workstream (`static/`). Written 2026-12-07.*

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

Since stage 1 the music plays one full pass, rests (default 180 s, `?rest=N`, `rest=0` = never), then plays again.
During a rest you hear only the sea, the wind and the bells. Exposure is roughly halved. Stage 3 adds cues
(the music comes back for the fleet, a festival or the end of a rest), so it arrives when something happens.

## Stages

### Stage 1: wind, clouds, water, the bell (built on `fx-1`)
Code only, no new art.
- **One wind** for the whole town (`windAt(t)`: slow waves plus gusts, 0..1, blowing towards screen right).
- **Trees lean with it**: `palma` most, `arbusto` less, `ceiba` least (`SWAY` table). The foot stays put and the
  crown leans (a shear about the foot), and each tree keeps its own time.
- **Ships roll** a little more in a stronger wind.
- **Cloud shadows** drift over land, roofs and sea with the wind. Each cloud is a soft patch drawn once and then
  only moved; they fade at night. Mostly sun.
- **Wave glints** run faster in a stronger wind.
- **Sound** (`static/ambience.js`, all made in code): the sea (low surf on a swell), the wind (louder and brighter
  with the same wind value), and the cathedral bell: one stroke far off at each turn, three when news arrives.
  The Angelus (three times three strokes) rings at dusk only when a turn lasts 45 s or more, the same threshold
  the music uses for night.
- **Music rests** between passes (above).
- Keys: `m` mutes all sound together.

Checked (2026-12-07, headless Chrome, real-plan map): no page errors. 416 trees swaying and 40 clouds at 82 fps
on the last view. The palm's foot stays fixed. The music rested after one pass (139 s) and came back after the
rest. **Not checked:** how it sounds (nobody has listened yet), the standard map by eye, a run of several hours.

### Stage 2: life tied to the simulation
- **Smoke** from chimneys of buildings that produced something this turn (workshop, bakery oven, lime kiln, tile
  kiln); smouldering blocks after the 1586 fire (`ART_ACT1_ASHES.md`). Drifts with the wind.
- **Work at building sites** (`obras`): dust, a hammer's spark, a pile that grows. Hammering is heard only when
  the camera is near.
- **Crowds follow the city**: the market is full when trade is high and the streets empty when contentment is low;
  a crowd on the wharf when the fleet comes in; fewer people out at night.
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
