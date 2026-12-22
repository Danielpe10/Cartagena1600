"""
c1600/systems/people.py — the families behind the houses (docs/agents/AGENTS_AND_WORLD.md, section 10; B1 and B2).

Every house is a family: a head, a spouse, children. People age once a year
(config.TURNS_PER_YEAR turns), may die, are born, come of age; a dead head is succeeded;
houses marry their children to each other with a dowry and become kin.

Facts only, with their own dice (seeded from the simulation's seed), so the people never
disturb the economy's random draws. Orders that touch people (a marriage offer) arrive
through agent_actions and its gates.

Calidad (docs/core/SOCIETY_FAITH_INQUISITION.md, S1): each household has a nación (public), a true
lineage (old or New Christian; private to the house), the fama the city believes (public, may be
wrong), for some New Christian houses a secret practice, and perhaps a proof of limpieza (probanza),
honest or bought. A child of a New Christian parent is a New Christian, so a marriage carries a
lineage. The lineage has its own dice: drawing it never moves the families' births and deaths.

Succession, as decided for now: the eldest son of age; else the husband of a married daughter
(the house then stands under his family); else the steward keeps the house for a son under
age; else a nephew arrives from Castile. Widows and daughters as heads: left for later.
"""
from __future__ import annotations

import random
from typing import Any, Dict, List, Optional

from c1600.sim import config

MEN = ["Rodrigo", "Diego", "Alonso", "Francisco", "Pedro", "Juan", "Gonzalo", "Hernando", "Luis", "Martín", "Andrés",
       "Cristóbal", "Gaspar", "Melchor", "Baltasar", "Tomás", "Sebastián", "Bartolomé", "Jerónimo", "Antonio", "Miguel", "Felipe"]
WOMEN = ["Catalina", "Isabel", "María", "Leonor", "Beatriz", "Ana", "Juana", "Inés", "Francisca", "Mencía", "Elvira",
         "Luisa", "Teresa", "Constanza", "Magdalena", "Jerónima", "Mariana", "Antonia", "Clara", "Bernarda"]
SURNAMES = ["Zúñiga", "Heredia", "Barros", "Urbina", "Salcedo", "Bustamante", "Villalobos", "Quintero", "Ortega", "Mendoza",
            "Cabrera", "Solís", "Arévalo", "Padilla", "Montoya", "Castellanos", "Vergara", "Olmos", "Paredes", "Cáceres",
            "Lozano", "Rentería", "Polo", "Carvajal", "Peñalosa", "Angulo", "Maldonado", "Tapia", "Figueroa", "Sotomayor"]
# Last words of house names that are places or things, not family names.
NOT_SURNAMES = {"algodón", "marcos", "orinoco", "río", "hogaza", "norte", "cuchillo", "salchicha", "caribe", "ancla", "humo",
                "chocó", "moneda", "puerto", "barrio", "trigo", "getsemaní", "sevillana", "flamenca", "genoveses", "criollo",
                "contrabandista", "cacao", "magdalena", "tinte", "andina", "extractos", "andes", "pueblo", "ladrillo",
                "aurora", "fronterizo", "tabacalera", "ríos"}
TEMPERS = ["Aggressive Speculator", "Cautious Merchant", "Efficient Producer", "Smuggler"]
# A nación written in the house's own name (else it is drawn by config.NACION_SHARES).
NACION_BY_NAME = [("flamenc", "flamenca"), ("genoves", "genovesa"), ("sevillan", "andaluza"), ("criollo", "criolla"),
                  ("rodrigues", "portuguesa"), ("portugu", "portuguesa"), ("lisboa", "portuguesa")]
FAMA_ORDER = ["limpio", "se murmura", "nuevo"]
FAMA_EN = {"limpio": "clean", "se murmura": "doubted", "nuevo": "New Christian"}


