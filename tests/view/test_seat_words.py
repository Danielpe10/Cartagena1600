"""The words of the seat's screen, second pass (docs/view/SEAT_WORDS.md; review
docs/archive/reviews/2026-12/2026-12-24_c16-ux_seat-words-r2.md): the engine's own result and refusal lines, as
c1600/orders/agent_actions.py and c1600/systems write them, through seat_cards.person() and its helpers.  A line
here is held whole: a change to the engine's wording that the scribe no longer knows shows as a failure."""
import re

import pytest

from c1600.server import seat_cards, seat_sheets

ME = "Casa Aguirre"
CTX = {"works": {"sastrería": {"kind": "repair", "left": 1}}}      # the house's open works, as seat_play.works_open gives them

# the lines that began "ya", "no", "se" or with an English verb code (review r2, 3.1)
YA_NO = [
    ('ya desembarcó esta vuelta',
     'Ya desembarcaste esta vuelta: una carga por vuelta. Vuelve a ordenarlo la que viene.'),
    ('ya hizo un regalo esta vuelta',
     'Ya hiciste un regalo esta vuelta; el próximo, la vuelta que viene.'),
    ('ya votó por Saladero El Ancla',
     'Ya votaste por Saladero El Ancla en esta elección.'),
    ('ya tiene una probanza en curso',
     'Ya tienes una probanza en curso: espera a que acabe.'),
    ('no tiene asiento en el Cabildo',
     'No tienes asiento en el Cabildo: preséntate a regidor para proponer.'),
    ('no debe nada a Minas del Chocó',
     'No le debes nada a Minas del Chocó.'),
    ('ya tiene a su cargo el lienzo 1',
     'Ya tienes a tu cargo el lienzo 1.'),
    ('ya se presenta a la elección: su candidatura sigue hasta que la retire',
     'Ya te presentas a la elección: tu candidatura sigue hasta que la retires.'),
    ('retira sus órdenes y deja correr el negocio',
     'Retiras tus órdenes y dejas correr el negocio.'),
    ('ya tiene una petición abierta (TAX 3): espere respuesta',
     'Ya tienes una petición abierta ante el Gobernador: espera su respuesta.'),
    ('ya hay gremio de ropa: use JOIN clothing',
     'Ya hay un gremio de la ropa: entra en él.'),
    ('nadie ha propuesto gremio de ropa: use GREMIO clothing <postura>',
     'Nadie ha propuesto un gremio de la ropa: proponlo tú, con su precio mínimo.'),
    ('su sastrería no está dañada (en ruinas se reconstruye: REBUILD)',
     'Tu sastrería no está dañada (un edificio en ruinas se reconstruye: «Reconstruir»).'),
    ('el Gobernador no da licencia a quien no tiene en su gracia: su favor es 3 y pide 10 (regalos: GIFT)',
     'El Gobernador no da licencia a quien no tiene en su gracia: tu favor es 3 y hacen falta 10. Se gana con regalos.'),
    ('mandaría hacer probanza de limpieza (60 pesos)',
     'Mandas hacer una probanza de limpieza: 60 pesos.'),
    ('manda hacer probanza de limpieza (60 pesos, y 120 a los testigos)',
     'Mandas hacer una probanza de limpieza: 60 pesos, y das 120 pesos a los testigos.'),
    ('propondría al Cabildo: tasa de fresh fish a 2.75 la pieza',
     'Propones al Cabildo una tasa del pescado fresco: 2,75 pesos la pieza.'),
    ('propone al Cabildo (#3): tasa de fresh fish a 2.75 la pieza',
     'Propones al Cabildo una tasa del pescado fresco: 2,75 pesos la pieza.'),
    ('ofrecería 40 pesos a Minas del Chocó por el acta #3 (multa de 60)',
     'Ofreces 40 pesos a Minas del Chocó para que rompa el acta 3 (la multa es de 60 pesos).'),
    ('ofrece 40 pesos a Minas del Chocó para que rompa el acta #3 (#12)',
     'Ofreces 40 pesos a Minas del Chocó para que rompa el acta 3.'),
    ('no tiene 60 pesos para la probanza',
     'No tienes 60 pesos para la probanza.'),
    ('no tiene talleres ni tierras que mandar',
     'No tienes negocios ni tierras que mandar.'),
    ('ningún taller suyo usa tela',
     'Ningún negocio tuyo usa tela.'),
    ('la casa no tiene molino; tiene sastrería',
     'Tu casa no tiene molino; tiene sastrería.'),
    ('no vende ropa',
     'No vendes ropa.'),
    ('ya envió 2 mensajes esta vuelta',
     'Ya enviaste 2 cartas esta vuelta.'),
    ('ya pujó 200: una segunda puja sólo más alta',
     'Ya pujaste 200 pesos: una segunda puja tiene que ser más alta.'),
    ('puja temeraria: por menos de 100 pesos no hay obra',
     'Puja temeraria: por menos de 100 pesos no hay obra.'),
    ('para pujar 300 hace falta caja de 150 y tiene 90',
     'Para pujar 300 pesos hacen falta 150 pesos en caja y tienes 90 pesos.'),
    ('ya tiene un aljibe: uno por casa; agrándelo vendiendo el agua cara',
     'Ya tienes un aljibe: uno por casa; agrándalo vendiendo el agua cara.'),
    ('ya pide una licencia al Gobernador: espere su respuesta',
     'Ya pides una licencia al Gobernador: espera su respuesta.'),
    ('ya levanta un negocio nuevo: uno a la vez',
     'Ya levantas un negocio nuevo: uno a la vez.'),
    ('no se presenta a la elección',
     'No te presentas a la elección.'),
    ('no se denuncia al Gobernador ante sí mismo',
     'No se denuncia al Gobernador ante sí mismo.'),
    ('Minas del Chocó no se presenta a la elección',
     'Minas del Chocó no se presenta a la elección.'),
    ('sastrería en ruinas: nadie puede trabajar ahí hasta levantarlo (REBUILD)',
     'La sastrería está en ruinas: nadie puede trabajar ahí hasta reconstruirla.'),
    ('el fiel ejecutor no le ha levantado acta',
     'El fiel ejecutor no te ha levantado acta.'),
    ('vota sí a la moción #1 (tasa de fresh fish a 2.75 la pieza)',
     'Votas a favor de la moción (una tasa del pescado fresco: 2,75 pesos la pieza).'),
    ('funda una sastrería de piedra: licencia de 120 pesos a la Real Caja, y la obra unos 300 a precios de hoy en 3 vueltas',
     'Fundas una sastrería de piedra coralina: la licencia cuesta 120 pesos, que van a la Real Caja, y la obra unos 300 pesos en 3 vueltas.'),
    ('pide al Gobernador licencia para fundar una sastrería (120 pesos si la da); si no responde en 4 vueltas, decide la regla (favor 10; el suyo 3)',
     'Pides al Gobernador licencia para fundar una sastrería (120 pesos si la da). Si no responde en 4 vueltas, se decide por tu favor: hacen falta 10 y tienes 3.'),
    ('inspeccionará las ventas de Carnicería El Cuchillo en la vuelta 9',
     'Inspeccionarás las ventas de Carnicería El Cuchillo en la vuelta 9.'),
]

