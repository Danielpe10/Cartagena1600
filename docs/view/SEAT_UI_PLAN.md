# The seat's screen: a plan

*Written 2026-12-22. Ruled the same day: Daniel took every proposed answer of section 7 ("yes to all proposed answers"; ruling V21) and said the freeze's timing is not material to this work. S1, the dock, and S3, the places on the map, were built the same day; on 2026-12-23 the lots moved to the buildings that stand in 1586 and S4, the sheets from data, was built, then the rest of S2 and S5 but for the host's move (section 5). The statements about what exists were read from the code on `main` at `12a1371`; no page was opened or measured for this plan.*

Daniel's ask, 2026-12-22: a professional display of the player's actions. A map with the place in town of the player's own house, of the other houses and of the works. Tabs at the bottom, CHARACTER, HOUSE, GUILD, CABILDO, and under them the sub-tabs each needs, such as one for each shop or building owned. "So that players can actually play."

## 1. What exists

| Piece | Where | What it does |
|---|---|---|
| The seat's host | `c1600/server/seat_play.py` (started by `tools/seat_play.py`) | Serves `/play` (the isometric page) and `/play3d` (the 3D page), each with the desk added; the routes `/api/seat/state`, `/api/seat/preview`, `/api/seat/decide`; takes over the step route so a turn passes only when the desk is sealed |
| The desk | `static/seat.js` (326 lines) | One button, "Tu despacho", that opens one window over the whole city. In it, from top to bottom: the four ledgers, letters to answer, every order card, the letter writer, then five folded lists (household and dealings, the projection, the houses of the city, the chronicle) and the seal |
| The order cards | `c1600/server/seat_cards.py` | One Spanish card for each kind of order the engine offers this turn (34 kinds of order), in six sections: Tu taller; Dinero y deudas; Gremio, abastos y obras; Cabildo y Gobernador; Favores y honra; En la sombra. Rebuilt 2026-12-22 (`docs/view/VISTA_PLAN.md`, F) |
| The living town | `c1600/server/seat_town.py` | Traits and a want for each head of house; the rule-played houses write, offer and act toward the person |
| The city in 3D | `static/vista3d/main.js` | Gives the desk two calls only: `step()` and `followHouse(name)`. A double-click on a head of house, a house, the Cabildo or the palace leaves the page for a room or a hall and Esc comes back |
| A house's inside | `/api/spectate/house/<id>` in `c1600/server/spectate.py` | Cash, goods, and each building with its hands, room, condition, material, what it made, what it uses and makes |
| The halls | `/api/spectate/hall/cabildo`, `/hall/gobernador` | Seats, term, election, candidates, motions, tasas; the Governor's treasury, budget, petitions, residencia |
| The guilds | the turn log's `gremios` | Members and events of each guild. No route gives them to a page yet |

## 2. What stops a person from playing well

1. **The desk hides the city.** It is a window over everything. The person reads the town or gives orders, never both.
2. **One scroll.** Every card the turn offers is in one list. Sections help, but the person still scrolls past all of them to find the two that matter.
3. **Nothing is tied to a place.** A card says "Tomar brazos · workshop". It does not say which building, where it stands, or what state it is in. The room that shows this is on another page.
4. **The facts are lines of text.** The household, the dealings and the projection are the model's briefing lines printed as they are. The cabildo and the guild have no sheet at all at the desk; a person learns of a vote from a card.
5. **Other houses are a table.** One row for each house, folded away. Nothing on the map says whose house is whose.
6. **A works has no place on the map.** This is the finding that decides the size of the work. Each house has one home tile, given by the view (`_assign_homes` in `c1600/server/spectate.py`). Every building a house holds stands at that home (`_building_sites`). The 460 houses the 1586 map draws are tied about eight to one of the simulation's buildings, to show fire and rebuilding (`c1600/map/ashes_view.py`), not to say who owns them. The simulation does not use the map, so nothing there can answer "where is my telar".
7. **An order names a kind of building, not one building.** `HIRE` carries `where` (the building type) and `place` (its name). A house with two works of one kind is a case to check before a sub-tab for each building is promised.

## 3. The screen proposed

