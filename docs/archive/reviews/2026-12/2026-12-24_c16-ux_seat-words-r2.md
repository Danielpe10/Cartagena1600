# c16-ux — the words of the seat's screen (/play3d), second review — 2026-12-24
**Status:** AMBER. The pass in `1d7bda1` fixed most of what a player reads on a common turn: titles, labels, the store, the loan's cost on the act, *vosotros*, the decimal comma inside the dock. What it left are the rarer lines. Offers, rebuilds and refusals that start with "Ya…" or "No…" still come out in the engine's third person, with ids, a bare rate or English. The scribe passed a censo that was then refused. The crónica and the relations history are shown raw from the engine. The pass also added a few slips of its own ("nueva precio mínimo", "1 piezas", "del cal").
**Level:** 2 (asked: 2). **Round:** 2 on this topic (round 1: `docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words.md`). **Took:** about 35 min.
**Looked at:** commit `1d7bda1` on `seat-play-fixes`; working tree clean before and after.

Marks, as in round 1: `[V]` seen on screen (a picture, or the dock's text read out of the rendered page); `[C]` only in the source, or the source driven with real engine lines, not seen rendered.

## Bottom line
Of the 15 round-1 items, 4 are fixed, 3 are mostly fixed with a leftover, and 8 are partly fixed. Nothing is worse than before. The open work comes in three groups:
1. `seat_cards.person()` misses whole families of engine lines. Section 3, items 1 to 4.
2. The pass's own grammar helpers fail on number and gender: "1 piezas" and "del cal". Item 5.
3. The crónica and the Relaciones history are core text that the seat shows without rewriting. Item 6.

All three can be fixed in the seat except the third, which is core. Neither width breaks the layout.

## What I ran
- The spare seat game on port 5078 (the caller's; 5077 left alone). Two walks through every tab and sub-tab: at 1920x1080 at turn 8 and at 1366x768 at turn 9. Each walk took a picture per sub-tab and read out the dock's rendered text and its cut-off elements.
- Played one turn, 8 to 9, through the page. Orders: repair the sastrería; a censo of 200 pesos on it; land 1 tela as contraband. Letters: offer Compañía de Algodón a gremio of ropa at 30; ask Minas del Chocó for a loan of 300. I read the scribe before sealing, then everything the turn left behind: the parte, the Órdenes dadas, the sheets, Relaciones, the Cabildo and the crónica.
- Read every string in `c1600/server/seat_cards.py`, `seat_sheets.py`, `seat_play.py`, `seat_town.py` and `static/seat/dock.js`.
- Ran `seat_cards.person()` locally on two sets of lines: every distinct one-line result and refusal found in the run logs, and lines built from the templates in `c1600/orders/agent_actions.py`. No server or model was involved.
- Pictures and text dumps: `logs/hunt/review2/` (`t8_*` the walk at 1920, `t8p_*` before the seal, `t9_*` after it, `w1366_*` the walk at 1366). The folder is git-ignored and stays for the caller.

## Acknowledged
The pass is real work, and most of the screen now reads as one voice. These changed for the better, all `[V]`:
- The Resumen labels.
- "LO QUE PREVÉN TUS CUENTAS PARA LAS PRÓXIMAS 3 VUELTAS" and "QUÉ FRENA EL NEGOCIO".
- The store line ("Tela había 8 · se gastaron 2 · se compraron 2 · quedan 8").
- "ENTRE LAS DOS CASAS".
- Presentarse / No presentarse; "Regidores y alcaldes".
- "Situado (lo que envía el Rey)".
- The cap warning at three orders, and the third-letter refusal "Ya van 2 cartas esta vuelta. Quita una (✕) para escribir otra.", which follows rule 3 well.
- The loan act's own note: "200 pesos cuestan 10 por vuelta y unos 280 en total".
- The notes under each Relaciones act.
- "Nadie te debe nada."

## 1. Verdict
AMBER. A player who plays only price, hands and repairs now meets almost nothing wrong. A player who writes letters, borrows, smuggles or reads the crónica meets the third person, "Casa Aguirre" for themselves, "al 5%", "postura" and an English good within one turn. The scribe also told them "Sin reparo" for an order the convent then refused.

## 2. Round-1 items, one by one

| # | Round-1 item | Now | What is left |
|---|---|---|---|
| 1 | Engine's third-person voice | **partly** `[V]` | Common results are rewritten ("Hecho. Empieza la reparación…"). Offers, rebuilds, "Ya…/No…" refusals and the crónica are not. See 3.1–3.4 and 3.6. |
| 2 | Price of a loan said three ways | **partly** `[V]` | The act gives pesos. The offer result, the debt line, the Dinero column and the crónica still give a bare "5 %" or "5%". See 3.3. |
| 3 | Scribe's moods | **partly** `[V]` | It has verdicts now. Tenses are still mixed on one card ("Empieza…", "Tomas…", "Entrarán…", "recibe…"). A repair and a censo on the same building are both marked "Sin reparo", and the censo is then refused. See 3.7. |
| 4 | "pedir" for seven things | **mostly fixed** `[V]` | The dock is clean. "piden" is left in the rebuild lines (`[C]`). |
| 5 | "obra" for four things | **mostly fixed** `[V]` | "mis obras" on the minimap; "obraje" and "obra pública" in refusals (`[C]`); "sus obras" in a letter (`[C]`). |
| 6 | *Vosotros* | **fixed** `[V]` | — |
| 7 | Refusal that said the wrong thing | **fixed** `[V]` | "no hay margen" is gone. |
| 8 | Money a newcomer cannot reconcile | **partly** `[V]` | The labels say what is counted. "Ganancia de la vuelta +49 pesos" against "Caja 956 → 1284 pesos +329" still needs a line about the loan. That is for Bruno. |
| 9 | Number formats | **partly** `[V]` | The dock is fixed. Left: hyphen-minus in the projection ("-10", "-8", "-50", "-16"); "5%" and "30%" with no space; `num()` drops decimals ("a 7,3; precio habitual, 14"); everything above the dock (section 5). |
| 10 | Three persons in one control | **fixed** `[V]` | — |
| 11 | Goods and sellers | **partly** `[V]` | "Índigo crudo" and "Índigo en panes" still sort after "Yuca". "Barra de oro" and "Lingotes de hierro" mix number. "mercaderes de ultramar" has no article. New: "fresh fish" and "raw_cotton" in the crónica. |
| 12 | Gender and state around the works | **fixed** `[V]` | "edificio dañado · en obra". |
| 13 | "El almacén, paso a paso" | **partly** `[V]` | Readable now. "entraron por otra vía 1" is still vague; it means the contraband. |
| 14 | Time has six names | **partly** `[V]` | The dock says "vuelta". The page above still has "T9", "turno" and "TRATOS DE LA SEMANA". |
| 15 | Colloquial or internal words on cards | **mostly fixed** `[V]` | Left: "Gana su favor." on a house's page; "taller"; "Orden no reconocida."; "Verbo desconocido: None." (`[C]`). |

## 3. Findings still open, worst first

### 3.1 Refusals that start with "Ya" or "No" stay in the engine's third person — rules 1, 2, 3 `[C]`
**Where:** `seat_cards.person()` → `_turn()` turns only a verb in first position (`_VERBS`). A line that starts with "Ya" or "No" passes untouched.

**Cases** (real lines, through `person()`), each with its rewrite:
- "Ya desembarcó esta vuelta." → "Ya desembarcaste esta vuelta: una carga por vuelta. Vuelve a ordenarlo la que viene."
- "Ya hizo un regalo esta vuelta." → "Ya hiciste un regalo esta vuelta; el próximo, la vuelta que viene."
- "Ya votó por X." → "Ya votaste por X en esta elección."
- "Ya tiene una probanza en curso." → "Ya tienes una probanza en curso: espera a que acabe."
- "No tiene asiento en el Cabildo." → "No tienes asiento en el Cabildo: preséntate a regidor para proponer."
- "No debe nada a X." → "No le debes nada a X."
- "Ya tiene a su cargo el lienzo 1." → "Ya tienes a tu cargo el lienzo 1."
- Half-turned: "Ya se presenta a la elección: tu candidatura sigue hasta que la retire." → "Ya te presentas a la elección: tu candidatura sigue hasta que la retires."
- Half-turned: "Retiras tus órdenes y deja correr el negocio." → "Retiras tus órdenes y dejas correr el negocio."
- *Usted* imperatives: "espere", "use JOIN ropa", "use GREMIO ropa <precio mínimo>". Rewrite as "espera" and "entra en el gremio de la ropa" (no verb codes).
- English verb codes: "(en ruinas se reconstruye: REBUILD)", "(regalos: GIFT)". Rewrite: "(un edificio en ruinas se reconstruye: «Reconstruir»)".
- The scribe's conditionals are left as they are: "Mandaría hacer probanza de limpieza (60 pesos).", "Propondría al Cabildo: …", "Ofrecería 40 pesos a X por el acta 3 (multa de 60)." Rewrite: "Mandas hacer una probanza de limpieza: 60 pesos."

**Fix:** one rule in `_turn()` that lets "Ya", "No", "Aún no" and "se" come before the verb.

### 3.2 Rebuild lines are not matched at all — rules 1, 2, 5 `[C]`
**Where:** the `_PERSON` pattern at `seat_cards.py:144` expects "reconstruye". The engine writes "manda levantar su X en ruinas…".

**Output today:** "Mandas levantar su algodonal en ruinas en piedra coralina: unos 300 pesos a precios de hoy, 4 vueltas (75 la primera); pero de piedra coralina otras obras abiertas piden 406 y en la ciudad hay 8: se reparte entre todas y la obra tardará más."

**Rewrite:** "Hecho. Empieza la reconstrucción de tu algodonal, en piedra coralina: unos 300 pesos y 4 vueltas (75 pesos la primera). Falta piedra coralina en la ciudad (otras obras necesitan 406 y hay 8): puede tardar más."

Also, `_TURNED` (`seat_cards.py:200`) turns "su" into "tu" only for molino, sastrería and telar. It does not for algodonal, cañaveral, trapiche, pesquería, chacinería or confitería. "su" before any building of the player's should become "tu".

### 3.3 Offers and loans: the bare rate, ids, "Casa Aguirre" for yourself — rules 1, 2, 4 `[V]` and `[C]`
**On screen after the turn** `[V]`, each with its rewrite:
- Parte and Órdenes dadas: "Minas del Chocó recibe tu oferta: tomar prestados 300 pesos con réditos del 5 % por vuelta, a 8 vueltas." This reads as if you offered to borrow, and the rate is bare.
  → "Minas del Chocó recibe tu carta: le pides 300 pesos prestados, 15 pesos de réditos por vuelta, a devolver en 8 vueltas."
- Relaciones: "✉ Aceptó tu oferta: tomar prestados 300 pesos con réditos del 5 % por vuelta, a 8 vueltas." (`seat_play.py:228-230`)
  → "✉ Te presta 300 pesos: 15 pesos de réditos por vuelta, a devolver en la vuelta 17."
- Relaciones debt line: "Le debes 315 pesos · crece un 5 % de lo prestado cada vuelta · vence en la vuelta 17" (`dock.js:505`)
  → "Le debes 315 pesos; crece 15 pesos cada vuelta; vence en la vuelta 17."
- Dinero table: "réditos: 5 % por vuelta" (`dock.js:432`). Change it to "15 pesos por vuelta".
- Relaciones history: "vuelta 9 · Minas del Chocó prestó 300 al 5%" (core: `c1600/systems/politics.py:453`)
  → "vuelta 9 · Minas del Chocó te prestó 300 pesos (15 pesos de réditos por vuelta)".
- Relaciones history: "vuelta 9 · tu casa ofreció tomar prestados 300 pesos…". Rewrite: "le pediste 300 pesos prestados".
- Relaciones history: "Compañía de Algodón entró en gremio de ropa con Casa Aguirre" (core: `c1600/systems/relations.py:115`)
  → "Compañía de Algodón entró contigo en el gremio de la ropa".
- Relaciones: "✓ Enviado la vuelta pasada. A Minas del Chocó: le pides 300 pesos prestados: 15 pesos de réditos por vuelta, …" (`dock.js:504`). Two errors: "Enviado" should agree with "carta", and there are two colons.
  → "✓ Enviada la vuelta pasada. A Minas del Chocó: le pides 300 pesos prestados, con 15 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 420 pesos en total)."
- Loan act note: "200 pesos cuestan 10 por vuelta y unos 280 en total". Write "10 pesos por vuelta" (rule 4: "pesos" on each figure that is money).

**Only in the code** `[C]`:
- "Aceptas la oferta de X: Minas del Chocó presta 300 a Casa Aguirre con réditos del 5 % por vuelta; vence la vuelta 24 (#15)." It keeps the id, "Casa Aguirre" and the bare rate (pattern at `seat_cards.py:186`).
  → "Aceptas la oferta de Minas del Chocó: te presta 300 pesos, 15 pesos de réditos por vuelta, a devolver en la vuelta 24."
- "Aceptas la oferta de X: acepta: queda formado el gremio con Casa Aguirre (postura 32,00)." The verb is doubled. "postura" survives because `_TURNED` is skipped when a pattern matches.
  → "Aceptas la oferta de X: queda formado el gremio de la ropa con tu casa (precio mínimo 32,00 pesos)."
- "X recibe tu oferta: una boda: el hijo de Casa Aguirre con la hija de la otra casa, con dote de 300 pesos."
  → "X recibe tu carta: le pides la mano de su hija para tu hijo, con dote de 300 pesos."
- "No hay oferta 18 abierta dirigida a ti." → "Esa oferta ya no está abierta: la retiraron o venció."
- "Ya tiene una oferta de tomar prestados abierta a X." → "Ya tienes una petición de préstamo abierta a X: espera su respuesta."
- "Pagas 100 a X a cuenta de su deuda" → "a cuenta de tu deuda".
- "Minas del Chocó no le debe nada vencido" → "Minas del Chocó no te debe nada vencido".

### 3.4 The pass's own new slip: "nueva precio mínimo" — rules 7, 2 `[C]`
**Where:** the `_TURNED` substitution "postura" → "precio mínimo" changes the noun but not its adjective. Real line: "Propones al gremio nueva precio mínimo de 34,00 para ropa."

**Rewrite:** "Propones al gremio de la ropa un nuevo precio mínimo de 34,00 pesos." Substitute "nueva postura" as a whole phrase before the bare word.

**Also from JOIN** `[C]`:
- "Ropa — acepta: queda formado el gremio con Casa Aguirre (precio mínimo 40,00)." → "Hecho. Entras en el gremio de la ropa con Casa Aguirre (precio mínimo 40,00 pesos)."
- "Ropa — entra al gremio (…)" → "Entras en el gremio de la ropa".

### 3.5 Number and gender in the new helpers: "1 piezas", "del cal" — rule 7 `[V]` and `[C]`
- **Seen** `[V]`: the chip and the Órdenes dadas read "Entrar tela de contrabando · 1 piezas". The result reads "Hecho. Entraron 1 de tela sin registro por 10 pesos".
  - The cause is `said()` in `dock.js:215` (`v + ' ' + f.after`) and `_words` in `seat_cards.py:686`. They also give "1 brazos" and "1 pesos".
  - Rewrites: "Entrar tela de contrabando · 1 pieza" and "Entró 1 pieza de tela sin registro por 10 pesos; por la aduana habría costado 22 pesos."
  - The store steps (`dock.js:651`) have the same flaw: "se vendieron 1", "quedan 1". Rewrite: "se vendió 1", "queda 1".
- **Gender** `[C]` (and on screen as headings wherever cal or carne curada appears): `de()`/`el()` at `seat_cards.py:66-81`, and `deG` at `dock.js:179`, give the wrong article for feminine goods.
  - "LAS CUENTAS DEL CAL", "Precio del cal", "abasto del carne curada", "Cambiar el precio del carne curada".
  - Rewrites: "LAS CUENTAS DE LA CAL", "Cambiar el precio de la carne curada". The helpers need the good's gender, not a guess from its last letter.
- **Agreement** `[C]`:
  - "Troncos no llega por mar o no es de su trato." → "Los troncos no llegan por mar o no son de tu trato."
  - "El Cabildo no tasa ropa … mientras la plaza no lo venda" → "la venda".
  - "Ropa ya está en el precio más bajo…" → "La ropa ya está…".
  - "Sastrería no toma brazos por orden." → "La sastrería…".
  - "Tu carta va a El Gobernador." → "Tu carta va al Gobernador."
- **Agreement** `[V]`: "Vendieron esta vuelta: tú." (Gremio card). Rewrite: "Esta vuelta vendiste tú solo."
- **"piezas" for goods that are not counted in pieces** `[C]`: "si lo ganas, entregas unas 18 piezas por vuelta" for water. Rewrite: "entregas unas 18 de agua por vuelta".

### 3.6 The crónica and the Relaciones history are shown raw from the engine — rules 1, 2, 4, 5 `[V]`
**Seen at turn 9:**
- "Casa Aguirre propone a Compañía de Algodón un gremio de ropa con postura de 30 pesos." (core: `c1600/sim/chronicle.py:53`)
  → "Tu casa propone a Compañía de Algodón un gremio de la ropa con precio mínimo de 30 pesos."
- "Compañía de Algodón acepta la oferta de Casa Aguirre." → "…acepta tu oferta."
- "Minas del Chocó presta 300 pesos a Casa Aguirre al 5% por vuelta." (core: `c1600/systems/politics.py:477`)
  → "Minas del Chocó te presta 300 pesos, con 15 pesos de réditos por vuelta."
- "En el Cabildo, Saladero El Ancla propone: tasa de fresh fish a 2.75 la pieza." (core: `c1600/systems/cabildo.py:408`, text from `c1600/orders/agent_actions.py:222`, which uses the raw good, not its label)
  → "En el Cabildo, Saladero El Ancla propone una tasa del pescado fresco: 2,75 pesos la pieza."
- "Elecciones del Cabildo: resultan alcaldes …; entran de regidores Saladero El Ancla." Plural verb with one house.
  → "…; entra de regidor Saladero El Ancla."
- "El Gobernador concede a Cañaveral de Ríos negocio: pesquería." → "El Gobernador concede a Cañaveral de Ríos licencia para una pesquería."

**Seen at turn 8:**
- "Por orden del Gobernador se embarga a Finca Rodrigues 20 de raw_cotton." An English id, and "embarga" used for a seizure of contraband.
  → "Por orden del Gobernador se decomisan a Finca Rodrigues 20 de algodón crudo."
- "Nace … en la casa Aserradero del Río." (doubled "casa").
- The crónica heading carries no turn.

**Fix:** the seat should pass these lines through the same rewriting as results ("Casa Aguirre" → "tu casa", the good's label, the decimal comma, réditos in pesos). The engine-side ids and "postura" are core (level 3).

### 3.7 The scribe passes a censo that is then refused — rule 3, round-1 #3 `[V]`
- Before the seal, the scribe marked both "Reparar la sastrería" and "Tomar un censo sobre la sastrería · 200 pesos" as "Sin reparo".
- After the seal: "✗ Tomar un censo sobre la sastrería · 200 pesos — Rechazada. El convento no presta sobre un edificio en obra. Tómalo cuando acabe la obra."
- The refusal itself has two problems. "Tómalo" points at nothing on screen (rule 7). And it does not say when the work ends, though the sheet knows: "Le queda 1 vuelta de trabajo".
- **Scribe rewrite:** "Reparo: el convento no presta sobre un edificio en obra, y esta vuelta mandas repararlo. Toma el censo cuando acabe la reparación."
- **Refusal rewrite:** "Rechazada. El convento no presta sobre un edificio en obra. Pide el censo cuando acabe la reparación (le queda 1 vuelta)."

### 3.8 Repair and rebuild risk lines: "y hay 0", "1 vuelta" — rules 4, 3 `[V]`
- "Falta piedra coralina en la ciudad (otras obras necesitan 489 y hay 0): puede tardar más." This shows in the parte, the Órdenes dadas and "La vuelta pasada" on the sheet. Rewrite: "(otras obras necesitan 489 y no hay ninguna)".
- The same line promises "si hay materiales, 1 vuelta". The sheet says "Le queda 1 vuelta de trabajo. Espera 6 de cal, 3,7 de madera aserrada, 3,9 de ladrillo cocido, 18,5 de piedra coralina, 4,6 de teja." The plan already lists "1 vuelta" lasting thirty and more as a core item.
- "La obra espera materiales" gives no remedy. Rewrite: "La obra espera materiales: tu casa los compra sola en cuanto alguien los vende; si tienes prisa, escribe a quien los hace."

### 3.9 Letters: two forms of the same letter on one screen — rule 6 `[V]` and `[C]`
- `dock.js:195-201` (`letterWords`) and `seat_cards.py:625-645` (`letter_words`) write the same letter differently. The chip comes from one, the Órdenes dadas from the other.
  - JS: "A X: un gremio con precio mínimo de 30,00 pesos" (no good). Python: "A X: le ofreces un gremio de ropa con precio mínimo de 30 pesos".
  - Loan: JS "unos 420 en total", Python "unos 420 pesos en total".
  - Marriage: JS "la mano de su hija para tu hijo", Python "pides la mano…".
  - Spy: JS "Averiguar las cuentas", Python "Mandas averiguar…".
- One source should write the letter. Keep the Python form, which names the good and says "pesos".

### 3.10 Other houses' letters (`seat_town.py`) — rules 7, 5 `[C]`
- "Tengo {good} en almacén y prefiero venderlo" and "vuestra merced lo fabrica". These give "lo" for feminine goods, and "fabrica" is modern. Rewrite: "…prefiero venderla" by gender; "vuestra merced la hace".
- "Su {good} y el mío van a la misma plaza" gives "Su ropa y el mío". Rewrite: "Lo que hace vuestra merced y lo que hago yo va a la misma plaza."
- "Pongamos postura" → "Pongamos precio mínimo".
- "Las palabras son baratas" is a calque. Rewrite: "Palabras, el viento se las lleva."
- "Veremos si sus obras valen…" → "si sus hechos valen…".
- The gift news is quoted as the house's own words: "te escribe: «… (envía 10 pesos de regalo)»". Put it outside the quotation: "te escribe y envía 10 pesos de regalo: «…»".
- WANTS: "ser la casa más rica de su trato" (round 1 flagged "trato"; still there). Rewrite: "de su gremio" or "de su oficio".

### 3.11 Lines that state a fact and stop — rule 3 `[V]` unless marked
- Sastrería, QUÉ FRENA EL NEGOCIO: "Faltan brazos: vende cuanto hace y sus 3 brazos no pueden hacer más de 2. Caben 37 más."
  → "Faltan brazos: vende todo lo que hace, y con 3 brazos no hace más de 2 piezas. Toma más brazos: caben 37."
  The same "sus brazos" appears on the tile "todo lo que pueden sus brazos".
- `seat_sheets._idle` `[C]`: "Falta tela: no llegó lo que ordenaste comprar." → add "Sube el tope o escribe a quien la vende."
- `seat_sheets._notes` `[C]`: "A este precio pierdes en cada pieza." → add "Sube el precio o baja lo que pagas por la tela."
- Relaciones: "Tu casa no tiene hijo soltero en edad de casar." Add when that changes, or "—" if never.
- Cabildo: "Mociones abiertas 1" shows a count but not the motion (`dock.js:683`). The motion ("tasa de pescado fresco a 2,75") appears only in the crónica. List it: "Mociones abiertas: tasa del pescado fresco a 2,75 pesos la pieza (propone Saladero El Ancla)."
- Cabildo: "no te presentas sin cambios" (`dock.js:443`) reads as one sentence, "you do not stand without changes". Under it, the card's text "Tu casa se presenta a regidor del Cabildo…" states as fact the act you are not taking.
  → "No te presentas (sin cambios)." and "Si te presentas, tu casa sigue de candidata…".

### 3.12 Numbers still unedited inside the dock — rule 4 `[V]` unless marked
- Resumen projection: "-10", "-8", "-50", "-16" use a hyphen-minus (`projSheet`, `dock.js:562` and `:567`). They should use "−" (U+2212).
- Cabildo STAND fact: "tela (en la plaza, a 7,3; precio habitual, 14)". Write "a 7,29 pesos; precio habitual, 14,00 pesos". The plaza on the same screen shows 7,29 and 14,00. The cause is `num()` dropping decimals; the TASA and abasto facts have the same flaw.
- Sastrería tile: "GANANCIA POR PIEZA unos 22,19 / vendes a 30,00 · te cuesta unos 7,81". The tile never says "pesos".
- STOCK fact `[C]`: "Tope: 9 pesos la pieza." → "Tope: 9,00 pesos la pieza."
- `[C]` "30% de tu caja", "alcabala al 3%". Write "30 %" and "3 %".
- OVERCHARGE and INSPECT `[C]`: "la multa es de 3 veces." Three times what? Rewrite: "la multa es 3 veces lo que cobraste de más." The INSPECT options read "(vendió 12)", which needs "12 piezas".
- STOCK "Aviso" `[C]`: "Aviso: recortado a 72: 6 vueltas de uso; recortado a 65: la caja no da para más."
  → "Aviso: compras 65, no 72: con más tendrías para más de 6 vueltas, y la caja no da para más."
- Libros: "MANDO 0 12º de 50" and the bar's "SOMBRA 5" have no unit and no gloss. Rewrite: "Mando: 0 (12.º de 50 casas)".

### 3.13 One word, one thing — rule 5 `[V]` unless marked
- "Gana su favor." on a house's Regalo act. The glossary keeps "favor" for the Governor. For a house: "Mejora cómo te mira."
- OVERCHARGE result `[C]`: "Vendes ropa sobre su tope de 2,75…". "tope" is the player's own buying limit. → "Vendes ropa por encima de la tasa de 2,75 pesos…".
- "Aviso: sin materia prima el taller no produce." `[C]` → "Aviso: sin tela la sastrería no hace nada."
- "Sin licencia de obraje no puede tomar obra pública." `[C]` → "Necesitas licencia de constructor para tomar las obras de la ciudad."
- Sastrería: "sin compra ordenada" stands right beside "esta vuelta compró 1 a 6,67". → "no tienes compra ordenada; esta vuelta compró 1 pieza a 6,67 pesos, por la orden de la vuelta pasada."
- Liquidar button "Liquidar ropa al 85 %…" against the card title "Liquidar la ropa". One form: "Liquidar la ropa".
- RESOLVE `[C]`: the title says "la ciudad", the text "el Cabildo". DEMAND `[C]`: "que la embargue", where "la" refers to the debt.
- Familia: "Genio: especulador audaz" (round 1, not changed).

### 3.14 Developer or meta text — rules 2, 8 `[C]` unless marked
- "Más de 3 en una decisión." → "Solo caben 3 órdenes en una vuelta: quita una."
- "Orden no reconocida." and "Verbo desconocido: None." → "El escribano no entiende esa orden."
- "No hay a quién pedir en esta partida." → "Ninguna casa de la ciudad puede darte eso ahora."
- End sheet: "Para jugar otra partida hay que abrir el juego de nuevo." Refresh error: "Cierra el juego y ábrelo de nuevo." Both say "el juego", which rule 8 forbids.
  → "La crónica de tu casa termina aquí." and "Se perdió el hilo con la ciudad: vuelve a abrir la página."
- The room's close button has `title="esc"`.
- The fallback card title `v.capitalize()` shows the English verb.
- `[V]` "QUÉ PUEDES HACER (0 de 3 órdenes, 0 de 2 cartas)": the tail is lower case in a small-caps heading. The Familia children table and Órdenes dadas have a blank header column.

### 3.15 Plaza — round-1 #11 `[V]`
- "Índigo crudo" and "Índigo en panes" sort after "Yuca". Sort with Spanish collation, accents folded.
- ▲/▼ are coloured green and red by direction, not by good or bad for you. Rising tela is good for a seller and bad for a buyer.
- "Barra de oro" / "Lingotes de hierro": one number for both ("Oro en barras", "Hierro en lingotes"). The TRATOS strip says "lingotes de oro" for the same good.
- "mercaderes de ultramar" → "los mercaderes de ultramar", as the other sellers have their article.

## 4. New slips the pass introduced
1. "nueva precio mínimo" — 3.4.
2. "1 piezas", "1 brazos", "1 pesos", "se vendieron 1" from the new `said()` / `_words` — 3.5.
3. "del cal", "del carne curada" from the new `de()` / `el()` / `deG` — 3.5.
4. "Aceptas la oferta de X: acepta: …" with a doubled verb, and "postura" surviving inside a matched line — 3.3.
5. Two forms of the same letter between JS and Python — 3.9.
6. "Enviado la vuelta pasada." for a letter — 3.3.
7. Half-turned lines: "Ya se presenta… hasta que la retire" and "Retiras… y deja correr" — 3.1.
8. "no te presentas sin cambios" — 3.11.

## 5. The shared 3D page, in brief `[V]`
Nothing above the dock was in the pass, and it shows. In order of how often a player sees it:
- **Strip.** "Alcabala 3.5%", "Contento 64%", "Casas en quiebra 0 / 50" use a decimal point and no space before "%". "muralla 0/48 lienzos". At 1366 the status "la vuelta espera tu sello" is cut off at the right edge.
- **Ticker.** "harina 15.00 ▲200%" uses a decimal point and no space. "pescado" and "vino" are short names that the plaza does not use.
- **TRATOS DE LA SEMANA.** "semana" is a fourth name for a turn. "Casa de Moneda → la Corona: 2 lingotes de oro a 175.00" uses "lingotes" where the plaza says "Barra". "PUEBLOS → la ciudad: 326.3 maíz a 0.74" is a bare good with a decimal point. "la importación → la ciudad" is not a party.
- **Voices.** "furioso · T9": write "vuelta 9".
- **News lines.** "Depósito real: compró 3.9 ladrillo…", "Reserva: 5.4 unidades", "invirtió 47.5 pesos (tesoro+28, vivienda+19)" read like a debug print.
- **Minimap and help.** "mis obras" on the minimap; "→: turno" and "esta ayuda" in the key list.

One pass with the same `fmt` and good labels the dock uses would fix most of it.

## 6. Checked and sound
- Both widths. At 1920x1080 and at 1366x768 the dock's rendered text had no cut-off element on any sub-tab. At 1366 the dock gets about 350 px of height and scrolls, and Relaciones keeps three columns that read in order. The pictures are `w1366_persona_relaciones.png`, `w1366_casa_obra-sastrería.png` and `w1366_plaza.png`.
- The new Relaciones layout (list, house, acts) reads well. Badges now show only for a real lean. The acts' notes give the cost in pesos. A house that cannot take a gremio says why: "Minas del Chocó no hace ropa: un gremio se ofrece a quien hace lo mismo."
- The contraband warning on the sombra sheet has a number and a consequence for each risk.
- The obra block "LA OBRA" lists what the work waits for and where each material sells.

## 7. What I could not see
- These rare lines only in the code: bids and remates, probanza, BRIBE, Cabildo motions and votes (the seat has no seat on the Cabildo), a refused or failed offer, a marriage, the VOTE refusal after voting, a rebuild. They are marked `[C]` above, with the real engine lines put through `person()`.
- The end sheet and the bankruptcy sheet.
- The sounds.
- Whether "1 vuelta" for the repair is wrong in the engine or only in the words. That is in the plan's core list.

## 8. Glossary proposals for Daniel (proposals only; nothing added)
1. **precio mínimo** for the gremio's floor everywhere, including core text, the crónica and other houses' letters. Retire "postura" from all player-facing text.
2. **tope** only for the player's own buying limit. The Cabildo's cap is **tasa** ("por encima de la tasa").
3. **decomisar** for contraband seized; **embargar** only for a debt.
4. **favor** only for the Governor. For a house, "cómo te mira", which the page already uses.
5. A quantity is "N de \<good\>" unless the good is counted in pieces. Water and timber are never "piezas".
6. One name per good across the plaza, the strip and TRATOS: "oro en barras" or "barra de oro", not both.
7. **Réditos** always in pesos per turn on the player's screens ("15 pesos por vuelta"). The rate can follow in brackets.

## Not checked
- The sim's own figures. For example, whether 315 pesos owed after one turn on 300 at 5 % is right (300 + 15).
- Whether the parte's "+329" ties to the sheet's "+49".
- Lore and period accuracy of terms beyond the glossary.

## Asks
- **For whoever writes the next pass:**
  - Widen `person()` for "Ya/No" refusals, offers and rebuild lines.
  - Fix the number and gender helpers.
  - Route the crónica and the Relaciones history through the same rewriting.
  - Make the scribe check a censo against a repair in the same batch.
- **For core** (level 3, `c16-qa` before merge):
  - The raw good in `c1600/orders/agent_actions.py:222` and `:3840`.
  - "postura" in `c1600/sim/chronicle.py:53`.
  - "al {:.0%}" in `c1600/systems/politics.py:453` and `:477`.
  - "entran de regidores" with one house.

## Next
- Walter (`c16-tracer`): the source of each crónica and history line the seat shows raw (3.6), and why the scribe passes the censo (3.7).
- Bruno (`c16-bridge`): caja +329 against ganancia +49 in one turn, with the loan, the contraband and the repair's first payment (round-1 #8).
- Danilo (`c16-definitions`): "precio mínimo" against "postura", "decomisar" against "embargar", "obraje", "favor" (section 8).

## State I left
- The spare game on port 5078 is one turn further, at turn 9, with the orders listed under "What I ran". Results:
  - The censo was refused.
  - A gremio of ropa was formed with Compañía de Algodón, so the price of ropa now sits at the floor of 30,00.
  - Casa Aguirre owes Minas del Chocó 315 pesos, due turn 17.
  - The caja went from 956 to 1284 pesos.
- No server was started, stopped or restarted. Port 5077 was not touched.
- No code was changed and nothing was committed. Only this note was written.
- My scratch folder `_crew_scratch/elena/` (probe script, engine-line lists, browser profile, page scripts) was deleted at the end. The pictures and text dumps stay in `logs/hunt/review2/` (git-ignored), as the caller asked.

## About my brief
The brief was clear. Two things would have saved time. First, a pointer to a game state that has a ruined building, a seat on the Cabildo and an open remate: then the rare lines could be seen on screen and not only through `person()`. Second, a sentence on whether the crónica counts as the seat's words. It was treated here as in scope, because the seat shows it inside the dock.