# works and censos (3.2, 3.7): no "manda levantar", "tu" before a building, when a work ends
WORKS = [
    ('manda levantar su algodonal en ruinas en piedra: unos 300 pesos a precios de hoy, 4 vueltas (75 la primera); pero de piedra otras obras abiertas piden 406 y en la ciudad hay 8: se reparte entre todas y la obra tardará más',
     'Empieza la reconstrucción de tu algodonal, en piedra coralina: unos 300 pesos y, si hay materiales, 4 vueltas (75 pesos la primera). Falta piedra coralina en la ciudad (otras obras necesitan 406 y hay 8): puede tardar más.'),
    ('repara su sastrería dañada en madera: unos 220 pesos a precios de hoy, 1 vuelta (220 la primera); pero de piedra otras obras abiertas piden 489 y en la ciudad hay 0: se reparte entre todas y la obra tardará más',
     'Empieza la reparación de tu sastrería, en madera: unos 220 pesos y, si hay materiales, 1 vuelta: 220 pesos. Falta piedra coralina en la ciudad (otras obras necesitan 489 y no hay ninguna): puede tardar más.'),
    ('repara su trapiche dañado en madera: unos 76 pesos a precios de hoy, 1 vuelta (76 la primera)',
     'Empieza la reparación de tu trapiche, en madera: unos 76 pesos y, si hay materiales, 1 vuelta: 76 pesos.'),
    # the same three as the orders layer writes them since 2026-12-27 (the turns are the work's own, with its materials
    # in hand); the lines above are what a run recorded before that carries
    ('manda levantar su algodonal en ruinas en piedra: unos 300 pesos a precios de hoy, 4 vueltas de obra con los materiales en mano (75 la primera); pero de piedra otras obras abiertas piden 406 y en la ciudad hay 8: se reparte entre todas y la obra tardará más',
     'Empieza la reconstrucción de tu algodonal, en piedra coralina: unos 300 pesos y, si hay materiales, 4 vueltas (75 pesos la primera). Falta piedra coralina en la ciudad (otras obras necesitan 406 y hay 8): puede tardar más.'),
    ('repara su sastrería dañada en madera: unos 220 pesos a precios de hoy, 1 vuelta de obra con los materiales en mano (220 la primera); pero de piedra otras obras abiertas piden 489 y en la ciudad hay 0: se reparte entre todas y la obra tardará más',
     'Empieza la reparación de tu sastrería, en madera: unos 220 pesos y, si hay materiales, 1 vuelta: 220 pesos. Falta piedra coralina en la ciudad (otras obras necesitan 489 y no hay ninguna): puede tardar más.'),
    ('repara su trapiche dañado en madera: unos 76 pesos a precios de hoy, 1 vuelta de obra con los materiales en mano (76 la primera)',
     'Empieza la reparación de tu trapiche, en madera: unos 76 pesos y, si hay materiales, 1 vuelta: 76 pesos.'),
    ('su cañaveral no está dañado (en ruinas se reconstruye: REBUILD)',
     'Tu cañaveral no está dañado (un edificio en ruinas se reconstruye: «Reconstruir»).'),
    ('ya hay obra en su pesquería',
     'Ya hay obra en tu pesquería.'),
    ('la última obra de su chacinería se abandonó: no se empieza otra hasta la vuelta 12',
     'La última obra de tu chacinería se abandonó: no se empieza otra hasta la vuelta 12.'),
    ('su confitería ya está en pie en piedra',
     'Tu confitería ya está en pie en piedra coralina.'),
    ('su sastrería: con la obra abierta no se da en prenda',
     'El convento no presta sobre un edificio en obra. Pide el censo cuando acabe la reparación.'),
    ('toma 200 pesos a censo sobre su sastrería: 3.6 de réditos por vuelta (7.14% al año), sin plazo',
     'Tomas 200 pesos a censo sobre tu sastrería: pagas 3,6 pesos de réditos por vuelta (7,14 % al año) hasta que lo redimas.'),
    ('redime el censo de su sastrería: paga 200 pesos y la libra',
     'Redimes el censo sobre tu sastrería: pagas 200 pesos y el edificio queda libre.'),
    ('debe 12 pesos de réditos al convento: no da otro censo a quien no paga',
     'Debes 12 pesos de réditos al convento: no da otro censo a quien no paga.'),
    ('su sastrería vale 300 para el convento: da hasta 150 sobre él',
     'Tu sastrería vale 300 pesos para el convento: presta hasta 150 pesos sobre ella.'),
]