The city always in view. A bar at the bottom. One panel that rises from the bar and takes about the lower two fifths of the screen, never the whole of it.

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ Casa Aguirre · vuelta 14 de 96 · caja 1.240 pesos     CAUDAL 3º  MANDO 7º  HONRA 2º  SOMBRA │
│                                                                                 ┌────────┐│
│                         the city in 3D                                          │ plano  ││
│              your house and works under your colours                            │ ● ● ○  ││
│              a click on a building selects it                                   │  ○ ●   ││
│                                                              ┌─ selected ─────┐ └────────┘│
│                                                              │ Telar de Aguirre│          │
│                                                              │ 6 de 8 brazos   │          │
│                                                              │ [abrir] [dentro]│          │
│                                                              └─────────────────┘          │
├──────────────────────────────────────────────────────────────────────────────────────────┤
│ Resumen │ Telar │ Sastrería │ Bodega │ Fundar │ Dinero │ En la sombra            ▾ plegar  │
│                                                                                          │
│   the sheet of the chosen sub-tab: its facts on the left, its order cards on the right   │
│                                                                                          │
├──────────────────────────────────────────────────────────────────────────────────────────┤
│ PERSONA │ CASA │ GREMIO │ CABILDO      ✉ 2 cartas      2 de 3 órdenes   [ Sellar la vuelta ]│
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

**Always on screen:** the house, the turn, the cash and the four ledgers at the top; the four tabs, the letters waiting, the count of orders chosen and the seal at the bottom. The orders chosen so far show as chips beside the seal, so the person sees the turn they are about to seal from any tab.

**The four tabs and their sub-tabs.** The names are in Spanish, as the rest of the seat. This is a first sorting of the 34 kinds of order; each card is checked against it in stage 1.

| Tab | Sub-tabs | Facts shown | Orders and letters |
|---|---|---|---|
| **PERSONA** | La cabeza · La familia · Tratos · Los libros | The head of house, age, temper; the children and who is of age to marry; the record with each other house; the four ledgers and the deeds written in them | `GIFT`, `PROBANZA`; letters of words, marriages; answers to letters |
| **CASA** | Resumen · one for each building held · Fundar · Dinero · En la sombra | Resumen: cash, income and costs, debts, stock, the three-turn projection. A building: hands and room, condition and material, what it uses, what it made, the price of its good. Dinero: censos and loans | A building: `PRICE`, `DUMP`, `HIRE`, `FIRE`, `STOCK`, `REPAIR`, `REBUILD`. Fundar: `FOUND`. Dinero: `CENSO`, `REDIMIR`, `REPAY`, `DEMAND`, `FORGIVE`, loan letters. En la sombra: `SMUGGLE`, `OVERCHARGE` |
| **GREMIO** | Mi gremio · Abastos y obras · Los gremios de la ciudad | Members, the floor, who keeps it; the open contracts and bids; rivals and partners in the house's trade | `GREMIO`, `JOIN`, `LEAVE`, `BID`; the guild letter |
| **CABILDO** | El Cabildo · El Gobernador · Justicia | Seats, the term, the next election, candidates, the last vote, motions, tasas; the Governor's treasury, petitions, the house's favour and licence | `STAND`, `WITHDRAW`, `VOTE`, `AYE`/`NAY`, `TASA`, `BREAK`, `NOMINATE`, `INSPECT`, `PETITION`, `RESOLVE`; Justicia: `DENOUNCE`, `BRIBE` |

A sub-tab with an order to give this turn carries a dot. A sub-tab with nothing to do still shows its facts.

**The map.**
- The player's house and each of its works carry the house's colours. Choosing a building's sub-tab turns the eye to that building; a click on the building opens its sub-tab.
- A switch shows every house's mark at once: rivals in the player's trade, partners, members of the player's guild, the seats of the Cabildo.
- A click on another house's building opens a small sheet: the house, its head with his traits and want, what it makes, the record with the player, and three actions (write a letter, see inside, show its other buildings). It shows only what the table "Las casas de la ciudad" shows today. Its books stay closed unless a spy opened them.
- A small plan of the town in a corner, with the same marks as dots, for finding a place fast.
- "Ver por dentro" opens the room without leaving the page's state (today it is another page and Esc reloads the city).