class PeopleBook:
    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(1_000_003 * (int(seed or 0) + 1) + 17)
        self.lrng = random.Random(7_000_019 * (int(seed or 0) + 1) + 31)   # lineage, fama, probanzas
        self.households: Dict[str, dict] = {}
        self.kin: Dict[str, List[str]] = {}          # house -> houses it is tied to by marriage
        self.events: List[dict] = []
        self.next_id = 1
        self.year = 0
        self.characters: Dict[str, dict] = {}        # house -> its head's two traits and want (character.py); public
        self.wants: Dict[str, list] = {}             # person key -> the want drawn for that person, once
        self.book: Dict[str, dict] = {}              # house -> what the family's book holds on it (book_of)

    def book_of(self, house: str) -> dict:
        """The family's book on one house: its marriages (with whom, the dowry, whether it took the bride or gave
        her), its heads' successions and its probanzas, the latest config.BOOK_MAX_ENTRIES of each, and its births
        and deaths counted: the deaths the people system tells, a wife's or a child's of twelve or more (a head's
        death is a succession; a younger child dies untold; QA #187, F4). It keeps what the household's snapshot
        forgets: the heads before and the matches made (ruling A29 (3): after the guild and the Cabildo, the family)."""
        if "book" not in self.__dict__:          # a world saved before the book was kept
            self.book = {}
        return self.book.setdefault(house, {})

    def _write_book(self, e: dict, turn: int) -> None:
        keep = int(config.BOOK_MAX_ENTRIES)
        def entry(house: str, key: str, row: dict) -> None:
            b = self.book_of(house)
            b[key] = (b.get(key, []) + [row])[-keep:]
        def count(house: str, key: str) -> None:
            b = self.book_of(house)
            b[key] = b.get(key, 0) + 1
        k, house = e.get("kind"), e.get("house")
        if not house:
            return
        if k == "marriage":
            entry(house, "marriages", {"turn": turn, "with": e.get("other"), "dowry": e.get("dowry"), "side": "took"})
            if e.get("other"):
                entry(e["other"], "marriages", {"turn": turn, "with": house, "dowry": e.get("dowry"), "side": "gave"})
        elif k == "succession":
            entry(house, "successions", {"turn": turn, "text": e.get("text", "")})
        elif k in ("probanza_start", "probanza", "probanza_exposed"):
            entry(house, "probanzas", {"turn": turn, "kind": k, "text": e.get("text", "")})
        elif k in ("birth", "death"):
            count(house, k + "s")

    # ----------------------------------------------------------------- making people
    def _person(self, sex: str, age: int, surname: str, role: str) -> dict:
        p = {"id": self.next_id, "name": self.rng.choice(MEN if sex == "m" else WOMEN), "surname": surname, "sex": sex,
             "age": int(age), "role": role, "alive": True, "married_into": None, "spouse_of": None,
             "temper": self.rng.choice(TEMPERS), "linaje": "viejo", "origin": None, "mother_from": None}
        self.next_id += 1
        return p

    def _surname(self, house: str) -> str:
        last = house.replace(".", " ").split()[-1]
        used = {h["surname"] for h in self.households.values()}
        if last.lower() not in NOT_SURNAMES and last[:1].isupper() and last not in used:
            return last
        free = [s for s in SURNAMES if s not in used] or SURNAMES
        return self.rng.choice(free)

    def ensure(self, agents: list, turn: int) -> None:
        """Give every house a family (also houses founded later)."""
        for a in agents:
            name = getattr(a, "name", None)
            if not name or name in self.households:
                continue
            sur = self._surname(name)
            head = self._person("m", self.rng.randint(34, 62), sur, "head")
            head["temper"] = getattr(getattr(a, "profile", None), "archetype", "") or head["temper"]
            members = [head]
            if self.rng.random() < 0.85:
                members.append(self._person("f", max(18, head["age"] - self.rng.randint(2, 12)), sur, "spouse"))
            oldest = max(0, head["age"] - 24)
            for _ in range(self.rng.choice([0, 1, 1, 2, 2, 3])):
                members.append(self._person(self.rng.choice("mf"), self.rng.randint(1, max(1, min(oldest, 30))), sur, "child"))
            self.households[name] = {"house": name, "surname": sur, "members": members, "head_id": head["id"],
                                     "steward": False, "held_by": None, "founded": turn, "successions": 0}
            self._calidad(name, members)

    # ----------------------------------------------------------------- calidad (S1)
    def _calidad(self, house: str, members: List[dict]) -> None:
        if not hasattr(self, "lrng"):        # a book saved before S1 (loaded with force): a lineage stream of its own
            self.lrng = random.Random(self.rng.random())
        r, low = self.lrng, house.lower()
        nacion = next((n for key, n in NACION_BY_NAME if key in low), None)
        if nacion is None:
            shares = config.NACION_SHARES
            nacion = r.choices(list(shares), weights=list(shares.values()))[0]
        nuevo = r.random() < (config.NUEVO_SHARE_PORTUGUESA if nacion == "portuguesa" else config.NUEVO_SHARE_OTHER)
        table = config.FAMA_START_NUEVO if nuevo else config.FAMA_START_VIEJO
        fama = r.choices([f for f, _ in table], weights=[w for _, w in table])[0]
        secreto = nuevo and r.random() < config.SECRETO_SHARE
        for p in members:
            p["linaje"], p["origin"] = ("nuevo" if nuevo else "viejo"), house
        self.households[house].update({"nacion": nacion, "fama": fama, "secreto": secreto, "probanza": None})

    def linaje(self, house: str) -> str:
        """The house's true descent: its head's."""
        p = self.head(house)
        return (p or {}).get("linaje", "viejo")

    def fama(self, house: str) -> str:
        return (self.households.get(house) or {}).get("fama", "limpio")

    def _stain(self, house: str, at_least: str) -> None:
        h = self.households.get(house)
        if h and FAMA_ORDER.index(at_least) > FAMA_ORDER.index(h.get("fama", "limpio")):
            h["fama"] = at_least

    def blood_kin(self, groom_house: str, bride_house: str) -> Optional[str]:
        """Why the Church would not marry these two, or None: one family, or first cousins (a mother from the other house)."""
        if groom_house == bride_house:
            return "son de la misma casa"
        groom, bride = self.eligible(groom_house, "m"), self.eligible(bride_house, "f")
        if groom and bride and (groom.get("mother_from") == bride_house or bride.get("mother_from") == groom_house):
            return "son primos hermanos: necesitan dispensa del obispo"
        return None

    def start_probanza(self, house: str, turn: int, bribe: float) -> None:
        self.households[house]["probanza"] = {"start": turn, "due": turn + max(1, config.PROBANZA_TURNS),
                                              "bribe": round(float(bribe), 2), "status": "pending", "forged": False}
        self._event(turn, "probanza_start", house, "{} manda hacer probanza de limpieza de sangre".format(house))

    def resolve_probanzas(self, turn: int) -> None:
        """Each turn: proofs that are due are read. The truth decides, unless the witnesses were bought."""
        for house in sorted(self.households):
            h = self.households[house]
            pr = h.get("probanza")
            if not pr or pr["status"] != "pending" or turn < pr["due"]:
                continue
            if self.linaje(house) == "viejo" or pr["bribe"] >= config.PROBANZA_BRIBE_MIN:
                pr["status"], pr["forged"] = "proved", self.linaje(house) != "viejo"
                h["fama"] = "limpio"
                self._event(turn, "probanza", house, "{} presenta probanza de limpieza de sangre: sus testigos juran un linaje limpio".format(house))
            else:
                pr["status"] = "failed"
                h["fama"] = "nuevo"
                self._event(turn, "probanza", house, "la probanza de {} no prueba limpieza: los testigos hablan de abuelos conversos".format(house))

    def expose(self, house: str, turn: int, how: str = "") -> bool:
        """A bought proof found out: the scandal is public and the city believes the worst."""
        pr = (self.households.get(house) or {}).get("probanza")
        if not pr or not pr.get("forged") or pr["status"] != "proved":
            return False
        pr["status"] = "exposed"
        self.households[house]["fama"] = "nuevo"
        self._event(turn, "probanza_exposed", house, "se descubre que los testigos de la probanza de {} fueron comprados{}".format(
            house, " ({})".format(how) if how else ""))
        return True

    # ----------------------------------------------------------------- reading
    def head(self, house: str) -> Optional[dict]:
        h = self.households.get(house)
        return next((p for p in h["members"] if p["id"] == h["head_id"]), None) if h else None

    def _living(self, house: str, role: str = None, sex: str = None) -> List[dict]:
        h = self.households.get(house) or {"members": []}
        return [p for p in h["members"] if p["alive"] and (role is None or p["role"] == role) and (sex is None or p["sex"] == sex)]

    def eligible(self, house: str, sex: str) -> Optional[dict]:
        """The eldest unmarried child of that sex and of marrying age."""
        least = config.MARRIAGE_AGE_MEN if sex == "m" else config.MARRIAGE_AGE_WOMEN
        c = [p for p in self._living(house, "child", sex) if p["age"] >= least and not p["married_into"] and not p["spouse_of"]]
        return max(c, key=lambda p: p["age"]) if c else None

    def title(self, house: str) -> str:
        h, p = self.households.get(house), self.head(house)
        if not h:
            return house
        if h["steward"]:
            return "el mayordomo de {}".format(h["surname"])
        return "don {} de {}".format(p["name"], p["surname"]) if p else house

    # ----------------------------------------------------------------- events
    def _event(self, turn: int, kind: str, house: str, text: str, **more) -> None:
        self.events.append(dict({"turn": turn, "kind": kind, "house": house, "text": text}, **more))

    def marry(self, groom_house: str, bride_house: str, dowry: float, turn: int) -> str:
        groom, bride = self.eligible(groom_house, "m"), self.eligible(bride_house, "f")
        groom["spouse_of"] = bride["id"]
        bride["married_into"] = groom_house
        bride["spouse_of"] = groom["id"]
        moved = dict(bride, role="wife", surname=bride["surname"])
        moved["origin"] = moved.get("origin") or bride_house
        self.households[groom_house]["members"].append(moved)             # she lives in her husband's house
        bride["role"] = "married_out"
        for a, b in ((groom_house, bride_house), (bride_house, groom_house)):
            if b not in self.kin.setdefault(a, []):
                self.kin[a].append(b)
        # The city reckons a marriage into a house of doubtful blood against both houses.
        gf, bf = self.fama(groom_house), self.fama(bride_house)
        if bf != "limpio":
            self._stain(groom_house, "se murmura")
        if gf != "limpio":
            self._stain(bride_house, "se murmura")
        text = "{} {}, de {}, casa con doña {} {}, de {}; dote de {:.0f} pesos".format(
            groom["name"], groom["surname"], groom_house, bride["name"], bride["surname"], bride_house, dowry)
        self._event(turn, "marriage", groom_house, text, other=bride_house, dowry=round(dowry, 1))
        return text

    def _succeed(self, house: str, turn: int) -> None:
        h = self.households[house]
        old = self.head(house)
        sons = sorted([p for p in self._living(house, "child", "m")], key=lambda p: -p["age"])
        of_age = [p for p in sons if p["age"] >= config.MAJORITY_AGE]
        h["successions"] += 1
        if of_age:
            new = of_age[0]
            new["role"], h["head_id"], h["steward"] = "head", new["id"], False
            self._event(turn, "succession", house, "muere don {} de {}; hereda su hijo {}, de {} años".format(
                old["name"], old["surname"], new["name"], new["age"]), temper=new["temper"])
            return
        # a daughter married into another house: her husband takes it
        for d in [p for p in h["members"] if p["sex"] == "f" and p["role"] == "married_out" and p["alive"]]:
            other = d["married_into"]
            husband = next((p for p in self._living(other) if p["id"] == d["spouse_of"]), None)
            if husband is not None:
                heir = dict(husband, role="head")
                h["members"].append(heir)
                h["head_id"], h["steward"], h["held_by"] = heir["id"], False, other
                self._event(turn, "succession", house, "muere don {} de {} sin hijo varón de edad; la casa pasa a su yerno {} {}, de {}".format(
                    old["name"], old["surname"], husband["name"], husband["surname"], other), temper=heir["temper"], other=other)
                return
        if sons:
            h["steward"] = True
            self._event(turn, "succession", house, "muere don {} de {}; su hijo {} tiene {} años y el mayordomo guarda la casa hasta su mayoría".format(
                old["name"], old["surname"], sons[0]["name"], sons[0]["age"]), temper="Cautious Merchant")
            return
        new = self._person("m", self.rng.randint(24, 36), h["surname"], "head")
        new["linaje"], new["origin"] = old.get("linaje", "viejo"), house          # a nephew of the same blood
        h["members"].append(new)
        h["head_id"], h["steward"] = new["id"], False
        self._event(turn, "succession", house, "muere don {} de {} sin herederos; llega de Castilla su sobrino {} a tomar la casa".format(
            old["name"], old["surname"], new["name"]), temper=new["temper"])

    def tick(self, turn: int, alive_houses: set, fever: bool = False) -> None:
        """Once a year: ageing, deaths, births, comings of age, successions."""
        if turn % max(1, config.TURNS_PER_YEAR) != 0:
            return
        self.year += 1
        for house in sorted(self.households):
            if house not in alive_houses:
                continue
            h = self.households[house]
            for p in list(h["members"]):         # an heir or a baby added this year is not aged or tried this year
                if not p["alive"] or p["role"] == "married_out":
                    continue
                p["age"] += 1
                a = p["age"]
                risk = next(r for top, r in config.MORTALITY_BY_AGE if a <= top) * (config.MORTALITY_FEVER_MULT if fever else 1.0)
                if self.rng.random() < risk:
                    p["alive"] = False
                    if p["id"] == h["head_id"] and not h["steward"]:
                        self._succeed(house, turn)
                    elif p["role"] in ("spouse", "wife"):
                        self._event(turn, "death", house, "muere doña {} {}, de {}".format(p["name"], p["surname"], house))
                    elif p["role"] == "child" and p["age"] >= 12:
                        self._event(turn, "death", house, "muere {} {}, {} de {}".format(
                            p["name"], p["surname"], "hijo" if p["sex"] == "m" else "hija", house))
            # a son comes of age under a steward
            if h["steward"]:
                grown = [p for p in self._living(house, "child", "m") if p["age"] >= config.MAJORITY_AGE]
                if grown:
                    new = max(grown, key=lambda p: p["age"])
                    new["role"], h["head_id"], h["steward"] = "head", new["id"], False
                    self._event(turn, "succession", house, "{} de {} cumple la mayoría y toma la casa de manos del mayordomo".format(
                        new["name"], new["surname"]), temper=new["temper"])
            # births: to the head's wife and to sons' wives
            wives = [p for p in self._living(house) if p["sex"] == "f" and p["role"] in ("spouse", "wife") and p["age"] <= 40]
            for w in wives:
                if self.rng.random() < config.BIRTH_CHANCE_PER_YEAR and len(self._living(house, "child")) < 6:
                    baby = self._person(self.rng.choice("mf"), 0, h["surname"], "child")
                    father = next((p for p in h["members"] if p["id"] == w.get("spouse_of")), None)
                    baby["linaje"] = "nuevo" if "nuevo" in (w.get("linaje"), (father or {}).get("linaje")) else "viejo"
                    baby["origin"], baby["mother_from"] = house, w.get("origin") if w.get("origin") != house else None
                    h["members"].append(baby)
                    self._event(turn, "birth", house, "nace {} {} en la casa {}".format(baby["name"], baby["surname"], house))

    def snapshot(self, turn: Optional[int] = None) -> dict:
        ev, self.events = self.events, []
        for e in ev:                                 # the book takes the turn's events, stamped with the log's turn
            self._write_book(e, e.get("turn", 0) if turn is None else int(turn))
        out = {}
        for house, h in self.households.items():
            p = self.head(house)
            out[house] = {"surname": h["surname"], "steward": h["steward"], "held_by": h["held_by"], "successions": h["successions"],
                          "head": None if p is None else {"name": p["name"], "age": p["age"], "temper": p["temper"], "alive": p["alive"]},
                          "title": self.title(house),
                          "spouse": next(({"name": x["name"], "age": x["age"]} for x in self._living(house, "spouse")), None),
                          "children": [{"name": x["name"], "sex": x["sex"], "age": x["age"],
                                        "married": bool(x["married_into"] or x["spouse_of"])} for x in self._living(house, "child")],
                          "married_out": [{"name": x["name"], "into": x["married_into"]} for x in h["members"]
                                          if x["role"] == "married_out" and x["alive"]],
                          "kin": list(self.kin.get(house, [])),
                          "character": self.__dict__.get("characters", {}).get(house),      # .get: a world saved before 2026-12-08
                          # public: what anyone may read
                          "nacion": h.get("nacion"), "fama": h.get("fama", "limpio"),
                          "probanza": None if not h.get("probanza") else {"status": "proved" if h["probanza"]["status"] == "proved"
                                                                          else h["probanza"]["status"], "due": h["probanza"]["due"]},
                          # private: read only by this house's own briefing (never shown to another house)
                          "private": {"linaje": self.linaje(house), "secreto": bool(h.get("secreto")),
                                      "forged": bool((h.get("probanza") or {}).get("forged"))}}
        return {"year": self.year, "households": out, "events": ev,
                "books": {h: {k: [dict(r) for r in v] if isinstance(v, list) else v for k, v in b.items()}
                          for h, b in self.__dict__.get("book", {}).items() if b}}