# offers, answers and debts (3.3): réditos in pesos a turn, no ids, the seat's house never in the third person
OFFERS = [
    ('ofrece a Minas del Chocó (#18): BORROW 300 pesos al 5% por vuelta, a 8 vueltas',
     'Minas del Chocó recibe tu carta: le pides 300 pesos prestados, con 15 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 420 pesos en total).'),
    ('ofrecería a Minas del Chocó: BORROW 300 pesos al 5% por vuelta, a 8 vueltas',
     'Minas del Chocó recibe tu carta: le pides 300 pesos prestados, con 15 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 420 pesos en total).'),
    ('ofrece a Compañía de Algodón (#19): GREMIO clothing postura 30',
     'Compañía de Algodón recibe tu carta: le ofreces un gremio de la ropa con precio mínimo de 30,00 pesos.'),
    ('ofrece a Rancho del Norte (#20): MARRY hijo de Casa Aguirre con hija de la otra casa, dote 300',
     'Rancho del Norte recibe tu carta: le pides la mano de su hija para tu hijo, con dote de 300 pesos.'),
    ('ofrece a Rancho del Norte (#20): MARRY hijo de Rancho del Norte con hija de la otra casa, dote 300',
     'Rancho del Norte recibe tu carta: le ofreces la mano de tu hija para su hijo, con dote de 300 pesos.'),
    ('ofrece a Rancho del Norte (#21): LOAN 200 pesos al 5% por vuelta, a 8 vueltas; con 1 afirmación(es)',
     'Rancho del Norte recibe tu carta: le ofreces 200 pesos prestados, con 10 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 280 pesos en total).'),
    ('ofrece a Rancho del Norte (#22): BUY cloth 20 a 8.5 la pieza',
     'Rancho del Norte recibe tu carta: le ofreces comprarle 20 de tela a 8,50 pesos la pieza.'),
    ('acepta la oferta de Minas del Chocó: Minas del Chocó presta 300 a Casa Aguirre al 5% por vuelta; vence la vuelta 24 (#15)',
     'Aceptas la oferta de Minas del Chocó: te presta 300 pesos, con 15 pesos de réditos por vuelta, a devolver en la vuelta 24.'),
    ('acepta la oferta de Rancho del Norte: Casa Aguirre presta 150 a Rancho del Norte al 5% por vuelta; vence la vuelta 24 (#16)',
     'Aceptas la oferta de Rancho del Norte: le prestas 150 pesos, con 7,5 pesos de réditos por vuelta, a devolver en la vuelta 24.'),
    ('acepta la oferta de Compañía de Algodón: acepta: queda formado el gremio con Compañía de Algodón (postura 32.00)',
     'Aceptas la oferta de Compañía de Algodón: queda formado el gremio entre las dos casas (precio mínimo 32,00 pesos).'),
    ('acepta la oferta de Compañía de Algodón: entra al gremio (postura 32.00)',
     'Aceptas la oferta de Compañía de Algodón: las dos casas quedan en el gremio (precio mínimo 32,00 pesos).'),
    ('acepta la oferta de Telar X: Telar X vende 20 de tela a Casa Aguirre a 8.5 (170 pesos, alcabala 6)',
     'Aceptas la oferta de Telar X: te vende 20 de tela a 8,50 pesos la pieza (170 pesos en total; de alcabala, 6 pesos).'),
    ('aceptaría #18: BORROW 150 pesos al 5% por vuelta, a 8 vueltas',
     'Aceptas su oferta: te pide 150 pesos prestados, con 7,5 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 210 pesos en total).'),
    ('aceptaría #18: SELL cloth 20 a 8.5 la pieza',
     'Aceptas su oferta: te ofrece 20 de tela a 8,50 pesos la pieza.'),
    ('rechazaría #18',
     'Rechazas su oferta.'),
    ('rechaza la oferta de Rancho del Norte (BORROW 150 pesos al 5% por vuelta, a 8 vueltas)',
     'Rechazas la oferta de Rancho del Norte: te pide 150 pesos prestados, con 7,5 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 210 pesos en total).'),
    ('no hay oferta #18 abierta dirigida a usted',
     'Esa oferta ya no está abierta: la retiraron o venció.'),
    ('ya tiene una oferta de BORROW abierta a Minas del Chocó',
     'Ya tienes una petición de préstamo abierta a Minas del Chocó: espera su respuesta.'),
    ('paga 100 a Minas del Chocó a cuenta de su deuda',
     'Pagas 100 pesos a Minas del Chocó a cuenta de tu deuda.'),
    ('Minas del Chocó no le debe nada vencido',
     'Minas del Chocó no te debe nada vencido.'),
    ('Minas del Chocó no le debe nada',
     'Minas del Chocó no te debe nada.'),
]

