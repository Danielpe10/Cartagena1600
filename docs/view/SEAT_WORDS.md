# The seat's words: glossary and style rule

**Status:** written 2026-12-24 (ruling V27), from the first words review (`docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words.md`) · **Owner:** Daniel · **Kept by:** `c16-ux` (Elena), who reviews a screen against this page · **Part of:** `docs/view/SEAT_STORY_PLAN.md`

This page is the standard for every word a person reads on the seat's screen (`/play3d`: the dock, the cards, the sheets, the scribe, the letters). A new line of text follows it; a line that does not is a finding. The page says what the standard is, not what is built: what the first pass changed and what it left is at the end.

The words on screen are Spanish. The period words the engine may write as record, and the words no speaker may use, are in `c1600/sim/glossary.py` and are not repeated here.

## The eight rules

1. **One narrator, who says *tú*.** The screen speaks to the head of the house and calls the house "tu casa". No *vosotros* forms ("dejáis", "os hace", "entre vosotros"): two parties are "las dos casas". No third person about the player ("su sastrería", "contrata brazos"). No first person on a button ("me presento"). Other houses write with *vuestra merced*, and only they do.
2. **A line the engine wrote for the model is rewritten for a person before it is shown.** Form: a verdict, a full stop, one sentence. "Hecho. La ropa pasa de 30,70 a 31,62 pesos." "Rechazada. El convento no presta sobre un edificio en obra." No identifier (`#18`), no bracketed engine detail, no English, no good without its article or "de" ("40 de tela", never "40 tela").
3. **A refusal or a warning has three parts: what, why, what to do.** "Aún no: la tela alcanza para 7 piezas y tus brazos pueden hacer 15. Compra más tela antes de tomar brazos." Where nothing can be done, it says when that changes. One order shows one reason: the one the gate will use.
4. **Numbers.**
   - Decimal comma everywhere, the strip above the dock and the 3D page included.
   - Money: two decimals for the price of one piece, none for a sum in the caja. The word "pesos" at least once in a line; never "p", "PoE" or nothing.
   - Quantities: one decimal at most, always with "de" and the good, or with a unit. Never a bare number.
   - Thousands: a full stop from five digits ("24.650"), none at four ("2309").
   - Per cent: number, space, sign ("3,5 %"). A change always carries its sign, "+" or "−" (the minus sign, not a hyphen).
   - About: "unos 247", never "~".
   - One figure is never shown at two precisions on one screen.
   - The price of borrowed money is never a bare rate: the réditos in pesos for each vuelta, and what is given back in all.
5. **One word, one thing:** the glossary below. Above all *pedir* is only asking a person for something; *obra* is only building work; *libros* are only the four ledgers; *mando* is only the ledger; *vuelta* is the only word for a turn.
6. **Forms.**
   - Tabs and sub-tabs: nouns. Headings: capitals, no full stop, no lower-case tail after a "·".
   - A card's title and an act on a house's page: an infinitive with its object ("Reparar la sastrería", "Hacerle un regalo").
   - A button: one infinitive with a capital ("Elegir", "Quitar").
   - The facts under a card: whole sentences with a capital and a full stop, not fragments joined by "·".
   - An empty list: one sentence that says what would fill it.
7. **Agreement follows the noun on screen.** A state is shown with its noun ("edificio dañado", never "Sastrería · dañado"). A pronoun points at a word the person can see. Counts agree ("1 orden posible").
8. **Period colour comes from nouns, not from slang.** Keep *alcabala, censo, réditos, probanza, situado, regidor, fiel ejecutor, vuestra merced, género, añil*, and say what each is once, where it first matters. No modern or regional colloquial word (*pillar, insumo, contratar*; *margen* for room), no calque of English (*fuera de los libros, precio extranjero*). The screen never names "el juego", a key combination only a developer knows, or a command-line flag.

## The glossary

