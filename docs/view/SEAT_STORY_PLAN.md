# The seat's screen, second part: standing, dials, the plaza

*Written 2026-12-23. Ruled the same day: Daniel took every proposed answer of section 6 ("yes to all proposed answers, keep going with T2"; ruling V24). T1 and T2 are built. It follows `docs/view/SEAT_UI_PLAN.md` (ruling V21), whose five stages are built and merged. Section 6 holds the questions and the answers taken.*

Daniel's ask, 2026-12-23: "even though they're much better, game still feels patchy and convoluted. Take for example the sastrería tab. It has little information on stock, prices, input output, working, throughput, quality. We need two things: more info on actual standing on tabs, easily digestible, and orders easier to give and follow up. Think sliders or things Virtonomics + Victoria 3. We're also missing some market intelligence or market pricing: cloth, clothing demand, price per turn."

He also asked whether there was a plan for this. There was not: the first plan ended with its fifth stage. This page is that plan.

## 1. How it was looked at

Two pieces of work on 2026-12-23, both on `main` after the first plan's merge:

- **A designer's review** of every tab, sub-tab and card, on a new 1586 game as Casa Aguirre (one sastrería), turns 1 to 3, at 1920×1080 and 1366×768. Not seen: a house with two works, a bodega, a farm, a guild, a seat in the Cabildo, a debt, a waiting letter, or any turn after the third. Seven sheets were judged from the code alone because they were empty in that game.
- **An inventory of the data** the game already records each turn, read from the code, to say which figures the screen can show without a change to the simulation.

## 2. What is wrong today

| Where | What the review found |
|---|---|
| A works sheet (CASA · Sastrería) | Five facts: hands, what it uses, what it makes, what it made, its condition. No stock of the input or the output, no asked price beside the plaza's, no wage, cost or margin, no sales. In the game reviewed the house asked 30,19 pesos while the plaza paid 21,25, and only the scrolling line at the top said so. |
| The same sheet, idle | "Hizo —" with no reason. The reason exists, inside a row of the projection on another sheet. "Tomar brazos" could still be chosen though the books said the shop had no cloth to work. |
| The cards of a works | Six cards of equal weight for what are four settings that stay as set: the price, the hands, the input kept in store, and selling off stock. The sheet never shows what is set now. |
| The market | No sheet at all. The plaza's prices are on the scrolling line only, and cannot be read at will. |
| Follow-up | What became of last turn's orders is the fourth sub-tab of CABILDO (Crónica). Nothing on the sheet where the order was given. |
| CASA · Resumen | The best sheet, but every figure is one turn's: no history of cash, takings or price. |
| CASA · Ventas y compras | Empty whenever the house has a works. |
| CASA · Dinero | One card. No list of debts, no interest by turn, no due dates; loans are under Cartas. |
| PERSONA · Las casas | Fifty rows, 1,909 px tall in a panel of 351, with no sort and no filter. |
| PERSONA · Los libros | Repeats the bar. |
| Thin cards | Proposing a guild, a tasa, a petition, a vote, smuggling and founding a works each ask for a number with none of the facts that number depends on (the plaza's price, who else makes the good, today's rate). |
| Words | The page's top bar says "turno" and "PoE"; the dock says "vuelta" and "pesos". Some goods show their code name in the chronicle. |
| **What the player should not see** | The panel "Voces de la ciudad" on the 3D page shows the other houses' plans. It was made for the spectator, and the seat's page shows it too. |
| A small screen | At 1366×768 the sheet is 228 px high and the sastrería needs 446: two of six cards show. |

## 3. What the game already records

Most of what is asked for is recorded each turn and dropped on the way to the page.