# the gremio (3.4): "precio mínimo", gender, who entered
GUILD = [
    ('propone al gremio nueva postura de 34.00 para ropa',
     'Propones al gremio de la ropa un nuevo precio mínimo de 34,00 pesos.'),
    ('propone formar gremio con postura de 40.00 para ropa [ajustada a 36.00: límites de precio]',
     'Propones formar un gremio de la ropa con precio mínimo de 36,00 pesos (lo que admite la plaza).'),
    ('ropa — acepta: queda formado el gremio con Compañía de Algodón (postura 40.00)',
     'Queda formado el gremio de la ropa con Compañía de Algodón (precio mínimo 40,00 pesos).'),
    ('ropa — entra al gremio (postura 40.00)',
     'Entras en el gremio de la ropa (precio mínimo 40,00 pesos).'),
    ('ropa — apoya la nueva postura de 34.00',
     'Apoyas el nuevo precio mínimo de 34,00 pesos del gremio de la ropa.'),
    ('ropa — el gremio mueve la postura: 30.00 → 34.00',
     'El gremio de la ropa pasa su precio mínimo de 30,00 a 34,00 pesos.'),
    ('sale del gremio de ropa',
     'Sales del gremio de la ropa.'),
    ('40.00 ya es la postura del gremio',
     'El gremio ya tiene ese precio mínimo: 40,00 pesos.'),
    ('su propuesta de 34.00 sigue abierta: falta que otro miembro la apoye',
     'Tu propuesta de 34,00 pesos sigue abierta: falta que otro miembro la apoye.'),
    ('la propuesta es suya: falta que otro fabricante la acepte',
     'La propuesta es tuya: falta que otra casa que hace lo mismo la acepte.'),
    ('ya es miembro y no hay propuesta que apoyar',
     'Ya eres miembro y no hay propuesta que apoyar.'),
    ('es el único que fabrica ropa: no hay con quién agremiarse',
     'Eres el único que hace ropa: no hay con quién agremiarse.'),
    ('no fabrica ropa',
     'No haces ropa.'),
    ('expulsado del gremio de ropa: no puede volver todavía',
     'Te expulsaron del gremio de la ropa: aún no puedes volver.'),
]

# number, gender and the rest of a turn's orders (3.5, 3.11)
COUNTS = [
    ('desembarca 1 tela sin registro por 10 pesos (por la aduana: 22)',
     'Entró 1 pieza de tela sin registro por 10 pesos; por la aduana habría costado 22 pesos.'),
    ('desembarca 20 tela sin registro por 180 pesos (por la aduana: 420)',
     'Entraron 20 de tela sin registro por 180 pesos; por la aduana habrían costado 420 pesos.'),
    ('desembarcaría 1 tela sin registro por 10 (por la aduana costaría 22)',
     'Entrará 1 pieza de tela sin registro por 10 pesos; por la aduana costaría 22 pesos.'),
    ('desembarca 20 tela sin registro y los oficiales lo sorprenden: decomiso y multa',
     'Los oficiales sorprendieron el desembarco de 20 de tela: decomisan la carga y pagas multa.'),
    ('troncos no llega por mar o no es de su trato',
     'Los troncos no llegan por mar o no son de tu trato.'),
    ('tela no llega por mar o no es de su trato',
     'La tela no llega por mar o no es de tu trato.'),
    ('180 pesos pasan de 30% de su caja',
     '180 pesos pasan del 30 % de tu caja: entra menos.'),
    ('el Cabildo no tasa ropa por debajo de 25.00 mientras la plaza no lo venda a más de 30.00',
     'El Cabildo no tasa la ropa por debajo de 25,00 pesos mientras la plaza no la venda a más de 30,00.'),
    ('ropa ya está en el precio más bajo que admite la plaza (12.00): no puede bajar más',
     'La ropa ya está en el precio más bajo que admite la plaza (12,00 pesos): no puede bajar más.'),
    ('cigarros ya está en el precio más alto que admite la plaza (80.00): no puede subir más',
     'Los cigarros ya están en el precio más alto que admite la plaza (80,00 pesos): no pueden subir más.'),
    ('sastrería no contrata brazos por orden',
     'La sastrería no toma brazos por orden.'),
    ('contrata brazos en la sastrería: 2 → 3 (la casa entera: 2 → 3)',
     'La sastrería pasa de 2 a 3 brazos.'),
    ('despide brazos en la sastrería: 2 → 1 (la casa entera: 2 → 1)',
     'La sastrería pasa de 2 a 1 brazo.'),
    ('escribe a El Gobernador',
     'Tu carta va al Gobernador.'),
    ('escribe a Minas del Chocó; con 1 afirmación(es)',
     'Tu carta va a Minas del Chocó.'),
    ('regala 40 pesos a El Gobernador',
     'Regalas 40 pesos al Gobernador.'),
    ('un regalo de 400 pasa de 30% de su caja',
     'Un regalo de 400 pesos pasa del 30 % de tu caja: regala menos.'),
    ('puja 5.25 por el abasto de agua (postura máxima 7.35; ninguna puja todavía; se remata la vuelta 4; deberá dar unas 18 por vuelta)',
     'Pujas 5,25 pesos por el abasto del agua (tope de la puja: 7,35 pesos). Se remata en la vuelta 4; si lo ganas, entregas unas 18 de agua por vuelta.'),
    ('vende ropa sobre su tope de 2.75 hasta la vuelta 12; si el fiel ejecutor lo halla, multa de 2 veces lo cobrado de más',
     'Vendes ropa por encima de la tasa de 2,75 pesos hasta la vuelta 12. Si el fiel ejecutor lo descubre, la multa es 2 veces lo que cobres de más.'),
    ('ropa no tiene tasa ni es su abasto: no hay tope que pasar',
     'La ropa no tiene tasa ni es tu abasto: no hay precio que pasar.'),
    ('sin licencia de obraje no puede contratar obra pública',
     'Necesitas licencia de obraje para tomar obras públicas.'),
    ('manda tener siempre 65 de tela en almacén (hay 8), pagando hasta 9.00 [recortado a 72: 6 vueltas de uso; recortado a 65: la caja no da para más]',
     'Tu casa comprará tela hasta tener 65 en almacén (ahora hay 8), sin pagar más de 9,00 pesos la pieza. Aviso: ordenaste más, pero se queda en 72: es lo que gastas en 6 vueltas. Ordenaste más, pero se queda en 65: la caja no da para más.'),
    ('manda tener siempre 0 de tela en almacén (hay 8) [AVISO: sin insumo el taller no produce]',
     'Tu casa comprará tela hasta tener 0 en almacén (ahora hay 8). Aviso: sin tela tu negocio no hace nada.'),
    ('manda tener siempre 4 de tela en almacén (hay 8), pagando hasta 9.00 [AVISO: sus brazos gastan 10 por vuelta; con 4 en almacén quedarán parados; el mercado está a 16.00: con ese tope puede no llegar nada]',
     'Tu casa comprará tela hasta tener 4 en almacén (ahora hay 8), sin pagar más de 9,00 pesos la pieza. Aviso: tus brazos gastan 10 por vuelta: con 4 en almacén quedarán parados. En la plaza está a 16,00 pesos: con ese tope puede que no compres nada.'),
    ('baja ropa: 30.00 → 27.00 PoE [AVISO: bajo la postura del gremio (30.00): es infracción, con multa]',
     'La ropa pasa de 30,00 a 27,00 pesos. Aviso: vendes por debajo del precio mínimo del gremio (30,00 pesos): es infracción, con multa.'),
    ('más de 3 en una decisión',
     'Solo caben 3 órdenes en una vuelta: quita una.'),
    ('orden no reconocida',
     'El escribano no entiende esa orden.'),
    ('verbo desconocido: None',
     'El escribano no entiende esa orden.'),
    ('no hay a quién pedir en esta partida',
     'Ninguna casa de la ciudad puede darte eso ahora.'),
    ('mantiene sus órdenes',
     'Tu casa sigue con las órdenes que tiene.'),
]

