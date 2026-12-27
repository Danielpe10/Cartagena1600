# -*- coding: utf-8 -*-
"""c1600/server/seat_town.py -- the rule-played houses come alive toward the person's seat (docs/world/GAME_CONCEPT.md, section 15).

Three things, none of which changes a file of the simulation:

  characters   each head of house gets two traits and one want, drawn from the seed, the house and the
               head's name (so a new head after a death is a new person). Shown on the desk.
  initiative   each turn a few rule-played houses act of their own accord: they answer the person's
               letters, thank a gift, offer cloth or ask to buy, ask for a loan, propose a guild or a
               match, or simply write. Every act goes through agent_actions.apply -- the same verbs and
               the same gates as any house; what a gate refuses does not happen.
  shadow       now and then a greedy house lands contraband, a sly one has books looked into, an envious
               one denounces a house that has hidden goods -- the person's house included.

The rates are in RATES, to be tuned by play. The dice are drawn from (seed, turn, house): the same
game played the same way gives the same town.
"""
import random, zlib

TRAITS = {
    "codicioso": "mira primero la ganancia",
    "piadoso":   "teme a Dios y al qué dirán",
    "orgulloso": "no olvida un desaire",
    "prudente":  "no arriesga lo que tiene",
    "astuto":    "quiere saber lo que otros callan",
    "generoso":  "gana amigos con la mano abierta",
    "envidioso": "sufre la fortuna ajena",
    "leal":      "guarda la palabra dada",
}
OPPOSED = [("codicioso", "generoso"), ("piadoso", "astuto"), ("prudente", "orgulloso"), ("envidioso", "leal")]
WANTS = {
    "oficio":  "un oficio en el Cabildo",
    "boda":    "casar bien a los suyos",
    "caudal":  "ser la casa más rica de su oficio",
    "favor":   "el favor del Gobernador",
    "ruina":   "ver caer a {rival}",
    "paz":     "vivir en paz con sus vecinos",
}
RATES = {
    "write_to_seat": 0.45,     # chance, each turn, that one house takes an initiative toward the person
    "smuggle": 0.05,           # per turn, a codicioso house (half that for an astuto one)
    "spy": 0.04,               # per turn, an astuto house
    "denounce": 0.04,          # per turn, an envidioso house that could denounce someone with hidden goods
    "bribe": 0.06,             # per turn, a house that wants the Governor's favour
}

WORDS = {
    "reply": {
        "orgulloso": ["Recibí la de vuestra merced. Mi casa no necesita de nadie, pero tomo nota de la cortesía.",
                      "Vuestra merced escribe con soltura. Veremos si sus hechos valen lo que sus palabras."],
        "codicioso": ["Leí su carta. Palabras, el viento se las lleva; si trae negocio, diga cifra y lo hablamos.",
                      "Bien está la cortesía, pero a mí me mueve el género y el precio. Diga qué ofrece."],
        "piadoso":   ["Agradezco sus letras. Tenga vuestra merced salud y sus cuentas, claridad.",
                      "Recibo su carta con gusto. Entre vecinos honrados poco hace falta decir."],
        "prudente":  ["Recibí la suya. Ando despacio en tratos nuevos; con el tiempo se verá.",
                      "Tomo nota de lo que dice. No prometo nada que no pueda cumplir."],
        "astuto":    ["Curiosa carta la suya. Me pregunto qué busca vuestra merced de verdad.",
                      "Gracias por sus letras. Yo también oigo cosas en el puerto; quizá nos convenga hablar."],
        "generoso":  ["Me alegra su carta. Mi puerta está abierta a vuestra merced cuando guste.",
                      "Bien venidas sus letras. Cuente con esta casa si algún día le aprieta la caja."],
        "envidioso": ["Recibí su carta. A algunos les sonríe la fortuna más de lo que merecen.",
                      "Ya veo que a vuestra merced le sobra tiempo para escribir. A otros nos falta."],
        "leal":      ["Recibí la suya y la guardo. Quien me trata bien me halla siempre.",
                      "Agradezco su carta. Mi palabra, una vez dada, no se mueve."],
    },
    "thanks": ["Recibí el presente de vuestra merced. Esta casa no olvida a quien la honra.",
               "Agradezco el regalo. Lo tendré presente cuando haya ocasión de corresponder."],
    "sell":   ["Tengo {good} en almacén y prefiero vender{lo} a un vecino antes que a la plaza.",
               "Sé que su casa gasta {good}. Le ofrezco partida segura, sin pasar por la plaza."],
    "buy":    ["Me hace falta {good} y vuestra merced {lo} hace. Le pago de contado.",
               "Antes que comprar en la plaza, prefiero tratar con su casa. Diga si le acomoda."],
    "borrow": ["La caja anda corta este trimestre. Le pido un préstamo y respondo con mi nombre.",
               "Me veo apretado de dinero. Si vuestra merced me fía, no lo olvidaré."],
    "gremio": ["Nos quitamos el pan vendiendo uno más barato que el otro. Pongamos precio mínimo y ganemos todos.",
               "Vuestra merced y yo hacemos el mismo género. Mejor aliados que rivales."],
    "marry":  ["Tengo una hija en edad de tomar estado y su casa un hijo. Juntemos los apellidos.",
               "Un matrimonio entre nuestras casas nos haría más fuertes a ambos. Ofrezco dote."],
    "rival":  ["He visto el precio que pone a su {good}. Si sigue bajando, yo también sé bajar.",
               "Lo que hace vuestra merced y lo que hago yo va a la misma plaza. Conviene que no nos hagamos daño."],
    "rich":   ["Su casa crece, y en esta ciudad eso se mira. Cuide vuestra merced con quién se sienta.",
               "Se habla de su casa en la plaza. Unos con respeto y otros con menos."],
    "greet":  ["No hemos tratado todavía. Sepa que esta casa mira con buenos ojos a la suya.",
               "Vecinos somos y poco nos conocemos. Si algún día le sirvo de algo, escriba."],
    "caught": ["Se dice que los oficiales hallaron género sin registro en su almacén. Mal asunto para su nombre.",
               "Corre por el puerto que a vuestra merced le sorprendieron un desembarco. Yo no trato con casas señaladas."],
    "bribe_gift": ["Pequeña muestra de la estima en que tengo a su casa.", "Para que vuestra merced se acuerde de este vecino."],
}