| Figure | Where it stands |
|---|---|
| Hands, room, condition, material, made this turn | On the page today |
| The price asked, the three standing settings (price, hands, input), an open repair with its turns left | In each building's row of the turn log; the server's room reader drops them |
| What the hands can make, what each piece takes, input on hand, how many pieces that is enough for | Computed by the orders layer for every works (`agent_actions.buildings_table`); only its text reaches the page |
| Why a works stood idle | In the turn log, as an English line; the view must turn it into a cause and Spanish words |
| Stock of input and output | The house's one store (a house keeps one store for all its works) |
| Sold by good, takings | In the turn log, by good; the trades give price, quantity and seller |
| Wage of a works, unit cost, margin | Not recorded, but the view can work them out: hands × the wage in config, the recipe and the prices paid. The house's totals are exact; a works' share is an estimate and will be marked as one |
| The plaza's price of every good, each turn | In the turn log; the market keeps the whole series and it is saved with the game |
| Volume and sellers by good | In the turn log's trades |
| What the town's people wanted and got, by good | In the turn log (by estate) |
| What became of an order: carried out or refused, why, its effect | Recorded; the preview route and the "last turn" entry drop the fields |
| A house's history of cash, takings, hands | Kept on the house; not sent |
| **Quality** | Off in the simulation (`SKILLS_ENABLED` is false). Nothing to show until core turns it on |
| **Unmet demand for inputs, the sellers' book between turns** | Kept inside the market and cleared each turn, never logged. Showing them needs a simulation change |
| **The wage as an order** | Does not exist: the wage is a figure in config, not something a house sets |

## 4. The screen proposed

### A works sheet: flow, accounts, settings

One sheet for each works, in three columns (two at 1366 px, without the small charts):

```
SASTRERÍA · dañada (piedra) · reparar 246 p     [ver en el mapa] [por dentro]      LA VUELTA PASADA: precio 33,55→30,19 ✓ · hizo 0 · vendió 0
┌ FLUJO ───────────────────────────────┬ CUENTAS (por pieza) ───────────┬ MANDOS (quedan puestos) ──────────────────────────┐
│ TELA      →   TALLER    →   ROPA     │ Pides        30,19  ▁▂▃▅▇      │ Precio  12 ├────●────┼──────┤ 120    30,19 p       │
│ 8 en casa     3 de 18       0 en casa│ La plaza     21,25  ▇▅▃▂▁ ▼47% │               ↑ plaza 21,25   (±30 % por vuelta)  │
│ compra ≤ 9 p  hizo 0 de 4   vendió 0 │ Te cuesta    ~14,2  (estimado) │ Brazos  [−] 3 [+] de 18    jornales 4,5 → 6 p     │
│ tener 40      ▁▁▁                    │ Margen       ~16,0  ▂▁▁        │ Tela    tener [−] 40 [+]   pagar hasta [ 9 ] p    │
│ ⚠ PARADA: no hay tela a 9 p o menos (la plaza pide 8,14)               │ [Liquidar 0 de ropa al 85 %]  [Reparar · 246 p]   │
└──────────────────────────────────────┴────────────────────────────────┴ 2 de 3 órdenes · lo cambiado, en verde ──────────┘
```

(The figures are for the picture only.)

- **Flow** says what came in, what the hands did against what they could, what went out, and in one line why the works stood idle if it did.
- **Accounts** puts the asked price beside the plaza's, with a small chart of each over the last turns, and the cost and margin of a piece.
- **Settings** replace the cards of a works. Each shows what is set now and what it would become; a change turns green and counts as an order, as a card does today. Every order still passes `c1600/orders`: the view sends the same orders in the same words.

### Settings in place of cards

| Order | Today | Proposed |
|---|---|---|
| The price | A percent typed into a box | A slider in pesos, with the plaza's price, a guild's floor and a tasa marked on its track, held inside what one turn allows |
| Taking and dismissing hands | Two cards | One stepper, "3 → n of 18", with the wages before and after |
| The input kept in store | A number, with the highest price fixed | A stepper for the amount and a box for the highest price to pay |
| Selling off stock | A card | A button that says how many pieces and at what price |
| Standing for office, voting yes or no | Cards | Switches |

A setting the books say cannot work this turn is greyed, with the reason.

### Follow-up

- A strip at the top of each sheet: what was ordered there last turn and what came of it.
- After the seal, the turn's report shows first: each order, carried out or refused, and why.
- "La vuelta pasada: tus órdenes" leaves CABILDO · Crónica, which keeps the city's news.
- The host keeps every turn's orders and outcomes for the game, not only the last, and saves them with the desk, so a game continued still has them.

### La Plaza: the market sheet