## 4. Three ways to build it

| | What | For | Against |
|---|---|---|---|
| **A. Dock the desk** | Keep `static/seat.js` and its three routes. The window becomes the bottom bar and panel; the cards are sorted into the four tabs; the 3D page gains a few calls (mark a house, turn the eye to a place, report a click) | Small. View only. Playable within days. No change to the host or the engine | Building sub-tabs are thin: the facts are still text lines. Works still have no place of their own |
| **B. A seat page of its own, in stages** | A's dock first. Then the host gives the state in parts a page can lay out (persona, casa with its buildings, gremio, cabildo) in place of text lines; the view gives each works a lot; the seat's script is split into files under `static/seat/`; the host moves from `tools/` into `c1600/server/` | Each stage is playable and shown to Daniel. Ends at the screen in section 3. Uses what is built: the cards, the room and hall data, the 3D city | Medium to large. Touches `static/vista3d/main.js`, which another session is working in (`vista-3d-faces`) |
| **C. A flat plan as the board** | The main map is a drawn plan of the town from above, each lot a thing to click; the 3D city is a backdrop or a second page | The clearest to read and the cheapest to draw. Lots and owners are natural on a plan | Against ruling V19 (the 3D view is going to be the only view of the city). Needs new art through the studio's gates |

**Recommended: B.** Its first stage is A, so nothing is lost if the later stages change. C's best part, the small plan in the corner, is kept inside B.

## 5. The work in order

Each stage is built on the 1586 start, shown to Daniel from a live link, and merged before the next. None of it changes the simulation: every order is still the engine's own example with the person's figure, and still passes the scribe's preview and the same gates.

| Stage | What | Touches | Done when |
|---|---|---|---|
| **S0** | Daniel's answers to section 7 | this page | The answers are written here and in `docs/project/DECISIONS.md` |
| **S1. The dock** | The bottom bar, the four tabs, the sub-tabs as far as today's data allows, the letters as a drawer, the seal and the chosen orders always in view, the city never covered. `seat_cards` gives each card a tab and a sub-tab | `static/seat.js`, `tools/seat_cards.py`, `tests/view/test_seat_cards.py` (every kind of order lands in exactly one sub-tab) | Daniel plays ten turns on `/play3d` without opening a window over the city |
| **S2. The house by building** | `/api/seat/state` gives the house in parts: each building with its figures (as `_house_room` reads them), the money, the stock. One sub-tab for each building, with its facts and only its orders. The case of two works of one kind settled (finding 7) | `tools/seat_play.py`, `static/seat.js`, `tests/view/test_seat.py` | Every figure on a building's sheet is the turn log's; an order given from a building's sheet reaches that building |
| **S3. Places** | A lot for every works, kept by the view for the run (question 2). The house's colours on its buildings; the switch for all houses; a click selects; a sub-tab turns the eye; the small plan; the other house's sheet. New calls on `window.Vista3D` | `c1600/server/spectate.py`, `static/vista3d/main.js`, `static/seat.js`, the view's drift fixture if the answers change shape | From the map alone the person can say which buildings are theirs and whose the house next door is; frame time on the widest view no worse by more than a tenth |
| **S4. The other three sheets** | Persona, Gremio and Cabildo laid out from data, not from text lines: the household from the turn log's `people`, the record from `relations`, the guilds from `gremios`, the Cabildo and the Governor from what the hall routes already read | `tools/seat_play.py`, `static/seat.js` | No sheet prints a briefing line as it is |
| **S5. Finish** | Keys (1 to 4 for the tabs, Enter to seal); the screen at 1366 by 768 and 1920 by 1080; empty states; the first turns' hints; the room opened in place; the seat's script split into `static/seat/`; the host moved into `c1600/server/`. Studio QA's note on the look; `c16-qa` on the code | as named | A person who has not read the code plays Act I to its end, as in F (`docs/view/VISTA_PLAN.md`) |

