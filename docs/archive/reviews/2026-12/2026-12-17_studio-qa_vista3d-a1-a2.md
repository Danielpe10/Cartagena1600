# Studio QA: Vista 3D, the screen (plan A1) and the notables (plan A2)

*2026-12-17. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: `6f7375a` (the screen, A1) and `8273554` (the notables, A2), reviewed in a worktree at `a6b1c83`. Reviewed live on a server of my own (offline brain, the real map, 1600 layer, turns 1 to about 130), in a hidden Chrome on the real graphics chip. The page was sampled every 0.2 s, and in two runs every frame. The isometric page `/spectate` on the same server was put beside it, and both pages' code was read. The builder's account (`docs/shots/vista3d/2026-12-17/README.md`, sections "The screen" and "The notables") was read as claims to test. Filed as returned; nothing here has been fixed.*

*Standing of this note: Daniel approved both steps in session today. So this is advice for follow-up, not a gate. Approval of looks is Daniel's alone.*

**Verdict:** SHIP WITH FIXES. The bar, the cards, the deals, the ticker and the turn bar are all there. They move with every turn, and `panel=0` clears them. The notables walk their rounds. At 12 seconds a turn they speak, and I saw no line of theirs held into the night. Three things are wrong:

- The screen shows English words and raw ids to the viewer, in the cards as well as the ticker. The builder's account says the raw ids are only in the ticker.
- The page draws every speaker's bubble at once and keeps none of them apart, so bubbles, money numbers and name tags run over each other and off the edge of the picture.
- **Broken:** the notables never speak at all when a turn is shorter than about 6.5 seconds. The `+` key can bring a turn down to 3 seconds, which is the speed the builder used for the live test of A1.

A1's own test, "everything the isometric page told them", is not fully met either: four things the isometric page shows are missing (finding 4).

**First three follow-ups:** (1) Spanish names for the goods and accounts in the order results, the ticker and the deals (finding 1). (2) One rule for labels: keep each bubble and tag inside the picture and apart from the others, and check money numbers against what is already drawn, as the isometric page does (finding 2). (3) The notables' rule for when a line may start, so that it holds at any speed (finding 3).

## What was reviewed, and how

- The builder's pictures `33_screen_plaza.jpg`, `34_screen_off_plaza.jpg`, `35_screen_harbour.jpg`, `36_screen_live_turn41.jpg`, `37_screen_live_money.jpg`, `52_notables_stonemasons_live.jpg` and `53_notables_dhyna_luna_school_live.jpg` were each looked at whole and then corner by corner.
- My own server: `play_server.py --spectate --map cartagena_real`, offline brain, on a port of my own. It played from turn 1 to about turn 130. I stopped it at the end.
- **Live probes** (a hidden Chrome on the real graphics chip, 1920 by 1080). A script read the page every 0.2 s: every bubble, money number and name tag that was showing, with its box; the turn bar, which gives the hour of the turn's day; the top bar's width against its box; and the card, deal and ticker text. It took a picture of the first moments where something collided. The runs:
  - the plaza at 3 s a turn for 90 s and for 180 s;
  - the stonemasons and María Mulata (`at=149,260,22`) at 12 s a turn for 300 s, at night (`day=0.95`) for 60 s, and without the notables (`notables=0`) for 30 s;
  - the follow camera (`follow=1`) at 12 s a turn for 300 s;
  - `panel=0` for 25 s;
  - 1366 by 768 for 40 s.
- **Every-frame runs** for the notables. A small loop in the page recorded every frame in which a notable's bubble was showing, with the hour: the follow camera at 12 s a turn for 300 s (12,288 frames), and the stonemasons at 6 s a turn for 150 s (4,844 frames).
- The text the server hands the page (`/api/spectate/thoughts`, `/api/spectate/state`) was read at turn 103: 300 thoughts, the deals and the news.
- The isometric page: one still picture on the same server (turn 28), and its code (`static/spectate.html`: `drawActor`, the money numbers, `updateBubble`, `setStatus`) read beside the 3D page's (`renderHud`, `renderTurn`, `addCard`, `coin`, `place`, `renderLabels`, `updateNotables`, `pickFollowed`).
- Not done: sound. A real OBS source. The 1586 layer. A model brain: with the offline brain the voices are the server's stock sentences, which bears on G5.

My pictures and probe files are in a scratch folder on the review machine (`logs/qa_2026-12-17_a1a2/`, ignored by git), not committed. They are named below by short name.

## Findings, in order of weight