```
LA PLAZA · vuelta 3       [mis géneros] [todos] [textiles ▾]            alcabala 4 % · flota en puerto · tasas: ninguna
género     precio   usual     8 vueltas   pedido   vendido   faltó   quién vende (el mayor primero)     gremio / tasa   yo
ropa  ★    21,25    40 ▼47%   ▇▆▅▃▂▁      12       9         3       Sastre Ruiz 5 · Roperos 4           —               pido 30,19 ✗
tela  ◆     8,14    14 ▼42%   ▆▅▄▃▂▂      30       30        0       Telar Díaz 18 · Bodega 12           —               compro ≤ 9
★ lo que haces   ◆ lo que gastas   ✗ pides por encima de la plaza          una fila pulsada: su gráfico, sus vendedores, [escribirle]
```

- Prices, the usual price, the series, the volume sold and the sellers come from records that exist.
- "Pedido" and "faltó" exist for what the town's people consume (cloth, clothing, food). For goods only workshops buy, the game does not log what went unmet, and those cells stay empty until core logs it (question 5).
- Each works sheet links to the rows of its two goods.

### The rest, to stop the patchwork

- Remove "Ventas y compras" (the plaza takes its place) and "Los libros" (the bar says it).
- Dinero: a table of debts with the interest, the turns left and the lender; loans asked from Dinero, not only from Cartas.
- Las casas: sort and filter (rivals in my goods, my guild, a match to marry), in a compact row.
- Facts on the thin cards: the plaza's price and who else makes the good on a guild's proposal and a tasa, today's rate on a petition, the saving on smuggled goods, the expected margin on founding a works.
- One set of words: "vuelta" and "pesos" on the seat's page; goods by their Spanish names everywhere.
- The other houses' plans out of the seat's page.
- The history the charts need, kept by the host as short series (cash, takings, costs, hands, and for each works the price, made and sold) and saved with the desk.

## 5. The work in order

Each stage is a pull request that leaves the game playable. None changes the simulation.

| Stage | What it gives | Size |
|---|---|---|
| **T1. A works' standing** | The state carries each works in full (price asked, settings, what it can make, input on hand, the cause of standing idle, an open repair, the plaza's price of its goods, estimated wage, cost and margin). The sheet's flow and accounts columns, and the idle reason | Medium |
| **T2. Settings** | The slider, the steppers, the button and the switches in place of the works' cards; what is set, always shown; a setting the books say cannot work, greyed with its reason | Medium |
| **T3. Follow-up** | The strip on each sheet, the turn's report after the seal, the orders kept for the whole game | Small to medium |
| **T4. La Plaza** | The market sheet, with the series and the sellers; links from each works | Medium to large |
| **T5. History** | The short series kept and saved; the small charts on the works sheet and on Resumen | Medium |
| **T6. The rest** | The empty sub-tabs gone, Dinero's debts, Las casas sorted, facts on the thin cards, one set of words, the rivals' plans hidden, the sheet at 1366 px | Medium |

T1 does not wait on any question below and was built first.

**T1 as built, 2026-12-23.** `/api/seat/state` gives each of the seat's own buildings a `standing` (`c1600/server/seat_sheets.py`, `standing`): the input on hand, bought and at what price; the hands, what they made and what they could; the output in store, sold and taken; the price asked beside the plaza's; the wage, and an estimate of a piece's cost and margin; what is set to stay; an open repair. It is read from the turn log, the turn's trades and the orders layer's own table of works, never from text. The spectator's room (`/api/spectate/house/<id>`) carries none of it. A works that made nothing says why in one line: no hands, no input and no order to buy it, the plaza's price above the house's ceiling, or the input came this turn and is worked the next. Three notes point at what the figures say: it sold nothing because it asks above the plaza, it loses on each piece, or it has input for more pieces than its hands can make. The sheet shows the flow and the accounts to the left of the cards, which stay until T2. Not in it yet: any history (T5), the plaza's "usual" price, and the works' share of the house's overhead in the cost of a piece. Seen on one sastrería only; a farm and a mill use the same code and were not seen. A bodega keeps its old sheet.