**S1 as built, 2026-12-22.** `/play3d` now loads `static/seat/dock.js` in place of the desk; `/play` keeps `static/seat.js` unchanged. The bar holds the four tabs, the house with its turn and cash, the four ledgers, the letters, the count and the seal. The panel takes two fifths of the window's height and the picture gives up that room, so the city is never covered; "plegar" folds it. `tools/seat_cards.py` gives every card a tab and a sub-tab (`PLACE`, `place`), and `/api/seat/state` now carries the house in parts (`casa`, what the house's room reads), the guilds, the tabs and the goods' names.

- Part of S2 came with it, because the data was already there: CASA has a sub-tab for each works the house holds, with its hands, what it uses and makes, what it made and its state. An order that names a works is on that works' sub-tab; so are the price and the clearance of what it makes and the input it uses. Two works of one name share one sub-tab (finding 7, still to settle).
- Of S4, the Cabildo's and the Governor's facts are read from the hall routes, and the guilds from the turn log. The family and the dealings are still the briefing's lines.
- The letters are a sheet of their own, opened from the bar; it opens by itself when a letter waits. The seal opens the scribe's sheet: what will pass, what will be refused, then "Enviar y pasar la vuelta".
- A link opens one place: `/play3d?tab=cabildo&sub=justicia`, `/play3d?tab=cartas`.
- Checked: `tests/view/test_seat_cards.py` (every kind of order has one place on the screen) and `tests/view/test_seat.py`; `node tools/qa/seat_dock.mjs`, which opened a 1586 game as Casa Aguirre in Chrome, drew all 18 sheets, and played three turns by clicking a card, the scribe and the seal, with no page error.
- Not checked: Daniel's ten turns, which close the stage; studio QA has not seen the look; no game was played to the end of the act on the dock; nothing was measured for frame time.
- Not in S1: marks on the map, the click on a building, the small plan (S3); the room opened in place ("ver la casa por dentro" still leaves the page, as before); keys for the tabs (S5).

**S3 as built, 2026-12-22.** Every works has a place of its own, and the map says whose each is.

