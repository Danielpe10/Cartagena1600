# -*- coding: utf-8 -*-
"""
c1600/systems/character.py -- who the head of a house is: two traits and one want (docs/world/GAME_CONCEPT.md, sections 15 and 17).

Each head has two traits and one want, drawn from the seed, the house and the head's name, so a new head
after a death is a new person. The want is what the head weighs beside the house's worth (Daniel,
2026-12-04, answer 3: a model-played house does not keep "as rich as you can" as its only goal). It is
public, as a neighbour's temper is.

First built for the human seat (tools/seat_town.py, 2026-12-03); here since 2026-12-08 so that every house
has one: the brain reads it for the houses a model plays, and the rule-driven houses act on it (a head who
wants an office stands for the Cabildo). No simulation import; its dice are its own.
"""
from __future__ import annotations

import random
import zlib
from typing import Dict, List, Optional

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
    "caudal":  "ser la casa más rica de su trato",
    "favor":   "el favor del Gobernador",
    "ruina":   "ver caer a {rival}",
    "paz":     "vivir en paz con sus vecinos",
}
# What each want is counted by, in the words of the four ledgers (laurels.py). Shown to a model-played house.
WANT_LEDGER = {"oficio": "Mando", "favor": "Mando", "boda": "Honra", "paz": "Honra", "caudal": "Caudal", "ruina": "Sombra"}


def dice(seed, *key) -> random.Random:
    return random.Random(zlib.crc32("|".join(str(k) for k in (seed,) + key).encode("utf-8")))


def person_key(house: str, household: dict) -> str:
    """One key per person at the head of a house: a succession is a new key."""
    return "{}|{}|{}".format(house, ((household or {}).get("head") or {}).get("name", ""), (household or {}).get("successions", 0))


def draw(seed, house: str, household: Optional[dict], rivals: List[str], wants: Dict[str, list]) -> dict:
    """Two traits and a want for the head of this house, the same every time for the same person.
    `household` is the house's entry in the people snapshot; `rivals` the houses of its own trade; `wants`
    keeps what was drawn per person, so a want does not move when the city round it does."""
    h = household or {}
    head = (h.get("head") or {}).get("name", "")
    r = dice(seed, "char", house, head, h.get("successions", 0))
    a = r.choice(sorted(TRAITS))
    bad = {y if x == a else x for x, y in OPPOSED if a in (x, y)}
    b = r.choice([t for t in sorted(TRAITS) if t != a and t not in bad])
    pool = ["oficio", "caudal", "favor", "paz"] + (["boda"] if h.get("children") else []) + (["ruina"] if rivals else [])
    if a == "piadoso" or b == "piadoso":
        pool = [w for w in pool if w != "ruina"]
    key = person_key(house, h)
    if key not in wants:                                 # drawn once: a person's want does not move with the city
        want = r.choice(pool)
        wants[key] = [want, r.choice(sorted(set(rivals))) if want == "ruina" else ""]
    want, rival = wants[key]
    return {"traits": [a, b], "trait_notes": [TRAITS[a], TRAITS[b]], "want": want,
            "want_text": WANTS[want].format(rival=rival), "rival": rival if want == "ruina" else ""}