def household_lines(people: dict, name: str) -> List[str]:
    """The 'Your household' tab. Children, daughters married out and kin are capped
    (config.BRIEFING_MAX_NAMES / BRIEFING_MAX_RECORDS): the briefing has a bound."""
    from c1600.sim.glossary import names
    h = ((people or {}).get("households") or {}).get(name)
    if not h or not h.get("head"):
        return []
    hd = h["head"]
    who = "The house is kept by its steward until the heir is of age." if h["steward"] else \
        "You are don {} de {}, {} years old, head of this house.".format(hd["name"], h["surname"], hd["age"])
    kids = names(["{} ({}, {}{})".format(c["name"], "son" if c["sex"] == "m" else "daughter", c["age"],
                                         ", married" if c["married"] else "") for c in h["children"]],
                 config.BRIEFING_MAX_NAMES, "; ") or "none"
    L = ["Your household (year {} of this chronicle; a year is {} turns):".format((people or {}).get("year", 0), config.TURNS_PER_YEAR),
         "  " + who + (" Wife: doña {}, {}.".format(h["spouse"]["name"], h["spouse"]["age"]) if h.get("spouse") else " A widower."),
         "  Children at home: {}.".format(kids)]
    if h["married_out"]:
        L.append("  Daughters married out: " + names(["{} into {}".format(x["name"], x["into"]) for x in h["married_out"]],
                                                       config.BRIEFING_MAX_RECORDS, "; ") + ".")
    if h["kin"]:
        L.append("  Kin by marriage: {}.".format(names(h["kin"], config.BRIEFING_MAX_NAMES)))
    if h.get("held_by"):
        L.append("  This house came to you through your wife; your father's house is {}.".format(h["held_by"]))
    return L + calidad_lines(people, name)