**T2 as built, 2026-12-23.** On a works' sheet the cards for the price, the hands, the input and selling off stock are now settings (`static/seat/dock.js`, `mandos`). The price is a slider that reads in pesos, held inside what one turn allows and what the city admits, with the plaza's price and a guild's floor marked on its track; when the plaza is out of reach this turn a line says so. The hands are one stepper for taking and dismissing, with the wages before and after. The input is an amount and the highest price to pay, with a warning when that ceiling is under the plaza's price. Selling off stock is a button that says how many pieces. A change turns green and is one order, exactly the order its card would send; putting a setting back where it was undoes the order; a fourth change is refused with a line. Repairs and rebuilding stay as cards under the settings. Not done: a tasa's mark on the price track (the state does not carry the tasas yet; it comes with the plaza, T4), switches for standing and voting (T6, with the Cabildo's sheet), and greying beyond the line under the hands (a works without input says that more hands will make no more). Seen on one sastrería; a house with two works of one name shares one set of settings, as it shared one set of cards.

**T3 as built, 2026-12-23.** The host keeps a book of orders for the whole game (`c1600/server/seat_play.py`, `S["orders"]`; `seat_sheets.given` and `close`): one entry a turn with each order in the cards' words, the sheet it was given on, whether the gates carried it out, what they said and the figure it set, the letters the same way, and the house's cash at the seal and after the turn ran. It is saved with the desk and read back when a game is continued. The gates' own answer to each order is heard as the orders go through `c1600/orders`; nothing is decided here. On the page (`static/seat/dock.js`): after the seal the turn's report shows first ("El parte de la vuelta": what became of each order, the cash before and after, what each works made and sold, and whether a letter waits), and the bar's "Parte" button opens it again; each sheet carries a strip of the orders given there last turn; CASA has "Órdenes dadas", every turn of the game; the scribe's check passes on the gate, the figure an order would set and what the gate found wanting. "La vuelta pasada: tus órdenes" left CABILDO · Crónica. An order with no verb is now refused in words (it was a server error). Not in it: the turn's money in and out on the report (the house's two figures do not add up to the change in cash, so only the cash is shown), and a report after "Pasar vueltas" (it ends on the sheets as before).

**T4 as built, 2026-12-23.** `/api/seat/state` carries `plaza` (`seat_sheets.plaza`): for every good its price, the usual price, the market's own series (the last twelve turns), what was sold this turn and at what average, the sellers by name with their amounts, what the town's people wanted, got and went without, a guild's floor, a tasa's cap, and the seat's own hand (what it asks, what it will pay for its input). The buyers are not sent, and nothing of another house beyond its name as a seller (V24, answer 3). The bar's "Plaza" button opens the sheet over any tab: a table with the seat's goods first, four filters (all, mine, what the people buy, what ran short), and a row pressed opens the good's chart (with the usual price, the floor and the cap drawn across), its sellers with "ver en el mapa" and "escribirle", and its figures. A works' sheet links to its two goods, and the price slider now marks a tasa. "Ventas y compras" is gone: an order for a good no works of the house makes or uses lands under the plaza's table. Not in it: what went unmet for goods only workshops buy (the game does not record it; the cells stay empty and a line says so), categories of goods, and the Cabildo's tasas on the houses' own sheets. The first turn of a game has one price in each series, so the charts start on the second.

**T5 as built, 2026-12-23.** The host keeps short series, a point a turn, saved with the desk (`seat_sheets.tick`, `S["series"]`): the house's cash, takings, costs and hands, and for each works the price asked, the plaza's price, what it made and what the house sold of its good. A works' sheet draws them as small lines beside "hizo", "vendió", "Pides" and "En la plaza"; Resumen beside the cash, the money in and out and the hands. A line needs two turns. Found on the way and put right: a works whose price the house has fixed sells at that price, and the sheet showed the works' own earlier asking price instead (T1's "Pides" and the plaza's "pides").

