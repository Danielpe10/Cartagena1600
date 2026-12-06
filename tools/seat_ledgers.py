# -*- coding: utf-8 -*-
"""tools/seat_ledgers.py -- the four ledgers of a house (docs/GAME_CONCEPT.md, step H4, first cut).

    Caudal  wealth: what the house is worth today (cash in full, stock at half its price), in pesos.
    Mando   command: office held in the Cabildo, motions carried, petitions granted, the Governor's favour.
    Honra   honour: marriages, turns kept in a guild, gifts between houses, debts paid; less for a broken floor,
            contraband found, an office lost.
    Sombra  shadow: contraband landed, books looked into, denunciations, gifts to the Governor.

Caudal is read from the city as it stands. The other three are DEEDS: counted each turn from the events
the engine's own books emit, and kept here (the engine keeps some of them only for a while). Nothing in
this file changes the city. The points per deed are in POINTS, to be tuned by play.
"""
import collections

LEDGERS = ("caudal", "mando", "honra", "sombra")
NAMES = {"caudal": "Caudal", "mando": "Mando", "honra": "Honra", "sombra": "Sombra"}
GOVERNOR = "El Gobernador"

# deed -> (ledger, points, how the closing page words it)
POINTS = {
    "alcalde_turn":     ("mando", 3, "vueltas de alcalde"),
    "regidor_turn":     ("mando", 2, "vueltas de regidor"),
    "motion_carried":   ("mando", 6, "mociones ganadas en el Cabildo"),
    "petition_granted": ("mando", 4, "peticiones concedidas por el Gobernador"),
    "licence_granted":  ("mando", 8, "licencias recibidas"),
    "marriage":         ("honra", 20, "matrimonios"),
    "guild_turn":       ("honra", 1, "vueltas en gremio guardando la postura"),
    "gift_house":       ("honra", 2, "regalos a otras casas"),
    "debt_paid":        ("honra", 5, "deudas pagadas"),
    "broke_floor":      ("honra", -10, "veces que vendió bajo la postura"),
    "caught":           ("honra", -10, "contrabandos descubiertos"),
    "convicted":        ("honra", -10, "condenas por contrabando"),
    "unseated":         ("honra", -10, "oficios perdidos"),
    "smuggled":         ("sombra", 5, "contrabandos desembarcados"),
    "spied":            ("sombra", 3, "libros ajenos averiguados"),
    "denounced":        ("sombra", 4, "denuncias"),
    "gift_governor":    ("sombra", 3, "regalos al Gobernador"),
}


class Ledgers:
    def __init__(self):
        self.deeds = collections.defaultdict(collections.Counter)      # house -> deed -> times
        self.absorbed = 0                                              # the last turn counted

    # ---- counting
    def absorb(self, tl):
        turn = int(tl.get("turn", 0))
        if turn <= self.absorbed:
            return
        self.absorbed = turn
        d = self.deeds
        cab = tl.get("cabildo") or {}
        for house, office in (cab.get("seats") or {}).items():
            d[house]["alcalde_turn" if office == "alcalde" else "regidor_turn"] += 1
        for e in cab.get("events") or []:
            if e.get("kind") == "carried" and e.get("by"):
                d[e["by"]]["motion_carried"] += 1
            elif e.get("kind") == "unseated":
                d[e["house"]]["unseated"] += 1
        for e in (tl.get("petitions") or {}).get("events") or []:
            if e.get("kind") in ("granted", "granted in part") and e.get("house"):
                d[e["house"]]["petition_granted"] += 1
        for e in (tl.get("politics") or {}).get("events") or []:
            k = e.get("kind")
            if k == "gift":
                d[e["frm"]]["gift_governor" if e.get("to") == GOVERNOR else "gift_house"] += 1
            elif k == "smuggled":
                d[e["house"]]["smuggled"] += 1
            elif k in ("caught", "convicted"):
                d[e["house"]][k] += 1
            elif k == "denounced":
                d[e["by"]]["denounced"] += 1
            elif k == "paid_off":
                d[e["borrower"]]["debt_paid"] += 1
            elif k == "granted" and e.get("house"):
                d[e["house"]]["licence_granted"] += 1
        for e in (tl.get("intel") or {}).get("events") or []:
            if e.get("kind") == "SPY" and e.get("by"):
                d[e["by"]]["spied"] += 1
        g = tl.get("gremios") or {}
        breakers = set()
        for e in g.get("events") or []:
            if e.get("kind") == "breach" and e.get("by"):
                d[e["by"]]["broke_floor"] += 1
                breakers.add(e["by"])
        for good, gr in (g.get("gremios") or {}).items():
            for m in gr.get("members") or []:
                if m not in breakers:
                    d[m]["guild_turn"] += 1
        for e in (tl.get("people") or {}).get("events") or []:
            if e.get("kind") == "marriage":
                d[e["house"]]["marriage"] += 1
                if e.get("other"):
                    d[e["other"]]["marriage"] += 1

    # ---- reading
    def table(self, tl, brain_mod, favour=None):
        """{house: {ledger: points}} for the houses still standing. `favour` is the Governor's regard by house."""
        mk = tl.get("market") or {}
        out = {}
        for a in tl.get("agents") or []:
            if a.get("bankrupt"):
                continue
            n = a["name"]
            row = {"caudal": round(float(brain_mod._worth(a, mk)), 0), "mando": 0.0, "honra": 0.0, "sombra": 0.0}
            for deed, times in self.deeds.get(n, {}).items():
                led, pts, _ = POINTS[deed]
                row[led] += pts * times
            row["mando"] += round(float((favour or {}).get(n, 0.0)) / 10.0, 1)
            out[n] = row
        return out

    def standing(self, tl, brain_mod, name, favour=None):
        """The desk's strip: for each ledger the house's points, its rank, and who leads."""
        t = self.table(tl, brain_mod, favour)
        rows = []
        for led in LEDGERS:
            order = sorted(t, key=lambda h: (-t[h][led], h))
            rows.append({"key": led, "name": NAMES[led], "value": t.get(name, {}).get(led, 0),
                         "rank": 1 + sum(1 for h in order if t[h][led] > t[name][led]) if name in t else None, "of": len(order),
                         "leader": order[0] if order and t[order[0]][led] > 0 else "", "leader_value": t[order[0]][led] if order else 0,
                         "top": [{"house": h, "value": t[h][led]} for h in order[:5]]})
        return rows

    def deeds_of(self, name):
        """The house's deeds in words, for the closing page."""
        out = []
        for deed, times in sorted(self.deeds.get(name, {}).items(), key=lambda kv: -abs(POINTS[kv[0]][1] * kv[1])):
            led, pts, words = POINTS[deed]
            if times:
                out.append({"ledger": NAMES[led], "times": times, "words": words, "points": pts * times})
        return out

    # ---- keeping
    def to_dict(self):
        return {"absorbed": self.absorbed, "deeds": {h: dict(c) for h, c in self.deeds.items() if c}}

    @classmethod
    def from_dict(cls, d):
        x = cls()
        x.absorbed = int((d or {}).get("absorbed", 0))
        for h, c in ((d or {}).get("deeds") or {}).items():
            x.deeds[h].update({k: v for k, v in c.items() if k in POINTS})
        return x