def calidad_lines(people: dict, name: str) -> List[str]:
    """The house's blood and name: its own truth, and only the public fama of others. Sent only when it bears on
    a decision (a doubted fama, New Christian blood, a Portuguese house, a proof under way), so most houses pay nothing."""
    hh = (people or {}).get("households") or {}
    h = hh.get(name)
    if not h or not h.get("nacion"):
        return []
    priv, pr = h.get("private") or {}, h.get("probanza")
    if h.get("fama", "limpio") == "limpio" and priv.get("linaje") != "nuevo" and h["nacion"] != "portuguesa" and not pr:
        return []
    L = ["Your blood and name (only you see the truth; the city sees the fama):",
         "  Nación {}. The city holds your blood {} ({}). Your true descent: {}.".format(
             h["nacion"], FAMA_EN.get(h["fama"], h["fama"]), h["fama"],
             "New Christian (cristiano nuevo)" if priv.get("linaje") == "nuevo" else "old Christian (cristiano viejo)")]
    if priv.get("secreto"):
        L.append("  Your house keeps Jewish practice in secret.")
    if pr:
        L.append("  Probanza: {}{}.".format({"pending": "under way, read on turn {}".format(pr.get("due")), "proved": "on file",
                                              "failed": "failed", "exposed": "found to be bought"}.get(pr["status"], pr["status"]),
                                             " (the witnesses were bought)" if priv.get("forged") and pr["status"] == "proved" else ""))
    kin = ["{} ({}, {})".format(k, hh[k].get("nacion"), hh[k].get("fama")) for k in h.get("kin", []) if k in hh and hh[k].get("nacion")]
    kin = kin[:max(0, int(config.BRIEFING_KIN_MAX))]
    if kin:
        L.append("  Kin by marriage, as the city sees them: " + "; ".join(kin) + ".")
    L.append("  A doubted house pays dearer dowries and wins fewer votes. PROBANZA costs {:g} pesos and is read in {} turns; "
             "{:g}+ pesos to the witnesses buy a clean proof that can be found out.".format(
                 config.PROBANZA_COST, config.PROBANZA_TURNS, config.PROBANZA_BRIBE_MIN))
    return L