| Thing | The one name | Not |
|---|---|---|
| What a house runs: sastrería, molino, hacienda, mina | **negocio** ("tus negocios"); its own name whenever it is known ("la sastrería") | obra, taller (a kind only), obraje |
| The walls of a negocio | **edificio**, with its state: *en buen estado*, *dañado*, *en ruinas* | sano, arrasada |
| Building work in progress: a repair, a rebuilding, a founding | **obra** ("edificio en obra", "la obra espera cal") | any other use of obra |
| The Cabildo's contracts | **obras públicas**; the wall is built in **lienzos** | obras, tramo |
| Workers | **brazos**; one takes them and dismisses them: **tomar**, **despedir** | oficiales, contratar |
| Wages | **jornales** | |
| The price of borrowed money | **réditos**, in pesos for each vuelta | interés, a bare "al 5 %" |
| A turn | **vuelta**; "cuatro vueltas hacen un año" | turno, semana, T15, hoy (in a label) |
| The market | **la plaza** | el mercado, la ciudad (as a buyer) |
| The townspeople as buyers | **la gente**; what they wanted and did not get: "la gente quiso 22, compró 8" | la gente pidió |
| A good in general | **género** | |
| One unit of a made good | **pieza** | a bare number |
| What a negocio works with | the good's own name ("tela"); as a kind, **materia prima** | insumo |
| What an obra is built with | **materiales** | |
| The house's stock | **en almacén** | en casa, existencias |
| The house's money | **la caja**, in **pesos** | oro, p, PoE |
| The player's selling price | **tu precio**; "vendes a 31,62" | lo que pides, pides |
| The market's price | "**en la plaza, a 35,10**" | la plaza pide, la plaza corre a, va a |
| The price a good usually has | **precio habitual** | lo usual |
| The Cabildo's legal ceiling | **tasa** (said once: "el precio máximo que fija el Cabildo") | techo, precio máximo as a second name |
| The player's own limit on what the house pays | **tope** ("tope 9,00 pesos") | pagando hasta, paga como mucho |
| A guild's floor | **precio mínimo del gremio** | postura, suelo |
| A bid | **puja**; its limit: **tope de la puja** | postura, techo |
| The standing purchase of a negocio | **compra de tela** ("tener 40 en almacén, tope 9,00") | insumo: tela, orden de compra, mandado |
| What costs one of the three a vuelta | **orden** | mando, acto, decisión |
| A negocio's price, brazos and purchase, which hold until changed | **órdenes fijas** | mandos |
| The four ledgers of the score | **los cuatro libros**: Caudal, Mando, Honra, Sombra | |
| A house's accounts | **las cuentas** ("averiguar sus cuentas", "lo que prevén tus cuentas") | los libros |
| The screen of one house or one negocio | **página** | hoja, ficha |
| The report of a vuelta | **el parte** | |
| To end a vuelta | **sellar la vuelta** | enviar, pasar (alone) |
| To be caught smuggling | **descubrir** on a card; **sorprender** in the chronicle | pillar, coger |
| To take goods | **decomisar** contraband; **embargar** for a debt | embargar for both |
| The head of a house | **cabeza de la casa** | |
| How a house regards the player | **cómo te mira** (houses); **favor** (the Governor) | |
| What the city says of a house's blood | **fama** | su nombre |
| Where the Governor sits | **el palacio** | sala, salón |
| To make a good | **hacer** | fabricar |
| To look into a house | **averiguar**; an **averiguación** | espías, mirar los libros |
| To need (an obra and its materials) | **necesitar** | pedir |
| To use up (a piece and its tela) | **gastar** | pedir |

## Open for Daniel

1. **negocio or obra** for what a house runs. The review found "sus obras" reads as deeds or building works; this page takes *negocio*.
2. **The goods' names.** "Índigo cake" is English and "madera serrada" differs from the card's "madera aserrada": both corrected in the first pass. The wider proposal (añil for índigo, "cacao en grano", "oro en polvo") changes `play_server.GOOD_NAMES`, which the old game page and the ontology's `label_es` also read: not taken.
3. **The engine's lines.** The orders layer writes each result and refusal as one Spanish sentence in the third person, for the model. The seat rewrites the commonest for a person (rule 2); a form it does not know is shown with its third person turned and nothing else. The lasting answer is for core to hand the seat a result's facts as data: a core change, not made.
4. **Cloth in varas**, as the review suggests: not taken; a unit is a matter for core.

## What the first pass did and left (2026-12-24)

Done on the dock, the cards and the sheets: see `docs/view/SEAT_STORY_PLAN.md`, the block of the same date. Left, and Elena's first re-check: the strip above the dock, the ticker and the voices (they belong to the shared 3D page), the cards and states the review could not see on screen, and widths below 1920.
