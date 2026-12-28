# The seat's words, round 3: the second pass holds, three older faults cross the red line

**Status: RED**

This is round 3, so the approach is in question and not the patch. See "Asks". The red is not against this pass: the pass fixed most of round 2 and brought nothing red of its own. Three faults that are older than the pass meet the brief's own tests for red, and round 2 did not see them because it never played that far.

- **Level / Round / Took:** level 2 · round 3 · about 30 minutes by the clock (19:08 to 19:35)
- **Reviewer:** Elena (`c16-ux`)
- **Looked at:** branch `seat-play-fixes` at `4768874` (pull request #208), the page `/play3d`, against `docs/view/SEAT_WORDS.md`. Earlier notes: `docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words.md` and `docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words-r2.md`.

Marks: `[V]` seen on the screen, `[S]` read in the state the page draws from, `[C]` read only in the code.

## Bottom line

1. **The pass did what it says.** Of round 2's fifteen findings, ten are fixed, four are mostly fixed and one is fixed for the case named but open for its class. All eight slips of round 2's section 4 are fixed as written. Five of the seven things the author had not seen on screen are now seen and are right: the loan in the debts table, the scribe's refusal of the censo, the censo's refusal after the seal, the end sheet, and rewritten chronicle lines of many kinds. The open motion is seen and has a fault (finding 5).
2. **Three older faults are red by the brief's rule.**
   - The averiguación takes 40 pesos and promises "La vuelta que viene sabrás su caja y lo que guarda." Nothing is ever shown. No code in the server or the page reads what was learned.
   - "TAX 3 %" stands in the scribe's line, the parte, the book of orders, the crónica and the Cabildo's page, where the player proposes and votes.
   - "3 (breaks the guild floor: fined)" stands in English in the projection of the price sheet, on the line that tells the player a fine is coming.
3. **The same kind of slip keeps coming back in a new place.** Round 2's "nueva precio mínimo" is fixed where it was and reborn as "de la precio mínimo" in the crónica. Round 2's censo trap is closed and the same trap is open for two motions. This is the reason for the ask about the approach.
4. **#208 leaves the screen better than `main`.** Nothing I found is made worse by merging it.

## What I ran

- One game played on the spare server (port 5078): seed 1700, start 1586, Casa Aguirre, turns 1 to 96. Orders and letters given by hand on turns 1 to 7 and on turn 40 through the page, driven by a headless browser; the other turns passed with no orders.
- Every sheet walked at 1920x1080 on turns 1 to 12, and the whole dock again at 1366x768 on turn 6. No line is cut off and nothing sits off the screen in the dock at either width.
- A probe that sends about 125 of the engine's refusal and result lines through `seat_cards.person()`, run with the interpreter the caller named.
- Read whole: `c1600/server/seat_cards.py`, `seat_town.py`, the words of `static/seat/dock.js`, the routes in `seat_play.py`, the 2026-12-27 paragraph of `docs/view/SEAT_STORY_PLAN.md`.
- GitHub's check on `4768874`: `pytest` and `whole` both completed with success (read from the public API).
- Text of every sheet and the pictures are in `logs/hunt/review3/` (git-ignored): `t1` to `t12`, `t40`, `t96`.

## Round 2, finding by finding

| r2 | What it was | Now | Seen | What is left |
|---|---|---|---|---|
| 3.1 | Refusals that start "Ya/No" raw from the engine | **Fixed** | `[C]` 125 lines; `[V]` 2 | Ten lines still state a fact with no remedy (finding 9) |
| 3.2 | Rebuild and repair lines | **Fixed** | `[V]` repair; `[C]` rebuild | "1 vuelta (222 pesos la primera)" |
| 3.3 | Offers and loans | **Fixed** | `[V]` | "aceptó tu oferta: una petición de…"; 305 beside 304 pesos |
| 3.4 | "nueva precio mínimo" | **Fixed there, reborn elsewhere** | `[C]`, `[S]` | Finding 4 |
| 3.5 | Number and gender | **Mostly fixed** | `[V]` | "a El Gobernador", "hace 1 vueltas", "quedan 0" |
| 3.6 | Crónica and the record | **Mostly fixed** | `[V]` | "TAX 3 %"; "votó por él"; "tu casa fue expulsado" |
| 3.7 | Scribe passes a censo the same batch undoes | **Fixed for the censo; the class is open** | `[V]` | Two motions in one batch (finding 3) |
| 3.8 | "no hay ninguno", materials with no remedy | **Fixed** | `[V]` | none |
| 3.9 | One form of a letter everywhere | **Fixed** | `[V]` | The scribe shows the whole letter twice |
| 3.10 | Other houses' letters | **Fixed** (all seven lines) | `[C]`; `[V]` three of them | none |
| 3.11 | Lines that state a fact and stop | **Fixed** | `[V]` | Mociones abiertas lists motions already approved |
| 3.12 | Numbers | **Mostly fixed** | `[V]` | "-20 puntos", "12º" beside "12.º", "+0" |
| 3.13 | One word for one thing | **Fixed**, one left as declared | `[V]`, `[C]` | "no tienes compra ordenada" beside a purchase (declared) |
| 3.14 | Developer text | **Fixed** | `[C]`; `[V]` two | Room close title and fallback card title not checked |
| 3.15 | Plaza order and "ultramar" | **Fixed** | `[V]` | Arrow colour and two goods' names left on purpose |
| 4.1 | "nueva precio mínimo" | Fixed | `[C]` | see 3.4 |
| 4.2 | | Fixed | `[V]` | |
| 4.3 | | Fixed | `[V]` | |
| 4.4 | | Fixed | `[C]` | New doubled verb: "Propones al Cabildo proponer a Bodega Castillo para licencia de comercio." `[V]` |
| 4.5 | | Fixed | `[V]` | |
| 4.6 | | Fixed | `[V]` | |
| 4.7 | | Fixed | `[C]` | |
| 4.8 | | Fixed | `[V]` | |

Nothing is worse than in round 2.

## Findings, worst first

### 1. The averiguación is paid for and never answered — rule 3 (a promise the screen does not keep) `[V]` `[C]` — RED
- **Where:** a house's page in Relaciones, the letter "Averiguar sus cuentas" (`static/seat/dock.js:550`).
- **Line:** "Cuesta 40 pesos. La vuelta que viene sabrás su caja y lo que guarda."
- **What happened:** I sent it on turn 2 to Compañía de Algodón and paid 40 pesos. On turns 3, 4 and later the house's page, the parte and the crónica show nothing learned. The engine stores what was learned and gives it only to a model's briefing (`c1600/systems/intel.py:235-262`); nothing in `c1600/server` or `static/seat` reads it.
- **Older than the pass:** the line is from commit `8696af0`.
- **Rewrite, if the screen cannot show it yet:** take the letter off the page. If it must stay: "Cuesta 40 pesos. Hoy el despacho todavía no te enseña lo averiguado." The right fix is to show it: "Lo que averiguaste en la vuelta 2: caja 1.240 pesos; guarda 30 de tela y 12 de ropa." (the figures are examples)

### 2. English where the player acts — rule 1 `[V]` — RED
- **"TAX 3 %".** Scribe: "Propones al Cabildo que la ciudad pida al Gobernador: TAX 3 %." Crónica: "En el Cabildo, tu casa propone: que la ciudad pida al Gobernador: TAX 3 %." and "El Cabildo aprueba la moción de tu casa (6 a 2): … TAX 3 %." Also in the parte, the book of orders and Mociones abiertas. Place: `c1600/server/seat_cards.py:442` passes the engine's words through unread.
  - Rewrite: "Propones al Cabildo que la ciudad pida al Gobernador una alcabala del 3 %." and "El Cabildo aprueba la moción de tu casa, 6 votos a 2: pedir al Gobernador una alcabala del 3 %."
- **"3 (breaks the guild floor: fined)".** Resumen of the price sheet, in the projection. Source: `c1600/orders/agent_actions.py:2672`, shown raw.
  - Rewrite: "(rompe el precio mínimo del gremio: multa)".
- Both are older than the pass. Neither was in round 2's list.

### 3. The scribe passes two motions and the second is refused after the seal — rule 3 `[V]`
- **Seen twice** (turns 5 and 7): both motions "Sin reparo." at the scribe, then "Rechazada. Ya tienes una moción abierta." It is the censo trap of r2 3.7 with another pair of orders.
- **Rewrite at the scribe:** "Será rechazada. Solo puedes tener una moción abierta, y esta vuelta ya propones otra. Quita una de las dos."
- **Rewrite after the seal:** "Rechazada. Ya tienes una moción abierta: propón esta cuando se vote la otra."

### 4. "de la precio mínimo" in the crónica of a fine — rule 7 `[S]` `[C]`
- **Line (turns 9 and 10 of my game):** "Tu casa vende ropa por debajo de la precio mínimo del gremio y es multada."
- **Place:** `seat_cards.py:604-606` (`_told` swaps the bare word "postura" and keeps the article before it); the same in `_GLOSS` at `:485-491`, which gives "La puja (1,20) pasa de el precio mínimo máxima del Cabildo, 1,05." and "con precio mínimo máxima de 7,35" `[C]`.
- **Rewrite:** "Tu casa vende ropa por debajo del precio mínimo del gremio y es multada." · "La puja (1,20 pesos) pasa de la tasa del Cabildo, 1,05 pesos."
- The end sheet still says "postura" twice: "veces que vendió bajo la postura", "vueltas en gremio guardando la postura" (`c1600/systems/laurels.py:40,43`) `[V]`. Rewrite: "ventas por debajo del precio mínimo del gremio" · "vueltas en gremio respetando el precio mínimo".

### 5. Mociones abiertas shows motions that are no longer open, and your own house as a stranger — rules 2, 6 `[V]`
- The list keeps a motion after the Cabildo approved it and it is in force. Each ends "(propone Casa Aguirre)".
- Your house also stands by its name, in the third person, in Regidores, Candidatos, Última elección and the gremio's Miembros.
- **Rewrite:** list only motions not yet voted; "(la propones tú)"; "tu casa" in the four lists.

### 6. The record of a house, when the pattern does not match — rule 7 `[V]`
- "tu casa votó por él en el Cabildo" and "Compañía de Algodón votó por él en el Cabildo", where "él" is the player. `seat_cards.py:679`.
- "tu casa fue expulsado del gremio de la ropa" · "tu casa vendió por debajo…".
- **Rewrite:** "le diste tu voto en el Cabildo" · "te dio su voto en el Cabildo" · "te expulsaron del gremio de la ropa" · "vendiste por debajo del precio mínimo del gremio".
- The record dates an act one vuelta later than Órdenes dadas does (the loan of turn 40 reads "vuelta 41").

### 7. Things that happened to the house and the screen did not say — rule 3 `[V]`
- The head of the house died near turn 3. No line in the parte or the crónica; Familia simply showed a steward.
- The loan was collected at its term on turn 10 (caja 860 to 520). The parte had no line for it.
- The probanza I asked for on turn 4: no result was announced.
- My price stood at 6,80 with the Cabildo's tasa at 6,00 and no warning showed.
- **Rewrites:** "Murió don … de Aguirre. Hasta que Luis cumpla la mayoría, lleva la casa el mayordomo." · "Venció tu deuda con Minas del Chocó: pagaste 340 pesos." · "La probanza de limpieza salió bien." (or what it was) · "Tu precio (6,80 pesos) pasa de la tasa del Cabildo (6,00 pesos): venderás a 6,00."

### 8. The censo's remedy that never came true — for Walter `[V]`
- "Pide el censo cuando acabe la reparación (le queda 1 vuelta)." The repair ordered on turn 1 still read "Le queda 1 vuelta" on turn 40. The words are right; what they describe is not. Walter should say why the repair does not end.

### 9. Refusals that are right and still give no way out — rule 3 `[V]` first two, `[C]` the rest
| Line | Rewrite |
|---|---|
| "De 1 a 40 piezas por desembarco." | "Rechazada. Un desembarco lleva de 1 a 40 piezas: pide 40 o menos." |
| "Ya tienes una moción abierta." | see finding 3 |
| "La tasa debe estar entre 4,2 y 49,0." | "La tasa de la tela debe estar entre 4,20 y 49,00 pesos." |
| "Ya rige una tasa de tela a 6…" | "Ya rige una tasa de la tela, de 6,00 pesos, hasta la vuelta 15." |
| "No hay gremio de tela" | "No hay gremio de la tela: proponlo antes a otra casa que la haga." |
| "Eso ya está en vigor (TAX 3 %)" | "La alcabala ya es del 3 %." |
| "Casa desconocida o propia: tu casa." | "No puedes escribirte a ti mismo." |
| "No eres miembro de un gremio de ropa" | "No estás en el gremio de la ropa." |
| "Lo de los testigos debe ser 0 o más pesos." | "Lo que das a los testigos no puede ser menos de 0 pesos." |

### 10. Small ones — rules 5, 7, 8 `[V]` unless marked
| Where | Line | Rewrite |
|---|---|---|
| Chip, `dock.js:221` | "Hacer un regalo · 30 pesos · a El Gobernador" | "…· al Gobernador" |
| Crónica (turn 87) | "El Gobernador concede la petición de El Cabildo." | "…la petición del Cabildo." |
| Chip | "Pedir la probanza de limpieza · 0 pesos" | "…· sin pagar a los testigos" |
| Chip | "Votar a un regidor · a Secadero Bermúdez" | "Votar a Secadero Bermúdez" |
| Obra, `dock.js:375` | "hace 1 vueltas" | "hace 1 vuelta" |
| Obra, `seat_cards.py:333` | "1 vuelta (222 pesos la primera)" | "1 vuelta: 222 pesos" |
| Dinero | "quedan 0" | "vence esta vuelta" |
| `[C]` loan | "le ofreces 1 peso prestados … (unos 1 peso en total)" | "1 peso prestado … (1 peso en total)" |
| Libros, end sheet | "-20 puntos", "-30" | "−20 puntos", "−30" |
| End sheet, `dock.js:728` | "El mejor puesto de la casa: 12º." beside "12.º de 49 casas" | "12.º" |
| Relaciones, Familia | "43º en caudal", "10º de esta crónica" | "43.º", "10.º" |
| Parte | "+0" when the caja went from 1404 to 1405 | "+1" |
| Dinero and Relaciones | 305 pesos beside 304 for the same debt | one rounding for both |
| Chip and book | "tope 20,00 pesos" and "tope 20 pesos"; "6 pesos la pieza" and "6,00" | prices always with two decimals |
| Plaza, `dock.js:405` | "Tasa del Cabildo 6,00 hasta la vuelta 15" | "Tasa del Cabildo: 6,00 pesos, hasta la vuelta 15" |
| Crónica | "La alcabala pasa del 4 al 4 por ciento." (rounding hides the change); "…una tasa de la tela: 6,00…" with two colons; "Vence la tasa del Cabildo sobre tela." | "La alcabala pasa del 4,4 al 3,6 %." (example figures) · "…(8 votos a 0): tasa de la tela, 6,00 pesos la pieza." · "…sobre la tela." |
| Relaciones | "aceptó tu oferta: una petición de 300 pesos prestados…" | "aceptó prestarte 300 pesos…" |
| Relaciones, spy | "Enviada la vuelta pasada. Mandas averiguar…" | "La vuelta pasada mandaste averiguar sus cuentas." |
| Relaciones, `dock.js:508` | "te escribe" in lower case at the start of a line | "Te escribe" |
| Scribe | "Sin reparo." beside "Aviso: … es infracción, con multa." | "Pasa, con un aviso: …" |
| Scribe | the whole letter printed twice in one entry | once |
| Contrabando card | no word of the limit of 40 | add "No más de 40 piezas por desembarco." |
| Price sheet | silent about the gremio's precio mínimo until the price is touched | show "Precio mínimo del gremio: 27,00 pesos" always |
| Qué frena | "Toma más brazos… Pero aún no puedes tomarlos" | "Faltan brazos, y aún no puedes tomar más: …" |
| Vote on another house's page | "Te presentas: el voto por tu propia casa cuenta." | show it only on your own candidacy |
| End sheet | "veces que vendió bajo la postura" under the column "veces" | see finding 4 |

## New slips the pass itself brought

1. "de la precio mínimo" and "el precio mínimo máxima" (finding 4): the swap of the word without its article.
2. "Propones al Cabildo proponer a Bodega Castillo para licencia de comercio." (r2 4.4's fix). Rewrite: "Propones al Cabildo dar licencia de comercio a Bodega Castillo."
3. Mociones abiertas (new in this pass) lists what is no longer open (finding 5).
4. The scribe, the parte and the book now repeat a letter's sentence twice (side effect of 3.9).
5. "Pide el censo cuando acabe la reparación (le queda 1 vuelta)" is new text that leans on a figure which did not hold (finding 8).

None of the five is red.

## Acknowledged: left out on purpose, not counted

- Round 2's section 5, the shared 3D page. Still there `[V]`: the strip cut at 1920 ("♪ clic para …"), "Alcabala 4.0%", "T1", "TRATOS DE LA SEMANA", "mis obras", "→: turno", ticker "postura máxima de 7.35", "cecina", "lingotes de oro".
- Round 2's section 8 proposals, which wait for Daniel.
- The colour of the price arrows; "Barra de oro" and "Lingotes de hierro".
- What only the engine can change: "1 vuelta" for a repair; "no tienes compra ordenada" beside a purchase (declared by the author; seen on turns 2 and 3).

## Checked and sound

- Every loan line, from the offer to the debts table to the record, in pesos per vuelta with its term `[V]`: "Le debes 315 pesos; crece 15 pesos cada vuelta; vence en la vuelta 10."
- A letter from another house: terms, the house's own words in quotation marks, Aceptar and Rechazar, the scribe's line, the parte, the debts table `[V]` (turn 40).
- The censo, both at the scribe and after the seal `[V]`.
- Gift over a quarter of the caja, contraband over 40, hiring with no room, a third letter, a marriage with no son: each refused in Spanish with its reason `[V]`.
- The end sheet `[V]`: title, the four books with place and leader, the deeds; its sums agree with the books (Honra −20, Mando 34, Sombra 11).
- Other houses' letters in `seat_town.py`: all seven of r2 3.10 corrected `[C]`.
- Crónica of 96 turns read in the state: births, deaths, heirs, denuncias, pesquisas, elections, decomisos all in clean Spanish `[S]`.

## Not checked

- The sheet of a fallen house (the game did not fall).
- An offer rejected by the player, and offers of sale, purchase and marriage to the seat (only a loan and two gremio offers arrived; I accepted the loan and let the others lapse).
- The rebuild lines, the accept lines of other houses and most rare refusals on the screen: read in the code and through the probe only.
- The title of the room's close button and the fallback card title (r2 3.14).
- Widths under 1366.

## Asks

**For Daniel — round 3, the approach.** Should the work on the seat's words go on as it is, be cut down, or be done another way? What I see:
- Going on as it is works line by line, and each pass has left fewer faults. But the screen makes Spanish by matching the engine's sentences with patterns and swapping words, and each pass a swapped word lands beside the wrong article or a new sentence slips past the patterns ("TAX 3 %", "breaks the guild floor").
- Another way: the engine hands the server the facts (verb, good, amount, reason code) and the server writes the sentence whole. That is work in core and a larger change.
- A cut-down way that keeps this approach: one test that sends every line the engine can say through the scribe and fails on a short list of forms ("de el", "de la precio", "a El", three capitals in a row, an English word from a list, a decimal point). It would have caught findings 2, 4 and half of 10.

**For Daniel — the averiguación.** Show what was learned on the house's page, or take the letter off the seat until it can be shown?

## Next

- **Walter (`c16-tracer`):** why the repair ordered on turn 1 still has "1 vuelta" left on turn 40; why the head's death and the loan's collection reach neither the parte nor the crónica.
- **Bruno (`c16-bridge`):** the caja's changes that the parte does not add up to (+319, −111, −385, −340 on turns 2 to 10); the projection "cobrarás 34" against a caja that rose 77; the repair at 252 pesos on the ticker and 222 in the dock; 305 against 304 pesos for one debt.
- **Danilo (`c16-definitions`):** "postura" in `laurels.py` and `relations.py` against the glossary's "precio mínimo"; whether "tasa" needs the article with its good ("tasa de la tela" / "tasa de tela" / "tasa sobre tela" are all on screen).
- The author: findings 1 to 4 first. The re-check after that should be a level 1 on those four and the table of finding 10.

## State I left

- **The spare game on port 5078 is over:** turn 96 of 96, "Una casa que sigue en pie", Caudal 12.º, no laurel. I played it to the end to see the end sheet. The server is still running; I did not stop or restart it. A new look needs a new game.
- Port 5000 was not touched.
- Nothing in the repository was changed. This note is the only new file; it is not committed.
- My scratch folder `_crew_scratch/elena/` is deleted. The text and pictures in `logs/hunt/review3/` stay (git-ignored).

## About my brief

- The brief's red test ("English or an identifier where a player must act on it") makes this note red for faults the pass did not touch. A reader who sees only the colour will think the pass failed. It would help if the brief let me give two colours on a re-check: one for the pass, one for the screen.
- The brief should tell me to play to the end sheet early: it takes two minutes with no orders and it closes the game, so it must be the last thing done, and the caller should expect the game to come back finished.