**T6 as built, 2026-12-23.** A sub-tab that only holds orders is not shown on a turn with none to give (Favores y honra, Fundar y remates, En la sombra, Abastos y obras, Justicia). Dinero shows what the house owes and is owed (`seat_sheets.debts`: loans with their interest, due turn and turns left; censos with what is behind), and asks or offers a loan by letter from there. Las casas has four filters (all, rivals in what the house makes, its guild, a match to marry) and two orders. The thin cards say what the plaza says of their good: the price and the usual price, who sold it this turn, what the people went without (a guild, a tasa, smuggling, selling over the tasa, founding a works), and today's alcabala on a petition. Standing for the Cabildo and a motion's vote are switches that pick the same cards. On the seat's page the rivals' plans are not shown in "Voces de la ciudad" (V24, answer 4), and the top bar says "vuelta" and "pesos". At 1366 px a works' sheet shows its flow, its accounts and three settings without scrolling; the panel takes a little more of a short screen.

**Left out, and why.** "Los libros" stays under PERSONA: the bar's four books give way to the cash on screens under 1800 px, so the bar no longer says it everywhere. The expected margin on founding a works is not worked out (the card gives the plaza's price of the good). The city's ticker and the halls' own lines still say "PoE" and "turno": they are the spectator's page too. Quality, unmet demand for inputs and a wage a house sets wait on core (question 5).

**After the first play, 2026-12-23 (ruling V25).** Daniel played ten turns and sent three things: an order to take hands was refused and the sheet had not said why the works made so little; a repair that "did not go through"; and Persona, which he wants as one page for each house, "ck3 style", with every message, gift and act on it. What was found, from his own game and from a spare game played to turn 30 through the seat's routes:

- *Why the works made one piece.* Cloth, not the building: the first turns the ceiling on cloth (9) was under the plaza (16), so none came. The gate on hands looks three turns back, so it refused hands after the cloth had arrived. The sheet now has a box, **Qué la frena**, with what binds first (input, hands, damage, sales) and what to do (`seat_sheets.holds`), and the hands' row says before the order is spent that it would be refused (`seat_sheets.hire_no`, from the orders layer's own `hands_used`).
- *The repair.* It was taken, and it is still open: the order said "1 vuelta" (reworded since, see "For core" below), but the works draws its stone, lime, tile, brick and timber a little each turn, shared among every open works of the city. In the spare game a repair of about 220 pesos opened on turn 1 still waited for lime and stone on turn 30, with 7,000 pesos in the house's cash and 13 to 29 of stone sold in the city every turn. The sheet now has a box, **La obra**, with what it waits for and how much of each changed hands this turn (`seat_sheets._work`). The rule itself is core's (below).
- *Words.* A letter is written in a person's words on the chips, the scribe's sheet, the report and the book of orders ("A Bodega Castillo: «Hola»", not "SAY Bodega Castillo"; `seat_cards.letter_words`). An offer's terms and the record's lines read in Spanish (`seat_cards.terms_es`: "un gremio de ropa con precio mínimo de 32 pesos", not "GREMIO clothing postura 32"). "Piedra coralina coralina" is gone. The ticker and the map's label say pesos on the seat's page.
- *Relaciones.* PERSONA's "Tratos" and "Las casas" are one sub-tab, **Relaciones**: the houses in a list at the left (the Governor first; marks for a letter that waits, a rival, kin, a shared guild, a debt; six filters), and the chosen house's page at the right: who it is, what there is between the two (letters that wait, with their answer there; what it wrote; debts; the shared guild; the record, each count for each side; the last things written), and every act open on it this turn, each in a line: a few words, a gift, a loan asked or offered, a guild, a match, an inquiry into its books, a vote, a denunciation, a debt paid, called in or forgiven. An act is the same card or the same letter as elsewhere and counts the same; one that cannot be done says why. A flag clicked on the map and every "escribirle" open this page (`?tab=persona&sub=relaciones&house=<name>`).

**One place for each thing, 2026-12-24 (ruling V26).** Daniel, after four more turns: letters and gifts "only appear in one place on persona relaciones"; the loans' buttons leave Casa · Dinero; Favores y honra is deleted; Abastos y obras "should be better under cabildo"; the sastrería's sheet "deserves some love and organisation"; Relaciones should say "what their attitude is towards us"; and "why 8 only with 22 brazos".