@pytest.mark.parametrize("line,words", YA_NO + WORKS + OFFERS + GUILD + COUNTS)
def test_an_engine_line_reads_as_a_sentence_to_the_person(line, words):
    assert seat_cards.person(line, ME, CTX) == words


def test_no_line_keeps_a_code_an_id_a_bare_rate_or_the_third_person():
    """The standard's rules, over every line at once: no English verb, no "#18", no "al 5%" for a loan, no "postura"
    for a price, no "su" or "usted" form left at the head of a sentence, and a full stop."""
    for line, _ in YA_NO + WORKS + OFFERS + GUILD + COUNTS:
        s = seat_cards.person(line, ME, CTX)
        assert not re.search(r"\b(REBUILD|REPAIR|GIFT|JOIN|GREMIO|BORROW|LOAN|MARRY|BUY|SELL|TAX|PoE)\b", s), s
        assert "#" not in s and "postura" not in s and "afirmación" not in s and ME not in s, s
        assert not re.search(r"al \d+ ?% por vuelta", s), s
        assert not re.search(r"\b(espere|use|agrándelo|usted)\b", s), s
        assert not re.match(r"(Ya|No|Aún no) (desembarcó|hizo|votó|tiene|debe|pide|levanta|envió|pujó|vende|fabrica|es)\b", s), s
        assert not re.match(r"(Su|Sus) ", s) and not s[0].islower() and s.endswith("."), s


def test_an_offer_is_told_from_the_side_of_who_reads_it():
    t, borrow = seat_cards.terms_es, "BORROW 150 pesos al 5% por vuelta, a 8 vueltas"
    assert t(borrow, "theirs", ME, "X") == "te pide 150 pesos prestados, con 7,5 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 210 pesos en total)"
    assert t(borrow, "mine", ME, "X").startswith("le pides 150 pesos prestados, con 7,5 pesos de réditos por vuelta")
    assert t("MARRY hijo de Casa Aguirre con hija de la otra casa, dote 300", "theirs", ME, "X") == "te ofrece la mano de su hija para tu hijo, con dote de 300 pesos"
    assert t("GREMIO clothing postura 30", "mine", ME, "X") == "le ofreces un gremio de la ropa con precio mínimo de 30,00 pesos"
    assert seat_cards.outcome_es("accepted", "BORROW 300 pesos al 5% por vuelta, a 8 vueltas", ME, "Minas del Chocó") == (
        "Te presta 300 pesos, con 15 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 420 pesos en total).")
    assert seat_cards.outcome_es("rejected", "GREMIO clothing postura 30", ME, "X") == "Rechazó tu oferta: un gremio de la ropa con precio mínimo de 30,00 pesos."


def test_a_letter_has_one_form_of_words():
    """The chip of a letter written and the line of «Órdenes dadas» are the same sentence: the page asks the host for
    it (POST /api/seat/words), and the host answers with letter_words."""
    lw = seat_cards.letter_words
    assert lw({"kind": "OFFER", "to": "X", "terms": {"verb": "BORROW", "amount": 300.0, "rate": 5.0, "turns": 8}}) == (
        "A X: le pides 300 pesos prestados, con 15 pesos de réditos por vuelta, a devolver en 8 vueltas (unos 420 pesos en total)")
    assert lw({"kind": "OFFER", "to": "X", "terms": {"verb": "GREMIO", "good": "clothing", "floor": 30}}) == "A X: le ofreces un gremio de la ropa con precio mínimo de 30,00 pesos"
    assert lw({"kind": "SAY", "to": "El Gobernador", "words": "Hola"}).startswith("Al Gobernador: ")