**1. FAULT (A1; G1, G2). English and raw ids reach the screen, in the cards as well as the ticker.**
- **Cards.** When an order is refused, the reason names the good by its id, in English:
  - `36_screen_live_turn41.jpg`, right, Destilería Pedraza card: "el insumo (molasses) alcanza para 0".
  - `52_notables_stonemasons_live.jpg`, top card (Casa Rondón): "(molasses)"; bottom card (Panadería La Hogaza): "(flour)".
  - `53_notables_dhyna_luna_school_live.jpg`, top card (Ahumadero El Humo): "(salted_fish)"; bottom card (Herrería de Herrera): "(iron_ingots)".
  - Mine: `masons_s12_coinbubble_0`, top card: "(cured_tobacco)". `follow_s12_bubblecut_1`, top card: "(cured_meat)". At turn 103 the server's thoughts also carried "(cloth)".
  - The text is written by `c1600/orders/agent_actions.py` (the "primero insumo, después brazos" refusal) and printed as it comes by `addCard`.
- **Ticker.** The royal store's purchases carry raw ids and an `@`:
  - `36_screen_live_turn41.jpg`, bottom right: "Depósito real: compró 8.0 cut_timber de Aserradero del Río @ 3.66".
  - Mine: `small1366_end`, bottom right: "compró 3.7 fired_brick de Horno de Ladrillo @".
  - At turn 103 the news also had "Importación ordenada: … (costo 23.1 PoE, llega vuelta 107, spread 36%)", where "spread" is English.
- **Deals.** "Casa de Moneda → CORONA: 2 lingotes de oro a …" appears in every one of the builder's screen pictures (lower right) and in all of mine. `_PARTY` in `c1600/server/spectate.py` maps `CROWN` to "la Corona", but the ledger's account is called `CORONA`. `EXTERIOR` and `CAMPO` are not mapped either.
- The isometric page shows the same text, so this is not a regression. But A1's test is "no raw ids", and to a viewer it does not matter which side wrote the word. The builder's account says the raw ids come only through the ticker. They also come through the cards and the deals.

**2. FAULT (A1; E4, G4). Bubbles, money numbers and name tags run over each other and off the picture.**
The isometric page shows one bubble at a time, from a queue. It checks each money number against those already drawn and against the top bar. The 3D page shows every speaker's bubble at once, and nothing keeps them apart:
- **Bubble over bubble.**
  - `36_screen_live_turn41.jpg`, top centre: El Gobernador's bubble covers Cacao del Orinoco's, so only "da la" of that line shows.
  - Measured: two bubbles overlapped in 72 of 784 samples on the plaza at 3 s a turn (up to 5 bubbles at once), in 15 of 1,349 at the stonemasons and in 19 of 1,354 in follow mode at 12 s a turn.
- **Bubble cut by the edge of the picture.**
  - Mine: `plaza_late_s3_bubblecut_0`, top right: the bubble starts at "taberna: pescado ahumado se vendió…", so the speaker's name and the first words are above the picture.
  - Mine: `follow_s12_bubblecut_1`, top centre: "CAÑAVERAL DE RÍOS" is half cut.
  - `36_screen_live_turn41.jpg`, bottom right: Empresa Tabacalera's bubble is cut by the foot of the picture.
  - `place()` keeps a bubble inside the left and right edges only, never the top or the foot. A bubble crossed an edge in 209 of 784 samples on the plaza at 3 s a turn.
- **Name tags cut.** `36_screen_live_turn41.jpg`, right edge: "Bosque de Quina An". Tags are not kept inside the picture at all.
- **Money numbers on bubbles and on each other.**
  - `36_screen_live_turn41.jpg`, centre left: "+41" is printed across Ahumadero El Humo's line ("Que co[+41]l vino"); centre: "+535" with "+40" on top of it.
  - Mine: `masons_s12_coinbubble_0`, centre: "+286" sits on the top edge of Maese Andrés's bubble.
  - The stacking in `coin()` defeats itself. A number that arrives near another starts 18 px higher, but the older one has been rising at 26 px a second: after 0.7 s both stand at 44 px.
- **Two people on one spot.** Mine: `masons_s12_coinbubble_0`, centre: the tag "Ahumadero El Humo" is half under Maese Andrés's bubble, because the house head and the notable stand on the same tile. The builder named this ("nobody is kept off the tile a notable stands on"). On a stream it makes the bubble's speaker ambiguous.
- **Tag over tag.** Mine: `follow_s12_bubblecut_1`, top centre: "Vega de Torquemada" and "Cacao del Orinoco" overlap.

**3. FAULT (A2). The notables never speak when a turn is shorter than about 6.5 seconds.**
- A line may start only if (0.78 − hour) × the turn's length leaves half of the 9-second bubble (4.5 s), and only after 0.08 of the day. That needs a turn of at least 6.43 s.
- Measured at the stonemasons, every frame: at 6 s a turn, 0 notable lines in 150 s. At 12 s a turn in the same place, 8 lines in 300 s.
- The `+` key goes down to 3 s a turn, which is the speed of the builder's own live run for A1. `?speed=` takes any value from 3 up.
- The same sum treats a forced hour (`day=`) as a clock that is running. At 12 s a turn and `day=0.5`, no notable ever speaks.

