# c16-ux — the words of the seat's screen (/play3d), first review — 2026-12-24
**Status:** AMBER — the structure is sound; the short functional text (labels, results, refusals, units) breaks one voice, one name and one number format, and the price of a loan is written so that a careful reader gets it wrong.
**Level:** 2 (asked: 2). **Round:** 1 on this topic. **Took:** about 20 min.
**Looked at:** commit f9eb616 on `seat-play-fixes`; working tree clean.

This is the baseline the standard was written from (`docs/view/SEAT_WORDS.md`, ruling V27). It was run from the brief before `c16-ux.md` existed, so it keeps its own order of sections, not the guide's.

**How each claim was checked.** `[V]` = seen on screen (a 1920x1080 picture, or the dock's rendered text read out of the page). `[J]` = only in `/api/seat/state`. `[C]` = only in the source; not seen rendered.

**What I ran.** A spare game of the seat on its own port, at turn 15, played one turn through the page (a repair, a contraband landing, a censo that was refused, a loan request that was accepted, a letter). About 60 pictures, one per sub-tab, before and after the turn. No code changed.

## Bottom line
Fix the fifteen items of (b) and follow the eight rules of (e), and most of the rest goes with them. Two findings are about what the words say, not how: "no hay margen para contratar brazos" fires when the building is full, and "Al 5 %, a 8 vueltas" is 5 % each turn. One needs a tracer, not a writer: the same turn shows three results for the house (item 8).

## (a) Overall judgement

1. The structure is sound and the best lines are very good (the letters in `seat_town.py`, the chronicle, "Es una cuenta, no una promesa"). The sloppiness is not in the long prose; it is in the short functional text: labels, results, refusals, units.
2. There are three voices on one screen: a narrator who says *tú*, an engine that reports in the third person about "su sastrería" ("contrata brazos…", "desembarca 40 tela…"), and a Spain-only *vosotros* ("ENTRE VOSOTROS", "dejáis", "Pedid"). The engine's voice is the one that reads as unfinished.
3. A handful of words carry too many meanings. **pedir** does seven jobs, **obra** four, **libros** three, **mando/mandos** two. A first-time player cannot build a vocabulary from them.
4. Numbers are not yet edited: decimal point above the dock and decimal comma inside it, three thousands conventions, four ways of writing a per cent, two minus signs, the same figure at two precisions in adjacent boxes, and several numbers with no unit or no label saying what they measure.
5. Refusals and warnings mostly state a fact and stop. One says the wrong thing ("no hay margen" means the building is full), and the price of a loan is written so that I misread it myself: the act says "Al 5 %, a 8 vueltas" and the rule is 5 % each turn, 300 pesos becoming more than 400. Fix the top 15 and apply the eight rules in (e), and most of the rest goes with them.

---

## (b) The 15 worst, ranked

### 1. The engine's third-person voice in every result `[V]`
Where: Parte, "LA VUELTA PASADA" strip, Órdenes dadas, the scribe's sheet.
- "hecho: sube ropa: 30,70 → 31,62 pesos"
- "contrata brazos en la sastrería: 33 → 40 (la casa entera: 33 → 40) → 40 oficiales"
- "desembarca 20 tela sin registro por 196 pesos (por la aduana: 431)"
- "manda tener siempre 40 de tela en almacén (hay 13), pagando hasta 9,00 → 40 de tela"
- "repara su sastrería dañada en piedra coralina: unos 247 pesos a precios de hoy, 1 vuelta (247 la primera); pero de piedra coralina otras obras abiertas piden 422 y en la ciudad hay 0: se reparte entre todas y la obra tardará más" then "queda en 247 pesos"
- "RECHAZADA: su sastrería: con la obra abierta no se da en prenda"
- "✓ ✉ ofrece a Minas del Chocó (#18): pedir prestados 300 pesos al 5% por vuelta, a 8 vueltas"

Why: these were written for the model. Third person and "su" where the rest of the screen says "tu"; no articles ("sube ropa", "40 tela"); two colons in a row; "oficiales" where the screen says "brazos"; an internal id (#18); "(247 la primera)" and "(la casa entera: 33 → 40)" mean nothing to the player; "queda en 247 pesos" presents a cost as a state; "hecho:" in lower case beside "RECHAZADA:" in capitals.

Rewrite (one form for all: verdict, full stop, one sentence in *tú* or impersonal past):
- "Hecho. La ropa pasa de 30,70 a 31,62 pesos."
- "Hecho. La sastrería pasa de 33 a 40 brazos."
- "Hecho. Entraron 20 de tela sin registro por 196 pesos; por la aduana habrían costado 431."
- "Hecho. La casa comprará tela hasta tener 40 en almacén (hoy hay 13), sin pagar más de 9,00 pesos."
- "Hecho. Empieza la reparación: unos 247 pesos y, si hay materiales, 1 vuelta. Falta piedra coralina en la ciudad (otras obras necesitan 422 y no hay): puede tardar más."
- "Rechazada. El convento no presta sobre un edificio en reparación; pídelo cuando acabe la obra."
- "Enviada. Pides a Minas del Chocó 300 pesos prestados: 15 de réditos por vuelta, a devolver en 8 vueltas."

### 2. The price of a loan is said three ways, and the page that sells it says it worst `[V]`, rule `[C]`
Where: the act on a house's page, "Pedirle un préstamo … Al 5 %, a 8 vueltas" (tooltip only) · the chip and the log, "pides un préstamo de 300 pesos al 5 %, a 8 vueltas" · the scribe, the Parte, Relaciones and the Crónica, "al 5% por vuelta, a 8 vueltas" · after it is granted, "Le debes 315 pesos · vence en la vuelta 24" · Dinero's table, column "interés": "5 %" `[C]`.
Why: I read "Al 5 %, a 8 vueltas" and "Le debes 315" as a loan that costs 15 pesos, and wrote that down as a finding. The rule (`politics.py`, `accrue`) is simple interest of 5 % of the principal every turn: 15 pesos a turn, so more than 400 owed by turn 24 (it stood at 315 after one turn; I did not count the exact number of charges). The player learns the real price only from an engine line in another voice, and "Le debes 315" never says it grows. If a careful reader gets the price of the commonest contract wrong, the words are wrong.
Rewrite: never a bare rate. Act: "Pedirle un préstamo de [200] pesos · réditos: 10 por vuelta · a devolver en 8 vueltas (unos 280 en total)". Debt line: "Le debes 315 pesos (300 y 15 de réditos); crece 15 por vuelta; vence en la vuelta 24." Dinero column: "réditos por vuelta". Chronicle: "Minas del Chocó presta 300 pesos a Casa Aguirre, con réditos del 5 % por vuelta." One word for the price of money: **réditos** (the censo card already uses it), not "interés" in one table and "réditos" in the next cell.

### 3. The scribe says "pasará" and mixes three moods `[V]`
Where: the seal sheet, "TU ESCRIBANO DICE".
- "pasará: desembarcaría 20 tela sin registro por 196 (por la aduana costaría 431)"
- "pasará: ofrecería a Minas del Chocó: pedir prestados 300 pesos…"
- "pasará: escribe a Minas del Chocó"
- "pasará: toma 250 pesos a censo sobre su sastrería…" + "quedará en 250 pesos" (this one was then RECHAZADA, because the repair was sealed in the same turn).

Why: "pasará" reads as "this will happen" and it did not; future + conditional + present in one line; "ofrecería … pedir prestados" says you offer to ask.
Rewrite: label "Sin reparo:" / "Con reparo:" / "Será rechazada:", then an infinitive-free sentence in the future: "Sin reparo. Entrarán 20 de tela sin registro por 196 pesos (por la aduana, 431)." "Sin reparo. Minas del Chocó recibirá tu petición de 300 pesos." And when two orders of the same turn collide, the scribe must say so: "Con reparo. Si reparas esta vuelta, el convento no prestará sobre el edificio."

### 4. "pedir" means seven things `[V]`
"pides 31,62" (your price) · "la gente pidió 22,2" (demand) · "una pide 1,7" (a piece consumes) · "Pedir [250] pesos" (borrow) · "Pedir al Gobernador" (petition) · "otras obras piden 422" (need) · "la plaza pide 7,15 y tu tope es 9" `[C]` (market price). On the Sastrería sheet four of these are within a hand's width.
Rewrite: "vendes a 31,62" / "tu precio: 31,62" · "la gente quiso 22,2" · "cada pieza gasta 1,7 de tela" · "Tomar a censo [250] pesos" · "Petición al Gobernador" · "otras obras necesitan 422" · "en la plaza está a 7,15". Keep "pedir" only for asking a person for something (a loan, a daughter's hand).

### 5. "obra" means four things, and the thing it should name has five names `[V]`
- the house's business: "SUS OBRAS", "Sus obras: mina", "mis obras" (minimap), "Sin cifras de esta obra" `[C]`
- a repair in progress: "LA OBRA", "dañado · en obra", "con la obra abierta", "otras obras piden 422"
- public works: sub-tab "Abastos y obras", group "Gremio, abastos y obras" `[J]`
- building cost: "obra unos N pesos" `[C]` (Fundar)

And the business itself is also "taller" ("Tu taller" `[J]`, "lo gastan los talleres" `[V]`), "edificio" ("El edificio vuelve a estar sano"), "negocio" ("Un negocio nuevo" `[C]`), "obraje" (letters, chronicle `[C]`).
Why: in Spanish "sus obras" is his deeds or his building works, never his businesses. "La obra espera 5,84 de cal" two lines under the heading SASTRERÍA is unreadable until you know the code.
Rewrite: see the glossary. **negocio** for what the house runs ("TUS NEGOCIOS", "mis negocios"), its own name whenever known ("la sastrería"), **edificio** for the walls, **obra** only for building work in progress, **obras públicas** for the Cabildo's.

### 6. *Vosotros* in a Caribbean game whose narrator says *tú* `[V]`
"ENTRE VOSOTROS" (heading of every house's page) · tooltips "Los dos dejáis de vender por debajo de ese precio", "Una boda os hace parientes", "según su caja y lo que haya entre vosotros" · "sois parientes" `[C]` · the player's own house in a 3D bubble: «Pedid otro almacén, que este se nos queda chico.» (a peninsular imperative with an American "chico").
Rewrite: "ENTRE LAS DOS CASAS" (the page already says "ventas entre las dos") · "Ninguna de las dos casas vende por debajo de ese precio." · "Una boda emparenta a las dos casas: cuenta en la honra y en los votos." · "según su caja y lo que haya entre las dos casas" · "son parientes" / "las dos casas son parientes" · «Hay que pedir otro almacén: este se nos queda chico.» Keep *vuestra merced* in the letters: that is right and is period, not Spain.

### 7. A refusal that says the wrong thing, and two reasons for one order `[V]`
- "Tomar 4 brazos · sastrería — no se puede: no hay margen para contratar brazos" (Resumen, projection; Órdenes dadas turns 11 and 12). In the code this fires when the building is full (40 of 40). "Margen" reads as profit margin, which on this sheet is a figure in a box three inches away. "Contratar" where the order is called "Tomar".
- On the same works, the Brazos row says in red "ahora se rechazaría: tela alcanza para 7 piezas y los brazos que hay dan 15; primero tela · como mucho 10 más por vuelta": another reason, no article, telegraphic, and "como mucho 10 más" beside a disabled + button.
- "sastrería: en las últimas 3 vueltas sus brazos hicieron 1 de las 4 piezas que podían; primero insumo, después brazos" (Órdenes dadas).

Rewrite: "No cabe ni uno más: la sastrería tiene 40 brazos de 40." · "Aún no: la tela alcanza para 7 piezas y tus brazos pueden hacer 15. Compra más tela antes de tomar brazos." · "Aún no: en las últimas 3 vueltas tus brazos hicieron 1 pieza de las 4 que podían. Dales tela antes de tomar más." Show one reason, the one the gate will use.

### 8. Money that a newcomer cannot reconcile, because the labels do not say what is counted `[V]`
Same turn, same house: "Caja 2235 → 2309 +74" (Parte) · "DEJÓ ESTA VUELTA +112 pesos / lo cobrado, menos jornales y tela comprada" (Sastrería) · "Entró esta vuelta 253 pesos / Salió esta vuelta 63 pesos" (Resumen; 253 − 63 = 190). Three different results of one turn, none explained. Likewise Plaza: "Precio de la plaza 35,10 pesos" beside "Se pagó de media 31,62 pesos"; and the projection's column "la caja" holds a change (+22), which the footnote has to explain.
Rewrite: Resumen "Cobrado por ventas 253" / "Pagado en jornales 63" (if that is what 63 is) / "Pagado en compras 81" / "Queda en caja +74". Sastrería tile "GANANCIA DE LA VUELTA +112 · ventas menos jornales y tela". Plaza "Precio de hoy 35,10" / "Tú vendiste a 31,62". Projection column "la caja sube o baja" and drop the sentence from the footnote. I did not trace why the three differ; I only say the screen does not let me.

### 9. Number formats are not edited `[V]`
- Decimal point above the dock, comma inside it: "Alcabala 3.5%" (top strip) vs "alcabala 3,5 %" (Plaza); ticker "embutidos 43.93 ▲214%"; "Casa Aguirre → la ciudad: 8 ropa a 31.62"; "Se remata el abasto de carne … a 6.99 por 4 vueltas".
- Thousands: "Tesoro real 1.093 pesos" (top) vs "Tesoro real 1093 pesos" (Gobernador) vs "caja 2309 pesos" vs "(24.650)" (Libros).
- Per cent, four ways: "3,5 %", "7,14% al año", "al 85% de la plaza", "±30%" `[J]`, "▼12 %", "10 % menos".
- Minus: "Precio de la ropa · -10 %", "-33", "-55" (hyphen) vs "−305", "−14" (minus). A rise has no sign: "Precio de la ropa · 3 %".
- "~13,75", "~17,87" beside "unos 247 pesos": two ways to say "about"; "~" is not Spanish usage.
- One figure, two precisions, close together: tasa "pescado a 2,8" (Cabildo) vs "pescado fresco a 2,75" (Plaza); "tela (plaza 7,2, lo usual 14)" vs "7,15" and "14,00"; "cobró 474,3 pesos" (Parte) vs "cobró 474 pesos" (tile); "la obra espera 5,84 de cal, 3,73 de madera…" and in the next box "espera 5,8 de cal, 3,7 de madera…"; "tenía 14,4 → gastó −14 → trajo +13 → hay 13,4"; "(hay 13)" vs "13,4"; "primera: Cañaveral de Ríos (53)" for 52,6.
- "pagando hasta [9] p" (a lone "p" for pesos, Mandos).

Rule: see (e) 4. One function for money, one for quantities, one for per cent, used by the strip above the dock too.

### 10. Three grammatical persons in one control `[V]`
Cabildo, "Candidatura": buttons "me presento / no me presento" (first person), reading "no te presentas sin cambio" (second), note "Tu casa se presenta a regidor, y sigue presentándose hasta que se retire." (third). Next to it "Votar regidor" and on a house's page "Votarle regidor" (not Spanish), and the fact "con asiento puedes proponer tasas a lo que compras".
Rewrite: label "Candidatura a regidor" · buttons "Presentarse / No presentarse" · reading "No te presentas" · note "Si te presentas, tu casa sigue de candidata en cada elección hasta que la retires. Próxima elección: vuelta 17." · "Votar a un regidor" · on the house's page "Darle tu voto para regidor" · "Con asiento podrás proponer tasas sobre lo que compras".

### 11. Goods and sellers: one English word, wrong words, engine ids `[V]`
- "Índigo cake" (Plaza; `good_names.indigo_cake`). Also sorted after "Yuca": the accented Í goes last.
- "los graneros de la ciudad" sells tela, cal, herramientas, ladrillo and 16 of pescado fresco. Granaries do not.
- "de su propio almacén 0,6" as the name of a seller of resma de papel; "género de fuera, por mar" in a column headed "quién vende"; "PUEBLOS → la ciudad: 306 maíz" and "la importación → la ciudad" (TRATOS panel).
- "Madera serrada" (good) vs "madera aserrada" (building material, `MAT`) `[C]`; "Granos de cacao", "Troncos", "Barra de oro" / "Lingotes de hierro" (singular and plural mixed).
- "Bodega del Puerto · Antonio · no hace nada" (Relaciones list; seven merchant houses "do nothing").

Rewrite: "Añil en panes" (and "Añil en rama", "Tinte de añil": añil is the word of the time and of the place) · sort with `localeCompare('es')` · "los almacenes de la ciudad" · "vendedor sin nombre" or hide the row · "mercaderes de la flota" / "géneros de ultramar" · "los pueblos de indios" (already used in the Plaza) · "Madera aserrada" in both · "Cacao en grano", "Madera en rollo", "Oro en barras", "Hierro en lingotes" · "comercia; no fabrica".

### 12. Gender and state around the works `[V]`
"SASTRERÍA [dañado]" (pill beside a feminine name) · "Sastrería 40 de 40 brazos · dañado" · "QUÉ LA FRENA" (feminine) then "Edificio dañado" · "⚠ 4 vueltas sin pagar y te lo embargan y lo venden" under "Censo sobre tu sastrería" · "El edificio vuelve a estar sano." (a building is not *sano*) · `COND.razed` "en ruinas" vs the idle line "arrasada" `[C]`.
Rewrite: the pill always names its noun: "edificio dañado", "edificio dañado · en reparación", "edificio en ruinas", "edificio en buen estado" · "Si dejas 4 vueltas sin pagar, el convento embarga la sastrería y la vende." · "El edificio vuelve a estar en buen estado."

### 13. "El almacén, paso a paso" `[V]`
"Tela tenía 14,4 → el trabajo gastó −14 → la plaza trajo +13 → hay 13,4" · "Ropa tenía 0 → se hizo +8 → la plaza vendió −8 → hay 0" · after the contraband: "entró por otra vía +19,9".
Why: "gastó −14" is a double negative; the plaza does not sell your clothes, you sell them in the plaza; "la plaza trajo" for a purchase; "por otra vía" hides the contraband the player has just ordered (and shows 19,9 for 20); a title with a comma and a dot ("EL ALMACÉN, PASO A PASO · ESTA VUELTA").
Rewrite: title "EL ALMACÉN ESTA VUELTA" · "Tela: había 14,4 · se gastaron 14 · se compraron 13 · quedan 13,4" · "Ropa: había 0 · se hicieron 8 · se vendieron 8 · quedan 0" · "entraron de contrabando 20". Plain past, no signs: the verb carries the sign.

### 14. Time has six names `[V]`
"vuelta 15" (everywhere) · "TRATOS DE LA SEMANA" and «¡Buena semana!» · "→: turno" (help strip) · "T15", "T16" (Voces) · "La caja anda corta este trimestre" `[C]` · "Año 3 de esta crónica · un año son 4 vueltas" (Familia) while the strip says "Anno Domini 1589" · "la alcabala va hoy al 3,5 %", "a precios de hoy", "Lo que la plaza trae hoy".
Rewrite: a vuelta is a quarter; say so once ("vuelta 15 · año de 1589") and then: "TRATOS DE ESTA VUELTA", «¡Buena temporada!», "→: pasar la vuelta", "vuelta 15" for T15, "Año de 1589 (cuatro vueltas hacen un año)". Keep "hoy" out of labels ("la alcabala está al 3,5 %"); "este trimestre" is correct and can stay.

### 15. Colloquial, translated or internal words on the cards `[V]`
- "⚠ 15% de las veces te pillan: pierdes la carga y pagas multa" → "De cada 100 veces, 15 te descubren: pierdes la carga y pagas multa." (and "a vuestra merced le cogieron un desembarco" `[C]` → "le sorprendieron un desembarco", which is the chronicle's own verb)
- "Traes tela fuera de los libros, a precio extranjero." (calque of *off the books*; "precio extranjero" is not said) → "Entras tela sin registro, al precio de fuera y sin pagar aduana."
- "…el Gobernador embarga de tu almacén hasta lo que trajiste y te multa con otro tanto de lo que pagaste" → "Durante 8 vueltas cualquier casa puede denunciarte. Si la denuncia prospera, el Gobernador decomisa hasta lo que entraste y te multa con otro tanto." (*decomisar* for contraband, *embargar* for debts)
- "⚠ falta piedra: otras obras piden 422 y la ciudad tiene 0; se reparte" → "Falta piedra coralina en la ciudad: otras obras necesitan 422 y no hay. La reparación esperará."
- "Deja el puntero sobre un acto para saber qué hace." → write what each does under its name; "acto" → "acción".
- "ir a su hoja" → "ver la sastrería"; "0 de 3 órdenes · lo cambiado, en verde" → "0 de 3 órdenes · en verde, lo que cambias".
- "MANDOS · quedan puestos hasta que los cambies" (and MANDO is also one of the four books) → "ÓRDENES QUE SE MANTIENEN · valen hasta que las cambies".
- "Faltó 14,2 quien lo traiga, lo vende" → "Faltaron 14,2: lo que traigas, se vende."
- Tooltip "1 órdenes posibles" → "1 orden posible"; "Naves en la mar 15 (1 atacadas)" → "(1 atacada)".
- Truncated at 1920 px: "● la vuelta espera tu se…", "● la vuelta espera tu sello · siguiend…", "● la vuelta espera tu sello · ♪ clic p…".

---

## (c) Glossary: one name for each thing

| Thing | Names found | Propose |
|---|---|---|
| What the house runs (sastrería, molino, hacienda, mina, bodega) | obra, obras, taller, talleres, negocio, edificio, obraje, tierras | **negocio** (generic, "tus negocios"); its own name when known; "taller" only as a type |
| The walls | edificio, sastrería, "lo" | **edificio**, with its state: en buen estado / dañado / en ruinas |
| Building work in progress | la obra, en obra, obra abierta, reparación, reconstrucción | **obra** (reparación or reconstrucción), nothing else |
| The Cabildo's contracts | abastos y obras, muralla, lienzo, tramo | **obras públicas**; **lienzo** of the wall (drop "tramo") |
| Workers | brazos, oficiales, manos (code), "mozos y escribientes" | **brazos** |
| To hire / to dismiss | tomar, contratar / despedir | **tomar / despedir** |
| Wages | jornales | **jornales** (fine; wages only) |
| The price of borrowed money | interés, réditos, "al 5 %", "al 5% por vuelta" | **réditos**, always "por vuelta" and with the sum in pesos |
| The turn | vuelta, turno, semana, T15, hoy, trimestre | **vuelta**; "cuatro vueltas hacen un año" |
| The market | la plaza, el mercado, la ciudad ("→ la ciudad: 8 ropa") | **la plaza** |
| The townspeople as buyers | la gente, la ciudad | **la gente** |
| A good | género, géneros, "piezas", existencias, carga | **género** |
| What a negocio consumes | insumo, "lo que gastas", "entra", material | the good's name on screen ("Tela"); in rules **materia prima**; retire "insumo" |
| Building materials | piedra / piedra coralina, material, "la" | **materiales de obra**, each by its good's name |
| Unit of a good | pieza, piezas, nothing ("13,4 en casa", "una pide 1,7") | never a bare number: "13,4 de tela"; **pieza** only for made goods; cloth could be in **varas** |
| The house's stock | en casa, en almacén, almacén, existencias | **en almacén** |
| A storehouse for hire | bodega, bodegas ajenas | **bodega** |
| The house's money | caja, oro (code), PoE, pesos, p | **caja**, in **pesos** written out |
| Your selling price | pides, lo que pides, precio, "fijado por ti" | **tu precio** / "vendes a" |
| The market's price | la plaza a, la plaza corre a, en la plaza a, en la plaza va a, precio de la plaza, la marca dorada | **en la plaza, a 35,10** |
| The usual price | lo usual | **precio habitual** |
| The Cabildo's legal ceiling | tasa, precio máximo, "tasa ≤", cap | **tasa** (glossed once: "precio máximo que fija el Cabildo") |
| Your own buying limit | tope, pagando hasta, paga como mucho, hasta N pesos | **tope de compra** |
| A bid's ceiling (muralla) | techo | **tope de la puja** |
| A guild's floor | suelo del gremio, precio mínimo, mínimo, postura, "gremio ≥" | **precio mínimo del gremio** |
| A bid | puja, postura, tu precio, ofrecer | **puja** |
| Standing purchase | Insumo: tela, Tela en almacén, orden de compra, mandas tener, mandado | **compra de tela** ("Compra de tela: tener 40, tope 9,00") |
| Sell off stock | Liquidar existencias de la ropa, Liquidar ropa | **Liquidar la ropa** |
| What costs one of the three | orden, mando, acto, decisión, cambio | **orden** |
| The fixed controls of a negocio | MANDOS | **órdenes que se mantienen** |
| The power ledger | Mando | **Mando** (keep; free the word from the controls) |
| The four score ledgers | los libros, los cuatro libros, libro de Mando | **los cuatro libros** |
| A house's accounts | los libros ("Averiguar sus libros", "LO QUE PROYECTAN LOS LIBROS", "fuera de los libros") | **las cuentas** ("Averiguar sus cuentas", "Lo que prevén tus cuentas") |
| A screen for one house / one negocio | página, hoja, ficha | **página** |
| The turn report | parte, el parte entero, el parte de la vuelta | **el parte** |
| To end the turn | Sellar la vuelta, Enviar y pasar la vuelta, Pasar la vuelta, Pasar vueltas | bar: **Revisar y sellar**; sheet: **Sellar y pasar la vuelta**; skip: **Pasar N vueltas sin órdenes** |
| Caught smuggling | te pillan, le cogieron, sorprenden, hallan | **descubrir** (cards), **sorprender** (chronicle) |
| Taking goods | embargar (debt and contraband), decomisar | **embargar** for debts, **decomisar** for contraband |
| Head of a house | cabeza, la cabeza de la casa, mayordomo | **cabeza de la casa** |
| The head's type | Genio (own house), unlabelled (others), temper | **Tipo de casa** |
| The head's traits | Carácter | **Carácter** |
| Reputation of blood | Fama en la ciudad, Su nombre, sangre, "lo que se dice de tu sangre" | **Fama** on both pages |
| Regard of another house | Cómo te mira, favor, ▼ 1 | **Cómo te mira** (houses), **Favor** (Governor) |
| The Governor's room | la sala, su salón, el palacio | **el palacio** |
| To make | hace, fabrica (engine), hacer | **hacer** |
| To investigate | Averiguar sus libros, espías, mandar mirar los libros, averiguación | **averiguar** / **averiguación** |
| Ships | naves, navíos, flota, flotas | **naves**; **flota** only for the fleet in port |

---

## (d) Everything else, by screen

### Strip above the dock and the 3D overlays `[V]`
- "muralla 0/48 lienzos" → "Muralla: 0 de 48 lienzos" (the only chip in lower case).
- "Contento 69%" → "Contento: 69 %"; "Casas en quiebra 0 / 50" → "Casas quebradas: 0 de 50".
- "Casa Aguirre — negocia en el mercado (334 pesos)" → "… vende en la plaza (334 pesos)".
- Help strip: "clic derecho: mover (no al seguir)", "c: seguir a quien habla (otra vez: dejarlo)", "→: turno", "i: entrar en su casa, o en el Cabildo o el palacio de cerca". Too compressed to parse. → "botón derecho: mover la vista", "C: seguir a quien habla (C otra vez: soltarlo)", "→: pasar la vuelta", "I: entrar en el edificio más cercano".
- Voces: "preocupado · T15" → "preocupado · vuelta 15". The player's own house speaks lines the player did not choose, with a mood ("triunfante"); say whose voice it is ("tu mayordomo").
- Tratos: "Casa Aguirre → la ciudad: 8 ropa a 31.62" → "Casa Aguirre vende en la plaza 8 de ropa a 31,62".
- Minimap: "mis obras / todas las casas" → "mis negocios / todas las casas".

### The bar `[V]`
- "Casa Aguirre · vuelta 15 de 96 · caja 2309 pesos": fine.
- "CAUDAL 9º · MANDO 16º · HONRA 46º · SOMBRA 10": three ranks and one score, unmarked → "SOMBRA 10 puntos".
- "⚖ Plaza" and "Parte" in sentence case beside PERSONA · CASA · GREMIO · CABILDO in capitals: decide whether they are tabs.
- "0/3 órdenes · 0/2 cartas" here, "0 de 3 órdenes" in the sheets → one form ("0 de 3").

### CASA · Resumen `[V]`
- Headings "LA CASA" / "SUS OBRAS" (third person) on a page that says "tu" → "TU CASA" / "TUS NEGOCIOS".
- "Vendido 8 de ropa, 1 de tela" → "Vendido esta vuelta".
- "Deudas: ninguna" / `[C]` "2 abiertas" → "2 deudas".
- "LO QUE PROYECTAN LOS LIBROS · 3 vueltas" → "LO QUE PREVÉN TUS CUENTAS · próximas 3 vueltas".
- Column heads "si la casa decide / hace / vende / cobra / la caja / frente a no cambiar / sin vender / brazos" → "si decides… / harás / venderás / cobrarás / caja (±) / frente a no cambiar nada / sin vender / brazos".
- "…y los rivales lo bajan también" + "hasta hoy los rivales han respondido así 2 de 3 veces" → "…y si los rivales también lo bajan" + "hasta ahora lo han hecho 2 de 3 veces".
- "Tomar 4 brazos · sastrería" / "Despedir 4 brazos · sastrería": the "·" form is a card title, not a row of a table → "Tomar 4 brazos en la sastrería".
- Footnote: "Cada decisión se cuenta con las demás casas siguiendo como están; un cambio de precio se cuenta otra vez con los rivales respondiendo igual." → "Cada fila supone que las demás casas no cambian nada; las de precio se calculan otra vez suponiendo que tus rivales te siguen."

### CASA · Sastrería (the works' sheet) `[V]`
- "de piedra · oficio de sus brazos 2 de 5 · sin herramientas: con 3 haría el doble" → "edificio de piedra · destreza de los brazos: 2 de 5 · sin herramientas (con 3, haría el doble)".
- Tiles "HIZO 8 / de 15 que dan sus brazos" → "HIZO 8 piezas / de las 15 que pueden sus brazos"; "MARGEN POR PIEZA ~13,75 / pides 31,62 · te cuesta ~17,87" → "GANAS POR PIEZA unos 13,75 / vendes a 31,62 · te cuesta unos 17,87".
- Flow headings "ENTRA · TELA / TRABAJAN / SALE · ROPA": good. Inside: "13,4 en casa" → "13,4 en almacén"; "alcanza para 7 piezas · una pide 1,7" → "alcanza para 7 piezas (1,7 por pieza)"; "mandas tener 40, pagando hasta 9,00" → "compra hasta tener 40, tope 9,00"; "compró 13 a 6,22" → "esta vuelta compró 13 a 6,22"; "la plaza a 35,10 pides 10 % menos" (in green, as if good) → "en la plaza, a 35,10: vendes un 10 % por debajo".
- "QUÉ LA FRENA / Tela: hay para 7 piezas y tus brazos dan 15. Mandaste tener 40 y hay 13,4: la plaza no trae más a tu precio; sube el tope o trata con quien la vende" → "QUÉ FRENA A LA SASTRERÍA / Falta tela: hay para 7 piezas y tus brazos pueden hacer 15. Pediste tener 40 y hay 13,4: nadie vende más por debajo de tu tope (9,00). Sube el tope o escribe a quien la vende." The second line starts with "· " and the first does not: bullet both or neither.
- "Edificio dañado: con los mismos brazos hace menos (sin reparar)" → "El edificio está dañado y rinde menos. Repáralo." After the repair order the bracket becomes a 90-character list of materials that repeats the box below it at another precision: keep the list in "LA OBRA" only.
- "LA OBRA / reparación, abierta en la vuelta 15 · le queda 1 vuelta de trabajo / espera 5,8 de cal, 3,7 de madera serrada… cal: en la ciudad se vendieron 7 esta vuelta, a 7,11 · madera serrada: …. Tu casa la compra sola cuando hay; se reparte entre todas las obras abiertas. cal en la plaza madera serrada en la plaza …": one run-on paragraph in small type, "la" with no noun, and five links set side by side with no separator. → a small table: material · falta · se vendió esta vuelta · precio · [ver en la plaza]; then "Tu casa compra estos materiales sola en cuanto alguien los vende; se reparten entre todas las obras de la ciudad."
- "LA CUENTA DE UNA PIEZA · estimada": "Tela 1,7 a 6,22", "Jornales 60,00 entre 8 piezas", "Te cuesta", "Pides", "Te queda" → "Tela: 1,7 a 6,22", "Jornales: 60,00 entre 8 piezas", "Coste", "Tu precio", "Ganancia".
- "Cada vuelta va por este orden: actúa el Gobernador, tu casa trabaja con lo que hay en almacén, y después la plaza vende y compra. Lo que la plaza trae hoy se trabaja la vuelta que viene." → "Orden de cada vuelta: primero actúa el Gobernador, luego tu casa trabaja con lo que hay en almacén y por último se compra y se vende en la plaza. Lo que compras en una vuelta se trabaja en la siguiente." This is the most useful sentence on the page and it is in the smallest type at the bottom.
- Links "ver en el mapa · verla por dentro · seguir a la cabeza de la casa · ropa en la plaza · tela en la plaza": fine; "seguir al cabeza" is not needed, "la cabeza" is consistent with the rest.

### The fixed controls (MANDOS) `[V]`
- "Precio de ropa" here, "Precio de la ropa" on the card and in the log → "Precio de la ropa".
- "31,62 pesos sin cambio" → "31,62 pesos (sin cambios)".
- "la marca dorada es la plaza: 35,10 · fijado por ti" → "marca dorada: precio en la plaza, 35,10".
- "40 brazos jornales 60,00 por vuelta" → "40 brazos · jornales: 60,00 por vuelta".
- "tener [40] pagando hasta [9] p" / "mandado: 40" / `[C]` "sin orden de compra" → "tener [40] · tope [9] pesos" / "ahora: 40" / "sin compra ordenada".
- "hay 13,4 en casa · una pieza pide 1,7 · en la plaza a 7,15" → "hay 13,4 en almacén · 1,7 por pieza · en la plaza, a 7,15".
- `[C]` "tu tope queda por debajo de la plaza: puede que no compre" → "Tu tope está por debajo del precio de la plaza: puede que no compres nada."
- "Liquidar ropa al 85% de la plaza": the button text is made by cutting words out of the card's fact; write it whole: "Liquidar la ropa al 85 % del precio de la plaza".
- `[C]` cap warnings, two wordings of one thing: "Solo 3 órdenes por vuelta: deshaz un cambio para hacer otro" and "Solo 3 órdenes por vuelta: quita una para elegir otra" → the second, everywhere.

### Order cards `[V]` unless marked
- Titles mix four forms: noun ("Precio de la ropa", "Contrabando de tela", "Probanza de limpieza"), infinitive ("Hacer un regalo", "Denunciar a una casa", "Votar regidor"), label with colon ("Insumo: tela", "Moción: tasa de…" `[C]`), verb · place ("Reparar · sastrería", "Tomar brazos · sastrería"). → every card an infinitive that says the act: "Cambiar el precio de la ropa", "Comprar tela", "Reparar la sastrería", "Tomar brazos en la sastrería", "Entrar tela de contrabando", "Pedir la probanza de limpieza", "Tomar un censo sobre la sastrería".
- "elegir" / "✓ elegida" (lower case on cards) vs "Elegir" (button on a house's page) → one.
- Facts are fragments in lower case joined by " · " ("ahora pides 31,62 pesos · la ciudad admite de 12 a 120 · como mucho ±30% por vuelta" `[J]`) while risks are sentences. → "Ahora vendes a 31,62. Límites: de 12 a 120 pesos, y no más de un 30 % de cambio por vuelta."
- "Sube o baja lo que pides por ropa en la plaza." `[J]` → "Sube o baja tu precio de venta de la ropa."
- "Más brazos en tu sastrería: más que hacer, más jornales." `[J]` ("más que hacer" reads as "more chores") → "Más brazos hacen más piezas y cobran más jornales."
- "Reparar · sastrería / unos 247 pesos, 1 vuelta" → "Cuesta unos 247 pesos y tarda 1 vuelta si hay materiales."
- "Censo sobre tu sastrería / El Convento de San Francisco te presta sobre el edificio. No hay plazo: pagas réditos cada vuelta. / Pedir [250] pesos / hasta 250 pesos · 7,14% al año (4,5 pesos por vuelta)" → "El Convento de San Francisco te presta con la sastrería en prenda. No vence: pagas réditos cada vuelta hasta que lo redimas. / Tomar [250] pesos / Máximo 250. Réditos: 4,5 pesos por vuelta (7,14 % al año)."
- "Probanza de limpieza / Un notario prueba la limpieza de sangre de tu casa: cuesta 60 pesos y se lee en 2 vueltas. / Pagar a los testigos [0] pesos / con 120 pesos o más a los testigos, sale limpia": the same two sentences stand in the paragraph just above the card; "se lee" is obscure; the bribe carries no risk line though the paragraph says "puede descubrirse". → "Un escribano levanta la probanza de limpieza de sangre: cuesta 60 pesos y se falla en 2 vueltas. / Sobornar a los testigos: [0] pesos / Con 120 pesos o más saldrá limpia. ⚠ El soborno puede descubrirse."
- "Proponer un gremio de ropa / Los que hacen ropa no venden por debajo de este precio." → "Proponer un gremio de sastres" (or "de la ropa") / "Quien entre no venderá ropa por debajo de este precio."
- "Pedir al Gobernador / Pides al Gobernador que ponga la alcabala, el impuesto sobre lo que se vende, en esta cifra. / Alcabala al [3] % / la alcabala va hoy al 3,5 %" → "Petición al Gobernador: la alcabala / Le pides que fije la alcabala (el impuesto sobre cada venta) en: [3] % / Ahora está al 3,5 %."
- "Votar regidor / Un voto en la elección del Cabildo. / por [Cacao del Orinoco]" → "Votar a un regidor / Das tu voto en la elección de la vuelta 17 a: […]".
- "Denunciar a una casa / La acusas de contrabando ante el Gobernador. / a [list of 49] / ⚠ si es falso, pagas 60 pesos" → "… / ⚠ Si la pesquisa no halla nada, pagas 60 pesos."
- "Hacer un regalo / Un regalo en privado compra favor. / como mucho 577 pesos · nadie más lo sabe" `[J]`, and its tooltip on a house's page repeats itself: "Compra favor; nadie más lo sabe. · como mucho 577 pesos · nadie más lo sabe" `[V]`.
- Plaza facts on thin cards: "en la plaza a 7,15 (lo usual 14,00) · vendieron esta vuelta: Bodega Castillo · a la gente le faltó 11,1" → "En la plaza, a 7,15 (habitual: 14,00). Vendió esta vuelta: Bodega Castillo. A la gente le faltaron 11,1."
- `[C]` "tu {good} se vende la última; si te pillan, multa de {n} veces" → "…; si te descubren, la multa es {n} veces lo vendido".
- `[C]` "Eres Fiel Ejecutor la próxima vuelta: registras a una casa que vende con tasa." → "Como Fiel Ejecutor, la vuelta que viene registras una casa que vende género con tasa."
- `[C]` "Aceptas lo que está sobre la mesa." (JOIN) says nothing → "Entras en el gremio y aceptas su precio mínimo."
- `[C]` "Si sale, se oye antes que cualquier casa." → "Si se aprueba, el Gobernador la atiende antes que la de cualquier casa."

### CASA · Órdenes dadas `[V]`
- Heads "vuelta / orden / (empty) / qué fue de ella / la caja" → "vuelta / orden / resultado / qué pasó / caja".
- "Insumo: tela · 40 de tela en almacén" (the good three times with the result) → "Comprar tela · tener 40".
- "Precio de la ropa · 13 %", "· 3 %", "· -10 %" → "+13 %", "+3 %", "−10 %".
- "Tomar brazos · sastrería · 10 brazos" → "Tomar 10 brazos en la sastrería".
- "2175 → 2235 +60": add "pesos" once in the head.

### CASA · Dinero `[V]`
- "LO QUE DEBES / Tu casa no debe nada." and "LO QUE TE DEBEN / Nadie te debe." → second: "Nadie te debe nada."
- "Un préstamo se pide o se ofrece a una casa, en su página de Persona · Relaciones." → "Los préstamos entre casas se piden y se ofrecen en la página de cada casa (PERSONA · Relaciones)."
- `[C]` "Ni censos que tomar ni deudas que pagar esta vuelta.": good.
- `[C]` table heads "a quién / pesos / interés / vence"; cell "réditos cada vuelta" under "interés"; a loan's cell is a bare "5 %" (it is per turn: see item 2); "vencida hace 3" (no unit) → heads "a quién / debes / réditos por vuelta / vence"; "vencida hace 3 vueltas".

### CASA · En la sombra `[V]`
- "ÓRDENES · elige hasta 3 por vuelta" is the heading of every list of cards, also where the list is one card → "ÓRDENES POSIBLES AQUÍ" and leave the count to the bar.
- `[C]` empty state "Nada se ofrece en la sombra esta vuelta.": good.

### PERSONA · La familia `[V]`
- "Cabeza: un mayordomo guarda la casa hasta que el heredero tenga edad" (a sentence as a value; and the bar of the house says nothing of it) → "Cabeza de la casa: un mayordomo, hasta que el heredero cumpla 18 años".
- "Genio: especulador audaz" → "Tipo de casa: especuladora audaz" (it describes the house while a steward holds it).
- "Mujer: doña Magdalena, 54" → "Esposa: doña Magdalena, 54 años" (other pages write "53 años"). If the steward is there because the head has died, she is "Viuda".
- "Herencias: 1 desde que empezó la crónica" → "Sucesiones: 1".
- "Año: 3 de esta crónica · un año son 4 vueltas" → "Año de 1589 · cuatro vueltas hacen un año".
- "Fama en la ciudad: se murmura de ella" → "Fama: se murmura de su sangre".
- "Tu linaje, que solo tu casa sabe: cristiano viejo" → "Linaje verdadero (solo lo sabe tu casa): cristiano viejo".
- "Probanza: ninguna" → "Probanza de limpieza: no hecha".
- "LOS HIJOS": the second column has no head; "estado: menor" → head "", "hijo/hija", "edad", "estado: menor de edad".
- "Un hijo casa desde los 18 años, una hija desde los 15. Las bodas se piden por carta." → "Un hijo puede casar desde los 18 años y una hija desde los 15. Las bodas se piden por carta, en la página de la otra casa."

### PERSONA · Relaciones `[V]`
- Filter line: "50 casas · cartas, regalos y tratos se hacen aquí, en la página de cada casa" → "50 casas. Elige una para escribirle, regalarle o tratar con ella."
- List: nearly every row carries a red "▼ 1" whose meaning is only in a tooltip ("cómo te mira: recelosa"). A red badge on nearly every row is noise → show the word ("recelosa") only on the open page, or badge only the exceptions.
- Badges "te escribió", "le debes", "rival": good.
- "El Gobernador / el palacio / gobierna la ciudad por el Rey / ver su salón": fine but see sala/salón/palacio in the glossary.
- "Su favor hacia tu casa: 0 lo dan los regalos, y se va olvidando; cuenta en el libro de Mando" → "Favor del Gobernador: 0. Lo ganan los regalos y se pierde con el tiempo. Cuenta en el libro de Mando."
- "1º en caudal · Sebastián, 54 años · gran hacendado" → fine once "gran hacendado" has its label.
- "Carácter: envidioso, astuto sufre la fortuna ajena; quiere saber lo que otros callan": the gloss runs on from the value with no punctuation → "envidioso (sufre la fortuna ajena) y astuto (quiere saber lo que otros callan)".
- "Quiere: ser la casa más rica de su trato" ("trato" for trade is obscure) → "ser la casa más rica de su oficio".
- "Su nombre: vizcaína · sangre limpia" → "Nación y fama: vizcaína · sangre limpia".
- "Hace: polvo de oro" / "Vendió esta vuelta: 2 de polvo de oro" → "oro en polvo".
- The explanation of «Cómo te mira»: "es la cuenta por la que vota en el Cabildo. La suben regalos, ventas entre las dos, ofertas suyas aceptadas, tus votos y el parentesco; la hunden una deuda sin pagar, una reclamación ante el Gobernador y un precio de gremio roto. Las palabras de una carta no la mueven." Good content, slightly stiff → "decide su voto en el Cabildo. La mejoran los regalos, las ventas entre las dos casas, las ofertas suyas que aceptes, tus votos por ella y el parentesco; la empeoran una deuda impagada, una reclamación ante el Gobernador y romper el precio del gremio. Las palabras de una carta no la cambian."
- "Nada escrito todavía entre tu casa y esta. Una carta, un regalo o un trato lo empiezan." → "Todavía no hay nada entre tu casa y esta. Empieza con una carta, un regalo o un trato."
- "✉ responde a tu oferta (pedir prestados 300 pesos al 5% por vuelta, a 8 vueltas): ACEPTA" (capitals for yes, lower case for no in the code) → "Aceptó tu petición de 300 pesos."
- "✓ la vuelta pasada · A Minas del Chocó: pides un préstamo…" (present tense for the past) → "La vuelta pasada le pediste un préstamo de 300 pesos."
- Record table "tú / ella" with rows "ofertas hechas", "cartas escritas", "ofertas de la otra aceptadas", "préstamos dados": "de la otra" under a column "tú" needs thought → rows "ofertas hechas", "cartas escritas", "ofertas aceptadas a la otra casa", "préstamos concedidos".
- "vuelta 16 · tu casa ofreció pedir prestados 300 pesos al 5% por vuelta, a 8 vueltas" ("offered to ask") → "vuelta 16 · tu casa le pidió 300 pesos prestados".
- "vuelta 16 · Minas del Chocó prestó 300 al 5%" → "…prestó 300 pesos a tu casa".
- "QUÉ PUEDES HACER · 0/3 órdenes · 0/2 cartas": fine.
- Acts: "Unas palabras", "Un regalo" (nouns) then "Pedirle un préstamo", "Ofrecerle un préstamo", "Pedir a su hija para tu hijo", "Averiguar sus libros", "Denunciarla" (infinitives) → all infinitives: "Escribirle", "Hacerle un regalo", …, "Pedir la mano de su hija para tu hijo", "Ofrecer la mano de tu hija a su hijo", "Averiguar sus cuentas".
- Buttons: "Escribir", "Elegir", "Proponer", "Mandar", "quitar" (lower case) → the verb of the act, capitalised: "Escribir", "Añadir", "Proponer", "Averiguar", "Quitar".
- Placeholders "lo que le dices", "pesos", "precio mínimo": fine. The amount fields for loans have no label before them ("[200] pesos") while the gift has ("Regalar [30] pesos").
- "Minas del Chocó no hace ropa: un gremio se ofrece a quien hace lo mismo." Good: cause and rule. "Tu casa no tiene hijo soltero en edad de casar.": good.
- "Ya van 2 cartas esta vuelta. Quita una (✕) para escribir otra.": good.
- "Deja el puntero sobre un acto para saber qué hace. Una orden cuenta entre las 3 de la vuelta; una carta, entre las 2." → drop the first sentence (see 15); "Cada orden gasta una de tus 3 órdenes de la vuelta; cada carta, una de tus 2."
- A typed semicolon is silently turned into a comma in the letter: I wrote "oro; yo, paño" and the screen shows "«Vuestra merced tiene oro, yo, paño. Hablemos.»".

### PERSONA · Los libros `[V]`
- "MANDO 0 16º de 50" and "HONRA 0 46º de 50": zero points and two different ranks, unexplained.
- "SOMBRA 10 —": a dash where the rank would be, then "secreto hasta el final del acto" → "SOMBRA 10 puntos · el puesto se sabrá al final del acto".
- "primera: Minas del Chocó (24.650)" → "va primera Minas del Chocó, con 24.650".
- The four help lines are lists, not definitions: "oficios del Cabildo, mociones, favor del Gobernador"; "matrimonios, gremio guardado, regalos, deudas pagadas"; "contrabando, espías, denuncias, regalos al Gobernador" → "Sube con: …" in front of each; "gremio guardado" → "respetar el precio del gremio"; "espías" → "averiguaciones".
- "lo que vale la casa: la caja entera y las existencias a mitad de precio" → "lo que vale tu casa: la caja y, a mitad de precio, lo que hay en almacén".

### GREMIO `[V]`
- "TUS GREMIOS / Tu casa no está en ningún gremio. Un gremio se propone aquí, o por carta a quien hace lo mismo que tú.": good.
- "No hay ningún gremio en la ciudad.": good.
- Sub-tab "Mi gremio" (first person) beside headings "TUS GREMIOS" (second) → "Tus gremios".

### CABILDO · El Cabildo `[V]`
- "Asientos" → "Regidores y alcaldes"; "Se presentan" → "Candidatos"; "Último voto: Rancho del Norte 11, …" → "Última elección (votos)"; "Mociones abiertas: 0" → "ninguna"; "Tasas: pescado a 2,8 (hasta la vuelta 19)" → "pescado fresco a 2,75 pesos, hasta la vuelta 19".
- Candidates are listed in two orders on one page (alphabetical in the box, another in the select).
- "TU CASA EN EL CABILDO": good.
- "ver la sala" → "entrar en el Cabildo".

### CABILDO · El Gobernador `[V]`
- "Situado recibido: 600 pesos": *situado* is never explained → "Situado (lo que envía el Rey para la plaza): 600 pesos".
- "Le quedan: 9 vueltas de gobierno" → "Fin de su gobierno: en 9 vueltas".
- "Peticiones abiertas: 0" → "ninguna".
- "Un regalo al Gobernador se hace en su página de Relaciones." → "Los regalos al Gobernador se hacen en su página (PERSONA · Relaciones)." Elsewhere the same pointer is written "Cabildo · El Gobernador" and "Persona · Relaciones" in sentence case; the tabs are in capitals.

### CABILDO · Crónica `[V]`
- A flat list with no turn, no order and no mark on what concerns the player: "Minas del Chocó acepta la oferta de Casa Aguirre." sits between a birth and a refused marriage. → head it "CRÓNICA DE LA VUELTA 15", put the lines that name the player's house first, group births and deaths at the end.
- "Nace Clara Cabrera en la casa Aserradero del Río." → "…en la casa de Aserradero del Río." (or "en Aserradero del Río").
- "Cantera de Tierrabomba niega el matrimonio que proponía Molino Cacao Pérez." → "…rechaza la boda que proponía…".
- `[C]` "EN LA PLAZA SE DIJO" + "En la plaza, {name}: «…»": "En la plaza" twice.
- `[C]` chronicle templates read well ("Arde la Aduana; se queman fardos y registros."). "La guarnición cobra sólo…" has the old accent on *sólo*; the rest of the game writes "solo". "Tesorería vacía — sin gasto este turno." and "Situado: recibidos {n} PoE" (`c1600/sim`) carry "turno" and "PoE" if they ever reach the screen.

### La plaza `[V]`
- Heads: "género / precio / lo usual / últimas vueltas / vendido / la gente pidió / le faltó / quién vende / gremio y tasa / tú" → "género / precio / habitual / últimas 12 vueltas / vendido / la gente quiso / le faltó / quién vendió / gremio y tasa / tu casa". The head says "quién vende", the detail "QUIÉN VENDIÓ".
- "▼12 %" in red for a good the player buys cheap, "▲214 %" in green for a price that hurts the town: the colour means "price up/down", not good/bad; a first-timer reads it as good/bad.
- "pides 31,62 ✓", "compras hasta 9,00 ✓", `[C]` "✗ sobre la plaza", "✗ bajo la plaza" → "vendes a 31,62 ✓", "tope 9,00 ✓", "✗ por encima de la plaza", "✗ tu tope no alcanza".
- Filters "todos los géneros / los míos / lo que compra la gente / lo que faltó": good.
- "LAS CUENTAS DE ROPA" → "LAS CUENTAS DE LA ROPA"; "QUIÉN VENDIÓ ROPA ESTA VUELTA": fine.
- "La gente pidió: 22,2 y recibió 8" → "La gente quiso 22,2 y compró 8".
- "Quién compra no se sabe en la plaza." → "En la plaza no se sabe quién compra."
- "Ir a tu sastrería": good.
- Legend: "«Le faltó» se sabe de lo que compra la gente; de lo que solo gastan los talleres, el juego no lo apunta." ("el juego" breaks the fiction) → "«Le faltó» solo se conoce para lo que compra la gente; de lo que gastan los negocios no hay cuenta."
- Head line "alcabala 3,5 % · ninguna flota en puerto · tasas: pescado fresco a 2,75": lower case, while the fish row shows a price of 5,70 above its tasa of 2,75 with no word on why.
- Chart labels "hace 11 vueltas" / "ahora · 35,10" / "lo usual": fine.

### El parte `[V]`
- "LO QUE PASÓ EN TU CASA · vuelta 14" / "TUS ÓRDENES DE LA VUELTA 14 · QUÉ FUE DE CADA UNA": one head in capitals with the turn in lower case, the other all in capitals.
- "Sastrería · hizo 8 de 15 · vendió 8 y cobró 253 pesos · compró 13 de tela a 6,22" → "Sastrería: hizo 8 piezas de 15, vendió 8 por 253 pesos y compró 13 de tela a 6,22."
- "Seguir: órdenes de la vuelta 15" → "Dar las órdenes de la vuelta 15"; "Todas las órdenes dadas" → "Ver todas las órdenes".
- `[C]` "No diste ninguna orden: la casa siguió como estaba.": good.

### El sello `[V]`
- Sub-tab "El sello", heading "TU ESCRIBANO DICE", bar button still "Sellar la vuelta" while the sheet's own says "Enviar y pasar la vuelta".
- "o deja las órdenes como están durante [4] vueltas [Pasar vueltas]" → "o no cambies nada durante [4] vueltas [Pasar 4 vueltas]"; its tooltip "La casa sigue con sus órdenes. Se detiene si llega una carta o pasa algo." → "…Se detiene si te escriben o si ocurre algo en tu casa."
- Chips: "Para esta vuelta: Reparar · sastrería ✕ …": good.
- `[C]` "El escribano lee tus órdenes…" / "Sin órdenes ni cartas: la casa sigue como está." / "El escribano no responde." / "El despacho no responde (error 500): avisa y reinicia el juego": good, except the last, which speaks to a developer.

### Hints, end screen, letters `[C]` (not seen: the game is past turn 3 and not over)
- Hint: "Así se juega: elige hasta 3 órdenes para tu casa (empieza por «Sastrería», bajo CASA), y luego sella la vuelta. La ciudad sigue a la vista: arrastra para girarla, y pulsa una bandera para saber de quién es." Good; "Intro" for the key is Spain's keyboard (Latin American keyboards say "Enter").
- End: "Para otra partida: cierra el juego (Ctrl+C) y ábrelo de nuevo añadiendo --new" is a developer's instruction on the last screen of the game.
- End titles ("La primera casa de Cartagena", "Una casa entre tantas") and "Se cierra el primer acto: veinticuatro años desde las cenizas.": very good.
- Letters in `seat_town.py`: one voice, right register. Two slips: "Sé que su obraje gasta {good}" is sent whatever the player's business is; "sin pasar por el mercado" → "sin pasar por la plaza". `[J]` the letter in the state ends without its full stop: "…mira con buenos ojos a la suya".
- `seat_sheets.COUNTS`: "veces que mandó mirar los libros de la otra", "cosas que dijo y resultaron ciertas", "entradas en un gremio con la otra": heavy → "averiguaciones sobre la otra casa", "noticias ciertas", "gremios compartidos".

### In the JSON but not drawn by `dock.js` `[J]`
English text travels in the state and would show the moment someone prints it: `household` ("The house is kept by its steward…", "PROBANZA costs 60 pesos and is read in 2 turns"), `options` (the projection as an English table), `dealings` ("gifts: you 0, it 1"), `score` ("worth 2,357 PoE (cash + stock), rank 9 of 50 houses"), `last.result` ("sube ropa: 30.70 → 31.62 PoE"), `casa.archetype` ("Aggressive Speculator"), `casa.buildings[].condition` ("damaged"), `group_name` ("Tu taller").

---

## (e) Rules of style that would fix most of it

1. **One narrator, second person singular.** The screen speaks to the head of the house as *tú* and calls the house "tu casa". No *vosotros* forms, no third person about the player ("su sastrería", "contrata", "desembarca"), no first person on buttons. Two parties are "las dos casas". Other houses write with *vuestra merced*; only they do.
2. **Every engine message is rewritten for a person before it is shown.** Form: verdict + full stop + one sentence ("Hecho. …", "Rechazada. … [what to do]", "Sin reparo. …"). No ids (#18), no bracketed engine detail, no English, no bare goods ("40 tela").
3. **A refusal or warning has three parts: what, why, what to do.** "Aún no: la tela alcanza para 7 piezas y tus brazos pueden hacer 15. Compra más tela." If there is nothing to do, say when it will change.
4. **Numbers.** Decimal comma everywhere, including the strip, the ticker and the 3D overlays. Money: two decimals for a unit price, none for a sum of the caja; always the word "pesos" (never "p", "PoE" or nothing) at least once per line. Quantities: one decimal at most, and always "de" + the good or a unit. Thousands: full stop from five digits ("24.650"), none for four ("2309"), the same above and inside the dock. Per cent: number, space, sign ("3,5 %"). Sign: "+" and "−" (U+2212) always both shown on changes. Approximate: "unos 247", never "~". The same figure is never shown at two precisions on one screen.
5. **One word, one thing** (the table in (c)). Above all: *pedir* only for asking a person; *obra* only for building work; *libros* only for the four ledgers; *mando* only for the ledger; *vuelta* for time.
6. **Forms.** Sub-tabs and headings: nouns, sentence case in tabs, small capitals in headings, no full stop. Card titles and acts: an infinitive with its object ("Reparar la sastrería"). Buttons: one infinitive, capitalised. Facts under a card: whole sentences with a capital and a full stop, not fragments joined by " · ". Empty states: one sentence that says what would make the list fill ("Esta vuelta no hay licencia que pedir ni remate abierto.").
7. **Agreement follows the noun on screen.** A state is shown with its noun ("edificio dañado"), a pronoun points at a word the player can see ("la sastrería … la embargan"), counts agree ("1 orden posible", "1 atacada").
8. **Period colour comes from nouns, not from slang or archaism.** Keep *alcabala, censo, réditos, probanza, situado, regidor, fiel ejecutor, vuestra merced, género, añil*, and gloss each once where it first matters. Drop the modern or regional colloquial (*pillar, insumo, contratar, margen* in the sense of room) and the calques (*fuera de los libros, precio extranjero*). Never mention "el juego", a key combination or a command-line flag inside the fiction.

---

## (f) What I could not see

- **Cards that were not on offer in this game:** Fundar and remates (the "Fundar y remates" sub-tab is hidden when empty, so `?sub=fundar` shows the Sastrería), Abastos y obras (same), the muralla bid, motions and their sí/no switch, a tasa motion, breaking a guild, licence for a house, Inspeccionar, Sobornar al fiel, Redimir el censo, Reclamar, Perdonar, Reconstruir, Vender sobre la tasa, Entrar/Salir del gremio. I read their words in `seat_cards.py` only.
- **States that did not occur:** a works standing idle ("⚠ PARADA · …" and every line of `_idle`), a seizure, a contraband landing caught, a guild in being (both Gremio sheets were empty), a marriage, kin, a letter that waits for Aceptar/Rechazar, a debt overdue, a house with two works of one name or a bodega, the "sales" and "hands" lines of QUÉ LA FRENA, the fourth-order warning (my fourth click became the third because the + on Brazos was disabled at 40 of 40).
- **Screens not reachable:** the hints of turns 1 to 3, the end of the act, the game-over sheet, the inside of a works and the two halls ("verla por dentro", "ver la sala"), the busy texts while a turn runs ("La ciudad decide…").
- **Only one width.** All pictures are 1920x1080. The CSS hides the four books below 1800 px and reflows the sheet below 1500 and 1200; truncation there is unchecked. At 1920 the status text at the right end of the top strip is already cut.
- **The old desk** (`/play`, `static/seat.js`) and the spectator page were not reviewed, though the strip, the ticker, "VOCES DE LA CIUDAD" and "TRATOS DE LA SEMANA" on this screen come from the shared 3D page, not from `dock.js`.
- **Causes.** For the three results of one turn (item 8) I verified the words and the numbers on screen, not the rule behind them; `c16-bridge` or `c16-tracer` would settle whether they are three true figures badly labelled or a figure that is wrong. For the loan (item 2) and for "no hay margen" (item 7) I read the rule in the code.
- **Chronicle and letters at large.** I saw twelve chronicle lines and two letters on screen; the rest of what I say about them is from the templates.

## Next
Next: Bruno - the three results of one turn in item 8 (caja +74, "dejó esta vuelta" +112, entró 253 / salió 63): three true figures badly labelled, or one wrong.

## State I left
The spare game moved one turn. Pictures and text dumps are in the caller's git-ignored scratch folder; nothing else written.