def test_the_number_and_the_gender_come_from_the_tables():
    from c1600.server.play_server import GOOD_NAMES
    assert set(GOOD_NAMES) <= set(seat_cards.ARTICLE), set(GOOD_NAMES) - set(seat_cards.ARTICLE)      # a new good needs its article
    u, de, el, lo = seat_cards.units, seat_cards.de, seat_cards.el, seat_cards.lo
    assert (u(1, "piezas"), u(3, "piezas"), u(1, "brazos"), u(1, "pesos la pieza"), u(2, "vueltas")) == ("1 pieza", "3 piezas", "1 brazo", "1 peso la pieza", "2 vueltas")
    assert (de("ropa"), de("algodón crudo"), de("cigarros"), de("cal"), de("agua")) == ("de la ropa", "del algodón crudo", "de los cigarros", "de la cal", "del agua")
    assert (el("sastrería"), el("trapiche"), el("algodonal"), el("pesquería")) == ("la sastrería", "el trapiche", "el algodonal", "la pesquería")
    assert (lo("tela"), lo("pan"), lo("cigarros"), lo("agua")) == ("la", "lo", "los", "la")
    assert (seat_cards.a_("El Gobernador"), seat_cards.a_("Minas del Chocó")) == ("al Gobernador", "a Minas del Chocó")
    assert (seat_cards.none_of("piedra coralina"), seat_cards.none_of("ladrillo cocido")) == ("no hay ninguna", "no hay ninguno")


def test_the_chronicle_is_shown_through_the_same_rewriting():
    """The engine's public lines (c1600/systems/politics.py, cabildo.py, messages.py; c1600/sim/chronicle.py) are not
    changed at their source: the seat shows them with the glossary's words and its own house as "tu casa"."""
    lines = ["Casa Aguirre propone a Compañía de Algodón un gremio de ropa con postura de 30 pesos.",
             "Compañía de Algodón acepta la oferta de Casa Aguirre.",
             "Minas del Chocó presta 300 pesos a Casa Aguirre al 5% por vuelta.",
             "Casa Aguirre presta 300 pesos a Rancho del Norte al 5% por vuelta.",
             "Telar X presta 300 pesos a Rancho del Norte al 5% por vuelta.",
             "En el Cabildo, Saladero El Ancla propone: tasa de fresh fish a 2.75 la pieza.",
             "Elecciones del Cabildo: resultan alcaldes Minas del Chocó y Telar X; entran de regidores Saladero El Ancla.",
             "El Gobernador concede a Cañaveral de Ríos negocio: pesquería.",
             "La pesquisa del Gobernador halla contrabando en los almacenes de Finca Rodrigues (denunciado por Rancho del Norte).",
             "Por orden del Gobernador se embarga a Finca Rodrigues 20 de raw_cotton.",
             "Por orden del Gobernador se embarga a Telar X 40 pesos y 20 de cloth.",
             "Nace Juan Aguirre en la casa Casa Aguirre.", "Nace Ana Ruiz en la casa Casa Ruiz."]
    assert seat_cards.chronicle(lines, ME) == [
        "Tu casa propone a Compañía de Algodón un gremio de la ropa con precio mínimo de 30,00 pesos.",
        "Compañía de Algodón acepta tu oferta.",
        "Minas del Chocó te presta 300 pesos, con 15 pesos de réditos por vuelta.",
        "Prestas 300 pesos a Rancho del Norte, con 15 pesos de réditos por vuelta.",
        "Telar X presta 300 pesos a Rancho del Norte, con 15 pesos de réditos por vuelta.",
        "En el Cabildo, Saladero El Ancla propone una tasa del pescado fresco: 2,75 pesos la pieza.",
        "Elecciones del Cabildo: resultan alcaldes Minas del Chocó y Telar X; entra de regidor Saladero El Ancla.",
        "El Gobernador concede a Cañaveral de Ríos licencia para una pesquería.",
        "La pesquisa del Gobernador halla contrabando en los almacenes de Finca Rodrigues (denunciado por Rancho del Norte).",
        "Por orden del Gobernador se decomisan a Finca Rodrigues 20 de algodón crudo.",      # contraband found there this turn: seized, not a debt's embargo
        "Por orden del Gobernador se embarga a Telar X 40 pesos y 20 de tela.",
        "Nace Juan Aguirre en tu casa.", "Nace Ana Ruiz en la Casa Ruiz."]


def test_the_record_between_two_houses_says_who_did_what_to_whom():
    h, o = seat_cards.history_es, "Minas del Chocó"
    assert h("prestó 300 al 5%", False, o, ME) == "Minas del Chocó te prestó 300 pesos (15 pesos de réditos por vuelta)"
    assert h("prestó 300 al 5%", True, o, ME) == "le prestaste 300 pesos (15 pesos de réditos por vuelta)"
    assert h("ofreció BORROW 300 pesos al 5% por vuelta, a 8 vueltas", True, o, ME).startswith("le pediste 300 pesos prestados, con 15 pesos de réditos por vuelta")
    assert h("ofreció GREMIO clothing postura 30", False, o, ME) == "Minas del Chocó te propuso un gremio de la ropa con precio mínimo de 30,00 pesos"
    assert h("entró en gremio de clothing con Casa Aguirre", False, o, ME) == "Minas del Chocó entró contigo en el gremio de la ropa"
    assert h("aceptó la oferta (GREMIO clothing postura 32)", False, o, ME) == "Minas del Chocó aceptó tu oferta: un gremio de la ropa con precio mínimo de 32,00 pesos"
    assert (h("regaló 40 pesos", True, o, ME), h("regaló 40 pesos", False, o, ME)) == ("le regalaste 40 pesos", "Minas del Chocó te regaló 40 pesos")
    assert (h("lo denunció por contrabando", True, o, ME), h("lo denunció por contrabando", False, o, ME)) == (
        "lo denunciaste por contrabando", "Minas del Chocó te denunció por contrabando")      # the engine's "lo" is the other house, never the reader
    assert h("saldó su deuda #4", False, o, ME) == "Minas del Chocó saldó su deuda contigo"
    assert h("vendió bajo la postura del gremio de clothing", False, o, ME) == "Minas del Chocó vendió por debajo del precio mínimo del gremio de la ropa"