**4. GAP (A1's test). What the isometric page tells the viewer and the 3D page does not.**
- A mood mark over a speaker's head for 14 s (`MOOD_MARK` in `drawActor`). The 3D page has none; the mood appears only as a word on the card.
- A bankrupt house's people drawn faded. The 3D page draws them like everyone else.
- The followed person's errand, shown in their tag ("name — doing"). The 3D page stores `a.doing` and never shows it.
- A line whose speaker is out of the picture becomes a caption at the foot (the `far` bubble). In 3D the line is simply hidden. The card still carries it, so G3 is kept, but the viewer of the picture does not see it said.
- So the 3D page has the figures, cards, deals and ticker, but not "everything".

**5. WEAK (A2, "a line takes notice of the hour"). The rule knows day from night and nothing more.**
- At 12 s a turn, a line can start only between 0.08 and 0.405 of the day. Measured: the 8 lines at the stonemasons first showed between 0.11 and 0.36.
- The lines name their own hour, though, and the rounds keep their own clock. Doña Dhyna Luna's "Buenas tardes, señor Gobernador" and "¡Qué bonita se pone la tarde aquí!" can be said only in the morning. María Mulata's "¡Agua fresca de la múcura, que el sol aprieta!" was heard at 0.21 of the day by me and at 0.15 by the builder: early morning.
- I did not catch the "tardes" lines live, because Doña Dhyna Luna was elsewhere in my runs. That they can be said only in the morning follows from the code and the measured window. The builder named the clocks being apart.

**6. MINOR (A2). The follow camera can flash a notable's line for one frame after dusk.**
- Every-frame run, follow camera, 12 s a turn: Gaspar's "Más mortero, que se nos seca la cal" showed for one frame at 0.786 of the day, past the 0.78 limit.
- A follow run sampled every 0.2 s caught Doña Dhyna Luna's school line once at 0.988 of the day, which is night.
- A second every-frame follow run of 300 s had no frame at night.
- The cause, in the code: `pickFollowed` gives a fresh 9 seconds to the bubble of anyone who spoke in the last 30 s. It runs after the night check in `updateNotables` in the same frame, so the line shows for that one frame. The next frame takes it down. On a stream that is a flicker, not a line read at night.

**7. MINOR (A1, F1). The top bar overflows.**
- Follow mode at 1920 by 1080: "en vivo · siguiendo a Charcutería La Salchicha · ♪ cli" runs off the right edge (`follow_s12_tagcut_2`, top right). The bar was wider than its box in 1,061 of 1,354 samples.
- At 1366 by 768, which is not part of A1's test: "Casas en quiebra" and the whole status run off the edge (`small1366_end`, top right).

**8. MINOR (F1). The help line sits over the picture in every view.** Lower left, in every screen picture. It is not part of the isometric page. The builder named it.

**9. G5 (the server's text). The same sentence from different speakers.**
- Mine: `masons_s12_coinbubble_0`, right panel: Fábrica Cienfuegos and Saladero El Ancla both say «Anotad esta semana en el libro con tinta buena.» in one picture.
- The same line comes from Saladero El Ancla (33, 35), Casa Rondón (52) and Herrería de Herrera (53).
- Of 300 thoughts at turn 103, 114 were different sentences. "Mis almacenes revientan y la plaza me da la espalda." came 22 times.
- One stock line also has a grammar slip: "se cansan de tanto hoja de tabaco sin vender" (Empresa Tabacalera, my stonemasons run).
- This is the offline brain's stock. A model brain would change it.

## Checklist (`studio/crew/qc.md`)

Buildings, ground, wall and plaza are not this step's subject. They are answered on what these pictures show.

```
A1 PASS
A2 PASS
A3 PASS
A4 PASS
A5 PASS
A6 PASS
B1 PASS
B2 PASS
B3 PASS
B4 CANNOT TELL  no picture shows the whole wall
B5 CANNOT TELL  no picture shows the outside
B6 PASS
C1 CANNOT TELL
C2 PASS  35_screen_harbour.jpg: the boat is on water, the piers run from the quay
C3 PASS
D1 PASS
D2 PASS
D3 PASS
E1 PASS
E2 PASS
E3 PASS
E4 FAIL  36_screen_live_turn41.jpg, top centre: Cacao del Orinoco's bubble under El Gobernador's; right edge: tag "Bosque de Quina An" cut; bottom right: Empresa Tabacalera's bubble cut by the foot. plaza_late_s3_bubblecut_0, top right: a bubble's name and first words above the picture. masons_s12_coinbubble_0, centre: "Ahumadero El Humo" tag under Maese Andrés's bubble. follow_s12_bubblecut_1, top centre: two tags overlap.
F1 FAIL  follow_s12_tagcut_2, top right: the status runs off the bar ("♪ cli"). Every screen picture, lower left: the help line lies over the picture.
F2 PASS  (see the observation on the green cubes)
F3 PASS
G1 FAIL  52_notables_stonemasons_live.jpg, top and bottom cards: "(molasses)", "(flour)". 53_notables_dhyna_luna_school_live.jpg: "(salted_fish)", "(iron_ingots)". News: "spread 36%".
G2 FAIL  36_screen_live_turn41.jpg, ticker, bottom right: "cut_timber", "@". Every screen picture, deals, lower right: "CORONA".
G3 PASS  every bubble seen points at its speaker; off-picture lines are hidden, not left pointing at nobody (finding 4)
G4 FAIL  36_screen_live_turn41.jpg, centre left: "+41" over a bubble's text; centre: "+535" and "+40" overlap. masons_s12_coinbubble_0, centre: "+286" on a bubble.
G5 FAIL  masons_s12_coinbubble_0, right panel: two houses, one sentence ("Anotad esta semana en el libro con tinta buena.")
```

## Each step's test

| Step | Test | Judgement |
|---|---|---|
| A1 | In Spanish, no raw ids, readable at 1920 by 1080 (F and G) | **FAIL**: G1, G2, G4, E4 and F1 above |
| A1 | A viewer learns from the 3D page everything the isometric page told them | **FAIL**, narrowly: the figures, cards, deals, ticker, turn bar and money numbers are there; the mood marks, the faded bankrupts, the followed person's errand and the off-picture captions are not (finding 4) |
| A1 | `panel=0` still clears it for OBS | **PASS**: the bar, panel, ticker, turn bar, help line and money numbers are gone, and bubbles and tags stay (`panel0_end`) |
| A2 | They walk and speak in 3D | **PASS** at 12 s a turn (the stonemasons, María Mulata and Doña Dhyna Luna with her pupils in `53`); **FAIL** under about 6.5 s a turn, where they never speak (finding 3) |
| A2 | No daytime line at night | **PASS** for any line held into the night: none in 1,349 samples at the stonemasons, none in a 60-s forced night, none in 12,288 frames of follow mode. One-frame flashes in follow mode (finding 6). |

## Observations

- OBSERVATION: `panel=0` means different things on the two pages. On `/spectate` it hides only the side panel and keeps the top bar, the ticker and the money numbers. On the 3D page it hides all of them. A stream set up as `/spectate?panel=0` loses the city's figures and the ticker when moved to the 3D page. The plan's wording ("clears it") is what was built; say which is wanted.
- OBSERVATION: "♪ clic para oír" stays in the top bar of any page nobody clicks, which is what an OBS browser source is. The isometric page does the same.
- OBSERVATION: `33_screen_plaza.jpg`, upper right card: "Orden: liquida ladrillo: 2.65 → 2.65 PoE". A clearance sale with no change of price reads as if nothing was done.
- OBSERVATION: the builder's still pictures (33 to 35) show "en pausa · 0 fps" in the bar. The frame count shows only on `shot=` and `fps=1` pages, not on a stream, but it is on the pictures shown for approval.
- OBSERVATION: green flat-coloured cubes stand on the plaza and its apron (`33_screen_plaza.jpg` lower left, `37_screen_live_money.jpg` centre). They are not this step's, but on a still picture they read as placeholders.
- OBSERVATION: a money number rises over a person with no name on it (`small1366_end`, "+344" by the cabildo). The viewer cannot tell whose it is unless the tag is near. The isometric page is the same.
- OBSERVATION: each turn's house lines arrive at its first moment. In 3D that moment is the dark before dawn (the night lasts to 0.08), so most house speech starts in the dark. That breaks no rule, since house lines are not daytime lines.
- OBSERVATION: the notables are in their stand-ins' colours and are hard to tell from the crowd without their tags (`53_notables_dhyna_luna_school_live.jpg`). This is known and waits on the people's art (B1).
- Confirmed from the builder's account: turns arrive and every figure moves; 4 to 6 cards and never one cut off (the isometric page cuts the last card; the 3D page does not); 6 deals; no page errors in any of my runs.

**VERDICT: SHIP WITH FIXES.** The fixes, by item: G1 and G2 (finding 1); E4 and G4 (finding 2); the notables' start rule at short turns (finding 3); F1 (findings 7 and 8). The parity gaps of finding 4 are for Daniel to rule on.
