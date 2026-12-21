"""
c1600/systems/residencia.py — the Crown's audit of the Governor (docs/agents/AGENTS_AND_WORLD.md, B5).

Every config.RESIDENCIA_EVERY_YEARS the Crown judges the Governor's term on facts from the
turn log: the garrison paid, the guard kept, the city's contentment, its growth, the houses
that failed, and a treasury neither empty nor lying idle. Two or more failed counts and he is
removed: a new Governor arrives with his own temperament. Facts and rules only; the Governor's
orders still come through agent_actions.
"""
from __future__ import annotations

import random
from typing import Any, Dict, List, Optional

from c1600.sim import config

# Invented names: the game uses fictional stand-ins, not the real governors of Cartagena
# (docs/core/SOCIETY_FAITH_INQUISITION.md, decision 7, F6). Ten names, so the draws are unchanged.
NAMES = ["Íñigo de Valdecañas", "Fadrique de Lezcano", "Bernardino de Ocáriz", "Álvaro de Belmonte", "Lope de Arandia",
         "Pedro de Azcárate", "Gaspar de Ibarburu", "Martín de Olaso", "Juan de Mendaro", "Diego de Urquizu"]
TEMPERS = ["a soldier: the walls and the garrison before all else", "a man of the Hacienda: every peso accounted for",
           "a courtier: he wants the city quiet and Seville pleased", "a builder: works, houses, a growing vecindario",
           "a friend of the merchants: trade first, and his own interest close behind"]


DEFAULTS = {"RESIDENCIA_MAX_GIFTS": 300.0, "RESIDENCIA_MAX_FAVOURS": 2}


def _cfg(key: str):
    return getattr(config, key, DEFAULTS[key])


class Residencia:
    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(900_001 * (int(seed or 0) + 1) + 5)
        self.term = 1
        self.governor = self._new()
        self.started = 0
        self.rows: List[dict] = []         # one per turn of the present term
        self.last: Optional[dict] = None   # the last verdict
        self.events: List[dict] = []
        self.failed_at_start: Optional[int] = None
        self.gifts: Dict[str, float] = {}  # gifts the Governor received this term, by giver
        self.favours: List[str] = []       # what he did this term for a house that had given to him
        self.pop_at_start: Optional[int] = None

    def _new(self) -> dict:
        return {"name": "don " + self.rng.choice(NAMES), "temper": self.rng.choice(TEMPERS)}

    def length(self) -> int:
        return max(1, config.RESIDENCIA_EVERY_YEARS * config.TURNS_PER_YEAR)

    def standing(self) -> Dict[str, Any]:
        """Where the Governor stands on each count so far this term (None before any turn)."""
        r = self.rows
        if not r:
            return {}
        n = float(len(r))
        spend = sum(x["spend"] for x in r) / n
        out = {"garrison_paid": sum(x["garrison"] for x in r) / n, "guard": sum(x["guard"] for x in r) / n,
               "contentment": sum(x["happy"] for x in r) / n, "growth": r[-1]["pop"] - (self.pop_at_start or r[0]["pop"]),
               "failed": r[-1]["bankrupt"] - (self.failed_at_start or 0), "treasury": r[-1]["treasury"],
               "turns_of_spending": (r[-1]["treasury"] / spend) if spend > 0 else 0.0,
               "gifts": round(sum(self.gifts.values()), 2), "favours": len(self.favours)}
        out["counts"] = {
            "garrison": out["garrison_paid"] >= config.RESIDENCIA_MIN_GARRISON_PAID,
            "guard": out["guard"] >= config.RESIDENCIA_MIN_GUARD,
            "contentment": out["contentment"] >= config.RESIDENCIA_MIN_CONTENTMENT,
            "growth": out["growth"] >= 0,
            "houses": out["failed"] <= config.RESIDENCIA_MAX_FAILED_HOUSES,
            "treasury": config.RESIDENCIA_MIN_TURNS_IN_HAND <= out["turns_of_spending"] <= config.RESIDENCIA_MAX_TURNS_IN_HAND,
            "integrity": out["gifts"] <= _cfg("RESIDENCIA_MAX_GIFTS") and out["favours"] <= _cfg("RESIDENCIA_MAX_FAVOURS"),
        }
        return out

    def _court(self, tl: dict) -> None:
        """Gifts to the Governor and what he then did for the givers (politics, petitions, Cabildo events)."""
        gave = lambda h: self.gifts.get(h, 0.0) > 0
        for e in (tl.get("politics") or {}).get("events") or []:
            k = e.get("kind")
            if k == "gift" and e.get("to") == "El Gobernador":
                self.gifts[e["frm"]] = self.gifts.get(e["frm"], 0.0) + float(e["amount"])
            elif k == "granted" and gave(e["house"]):
                self.favours.append("licencia a {}".format(e["house"]))
            elif k == "case_dismissed" and gave(e["against"]):
                self.favours.append("demanda contra {} dejada estar".format(e["against"]))
            elif k == "false_accusation" and gave(e["against"]):
                pass
        for e in (tl.get("petitions") or {}).get("events") or []:
            if str(e.get("kind", "")).startswith("granted") and gave(e.get("house", "")):
                self.favours.append("petición de {}".format(e["house"]))
        for e in (tl.get("cabildo") or {}).get("events") or []:
            if e.get("kind") == "vetoed" and e.get("shielded") and any(gave(h) for h in e["shielded"]):
                self.favours.append("veto en favor de {}".format(", ".join(h for h in e["shielded"] if gave(h))))

    def absorb(self, tl: dict) -> None:
        self._court(tl)
        gov, town, turn = tl.get("governor") or {}, tl.get("town") or {}, int(tl.get("turn", 0))
        sit = float(gov.get("situado_received", 0.0) or 0.0)
        bankrupt = sum(1 for a in tl.get("agents") or [] if a.get("bankrupt"))
        if self.pop_at_start is None:
            self.pop_at_start, self.failed_at_start = int(town.get("population", 0)), bankrupt
        self.rows.append({
            "turn": turn, "garrison": (float(gov.get("garrison_spend", 0.0)) / sit) if sit > 0 else 1.0,
            "guard": (float(gov.get("guards_effectiveness", 0.0)) + float(gov.get("patrols_effectiveness", 0.0))) / 2.0,
            "happy": float(town.get("happiness", 0.0)), "pop": int(town.get("population", 0)), "bankrupt": bankrupt,
            "treasury": float(gov.get("treasury", 0.0)),
            "spend": sum(float(gov.get(k, 0.0) or 0.0) for k in ("garrison_spend", "guards_spend", "patrols_spend",
                                                                  "sanitation_spend", "housing_spend", "escolta_real_spend"))})
        if turn - self.started < self.length():
            return
        s = self.standing()
        failed = [k for k, ok in s["counts"].items() if not ok]
        removed = len(failed) >= config.RESIDENCIA_FAILS_TO_REMOVE
        old = dict(self.governor)
        self.last = {"turn": turn, "term": self.term, "governor": old["name"], "removed": removed, "failed": failed,
                     "standing": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items() if k != "counts"}}
        es = {"garrison": "la guarnición mal pagada", "guard": "la plaza mal guardada", "contentment": "el descontento de la ciudad",
              "growth": "la ciudad menguada", "houses": "las casas quebradas", "treasury": "el tesoro mal llevado",
              "integrity": "los regalos recibidos y los favores hechos a quienes se los daban"}
        if removed:
            self.governor = self._new()
            self.events.append({"turn": turn, "kind": "removed", "text": "Residencia: el gobernador {} es depuesto por {}. Llega {} a tomar la plaza".format(
                old["name"], " y ".join(es[k] for k in failed), self.governor["name"]), "new": dict(self.governor), "failed": failed})
        else:
            self.events.append({"turn": turn, "kind": "confirmed", "text": "Residencia: el gobernador {} es confirmado en la plaza{}".format(
                old["name"], "" if not failed else ", con reparo por " + es[failed[0]]), "failed": failed})
        self.term += 1
        self.started, self.rows = turn, []
        self.pop_at_start = self.failed_at_start = None
        self.gifts, self.favours = {}, []

    def snapshot(self, turn: int) -> dict:
        ev, self.events = self.events, []
        s = self.standing()
        return {"governor": dict(self.governor), "term": self.term, "started": self.started,
                "audit_turn": self.started + self.length(), "turns_left": max(0, self.started + self.length() - turn),
                "standing": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()}, "last": self.last, "events": ev}