def test_the_scribe_does_not_pass_a_censo_that_the_same_batch_undoes():
    """The orders of a turn are carried out in the order given, and the gates read each alone: a repair opens the
    work, and the censo after it is refused (review r2, 3.7).  The other way round both stand, so nothing is said."""
    rep, cen = {"verb": "REPAIR", "where": "sastrería"}, {"verb": "CENSO", "where": "sastrería", "amount": 200}
    no = seat_sheets.batch_no([rep, cen])
    assert list(no) == [1] and "esta vuelta mandas repararlo antes" in no[1] and "cuando acabe la reparación" in no[1]
    assert "reconstrucción" in seat_sheets.batch_no([{"verb": "REBUILD", "where": "sastrería"}, cen])[1]
    assert seat_sheets.batch_no([cen, rep]) == {} and seat_sheets.batch_no([rep, dict(cen, where="trapiche")]) == {} and seat_sheets.batch_no(None) == {}


def test_the_plaza_is_in_spanish_order():
    names = ["yuca", "Índigo", "ñame", "nuez", "azúcar", "Ébano", "oro"]
    assert sorted(names, key=seat_sheets.abc) == ["azúcar", "Ébano", "Índigo", "nuez", "ñame", "oro", "yuca"]


def test_a_house_that_writes_agrees_with_the_good_it_names():
    """The other houses' letters (c1600/server/seat_town.py): the good by its name on screen and the pronoun that
    agrees with it, and none of the engine's words for a price."""
    from c1600.server import seat_town
    said = [w for kind in seat_town.WORDS.values() for w in (kind if isinstance(kind, list) else [x for v in kind.values() for x in v])]
    assert said and not [w for w in said if re.search(r"\bpostura\b|venderlo|lo fabrica|\bSu \{good\}", w)]
    assert any("vender{lo}" in w for w in said)
    g = seat_cards.good("cloth")
    assert "vender{lo}".format(lo=seat_cards.lo(g)) == "venderla" and "de su oficio" in seat_town.WANTS["caudal"]


# ---- The third pass (review docs/archive/reviews/2026-12/2026-12-27_c16-ux_seat-words-r3.md) ----------------------------
THIRD = [
    ('propone al Cabildo (#3): que la ciudad pida al Gobernador: TAX 3%', 'Propones al Cabildo que la ciudad pida al Gobernador una alcabala del 3 %.'),
    ('propone al Cabildo (#4): proponer a Bodega Castillo para licencia de comercio', 'Propones al Cabildo dar licencia de comercio a Bodega Castillo.'),
    ('eleva petición al Gobernador: TAX 2.5%', 'Pides al Gobernador una alcabala del 2,5 %.'),
    ('ya tiene una moción abierta', 'Ya tienes una moción abierta: propón esta cuando se vote la otra.'),
    ('de 1 a 40 piezas por desembarco', 'Un desembarco lleva de 1 a 40 piezas: pide 40 o menos.'),
    ('la tasa debe estar entre 4.2 y 49.0', 'La tasa debe estar entre 4,20 y 49,00 pesos.'),
    ('ya rige una tasa de tela a 6: una tasa en vigor se baja o se deja vencer, no se sube',
     'Ya rige una tasa de la tela, de 6,00 pesos: una tasa en vigor se baja o se deja vencer, no se sube.'),
    ('no hay gremio de tela', 'No hay gremio de la tela: proponlo antes a otra casa que la haga.'),
    ('eso ya está en vigor (TAX 3%)', 'La alcabala ya es del 3 %.'),
    ('casa desconocida o propia: Casa Aguirre', 'Esa casa es la tuya: elige otra.'),
    ('no es miembro de un gremio de ropa', 'No estás en el gremio de la ropa.'),
    ('lo de los testigos debe ser 0 o más pesos', 'Lo que das a los testigos no puede ser menos de 0 pesos.'),
    ('la puja (1.20) pasa de la postura máxima del Cabildo, 1.05', 'La puja (1,20 pesos) pasa del tope de la puja, 1,05 pesos: puja menos.'),
    ('falta n en HIRE', 'A esta orden le falta la cantidad: pon 1 o más.'),
    ('regala 30 pesos a El Gobernador', 'Regalas 30 pesos al Gobernador.'),
    ('ofrece a Minas del Chocó (#9): BORROW 1 pesos al 5% por vuelta, a 8 vueltas',
     'Minas del Chocó recibe tu carta: le pides 1 peso prestado, con 0,05 pesos de réditos por vuelta, a devolver en 8 vueltas (1 peso en total).'),
]


@pytest.mark.parametrize("raw,want", THIRD, ids=[r[0][:40] for r in THIRD])
def test_the_third_pass_reads_what_the_review_found(raw, want):
    assert seat_cards.person(raw, ME, CTX) == want