- The lots are the view's (`c1600/server/spectate.py`, `_lot`). The first works of a house stands at the house's home, as before. Each further one takes the free tile nearest the home in the district its kind belongs to: a farm in the fields, a bodega or a fishery by the harbour, the rest in town. A lot keeps `LOT_GAP` tiles (4) from every home and lot given before, and a building sold at a remate keeps its lot. The smoke of a second works now rises from its own lot. `/api/spectate/places` gives every house's home and the place of each works.
- `static/seat/places.js` draws the marks. Each place takes the nearest building on the map that no other place has taken, within 4 tiles, and flies the house's colour on a pole over it: the colour of its head's sash, the seat's own in gold, larger and with the works' name. The flags are drawn larger as the eye draws back.
- A finding: at the 1586 start most places have no building near them, because the town is not yet rebuilt. In the game checked, 11 of 52 places stood on a building. The other 41 are drawn as a staked lot, four posts and a cord, with the flag in it. When the map's layer changes, each mark is tied again and moves onto a building if one now stands there.
- A click on a flag or its building chooses the place. One of the seat's opens its sub-tab under CASA. Another house's opens that house's sheet: its row of the houses table, the names of its works (each a link that turns the eye to it), "Escribirle". Nothing of its books is shown (question 5).
- A works' sub-tab turns the eye to its building. "Ver en el mapa" does the same from a works' sheet and from each row of "Las casas"; "seguir a la cabeza de la casa" sends the eye back to the head.
- The small plan stands in the picture's top left corner: the whole map from above, a dot a place (gold for the seat's), a ring where the eye looks. A click on it moves the eye. Under it, "mis obras" and "todas las casas" choose whose flags are shown; the choice is kept in the browser.
- `static/vista3d/main.js` gained four calls on `window.Vista3D` and nothing else: `kit()` (the page's own things, to read), `look(c, r, dist)`, `follow(on)`, `eachFrame(fn)`.
- Checked: `tests/view/test_places.py` (a place for every works, each its own, kept, in its district, clear of the others); `node tools/qa/seat_dock.mjs`, which now also checks that no two places share a building, that a works' sub-tab turns the eye and chooses its place, that a real mouse click on another house's flag opens that house's sheet and on the seat's own opens its sub-tab, that a click on the small plan moves the eye, and that "mis obras" hides the others. Pictures were looked at near and from far.
- Not checked: frame time against the stage's test (no worse by more than a tenth on the widest view), though the marks are one mesh of at most eleven boxes a place; a game long enough for the map's layer to change under the marks; a house with two works of one name; studio QA has not seen the flags.
- Open: the room is still opened by leaving the page (S5).

**S3, the lots from the buildings that stand, 2026-12-23.** Daniel's answer to the finding above: "yes draw lots from the 1586 buildings".

- On the 1586 layer a home or a lot is now the door of a house of the map that stands at the start: sound, neglected or scorched, not a ruin and not an empty lot (`_standing_pools` in `c1600/server/spectate.py`). The door is the nearest street tile, so the head still walks to it. The 40 standing houses nearest the quay (`PORT_HOUSES`) are the harbour's: merchants live there, and bodegas and fisheries stand there. The rest are the town's.
- The pools are read from the map alone, not from the turn, so a game stopped and started again gives every house the same door. The 1600 start and the standard map keep the open tiles as before.
- `/api/spectate/places` names the building of each place (`plot`, its corner on the map), and `static/seat/places.js` ties the flag to that building.
- Farms keep an open field with a staked lot. The estates that stand in 1586 are far beyond the walk to the market (`home_radius`), and the first works of a house is its home.
- This moved the heads: a merchant no longer lives on the quay itself but in a house near it, and a town house lives at a standing building.
- Checked: in a 1586 game at turn 1, 34 of 52 places stand on a building the server named, and the other 18 are farms in the fields. `tests/view/test_places.py` has a test on the real map (every works that is not a farm at a building of its own, drawn, not a ruin). `node tools/qa/seat_dock.mjs` now fails if a named building carries no flag.
- Not checked: a long game. A building the view draws standing can show works or a ruin later, because the 1586 layer ties each map house to a building of the simulation by its own rule; a works' flag can so stand on a house whose state is another works'. Tying a works' flag to the map house that shows its own state would mend that, and is not built.

**S4 as built, 2026-12-23.** No sheet of the dock prints a line written for the brain any more.

- Three sheets did: the family and the dealings under PERSONA, and the books' projection under CASA, all in English. `tools/seat_sheets.py` now reads the same records as data, and `/api/seat/state` carries them as `family`, `record` and `projection`. The three texts are still sent (`household`, `dealings`, `options`) because the desk of `/play` prints them.
- **La familia**: the head (or the steward who keeps the house for an heir under age), the wife, the year; the children in a table with who is of age to marry; daughters married out and kin by marriage, each a link that turns the eye to that house. **Sangre y nombre** is always shown for the seat's own house: nation, the fama the city holds, the true descent that only the house knows, the probanza and what one costs. Of its kin it shows the fama only.
- **Tratos**: a card for each house the seat has a record with, every one and not the six the briefing has room for, the most recent first. Each count is shown once for each side (offers made, accepted and refused, loans, gifts, votes, denunciations, the guild's floor broken, spying found, what was said and proved true or false), then the last four things written. A count the sheet has no word for is shown under its own name, so a new kind of dealing is not lost.
- **Lo que proyectan los libros**: a table, a row for each decision the house could take, with what it makes, sells and takes in, the change in cash against changing nothing (green or red), what is left unsold and the hands. A row the engine calls not possible says why. Where the house has moved its price before, the row says how often the rivals answered in kind.
- The head's temper is named in Spanish here and in the houses table (`seat_sheets.TEMPER`).
- The projection is still written as a table of text by the engine (`c1600/orders/agent_actions.py`, `options`), and the brain adds a column to it (`seen_before`). `seat_sheets.projection` reads that table back and gives nothing if its heading is not the one it knows. Having `options` return rows would be cleaner; it is core and was left alone.
- Checked: `tests/view/test_seat_sheets.py` (the family, the record, the table read from the engine's own three shapes and the brain's added column, and that the dock names none of the three texts). `node tools/qa/seat_dock.mjs` now fails if a sheet shows one of the briefing's phrases, if the books project more moves than the sheet has rows, or if the family sheet is empty; it passed on a 1586 game played to turn 8, and the three sheets were looked at.
- A fault found on the way: after turn 1 the brain's added column made the first reading of the table fail, and the sheet said the books projected nothing. The browser check did not see it then; it does now.
- Not checked: a house with a daughter married out, with kin, with a probanza under way or with New Christian blood was not seen in the browser (the test's own data has them); a record with the Governor; the sheets at 1366 by 768.
- Gremio and Cabildo were already laid out from data in S1 and are unchanged.

**S2's rest and S5 as built, 2026-12-23.**

- **Two works of one name (finding 7, settled).** The engine cannot be told which of two works of one name an order is for: hands hired go to the one with most room, hands let go leave the one with most hands (`c1600/orders/agent_actions.py`). The screen says what is true. The two share one sub-tab, named "Telar ×2"; the sheet shows each on its own, "Telar 1" and "Telar 2", each with its figures, its own "ver en el mapa" and its own way inside, and one line that says where an order lands. On the map each has its own flag, named the same way. Orders that name one building of two would be a change to core, and is Daniel's to ask for.
- **Keys.** 1 to 4 open the tabs (the same key again folds the panel). Enter opens the scribe's sheet, and on that sheet sends the turn once the scribe has read it. Esc goes back: out of a room, out of a sheet, then folds the panel. No key acts while a field has the keyboard.
- **The first turns' hints.** In turns 1 to 3 one line over the sheet says what to do now (choose orders, a letter waits, seal). Its cross closes the hints for good (kept in the browser).
- **The room opened in place.** "Verla por dentro" and "ver la sala" no longer leave the page. The 3D page draws the room in a frame over the picture, without its own bars, and the dock stays. "Volver a la ciudad" or Esc closes it; so does a turn passing. `static/vista3d/main.js` gained `embed=1`: the framed room hides the page's bars, has no link back of its own, and hands Esc to the seat's screen.
- **The two sizes.** At 1366 by 768 and 1920 by 1080 the seal is whole at the bar's end, the tabs are not squeezed, the picture keeps more than 200 px and no sheet spills sideways.
- **Empty states.** Every sheet with nothing to show says so and says where to look; none was found blank.
- **The script split.** The seat's screen is three files under `static/seat/` since S1 and S3 (`dock.js`, `places.js`) with `seat_cards.py` and `seat_sheets.py` behind them (in `c1600/server/` since 2026-12-23); `static/seat.js` is the desk of `/play` and is left as it is (ruling V21, answer 6). `dock.js` was not cut further.
- **The host moved into `c1600/server/`, 2026-12-23** (Daniel: "yes do the host move in its own pull request"). Five modules went together, names kept: `seat_play.py`, `seat_desk.py`, `seat_cards.py`, `seat_sheets.py`, `seat_town.py`. The two the agents' tools also run on (`seat_desk.py`, `seat_town.py`) went to the server with the rest: `seat_desk.py` runs the brain for the neighbours, so it can sit in no layer under the brain, and the tests' area rule already counted it as the view's. `tools/agent_cases.py`, `agent_briefings.py` and `local_model_check.py` import it from there. `tools/seat_ledgers.py`, eight lines that only passed on `c1600/systems/laurels.py`, is gone. `tools/seat_play.py` and `tools/seat_desk.py` stay as starters of a few lines, so every command written down still works. The test that the seat shows the head the game drew moved from `tests/core` to `tests/view/test_seat_town.py`, since a core test may not import the view. What it costs: a saved game is checked against the code under `c1600/` (the brain apart), so any later change to these five files makes an earlier save one that cannot be continued; the host keeps such a save beside the new one as `.world.old`. Nothing in the simulation changed.
- Checked: `node tools/qa/seat_dock.mjs` now presses the keys with the browser's own key events, opens the room and the hall in their frame and closes them, measures both sizes on four sheets each, and reads the page again with the seat's first works doubled to check the shared sub-tab, the two blocks, the two flags and that the second's "ver en el mapa" chooses the second. It passed on a 1586 game; the pictures were looked at. `tests/view/test_seat.py` holds the hooks.
- Not checked: a real house with two works of one name (none in the cast at the start; the check doubles one in what the page is told); Daniel's ten turns on the dock; a person who has not read the code playing Act I to its end, which is the stage's own test.

**The two reviews, 2026-12-23.**

- `c16-qa` read the branch at `08dedf4` and gave AMBER (`docs/archive/reviews/2026-12/2026-12-23_c16-qa_seat-ui.md`). Mended after it: Enter held down passed the turn before the scribe's sheet could be read (a held key is now one press, and Enter sends only once the sheet has been on the page a moment); a works' lot could move when a game was stopped and continued (the lots are now kept on the world, `sim.view_lots`, as the 1586 layer keeps what it has seen, so a save holds them); homes doubled up if more houses asked for the harbour than it has standing doors (they now go on to the open tiles); the new test left the real map loaded for later tests. Its claims that held: nothing of the simulation differs from `main`; homes are stable and unchanged off the 1586 start; the projection read 1,536 real rows with no misreading; nothing private of another house reaches the seat; the new route and the framed room are safe.
- Left as found: the recorded run `tests/view/fixtures/view_1586_s1700.jsonl.gz` holds the homes of the day it was recorded, so a replay shows the heads where they lived then; `PORT_HOUSES`, `DOOR_REACH` and `LOT_GAP` are constants in `spectate.py`, not in the map's world file; no test of the gate presses the keys (the browser check does, and is run by hand).
- The look was read by an independent reviewer against `studio/crew/qc.md`, from the browser check's pictures: SHIP WITH FIXES. Mended after it: Georgia's old-style figures, whose zero read as the letter o, are now lining figures; the projection shows the difference against changing nothing in a column of its own; the other houses' banners are larger, to keep their colour from far; a sheet that runs on under the bar fades instead of being cut; what was written to the house has its own heading on the letters' sheet; the first turns' hint shows only on the tabs' own sheets; the check takes no picture before the town is drawn.
- Left as found, for Daniel's look: the help line of the 3D page lies over the foot of the picture for its first ten seconds and names keys the seat does not use; the top bar says "turno" and "PoE" where the dock says "vuelta" and "pesos"; name tags can lie on one another where places are close; from far the other houses' flags are still small; the room is small in its frame and a tailor's shows no cloth or people; at 1366 by 768 the picture is about 325 px high once the plan and a speech bubble are on it.

Sending the head of house by a click (question 17 of `docs/view/VISTA_PLAN.md`, "F2") stays apart. S3's click on a place does part of what it asked.

## 6. Rules that hold

- The view only reads. The lots of S3 are the view's, as the homes are; the simulation, its log and the golden run do not change.
- Sombra stays secret until the act closes. Another house's books stay closed.
- Looks are approved by Daniel from a live look. The bar, the panel and the marks are a look.
- The freeze of 2026-12-24 does not hold this work back (Daniel, 2026-12-22: "timing freeze not material"). The stages follow one another without waiting for the release candidate.
- The isometric seat at `/play` is frozen with its page. The new screen is built for `/play3d`.

## 7. Questions for Daniel

**All eight answered 2026-12-22: "yes to all proposed answers".** On question 8 he added that the freeze is not material: the work goes on stage after stage.

| # | Question | Proposed, and taken |
|---|---|---|
| 1 | Which way: A, B or C? | B, in the stages of section 5 |
| 2 | Does each works get a place of its own on the map? If yes: workshops and mills on lots in the house's own district, bodegas by the harbour, farms outside the wall, each fixed for the run by the view. If no: every building stays at the house's home, as now, and only the sub-tabs tell them apart | Yes |
| 3 | The tabs' names: PERSONA · CASA · GREMIO · CABILDO, in Spanish as the rest of the seat? | Yes |
| 4 | Where the shadow goes. Smuggling and overcharging under CASA as "En la sombra"; denouncing and bribing under CABILDO as "Justicia"? Or a fifth tab? | As written: no fifth tab |
| 5 | What a click on another house shows: what the table "Las casas de la ciudad" shows today, and nothing of its books without a spy? | Yes |
| 6 | The isometric `/play`: left as it is, the new screen on `/play3d` only? | Yes |
| 7 | The small plan in the corner: wanted? | Yes, in S3 |
| 8 | S1 before the freeze of 2026-12-24, or all of it after the release candidate? | S1 before, the rest after. **Daniel: the freeze is not material; keep working** |