def lines(res: dict) -> List[str]:
    """The Governor's 'Residencia' tab."""
    if not res:
        return []
    s, c = res.get("standing") or {}, (res.get("standing") or {}).get("counts") or {}
    mark = lambda k: "meets it" if c.get(k) else "FAILS it"
    L = ["Your residencia: the Crown audits this term in {} turns (turn {}). {} failed counts or more and you are removed.".format(
        res["turns_left"], res["audit_turn"], config.RESIDENCIA_FAILS_TO_REMOVE)]
    if s:
        L += ["  garrison paid, on average {:.0%} of the situado (at least {:.0%} asked) -- {}".format(s["garrison_paid"], config.RESIDENCIA_MIN_GARRISON_PAID, mark("garrison")),
              "  guard kept (guards and patrols), on average {:.0%} of full effect (at least {:.0%}) -- {}".format(s["guard"], config.RESIDENCIA_MIN_GUARD, mark("guard")),
              "  contentment of the city, on average {:.2f} (at least {:.2f}) -- {}".format(s["contentment"], config.RESIDENCIA_MIN_CONTENTMENT, mark("contentment")),
              "  the city's people since the term began: {:+d} (must not fall) -- {}".format(int(s["growth"]), mark("growth")),
              "  houses failed this term: {} (at most {}) -- {}".format(s["failed"], config.RESIDENCIA_MAX_FAILED_HOUSES, mark("houses")),
              "  treasury: {:.1f} turns of your spending in hand (between {:g} and {:g}: neither empty nor idle) -- {}".format(
                  s["turns_of_spending"], config.RESIDENCIA_MIN_TURNS_IN_HAND, config.RESIDENCIA_MAX_TURNS_IN_HAND, mark("treasury")),
              "  integrity: gifts received this term {:.0f} (at most {:g}); favours done for givers {} (at most {:g}) -- {}".format(
                  s.get("gifts", 0), _cfg("RESIDENCIA_MAX_GIFTS"), s.get("favours", 0), _cfg("RESIDENCIA_MAX_FAVOURS"), mark("integrity"))]
    last = res.get("last")
    if last:
        L.append("  Last residencia (turn {}): {} was {}{}.".format(
            last["turn"], last["governor"], "REMOVED" if last["removed"] else "confirmed",
            "" if not last["failed"] else "; failed on " + ", ".join(last["failed"])))
    return L