def test_the_chronicle_says_a_motion_and_a_tax_in_words():
    c = lambda s, ctx=None: seat_cards.chronicle([s], ME, ctx)[0]                              # noqa: E731
    assert c("El Cabildo aprueba la moción de Casa Aguirre (6 a 2): que la ciudad pida al Gobernador: TAX 3%.") == \
        "El Cabildo aprueba la moción de tu casa, 6 votos a 2: pedir al Gobernador una alcabala del 3 %."
    assert c("El Cabildo aprueba la moción de Minas del Chocó (8 a 0): tasa de cloth a 6 la pieza.") == \
        "El Cabildo aprueba la moción de Minas del Chocó, 8 votos a 0: una tasa de la tela, 6,00 pesos la pieza."
    assert c("En el Cabildo, Casa Aguirre propone: que la ciudad pida al Gobernador: TAX 3%.") == "En el Cabildo, tu casa propone que la ciudad pida al Gobernador una alcabala del 3 %."
    assert c("Casa Aguirre vende ropa por debajo de la postura del gremio y es multada.") == "Tu casa vende ropa por debajo del precio mínimo del gremio y es multada."
    assert c("Vence la tasa del Cabildo sobre cloth.") == "Vence la tasa del Cabildo sobre la tela."
    assert c("El Gobernador concede la petición de El Cabildo.") == "El Gobernador concede la petición del Cabildo."
    assert c("La alcabala pasa del 4 al 4 por ciento.", {"tax": (4.4, 3.6)}) == "La alcabala pasa del 4,4 al 3,6 %."
    assert seat_cards.note_es("breaks the guild floor: fined") == "rompe el precio mínimo del gremio: multa"
    assert seat_cards.deed_es("veces que vendió bajo la postura") == "ventas por debajo del precio mínimo del gremio"
    assert seat_cards.motion_es("que la ciudad pida al Gobernador: TAX 3%") == "que la ciudad pida al Gobernador una alcabala del 3 %"


def test_the_record_says_who_did_what_to_whom_third_pass():
    h, o = seat_cards.history_es, "Minas del Chocó"
    assert h("votó por él en el Cabildo", True, o, ME) == "le diste tu voto en el Cabildo"
    assert h("votó por él en el Cabildo", False, o, ME) == "Minas del Chocó te dio su voto en el Cabildo"
    assert h("fue expulsado del gremio de clothing", True, o, ME) == "te expulsaron del gremio de la ropa"
    assert h("vendió bajo la postura del gremio de clothing", True, o, ME) == "vendiste por debajo del precio mínimo del gremio de la ropa"
    assert h("aceptó la oferta (BORROW 300 pesos al 5% por vuelta, a 8 vueltas)", False, o, ME).startswith("Minas del Chocó aceptó prestarte 300 pesos, con 15 pesos de réditos")
    assert h("rechazó la oferta (BORROW 300 pesos al 5% por vuelta, a 8 vueltas)", False, o, ME) == "Minas del Chocó no quiso prestarte los 300 pesos que le pedías"
    assert h("aceptó la oferta (BORROW 300 pesos al 5% por vuelta, a 8 vueltas)", True, o, ME).startswith("aceptaste prestarle 300 pesos")


def test_the_scribe_does_not_pass_a_second_motion_of_one_batch():
    """A seat holds one open motion: the gates read each order alone and pass both, and the second is refused after
    the seal (review r3, finding 3).  The scribe says so before."""
    tax = {"verb": "RESOLVE", "petition": {"verb": "TAX", "rate": 3}}
    no = seat_sheets.batch_no([tax, {"verb": "PRICE", "good": "clothing", "pct": 5}, {"verb": "TASA", "good": "cloth", "amount": 6}])
    assert list(no) == [2] and no[2] == "Solo puedes tener una moción abierta, y esta vuelta ya propones otra. Quita una de las dos."
    assert seat_sheets.batch_no([tax]) == {} and list(seat_sheets.batch_no([tax, dict(tax), {"verb": "NOMINATE", "house": "X"}])) == [1, 2]


def test_a_chip_says_its_order_as_the_review_asked():
    lines = ['{"verb":"GIFT","house":"El Gobernador","amount":30}  private gift; at most 120',
             '{"verb":"VOTE","house":"Secadero Bermúdez"}  one vote; you stand, and a vote for yourself counts; candidates: Secadero Bermúdez, Casa Aguirre']
    assert seat_cards.said({"verb": "GIFT", "house": "El Gobernador", "amount": 30}, lines, ME) == "Hacer un regalo · 30 pesos · al Gobernador"
    assert seat_cards.said({"verb": "VOTE", "house": "Secadero Bermúdez"}, lines, ME) == "Votar a Secadero Bermúdez"
    assert seat_cards.said({"verb": "VOTE", "house": ME}, lines, ME) == "Votar a tu casa"
    assert seat_cards.letter_result("Minas del Chocó recibe tu carta: le pides 300 pesos prestados.") == "Minas del Chocó recibe tu carta."


def test_the_seat_reads_the_repair_line_the_orders_layer_writes_today():
    """QA, 2026-12-28: the cases in WORKS are typed by hand, so a change of the engine's words passed every test and
    the seat would have shown the raw line. Here the line comes from the orders layer itself."""
    from c1600.houses.casa import Casa
    from c1600.orders import agent_actions as aa
    from c1600.sim.engine import SimEngine
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    e.run_turn()
    a = next(x for x in e.agents if isinstance(x, Casa) and not x.bankrupt and len(x.workshops) == 1)
    held, aa.PERSISTENT_HOUSES = aa.PERSISTENT_HOUSES, {a.name}
    try:
        a.workshops[0].condition, a.gold = "damaged", max(a.gold, 5000.0)
        r = aa.apply_order(e, a.name, {"verb": "REPAIR", "where": "workshop"}, e.turn)
    finally:
        aa.PERSISTENT_HOUSES = held
    assert r["applied"], r
    assert "1 vuelta de obra con los materiales en mano (" in r["message"], r["message"]
    said = seat_cards.person(r["message"])
    assert said.startswith("Empieza la reparación de tu"), said
    assert "materiales en mano" not in said and "si hay materiales, 1 vuelta" in said, said