EMPTY = {"rivals": [], "buy_from_you": [], "sell_to_you": []}


def _partners(aa, sim, house):
    """agent_actions.partners, for any house: a merchant has no buildings and so no makers' partners."""
    a = aa._find_agent(sim, house)
    if a is None or not getattr(a, "buildings", None):
        return EMPTY
    try:
        return aa.partners(sim, house)
    except AttributeError:
        return EMPTY


def _blds(a):
    return list(getattr(a, "buildings", None) or [])


def _dice(seed, *key):
    return random.Random(zlib.crc32("|".join(str(k) for k in (seed,) + key).encode("utf-8")))


class Town:
    def __init__(self, sim, aa, seat, seed, played=()):
        self.sim, self.aa, self.seat, self.seed = sim, aa, seat, int(seed)
        self.played = set(played) | {seat}              # seats held by a mind: the town does not act for them
        self.news = []                                   # what the town did toward the seat this turn, in words
        self.did = []                                    # everything it did this turn (for the sitting log)
        self.said = {}                                   # (house, kind of letter) -> the turn it last wrote it
        self.wants = {}                                  # "house|head|successions" -> the want drawn for that person, once

    def to_dict(self):
        return {"said": [[h, k, t] for (h, k), t in self.said.items()], "wants": self.wants}

    def load(self, d):
        self.said = {(h, k): t for h, k, t in (d or {}).get("said") or []}
        self.wants = dict((d or {}).get("wants") or {})

    # ---- characters
    def character(self, house, tl):
        """Two traits and a want for the head of this house, the same every time for the same person."""
        h = ((tl.get("people") or {}).get("households") or {}).get(house) or {}
        if h.get("character"):                           # the game draws it for every house since 2026-12-08: one person, one want
            return h["character"]
        head = (h.get("head") or {}).get("name", "")
        r = _dice(self.seed, "char", house, head, h.get("successions", 0))
        a = r.choice(sorted(TRAITS))
        bad = {y if x == a else x for x, y in OPPOSED if a in (x, y)}
        b = r.choice([t for t in sorted(TRAITS) if t != a and t not in bad])
        rivals = [x.split(" (")[0] for x in _partners(self.aa, self.sim, house)["rivals"]]
        pool = ["oficio", "caudal", "favor", "paz"] + (["boda"] if h.get("children") else []) + (["ruina"] if rivals else [])
        if a == "piadoso" or b == "piadoso":
            pool = [w for w in pool if w != "ruina"]
        key = "{}|{}|{}".format(house, head, h.get("successions", 0))
        if key not in self.wants:                        # drawn once: a person's want does not move with the city
            want = r.choice(pool)
            self.wants[key] = [want, r.choice(sorted(set(rivals))) if want == "ruina" else ""]
        want, rival = self.wants[key]
        return {"traits": [a, b], "trait_notes": [TRAITS[a], TRAITS[b]], "want": want,
                "want_text": WANTS[want].format(rival=rival), "rival": rival if want == "ruina" else ""}

    # ---- acting
    def _apply(self, house, text, turn, why):
        ok, msg = self.aa.apply(self.sim, house, text, turn)
        self.did.append({"house": house, "act": text[:160], "ok": bool(ok), "result": str(msg)[:160], "why": why})
        return ok

    def _say(self, house, turn, words, why):
        if self._apply(house, "SAY {} | {}".format(self.seat, words), turn, why):
            self.news.append({"from": house, "words": words})
            return True
        return False

    def act(self, tl, last_decision=None):
        """Called once after each turn of the city, before the person's brief."""
        self.news, self.did = [], []
        sim, aa, seat, turn = self.sim, self.aa, self.seat, int(self.sim.turn)
        me = aa._find_agent(sim, seat)
        houses = [a for a in sim.agents if not a.bankrupt and a.name not in self.played]
        if me is None or me.bankrupt or not houses:
            return
        char = {a.name: self.character(a.name, tl) for a in houses}
        hh = (tl.get("people") or {}).get("households") or {}
        r = _dice(self.seed, "turn", turn)
        written = set()

        # 1. answers to what the person did last turn, as the books have it (a refused letter or gift gets no answer):
        #    every letter of words gets words back, every gift its thanks
        sent = [e for e in (tl.get("messages") or {}).get("events") or [] if e.get("kind") == "SAY" and e.get("from") == seat]
        gave = [e for e in (tl.get("politics") or {}).get("events") or [] if e.get("kind") == "gift" and e.get("frm") == seat]
        for m in sent:
            to = m.get("to")
            if to in char and to not in written:
                if self._say(to, turn, r.choice(WORDS["reply"][char[to]["traits"][0]]), "answers the person's letter"):
                    written.add(to)
        for o in gave:
            to = o.get("to")
            if to in char and to not in written:
                if self._say(to, turn, r.choice(WORDS["thanks"]), "thanks the person's gift"):
                    written.add(to)

        # 2. one house, some turns, takes an initiative toward the person
        if r.random() < RATES["write_to_seat"]:
            self._initiative(tl, r, char, hh, me, houses, written, turn)

        # 3. the shadow, among all the rule-played houses
        hidden = sorted({c["house"] for c in getattr(sim.politics, "contraband", []) if c.get("status") == "hidden"})
        for a in sorted(houses, key=lambda x: x.name):
            c, d = char[a.name], _dice(self.seed, "shadow", turn, a.name)
            tr = c["traits"]
            if "piadoso" in tr or "prudente" in tr:
                continue
            p = RATES["smuggle"] * (1.0 if "codicioso" in tr else 0.5 if "astuto" in tr else 0.0)
            if p and d.random() < p:
                goods = [g for g in (aa._input_good(b) for b in _blds(a)) if g] + \
                        [g for g in (aa._output_good(b) for b in _blds(a)) if g]
                if goods:
                    self._apply(a.name, "SMUGGLE {} {}".format(goods[0], d.choice([10, 15, 20])), turn, "codicioso: contraband")
            if "astuto" in tr and d.random() < RATES["spy"] and float(a.gold) > 200:
                rivals = [x.split(" (")[0] for x in _partners(aa, sim, a.name)["rivals"]]
                target = d.choice(sorted(set(rivals))) if rivals else None
                if target:
                    self._apply(a.name, "SPY {}".format(target), turn, "astuto: looks into a rival")
            if "envidioso" in tr and hidden and d.random() < RATES["denounce"]:
                target = d.choice([h for h in hidden if h != a.name] or [None])
                if target:
                    self._apply(a.name, "DENOUNCE {}".format(target), turn, "envidioso: denounces hidden goods")
            if c["want"] == "favor" and d.random() < RATES["bribe"] and float(a.gold) > 150:
                self._apply(a.name, "GIFT El Gobernador {}".format(d.choice([10, 20, 30])), turn, "wants the Governor's favour")

    def _initiative(self, tl, r, char, hh, me, houses, written, turn):
        sim, aa, seat = self.sim, self.aa, self.seat
        book = sim.messages
        open_to_me = {m["from"] for m in book.offers_to(seat)}
        part = _partners(aa, sim, seat)
        split = lambda xs: [(x.split(" (")[0], x.rsplit(" ", 1)[-1].rstrip(")")) for x in xs]
        free = lambda n: n in char and n not in written and n not in open_to_me
        my_makes = [g for g in (aa._output_good(b) for b in _blds(me)) if g]
        in_guild = {g for g, gr in ((tl.get("gremios") or {}).get("gremios") or {}).items() if seat in (gr.get("members") or [])}
        ideas = []                                       # (weight, house, kind, data)
        for n, g in split(part["sell_to_you"]):
            a = aa._find_agent(sim, n)
            have = float(a.inventory.get(g, 0.0) or 0.0)
            if free(n) and have >= 10:
                ideas.append((3, n, "sell", {"good": g, "qty": int(min(have * 0.5, 30)), "price": round(aa._market_price(sim, g) * (0.94 if "generoso" in char[n]["traits"] else 1.0), 2)}))
        for n, g in split(part["buy_from_you"]):
            if free(n) and float(me.inventory.get(g, 0.0) or 0.0) >= 4:
                ask = min([b.ask_prices.get(g, 0.0) for b in _blds(me) if aa._output_good(b) == g] or [0.0])
                if ask > 0:
                    ideas.append((3, n, "buy", {"good": g, "qty": int(min(float(me.inventory.get(g, 0.0)), 10)), "price": round(ask * 0.97, 2)}))
        for n, g in split(part["rivals"]):
            if not free(n):
                continue
            if g not in in_guild and ("leal" in char[n]["traits"] or "prudente" in char[n]["traits"]):
                ideas.append((2, n, "gremio", {"good": g, "floor": round(aa._market_price(sim, g) * 0.95, 0)}))
            else:
                ideas.append((1, n, "rival", {"good": g}))
        for a in houses:
            n = a.name
            if not free(n):
                continue
            tr = char[n]["traits"]
            if float(a.gold) < 80 and float(me.gold) > 400:
                ideas.append((2, n, "borrow", {"amount": int(min(float(me.gold) * 0.15, 150))}))
            kids = (hh.get(n) or {}).get("children") or []
            mine = (hh.get(seat) or {}).get("children") or []
            if any(c["sex"] == "f" and not c["married"] and c["age"] >= 15 for c in kids) and \
               any(c["sex"] == "m" and not c["married"] and c["age"] >= 18 for c in mine):
                ideas.append((4 if char[n]["want"] == "boda" else 2, n, "marry", {"dowry": int(max(10.0, float(a.gold) * 0.10))}))
            if "generoso" in tr and float(a.gold) > 300:
                ideas.append((1, n, "gift", {"amount": r.choice([5, 10, 15])}))
            if "envidioso" in tr or "orgulloso" in tr:
                ideas.append((1, n, "rich", {}))
            if "generoso" in tr or "leal" in tr or char[n]["want"] == "paz":
                ideas.append((1, n, "greet", {}))
        caught = [e for e in (tl.get("politics") or {}).get("events") or [] if e.get("kind") == "caught" and e.get("house") == seat]
        if caught:
            for a in houses:
                if free(a.name) and ("piadoso" in char[a.name]["traits"] or "orgulloso" in char[a.name]["traits"]):
                    ideas.append((5, a.name, "caught", {}))
        ideas = [i for i in ideas if turn - self.said.get((i[1], i[2]), -99) >= 16]      # nobody writes the same thing twice in four years
        if not ideas:
            return
        ideas.sort(key=lambda i: (i[1], i[2]))
        pick = r.choices(ideas, weights=[i[0] for i in ideas], k=1)[0]
        _, n, kind, d = pick
        self.said[(n, kind)] = turn
        from c1600.server import seat_cards                # the good by its name on screen, and the pronoun that agrees with it ("venderla")
        g = seat_cards.good(d.get("good")) if d.get("good") else ""
        w = r.choice(WORDS["bribe_gift" if kind == "gift" else kind]).format(good=g, lo=seat_cards.lo(g) if g else "lo")
        if kind == "sell":
            text = "OFFER {} | SELL {} {} {} | {}".format(seat, d["good"], d["qty"], d["price"], w)
        elif kind == "buy":
            text = "OFFER {} | BUY {} {} {} | {}".format(seat, d["good"], d["qty"], d["price"], w)
        elif kind == "gremio":
            text = "OFFER {} | GREMIO {} {} | {}".format(seat, d["good"], int(d["floor"]), w)
        elif kind == "borrow":
            text = "OFFER {} | BORROW {} 5% 8 | {}".format(seat, d["amount"], w)
        elif kind == "marry":
            text = "OFFER {} | MARRY {} {} | {}".format(seat, seat, d["dowry"], w)
        elif kind == "gift":
            if self._apply(n, "GIFT {} {}".format(seat, d["amount"]), turn, "generoso: a gift to the person"):
                if self._say(n, turn, w, "words with the gift"):      # the gift is news of the letter, not the house's own words
                    self.news[-1]["gift"] = d["amount"]
                else:
                    self.news.append({"from": n, "words": "", "gift": d["amount"]})
            return
        else:
            self._say(n, turn, w, kind)
            return
        self._apply(n, text, turn, "initiative: " + kind)