- *One place.* The bar's Cartas button and its sheet are gone: a letter is written, and a waiting one answered, on its house's page of Relaciones, and so is a gift. PERSONA and the Relaciones sub-tab carry a red mark while a letter waits, a strip at the top of Relaciones names who wrote, and a turn that brings a letter opens that house's page. PERSONA is La familia, Relaciones, Los libros. The proof of blood (Probanza) is a card under "Sangre y nombre" on La familia: it is the house's own matter and the cure for a name that is murmured of, so it was moved, not removed. Abastos y obras is a sub-tab of CABILDO. A page whose host was started before this day is given the same screen (`norm` in `static/seat/dock.js`).
- *How a house looks at the seat's.* Each house's page has a first line, "Cómo te mira": a word (from "te tiene por amiga" to "te tiene por enemiga"), the figure, and what it is made of. The figure is the rule houses' own measure, `agent_actions._score`, which they vote by in the Cabildo; `seat_sheets.lean` lists its parts (kin, sales, offers accepted, votes, gifts as they fade; debts unpaid, demands and a broken guild price; what is said of the seat's blood) and a test holds the parts to the measure. A letter of words does not move it, and the page says so. The page also names the house's seat in the Cabildo, its guilds and its name in the city, and the Governor's page his favour.
- *Why 8 with 22 hands.* The works made 16. The "8" was the orders layer's row, which counts no tools; the house held 4.5 tools, which double what the hands make. The sheet now does the works' own sum (`seat_sheets.real_output`: the same factors as `produce`, read and never written) and shows what the hands give, what the input feeds and what a piece takes with the tools held; the gate on taking hands still reads the books' row, kept beside it (`books`).
- *The works' sheet, in order.* A line with its state, material, the hands' skill and the tools; four figures of the turn (made, sold, margin a piece, what the turn left); what comes in, who works, what goes out; then what holds it back beside the account of one piece (input, wages, cost, price, what is left).

- *The store, step by step (the same day, after four more turns).* Daniel: "I've always had tela, so why is this breaking ... storage and production is still a little confusing". On his turn 14 the Governor, who acts first in a turn, seized all 26 of his cloth for the landing of turn 10 that Rancho del Norte denounced; the works then had nothing to work, and the plaza brought 17 after the work. The sheet had said only that cloth "arrived this turn". A works' sheet now has **El almacén, paso a paso**: its input and its output through the turn in the turn's own order (what there was, what came by another way, what the Governor seized, what the work used and made, what the plaza sold and brought, what there is), with the order written under it (`seat_sheets.store_steps`; the cloth used is counted in whole batches with the tools held when the work was done, and what the figures do not explain is a step of its own). A works stopped by a seizure says so, and the contraband card says what a denunciation costs afterwards.

- *The words, one pass (2026-12-24, ruling V27).* Daniel: "there are still a lot of sloppy words and overall wording in the cards and game". An independent review of the live screens (`docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words.md`) came first, then the standard (`docs/view/SEAT_WORDS.md`: eight rules and a glossary), then one pass over every string of the dock, the cards and the sheets. What changed: one narrator who says *tú*; a card's title is an infinitive and its object ("Cambiar el precio de la ropa"), its facts are whole sentences; headings and the four verdicts ("Hecho.", "Rechazada.", "Sin reparo.", "Será rechazada.") have one form; numbers follow one rule (decimal comma, "3,5 %", "unos" for an estimate, quantities with their good); a loan says what it costs in pesos a turn and in all, never a bare rate; each thing has one word (negocio, edificio, brazos, réditos, vuelta, la plaza, en almacén, decomisar). The engine's result and refusal lines, written in the third person for the model, are rewritten for a person in the view (`seat_cards.person`), since changing them at the source is core: "no hay margen para contratar brazos" now reads "No cabe ni uno más: el edificio tiene todos los brazos que admite." On a house's page of Relaciones each act carries its note under it, where a tooltip held it. Two goods are renamed for the whole game's labels (`play_server.GOOD_NAMES`: "Índigo en panes", "Madera aserrada"). The browser check follows the new forms. Left: the strip above the dock, the ticker, the voices and "TRATOS DE LA SEMANA" (the shared 3D page: decimal points, "T8", "semana"); the cards and states no review has yet seen on screen; widths under 1920; the three money figures of Resumen that the review could not reconcile (for `c16-bridge`); and the questions the standard leaves for Daniel. From here a change of words is checked by Elena (`c16-ux`, ruling C21) against the standard.
- *The words, second pass (2026-12-27).* The second review (`docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words-r2.md`, amber) found the first pass sound on what a player sees every turn and raw on the rare lines. What changed: the scribe (`seat_cards.person`) now knows the lines that began "ya", "no" or "se", the works, the offers and their answers, the gremio, a landing and the censo, so none keeps an English verb, an id, a bare rate, "postura" or the third person ("Ya desembarcaste esta vuelta: una carga por vuelta. Vuelve a ordenarlo la que viene."); `tests/view/test_seat_words.py` holds 118 of the engine's own lines whole. A loan says its réditos in pesos a turn everywhere, the debts' table and a house's page included. The article and the number come from one table of the goods' and the buildings' gender, sent to the page with the state ("de la cal", "1 pieza", "al Gobernador"). The chronicle and the record between two houses pass the same rewriting on the seat's side (`seat_cards.chronicle`, `history_es`): the engine's lines are not changed. A letter has one form of words, the host's (`/api/seat/words`), so the chip reads as the book of orders does. The scribe refuses a censo on a building that an earlier order of the same turn sets to repair, and the refusal says when the work ends. A line that stated a fact and stopped now says what to do (the brazos, the tela that did not come, a price that loses, the works that waits for materials); the Cabildo's sheet lists the open motions; the plaza is in Spanish order. Left: the strip, the ticker, the voices and TRATOS of the shared 3D page (another branch holds that file); the colour of the plaza's arrows, which follows the direction and not what is good for the reader; "no tienes compra ordenada" beside a purchase the standing order of an earlier turn made, which the sheet cannot yet explain; the glossary's open proposals (the two goods' names, "licencia de obraje"), which wait for Daniel. For core: the engine still writes those lines with the good's id, "postura" and a rate (`c1600/sim/chronicle.py`, `c1600/systems/politics.py`, `cabildo.py`, `character.py`, `messages.terms_text`), and the seat translates them; a repair and a censo on one building sent together stand or fall by which is listed first; a card's "−10 %" and the engine's rounding can differ by a hundredth of a peso. Not seen on screen in this pass: a loan in the debts' table, an open motion, a refused censo (those were driven through the host's routes and the tests).
- *The words, third pass, and a guard (2026-12-28).* The third review (`docs/archive/reviews/2026-12/2026-12-27_c16-ux_seat-words-r3.md`, red) found the second pass sound and three older faults over the line. Daniel's two decisions: a guard instead of a fourth reading, and the inquiry shown. **The guard** is `tests/view/test_seat_guard.py`: it gathers every result, refusal, chronicle and record line the engine can hand the seat, from the string templates of `c1600/orders/agent_actions.py`, `c1600/systems/*.py` and `c1600/sim/chronicle.py` (each filled with every good, one and many, the seat's house, the Governor and the Cabildo) and from six played turns of the 1586 start, sends each through the seat's rewriting and fails on a list of bad forms kept as data at its top ("de el", "de la precio", "postura", the wrong article before a good, "1 vueltas", a decimal point, a hyphen for a minus, "3%", a raw id, a verb code in capitals, the seat's house by its name, "su" before its own building, a doubled word, English). On main it failed on 458 of 4262 template lines and 11 of 525 played lines; a template the seat is never handed is named in the test with its reason, and nothing is skipped in silence. **What changed in the words:** every rewritten line ends with one last pass (`seat_cards.polish`); "postura" is swapped with its article (`floor_es`: "del precio mínimo del gremio", "el tope de la puja"); what a motion or a petition asks is said in words ("una alcabala del 3 %", "dar licencia de comercio a Bodega Castillo", "6 votos a 2"); the scribe refuses the second motion of one batch before the seal (`seat_sheets.batch_no`); Mociones abiertas lists only what is not yet voted, and the seat's house is "tu casa" in every list; the record of a house says votes, guild acts, petitions and a loan answered in the second person and dates an act by the vuelta it was done in; the refusals of finding 9 give a way out; the small ones of finding 10 (the chip, ordinals, the minus sign, one peso, two decimals, a letter printed once, "Pasa, con un aviso"). **The inquiry** is answered: `seat_sheets.inquiries` reads the turn log's `intel` as the model's briefing does and the page shows "Lo que averiguaste en la vuelta N: caja ...; guarda ...; vende ..." on that house's page of Relaciones and in the report the turn it arrives, with "Esa casa supo que preguntaste" when the city learned of it. **The report** now opens with what happened to the house that no order explains (`seat_sheets.happened`: a death and who takes the house, a debt collected at its term, the probanza's result) and says when the house's price stands above the Cabildo's tasa (`over_tasa`). The censo's remedy no longer promises a date ("cuando acabe la reparación"). **Left:** a refusal of a tasa does not name the good or the turn the tasa in force ends (the engine's line carries neither); a result names a good by the brain's table ("cecina") where the card says "carne curada"; the strip, the ticker, the voices and TRATOS over the dock were out of this pass. **For core, new from this pass:** a loan collected in part at its term writes no event (`c1600/systems/politics.py`, `pay`: "instalments under the rule are not news"), so the report can say a debt paid off and cannot say a part taken; the chronicle rounds the alcabala to a whole per cent (`c1600/sim/chronicle.py`, the seat reads the two rates itself); the projection's note and a petition's text are written in English and in verb codes (`agent_actions._project`, `_matter`), and the deeds say "postura" (`c1600/systems/laurels.py`): the seat translates all three.

**For core, found in play and not changed here.** (1) A repair's materials: the share of the city's stone a house's works gets a turn makes a "1 vuelta" repair last thirty and more; the order's own line promised one. *Since 2026-12-28 (pull request #216, Daniel's ruling of 2026-12-27) the order and the chronicle say "1 vuelta de obra con los materiales en mano"; the rule itself, who is served first when a material is short, is still open.* (2) `agent_actions.buildings_table` leaves the tools' bonus out of "can make" (and, for a staple, the staple works' extra a hand; the seat's sheet does its own sum since 2026-12-24, the model's briefing still reads the row), so a works makes 16 with a "can make" of 8, and the gate on hands judges it by the smaller figure; the sheet does not print "de N que puede" when more was made. (3) The Cabildo's VOTE line is offered again after the house has voted, and the order is then refused. (4) An offer's terms are written for the model with the verb and the good's id in them (`messages.terms_text`); the seat translates them.

## 6. Questions for Daniel

*All six proposed answers were taken on 2026-12-23 (ruling V24).*

1. **Do a works' settings count against the three orders a turn?** Today price, hands and input use all three, so running one shop leaves nothing for a letter of politics or a second works. The cap is the orders layer's, and the model-played houses live under the same one. *Proposed:* keep the cap as it is through T2, so the person and the agents stay equal, and decide after playing with the settings whether a works' settings should count as one order for every house. That would be a core change with its own ruling.
2. **Where does the plaza go?** V21 ruled no fifth tab. *Proposed:* a button on the bar beside Cartas, "Plaza", that opens over any tab as the letters do; "Ventas y compras" goes.
3. **How much of the market may a player see?** *Proposed:* for every good its price, its series, the volume and the sellers' names and amounts, since a plaza is public. Not the buyers, and nothing of a rival's store or cash beyond what the houses table shows today (V21).
4. **The rivals' plans in "Voces de la ciudad".** The seat's page shows them now. *Proposed:* hide the plans on the seat's page and keep what a house says aloud.
5. **Three things only the simulation can give:** quality (off in config), unmet demand for inputs and the sellers' book, and a wage a house can set. *Proposed:* leave all three out of this plan, show nothing for them, and note them for core.
6. **The order of work.** *Proposed:* T1 to T6 as above; T4, the plaza, can move ahead of T2 if market sight matters more than the sliders.

## 7. Rules that hold

- No change to the simulation: the view reads what is recorded and sends the orders that exist.
- A figure the view works out and the game does not record (a works' cost and margin) is marked as an estimate.
- Nothing private of another house reaches the seat's page.
- Tested on the 1586 start; each stage ends with the browser check (`tools/qa/seat_dock.mjs`) and pictures at both screen sizes.
